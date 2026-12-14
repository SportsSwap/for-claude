"""Supertrend Day Trade, unchanged (lab round 5 pick: Supertrend 10 x 3, EMA 200, stop 1 x ATR 14, signal exit,
entries on bars starting < 270 min after the open, out at the session's last close), on any session's bars."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "strategy_search"))
import common as C  # noqa: E402
import ind as I     # noqa: E402

K_HI = 270


def positions(b, mult=3.0, stop=1.0):
    """pos, xpx exactly as run_r5.make_family('I2_supertrend') with filt=ema200, dir=both, tgt=signal, day trading."""
    o, h, l, c = (b[x].to_numpy(float) for x in "ohlc")
    k = b["k"].to_numpy(np.int64)
    day = b["day"].to_numpy()
    lastofday = np.r_[day[1:] != day[:-1], True]
    dr = I.supertrend_dir(h, l, c, I.atr(h, l, c, 10), mult)
    L, S = I.cross_up(dr, np.zeros(len(dr))), I.cross_dn(dr, np.zeros(len(dr)))
    a14, e200 = I.atr(h, l, c, 14), I.ema(c, 200)
    warm = np.arange(len(c)) >= 200
    L = L & warm & (c > e200)
    S = S & warm & (c < e200)
    return I.sim(o, h, l, c, a14, L, S, k, lastofday, True, 0, K_HI, 10_000, float(stop), 0.0, True, 100)


def trades_from_pos(c, pos, xpx, day):
    """Trade list (day of entry, side, entry, exit) from engine.run-style pos/xpx arrays."""
    rows = []
    p, en, ed = 0.0, np.nan, None
    for t in range(1, len(c)):
        p = pos[t - 1]
        q = pos[t]
        if not np.isnan(xpx[t]):
            if p != 0:
                rows.append((ed, int(p), en, float(xpx[t])))
            if q != 0:
                en, ed = float(c[t]), int(day[t])
        elif q != p:
            if p != 0:
                rows.append((ed, int(p), en, float(c[t])))
            if q != 0:
                en, ed = float(c[t]), int(day[t])
    if len(pos) and pos[0] != 0:
        raise ValueError("position open on the first bar")
    return pd.DataFrame(rows, columns=["day", "side", "entry", "exit"])
