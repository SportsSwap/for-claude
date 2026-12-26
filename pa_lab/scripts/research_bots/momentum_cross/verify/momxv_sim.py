"""Verifier's own simulator for the declared momentum threshold cross (no code shared with momx_*).

Signals on bar closes: M_t = c_t/c_(t-k) - 1; theta_t = z * stdev(M_(t-200..t-1)) (population stdev like Pine
ta.stdev; ddof selectable); cross up: M_(t-1) <= th_(t-1) and M_t > th_t; cross down: M_(t-1) >= -th_(t-1) and
M_t < -th_t. Orders fill at the close of the signal bar. Positions closed at the last close before a gap > 5 days.
"""
import datetime as dt
import math

import numpy as np
import pandas as pd

GAP_NS = 5 * 86400 * 10 ** 9
PERIODS = [("p1", dt.date(2012, 12, 1), dt.date(2021, 10, 1)), ("p2", dt.date(2021, 10, 1), dt.date(2024, 8, 1)),
           ("p3", dt.date(2024, 8, 1), dt.date(2026, 1, 1))]
PORD = {n: (a.toordinal(), b.toordinal()) for n, a, b in PERIODS}
PORD["all"] = (PERIODS[0][1].toordinal(), PERIODS[-1][2].toordinal())


def signals(c, k, z, w=200, ddof=0):
    c = np.asarray(c, float)
    M = np.full(len(c), np.nan)
    M[k:] = c[k:] / c[:-k] - 1.0
    sd = pd.Series(M).rolling(w, min_periods=w).std(ddof=ddof).shift(1).to_numpy()   # ends at t-1
    th = z * sd
    Mp, thp = np.r_[np.nan, M[:-1]], np.r_[np.nan, th[:-1]]
    ok = ~np.isnan(M) & ~np.isnan(Mp) & ~np.isnan(th) & ~np.isnan(thp)
    up = ok & (Mp <= thp) & (M > th)
    dn = ok & (Mp >= -thp) & (M < -th)
    return up, dn, M, th


def simulate(b, k=50, z=0.5, direction="L", exit_rule="opp", ddof=0, up_dn=None):
    """Returns pos (position held AFTER bar i's close, -1/0/1) and trade list DataFrame."""
    c = b["c"].to_numpy(float)
    if up_dn is None:
        up, dn, M, _ = signals(c, k, z, ddof=ddof)
    else:
        up, dn, M = up_dn
    tcl = b["t_close"].to_numpy(np.int64); top = b["t_open"].to_numpy(np.int64)
    gap_after = np.r_[(top[1:] - tcl[:-1]) > GAP_NS, False]
    n = len(c)
    pos = np.zeros(n, np.int8)
    p = 0
    tr = []
    ent_i = None
    for i in range(n):
        newp = p
        if up[i]:
            newp = 1
        elif dn[i]:
            newp = -1 if direction == "LS" else 0
        elif exit_rule == "fade" and p != 0 and not np.isnan(M[i]):
            if (p == 1 and M[i] < 0) or (p == -1 and M[i] > 0):
                newp = 0
        if gap_after[i]:
            newp = 0
        if newp != p:
            if p != 0:
                tr.append((ent_i, i, p))
            ent_i = i if newp != 0 else None
            p = newp
        pos[i] = p
    if p != 0:   # open at the end: close at the last bar (end of 2025)
        tr.append((ent_i, n - 1, p)); pos[n - 1] = 0
    T = pd.DataFrame(tr, columns=["i_in", "i_out", "side"])
    T["entry"] = c[T.i_in]; T["exit"] = c[T.i_out]
    T["t_in"] = pd.to_datetime(tcl[T.i_in], utc=True); T["t_out"] = pd.to_datetime(tcl[T.i_out], utc=True)
    T["gross_pts"] = T.side * (T.exit - T.entry)
    return pos, T


def daily(b, pos, cost_pts=1.12, cost_pct=None):
    """Daily mark-to-market by session day: points and % of the previous bar close. Cost: half a round trip at each
    position change (cost_pts points, or cost_pct of price a round trip)."""
    c = b["c"].to_numpy(float)
    prev = np.r_[c[0], c[:-1]]
    held = np.r_[0, pos[:-1]].astype(float)             # position during bar i (set at bar i-1 close)
    pts = held * (c - prev)
    chg = np.abs(np.diff(np.r_[0, pos]).astype(float))   # units traded at bar i close (2 on a reversal)
    side_cost = (cost_pts / 2.0 if cost_pct is None else c * cost_pct / 2.0)
    cpts = chg * side_cost
    net = pts - cpts
    pct = net / prev * 100.0
    days, inv = np.unique(b["sday"].to_numpy(), return_inverse=True)
    dp = np.bincount(inv, weights=net, minlength=len(days))
    dpc = np.bincount(inv, weights=pct, minlength=len(days))
    inmk = np.bincount(inv, weights=(held != 0) | (pos != 0), minlength=len(days)) > 0
    return days, dp, dpc, inmk


def sharpe(x):
    x = np.asarray(x, float)
    if len(x) < 2 or x.std(ddof=1) == 0:
        return 0.0
    return float(x.mean() / x.std(ddof=1) * math.sqrt(252))


def per_period(days, x):
    out = {}
    for nm, (s, e) in PORD.items():
        msk = (days >= s) & (days < e)
        out[nm] = sharpe(x[msk])
    return out


def trade_period(T, nm):
    s, e = PORD[nm]
    d = np.array([t.tz_convert("America/New_York").date().toordinal() for t in T.t_in])
    return (d >= s) & (d < e)
