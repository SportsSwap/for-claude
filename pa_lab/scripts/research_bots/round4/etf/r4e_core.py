"""R4-E core: indicators, one long-only daily simulator with honest fills, daily returns, metrics.

Fill rules (CLAUDE.md 2, DECLARATION.md): entries at a close fill at that close, "open" mode fills at the next day's
open; stops fill on a touch or at the open if the bar opens through them; targets only when price trades THROUGH
(touch=True variant fills on a touch); stop assumed first if both are inside one bar; close exits at that close.
Bars may carry span open/high/low (os/hs/ls: whole span since the previous close, e.g. MNQ overnight) used for stop
and target checks on days after the entry day; by default they equal the bar itself.
"""
import math

import numpy as np
import pandas as pd
from numba import njit

HOW = {0: "open", 1: "stop", 2: "target", 3: "exit", 4: "time"}


class Bars:
    def __init__(self, o, h, l, c, v=None):
        self.o, self.h, self.l, self.c = (np.asarray(x, float) for x in (o, h, l, c))
        self.os, self.hs, self.ls = self.o.copy(), self.h.copy(), self.l.copy()
        self.v = None if v is None else np.asarray(v, float)

    def __len__(self):
        return len(self.c)


# ------------------------------------------------------------------ indicators (values use bars up to today)
def sma(x, n):
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).mean().to_numpy()


@njit(cache=True)
def _rsi(c, n):
    out = np.full(len(c), np.nan)
    if len(c) <= n:
        return out
    au = 0.0; ad = 0.0
    for j in range(1, n + 1):
        d = c[j] - c[j - 1]
        if d > 0:
            au += d
        else:
            ad -= d
    au /= n; ad /= n
    out[n] = 100.0 if ad == 0 else 100.0 - 100.0 / (1.0 + au / ad)
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]
        au = (au * (n - 1) + max(d, 0.0)) / n
        ad = (ad * (n - 1) + max(-d, 0.0)) / n
        out[i] = 100.0 if ad == 0 else 100.0 - 100.0 / (1.0 + au / ad)
    return out


def rsi(c, n):
    """Wilder RSI (first value from simple averages of the first n changes)."""
    return _rsi(np.asarray(c, float), int(n))


def mfi(h, l, c, v, n=2):
    """Money Flow Index: typical price x volume summed over n days, split by whether typical price rose or fell."""
    tp = (np.asarray(h, float) + np.asarray(l, float) + np.asarray(c, float)) / 3.0
    mf = tp * np.asarray(v, float)
    d = np.r_[np.nan, np.diff(tp)]
    pos = pd.Series(np.where(d > 0, mf, 0.0)).rolling(n, min_periods=n).sum().to_numpy()
    neg = pd.Series(np.where(d < 0, mf, 0.0)).rolling(n, min_periods=n).sum().to_numpy()
    out = np.where(pos + neg > 0, 100.0 * pos / np.where(pos + neg > 0, pos + neg, 1.0), 50.0)
    out[:n] = np.nan
    return out


def atr(h, l, c, n=14):
    """Simple mean of the last n true ranges."""
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    tr = np.r_[h[0] - l[0], np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))]
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()


def ema(x, n):
    return pd.Series(np.asarray(x, float)).ewm(span=n, adjust=False).mean().to_numpy()


