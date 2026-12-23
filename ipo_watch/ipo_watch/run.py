"""Daily Mainboard IPO Watch - end to end run.

  python -m ipo_watch.run                    # live: render IPOWatch, publish
  python -m ipo_watch.run --fixture-dir DIR  # replay saved HTML (offline test)
  python -m ipo_watch.run --dataset FILE     # render from a reviewed JSON dataset

Fails closed: if IPOWatch cannot be read, the run aborts with a non-zero exit
and writes nothing. It never emits a report built on guessed numbers.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date, datetime
from decimal import Decimal

from .config import (BASE_URL, GMP_URL, IST, OUTPUT_DIR, SOURCE_NAME, SUBSCRIPTION_URL)
from .creative import last_render_info, render_listing_png, render_png
from .enrich import (apply_nse_listing_dates, attach_prev_subscription, compute_trend, enrich_dataset,
                     find_awaiting, load_local_history)
from .fetch import FetchError, extract_page_timestamp, fetch_pages, load_fixture
from .merge import Dataset, build_dataset, norm_key
from .ipogyan import (GMP_SOURCE, IPOGYAN_URL, SourceError, add_upcoming, align_names, drop_stale_gmp, gmp_span,
                      parse_home_upcoming, parse_ipogyan)
from .models import Board, IPO, Provenance, Status, Trend, parse_date
from .parse import LayoutError, announced_counts, explicit_empty, layout_changes, parse_page
from .listing import (BHAV_URL, ListingResult, backfill_older, backfill_results, find_results, fetch_equities, get_text,
                      load_all_results, load_candidates, load_recent_results, make_bhav_getter,
                      match_symbol, parse_bhav, result_path, save_result, track_record, TrackRecord)
from .report import (build_caption, build_photo_caption, build_listing_report, build_midday_report, build_report,
                     build_weekly_report, closing_today)
from .share import build_share_page
from . import history, telegram
from .verify import check, check_listing, check_week


# "delivered" | "failed" | "not configured" - set by publish()/_midday(), read by main().
TELEGRAM_RESULT = {"status": "not configured"}
# --silent (6 Dec 2026, user: "send me only 1 copy every day"): run the whole daily pipeline and save the
# history, but send nothing to Telegram. Used by the session backup on days the 5:00 PM routine delivered.
SILENT = {"on": False}


def _log(msg: str) -> None:
    print(f"[ipo-watch] {msg}", flush=True)


def collect(fixture_dir: str | None, today: date, snapshot_dir: str | None,
            history_dir: str | None = None, enrich_only=None) -> Dataset:
    """Fetch + parse + merge into the final verified dataset."""
    gyan_fixture = os.path.join(fixture_dir, "ipogyan_sample.html") if fixture_dir else None
    if not fixture_dir or os.path.exists(gyan_fixture):
        return _collect_ipogyan(fixture_dir, today, snapshot_dir, history_dir)
    if fixture_dir:
        sub = load_fixture(SUBSCRIPTION_URL, os.path.join(fixture_dir, "sub_sample.html"))
        gmp = load_fixture(GMP_URL, os.path.join(fixture_dir, "gmp_sample.html"))
        pages, mode = {SUBSCRIPTION_URL: sub, GMP_URL: gmp}, "fixture"
    else:
        _log(f"rendering {SOURCE_NAME} pages in Chromium ...")
        pages = fetch_pages([SUBSCRIPTION_URL, GMP_URL], snapshot_dir=snapshot_dir)
        mode = "live"

    sub_page, gmp_page = pages[SUBSCRIPTION_URL], pages[GMP_URL]
    try:
        sub_rows = parse_page(sub_page.html, SUBSCRIPTION_URL, today)
        gmp_rows = parse_page(gmp_page.html, GMP_URL, today)
    except LayoutError as exc:
        raise FetchError(str(exc)) from exc
    _log(f"parsed {len(sub_rows)} subscription rows, {len(gmp_rows)} GMP rows")
    both_empty = check_pages(sub_page.html, gmp_page.html, sub_rows, gmp_rows)

    if not both_empty and (not sub_rows or not gmp_rows) and not _empty_sub_with_gmp(
            sub_page.html, sub_rows, gmp_rows):
        for name, page in (("subscription", sub_page), ("GMP", gmp_page)):
            _log(f"diagnostic: {name} page served {len(page.html)} bytes, {_page_peek(page.html)}")
        which = "either IPOWatch page" if not sub_rows and not gmp_rows else (
            "IPOWatch's subscription page" if not sub_rows else "IPOWatch's GMP page")
        raise FetchError(
            f"No IPO rows parsed from {which}. The page layout has probably changed, "
            "or IPOWatch served a reduced page (seen from GitHub's runners on 18 Oct "
            "after a 403). Nothing is published from half the data; recalibrate "
            "ipo_watch/parse.py against a fresh snapshot if the layout changed."
        )

    ds = build_dataset(
        sub_rows, gmp_rows, today,
        sub_ts=extract_page_timestamp(sub_page.html),
        gmp_ts=extract_page_timestamp(gmp_page.html),
        generated_at=datetime.now(IST),
        source_mode=mode,
    )
    if both_empty:
        ds.warnings.append("IPOWatch's pages currently list no IPOs at all (both say their list is "
                           "empty), so there is nothing to show")
    if not fixture_dir:
        ds.layout_notes = _layout_notes(sub_page.html, gmp_page.html)
        for n in ds.layout_notes:
            _log(f"LAYOUT CHANGE: {n}")
    _log(f"open={len(ds.open_ipos)} upcoming={len(ds.upcoming_ipos)} "
         f"closed_retained={len(ds.recently_closed)} sme_excluded={len(ds.excluded_sme)}")

    if not fixture_dir:
        enrich_dataset(ds, today, _page_getter(snapshot_dir), history_dir=history_dir,
                       only=enrich_only)
        shown = sum(1 for i in ds.published if i.trend and i.trend.status in ("ok", "new"))
        _log(f"enriched: GMP trend for {shown}/{len(ds.published)} IPOs, "
             f"lot size for {sum(1 for i in ds.published if i.min_invest)}, "
             f"key dates for {sum(1 for i in ds.published if i.allotment_date or i.listing_date)}")
    if history_dir:
        attach_prev_subscription(ds, history_dir, today)
        ds.track_record = track_record(load_all_results(history_dir, today))
        nse = [] if fixture_dir else (fetch_equities() or [])
        ds.awaiting = find_awaiting(ds, history_dir, today, equities=nse)
        apply_nse_listing_dates(ds, nse)
        if ds.awaiting:
            _log(f"closed, awaiting listing (GMP above the High GMP line): "
                 f"{', '.join(i.name for i in ds.awaiting)}")
        ds.recent_listings = load_recent_results(history_dir, today)
        if ds.recent_listings:
            _log(f"recently listed: {', '.join(r.name for r in ds.recent_listings)}")
    return ds


def _collect_ipogyan(fixture_dir, today: date, snapshot_dir, history_dir) -> Dataset:
    """IPO list, GMP and dates from IPOGyan; Retail / Total subscription from IPOWatch."""
    if fixture_dir:
        sub_page = load_fixture(SUBSCRIPTION_URL, os.path.join(fixture_dir, "sub_sample.html"))
        gmp_page = load_fixture(IPOGYAN_URL, os.path.join(fixture_dir, "ipogyan_sample.html"))
        mode = "fixture"
    else:
        _log(f"reading {SOURCE_NAME} (subscription) and {GMP_SOURCE} (GMP) ...")
        sub_page = fetch_pages([SUBSCRIPTION_URL], snapshot_dir=snapshot_dir)[SUBSCRIPTION_URL]
        gmp_page = fetch_pages([IPOGYAN_URL], snapshot_dir=snapshot_dir)[IPOGYAN_URL]
        mode = "live"
    try:
        sub_rows = parse_page(sub_page.html, SUBSCRIPTION_URL, today)
        gmp_rows = parse_ipogyan(gmp_page.html, today)
    except (LayoutError, SourceError) as exc:
        raise FetchError(str(exc)) from exc
    _log(f"parsed {len(sub_rows)} subscription rows, {len(gmp_rows)} IPOGyan rows")
    announced = announced_counts(sub_page.html)["open"]
    if announced is not None and announced != len(sub_rows):
        raise FetchError(f"IPOWatch's subscription page says {announced} open IPOs but "
                         f"{len(sub_rows)} were read - nothing published")

    earlier: list[str] = []
    local = load_local_history(history_dir, today) if history_dir else {}
    if history_dir:
        earlier = _earlier_names(history_dir, today)
    stale = drop_stale_gmp(gmp_rows, today)
    notes = align_names(gmp_rows, sub_rows, earlier)
    home = _home_upcoming(fixture_dir, today, snapshot_dir)
    notes += add_upcoming(gmp_rows, home, today)
    # IPOWatch's subscription cards say nothing reliable about SME; a name we already know is SME stays out quietly.
    sme = {norm_key(r.name) for r in [*gmp_rows, *home] if r.board == Board.SME} | (
        _earlier_sme(history_dir) if history_dir else set())
    for row in sub_rows:
        if norm_key(row.name) in sme:
            row.board = Board.SME

    ds = build_dataset(sub_rows, gmp_rows, today, sub_ts=extract_page_timestamp(sub_page.html),
                       generated_at=datetime.now(IST), source_mode=mode)
    ds.gmp_source = GMP_SOURCE
    ds.gmp_timestamp = gmp_span(ds.published)
    ds.warnings += notes
    shown = {i.name for i in ds.published}
    old = [s for s in stale if s.split(" (last")[0] in shown]
    if old:
        ds.warnings.append("GMP not shown because it is out of date: " + ", ".join(old))
    _log(f"open={len(ds.open_ipos)} upcoming={len(ds.upcoming_ipos)} "
         f"closed_retained={len(ds.recently_closed)} sme_excluded={len(ds.excluded_sme)}; "
         f"GMP for {sum(1 for i in ds.published if i.gmp is not None)}/{len(ds.published)}, "
         f"updated {ds.gmp_timestamp or 'never'}")

    trend_history = load_local_history(history_dir, today, gmp_source=GMP_SOURCE) if history_dir else {}
    for ipo in ds.published:
        past = trend_history.get(norm_key(ipo.name))
        # No earlier figure from this source: say nothing rather than "new" (it is only new to us).
        ipo.trend = compute_trend(past, today, ipo.gmp) if past else None
    if history_dir:
        attach_prev_subscription(ds, history_dir, today)
        ds.track_record = track_record(load_all_results(history_dir, today))
        nse = [] if fixture_dir else (fetch_equities() or [])
        ds.awaiting = find_awaiting(ds, history_dir, today, equities=nse)
        apply_nse_listing_dates(ds, nse)
        if ds.awaiting:
            _log(f"closed, awaiting listing (GMP above the High GMP line): "
                 f"{', '.join(i.name for i in ds.awaiting)}")
        ds.recent_listings = load_recent_results(history_dir, today)
        if ds.recent_listings:
            _log(f"recently listed: {', '.join(r.name for r in ds.recent_listings)}")
    return ds


def _home_upcoming(fixture_dir, today: date, snapshot_dir) -> list[IPO]:
    """IPOWatch's upcoming strip. Best-effort: the report still goes out without it."""
    url = BASE_URL.rstrip("/") + "/"
    try:
        if fixture_dir:
            path = os.path.join(fixture_dir, "home_sample.html")
            if not os.path.exists(path):
                return []
            html = load_fixture(url, path).html
        else:
            html = get_text(url) or ""        # plain read: the home page has no tables to render
        found = parse_home_upcoming(html, today)
        _log(f"IPOWatch upcoming strip: {len(found)} dated IPOs")
        return found
    except Exception as exc:  # noqa: BLE001
        _log(f"could not read IPOWatch's upcoming list ({type(exc).__name__}: {exc})")
        return []


