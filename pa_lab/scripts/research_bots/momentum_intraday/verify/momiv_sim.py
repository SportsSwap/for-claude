"""Verifier's own simulator for the intraday momentum cross (written from DECLARATION.md; no momi_* code used)."""
import datetime as dt
import math

import numba as nb
import numpy as np
import pandas as pd

GAP_MIN = 5 * 1440
_o = lambda y, m: dt.date(y, m, 1).toordinal()
PER = {"p1": (_o(2012, 12), _o(2021, 10)), "p2": (_o(2021, 10), _o(2024, 8)), "p3": (_o(2024, 8), _o(2026, 1)),
       "all": (_o(2012, 12), _o(2026, 1))}


def crosses(c, k, z, w=200):
    """+1 on a cross above +theta, -1 on a cross below -theta. theta_t = z * stdev(M[t-w .. t-1])."""
    M = np.full(len(c), np.nan)
    M[k:] = c[k:] / c[:-k] - 1.0
    th = z * pd.Series(M).rolling(w).std(ddof=0).shift(1).to_numpy()
    M0, th0 = np.r_[np.nan, M[:-1]], np.r_[np.nan, th[:-1]]
    with np.errstate(invalid="ignore"):
        up = (M0 <= th0) & (M > th)
        dn = (M0 >= -th0) & (M < -th)
    return up.astype(np.int8) - dn.astype(np.int8), M, th


def windows(b, sess):
    """(may_enter, must_be_flat) flags per bar. S1: enter on bars that start >= 09:30 and close <= 15:55 New York;
    flat at the day's last bar ending at or before 16:00. Both: flat before a data gap longer than 5 days."""
    n = len(b["c"])
    flat = np.r_[(b["ut"][1:] - b["ue"][:-1]) > GAP_MIN, True]
    enter = np.ones(n, bool)
    if sess == "S1":
        s, e = b["mod"], b["mod"] + b["tf"]
        enter = (s >= 570) & (e <= 955)
        day = (s >= 570) & (e <= 960)
        i = np.flatnonzero(day)
        lastofday = i[np.r_[b["cal"][i][1:] != b["cal"][i][:-1], True]] if len(i) else i
        flat = flat.copy(); flat[lastofday] = True
    return enter, flat


@nb.njit(cache=True)
def _run(sig, enter, flat, ok_l, ok_s):
    n = len(sig)
    pos = np.zeros(n, np.int8); p = 0
    ei = np.empty(n, np.int64); xi = np.empty(n, np.int64); sd = np.empty(n, np.int8); m = 0
    cur = -1
    for i in range(n):
        q = p
        if sig[i] > 0:
            q = 1 if (p == 1 or (enter[i] and ok_l[i])) else 0
        elif sig[i] < 0:
            q = -1 if (p == -1 or (enter[i] and ok_s[i])) else 0
        if flat[i]:
            q = 0
        if q != p:
            if p != 0:
                ei[m] = cur; xi[m] = i; sd[m] = p; m += 1
            cur = i
            p = q
        pos[i] = p
    return pos, ei[:m], xi[:m], sd[:m]


def simulate(b, k, z, sess, filt, direc, trend=None, w=200):
    sig, _, _ = crosses(b["c"], k, z, w)
    enter, flat = windows(b, sess)
    n = len(sig)
    ok_l = np.ones(n, bool) if filt == "F0" else trend > 0
    ok_s = np.zeros(n, bool) if direc == "L" else (np.ones(n, bool) if filt == "F0" else trend < 0)
    return _run(sig, enter, flat, ok_l, ok_s)


def book(b, ei, xi, sd, cost=1.12, fill=None):
    """Daily mark-to-market % (of the bar's previous close) and points by futures day from a trade list (cost half at
    each side). fill = price array used for fills (default closes)."""
    c = b["c"]; f = c if fill is None else fill
    n = len(c)
    pts = np.zeros(n)
    d = np.zeros(n + 1)
    # held over bars ei+1..xi
    np.add.at(d, ei + 1, sd.astype(float)); np.add.at(d, xi + 1, -sd.astype(float))
    held = np.cumsum(d)[:n]
    prev = np.r_[c[0], c[:-1]]
    pts = held * (c - prev)
    np.add.at(pts, ei, -cost / 2); np.add.at(pts, xi, -cost / 2)
    if fill is not None:
        np.add.at(pts, ei, sd * (c[ei] - f[ei])); np.add.at(pts, xi, sd * (f[xi] - c[xi]))
    ch = np.r_[0, np.cumsum(np.diff(b["sday"]) != 0)]
    days = b["sday"][np.r_[True, np.diff(b["sday"]) != 0]]
    return days, np.bincount(ch, pts), np.bincount(ch, pts / prev * 100), held


def sharpe(x):
    s = np.std(x, ddof=1) if len(x) > 1 else 0
    return float(np.mean(x) / s * math.sqrt(252)) if s > 0 else 0.0


def summary(b, ei, xi, sd, cost=1.12, fill=None):
    days, dp, dpc, _ = book(b, ei, xi, sd, cost, fill)
    td = b["sday"][ei]
    out = {}
    for nm, (s, e) in PER.items():
        m = (days >= s) & (days < e)
        out["n_" + nm] = int(((td >= s) & (td < e)).sum())
        out["sh_" + nm] = round(sharpe(dpc[m]), 4)
        out["usd_" + nm] = round(float(dp[m].sum()) * 2, 0)
    return out
