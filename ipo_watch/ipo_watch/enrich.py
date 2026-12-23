"""Per-IPO enrichment from IPOWatch's own IPO pages.

Two extra reads per published IPO, both on ipowatch.in (same source as the
rest of the report, rule 5.9):

  * the IPO's GMP page  -> a day-by-day GMP history table. We compute the GMP
    trend ourselves from the rupee figures; IPOWatch's trend emoji and its
    "gain" column are never read.
  * the IPO's detail page -> retail minimum lot and amount, basis-of-allotment
    date and listing date.

Everything here is best-effort and fails soft: an unreadable page leaves the
field empty and adds a plain note to the report. It can never abort a run and
never invents a number (rule 5.3). Each page is checked to be about the right
company before anything is taken from it.
"""
from __future__ import annotations

import glob
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from typing import Callable, Optional
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from .config import BASE_URL
from .merge import Dataset, norm_key
from .models import IPO, Trend, parse_date, to_decimal

SERIES_POINTS = 7          # sparkline length, including today's published GMP

Fetcher = Callable[[str], Optional[str]]   # url -> html, or None when unreadable


def _norm_label(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", s.lower()).strip()


def _tables(html: str) -> list[list[list[str]]]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for t in soup.find_all("table"):
        out.append([[c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                    for tr in t.find_all("tr")])
    return out


def page_is_about(html: str, name: str) -> bool:
    """True when the page's own heading names this IPO (guards against a
    wrong link ever feeding another company's numbers into this one)."""
    soup = BeautifulSoup(html, "lxml")
    head = soup.h1.get_text(" ", strip=True) if soup.h1 else (
        soup.title.get_text(" ", strip=True) if soup.title else "")
    key = norm_key(name)
    return bool(key) and key in norm_key(head)


# ---------------------------------------------------------------- GMP history

def load_local_history(directory: str, today: date, gmp_source: Optional[str] = None) -> dict[str, list[tuple[date, Optional[Decimal]]]]:
    """Our own earlier reports: {name key: [(run date, GMP)]}, oldest first.

    Fallback for the trend when IPOWatch's history page cannot be read. These
    are figures we already published, so using them is exact, never a guess.
    """
    out: dict[str, list[tuple[date, Optional[Decimal]]]] = {}
    for path in sorted(glob.glob(os.path.join(directory or ".", "ipo-watch-*-dataset.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError):
            continue
        d = parse_date(raw.get("run_date"))
        if d is None or d >= today:
            continue
        if gmp_source and raw.get("gmp_source") != gmp_source:
            continue                      # never compare one source's GMP with another's
        for group in ("open", "upcoming"):
            for it in raw.get(group) or []:
                key = norm_key(it.get("name", ""))
                g = it.get("gmp")
                if key:
                    out.setdefault(key, []).append((d, Decimal(g) if g is not None else None))
    return out


def parse_gmp_history(html: str, today: date) -> Optional[list[tuple[date, Optional[Decimal]]]]:
    """Rows of (date, GMP rupees or None) from the per-IPO GMP page.

    None means no history table was found at all. A row whose GMP cell is
    blank or a dash yields (date, None).
    """
    for rows in _tables(html):
        if not rows:
            continue
        head = [_norm_label(c) for c in rows[0]]
        di = next((i for i, h in enumerate(head) if h == "date" or h.startswith("date ")), None)
        gi = next((i for i, h in enumerate(head) if h.startswith("ipo gmp") or h == "gmp"
                   or h.startswith("gmp ")), None)
        if di is None or gi is None:
            continue
        out: list[tuple[date, Optional[Decimal]]] = []
        latest_at: dict[date, str] = {}
        for r in rows[1:]:
            if len(r) <= max(di, gi):
                continue
            # '13-Nov-2026 12:12 PM' (the 2026 redesign stamps a time, and several
            # rows can fall on one day): the day's figure is its latest row.
            stamp = r[di].strip()
            d = parse_date(stamp.split(" ")[0], today.year) or parse_date(stamp, today.year)
            if d is None:
                continue
            if (d - today).days > 1:          # '28 December' read in January
                d = date(d.year - 1, d.month, d.day)
            when = _time_key(stamp)
            if d in latest_at:
                if when <= latest_at[d]:
                    continue
                out = [(dd, gg) for dd, gg in out if dd != d]
            latest_at[d] = when
            out.append((d, to_decimal(r[gi])))
        return out
    return None


def _time_key(stamp: str) -> str:
    """Sortable 24-hour 'HH:MM' from '13-Nov-2026 12:12 PM' ('' when there is no time)."""
    m = re.search(r"(\d{1,2}):(\d{2})\s*([AaPp][Mm])?", stamp)
    if not m:
        return ""
    h, mi, ap = int(m.group(1)), m.group(2), (m.group(3) or "").lower()
    if ap == "pm" and h != 12:
        h += 12
    if ap == "am" and h == 12:
        h = 0
    return f"{h:02d}:{mi}"


def overlay_published(history: list[tuple[date, Optional[Decimal]]],
                      local: list[tuple[date, Optional[Decimal]]]
                      ) -> list[tuple[date, Optional[Decimal]]]:
    """Where we published a GMP for a day, that figure replaces IPOWatch's
    (it sometimes revises an old day's row afterwards), so "vs yesterday" is
    measured against what the reader was actually shown."""
    ours = {d: g for d, g in local if g is not None}
    out = [(d, ours.get(d, g)) for d, g in history]
    seen = {d for d, _ in out}
    out += [(d, g) for d, g in ours.items() if d not in seen]
    return out


def compute_trend(history: Optional[list[tuple[date, Optional[Decimal]]]],
                  today: date, gmp_today: Optional[Decimal]) -> Trend:
    """Published GMP versus the latest earlier day that has a number."""
    if history is None or gmp_today is None:
        return Trend(status="unavailable")
    prior = sorted(((d, g) for d, g in history if d < today and g is not None),
                   key=lambda t: t[0])
    if not prior:
        return Trend(status="new")
    prev_d, prev_g = prior[-1]
    series = [g for _, g in prior[-(SERIES_POINTS - 1):]] + [gmp_today]
    return Trend(status="ok", prev_date=prev_d, prev_gmp=prev_g,
                 change=gmp_today - prev_g, series=series)


# --------------------------------------------------------------- detail facts

def parse_detail_facts(html: str, price_max: Optional[Decimal]) -> dict:
    """Retail minimum lot/amount and the allotment + listing dates."""
    facts: dict = {"lot_shares": None, "min_invest": None,
                   "allotment_date": None, "listing_date": None}
    for rows in _tables(html):
        if not rows:
            continue
        head = [_norm_label(c) for c in rows[0]]
        if head[:4] in (["application", "lot size", "shares", "amount"],
                        ["application", "lots", "shares", "amount"]):
            for r in rows[1:]:
                if len(r) >= 4 and "retail" in r[0].lower() and "min" in r[0].lower():
                    shares = to_decimal(r[2])
                    amount = to_decimal(r[3])
                    if shares is not None and shares == shares.to_integral_value():
                        facts["lot_shares"] = int(shares)
                    # Present-but-unusable rule: the amount must equal shares x
                    # cap price, otherwise it is not shown.
                    if (shares is not None and amount is not None and price_max
                            and shares * price_max == amount):
                        facts["min_invest"] = amount
            continue
        for r in rows:
            if len(r) < 2:
                continue
            label = _norm_label(r[0])
            if label in ("basis of allotment", "allotment date") and not facts["allotment_date"]:
                facts["allotment_date"] = parse_date(r[1])
            elif label in ("ipo listing date", "listing date") and not facts["listing_date"]:
                facts["listing_date"] = parse_date(r[1])
    if not facts["allotment_date"]:
        # The 2026 page shows the timeline as text, date first: "23 Nov 2026 Basis of
        # Allotment PENDING". Only that exact shape is read.
        text = " ".join(BeautifulSoup(html, "lxml").get_text(" ", strip=True).split())
        m = re.search(r"(\d{1,2} [A-Za-z]{3,9} \d{4}) Basis of Allotment\b", text)
        if m:
            facts["allotment_date"] = parse_date(m.group(1))
    return facts


_DETAIL_HREF = re.compile(r"^/?[a-z0-9-]+-ipo/?$")


def find_detail_url(gmp_page_html: str, name: str, gmp_url: str) -> str:
    """The IPO's detail page, from a link on its GMP page naming the company."""
    soup = BeautifulSoup(gmp_page_html, "lxml")
    key = norm_key(name)
    for a in soup.find_all("a", href=True):
        u = urlparse(a["href"])
        if u.netloc not in ("", "ipowatch.in", "www.ipowatch.in"):
            continue
        if _DETAIL_HREF.match(u.path) and norm_key(a.get_text(" ", strip=True)) == key:
            return f"{BASE_URL}/{u.path.strip('/')}/"
    # The page's own "IPO Details" button: the company's real detail page, even
    # when its slug differs from the GMP page's (Tonbo: tonbo-imaging-india-ipo).
    for a in soup.find_all("a", href=True):
        u = urlparse(a["href"])
        if (u.netloc in ("", "ipowatch.in", "www.ipowatch.in") and _DETAIL_HREF.match(u.path)
                and a.get_text(" ", strip=True).lower() == "ipo details"):
            return f"{BASE_URL}/{u.path.strip('/')}/"
    slug = urlparse(gmp_url).path.strip("/")
    derived = re.sub(r"-ipo-gmp.*$", "-ipo", slug)
    return f"{BASE_URL}/{derived}/" if derived.endswith("-ipo") else ""


# ----------------------------------------------------------------- orchestration

def enrich_ipo(ipo: IPO, today: date, get: Fetcher,
               local: Optional[list[tuple[date, Optional[Decimal]]]] = None) -> dict:
    """Fill trend and key facts on one IPO. Returns what went wrong, if anything."""
    problems = {"trend": False, "detail": False}
    gmp_html = get(ipo.gmp_url) if ipo.gmp_url else None
    history = None
    if gmp_html and page_is_about(gmp_html, ipo.name):
        history = parse_gmp_history(gmp_html, today)
    if history is None and local:
        history = local            # IPOWatch page unreadable: use our own record
    elif history is not None and local:
        history = overlay_published(history, local)
    ipo.trend = compute_trend(history, today, ipo.gmp)
    if ipo.trend.status == "unavailable":
        problems["trend"] = True

    if gmp_html and urlparse(ipo.gmp_url).path.rstrip("/").endswith("-ipo-details"):
        detail_html = gmp_html     # 2026 redesign: one page holds the GMP history and the facts
    else:
        detail_url = find_detail_url(gmp_html, ipo.name, ipo.gmp_url) if gmp_html else ""
        detail_html = get(detail_url) if detail_url else None
    if detail_html and page_is_about(detail_html, ipo.name):
        f = parse_detail_facts(detail_html, ipo.price_max)
        ipo.lot_shares, ipo.min_invest = f["lot_shares"], f["min_invest"]
        ipo.allotment_date, ipo.listing_date = f["allotment_date"], f["listing_date"]
    else:
        problems["detail"] = True
    return problems


def enrich_dataset(ds: Dataset, today: date, get: Fetcher, workers: int = 1,
                   history_dir: Optional[str] = None,
                   only: Optional[Callable[[IPO], bool]] = None) -> None:
    """Enrich every published IPO that has its own page link (or just those
    `only` selects, e.g. the IPOs closing today for the midday update)."""
    local = load_local_history(history_dir, today) if history_dir else {}
    pool_ = [i for i in ds.published if only is None or only(i)]
    ipos = [i for i in pool_ if i.gmp_url]
    for i in pool_:
        if not i.gmp_url:
            i.trend = compute_trend(local.get(norm_key(i.name)), today, i.gmp)
    if not ipos:
        return
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(
            lambda i: enrich_ipo(i, today, get, local.get(norm_key(i.name))), ipos))
    no_trend = [i.name for i, p in zip(ipos, results) if p["trend"]]
    no_detail = [i.name for i, p in zip(ipos, results) if p["detail"]]
    no_min = [i.name for i, p in zip(ipos, results)
              if not p["detail"] and i.min_invest is None]
    if no_min:
        ds.warnings.append("Minimum investment not available for: " + ", ".join(no_min)
                           + " (not found on IPOWatch, or did not equal shares x cap price)")
    if no_trend:
        ds.warnings.append("GMP trend not updated for: " + ", ".join(no_trend)
                           + " (IPOWatch page could not be read)")
    if no_detail:
        ds.warnings.append("Lot size and key dates not updated for: " + ", ".join(no_detail)
                           + " (IPOWatch page could not be read)")


def _saved_reports(directory: str, today: date) -> list[tuple[date, dict]]:
    """Our own earlier daily datasets (oldest first), as plain JSON."""
    out = []
    for path in sorted(glob.glob(os.path.join(directory or ".", "ipo-watch-*-dataset.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError):
            continue
        d = parse_date(raw.get("run_date"))
        if d is not None and d < today:
            out.append((d, raw))
    return sorted(out, key=lambda t: t[0])


def attach_prev_subscription(ds: Dataset, directory: str, today: date) -> None:
    """Fill each published IPO's previous retail/total subscription from our
    own earlier reports. Offline and exact: these are figures we already
    published.

    The baseline is the latest earlier figure that is *different* from today's,
    so on a weekend (IPOWatch does not refresh) the report keeps showing
    Friday's move instead of a meaningless "no change". When every earlier
    figure is the same, the latest one is kept and reads as "no change"."""
    if not directory:
        return
    history: dict[str, list[tuple[date, Optional[Decimal], Optional[Decimal]]]] = {}
    for d, raw in _saved_reports(directory, today):
        for group in ("open", "upcoming"):
            for it in raw.get(group) or []:
                key = norm_key(it.get("name", ""))
                r, t = it.get("retail_sub"), it.get("total_sub")
                if key and (r is not None or t is not None):
                    history.setdefault(key, []).append(
                        (d, Decimal(r) if r is not None else None,
                         Decimal(t) if t is not None else None))
    for ipo in ds.published:
        rows = history.get(norm_key(ipo.name)) or []
        for which in ("retail", "total"):
            now = ipo.retail_sub if which == "retail" else ipo.total_sub
            pairs = [(d, (r if which == "retail" else t)) for d, r, t in rows]
            pairs = [(d, v) for d, v in pairs if v is not None]
            if not pairs or now is None:
                continue
            differing = [(d, v) for d, v in pairs if v != now]
            d, v = (differing or pairs)[-1]
            if which == "retail":
                ipo.prev_retail, ipo.prev_retail_date = v, d
            else:
                ipo.prev_total, ipo.prev_total_date = v, d


def apply_nse_listing_dates(ds: Dataset, equities: list[dict]) -> None:
    """NSE is the authority on when a share lists. Where its list shows a different
    date from IPOWatch's for an IPO we publish, use NSE's and say so plainly."""
    from .listing import nse_listing_date
    for ipo in ds.published + ds.awaiting:
        d = nse_listing_date(ipo.name, ipo.close_date, equities)
        if d and ipo.listing_date and d != ipo.listing_date:
            ds.warnings.append(f"{ipo.name}: listing date taken from NSE ({d.strftime('%d %b')}); "
                               f"{ds.gmp_source} had {ipo.listing_date.strftime('%d %b')}")
            ipo.listing_date = d
        elif d and not ipo.listing_date:
            ipo.listing_date = d


def find_awaiting(ds: Dataset, directory: str, today: date,
                  window_days: int = 14, equities: Optional[list] = None,
                  hot_only: bool = True) -> list[IPO]:
    """Closed Mainboard IPOs that have not listed yet and whose GMP is above the
    High GMP line (the user's rule, 18 Oct 2026). Allotment and listing dates
    come from our own saved reports of the IPO while it was open."""
    from .listing import load_all_results
    listed = {norm_key(r.name) for r in load_all_results(directory, today)}
    dates: dict[str, tuple[Optional[date], Optional[date]]] = {}
    for _, raw in _saved_reports(directory, today):
        for group in ("open", "upcoming"):
            for it in raw.get(group) or []:
                key = norm_key(it.get("name", ""))
                if key and (it.get("listing_date") or it.get("allotment_date")):
                    dates[key] = (parse_date(it.get("allotment_date")),
                                  parse_date(it.get("listing_date")))
    out = []
    for ipo in ds.recently_closed:
        key = norm_key(ipo.name)
        if (not ipo.close_date or not 0 < (today - ipo.close_date).days <= window_days
                or key in listed or (hot_only and not ipo.is_hot)):
            continue
        ipo.allotment_date, ipo.listing_date = dates.get(key, (ipo.allotment_date, ipo.listing_date))
        if equities:
            from .listing import nse_listing_date
            ipo.listing_date = nse_listing_date(ipo.name, ipo.close_date, equities) or ipo.listing_date
        if ipo.listing_date is not None and ipo.listing_date < today:
            continue                      # already listed; the scorecard covers it
        out.append(ipo)
    return sorted(out, key=lambda i: (i.close_date, i.name))