def _earlier_sme(directory: str) -> set[str]:
    out: set[str] = set()
    for f in sorted((f for f in (os.listdir(directory) if os.path.isdir(directory) else [])
                     if f.endswith("-dataset.json")), reverse=True)[:30]:
            try:
                with open(os.path.join(directory, f), encoding="utf-8") as fh:
                    out |= {norm_key(n) for n in json.load(fh).get("excluded_sme") or []}
            except (OSError, ValueError):
                continue
    return out


def _earlier_names(directory: str, today: date) -> list[str]:
    """Names used in our saved reports of the last few weeks, newest first."""
    names: dict[str, None] = {}
    files = sorted((f for f in os.listdir(directory) if f.endswith("-dataset.json")), reverse=True) \
        if os.path.isdir(directory) else []
    for f in files[:30]:
        try:
            with open(os.path.join(directory, f), encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError):
            continue
        for group in ("open", "upcoming", "awaiting"):
            for it in raw.get(group) or []:
                names.setdefault(it.get("name", ""), None)
    return [n for n in names if n]


def _empty_sub_with_gmp(sub_html: str, sub_rows: list, gmp_rows: list) -> bool:
    """New layout: IPOs that are upcoming but not yet open have a GMP row and no
    subscription card. That is fine only if the subscription page itself says it
    has no open IPOs."""
    return not sub_rows and bool(gmp_rows) and explicit_empty(sub_html, "subscription")


