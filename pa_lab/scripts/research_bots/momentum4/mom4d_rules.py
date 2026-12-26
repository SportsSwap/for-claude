"""Momentum 4, tester mom4d: M11 (KAMA system), M12 (52-week-high anchor), M13 (quality momentum).

Formulas from results/research_bots/momentum4/DECLARATION.md ("all 15 rules" + the "mom4d" addendum). Arrays of
COMPLETED bars in, signed weight per bar out (bar t uses bars 0..t only; the simulator fills at the next open).
"""
import math

import numpy as np
from numba import njit


def scaled(n, scale):
    """Window x scale, rounded half up to whole bars, at least 1."""
    return max(1, int(math.floor(n * scale + 0.5)))


# ------------------------------------------------------------------ indicators
@njit(cache=True)
def kama(c, n, fast, slow):
    """Kaufman's adaptive average, started at the close of the first bar with n earlier bars."""
    m = len(c)
    out = np.full(m, np.nan)
    af, as_ = 2.0 / (fast + 1.0), 2.0 / (slow + 1.0)
    for t in range(n, m):
        if t == n:
            out[t] = c[t]
            continue
        path = 0.0
        for j in range(t - n + 1, t + 1):
            path += abs(c[j] - c[j - 1])
        er = abs(c[t] - c[t - n]) / path if path > 0 else 0.0
        a = (er * (af - as_) + as_) ** 2
        out[t] = out[t - 1] + a * (c[t] - out[t - 1])
    return out


