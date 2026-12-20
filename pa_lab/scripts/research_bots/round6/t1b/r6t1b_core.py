"""R6-T1b daily dip engine: the round-3 D1 simulator extended (units at entry, failed-bounce exit, intraday exit on
the minute path) plus the indicators of SHORTLIST ideas 6-12.

Declaration: results/research_bots/round6/t1b/DECLARATION.md. Days are positions in the daily series; an entry is
at the close of day i_in; stops (and idea 11's intraday exit) are checked on the price path of each later day (the
daily bar itself, or the 1-minute bars between two 16:00 closes); close exits at the close of day i_out.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round3" / "d1_dip"))
import dipcore as dc  # noqa: E402  (round-3 indicators: sma, rsi, atr, ibs, rv, prior_median)

HOW = {1: "stop", 3: "time", 4: "exit", 5: "fail", 6: "intraday"}
sma, rsi, atr, ibs, rv, prior_median, robust_score = dc.sma, dc.rsi, dc.atr, dc.ibs, dc.rv, dc.prior_median, dc.robust_score


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(c, l, atr_, entry, exitc, H, k, fb, units_in, ix_at, ix_px, po, ph, pl, seg):
    n = len(c)
    oi = np.zeros(n, np.int64); oo = np.zeros(n, np.int64); un = np.zeros(n); p0 = np.zeros(n)
    px = np.zeros(n); at = np.zeros(n); how = np.zeros(n, np.int64)
    m = 0
    inpos = False
    i_in = 0; e0 = 0.0; S = 0.0; units = 1.0; a0 = 0.0; lo_in = 0.0
    for i in range(n):
        stopped = False
        if inpos:
            hit = 0; fill = 0.0
            for j in range(seg[i], seg[i + 1]):
                if po[j] <= S:
                    hit = 1; fill = po[j]
                elif pl[j] <= S:
                    hit = 1; fill = S
                elif j == ix_at[i]:
                    hit = 6; fill = ix_px[i]
                if hit > 0:
                    break
            out_how = hit
            if hit == 0:
                held = i - i_in
                if fb > 0 and held == fb and c[i] < e0 and c[i] < lo_in:
                    out_how = 5; fill = c[i]
                elif exitc[i]:
                    out_how = 4; fill = c[i]
                elif held >= H:
                    out_how = 3; fill = c[i]
            if out_how > 0:
                oi[m] = i_in; oo[m] = i; un[m] = units; p0[m] = e0; px[m] = fill; at[m] = a0; how[m] = out_how
                m += 1
                inpos = False
                stopped = out_how == 1 or out_how == 6
            else:
                continue
        if (not inpos) and (not stopped) and entry[i] and atr_[i] > 0 and i < n - 1:
            inpos = True; i_in = i; e0 = c[i]; a0 = atr_[i]; lo_in = l[i]
            S = e0 - k * a0
            units = units_in[i]
    return oi[:m], oo[:m], un[:m], p0[:m], px[:m], at[:m], how[:m]


def simulate(o, h, l, c, atr_, entry, exitc, H, k, fb=0, units=None, ix_at=None, ix_px=None,
             po=None, ph=None, pl=None, seg=None, raw=False):
    """Long-only trades of one version. entry/exitc: bool per day; H: cap (close of the H-th day after entry);
    k: stop = entry - k x ATR(entry day); fb > 0: failed-bounce exit at the fb-th close (close < entry and < entry-day
    low); units: units bought per entry day (default 1); ix_at/ix_px: per day, the path index and price of an
    intraday exit (-1 = none); po/ph/pl/seg: price path (day i = path bars seg[i]..seg[i+1]-1), default the daily bars."""
    c = np.asarray(c, float); n = len(c)
    if po is None:
        po, ph, pl, seg = np.asarray(o, float), np.asarray(h, float), np.asarray(l, float), np.arange(n + 1)
    a = np.nan_to_num(np.asarray(atr_, float), nan=0.0)
    u = np.ones(n) if units is None else np.asarray(units, float)
    ia = np.full(n, -1, np.int64) if ix_at is None else np.asarray(ix_at, np.int64)
    ip = np.full(n, np.nan) if ix_px is None else np.asarray(ix_px, float)
    r = _sim(c, np.asarray(l, float), a, np.asarray(entry, np.bool_), np.asarray(exitc, np.bool_), int(H), float(k),
             int(fb), u, ia, ip, np.asarray(po, float), np.asarray(ph, float), np.asarray(pl, float),
             np.asarray(seg, np.int64))
    if raw:
        return r
    pts = r[2] * (r[4] - r[3])
    return pd.DataFrame({"i_in": r[0], "i_out": r[1], "units": r[2], "px_in": r[3], "sum_px_in": r[2] * r[3],
                         "px_out": r[4], "pts": pts, "atr": r[5], "how": [HOW[x] for x in r[6]]})


# ------------------------------------------------------------------ pnl
def net_pct(tr, pct_cost=0.0, pts_cost=0.0):
    """Net pnl of each position in % of one unit's entry price (so 2 units = twice the % of 1 unit)."""
    p = tr["pts"].to_numpy(float) - pct_cost * tr["sum_px_in"].to_numpy(float) - pts_cost * tr["units"].to_numpy(float)
    return p / tr["px_in"].to_numpy(float) * 100.0