def check_pages(sub_html: str, gmp_html: str, sub_rows: list, gmp_rows: list) -> bool:
    """Cross-checks for IPOWatch's JavaScript pages (8 Nov 2026 redesign).

    Each page announces how many IPOs it shows ("Tracking 2 open IPOs", "2 IPO s
    tracked"); the rows we read must match, or part of the list is hidden (paging,
    a half-loaded page) and nothing is published. Returns True when BOTH pages say
    their list is empty - an honest "nothing to show" day. The old layout announces
    no counts, so none of this applies to it."""
    n_sub, n_gmp = announced_counts(sub_html), announced_counts(gmp_html)
    if n_sub["open"] is not None and n_sub["open"] != len(sub_rows):
        raise FetchError(f"IPOWatch's subscription page says {n_sub['open']} open IPOs but "
                         f"{len(sub_rows)} were read - nothing published")
    if n_gmp["tracked"] is not None and n_gmp["tracked"] != len(gmp_rows):
        raise FetchError(f"IPOWatch's GMP page says {n_gmp['tracked']} IPOs tracked but "
                         f"{len(gmp_rows)} were read (paging?) - nothing published")
    if sub_rows and not gmp_rows:
        raise FetchError("IPOWatch's subscription page shows open IPOs but its GMP page lists "
                         "none - the pages disagree, nothing published")
    # 6 Dec 2026: GitHub's runner was served a cut-down subscription page (0 rows and none of the
    # usual "Tracking N open IPOs" line) while the GMP page listed open IPOs, and the run delivered a
    # report full of "Not updated". A real page always announces its count, so a page with no rows and
    # no announcement is treated as cut down: nothing is published. (An explicit "0 open IPOs" with
    # open IPOs on the GMP page still gives an honest "Not updated" report.)
    open_on_gmp = [r for r in gmp_rows if r.status == Status.OPEN and r.board != Board.SME]
    if open_on_gmp and not sub_rows and n_sub["open"] is None:
        raise FetchError(f"IPOWatch's subscription page showed no rows and no count while its GMP page lists "
                         f"{len(open_on_gmp)} open Mainboard IPO(s) - looks like a cut-down page, nothing published")
    return (not sub_rows and not gmp_rows and explicit_empty(sub_html, "subscription")
            and explicit_empty(gmp_html, "gmp"))


