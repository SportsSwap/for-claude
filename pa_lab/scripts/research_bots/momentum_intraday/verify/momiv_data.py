"""Verifier's own data code for the intraday momentum cross (written from DECLARATION.md; no momi_* code used).

NQ minutes from bot_a common.load_minutes (logged unlock), cut before 1 Jan 2026 00:00 New York.
Bars: tf-minute buckets of New York wall-clock time (5 and 15 divide 60, so an 18:00 anchor = clock alignment);
minutes in the 17:00 New York hour dropped. Session day = 18:00-17:00, labelled by the date it ends.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "bot_a"):
    sys.path.insert(0, str(p))
NY = "America/New_York"
CUT = pd.Timestamp("2026-01-01 00:00", tz=NY)
EPOCH_ORD = 719163


def load_nq():
    import common
    m = common.load_minutes("USATECHIDXUSD")
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    m = m[m["ts_event"] < CUT].drop_duplicates("ts_event").sort_values("ts_event").reset_index(drop=True)
    assert m["ts_event"].max() < CUT
    return m


def make_bars(m, tf):
    """dict of arrays: ut (UTC minute of the first minute), ue (UTC minute after the last one), o h l c, mod (New
    York minute of day at which the bar's slot starts), cal (NY calendar day), sday (futures day ordinal)."""
    ts = pd.DatetimeIndex(m["ts_event"]).as_unit("ns")
    utc = ts.asi8 // (60 * 10 ** 9)
    loc = ts.tz_convert(NY).tz_localize(None).as_unit("ns").asi8 // (60 * 10 ** 9)
    keep = (loc % 1440) // 60 != 17
    utc, loc = utc[keep], loc[keep]
    o, h, l, c = (m[x].to_numpy(float)[keep] for x in ("open", "high", "low", "close"))
    slot = loc // tf
    # a new bar when the wall-clock slot changes, or when the clock is put back (same slot, an hour later)
    new = np.r_[True, (np.diff(slot) != 0) | (np.diff(utc) >= 60)]
    st = np.flatnonzero(new)
    en = np.r_[st[1:], len(slot)] - 1
    s0 = slot[st] * tf
    return {"tf": tf, "ut": utc[st], "ue": utc[en] + 1, "o": o[st], "h": np.maximum.reduceat(h, st),
            "l": np.minimum.reduceat(l, st), "c": c[en], "mod": s0 % 1440, "cal": s0 // 1440 + EPOCH_ORD,
            "sday": (s0 + 360) // 1440 + EPOCH_ORD}


def day_trend(b, n=20):
    """Per bar: sign of close(d-1)/close(d-1-n) - 1 over futures days in the data; 0 if not available."""
    last = np.r_[np.flatnonzero(np.diff(b["sday"]) != 0), len(b["c"]) - 1]
    dc = b["c"][last]
    idx = np.r_[0, np.cumsum(np.diff(b["sday"]) != 0)]      # number of the bar's own day
    sg = np.zeros(len(dc))
    for d in range(n + 1, len(dc)):
        sg[d] = np.sign(dc[d - 1] / dc[d - 1 - n] - 1.0)
    return sg[idx].astype(np.int8)
