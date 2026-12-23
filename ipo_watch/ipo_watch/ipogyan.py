"""The IPO list and GMP from IPOGyan (https://ipogyan.in/), from 23 Dec 2026.

IPOWatch removed its GMP page after SEBI's GMP advisory, and the owner asked for GMP from another source.
IPOGyan was chosen because its terms only forbid scraping that puts "undue load" on the site (we read one
page per run). Its GMP is typed in by hand there, so every figure carries its own "updated on" time, and a
figure older than MAX_GMP_AGE_DAYS is not shown. IPOWatch is still read for Retail / Total subscription.
See docs/GMP_SOURCES.md for the other sites looked at and why they are not used.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from bs4 import BeautifulSoup

from .merge import norm_key
from .models import Board, IPO, Provenance, _MONTHS, to_decimal

IPOGYAN_URL = "https://ipogyan.in/"
GMP_SOURCE = "IPOGyan"
HEADINGS = ["name", "gmp", "sub", "price", "ipo size", "lot", "open", "close", "allot", "listing", "updated on"]
MAX_GMP_AGE_DAYS = 3
MIN_ROWS = 5
# A retail application is one lot of about Rs 15,000. Anything far from that means the lot or price was
# entered wrongly, and no minimum is shown.
MIN_APPLY, MAX_APPLY = Decimal(10000), Decimal(20000)


class SourceError(Exception):
    """The page is not the page we know how to read."""


def _clean(t: str) -> str:
    return " ".join((t or "").split())


def _near(day: int, month_txt: str, today: date) -> Optional[date]:
    """'22 Dec' carries no year: take the year that puts the date closest to today."""
    mon = month_txt[:3].lower()
    if mon not in _MONTHS:
        return None
    month = _MONTHS.index(mon) + 1
    options = []
    for year in (today.year - 1, today.year, today.year + 1):
        try:
            options.append(date(year, month, day))
        except ValueError:
            pass
    return min(options, key=lambda d: abs((d - today).days)) if options else None


def _day(txt: str, today: date) -> Optional[date]:
    m = re.match(r"^\s*(\d{1,2})\s+([A-Za-z]{3,})", txt or "")
    return _near(int(m.group(1)), m.group(2), today) if m else None


def _rupees(txt: str) -> Optional[Decimal]:
    """The first rupee figure: 'Rs275 ( 51.02% )' -> 275. Their percentage is never used."""
    m = re.match(r"^\s*₹\s*(-?[\d,]*\.?\d+)", txt or "")
    return Decimal(m.group(1).replace(",", "")) if m else None


def parse_ipogyan(html: str, today: date) -> list[IPO]:
    soup = BeautifulSoup(html, "lxml")
    table = None
    for t in soup.find_all("table"):
        first = t.find("tr")
        if first is None:
            continue
        head = [_clean(c.get_text(" ", strip=True)).lower().replace("-", " ") for c in first.find_all(["th", "td"])]
        if head[:len(HEADINGS)] == HEADINGS:
            table = t
            break
    if table is None:
        raise SourceError("IPOGyan's table headings are not the ones we know - nothing published")

    out: list[IPO] = []
    for row in table.find_all("tr")[1:]:
        cells = row.find_all(["td", "th"])
        if len(cells) < len(HEADINGS):
            continue
        link = cells[0].find("a")
        badge_box = cells[0].find("div")
        badges = [_clean(s.get_text()) for s in badge_box.find_all("span")] if badge_box else []
        if link is None or not badges:
            raise SourceError("an IPOGyan row has no name or type badge - nothing published")
        name = _clean(link.get_text(" ", strip=True))
        if badges[0] == "IPO":
            board = Board.MAINBOARD
        elif badges[0] == "SME":
            board = Board.SME
        else:
            raise SourceError(f"unrecognised IPO type {badges[0]!r} for {name!r} on IPOGyan - nothing published")
        txt = [_clean(c.get_text(" ", strip=True)) for c in cells]
        cap = to_decimal(txt[3]) if txt[3].startswith("₹") else None
        lot = int(txt[5].replace(",", "")) if re.fullmatch(r"[\d,]+", txt[5]) else None
        ipo = IPO(name=name, board=board, price_max=cap,
                  open_date=_day(txt[6], today), close_date=_day(txt[7], today),
                  allotment_date=_day(txt[8], today), listing_date=_day(txt[9], today),
                  lot_shares=lot, prov=Provenance(source_url=IPOGYAN_URL))
        if lot and cap and MIN_APPLY <= lot * cap <= MAX_APPLY:
            ipo.min_invest = lot * cap
        stamp = re.match(r"^(\d{1,2})\s+([A-Za-z]{3,})", txt[10])
        gmp = _rupees(txt[1])
        if gmp is not None and stamp:
            ipo.gmp_as_of = _near(int(stamp.group(1)), stamp.group(2), today)
            ipo.gmp = gmp
            ipo.row_updated = txt[10]
        out.append(ipo)
    if len(out) < MIN_ROWS:
        raise SourceError(f"IPOGyan showed only {len(out)} rows - looks cut down, nothing published")
    return out


def drop_stale_gmp(rows: list[IPO], today: date) -> list[str]:
    """Blank any GMP not updated in the last MAX_GMP_AGE_DAYS; returns the names (recent IPOs only)."""
    stale = []
    for r in rows:
        if r.gmp is None or r.gmp_as_of is None:
            continue
        if today - r.gmp_as_of > timedelta(days=MAX_GMP_AGE_DAYS) or r.gmp_as_of > today:
            if r.close_date is None or r.close_date >= today:
                stale.append(f"{r.name} (last updated {r.gmp_as_of:%d %b})")
            r.gmp, r.gmp_as_of, r.row_updated = None, None, None
    return stale


def _one_match(name: str, pool: list[str]) -> Optional[str]:
    """The name in `pool` for the same company: exact key first, else a unique prefix either way."""
    key = norm_key(name)
    if not key:
        return None
    exact = [p for p in pool if norm_key(p) == key]
    if exact:
        return exact[0]
    near = {norm_key(p): p for p in pool
            if len(norm_key(p)) >= 8 and (key.startswith(norm_key(p)) or norm_key(p).startswith(key))}
    return next(iter(near.values())) if len(near) == 1 else None


def align_names(rows: list[IPO], sub_rows: list[IPO], earlier_names: list[str]) -> list[str]:
    """Give each IPOGyan row the name we already use (IPOWatch's subscription card, else our earlier
    reports), so subscription figures merge and history carries over. Where IPOWatch's card disagrees on
    price band or dates, the card wins and the difference is returned as a note."""
    notes: list[str] = []
    recent = [r for r in rows]
    by_sub = {}
    for s in sub_rows:
        m = _one_match(s.name, [r.name for r in recent])
        if m:
            by_sub[m] = s
    for r in recent:
        s = by_sub.get(r.name)
        if s is None:
            r.name = _one_match(r.name, earlier_names) or r.name
            continue
        r.name = s.name
        if s.price_max is not None:
            if r.price_max is not None and r.price_max != s.price_max:
                notes.append(f"{r.name}: price band taken from IPOWatch (IPOGyan showed ₹{r.price_max})")
                r.min_invest = None
            r.price_min, r.price_max = s.price_min, s.price_max
            if r.lot_shares and MIN_APPLY <= r.lot_shares * r.price_max <= MAX_APPLY:
                r.min_invest = r.lot_shares * r.price_max
        for attr in ("open_date", "close_date"):
            if getattr(s, attr) is not None:
                setattr(r, attr, getattr(s, attr))
    return notes


def gmp_span(ipos: list[IPO]) -> Optional[str]:
    """'22 Dec' or '17 Dec to 22 Dec': how old the GMP figures on show are."""
    days = sorted({i.gmp_as_of for i in ipos if i.gmp is not None and i.gmp_as_of})
    if not days:
        return None
    return f"{days[0]:%d %b}" if len(days) == 1 else f"{days[0]:%d %b} to {days[-1]:%d %b}"


def parse_home_upcoming(html: str, today: date) -> list[IPO]:
    """IPOWatch's home page "Upcoming IPOs" strip (name, dates, price band, board). IPOGyan lists upcoming
    IPOs late, so these fill the gap; they carry no GMP. Entries with no dates or an unknown board are skipped."""
    soup = BeautifulSoup(html, "lxml")
    out: dict[str, IPO] = {}
    for item in soup.select("#upcoming-strip .ipo-strip-item"):
        part = {k: item.select_one(sel) for k, sel in
                (("name", ".is-name"), ("dates", ".is-dates"), ("price", ".is-price"), ("board", ".badge"))}
        if any(v is None for v in part.values()):
            continue
        name, dates, price, badge = (_clean(part[k].get_text(" ", strip=True)) for k in ("name", "dates", "price", "board"))
        low = badge.lower()
        board = Board.MAINBOARD if low == "mainboard" else (Board.SME if "sme" in low or "emerge" in low else None)
        sides = re.split(r"\s*[–—-]\s*", dates)
        if board is None or len(sides) != 2:
            continue
        opens, closes = _day(sides[0], today), _day(sides[1], today)
        if not opens or not closes:
            continue
        band = [Decimal(x.replace(",", "")) for x in re.findall(r"₹\s*([\d,]*\.?\d+)", price)]
        out[name] = IPO(name=name, board=board, open_date=opens, close_date=closes,
                        price_min=min(band) if len(band) > 1 else None, price_max=max(band) if band else None,
                        prov=Provenance(source_url="https://ipowatch.in/"))
    return list(out.values())


def add_upcoming(rows: list[IPO], home: list[IPO], today: date) -> list[str]:
    """Fill missing price bands from IPOWatch's strip and add the upcoming IPOs IPOGyan does not list yet."""
    notes: list[str] = []
    for h in home:
        if h.open_date <= today:
            continue
        m = _one_match(h.name, [r.name for r in rows])
        if m is None:
            rows.append(h)
            continue
        r = next(x for x in rows if x.name == m)
        if h.price_max is None:
            continue
        if r.price_max is not None and r.price_max != h.price_max:
            notes.append(f"{r.name}: price band taken from IPOWatch (IPOGyan showed ₹{r.price_max})")
            r.min_invest = None
        r.price_min, r.price_max = h.price_min, h.price_max
    return notes