def _page_peek(html: str) -> str:
    """Title, table count and the first words of visible text: enough to tell a
    bot-check or cut-down page from the real one when a run aborts."""
    import re
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = " ".join(re.sub(r"<[^>]+>", " ", text).split())
    return (f"title={' '.join(title.group(1).split())[:80]!r}, tables={html.lower().count('<table')}, "
            f"text starts: {text[:260]!r}")


LAYOUT_FILE = os.path.join(os.path.dirname(__file__), "..", "fixtures", "layout_fingerprint.json")


def _layout_notes(sub_html: str, gmp_html: str) -> list[str]:
    """Canary: compare IPOWatch's table headings with the saved fingerprint.
    Never raises and never changes the report - it only tells the operator."""
    try:
        with open(LAYOUT_FILE, encoding="utf-8") as fh:
            exp = json.load(fh)
    except (OSError, ValueError):
        return []
    return (layout_changes(sub_html, exp.get("subscription", []), "subscription page")
            + layout_changes(gmp_html, exp.get("gmp", []), "GMP page"))


ENRICH_BUDGET_S = 300      # all per-IPO pages together; the run never waits longer
ENRICH_TIMEOUT_S = 30      # one request


def _page_getter(snapshot_dir: str | None, budget_s: float = ENRICH_BUDGET_S):
    """url -> html for the per-IPO pages. Retries a few times, gives up for
    good once the overall time budget is spent, and never raises: the extras
    are best-effort and must not delay or break the daily report."""
    deadline = time.monotonic() + budget_s
    state = {"announced": False}

    def get(url: str) -> str | None:
        for attempt in (1, 2, 3):
            left = deadline - time.monotonic()
            if left <= 1:
                if not state["announced"]:
                    state["announced"] = True
                    _log(f"enrich: {budget_s:.0f}s time budget used up - skipping the rest")
                return None
            try:
                return fetch_pages([url], snapshot_dir=snapshot_dir,
                                   timeout=min(ENRICH_TIMEOUT_S, left), attempts=1)[url].html
            except Exception as exc:  # noqa: BLE001
                if attempt == 3:
                    _log(f"enrich: could not read {url}: {exc}")
                else:
                    time.sleep(min(1.5 * attempt, max(0.0, left - 1)))
        return None
    return get


def dataset_to_json(ds: Dataset) -> dict:
    def one(i: IPO) -> dict:
        return {
            "name": i.name, "board": i.board.value, "status": i.status.value,
            "open_date": i.open_date.isoformat() if i.open_date else None,
            "close_date": i.close_date.isoformat() if i.close_date else None,
            "price_min": str(i.price_min) if i.price_min is not None else None,
            "price_max": str(i.price_max) if i.price_max is not None else None,
            "gmp": str(i.gmp) if i.gmp is not None else None,
            "gmp_pct": str(i.gmp_pct) if i.gmp_pct is not None else None,
            "retail_sub": str(i.retail_sub) if i.retail_sub is not None else None,
            "total_sub": str(i.total_sub) if i.total_sub is not None else None,
            "unverified": sorted(i.unverified_fields),
            "gmp_url": i.gmp_url or None,
            "trend": ({
                "status": i.trend.status,
                "prev_date": i.trend.prev_date.isoformat() if i.trend.prev_date else None,
                "prev_gmp": str(i.trend.prev_gmp) if i.trend.prev_gmp is not None else None,
                "change": str(i.trend.change) if i.trend.change is not None else None,
                "series": [str(x) for x in i.trend.series],
            } if i.trend else None),
            "lot_shares": i.lot_shares,
            "min_invest": str(i.min_invest) if i.min_invest is not None else None,
            "allotment_date": i.allotment_date.isoformat() if i.allotment_date else None,
            "gmp_as_of": i.gmp_as_of.isoformat() if i.gmp_as_of else None,
            "listing_date": i.listing_date.isoformat() if i.listing_date else None,
            "prev_retail": str(i.prev_retail) if i.prev_retail is not None else None,
            "prev_total": str(i.prev_total) if i.prev_total is not None else None,
            "prev_retail_date": i.prev_retail_date.isoformat() if i.prev_retail_date else None,
            "prev_total_date": i.prev_total_date.isoformat() if i.prev_total_date else None,
        }
    return {
        "run_date": ds.run_date.isoformat() if ds.run_date else None,
        "generated_at": ds.generated_at.isoformat() if ds.generated_at else None,
        "source": SOURCE_NAME, "source_mode": ds.source_mode, "gmp_source": ds.gmp_source,
        "subscription_timestamp": ds.subscription_timestamp,
        "gmp_timestamp": ds.gmp_timestamp,
        "open": [one(i) for i in ds.open_ipos],
        "upcoming": [one(i) for i in ds.upcoming_ipos],
        "recently_closed_internal": [one(i) for i in ds.recently_closed],
        "excluded_sme": ds.excluded_sme,
        "recent_listings": [r.to_dict() for r in ds.recent_listings],
        "track_record": ds.track_record.to_dict() if ds.track_record else None,
        "layout_notes": ds.layout_notes,
        "awaiting": [one(i) for i in ds.awaiting],
        "warnings": ds.warnings,
        "conflicts": [c.__dict__ for c in ds.conflicts],
    }