def macd_long(c, fast=12, slow=144, sig=9, warm=200):
    m = ema(c, fast) - ema(c, slow)
    s = ema(m, sig)
    on = m > s
    on[:warm] = False
    return on


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(o, h, l, c, os_, hs, ls, entry, exitc, mode_open, stop_k, tgt_R, atr_, max_hold, touch):
    n = len(c)
    out = np.zeros((n, 6))      # i_sig, i_in, px_in, i_out, px_out, how
    k = 0
    i = 0
    while i < n:
        if not entry[i]:
            i += 1; continue
        sig = i
        if mode_open:
            if i + 1 >= n:
                break
            j0 = i + 1; px = o[j0]
        else:
            j0 = i; px = c[i]
        stop = -1e300; tgt = 1e300
        if stop_k > 0 and atr_[sig] == atr_[sig]:
            stop = px - stop_k * atr_[sig]
            if tgt_R > 0:
                tgt = px + tgt_R * stop_k * atr_[sig]
        how = 0; xo = n - 1; xp = c[n - 1]
        j = j0
        while j < n:
            first = mode_open and j == j0
            if not (j == j0 and not mode_open):          # an entry at a close is not checked on its own bar
                if first:
                    lo = l[j]; hi = h[j]; op = 1e300; opu = -1e300
                else:
                    lo = ls[j]; hi = hs[j]; op = os_[j]; opu = os_[j]
                if op <= stop:
                    how = 1; xo = j; xp = op; break
                if lo <= stop:
                    how = 1; xo = j; xp = stop; break
                if opu > tgt or (touch and opu >= tgt):
                    how = 2; xo = j; xp = opu; break
                if hi > tgt or (touch and hi >= tgt):
                    how = 2; xo = j; xp = tgt; break
                if exitc[j]:
                    how = 3; xo = j; xp = c[j]; break
                if max_hold > 0 and j - j0 >= max_hold:
                    how = 4; xo = j; xp = c[j]; break
            j += 1
        out[k, 0] = sig; out[k, 1] = j0; out[k, 2] = px; out[k, 3] = xo; out[k, 4] = xp; out[k, 5] = how
        k += 1
        if how == 0:
            break
        i = xo + 1
    return out[:k]


def simulate(b, entry, exitc, mode="close", stop_k=0.0, tgt_R=0.0, atr=None, max_hold=0, touch=False):
    n = len(b)
    a = np.full(n, np.nan) if atr is None else np.asarray(atr, float)
    r = _sim(b.o, b.h, b.l, b.c, b.os, b.hs, b.ls, np.asarray(entry, np.bool_), np.asarray(exitc, np.bool_),
             mode == "open", float(stop_k or 0), float(tgt_R or 0), a, int(max_hold or 0), bool(touch))
    t = pd.DataFrame({"i_sig": r[:, 0].astype(np.int64), "i_in": r[:, 1].astype(np.int64), "px_in": r[:, 2],
                      "i_out": r[:, 3].astype(np.int64), "px_out": r[:, 4],
                      "how": [HOW[int(x)] for x in r[:, 5]]})
    return t


def daily_returns(b, t, cost=0.0):
    """Daily % return of a fully invested long position (trades t), cost per side (fraction) on entry and exit days."""
    n = len(b); r = np.zeros(n); c = b.c
    for a, pi, z, po in zip(t.i_in.to_numpy(), t.px_in.to_numpy(), t.i_out.to_numpy(), t.px_out.to_numpy()):
        if a == z:
            r[a] += po / pi - 1
        else:
            r[a] += c[a] / pi - 1
            r[a + 1:z] += c[a + 1:z] / c[a:z - 1] - 1
            r[z] += po / c[z - 1] - 1
        r[a] -= cost; r[z] -= cost
    return r


def daily_points(b, t, pts_cost=0.0):
    """Daily index-point pnl of 1 contract; the round-trip cost in points is booked on the exit day."""
    n = len(b); p = np.zeros(n); c = b.c
    for a, pi, z, po in zip(t.i_in.to_numpy(), t.px_in.to_numpy(), t.i_out.to_numpy(), t.px_out.to_numpy()):
        if a == z:
            p[a] += po - pi
        else:
            p[a] += c[a] - pi
            p[a + 1:z] += c[a + 1:z] - c[a:z - 1]
            p[z] += po - c[z - 1]
        p[z] -= pts_cost
    return p


def trade_returns(t, cost=0.0):
    return (t.px_out / t.px_in - 1 - 2 * cost).to_numpy()


