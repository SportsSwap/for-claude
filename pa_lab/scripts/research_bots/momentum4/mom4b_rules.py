"""Momentum 4, tester mom4b: rules M08 (new high + wide trail), M09 (Clenow), M10 (Trend Intensity).

Formulas from results/research_bots/momentum4/DECLARATION.md (the "all 15 rules" addendum and the mom4b addendum).
Every function takes arrays of COMPLETED bars and returns, for bar t, a value that uses bars 0..t only (decided at
the close of bar t; the simulator fills it at the next bar's open). Weights are signed (+ long, - short), 0 = flat.
Sizing (weight x 0.20 / vol, cap +-2) is done with the thread's own ewvol / direction_to_exposure (mom4_rules.py).
"""
import math

import numpy as np
from numba import njit


def scaled(n, scale):
    """Window length x scale, rounded half up, at least 1."""
    return max(1, int(math.floor(n * scale + 0.5)))


# ------------------------------------------------------------------ plain indicators (Pine definitions)
@njit(cache=True)
def sma(x, n):
    m = len(x)
    out = np.full(m, np.nan)
    for t in range(n - 1, m):
        s = 0.0
        for j in range(t - n + 1, t + 1):
            s += x[j]
        out[t] = s / n
    return out


@njit(cache=True)
def highest(x, n):
    """Pine ta.highest(x, n): max of the last n values, today included."""
    m = len(x)
    out = np.full(m, np.nan)
    for t in range(n - 1, m):
        v = x[t]
        for j in range(t - n + 1, t):
            if x[j] > v:
                v = x[j]
        out[t] = v
    return out


@njit(cache=True)
def atr_wilder(h, l, c, n):
    """Pine ta.atr(n): RMA of the true range; first value at bar n-1 = mean of the first n true ranges
    (the first bar's true range is its high - low)."""
    m = len(c)
    out = np.full(m, np.nan)
    if m < n:
        return out
    tr = np.empty(m)
    tr[0] = h[0] - l[0]
    for i in range(1, m):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    s = 0.0
    for i in range(n):
        s += tr[i]
    out[n - 1] = s / n
    for i in range(n, m):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


@njit(cache=True)
def linreg_log(c, n):
    """OLS of ln(close) on the bar number over the last n bars (today included): slope per bar and R^2."""
    m = len(c)
    slope = np.full(m, np.nan)
    r2 = np.full(m, np.nan)
    xm = (n - 1) / 2.0
    sxx = 0.0
    for i in range(n):
        sxx += (i - xm) ** 2
    for t in range(n - 1, m):
        ym = 0.0
        for i in range(n):
            ym += math.log(c[t - n + 1 + i])
        ym /= n
        sxy = 0.0
        syy = 0.0
        for i in range(n):
            d = math.log(c[t - n + 1 + i]) - ym
            sxy += (i - xm) * d
            syy += d * d
        b = sxy / sxx
        slope[t] = b
        r2[t] = sxy * sxy / (sxx * syy) if syy > 0 else 0.0
    return slope, r2


@njit(cache=True)
def big_move(c, n, k, skip):
    """True at bar t when any of the last n close-to-close log returns (bars t-n+1..t) has |r| > k x the population
    stdev of those same returns. skip[t] = True leaves out the return INTO bar t (the move across a data hole).
    nan (-> not ready) until n returns exist."""
    m = len(c)
    out = np.zeros(m, np.bool_)
    ready = np.zeros(m, np.bool_)
    r = np.full(m, np.nan)
    for t in range(1, m):
        if not skip[t]:
            r[t] = math.log(c[t] / c[t - 1])
    for t in range(n, m):
        s = 0.0
        s2 = 0.0
        cnt = 0
        for j in range(t - n + 1, t + 1):
            if not np.isnan(r[j]):
                s += r[j]
                s2 += r[j] * r[j]
                cnt += 1
        if cnt < 2:
            continue
        mu = s / cnt
        v = s2 / cnt - mu * mu
        sd = math.sqrt(v) if v > 0 else 0.0
        hit = False
        for j in range(t - n + 1, t + 1):
            if not np.isnan(r[j]) and abs(r[j]) > k * sd:
                hit = True
                break
        out[t] = hit
        ready[t] = True
    return out, ready


@njit(cache=True)
def tii(c, n_ma, n_sum):
    """Trend Intensity Index: dev = close - SMA(n_ma); 100 x sum(dev > 0) / sum(|dev|) over the last n_sum bars
    (50 if the sum is 0)."""
    m = len(c)
    ma = sma(c, n_ma)
    out = np.full(m, np.nan)
    for t in range(n_ma - 1 + n_sum - 1, m):
        sp = 0.0
        sa = 0.0
        for j in range(t - n_sum + 1, t + 1):
            d = c[j] - ma[j]
            if d > 0:
                sp += d
            sa += abs(d)
        out[t] = 100.0 * sp / sa if sa > 0 else 50.0
    return out


