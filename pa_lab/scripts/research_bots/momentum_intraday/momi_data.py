"""Intraday momentum cross: NQ minutes -> 1, 5 and 15-minute bars (18:00 New York anchor, 17:00 hour dropped, as #54),
the S1 New York day-session flags and the F1 daily-momentum flags (previous completed day only).

Minute offsets are counted from 18:00 New York (wall clock, so daylight saving is handled): 09:30 = 930, 15:55 = 1315,
16:00 = 1320. Bars are start-stamped (as Dukascopy and TradingView); a bar at slot s of size tf runs from s*tf to
(s+1)*tf. Declaration: results/research_bots/momentum_intraday/DECLARATION.md (+ addendum 2026-12-26).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_P = HERE.parent / "momentum_cross"
for p in (_P, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import momx_data as XD  # noqa: E402

lc = XD.lc
NY = XD.NY
DAY_MIN = XD.DAY_MIN
LAST_DAY = XD.LAST_DAY
TFS = (1, 5, 15)
TF_NAME = {1: "1m", 5: "5m", 15: "15m"}
OPEN, LAST_ENTRY_END, CLOSE, CUTOFF_END = 930, 1315, 1320, 1260      # 09:30, 15:55, 16:00, 15:00 New York
DMOM_N = 20
load_nq = XD.load_nq
gap_next = XD.gap_next


def bars_1m(m):
    """Minutes -> 1-minute bars: day (ordinal of the 18:00-17:00 session day), slot (minutes after 18:00), o, h, l,
    c, t_close (UTC ns, minute start + 1 minute). Minutes in the 17:00 hour and after 31 Dec 2025 are dropped."""
    ts = pd.DatetimeIndex(pd.to_datetime(m["ts_event"], utc=True))
    loc = ts.tz_convert(NY).tz_localize(None).to_numpy()
    sh = loc + np.timedelta64(6, "h")
    sday = sh.astype("datetime64[D]")
    off = ((sh - sday) // np.timedelta64(1, "m")).astype(np.int64)
    day = sday.astype(np.int64) + 719163
    keep = (off < DAY_MIN) & (day <= LAST_DAY)
    t = ts.as_unit("ns").asi8 + 60 * 10 ** 9
    B = pd.DataFrame({"day": day[keep], "slot": off[keep],
                      **{k: m[x].to_numpy(float)[keep] for k, x in (("o", "open"), ("h", "high"), ("l", "low"),
                                                                     ("c", "close"))},
                      "t_close": t[keep]})
    return B.sort_values("t_close", kind="stable").reset_index(drop=True)


def _key(b1, tf):
    return b1["day"].to_numpy(np.int64) * 2000 + b1["slot"].to_numpy(np.int64) // tf


def last_index(b1, tf):
    """For every tf bar, the row of its last 1-minute bar."""
    key = _key(b1, tf)
    return np.r_[np.flatnonzero(key[1:] != key[:-1]), len(key) - 1]


def bars_from_1m(b1, tf):
    if tf == 1:
        return b1.copy()
    key = _key(b1, tf)
    st = np.r_[0, np.flatnonzero(key[1:] != key[:-1]) + 1]
    en = np.r_[st[1:], len(key)] - 1
    return pd.DataFrame({"day": b1["day"].to_numpy(np.int64)[st], "slot": b1["slot"].to_numpy(np.int64)[st] // tf,
                         "o": b1["o"].to_numpy()[st], "h": np.maximum.reduceat(b1["h"].to_numpy(), st),
                         "l": np.minimum.reduceat(b1["l"].to_numpy(), st), "c": b1["c"].to_numpy()[en],
                         "t_close": b1["t_close"].to_numpy(np.int64)[en]})


def session_flags(day, slot, tf, cutoff=False):
    """S1 flags per bar: entry (starts >= 09:30, ends <= 15:55, or <= 15:00 with cutoff), in (starts >= 09:30,
    ends <= 16:00) and flat (the last 'in' bar of each day: the bar ending 16:00, or earlier if the day stops)."""
    day = np.asarray(day, np.int64)
    st = np.asarray(slot, np.int64) * tf
    en = st + tf
    entry = (st >= OPEN) & (en <= (CUTOFF_END if cutoff else LAST_ENTRY_END))
    ins = (st >= OPEN) & (en <= CLOSE)
    nxt_in = np.r_[ins[1:] & (day[1:] == day[:-1]), False]
    flat = ins & ~nxt_in
    return entry, ins, flat


def f1_flags(dc, di, n=DMOM_N):
    """Daily momentum of the previous completed day: close(d-1) / close(d-1-n) - 1 for bars of day index di.
    Returns (up, dn) bool arrays; not available or exactly 0 -> neither."""
    dc = np.asarray(dc, float)
    dm = np.full(len(dc), np.nan)
    dm[n:] = dc[n:] / dc[:-n] - 1
    prev = np.asarray(di, np.int64) - 1
    val = np.where(prev >= 0, dm[np.maximum(prev, 0)], np.nan)
    v0 = np.nan_to_num(val, nan=0.0)
    return v0 > 0, v0 < 0


def build_all(m):
    """{"days", "dc" (daily close of each session day), "dlast" (1m row of each day's last bar), "b1",
    tf: dict of arrays (o, h, l, c, day, di, slot, t_close, gapn, last1, entry_s1, in_s1, flat_s1, entry_cut,
    up, dn)}."""
    b1 = bars_1m(m)
    day1 = b1["day"].to_numpy(np.int64)
    days = np.unique(day1)
    dlast = np.r_[np.flatnonzero(day1[1:] != day1[:-1]), len(day1) - 1]
    dc = b1["c"].to_numpy(float)[dlast]
    G = {"days": days, "dc": dc, "dlast": dlast}
    for tf in TFS:
        B = bars_from_1m(b1, tf)
        d = B["day"].to_numpy(np.int64)
        s = B["slot"].to_numpy(np.int64)
        di = np.searchsorted(days, d)
        e, ins, fl = session_flags(d, s, tf)
        ecut, _, _ = session_flags(d, s, tf, cutoff=True)
        up, dn = f1_flags(dc, di)
        tc = B["t_close"].to_numpy(np.int64)
        G[tf] = {"o": B["o"].to_numpy(float), "h": B["h"].to_numpy(float), "l": B["l"].to_numpy(float),
                 "c": B["c"].to_numpy(float), "day": d, "di": di, "slot": s, "t_close": tc, "gapn": gap_next(tc),
                 "last1": np.arange(len(B)) if tf == 1 else last_index(b1, tf),
                 "entry_s1": e, "in_s1": ins, "flat_s1": fl, "entry_cut": ecut, "up": up, "dn": dn}
    return G
