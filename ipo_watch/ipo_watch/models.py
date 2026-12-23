"""Data model for a single IPO plus all number formatting / GMP maths.

Design rule: every numeric field is Optional. `None` means "we do not know",
and the renderers turn that into "Not updated" / "Not verified". Nothing in
this module ever invents, defaults, or carries forward a value.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import Optional

from .config import GMP_HIGHLIGHT_THRESHOLD_PCT, NOT_UPDATED, NOT_VERIFIED


class Board(str, Enum):
    MAINBOARD = "Mainboard"
    SME = "SME"
    UNKNOWN = "Unknown"


class Status(str, Enum):
    OPEN = "Open"
    UPCOMING = "Upcoming"
    CLOSED = "Closed"
    UNKNOWN = "Unknown"


@dataclass
class Provenance:
    """Where a number came from and when the source last refreshed it."""
    source_url: str = ""
    # IPOWatch stamps subscription and GMP at different times (rule 5.5).
    subscription_timestamp: Optional[str] = None
    gmp_timestamp: Optional[str] = None
    notes: list[str] = field(default_factory=list)


@dataclass
class Trend:
    """How the published GMP moved against the previous day IPOWatch recorded.

    Computed by us from IPOWatch's own per-IPO GMP history table (rupee
    figures only - its trend emoji and "gain" column are never read).
    status: "ok"          a previous numeric GMP exists
            "new"         history was read fine but holds no earlier number
            "unavailable" history could not be read today
    """
    status: str = "unavailable"
    prev_date: Optional[date] = None
    prev_gmp: Optional[Decimal] = None
    change: Optional[Decimal] = None
    series: list[Decimal] = field(default_factory=list)  # oldest -> newest

    @property
    def direction(self) -> Optional[str]:
        if self.status != "ok" or self.change is None:
            return None
        return "up" if self.change > 0 else "down" if self.change < 0 else "flat"

    def text(self) -> str:
        if self.status == "new":
            return "New"
        d = self.direction
        if d is None:
            return NOT_UPDATED
        arrow = {"up": "▲", "down": "▼", "flat": "▬"}[d]
        return f"{arrow} ₹{_num(abs(self.change))}"

    def vs_text(self, today: Optional[date]) -> str:
        if self.prev_date is None:
            return ""
        if today and (today - self.prev_date).days == 1:
            return "vs yesterday"
        return f"vs {_d(self.prev_date)}"


@dataclass
class IPO:
    name: str
    board: Board = Board.UNKNOWN
    status: Status = Status.UNKNOWN

    open_date: Optional[date] = None
    close_date: Optional[date] = None

    price_min: Optional[Decimal] = None
    price_max: Optional[Decimal] = None

    gmp: Optional[Decimal] = None            # rupees
    retail_sub: Optional[Decimal] = None     # times (x)
    total_sub: Optional[Decimal] = None      # times (x)

    # IPOWatch stamps each row with its own update time; kept per-row because
    # the two pages refresh independently (rule 5.5).
    row_updated: Optional[str] = None
    # True when IPOWatch printed the status itself rather than us deriving it
    # from dates. An explicit status always wins.
    status_from_page: bool = False
    gmp_as_of: Optional[date] = None          # day the GMP figure was last updated at its source

    # ---- enrichment, read from IPOWatch's own per-IPO pages (enrich.py) ----
    gmp_url: str = ""                         # the IPO's own GMP page
    trend: Optional[Trend] = None
    lot_shares: Optional[int] = None          # retail minimum lot, in shares
    min_invest: Optional[Decimal] = None      # retail minimum application, rupees
    allotment_date: Optional[date] = None
    listing_date: Optional[date] = None

    # Subscription as shown in our own previous report (enrich.attach_prev_subscription).
    # The latest *different* figure we showed (so a weekend keeps showing Friday's
    # move), with the date of that earlier report.
    prev_retail: Optional[Decimal] = None
    prev_total: Optional[Decimal] = None
    prev_retail_date: Optional[date] = None
    prev_total_date: Optional[date] = None

    prov: Provenance = field(default_factory=Provenance)
    # Set when a value existed but failed verification (rule 5.10).
    unverified_fields: set[str] = field(default_factory=set)

    # ---------- GMP maths (section 4) ----------

    @property
    def gmp_pct(self) -> Optional[Decimal]:
        """GMP % = GMP / UPPER PRICE BAND * 100, half-up to 2dp.

        Computed here and nowhere else; IPOWatch's own "estimated listing
        gain" column is deliberately never read.
        """
        if self.gmp is None or self.price_max is None or self.price_max == 0:
            return None
        raw = (Decimal(self.gmp) / Decimal(self.price_max)) * Decimal(100)
        return raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def gmp_pct_text(self) -> str:
        pct = self.gmp_pct
        if pct is None:
            return NOT_VERIFIED if "gmp" in self.unverified_fields else NOT_UPDATED
        return pct_display(pct)       # rule 5.7: GMP 0 renders as 0.00%

    @property
    def gmp_text(self) -> str:
        if self.gmp is None:
            return NOT_VERIFIED if "gmp" in self.unverified_fields else NOT_UPDATED
        return f"₹{_num(self.gmp)}"

    @property
    def is_hot(self) -> bool:
        pct = self.gmp_pct
        # Judged on the exact computed GMP %, not the rounded display: 25.4% is
        # above 25% and is flagged even though it is shown as "25%".
        return pct is not None and pct > Decimal(str(GMP_HIGHLIGHT_THRESHOLD_PCT))

    # ---------- display helpers ----------

    @property
    def price_band_text(self) -> str:
        if self.price_min is None or self.price_max is None:
            if self.price_max is not None:
                return f"{_num(self.price_max)}"
            return NOT_VERIFIED if "price" in self.unverified_fields else NOT_UPDATED
        return f"{_num(self.price_min)}–{_num(self.price_max)}"

    @property
    def trend_text(self) -> Optional[str]:
        return self.trend.text() if self.trend else None

    @property
    def min_invest_text(self) -> Optional[str]:
        """'Min ₹14,905' - only when the amount is known, else omitted."""
        if self.min_invest is None:
            return None
        return f"Min ₹{_indian(self.min_invest)}"

    @property
    def allotment_text(self) -> Optional[str]:
        return _d(self.allotment_date) if self.allotment_date else None

    @property
    def listing_text(self) -> Optional[str]:
        return _d(self.listing_date) if self.listing_date else None

    @property
    def price_display(self) -> str:
        """'₹271', or the plain 'Not updated' / 'Not verified' without a rupee sign."""
        t = self.price_band_text
        return t if t in (NOT_UPDATED, NOT_VERIFIED) else f"₹{t}"

    @property
    def date_range_text(self) -> str:
        if not self.open_date or not self.close_date:
            return NOT_VERIFIED
        return f"{_d(self.open_date)} – {_d(self.close_date)}"

    def sub_text(self, which: str) -> str:
        """Subscription display. Absent -> 'Not updated' (rule 5.6)."""
        val = self.retail_sub if which == "retail" else self.total_sub
        if val is None:
            return NOT_VERIFIED if which in self.unverified_fields else NOT_UPDATED
        return f"{_num(val)}x"

    def sub_delta(self, which: str) -> Optional[Decimal]:
        """Change in subscription against our earlier report, only when it is
        worth a reader's attention: at least 0.1x AND at least 5% of the earlier
        figure. Smaller moves are noise and show nothing. None when either
        figure is missing (never guessed)."""
        now = self.retail_sub if which == "retail" else self.total_sub
        was = self.prev_retail if which == "retail" else self.prev_total
        if now is None or was is None:
            return None
        delta = now - was
        if abs(delta) < SUB_MIN_ABS or (was != 0 and abs(delta) / was < SUB_MIN_REL):
            return None
        return delta

    def sub_change_text(self, which: str, today: Optional[date]) -> Optional[str]:
        """'▲ from 5.24x' (text report). A date is added when the earlier
        report was not yesterday's."""
        delta = self.sub_delta(which)
        if delta is None:
            return None
        now = self.retail_sub if which == "retail" else self.total_sub
        when = self.prev_retail_date if which == "retail" else self.prev_total_date
        text = f"{'▲' if delta > 0 else '▼'} from {_num(now - delta)}x"
        if when and today and (today - when).days > 1:
            text += f" on {_d(when)}"
        return text

    def sub_change_short(self, which: str) -> Optional[str]:
        """'▲ 1.9x' - the same move, compact, for the image."""
        delta = self.sub_delta(which)
        if delta is None:
            return None
        return f"{'▲' if delta > 0 else '▼'} {_num(abs(delta))}x"

    def closes_label(self, today: Optional[date]) -> Optional[str]:
        """'Closes today' / 'Closes tomorrow' for an open IPO; nothing further out."""
        if self.status != Status.OPEN or not self.close_date or not today:
            return None
        n = (self.close_date - today).days
        if n < 0:
            return None
        return "Closes today" if n == 0 else "Closes tomorrow" if n == 1 else None

    @property
    def retail_text(self) -> str:
        return self.sub_text("retail")

    @property
    def total_text(self) -> str:
        return self.sub_text("total")


