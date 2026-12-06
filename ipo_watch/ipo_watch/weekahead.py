"""The Week-Ahead card (6 Dec 2026): what an applicant needs to do, and by when, in the next 7 days.

A calendar of dates only, built from the latest saved dataset, so every date already went through the
daily checks. It lists the same IPOs the daily report may publish (open, upcoming, and closed ones awaiting
listing with GMP above the High GMP line); nothing about closed IPOs below that line is added.

Four kinds of day matter to someone applying: it opens, it is the LAST DAY to apply, allotment, listing.
`week_ahead()` builds the structure once; the text, the picture and `verify.check_week` all read from it, so
what is drawn is checked against exactly what the data says.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .merge import Dataset

KIND_ORDER = ("open", "close", "allot", "list")
KIND_LABEL = {"open": "Opens", "close": "Last day to apply", "allot": "Allotment", "list": "Listing"}
WA_LIMIT = 1000


@dataclass
class Event:
    kind: str
    name: str
    detail: str = ""            # price band and minimum amount, for Opens / Last day to apply

    @property
    def label(self) -> str:
        return KIND_LABEL[self.kind]


@dataclass
class WeekAhead:
    start: date
    end: date
    days: list = field(default_factory=list)     # [(date, [Event, ...]), ...] only days that have events

    @property
    def title(self) -> str:
        return f"{self.start.strftime('%d %b')} – {self.end.strftime('%d %b %Y')}"

    @property
    def event_count(self) -> int:
        return sum(len(evs) for _, evs in self.days)


def day_label(d: date) -> str:
    return d.strftime("%a %d %b")


def week_ahead(ds: Dataset, today: date) -> WeekAhead:
    start, end = today + timedelta(days=1), today + timedelta(days=7)
    by_day: dict[date, list[Event]] = {}
    for ipo in [*ds.open_ipos, *ds.upcoming_ipos, *ds.awaiting]:
        for kind, when in (("open", ipo.open_date), ("close", ipo.close_date),
                           ("allot", ipo.allotment_date), ("list", ipo.listing_date)):
            if not when or not (start <= when <= end):
                continue
            detail = ""
            if kind in ("open", "close"):
                detail = ipo.price_display + (f" · {ipo.min_invest_text}" if ipo.min_invest_text else "")
            by_day.setdefault(when, []).append(Event(kind, ipo.name, detail))
    days = []
    for d in sorted(by_day):
        evs = sorted(by_day[d], key=lambda e: (KIND_ORDER.index(e.kind), e.name))
        days.append((d, evs))
    return WeekAhead(start, end, days)


def week_text(wa: WeekAhead) -> str:
    """WhatsApp-ready block (bold with *stars*), kept under the caption limit."""
    head = f"*📅 WEEK AHEAD · {wa.title}*"
    tail = "_Dates from IPOWatch (NSE's date wins for listings) and can change. Not investment advice._"
    out, used, shown_days = [head, ""], len(head) + len(tail) + 4, 0
    for d, evs in wa.days:
        block = [f"*{day_label(d)}*"]
        for e in evs:
            if e.kind in ("allot", "list"):
                continue
            block.append(f"• {e.label}: {e.name}" + (f" — {e.detail}" if e.detail else ""))
        for kind in ("allot", "list"):              # allotment and listing lines are grouped to save room
            names = [e.name for e in evs if e.kind == kind]
            if names:
                block.append(f"• {KIND_LABEL[kind]}: {', '.join(names)}")
        size = sum(len(x) + 1 for x in block) + 1
        if used + size + 30 > WA_LIMIT:
            break
        out += block + [""]
        used += size
        shown_days += 1
    if shown_days < len(wa.days):
        out.append(f"+{len(wa.days) - shown_days} more day(s) in the image")
        out.append("")
    return "\n".join(out + [tail])


def expected_week_map(wa: WeekAhead) -> dict[str, str]:
    """What the picture must display, read from the same structure it is drawn from."""
    out = {"wk.title": wa.title}
    for i, (d, evs) in enumerate(wa.days):
        out[f"d{i}.day"] = day_label(d)
        for j, e in enumerate(evs):
            k = f"d{i}e{j}"
            out[f"{k}.kind"] = e.label
            out[f"{k}.name"] = e.name
            if e.detail:
                out[f"{k}.detail"] = e.detail
    return out