def dataset_from_json(path: str) -> Dataset:
    """Rebuild a Dataset from reviewed JSON, for re-rendering without refetching."""
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)

    def dec_in(src: dict, k: str):
        return Decimal(src[k]) if src.get(k) is not None else None

    def one(d: dict, status: Status) -> IPO:
        dec = lambda k: dec_in(d, k)  # noqa: E731
        ipo = IPO(
            name=d["name"], board=Board.MAINBOARD, status=status,
            open_date=parse_date(d.get("open_date")), close_date=parse_date(d.get("close_date")),
            price_min=dec("price_min"), price_max=dec("price_max"),
            gmp=dec("gmp"), retail_sub=dec("retail_sub"), total_sub=dec("total_sub"),
            prov=Provenance(source_url=SOURCE_NAME),
        )
        ipo.unverified_fields = set(d.get("unverified") or [])
        ipo.gmp_url = d.get("gmp_url") or ""
        t = d.get("trend")
        if t:
            ipo.trend = Trend(
                status=t["status"], prev_date=parse_date(t.get("prev_date")),
                prev_gmp=dec_in(t, "prev_gmp"), change=dec_in(t, "change"),
                series=[Decimal(x) for x in t.get("series") or []])
        ipo.lot_shares = d.get("lot_shares")
        ipo.min_invest = dec("min_invest")
        ipo.allotment_date = parse_date(d.get("allotment_date"))
        ipo.listing_date = parse_date(d.get("listing_date"))
        ipo.gmp_as_of = parse_date(d.get("gmp_as_of"))
        ipo.prev_retail, ipo.prev_total = dec("prev_retail"), dec("prev_total")
        ipo.prev_retail_date = parse_date(d.get("prev_retail_date"))
        ipo.prev_total_date = parse_date(d.get("prev_total_date"))
        return ipo

    ds = Dataset(
        open_ipos=[one(d, Status.OPEN) for d in raw.get("open", [])],
        upcoming_ipos=[one(d, Status.UPCOMING) for d in raw.get("upcoming", [])],
        excluded_sme=raw.get("excluded_sme", []),
        recent_listings=[ListingResult.from_dict(x) for x in raw.get("recent_listings", [])],
        track_record=TrackRecord.from_dict(raw["track_record"]) if raw.get("track_record") else None,
        layout_notes=raw.get("layout_notes", []),
        awaiting=[one(d, Status.CLOSED) for d in raw.get("awaiting", [])],
        recently_closed=[one(d, Status.CLOSED) for d in raw.get("recently_closed_internal", [])],
        warnings=raw.get("warnings", []),
        subscription_timestamp=raw.get("subscription_timestamp"),
        gmp_timestamp=raw.get("gmp_timestamp"),
        run_date=parse_date(raw.get("run_date")) or date.today(),
        generated_at=datetime.now(IST),
        source_mode=raw.get("source_mode", "dataset"),
        gmp_source=raw.get("gmp_source", "IPOWatch"),
    )
    return ds


def publish(ds: Dataset, outdir: str) -> dict[str, str]:
    """Write text, caption, dataset and the verified PNG. Returns the paths."""
    os.makedirs(outdir, exist_ok=True)
    stamp = (ds.run_date or date.today()).strftime("%Y-%m-%d")

    paths = {
        "report":  os.path.join(outdir, f"ipo-watch-{stamp}.txt"),
        "dataset": os.path.join(outdir, f"ipo-watch-{stamp}-dataset.json"),
        "image":   os.path.join(outdir, f"ipo-watch-{stamp}.png"),
    }

    with open(paths["report"], "w", encoding="utf-8") as fh:
        fh.write(build_report(ds))
    with open(paths["dataset"], "w", encoding="utf-8") as fh:
        json.dump(dataset_to_json(ds), fh, indent=2, ensure_ascii=False)

    # Render, verify against the dataset, and re-render once on mismatch.
    for attempt in (1, 2):
        _, rendered = render_png(ds, paths["image"])
        info = last_render_info()
        bad = check(ds, rendered, strip_rows=info["listings"])
        if not bad:
            _log(f"image data check passed ({len(rendered)} figures verified); "
                 f"{info['width']}x{info['height']} px, layout tier {info['tier']}"
                 + (f", {info['listings']} recently-listed row(s) in the image" if info["listings"] else
                    (", recently-listed left to the text (no room at 4:5)"
                     if ds.recent_listings else "")))
            break
        _log(f"image data check FAILED on attempt {attempt}:")
        for m in bad:
            _log(f"   - {m}")
        if attempt == 2:
            raise SystemExit("Image does not match the verified dataset; not publishing.")

    paths["share"] = build_share_page(
        ds, os.path.basename(paths["image"]), os.path.join(outdir, "share.html"))

    # Telegram is an additional delivery channel, not a data-accuracy control.
    # A Telegram outage must never be reported the same way as a bad number,
    # so failures here are logged plainly and never change the run's exit code.
    if SILENT["on"]:
        TELEGRAM_RESULT["status"] = "skipped"
        _log("telegram  -> skipped (silent run: report saved, nothing sent)")
    elif telegram.configured():
        try:
            telegram.send_report(paths["image"], build_report(ds), caption=build_photo_caption(ds),
                                 copy_caption=build_caption(ds, whatsapp=True), send_full_report=False)
            TELEGRAM_RESULT["status"] = "delivered"
            _log("telegram  -> delivered")
        except telegram.TelegramError as exc:
            TELEGRAM_RESULT["status"] = "failed"
            _log(f"telegram  -> FAILED: {exc}")
    else:
        _log("telegram  -> not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset)")

    return paths