SUB_MIN_ABS = Decimal("0.1")     # smallest subscription move worth showing, in times (x)
SUB_MIN_REL = Decimal("0.05")    # ...and as a share of the earlier figure


def pct_shown(p: Decimal) -> Decimal:
    """The GMP % as displayed: whole number from 10 upward (half-up), two
    decimals below 10. The value is still computed to 2dp; only the display
    is rounded (user's request, 18 Oct 2026)."""
    return p.quantize(Decimal("1"), rounding=ROUND_HALF_UP) if abs(p) >= 10 else p


def pct_display(p: Decimal) -> str:
    shown = pct_shown(p)
    return f"{shown:.0f}%" if abs(p) >= 10 else f"{shown:.2f}%"


def _num(v: Decimal) -> str:
    """Trim trailing zeros: 429.00 -> 429, 2.50 -> 2.5, 0.00 -> 0."""
    d = Decimal(v).normalize()
    if d == d.to_integral_value():
        d = d.to_integral_value()
    s = format(d, "f")
    return s


def _indian(v: Decimal) -> str:
    """Indian digit grouping: 1993765 -> 19,93,765."""
    n = str(int(Decimal(v)))
    if len(n) <= 3:
        return n
    head, tail = n[:-3], n[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def _d(d: date) -> str:
    return d.strftime("%d %b")


# ---------- tolerant scalar parsers (used by parse.py) ----------

_MONEY_RE = re.compile(r"-?\d[\d,]*\.?\d*")


def to_decimal(text: Optional[str]) -> Optional[Decimal]:
    """Pull a number out of messy cell text. Returns None, never a guess.

    '₹1,234.50' -> 1234.50 | '2.35x' -> 2.35 | '--' / 'NA' / '' -> None
    """
    if text is None:
        return None
    t = str(text).strip()
    if not t:
        return None
    low = t.lower()
    if low in {"-", "--", "---", "na", "n/a", "nil", "tbd", "to be announced", "coming soon", "not updated"}:
        return None
    m = _MONEY_RE.search(t.replace("−", "-"))
    if not m:
        return None
    try:
        return Decimal(m.group(0).replace(",", ""))
    except Exception:
        return None


_BAND_RE = re.compile(
    r"(\d[\d,]*\.?\d*)\s*(?:-|–|—|to)\s*(\d[\d,]*\.?\d*)", re.I
)


def parse_price_band(text: Optional[str]) -> tuple[Optional[Decimal], Optional[Decimal]]:
    """'₹402-429' -> (402, 429). A single number becomes the upper band."""
    if not text:
        return (None, None)
    t = str(text).replace("₹", " ").replace("Rs.", " ").replace("Rs", " ")
    m = _BAND_RE.search(t)
    if m:
        lo, hi = to_decimal(m.group(1)), to_decimal(m.group(2))
        if lo is not None and hi is not None and lo > hi:
            lo, hi = hi, lo
        # A band of zero is IPOWatch's placeholder before the price is announced
        # (Crystal Crop Protection, 12 Nov: "₹0", "TBA"), not a price.
        if hi == 0:
            return (None, None)
        return (lo, hi)
    single = to_decimal(t)
    if single == 0:
        return (None, None)
    return (None, single) if single is not None else (None, None)


_MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
_DATE_PATTERNS = [
    "%d %b %Y", "%d %B %Y", "%d-%b-%Y", "%d-%B-%Y",
    "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d",
    "%b %d, %Y", "%B %d, %Y", "%b %d %Y", "%B %d %Y",
]


def parse_date(text: Optional[str], default_year: Optional[int] = None) -> Optional[date]:
    """Tolerant date parsing across IPOWatch's several formats.

    Year-less forms ('25 Aug') are resolved against `default_year`, chosen so
    an IPO near a year boundary does not jump 12 months.
    """
    if not text:
        return None
    t = re.sub(r"\s+", " ", str(text).strip().replace(",", ", ")).strip(" ,")
    t = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", t, flags=re.I)
    t = re.sub(r"\s*,\s*", ", ", t)
    for fmt in _DATE_PATTERNS:
        try:
            return datetime.strptime(t, fmt).date()
        except ValueError:
            continue
    # Year-less: '25 Aug' / 'Aug 25'
    m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3,})\b", t)
    if not m:
        m2 = re.search(r"\b([A-Za-z]{3,})\s+(\d{1,2})\b", t)
        if m2:
            mon_txt, day_txt = m2.group(1), m2.group(2)
        else:
            return None
    else:
        day_txt, mon_txt = m.group(1), m.group(2)
    mon = mon_txt[:3].lower()
    if mon not in _MONTHS:
        return None
    year = default_year or date.today().year
    try:
        return date(year, _MONTHS.index(mon) + 1, int(day_txt))
    except ValueError:
        return None


def classify_status(ipo_open: Optional[date], ipo_close: Optional[date], today: date) -> Status:
    """Status purely from dates, so it never disagrees with the printed dates."""
    if ipo_open and ipo_close:
        if ipo_open <= today <= ipo_close:
            return Status.OPEN
        if today < ipo_open:
            return Status.UPCOMING
        return Status.CLOSED
    if ipo_open and not ipo_close:
        return Status.OPEN if ipo_open <= today else Status.UPCOMING
    if ipo_close and not ipo_open:
        # The subscription table gives only a closing date. A row there already
        # carries bid numbers, so it has opened; only the close date decides.
        return Status.CLOSED if today > ipo_close else Status.OPEN
    return Status.UNKNOWN