def net_points(tr, pts_cost):
    return tr["pts"].to_numpy(float) - pts_cost * tr["units"].to_numpy(float)


def book(i_out, vals, n):
    out = np.zeros(n)
    np.add.at(out, np.asarray(i_out, np.int64), np.asarray(vals, float))
    return out


# ------------------------------------------------------------------ indicators (bars up to and including today)
def mfi(h, l, c, v, n=2):
    """Money Flow Index (as round 4's r4e_core.mfi)."""
    tp = (np.asarray(h, float) + np.asarray(l, float) + np.asarray(c, float)) / 3.0
    mf = tp * np.asarray(v, float)
    d = np.r_[np.nan, np.diff(tp)]
    pos = pd.Series(np.where(d > 0, mf, 0.0)).rolling(n, min_periods=n).sum().to_numpy()
    neg = pd.Series(np.where(d < 0, mf, 0.0)).rolling(n, min_periods=n).sum().to_numpy()
    out = np.where(pos + neg > 0, 100.0 * pos / np.where(pos + neg > 0, pos + neg, 1.0), 50.0)
    out[:n] = np.nan
    out[~np.isfinite(mf)] = np.nan
    return out


def rel_volume(v, n=20):
    """Today's volume / mean of the PRIOR n days' volume."""
    s = pd.Series(np.asarray(v, float))
    base = s.shift(1).rolling(n, min_periods=n).mean()
    with np.errstate(invalid="ignore", divide="ignore"):
        return (s / base).where(base > 0).to_numpy()


def wvf(c, l, n=22):
    """Williams VIX Fix = (highest close of n days - today's low) / highest close x 100."""
    hc = pd.Series(np.asarray(c, float)).rolling(n, min_periods=n).max().to_numpy()
    return (hc - np.asarray(l, float)) / hc * 100.0


def wvf_upper(w, n=20, mult=2.0):
    s = pd.Series(np.asarray(w, float))
    return (s.rolling(n, min_periods=n).mean() + mult * s.rolling(n, min_periods=n).std(ddof=0)).to_numpy()


def wvf_spike(w, bbl=20, mult=2.0, lb=50, ph=0.85):
    """ChrisMoody defaults: WVF >= upper Bollinger band OR WVF >= ph x highest WVF of lb days."""
    w = np.asarray(w, float)
    up = wvf_upper(w, bbl, mult)
    rh = pd.Series(w).rolling(lb, min_periods=lb).max().to_numpy() * ph
    with np.errstate(invalid="ignore"):
        return np.nan_to_num(w >= up, nan=0).astype(bool) | np.nan_to_num(w >= rh, nan=0).astype(bool)


def fade(sp):
    """First non-spike day after one or more spike days."""
    sp = np.asarray(sp, bool)
    return np.r_[False, sp[:-1] & ~sp[1:]]


def lower_band(h, l, n_h, n_r, m):
    hh = pd.Series(np.asarray(h, float)).rolling(n_h, min_periods=n_h).max()
    rg = pd.Series(np.asarray(h, float) - np.asarray(l, float)).rolling(n_r, min_periods=n_r).mean()
    return (hh - m * rg).to_numpy()


def cash_move_band(o, c, N):
    """m = close / open - 1 of each session; band = mean |m| over the previous N sessions (today excluded)."""
    m = np.asarray(c, float) / np.asarray(o, float) - 1.0
    band = pd.Series(np.abs(m)).shift(1).rolling(N, min_periods=N).mean().to_numpy()
    return m, band


def prior_quantile(x, n, q):
    """q-quantile of the n values BEFORE today."""
    return pd.Series(np.asarray(x, float)).shift(1).rolling(n, min_periods=n).quantile(q, interpolation="linear").to_numpy()


def month_window(dates, cal, w1, w2):
    """True on days that are among the last w1 or first w2 trading days of their month on the calendar `cal`."""
    cal = pd.DatetimeIndex(sorted(set(pd.DatetimeIndex(cal).normalize())))
    ym = cal.year * 100 + cal.month
    s = pd.Series(np.arange(len(cal)), index=cal)
    g = pd.Series(ym, index=cal)
    first_rank = s.groupby(ym).rank(method="first").to_numpy()
    size = g.groupby(ym).transform("size").to_numpy()
    inw = (first_rank <= w2) | (first_rank > size - w1)
    lut = pd.Series(inw, index=cal)
    return lut.reindex(pd.DatetimeIndex(dates).normalize()).fillna(False).to_numpy(bool)