def _midday(ds: Dataset, outdir: str) -> int:
    """Send the closing-day update, or say plainly that there is nothing to send."""
    text = build_midday_report(ds)
    if text is None:
        _log("midday: no Mainboard IPO closes today - nothing to send")
        return 0
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"ipo-watch-{ds.run_date:%Y-%m-%d}-midday.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if telegram.configured():
        try:
            telegram.send_text(text)
            TELEGRAM_RESULT["status"] = "delivered"
            _log("telegram  -> delivered (midday)")
        except telegram.TelegramError as exc:
            TELEGRAM_RESULT["status"] = "failed"
            _log(f"telegram  -> FAILED: {exc}")
    else:
        _log("telegram  -> not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset)")
    print("\n" + "=" * 62 + "\n" + text + "=" * 62)
    _log(f"midday   -> {path} ({len(closing_today(ds))} IPO(s) closing today)")
    return 0


LISTING_POLL_S = 60          # NSE publishes the day's prices some time after the close
LISTING_POLL_MAX_S = 30 * 60


def _listing_mode(args, today: date) -> int:
    """Evening scorecard for IPOs we reported on that listed on NSE today."""
    outdir = args.outdir
    candidates = load_candidates(outdir, today)
    equities = fetch_equities()
    if not equities:
        reason = "NSE's equity list could not be read"
        _log(f"ABORTED: {reason}")
        _alert(_failure_text(today, reason))
        return 2
    def due_today(eqs):
        return [c for c in candidates
                if (eq := match_symbol(c, eqs)) and eq["listing_date"] == today]

    # IPOWatch told us when each IPO lists; NSE's own list of securities can lag
    # the listing day. Keep re-reading it (within the same 30 minute window the
    # price file gets) rather than concluding "nothing lists today".
    expected = [c for c in candidates if c.listing_date == today]
    listing_today = due_today(equities)
    waited_eq = 0
    while expected and not listing_today and waited_eq < LISTING_POLL_MAX_S:
        _log(f"listing: {', '.join(c.name for c in expected)} due today per IPOWatch but not yet "
             "on NSE's list - waiting")
        time.sleep(LISTING_POLL_S)
        waited_eq += LISTING_POLL_S
        equities = fetch_equities() or equities
        listing_today = due_today(equities)
    if not listing_today and expected:
        names = ", ".join(c.name for c in expected)
        _log(f"listing: {names} still not on NSE's list - will retry tomorrow with --date {today}")
        if telegram.configured():
            try:
                telegram.send_text(f"🏁 {names} was due to list today, but NSE's data for it is not out "
                                   "yet. The listing scorecard will follow as soon as it is.")
            except telegram.TelegramError:
                pass
        return 0
    if not listing_today:
        _log("listing: none of the IPOs we reported on lists on NSE today - nothing to send")
        return 0
    _log(f"listing: {', '.join(c.name for c in listing_today)} listed on NSE today")

    url = BHAV_URL.format(d=today.strftime("%d%m%Y"))
    waited, text = 0, get_text(url)
    while text is None and waited < LISTING_POLL_MAX_S:
        _log(f"listing: NSE has not published {today:%d %b} prices yet - waiting")
        time.sleep(LISTING_POLL_S)
        waited += LISTING_POLL_S
        text = get_text(url)
    if text is None:
        reason = f"NSE had not published the {today:%d %b} price file after {waited // 60} minutes"
        _log(f"ABORTED: {reason}")
        _alert(_failure_text(today, reason))
        return 2
    todays = parse_bhav(text)
    other = make_bhav_getter()
    results = [r for r in find_results(candidates, equities,
                                       lambda d: todays if d == today else other(d))
               if r.listing_date == today]
    if not args.force:
        results = [r for r in results if not os.path.exists(result_path(outdir, r))]
    if not results:
        _log("listing: nothing new to send (already sent, or the listing could not be matched safely)")
        return 0

    report = build_listing_report(results, today)
    os.makedirs(outdir, exist_ok=True)
    png = os.path.join(outdir, f"ipo-watch-listing-{today:%Y-%m-%d}.png")
    txt = os.path.join(outdir, f"ipo-watch-listing-{today:%Y-%m-%d}.txt")
    for attempt in (1, 2):
        _, rendered = render_listing_png(results, today, png)
        bad = check_listing(results, rendered)
        if not bad:
            _log(f"listing image check passed ({len(rendered)} figures verified)")
            break
        _log(f"listing image check FAILED on attempt {attempt}: " + "; ".join(str(m) for m in bad))
        if attempt == 2:
            _alert(_failure_text(today, "the listing card did not match the data; not published"))
            raise SystemExit("Listing image does not match the data; not publishing.")
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write(report)

    status = "not configured"
    if telegram.configured():
        try:
            telegram.send_report(png, report, caption=f"🏁 Listing scorecard — {today:%d %b %Y}")
            status = "delivered"
            _log("telegram  -> delivered (listing)")
        except telegram.TelegramError as exc:
            status = "failed"
            _log(f"telegram  -> FAILED: {exc}")
    else:
        _log("telegram  -> not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset)")
    if status != "failed":                      # a failed send is retried by the next run
        for r in results:
            save_result(outdir, r)
    print("\n" + "=" * 62 + "\n" + report + "=" * 62)
    _log(f"listing  -> {txt}")
    return 3 if (args.fail_on_telegram_error and status == "failed") else 0


