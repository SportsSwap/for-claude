"""M03 t-stat trend (Baltas & Kosowski): Newey-West t-stat of the slope of ln(close) on time, Yang-Zhang vol sizing.
Declaration: results/research_bots/momentum4/DECLARATION.md, addendum of tester "mom4e" (2026-12-26).
Every value at bar t uses bars up to t only. Frames have Open, High, Low, Close columns, one row per completed bar.
"""
import math

import numpy as np
import pandas as pd
from numba import njit

WINDOWS = (126, 252)
YZ_DAYS = 63


def nw_lag(n):
    return int(math.floor(4 * (n / 100) ** (2 / 9)))


def half_up(x):
    return int(math.floor(x + 0.5))


@njit(cache=True)
def _nw(y, n, L):
    N = len(y)
    out = np.full(N, np.nan)
    xb = (n - 1) / 2.0
    sxx = n * (n * n - 1.0) / 12.0
    z = np.empty(n)
    for i in range(n - 1, N):
        s = 0.0
        b = 0.0
        j0 = i - n + 1
        for j in range(n):
            v = y[j0 + j]
            s += v
            b += (j - xb) * v
        m = s / n
        b /= sxx
        for j in range(n):
            d = j - xb
            z[j] = d * (y[j0 + j] - m - b * d)
        S = 0.0
        for j in range(n):
            S += z[j] * z[j]
        for l in range(1, L + 1):
            g = 0.0
            for j in range(l, n):
                g += z[j] * z[j - l]
            S += 2.0 * (1.0 - l / (L + 1.0)) * g
        if S > 0:
            out[i] = b * sxx / math.sqrt(S)
    return out


def nw_tstat(c, n):
    """t of the OLS slope of ln(c) over the last n closes; Bartlett weights, lag floor(4 (n/100)^(2/9))."""
    y = np.log(np.ascontiguousarray(c, dtype=np.float64))
    return _nw(y, int(n), nw_lag(n))


def weight(t1, t2, thr=2.0):
    """Average of the two signs (+1 above thr, -1 below -thr, else 0); 0 until both t-stats exist."""
    s = lambda t: (t > thr).astype(float) - (t < -thr).astype(float)
    return np.where(np.isnan(t1) | np.isnan(t2), 0.0, 0.5 * (s(t1) + s(t2)))


def yang_zhang(df, n, bpy):
    """Annualised Yang-Zhang volatility over n bars (nan until n overnight moves exist)."""
    o, h, l, c = (np.log(df[x].to_numpy(float)) for x in ("Open", "High", "Low", "Close"))
    on = np.r_[np.nan, o[1:] - c[:-1]]
    oc = c - o
    rs = (h - o) * (h - c) + (l - o) * (l - c)
    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    R = lambda x: pd.Series(x).rolling(n, min_periods=n)
    v = R(on).var() + k * R(oc).var() + (1 - k) * R(rs).mean()
    return np.sqrt(np.maximum(v.to_numpy(), 0) * bpy)


def yz_vol(df, n, bpy):
    """Yang-Zhang vol floored at its own 2-year 5% quantile (as the thread's ewvol does)."""
    v = pd.Series(yang_zhang(df, n, bpy))
    floor = v.rolling(int(2 * bpy), min_periods=int(bpy / 2)).quantile(0.05)
    return np.maximum(v, floor.fillna(v)).to_numpy()


def exposure(df, scale=1.0, bpd=1, thr=2.0, target=0.20, cap=2.0):
    """Long/short exposure at each bar's close (clip at 0 for long only). bpd = bars a day (1 daily, 6 on 4h)."""
    c = df["Close"].to_numpy(float)
    n1, n2 = (half_up(w * scale) for w in WINDOWS)
    w = weight(nw_tstat(c, n1), nw_tstat(c, n2), thr)
    v = yz_vol(df, YZ_DAYS * bpd, 252 * bpd)
    with np.errstate(divide="ignore", invalid="ignore"):
        e = np.clip(w * target / v, -cap, cap)
    return np.nan_to_num(e, nan=0.0)