@njit(cache=True)
def atr(h, l, c, n):
    """Wilder ATR (Pine ta.atr): bar n-1 = mean of the first n true ranges."""
    m = len(c)
    out = np.full(m, np.nan)
    s = 0.0
    for i in range(m):
        tr = h[i] - l[i]
        if i > 0:
            tr = max(tr, abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        if i < n:
            s += tr
            if i == n - 1:
                out[i] = s / n
        else:
            out[i] = (out[i - 1] * (n - 1) + tr) / n
    return out


@njit(cache=True)
def _mean_sd(x, n):
    """Rolling mean and population stdev of the last n values (nan until n finite values in a row)."""
    m = len(x)
    mu, sd = np.full(m, np.nan), np.full(m, np.nan)
    run = 0
    for t in range(m):
        run = 0 if np.isnan(x[t]) else run + 1
        if run >= n:
            s = 0.0
            for j in range(t - n + 1, t + 1):
                s += x[j]
            a = s / n
            v = 0.0
            for j in range(t - n + 1, t + 1):
                v += (x[j] - a) ** 2
            mu[t], sd[t] = a, math.sqrt(v / n)
    return mu, sd


def zscore(x, n):
    mu, sd = _mean_sd(np.ascontiguousarray(x, float), n)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(sd > 0, (x - mu) / sd, np.where(np.isnan(sd), np.nan, 0.0))


@njit(cache=True)
def quad_coef(y, n):
    """Coefficient of t^2 in the least-squares fit of y on 1, t, t^2 over the last n values. Closed form:
    sum((x^2 - mean x^2) y) / sum((x^2 - mean x^2)^2), x centred; rolling sums over lags j = 0 .. n-1 (x = xm - j)."""
    m = len(y)
    out = np.full(m, np.nan)
    if n < 3:
        return out
    xm = (n - 1) / 2.0
    k = (n * n - 1) / 12.0                                    # mean of x^2
    den = n * (n * n - 1.0) * (n * n - 4.0) / 180.0
    s0 = s1 = s2 = 0.0
    y0 = y[0]
    for t in range(m):
        old = y[t - n] - y0 if t >= n else 0.0
        s2 = s2 + 2 * s1 + s0 - n * n * old
        s1 = s1 + s0 - n * old
        s0 = s0 + (y[t] - y0) - old
        if t >= n - 1:
            out[t] = (s2 - 2 * xm * s1 + (xm * xm - k) * s0) / den
    return out


@njit(cache=True)
def pct_rank_prev(x, n):
    """Share of the PREVIOUS n values that are <= the current one (Pine ta.percentrank / 100)."""
    m = len(x)
    out = np.full(m, np.nan)
    run = 0
    for t in range(m):
        run = 0 if np.isnan(x[t]) else run + 1
        if run > n:
            k = 0
            for j in range(t - n, t):
                if x[j] <= x[t]:
                    k += 1
            out[t] = k / n
    return out


@njit(cache=True)
def _highest(x, n):
    m = len(x)
    out = np.full(m, np.nan)
    for t in range(n - 1, m):
        v = x[t]
        for j in range(t - n + 1, t):
            if x[j] > v:
                v = x[j]
        out[t] = v
    return out


def _lag_sign(c, n):
    out = np.full(len(c), np.nan)
    if len(c) > n:
        out[n:] = np.sign(c[n:] / c[:-n] - 1.0)
    return out


# ------------------------------------------------------------------ M11
def kama_filter(k, n, mult=0.5):
    d = np.r_[np.nan, np.diff(k)]
    return mult * _mean_sd(d, n)[1]


@njit(cache=True)
def kama_state(k, f, c, a, ls, stop_mult):
    """Position (+1 / 0 / -1) after each close. See the mom4d addendum for the signal and stop conventions."""
    m = len(k)
    pos = np.zeros(m)
    sig = 0                          # last signal: +1, -1, or 0 (start / after a stop)
    p = 0
    hi = lo = stop = 0.0
    live = False
    for t in range(m):
        if np.isnan(k[t]) or np.isnan(f[t]) or np.isnan(a[t]):
            continue
        if not live:
            live, hi, lo = True, k[t], k[t]
        hi, lo = max(hi, k[t]), min(lo, k[t])
        up = sig <= 0 and k[t] > lo + f[t]
        dn = sig >= 0 and k[t] < hi - f[t]
        if up:
            sig, p, hi, lo = 1, 1, k[t], k[t]
            stop = c[t] - stop_mult * a[t]
        elif dn:
            sig, hi, lo = -1, k[t], k[t]
            p = -1 if ls else 0
            stop = c[t] + stop_mult * a[t]
        elif stop_mult > 0 and ((p == 1 and c[t] < stop) or (p == -1 and c[t] > stop)):
            sig, p, hi, lo = 0, 0, k[t], k[t]
        pos[t] = p
    return pos


def m11_weight(h, l, c, scale=1.0, ls=True, stop_mult=6.0, filt=0.5):
    h, l, c = (np.ascontiguousarray(x, float) for x in (h, l, c))
    k = kama(c, scaled(10, scale), scaled(2, scale), scaled(30, scale))
    n = scaled(20, scale)
    return kama_state(k, kama_filter(k, n, filt), c, atr(h, l, c, n), bool(ls), float(stop_mult))


# ------------------------------------------------------------------ M12
def m12_weight(c, scale=1.0, anchor=True):
    c = np.ascontiguousarray(c, float)
    n, nma = scaled(252, scale), scaled(200, scale)
    cs = np.r_[0.0, np.cumsum(c)]
    ma = np.full(len(c), np.nan)
    ma[nma - 1:] = (cs[nma:] - cs[:-nma]) / nma
    w = 0.5 * _lag_sign(c, n) + 0.5 * np.sign(c - ma)
    if anchor:
        w = w * (0.5 + 0.5 * np.clip((c / _highest(c, n) - 0.80) / 0.15, 0.0, 1.0))
    return np.nan_to_num(np.maximum(w, 0.0))


# ------------------------------------------------------------------ M13
def m13_parts(c, scale=1.0):
    c = np.ascontiguousarray(c, float)
    n1, n2, nz, nc = scaled(63, scale), scaled(252, scale), scaled(756, scale), scaled(21, scale)
    s2 = _lag_sign(c, n2)
    d = np.r_[0.0, np.diff(c)]
    cd = np.r_[0, np.cumsum((d < 0).astype(int) - (d > 0).astype(int))]
    net = np.full(len(c), np.nan)
    net[n2:] = (cd[n2 + 1:] - cd[1:len(c) - n2 + 1]) / n2          # moves into bars t-n2+1 .. t
    y = np.log(c)
    return {"base": (_lag_sign(c, n1) + s2) / 2, "id": s2 * net, "z": zscore(quad_coef(y, n2), nz),
            "rank": pct_rank_prev(quad_coef(y, nc), n2)}


def m13_weight(c, scale=1.0, ls=True, use_id=True, use_z=True, use_cvx=True):
    P = m13_parts(c, scale)
    w = P["base"].copy()
    ready = ~(np.isnan(w) | np.isnan(P["id"]) | np.isnan(P["z"]) | np.isnan(P["rank"]))
    if use_id:
        w = w * np.clip(1 - 3 * P["id"], 0.5, 1.5)
    if use_z:
        w = w * np.clip(1 + 0.25 * P["z"], 0.5, 1.5)
    if use_cvx:
        hot = ((P["base"] > 0) & (P["rank"] >= 0.80)) | ((P["base"] < 0) & (P["rank"] <= 0.20))
        w = np.where(hot, 0.5 * w, w)
    w = np.where(ready, w, 0.0)
    return w if ls else np.maximum(w, 0.0)


def weight(rule, h, l, c, scale, ls, **kw):
    if rule == "M11":
        return m11_weight(h, l, c, scale, ls, **kw)
    if rule == "M12":
        return m12_weight(c, scale, **kw)
    if rule == "M13":
        return m13_weight(c, scale, ls, **kw)
    raise ValueError(rule)
