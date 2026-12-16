"""R4-C indicators (TradingView style, DECLARATION.md). Arrays in, arrays out; NaN until defined."""
import numpy as np
import pandas as pd
from numba import njit


@njit(cache=True)
def ema(x, n):
    """EMA seeded at the first value (declared)."""
    a = 2.0 / (n + 1.0)
    out = np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


@njit(cache=True)
def rma(x, n):
    """Wilder average seeded with the simple mean of the first n values (x must have no NaN from index 0)."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    s = 0.0
    for i in range(n):
        s += x[i]
    out[n - 1] = s / n
    for i in range(n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def sma(x, n):
    """Simple mean of the last n values; NaN while any of them is NaN."""
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).mean().to_numpy()


def rsum(x, n):
    s = sma(x, n)
    return s * n


def stdev(x, n):
    """Population standard deviation over n bars (Pine ta.stdev)."""
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).std(ddof=0).to_numpy()


def true_range(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return tr


def atr(h, l, c, n=14):
    return rma(true_range(h, l, c), n)


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    up = rma(np.maximum(d, 0.0)[1:], n)
    dn = rma(np.maximum(-d, 0.0)[1:], n)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(dn == 0, 100.0, np.where(up == 0, 0.0, 100.0 - 100.0 / (1.0 + up / dn)))
    r = np.where(np.isnan(up) | np.isnan(dn), np.nan, r)
    return np.r_[np.nan, r]


def macd(c, fast=12, slow=26, sig=9):
    m = ema(c, fast) - ema(c, slow)
    s = ema(m, sig)
    return m, s, m - s


def vortex(h, l, c, n=14):
    ph, pl = np.r_[np.nan, h[:-1]], np.r_[np.nan, l[:-1]]
    vmp, vmm = np.abs(h - pl), np.abs(l - ph)
    vmp[0] = vmm[0] = np.nan
    tr = true_range(h, l, c)
    tr[0] = np.nan
    st = rsum(tr, n)
    return rsum(vmp, n) / st, rsum(vmm, n) / st


def bbands(c, n=20, k=2.0):
    mid = sma(c, n)
    sd = stdev(c, n)
    return mid, mid + k * sd, mid - k * sd


def roc(c, n=10):
    out = np.full(len(c), np.nan)
    out[n:] = (c[n:] / c[:-n] - 1.0) * 100.0
    return out


def swma(x):
    """Pine ta.swma: x[3]/6 + x[2]*2/6 + x[1]*2/6 + x/6."""
    out = np.full(len(x), np.nan)
    out[3:] = (x[:-3] + 2 * x[1:-2] + 2 * x[2:-1] + x[3:]) / 6.0
    return out


def rvgi(o, h, l, c, n=10):
    num = rsum(swma(c - o), n)
    den = rsum(swma(h - l), n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den != 0, num / den, 0.0) * np.where(np.isnan(den), np.nan, 1.0)


def rolling_vwap(h, l, c, v, n):
    tp = (h + l + c) / 3.0
    pv, vv = rsum(tp * v, n), rsum(v, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(vv > 0, pv / vv, sma(tp, n))


def cross_up(a, b):
    """a crosses above b on this bar: a > b now and a <= b on the bar before."""
    pa, pb = np.r_[np.nan, a[:-1]], np.r_[np.nan, b[:-1]]
    return (a > b) & (pa <= pb)


def within(x, n):
    """True if x was true on this bar or any of the n-1 bars before."""
    x = np.asarray(x, bool).astype(np.int64)
    cs = np.cumsum(np.r_[0, x])
    idx = np.arange(1, len(x) + 1)
    return (cs[idx] - cs[np.maximum(idx - n, 0)]) > 0


def shift(x, k=1, fill=np.nan):
    x = np.asarray(x)
    out = np.empty_like(x, dtype=float if fill is np.nan else x.dtype)
    out[:k] = fill
    out[k:] = x[:-k]
    return out
