"""R6-T3 indicators (TradingView style; copies of the round-3 S1 / round-4 crypto4h definitions). NaN until defined."""
import numpy as np
import pandas as pd
from numba import njit


@njit(cache=True)
def ema(x, n):
    """EMA seeded at the first value."""
    a = 2.0 / (n + 1.0)
    out = np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


@njit(cache=True)
def rma(x, n):
    """Wilder average seeded with the simple mean of the first n values."""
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
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).mean().to_numpy()


def stdev(x, n):
    """Population standard deviation (Pine ta.stdev)."""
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


def pctb(c, n=20, k=2.0):
    mid = sma(c, n)
    sd = stdev(c, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (c - (mid - k * sd)) / (2 * k * sd)


def rolling_vwap(h, l, c, v, n):
    """(VWAP, volume-weighted std of the typical price) over the last n bars."""
    tp = (h + l + c) / 3.0
    s = lambda x: pd.Series(x).rolling(n, min_periods=n).sum().to_numpy()
    vv = s(v)
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = s(tp * v) / vv
        var = s(tp * tp * v) / vv - vw * vw
    return vw, np.sqrt(np.maximum(var, 0.0))


def lag(x, k=1, fill=np.nan):
    x = np.asarray(x, float)
    out = np.full(len(x), fill)
    if k < len(x):
        out[k:] = x[:len(x) - k]
    return out


def count_recent(cond, n):
    """Number of True values among the last n bars including this one."""
    cs = np.cumsum(np.r_[0, np.asarray(cond, bool).astype(np.int64)])
    i = np.arange(len(cond))
    return cs[i + 1] - cs[np.maximum(i + 1 - n, 0)]
