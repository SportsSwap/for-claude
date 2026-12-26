"""Momentum threshold cross: NQ minutes (cut at 31 Dec 2025, read inside the logged unlock) -> bars.

Bars cover the whole trading day the CFD trades, like a TradingView MNQ1! chart with extended hours: the day runs
18:00 - 17:00 New York (minutes in the 17:00 hour are dropped, as the futures have no trading then). 15-minute,
1-hour and 4-hour bars are anchored at 18:00 New York; the daily bar is the whole 18:00 - 17:00 day.
Declaration: results/research_bots/momentum_cross/DECLARATION.md (NQ/MNQ only after the 2026-12-26 addendum).
"""
import datetime as dt
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402,F401

NY = "America/New_York"
DAY_MIN = 1380                       # 18:00 .. 16:59 New York (23 hours)
TFS = (15, 60, 240, DAY_MIN)
TF_NAME = {15: "15m", 60: "1h", 240: "4h", DAY_MIN: "1D"}
LAST_DAY = dt.date(2025, 12, 31).toordinal()
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")          # 00:00 New York, 1 Jan 2026
GAP_NS = 5 * 86400 * 10 ** 9
NQ_FILE = Path(os.environ.get("MOMX_NQ", "/tmp/claude-0/s/721108676186/scratchpad/r5m/USATECHIDXUSD_1m_to2025.parquet"))
SCR = Path(os.environ.get("MOMX_SCR", "/tmp/claude-0/s/721108676186/scratchpad/momx"))


def load_nq():
    """Dukascopy USATECHIDXUSD minutes, Dec 2012 - 31 Dec 2025 (the round-5 copy, already cut before it was written),
    read inside the lab's logged unlock (needs LAB_UNLOCK=final_test)."""
    from lab.guard import unlock
    with unlock("final_test"):
        m = pd.read_parquet(NQ_FILE)
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    m = m[m["ts_event"] < CUT].sort_values("ts_event").reset_index(drop=True)
    return m[["ts_event", "open", "high", "low", "close"]]


def _reduce(key, o, h, l, c, t):
    st = np.r_[0, np.flatnonzero(key[1:] != key[:-1]) + 1]
    en = np.r_[st[1:], len(key)] - 1
    return st, en, o[st], np.maximum.reduceat(h, st), np.minimum.reduceat(l, st), c[en], t[en]


def bars_from_minutes(m, tf):
    """Minutes -> tf-minute bars anchored at 18:00 New York. Columns day (ordinal of the session day), slot,
    o, h, l, c, t_close (UTC ns: last minute + 1 minute)."""
    ts = pd.DatetimeIndex(pd.to_datetime(m["ts_event"], utc=True))
    loc = ts.tz_convert(NY).tz_localize(None).to_numpy()
    sh = loc + np.timedelta64(6, "h")
    sday = sh.astype("datetime64[D]")
    off = ((sh - sday) // np.timedelta64(1, "m")).astype(np.int64)
    keep = off < DAY_MIN
    day = sday.astype(np.int64)[keep] + 719163
    slot = off[keep] // tf
    o, h, l, c = (m[x].to_numpy(float)[keep] for x in ("open", "high", "low", "close"))
    t = ts.as_unit("ns").asi8[keep] + 60 * 10 ** 9
    order = np.argsort(t, kind="stable")
    day, slot, o, h, l, c, t = (a[order] for a in (day, slot, o, h, l, c, t))
    key = day * 1000 + slot
    st, en, bo, bh, bl, bc, bt = _reduce(key, o, h, l, c, t)
    B = pd.DataFrame({"day": day[st], "slot": slot[st], "o": bo, "h": bh, "l": bl, "c": bc, "t_close": bt})
    return B[B["day"] <= LAST_DAY].reset_index(drop=True)


def bars_from_15m(b15, tf):
    """15-minute bars -> tf-minute bars (same anchor); identical to bars_from_minutes(m, tf)."""
    day = b15["day"].to_numpy(np.int64)
    slot = b15["slot"].to_numpy(np.int64) * 15 // tf
    key = day * 1000 + slot
    st, en, bo, bh, bl, bc, bt = _reduce(key, *(b15[x].to_numpy(float) for x in ("o", "h", "l", "c")),
                                         b15["t_close"].to_numpy(np.int64))
    return pd.DataFrame({"day": day[st], "slot": slot[st], "o": bo, "h": bh, "l": bl, "c": bc, "t_close": bt})


def last15_index(b15, tf):
    """For every tf bar, the row of its last 15-minute bar."""
    day = b15["day"].to_numpy(np.int64)
    key = day * 1000 + b15["slot"].to_numpy(np.int64) * 15 // tf
    return np.r_[np.flatnonzero(key[1:] != key[:-1]), len(key) - 1]


def gap_next(t_close):
    """True on the last bar before a hole longer than 5 days (positions are closed at its close)."""
    t = np.asarray(t_close, np.int64)
    return np.r_[np.diff(t) > GAP_NS, False]


def build_all(m):
    """{"days": all session days, tf: dict of arrays (o, h, l, c, day, di = day index, t_close, gapn, last15)}."""
    b15 = bars_from_minutes(m, 15)
    days = np.unique(b15["day"].to_numpy(np.int64))
    G = {"days": days, "b15": b15}
    for tf in TFS:
        B = b15 if tf == 15 else bars_from_15m(b15, tf)
        G[tf] = {"o": B["o"].to_numpy(float), "h": B["h"].to_numpy(float), "l": B["l"].to_numpy(float),
                 "c": B["c"].to_numpy(float), "day": B["day"].to_numpy(np.int64),
                 "di": np.searchsorted(days, B["day"].to_numpy(np.int64)),
                 "t_close": B["t_close"].to_numpy(np.int64), "gapn": gap_next(B["t_close"].to_numpy(np.int64)),
                 "last15": np.arange(len(B)) if tf == 15 else last15_index(b15, tf),
                 "slot": B["slot"].to_numpy(np.int64)}
    return G