def _backfill_mode(args, today: date) -> int:
    """Save a result for every past listing of an IPO we reported. Sends nothing."""
    equities = fetch_equities()
    if not equities:
        _log("backfill: NSE's equity list could not be read")
        return 2
    bhav = make_bhav_getter()
    new = backfill_results(args.outdir, today, equities, bhav)
    try:
        sub = fetch_pages([SUBSCRIPTION_URL])[SUBSCRIPTION_URL]
        new += backfill_older(args.outdir, today, equities, bhav,
                              parse_page(sub.html, SUBSCRIPTION_URL, today))
    except Exception as exc:  # noqa: BLE001
        _log(f"backfill: could not top up from IPOWatch's older IPOs ({exc})")
    for r in new:
        _log(f"backfill: saved {r.name} ({r.symbol}) listed {r.listing_date:%d %b} "
             f"gain {r.listing_gain_text}"
             + (f", GMP said {r.last_gmp_pct}%" if r.last_gmp_pct is not None else ", no GMP on record"))
    _log(f"backfill: {len(new)} new, {len(load_all_results(args.outdir, today))} listings on record")
    return 0


def _week_mode(args, today: date) -> int:
    """Week-Ahead card: a calendar of opens, last days to apply, allotments and listings for the next 7 days.

    Built from the latest saved dataset (so every date already went through the daily checks), drawn, read
    back and verified like every image. Sends the picture plus a tap-to-copy block."""
    from .creative import render_week_png
    from .weekahead import week_ahead, week_text
    files = sorted(f for f in os.listdir(args.outdir) if f.endswith("-dataset.json")
                   and f[len("ipo-watch-"):len("ipo-watch-") + 10] <= today.isoformat()) \
        if os.path.isdir(args.outdir) else []
    if not files:
        _log("week: no saved daily report to build from - nothing to send")
        return 0
    ds = dataset_from_json(os.path.join(args.outdir, files[-1]))
    closed = []
    try:                                  # recently closed IPOs: dates only (owner's call, 6 Dec 2026)
        nse = fetch_equities() or []
        closed = find_awaiting(ds, args.outdir, today, window_days=7, equities=nse, hot_only=False)
    except Exception as exc:  # noqa: BLE001  best-effort: the card is still useful without them
        _log(f"week: could not add recently closed IPOs ({type(exc).__name__}: {exc})")
    wa = week_ahead(ds, today, closed)
    if not wa.days:
        _log("week: no Mainboard IPO dates fall in the next 7 days - nothing to send")
        return 0
    png = os.path.join(args.outdir, f"ipo-watch-week-{today:%Y-%m-%d}.png")
    txt = os.path.join(args.outdir, f"ipo-watch-week-{today:%Y-%m-%d}.txt")
    for attempt in (1, 2):
        _, rendered = render_week_png(wa, today, png)
        bad = check_week(wa, rendered)
        if not bad:
            _log(f"week image check passed ({len(rendered)} figures verified); built from {files[-1]}")
            break
        _log(f"week image check FAILED on attempt {attempt}: " + "; ".join(str(m) for m in bad))
        if attempt == 2:
            _alert(_failure_text(today, "the Week-Ahead card did not match the data; not published"))
            raise SystemExit("Week-Ahead image does not match the data; not publishing.")
    block = week_text(wa)
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write(block)
    status = "not configured"
    if SILENT["on"]:
        status = "skipped"
        _log("telegram  -> skipped (silent run)")
    elif telegram.configured():
        try:
            telegram.send_report(png, block, caption=f"📅 Week Ahead · {wa.title}", copy_caption=block,
                                 send_full_report=False)
            status = "delivered"
            _log("telegram  -> delivered (week ahead)")
        except telegram.TelegramError as exc:
            status = "failed"
            _log(f"telegram  -> FAILED: {exc}")
    else:
        _log("telegram  -> not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset)")
    print("\n" + "=" * 62 + "\n" + block + "\n" + "=" * 62)
    _log(f"week     -> {png}")
    return 3 if (args.fail_on_telegram_error and status == "failed") else 0