# ------------------------------------------------------------------ the three rules -> weights
@njit(cache=True)
def _m08(c, hi, a, mult):
    m = len(c)
    w = np.zeros(m)
    inpos = False
    top = 0.0
    for t in range(m):
        if np.isnan(hi[t]) or np.isnan(a[t]):
            inpos = False
            continue
        if inpos:
            if c[t] > top:
                top = c[t]
            if c[t] < top - mult * a[t]:
                inpos = False
        elif c[t] >= hi[t]:
            inpos = True
            top = c[t]
        w[t] = 1.0 if inpos else 0.0
    return w


def m08_weight(h, l, c, scale=1.0, n_high=252, n_atr=10, mult=10.0):
    """New high + wide trail (long only): in from a close at the n_high-bar highest close; out when the close falls
    more than mult x ATR(n_atr) below the highest close since entry (on the close -> next open)."""
    h, l, c = (np.ascontiguousarray(x, float) for x in (h, l, c))
    hi = highest(c, scaled(n_high, scale))
    a = atr_wilder(h, l, c, scaled(n_atr, scale))
    return _m08(c, hi, a, float(mult))


@njit(cache=True)
def _m09(c, ma, score, r2, big, ready, ls):
    m = len(c)
    w = np.zeros(m)
    p = 0
    for t in range(m):
        if np.isnan(ma[t]) or np.isnan(score[t]) or not ready[t]:
            p = 0
            continue
        if p == 1 and (c[t] < ma[t] or score[t] < 0):
            p = 0
        elif p == -1 and (c[t] > ma[t] or score[t] > 0):
            p = 0
        if p == 0:
            if score[t] > 0 and c[t] > ma[t] and not big[t]:
                p = 1
            elif ls and score[t] < 0 and c[t] < ma[t] and not big[t]:
                p = -1
        if p != 0:
            w[t] = p * min(1.0, max(0.25, r2[t] / 0.5))
    return w


def m09_parts(c, scale=1.0, bpy=252.0, skip=None, n_reg=90, n_ma=100, n_move=90, k_sig=4.0):
    c = np.ascontiguousarray(c, float)
    skip = np.zeros(len(c), np.bool_) if skip is None else np.ascontiguousarray(skip, np.bool_)
    slope, r2 = linreg_log(c, scaled(n_reg, scale))
    score = (np.exp(slope * bpy) - 1.0) * r2
    ma = sma(c, scaled(n_ma, scale))
    big, ready = big_move(c, scaled(n_move, scale), float(k_sig), skip)
    return {"slope": slope, "r2": r2, "score": score, "ma": ma, "big": big, "ready": ready}


def m09_weight(c, scale=1.0, ls=False, bpy=252.0, skip=None):
    """Clenow: score = (exp(slope x bars a year) - 1) x R^2 of the 90-bar log regression. Long when score > 0, close >
    SMA100 and no move over 4 sigma in the last 90 bars; out when close < SMA100 or score < 0 (mirror for shorts).
    Weight x clip(R^2 / 0.5, 0.25, 1)."""
    P = m09_parts(c, scale, bpy, skip)
    return _m09(np.ascontiguousarray(c, float), P["ma"], P["score"], P["r2"], P["big"], P["ready"], bool(ls))


@njit(cache=True)
def _m10(x, ls, up, dn, mid):
    m = len(x)
    w = np.zeros(m)
    p = 0
    for t in range(m):
        if np.isnan(x[t]):
            p = 0
            continue
        if p == 1 and x[t] < mid:
            p = 0
        elif p == -1 and x[t] > mid:
            p = 0
        if ls and x[t] < dn:
            p = -1
        elif p == 0 and x[t] > up:
            p = 1
        w[t] = p
    return w


def m10_weight(c, scale=1.0, ls=False, n_ma=60, n_sum=30, up=80.0, dn=20.0, mid=50.0):
    """Trend Intensity: long above 80, out below 50; long/short also short below 20 (out above 50)."""
    x = tii(np.ascontiguousarray(c, float), scaled(n_ma, scale), scaled(n_sum, scale))
    return _m10(x, bool(ls), float(up), float(dn), float(mid))


def weight(rule, B, scale, ls, bpy):
    """Signed weight of one version on bar dict B (o, h, l, c, skip)."""
    if rule == "M08":
        return m08_weight(B["h"], B["l"], B["c"], scale)
    if rule == "M09":
        return m09_weight(B["c"], scale, ls, bpy, B.get("skip"))
    if rule == "M10":
        return m10_weight(B["c"], scale, ls)
    raise ValueError(rule)
