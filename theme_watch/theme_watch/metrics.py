"""Stock and group strength figures. All computed by us from NSE closing prices.

Per stock, on each date:
  above_dma  close above its 50-day simple average (needs 50 sessions)
  near_high  close within NEAR_HIGH_PCT of the highest high of the last 252 sessions
  rs         relative-strength rating 1-99: the stock's weighted 3/6/9/12-month
             return (last quarter counted double) ranked against every stock we track
Per group:
  pct_above, pct_near  share of members with data that pass, in %
  median_rs            median member RS rating
  score                average of the group's percentile on those three
  rank                 1 = strongest
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from . import config

WINDOWS = ((63, 2.0), (126, 1.0), (189, 1.0), (252, 1.0))


def stock_frames(close: pd.DataFrame, high: pd.DataFrame, universe: set) -> Dict[str, pd.DataFrame]:
    cols = [c for c in close.columns if c in universe]
    close, high = close[cols], high[cols]
    sma = close.rolling(config.DMA, min_periods=config.DMA).mean()
    above = (close > sma).where(sma.notna())
    hi = high.rolling(252, min_periods=config.DMA).max()
    near = (close >= hi * (1 - config.NEAR_HIGH_PCT / 100)).where(hi.notna())

    num = pd.DataFrame(0.0, index=close.index, columns=cols)
    den = pd.DataFrame(0.0, index=close.index, columns=cols)
    for n, w in WINDOWS:
        ret = close / close.shift(n) - 1
        num += ret.fillna(0) * w
        den += ret.notna() * w
    # Needs at least the 3-month window; weights of missing longer windows drop out.
    raw = (num / den).where(close.shift(63).notna())
    rs = raw.rank(axis=1, pct=True).mul(98).add(1).round()
    return {"close": close, "above": above, "near": near, "rs": rs}


@dataclass
class GroupRow:
    name: str
    kind: str
    members: int
    counted: int
    pct_above: float
    pct_near: float
    median_rs: float
    score: float = 0.0
    rank: int = 0


def group_table(frames: Dict[str, pd.DataFrame], groups: Dict[str, Dict], day) -> pd.DataFrame:
    above, near, rs = (frames[k].loc[day] for k in ("above", "near", "rs"))
    rows = []
    for name, g in groups.items():
        syms = [s for s in g["symbols"] if s in above.index]
        a, n, r = above[syms].dropna(), near[syms].dropna(), rs[syms].dropna()
        counted = int(min(len(a), len(n), len(r)))
        if counted < config.MIN_STOCKS:
            continue
        rows.append({"name": name, "kind": g["kind"], "members": len(g["symbols"]),
                     "counted": counted, "pct_above": 100 * a.mean(),
                     "pct_near": 100 * n.mean(), "median_rs": float(r.median())})
    df = pd.DataFrame(rows).set_index("name")
    pcts = df[["pct_above", "pct_near", "median_rs"]].rank(pct=True)
    df["score"] = pcts.mean(axis=1)
    df["rank"] = df["score"].rank(ascending=False, method="min").astype(int)
    return df.sort_values(["rank", "name"])


def verdict(places_up: Optional[int]) -> str:
    if places_up is None:
        return "New"
    if places_up >= config.VERDICT_PLACES:
        return "Improving"
    if places_up <= -config.VERDICT_PLACES:
        return "Weakening"
    return "Steady"


def steam(delta_pts: Optional[float]) -> str:
    if delta_pts is None:
        return "Not updated"
    if delta_pts >= config.STEAM_PTS:
        return "Building"
    if delta_pts <= -config.STEAM_PTS:
        return "Fading"
    return "Holding"


def build(frames, groups) -> Dict:
    """Today's ranked table joined with 5-sessions-ago and 2-sessions-ago figures."""
    dates = list(frames["close"].index)
    if len(dates) < config.LOOKBACK + 1:
        raise ValueError("not enough sessions for the 5-session comparison")
    today, back, back2 = dates[-1], dates[-1 - config.LOOKBACK], dates[-3]
    now = group_table(frames, groups, today)
    then = group_table(frames, groups, back)
    two = group_table(frames, groups, back2)
    out = now.copy()
    out["rank_then"] = then["rank"].reindex(out.index)
    out["above_then"] = then["pct_above"].reindex(out.index)
    out["near_then"] = then["pct_near"].reindex(out.index)
    out["above_2ago"] = two["pct_above"].reindex(out.index)
    out["places_up"] = out["rank_then"] - out["rank"]
    out["verdict"] = [verdict(None if pd.isna(p) else int(p)) for p in out["places_up"]]
    out["steam"] = [steam(None if pd.isna(b) else a - b)
                    for a, b in zip(out["pct_above"], out["above_2ago"])]
    return {"table": out, "today": today, "back": back, "back2": back2, "groups_ranked": len(out)}