def _weekly_mode(args, today: date) -> int:
    """Sunday wrap: this week's listings plus what is coming up."""
    listed = [r for r in load_all_results(args.outdir, today) if 0 <= (today - r.listing_date).days <= 6]
    listed.sort(key=lambda r: (r.listing_date, r.name))
    files = sorted(f for f in os.listdir(args.outdir) if f.endswith("-dataset.json")
                   and f[len("ipo-watch-"):len("ipo-watch-") + 10] <= today.isoformat()) \
        if os.path.isdir(args.outdir) else []
    ds = dataset_from_json(os.path.join(args.outdir, files[-1])) if files else None
    text = build_weekly_report(today, listed, ds,
                               track_record(load_all_results(args.outdir, today)))
    path = os.path.join(args.outdir, f"ipo-watch-{today:%Y-%m-%d}-weekly.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    status = "not configured"
    if telegram.configured():
        try:
            telegram.send_text(text)
            status = "delivered"
            _log("telegram  -> delivered (weekly)")
        except telegram.TelegramError as exc:
            status = "failed"
            _log(f"telegram  -> FAILED: {exc}")
    else:
        _log("telegram  -> not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset)")
    print("\n" + "=" * 62 + "\n" + text + "=" * 62)
    _log(f"weekly   -> {path}")
    return 3 if (args.fail_on_telegram_error and status == "failed") else 0


def _alert(msg: str) -> None:
    """Tell the user on Telegram that today's run failed. Never raises."""
    if SILENT["on"] or not telegram.configured():
        return
    try:
        telegram.send_alert(msg)
        _log("telegram  -> failure notice sent")
    except telegram.TelegramError as exc:
        _log(f"telegram  -> failure notice FAILED: {exc}")


def _failure_text(today: date, reason: str) -> str:
    return (f"⚠️ IPO Watch could not run on {today.strftime('%d %b %Y')}.\n"
            "No report was sent and no numbers were guessed.\n\n"
            f"Reason: {reason}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Daily Mainboard IPO Watch")
    ap.add_argument("--fixture-dir", help="replay saved IPOWatch HTML instead of fetching")
    ap.add_argument("--dataset", help="render from an existing reviewed dataset JSON")
    ap.add_argument("--outdir", default=OUTPUT_DIR)
    ap.add_argument("--date", help="override run date (YYYY-MM-DD)")
    ap.add_argument("--fail-on-telegram-error", action="store_true",
                    help="exit 3 if Telegram is configured but delivery failed (for CI, so the "
                         "failure is visible instead of only logged)")
    ap.add_argument("--mode", choices=("daily", "midday", "listing", "weekly", "week", "backfill"),
                    default="daily",
                    help="midday = short text update for IPOs closing today (no image); "
                         "listing = evening scorecard for IPOs that listed on NSE today; "
                         "weekly = Sunday wrap (text); "
                         "week = Week-Ahead calendar card (image) for the next 7 days; "
                         "backfill = save past listing results for the GMP track record (sends nothing)")
    ap.add_argument("--force", action="store_true",
                    help="listing mode: send again even if already sent")
    ap.add_argument("--silent", action="store_true",
                    help="daily mode: do everything and save the history, but send nothing to Telegram")
    args = ap.parse_args(argv)
    SILENT["on"] = bool(args.silent and args.mode == "daily")

    today = date.fromisoformat(args.date) if args.date else datetime.now(IST).date()

    # IPOWATCH_NO_HISTORY=1 switches the history branch off entirely (the test suite sets it, so a test
    # run can never write into the real saved reports).
    live = not (args.fixture_dir or args.dataset or os.environ.get("IPOWATCH_NO_HISTORY"))
    if live:
        history.restore(args.outdir, _log)            # a fresh machine gets the saved reports back
    rc = _dispatch(args, today)
    if live and rc == 0 and args.mode != "midday" and (telegram.configured() or SILENT["on"]):
        history.save(args.outdir, _log)               # only after a real run, never a dry one
    return rc


def _dispatch(args, today: date) -> int:
    if args.mode in ("weekly", "backfill", "week"):
        try:
            return {"weekly": _weekly_mode, "backfill": _backfill_mode, "week": _week_mode}[args.mode](args, today)
        except Exception as exc:  # noqa: BLE001
            if args.mode == "weekly":
                _alert(_failure_text(today, f"weekly wrap: unexpected error ({type(exc).__name__}: {exc})"))
            raise

    if args.mode == "listing":
        try:
            return _listing_mode(args, today)
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001
            _alert(_failure_text(today, f"unexpected error ({type(exc).__name__}: {exc})"))
            raise

    try:
        if args.dataset:
            ds = dataset_from_json(args.dataset)
            ds.run_date = today if args.date else ds.run_date
        else:
            ds = collect(args.fixture_dir, today,
                         snapshot_dir=os.path.join(args.outdir, "snapshots"),
                         history_dir=args.outdir,
                         enrich_only=((lambda i: i.close_date == today)
                                      if args.mode == "midday" else None))
    except FetchError as exc:
        _log(f"ABORTED: {exc}")
        _log("No report written. Nothing is ever published from unverified data.")
        _alert(_failure_text(today, str(exc)))
        return 2
    except Exception as exc:  # noqa: BLE001
        _alert(_failure_text(today, f"unexpected error ({type(exc).__name__}: {exc})"))
        raise

    if args.mode == "midday":
        rc = _midday(ds, args.outdir)
        return 3 if (args.fail_on_telegram_error and TELEGRAM_RESULT["status"] == "failed") else rc

    try:
        paths = publish(ds, args.outdir)
    except SystemExit as exc:
        _alert(_failure_text(today, str(exc.code)))
        raise
    except Exception as exc:  # noqa: BLE001
        _alert(_failure_text(today, f"unexpected error ({type(exc).__name__}: {exc})"))
        raise
    print("\n" + "=" * 62 + "\n" + build_report(ds) + "=" * 62)
    for k, v in paths.items():
        _log(f"{k:8s} -> {v}")
    if args.fail_on_telegram_error and TELEGRAM_RESULT["status"] == "failed":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
