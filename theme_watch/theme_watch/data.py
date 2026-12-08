"""NSE files: group member lists and daily price files (bhavcopy).

Each trading day's full price file is reduced to the few columns we use and
cached in DATA_DIR/bhav/<yyyy-mm-dd>.csv, so the first run downloads about a
year of files once and every later run adds one file.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import os
import ssl
import time
import urllib.error
import urllib.request
from typing import Dict, List, Optional, Tuple

import pandas as pd

from . import config

SERIES = {"EQ", "BE", "BZ"}


class DataError(RuntimeError):
    """A required NSE file could not be read. The run stops; nothing is guessed."""


def _ctx() -> ssl.SSLContext:
    if os.path.exists(config.CA_BUNDLE):
        return ssl.create_default_context(cafile=config.CA_BUNDLE)
    return ssl.create_default_context()


def http_get(url: str, timeout: int = 40, tries: int = 3) -> Optional[bytes]:
    """Body, or None on 404 (holiday / not published yet). Other errors retry, then raise."""
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout, context=_ctx()) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            last = e
        except Exception as e:  # network blip
            last = e
        time.sleep(3 * (attempt + 1))
    raise DataError(f"could not read {url}: {last}")


# ---------------------------------------------------------------- groups
def read_index_list(stem: str) -> List[Dict[str, str]]:
    """Rows of an NSE index member list (Company Name, Industry, Symbol, ...)."""
    path = os.path.join(config.DATA_DIR, "lists", f"{stem}.csv")
    body = http_get(config.INDEX_URL.format(name=stem))
    if body and body.lstrip().startswith(b"Company Name"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(body)
    if not os.path.exists(path):
        raise DataError(f"NSE member list {stem} unavailable")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def load_groups() -> Tuple[Dict[str, Dict], List[str]]:
    """{group name: {"kind": "Sector"|"Theme", "symbols": set}} and notes.

    Sectors come from the Industry column of the Nifty Total Market list;
    themes from NSE's own index member lists. A theme list that cannot be read
    is skipped with a note (the rest still rank); the universe list is required.
    """
    groups: Dict[str, Dict] = {}
    notes: List[str] = []
    for row in read_index_list(config.UNIVERSE_LIST):
        ind, sym = row.get("Industry", ""), row.get("Symbol", "")
        if ind and sym:
            groups.setdefault(ind, {"kind": "Sector", "symbols": set()})["symbols"].add(sym)
    for name, stem in config.THEMES.items():
        try:
            syms = {r["Symbol"] for r in read_index_list(stem) if r.get("Symbol")}
        except DataError as e:
            notes.append(f"Theme {name} skipped: {e}")
            continue
        key = name if name not in groups else f"{name} (theme)"
        groups[key] = {"kind": "Theme", "symbols": syms}
    return groups, notes


# ---------------------------------------------------------------- prices
def _bhav_path(day: dt.date) -> str:
    return os.path.join(config.DATA_DIR, "bhav", f"{day.isoformat()}.csv")


def _reduce(body: bytes, day: dt.date) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(body), skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    df["SERIES"] = df["SERIES"].astype(str).str.strip()
    df = df[df["SERIES"].isin(SERIES)]
    out = pd.DataFrame({
        "symbol": df["SYMBOL"].astype(str).str.strip(),
        "prev_close": pd.to_numeric(df["PREV_CLOSE"], errors="coerce"),
        "close": pd.to_numeric(df["CLOSE_PRICE"], errors="coerce"),
        "high": pd.to_numeric(df["HIGH_PRICE"], errors="coerce"),
        "volume": pd.to_numeric(df["TTL_TRD_QNTY"], errors="coerce"),
    })
    # A stock trading in two series that day: keep the EQ row.
    return out.drop_duplicates("symbol", keep="first")


def fetch_day(day: dt.date) -> Optional[pd.DataFrame]:
    """The reduced price file for `day`, from cache or NSE. None = no file (holiday)."""
    path = _bhav_path(day)
    if os.path.exists(path):
        return pd.read_csv(path)
    body = http_get(config.BHAV_URL.format(ddmmyyyy=day.strftime("%d%m%Y")))
    if not body or not body.lstrip().startswith(b"SYMBOL"):
        return None
    df = _reduce(body, day)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    return df


def load_history(end: dt.date, sessions: int, log=print) -> Dict[dt.date, pd.DataFrame]:
    """The last `sessions` trading days up to `end`, oldest first."""
    days: Dict[dt.date, pd.DataFrame] = {}
    day, misses, fetched = end, 0, 0
    while len(days) < sessions and misses < 30:
        if day.weekday() < 5:
            cached = os.path.exists(_bhav_path(day))
            df = fetch_day(day)
            if df is None:
                misses += 1
            else:
                days[day] = df
                misses = 0
                if not cached:
                    fetched += 1
                    time.sleep(0.4)  # polite to NSE's archive
                    if fetched % 25 == 0:
                        log(f"  downloaded {fetched} daily files (back to {day})")
        day -= dt.timedelta(days=1)
    return dict(sorted(days.items()))


def price_panel(days: Dict[dt.date, pd.DataFrame]) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """Adjusted close and high tables (dates x symbols) and corporate-action notes.

    Splits and bonuses: on the ex-date NSE's file carries an already-adjusted
    previous close. When that differs from our stored close of the day before
    by more than SPLIT_TOLERANCE, every earlier price of that stock is scaled
    by the same ratio, so a 1:5 split is not read as an 80% fall.
    """
    close = pd.DataFrame({d: df.set_index("symbol")["close"] for d, df in days.items()}).T
    high = pd.DataFrame({d: df.set_index("symbol")["high"] for d, df in days.items()}).T
    prev = pd.DataFrame({d: df.set_index("symbol")["prev_close"] for d, df in days.items()}).T
    close, high, prev = close.sort_index(), high.reindex(close.index), prev.reindex(close.index)
    notes: List[str] = []
    last_close = close.ffill().shift(1)
    ratio = prev / last_close
    jumps = ratio[(ratio - 1).abs() > config.SPLIT_TOLERANCE].stack()
    adj = pd.DataFrame(1.0, index=close.index, columns=close.columns)
    for (d, sym), r in jumps.items():
        if pd.notna(r) and r > 0:
            adj.loc[adj.index < d, sym] *= r
            notes.append(f"{sym}: prices before {d} scaled by {r:.4f} (corporate action)")
    return close * adj, high * adj, notes
