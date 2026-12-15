"""R3-S1 indicators (numba): EMA, Wilder ATR / ADX / DI, stochastic, CCI, Heikin-Ashi. NaN until defined."""
import numpy as np
from numba import njit


@njit(cache=True)
def ema(x, n):
    a = 2.0 / (n + 1.0)
    out = np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


@njit(cache=True)
def rma(x, n, start=0):
    """Wilder average of x[start:], seeded with the simple mean of its first n values."""
    out = np.full(len(x), np.nan)
    if len(x) - start < n:
        return out
    s = 0.0
    for i in range(start, start + n):
        s += x[i]
    out[start + n - 1] = s / n
    for i in range(start + n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


@njit(cache=True)
def true_range(h, l, c):
    tr = np.empty(len(c))
    tr[0] = h[0] - l[0]
    for i in range(1, len(c)):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    return tr


@njit(cache=True)
def atr(h, l, c, n):
    return rma(true_range(h, l, c), n)


@njit(cache=True)
def adx(h, l, c, n):
    """(ADX, +DI, -DI), Wilder."""
    m = len(c)
    pdm = np.zeros(m)
    mdm = np.zeros(m)
    for i in range(1, m):
        up = h[i] - h[i - 1]
        dn = l[i - 1] - l[i]
        if up > dn and up > 0:
            pdm[i] = up
        if dn > up and dn > 0:
            mdm[i] = dn
    a = atr(h, l, c, n)
    pdi = 100.0 * rma(pdm, n) / a
    mdi = 100.0 * rma(mdm, n) / a
    dx = np.full(m, np.nan)
    for i in range(n - 1, m):
        s = pdi[i] + mdi[i]
        dx[i] = 100.0 * abs(pdi[i] - mdi[i]) / s if s > 0 else 0.0
    return rma(dx, n, n - 1), pdi, mdi


@njit(cache=True)
def sma(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        s = 0.0
        ok = True
        for j in range(i - n + 1, i + 1):
            if np.isnan(x[j]):
                ok = False
                break
            s += x[j]
        if ok:
            out[i] = s / n
    return out


@njit(cache=True)
def stoch(h, l, c, n, smooth, dn):
    """(%K, %D): %K = SMA(smooth) of the raw n-bar stochastic, %D = SMA(dn) of %K."""
    m = len(c)
    raw = np.full(m, np.nan)
    for i in range(n - 1, m):
        hh = h[i - n + 1]
        ll = l[i - n + 1]
        for j in range(i - n + 2, i + 1):
            hh = max(hh, h[j])
            ll = min(ll, l[j])
        raw[i] = 100.0 * (c[i] - ll) / (hh - ll) if hh > ll else 50.0
    k = sma(raw, smooth)
    return k, sma(k, dn)


@njit(cache=True)
def cci(h, l, c, n):
    m = len(c)
    tp = (h + l + c) / 3.0
    out = np.full(m, np.nan)
    for i in range(n - 1, m):
        mu = 0.0
        for j in range(i - n + 1, i + 1):
            mu += tp[j]
        mu /= n
        md = 0.0
        for j in range(i - n + 1, i + 1):
            md += abs(tp[j] - mu)
        md /= n
        out[i] = (tp[i] - mu) / (0.015 * md) if md > 0 else 0.0
    return out


@njit(cache=True)
def heikin(o, h, l, c):
    """(HA open, HA close)."""
    hc = (o + h + l + c) / 4.0
    ho = np.empty(len(c))
    ho[0] = (o[0] + c[0]) / 2.0
    for i in range(1, len(c)):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2.0
    return ho, hc
