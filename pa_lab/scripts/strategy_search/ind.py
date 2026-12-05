"""Indicators and the stop/target trade simulator for round 5."""
import numpy as np, pandas as pd
from numba import njit


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def sma(x, n):
    return pd.Series(x).rolling(n).mean().to_numpy()


def rma(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def true_range(h, l, c):
    pc = np.r_[c[0], c[:-1]]
    return np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))


def atr(h, l, c, n):
    return rma(true_range(h, l, c), n)


def hh(x, n):
    return pd.Series(x).rolling(n).max().to_numpy()


def ll(x, n):
    return pd.Series(x).rolling(n).min().to_numpy()


def cross_up(a, b):
    with np.errstate(invalid="ignore"):
        return np.r_[False, (a[1:] > b[1:]) & (a[:-1] <= b[:-1])]


def cross_dn(a, b):
    with np.errstate(invalid="ignore"):
        return np.r_[False, (a[1:] < b[1:]) & (a[:-1] >= b[:-1])]


def wma(x, n):
    return _wma(np.asarray(x, float), int(n))


@njit(cache=True)
def _wma(x, n):
    out = np.full(len(x), np.nan)
    den = n * (n + 1) / 2.0
    for t in range(n - 1, len(x)):
        s = 0.0
        for j in range(n):
            s += x[t - n + 1 + j] * (j + 1)
        out[t] = s / den
    return out


@njit(cache=True)
def supertrend_dir(h, l, c, a, m):
    n = len(c)
    d = np.ones(n); up = np.zeros(n); dn = np.zeros(n)
    for t in range(n):
        hl2 = (h[t] + l[t]) / 2.0
        bu = hl2 - m * a[t]; bd = hl2 + m * a[t]
        if t == 0:
            up[t] = bu; dn[t] = bd; continue
        up[t] = max(bu, up[t - 1]) if c[t - 1] > up[t - 1] else bu
        dn[t] = min(bd, dn[t - 1]) if c[t - 1] < dn[t - 1] else bd
        if d[t - 1] == -1.0 and c[t] > dn[t - 1]:
            d[t] = 1.0
        elif d[t - 1] == 1.0 and c[t] < up[t - 1]:
            d[t] = -1.0
        else:
            d[t] = d[t - 1]
    return d


@njit(cache=True)
def psar_dir(h, l, af0, afmax):
    n = len(h)
    d = np.ones(n); sar = l[0]; ep = h[0]; af = af0; up = True
    for t in range(1, n):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, l[t - 1], l[t - 2] if t >= 2 else l[t - 1])
            if l[t] < sar:
                up = False; sar = ep; ep = l[t]; af = af0
            elif h[t] > ep:
                ep = h[t]; af = min(af + af0, afmax)
        else:
            sar = max(sar, h[t - 1], h[t - 2] if t >= 2 else h[t - 1])
            if h[t] > sar:
                up = True; sar = ep; ep = h[t]; af = af0
            elif l[t] < ep:
                ep = l[t]; af = min(af + af0, afmax)
        d[t] = 1.0 if up else -1.0
    return d


@njit(cache=True)
def mean_dev(x, n):
    out = np.full(len(x), np.nan)
    for t in range(n - 1, len(x)):
        m = 0.0
        for j in range(t - n + 1, t + 1):
            m += x[j]
        m /= n
        s = 0.0
        for j in range(t - n + 1, t + 1):
            s += abs(x[j] - m)
        out[t] = s / n
    return out


@njit(cache=True)
def ha_open(o, c4):
    n = len(o); ho = np.empty(n); ho[0] = o[0]
    for t in range(1, n):
        ho[t] = (ho[t - 1] + c4[t - 1]) / 2.0
    return ho


# --------------------------------------------------------------------------- trade simulator
@njit(cache=True)
def sim(o, h, l, c, a, L, S, k, lastofday, intraday, k_lo, k_hi, flat_k, stop_m, tgt_r, sig_exit, maxhold):
    """Entries at a bar's close on L/S; stop = stop_m x ATR; target = tgt_r x stop distance (sig_exit: none, the
    opposite signal closes it, and reverses if allowed). Returns pos and xpx for engine.run."""
    n = len(c)
    pos = np.zeros(n); xpx = np.full(n, np.nan)
    p = 0.0; st = 0.0; tg = 0.0; held = 0
    for t in range(n):
        if p != 0.0:
            held += 1
            ex = np.nan
            if p == 1.0:
                if o[t] <= st:
                    ex = o[t]
                elif l[t] <= st:
                    ex = st
                elif not sig_exit and o[t] >= tg:
                    ex = o[t]
                elif not sig_exit and h[t] >= tg:
                    ex = tg
            else:
                if o[t] >= st:
                    ex = o[t]
                elif h[t] >= st:
                    ex = st
                elif not sig_exit and o[t] <= tg:
                    ex = o[t]
                elif not sig_exit and l[t] <= tg:
                    ex = tg
            if not np.isnan(ex):
                xpx[t] = ex; p = 0.0
            elif sig_exit and ((p == 1.0 and S[t]) or (p == -1.0 and L[t])):
                p = 0.0
            elif intraday and (k[t] >= flat_k or lastofday[t]):
                p = 0.0
            elif (not intraday) and held >= maxhold:
                p = 0.0
        if p == 0.0 and not np.isnan(a[t]) and a[t] > 0:
            ok = True
            if intraday:
                ok = k[t] >= k_lo and k[t] < k_hi and not lastofday[t]
            if ok:
                side = 1.0 if L[t] else (-1.0 if S[t] else 0.0)
                if side != 0.0:
                    p = side; held = 0
                    st = c[t] - side * stop_m * a[t]
                    tg = c[t] + side * tgt_r * stop_m * a[t]
        pos[t] = p
    return pos, xpx
