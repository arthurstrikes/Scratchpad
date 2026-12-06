"""The Week-Ahead card (6 Dec 2026): what an applicant needs to do, and by when, in the next 7 days.

A calendar of dates only, built from the latest saved dataset, so every date already went through the
daily checks. It lists the IPOs the daily report may publish (open, upcoming, closed ones awaiting listing
with GMP above the High GMP line) PLUS, for dates only, Mainboard IPOs that closed in the last 7 days and
have not listed yet (owner's call, 6 Dec: applicants need their allotment and listing days); no GMP and no
subscription figures are shown for those.

`week_ahead()` builds the structure once; the text, the picture and `verify.check_week` all read from it, so
what is drawn is checked against exactly what the data says.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .merge import Dataset

KIND_ORDER = ("close", "open", "allot", "list")        # the deadline first: it is what people act on
KIND_LABEL = {"open": "Opens", "close": "Last day to apply", "allot": "Allotment", "list": "Listing"}
INLINE_KINDS = ("allot", "list")                        # no price detail: names run on one line
WA_LIMIT = 1000


@dataclass
class Event:
    kind: str
    name: str
    detail: str = ""            # price band and minimum amount, for Opens / Last day to apply


@dataclass
class Group:
    kind: str
    events: list = field(default_factory=list)

    @property
    def label(self) -> str:
        return KIND_LABEL[self.kind]


@dataclass
class Day:
    date: date
    groups: list = field(default_factory=list)
    tag: str = ""                                       # "Tomorrow" for the next day


@dataclass
class WeekAhead:
    start: date
    end: date
    days: list = field(default_factory=list)

    @property
    def title(self) -> str:
        return f"{self.start.strftime('%d %b')} – {self.end.strftime('%d %b %Y')}"

    def count(self, kind: str) -> int:
        return sum(len(g.events) for d in self.days for g in d.groups if g.kind == kind)

    @property
    def event_count(self) -> int:
        return sum(len(g.events) for d in self.days for g in d.groups)

    @property
    def glance(self) -> str:
        c, o, a, l = (self.count(k) for k in ("close", "open", "allot", "list"))
        return (f"{c} last day{'s' if c != 1 else ''} to apply · {o} open{'s' if o != 1 else 'ing'} · "
                f"{a} allotment{'s' if a != 1 else ''} · {l} listing{'s' if l != 1 else ''}").replace("1 openings", "1 opening")


def week_ahead(ds: Dataset, today: date, closed=()) -> WeekAhead:
    """`closed` = IPOs that closed recently and have not listed (dates recovered by enrich.find_awaiting)."""
    start, end = today + timedelta(days=1), today + timedelta(days=7)
    by_day: dict[date, dict[str, list[Event]]] = {}
    seen: set[tuple[str, str, date]] = set()

    def add(ipo, kinds):
        for kind, when in (("open", ipo.open_date), ("close", ipo.close_date),
                           ("allot", ipo.allotment_date), ("list", ipo.listing_date)):
            if kind not in kinds or not when or not (start <= when <= end) or (ipo.name, kind, when) in seen:
                continue
            seen.add((ipo.name, kind, when))
            detail = ""
            if kind in ("open", "close"):
                detail = ipo.price_display + (f" · {ipo.min_invest_text}" if ipo.min_invest_text else "")
            by_day.setdefault(when, {}).setdefault(kind, []).append(Event(kind, ipo.name, detail))

    for ipo in [*ds.open_ipos, *ds.upcoming_ipos, *ds.awaiting]:
        add(ipo, KIND_ORDER)
    for ipo in closed:                                   # dates only, nothing else about them
        add(ipo, INLINE_KINDS)

    days = []
    for d in sorted(by_day):
        groups = [Group(k, sorted(by_day[d][k], key=lambda e: e.name)) for k in KIND_ORDER if k in by_day[d]]
        days.append(Day(d, groups, "Tomorrow" if d == start else ""))
    return WeekAhead(start, end, days)


def week_text(wa: WeekAhead) -> str:
    """WhatsApp-ready block (bold with *stars*), kept under the caption limit."""
    head = f"*📅 WEEK AHEAD · {wa.title}*"
    tail = "_Dates from IPOWatch (NSE's date wins for listings) and can change. Not investment advice._"
    out, used, shown = [head, wa.glance, ""], len(head) + len(wa.glance) + len(tail) + 5, 0
    for day in wa.days:
        title = day.date.strftime("%a %d %b") + (" (tomorrow)" if day.tag else "")
        block = [f"*{title}*"]
        for g in day.groups:
            if g.kind in INLINE_KINDS:
                block.append(f"• {g.label}: {', '.join(e.name for e in g.events)}")
            else:
                block += [f"• {g.label}: {e.name} — {e.detail}" for e in g.events]
        size = sum(len(x) + 1 for x in block) + 1
        if used + size + 30 > WA_LIMIT:
            break
        out += block + [""]
        used += size
        shown += 1
    if shown < len(wa.days):
        out += [f"+{len(wa.days) - shown} more day(s) in the image", ""]
    return "\n".join(out + [tail])


def expected_week_map(wa: WeekAhead) -> dict[str, str]:
    """What the picture must display, read from the same structure it is drawn from."""
    out = {"wk.title": wa.title, "wk.glance": wa.glance}
    for i, day in enumerate(wa.days):
        out[f"d{i}.dow"] = day.date.strftime("%a")
        out[f"d{i}.date"] = day.date.strftime("%d")
        out[f"d{i}.mon"] = day.date.strftime("%b")
        if day.tag:
            out[f"d{i}.tag"] = day.tag
        for g, grp in enumerate(day.groups):
            out[f"d{i}g{g}.kind"] = grp.label
            for j, e in enumerate(grp.events):
                k = f"d{i}g{g}e{j}"
                out[f"{k}.name"] = e.name
                if e.detail:
                    out[f"{k}.detail"] = e.detail
    return out
