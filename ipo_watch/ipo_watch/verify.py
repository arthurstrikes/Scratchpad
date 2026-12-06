"""IMAGE DATA == FINAL VERIFIED DATA (spec section 7).

Builds the map of figures the creative *should* show straight from the
dataset, then diffs it against what was actually read back out of the
rendered DOM. Any mismatch fails the run; the caller re-renders rather than
publishing an image that disagrees with the report.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .listing import strip_listings
from .merge import Dataset, leader, rank_by_gmp
from .report import glance_text, image_more_text, image_rows


@dataclass
class Mismatch:
    key: str
    expected: str
    actual: str

    def __str__(self) -> str:
        return f"{self.key}: expected {self.expected!r}, image shows {self.actual!r}"


def expected_map(ds: Dataset, strip_rows: Optional[int] = None) -> dict[str, str]:
    """The single source of truth for what the image must display."""
    out: dict[str, str] = {"glance": glance_text(ds)}
    tr = ds.track_record
    if tr:
        out["trk.title"] = tr.title
        out["trk.gain"], out["trk.up"] = tr.gain_text, tr.up_text
        if tr.day1_text:
            out["trk.day1"] = tr.day1_text
        if tr.acc_text:
            out["trk.acc"] = tr.acc_text
    for n, ipo in enumerate(ds.awaiting):
        k = f"aw{n}"
        out.update({f"{k}.name": ipo.name, f"{k}.gmppct": ipo.gmp_pct_text, f"{k}.gmp": ipo.gmp_text,
                    f"{k}.closed": f"Closed {ipo.close_date.strftime('%d %b')}",
                    f"{k}.price": ipo.price_display,
                    f"{k}.retail": ipo.retail_text, f"{k}.total": ipo.total_text})
        if ipo.listing_text:
            out[f"{k}.list"] = ipo.listing_text

    def extras(k: str, ipo, is_open: bool) -> None:
        # Mirrors exactly what creative._row draws, from the same properties.
        if ipo.trend_text is not None:
            out[f"{k}.trend"] = ipo.trend_text
        if ipo.min_invest_text:
            out[f"{k}.min"] = ipo.min_invest_text
        if is_open:
            for which in ("retail", "total"):
                chg = ipo.sub_change_short(which)
                if chg:
                    out[f"{k}.{which}_chg"] = chg
            closes = ipo.closes_label(ds.run_date)
            if closes:
                out[f"{k}.closes"] = closes
        if ipo.listing_text:
            out[f"{k}.list"] = ipo.listing_text

    shown_open, shown_up, hidden = image_rows(ds)
    if hidden:
        out["more"] = image_more_text(hidden)
    for idx, ipo in enumerate(shown_open):
        k = f"ipo{idx}"
        extras(k, ipo, True)
        out[f"{k}.name"] = ipo.name
        out[f"{k}.gmp"] = ipo.gmp_text
        out[f"{k}.gmppct"] = ipo.gmp_pct_text
        out[f"{k}.dates"] = ipo.date_range_text
        out[f"{k}.price"] = ipo.price_display
        out[f"{k}.retail"] = ipo.retail_text
        out[f"{k}.total"] = ipo.total_text
    for n, ipo in enumerate(shown_up):
        k = f"ipo{len(shown_open) + n}"
        extras(k, ipo, False)
        out[f"{k}.name"] = ipo.name
        out[f"{k}.gmp"] = ipo.gmp_text
        out[f"{k}.gmppct"] = ipo.gmp_pct_text
        out[f"{k}.dates"] = ipo.date_range_text
        out[f"{k}.price"] = ipo.price_display

    out.update(expected_strip_map(strip_listings(ds.recent_listings, ds.run_date)[:strip_rows]))

    ranked = rank_by_gmp(ds)
    top_gmp = next((i for i in ranked if i.gmp_pct is not None), None)
    top_ret, top_tot = leader(ds, "retail_sub"), leader(ds, "total_sub")
    for key, ipo, val in (
        ("lead_gmp", top_gmp, top_gmp.gmp_pct_text if top_gmp else None),
        ("lead_ret", top_ret, top_ret.retail_text if top_ret else None),
        ("lead_tot", top_tot, top_tot.total_text if top_tot else None),
    ):
        if ipo is not None:
            out[f"{key}.name"] = ipo.name
            out[f"{key}.val"] = val
    return out


def _norm(s: str) -> str:
    # The DOM collapses whitespace and normalises dashes; compare on that basis.
    return " ".join(str(s).split()).replace("–", "–").replace("—", "–")


def check(ds: Dataset, rendered: dict[str, str], strip_rows: Optional[int] = None) -> list[Mismatch]:
    exp = expected_map(ds, strip_rows)
    bad: list[Mismatch] = []
    for key, want in exp.items():
        got = rendered.get(key)
        if got is None:
            bad.append(Mismatch(key, want, "<missing from image>"))
        elif _norm(got) != _norm(want):
            bad.append(Mismatch(key, want, got))
    for key in rendered:
        if key not in exp:
            bad.append(Mismatch(key, "<not in dataset>", rendered[key]))
    return bad


def expected_listing_map(results: list) -> dict[str, str]:
    """What the listing-day card must display, from the same properties it paints."""
    from .listing import listing_glance_text
    out: dict[str, str] = {"glance": listing_glance_text(results)} if results else {}
    for i, r in enumerate(results):
        k = f"l{i}"
        out.update({f"{k}.name": r.name, f"{k}.symbol": r.symbol, f"{k}.issue": r.issue_text,
                    f"{k}.open": r.open_text, f"{k}.close": r.close_text,
                    f"{k}.gain": r.listing_gain_text, f"{k}.day1": r.day1_text})
        if r.gmp_said_text:
            out[f"{k}.gmp"] = r.gmp_said_text
        if r.gap_text:
            out[f"{k}.gap"] = r.gap_text
    return out


def expected_strip_map(results: list) -> dict[str, str]:
    """The slim 'Recently listed' rows in the daily image."""
    out: dict[str, str] = {}
    for i, r in enumerate(results):
        k = f"rl{i}"
        out.update({f"{k}.name": r.name, f"{k}.date": r.listing_date.strftime("%d %b"),
                    f"{k}.gain": r.listing_gain_text, f"{k}.day1": r.day1_text})
        if r.gmp_said_pct_text:
            out[f"{k}.gmp"] = r.gmp_said_pct_text
    return out


def check_week(wa, rendered: dict[str, str]) -> list[Mismatch]:
    from .weekahead import expected_week_map
    exp = expected_week_map(wa)
    bad = [Mismatch(k, w, rendered.get(k, "<missing from image>"))
           for k, w in exp.items() if _norm(rendered.get(k, "\0")) != _norm(w)]
    bad += [Mismatch(k, "<not in dataset>", v) for k, v in rendered.items() if k not in exp]
    return bad


def check_listing(results: list, rendered: dict[str, str]) -> list[Mismatch]:
    exp = expected_listing_map(results)
    bad = [Mismatch(k, w, rendered.get(k, "<missing from image>"))
           for k, w in exp.items() if _norm(rendered.get(k, "\0")) != _norm(w)]
    bad += [Mismatch(k, "<not in dataset>", v) for k, v in rendered.items() if k not in exp]
    return bad