# ------------------------------------------------------------------ metrics
def sharpe(r):
    r = np.asarray(r, float)
    if len(r) < 2:
        return 0.0
    sd = r.std(ddof=1)
    return float(r.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def metrics(dates, r):
    """CAGR (compounded, calendar time), Sharpe (daily, sqrt 252), worst drop (compounded, fraction)."""
    r = np.asarray(r, float)
    if len(r) == 0:
        return {"cagr": np.nan, "sharpe": 0.0, "worst_drop": 0.0, "total": 0.0}
    eq = np.cumprod(1 + r)
    d = pd.to_datetime(np.asarray(dates))
    yrs = max((d[-1] - d[0]).days / 365.25, 1 / 365.25)
    peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
    return {"cagr": float(eq[-1] ** (1 / yrs) - 1) if eq[-1] > 0 else -1.0, "sharpe": sharpe(r),
            "worst_drop": float((1 - eq / peak).max()), "total": float(eq[-1] - 1)}


def trade_stats(t, cost, mask_in):
    tt = t[mask_in[t.i_in.to_numpy()]] if len(t) else t
    tr = trade_returns(tt, cost) if len(tt) else np.zeros(0)
    return {"trades": int(len(tt)), "win": float((tr > 0).mean()) if len(tr) else np.nan,
            "avg_trade": float(tr.mean()) if len(tr) else np.nan}


def exposure(n, t, mask):
    on = np.zeros(n, bool)
    for a, z in zip(t.i_in.to_numpy(), t.i_out.to_numpy()):
        on[a:z + 1] = True
    return float(on[mask].mean()) if mask.any() else 0.0


# ------------------------------------------------------------------ synthetic data
def random_walk(n, seed=0, sigma=0.012, start="1995-01-02", price0=100.0):
    """Driftless (in log terms, centred so mean simple return ~0) daily OHLC with gaps; returns (Bars, dates)."""
    rng = np.random.default_rng(seed)
    gap = rng.standard_normal(n) * sigma * 0.3
    body = rng.standard_normal(n) * sigma * 0.9
    lc = np.cumsum(gap + body) - np.arange(1, n + 1) * 0.5 * sigma ** 2 * (0.09 + 0.81)
    c = price0 * np.exp(lc)
    o = c / np.exp(body)
    ext = np.abs(rng.standard_normal((2, n))) * sigma * 0.5
    h = np.maximum(o, c) * np.exp(ext[0]); l = np.minimum(o, c) * np.exp(-ext[1])
    v = rng.integers(1000, 2000, n).astype(float)
    return Bars(o, h, l, c, v), pd.bdate_range(start, periods=n).values


def resample_bars(b, rng, start=1):
    """Market-structure null: from `start` on every day takes the moves (gap from the previous close, high/low/close
    against its open, and its volume) of a random real day (with replacement); prices are rebuilt by compounding."""
    n = len(b)
    idx = np.arange(n)
    idx[start:] = rng.integers(start, n, n - start)
    pc = np.r_[b.c[0], b.c[:-1]]
    g = np.log(b.o / pc); hh = np.log(b.h / b.o); ll = np.log(b.l / b.o); cc = np.log(b.c / b.o)
    gs = np.log(b.os / pc); hs = np.log(b.hs / b.o); ls = np.log(b.ls / b.o)
    lc = np.log(b.c).copy()
    lc[start:] = np.log(b.c[start - 1]) + np.cumsum(g[idx[start:]] + cc[idx[start:]])
    lo = lc - cc[idx]
    lo[:start] = np.log(b.o[:start])
    nb = Bars(np.exp(lo), np.exp(lo + hh[idx]), np.exp(lo + ll[idx]), np.exp(lc),
              None if b.v is None else b.v[idx])
    pcn = np.r_[nb.c[0], nb.c[:-1]]
    nb.os = np.where(np.arange(n) >= start, pcn * np.exp(gs[idx]), b.os)
    nb.hs = np.where(np.arange(n) >= start, np.exp(lo + hs[idx]), b.hs)
    nb.ls = np.where(np.arange(n) >= start, np.exp(lo + ls[idx]), b.ls)
    for a in ("h", "hs"):
        setattr(nb, a, np.maximum(getattr(nb, a), np.maximum(nb.o, nb.c)))
    for a in ("l", "ls"):
        setattr(nb, a, np.minimum(getattr(nb, a), np.minimum(nb.o, nb.c)))
    return nb
