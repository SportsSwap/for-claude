"""R3-D1 daily dip toolkit: indicators, one simulator for every idea, pnl/cost helpers, robust score.

Rules: results/research_bots/round3/d1_dip/COMMON_RULES.md. Days are positions in the daily series; an entry happens
at the close of day i_in; stops/targets are checked on the price path of each later day (the daily bar itself on
daily data, or the 1-minute bars between two 16:00 closes); close exits at the close of day i_out.
"""
import numpy as np
import pandas as pd
from numba import njit

HOW = {1: "stop", 2: "target", 3: "time", 4: "exit"}


# ------------------------------------------------------------------ indicators (bars up to and including today)
def sma(c, n):
    c = np.asarray(c, float)
    out = np.full(len(c), np.nan)
    if len(c) >= n:
        cs = np.cumsum(np.r_[0.0, c])
        out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out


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
    """Wilder's RSI: first value from simple averages of the first n changes, then Wilder smoothing."""
    return _rsi(np.asarray(c, float), int(n))


def atr(h, l, c, n=14):
    """Simple mean of the last n true ranges (the first bar has no true range)."""
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    tr = np.full(len(c), np.nan)
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    if len(c) > n:
        cs = np.cumsum(np.r_[0.0, tr[1:]])
        out[n:] = (cs[n:] - cs[:-n]) / n
    return out


def ibs(h, l, c):
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    rng = h - l
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1.0), np.nan)


def rv(c, n=20):
    """Standard deviation of the last n daily log close-to-close returns."""
    r = pd.Series(np.r_[np.nan, np.diff(np.log(np.asarray(c, float)))])
    return r.rolling(n).std().to_numpy()


def prior_median(x, n=252):
    """Median of the n values BEFORE today (today excluded)."""
    return pd.Series(np.asarray(x, float)).shift(1).rolling(n, min_periods=n).median().to_numpy()


def lowest_close(c, n):
    """True when today's close is the lowest of the last n closes (today included)."""
    s = pd.Series(np.asarray(c, float))
    return (s <= s.rolling(n, min_periods=n).min()).to_numpy()


def highest_close(c, n):
    s = pd.Series(np.asarray(c, float))
    return (s >= s.rolling(n, min_periods=n).max()).to_numpy()


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(c, atr_, entry, exitc, H, k, R, side, touch, add_mode, add_sig, ladder, po, ph, pl, seg):
    n = len(c)
    oi = np.zeros(n, np.int64); oo = np.zeros(n, np.int64); un = np.zeros(n); p0 = np.zeros(n); spx = np.zeros(n)
    px = np.zeros(n); pts = np.zeros(n); at = np.zeros(n); how = np.zeros(n, np.int64)
    m = 0
    inpos = False
    i_in = 0; e0 = 0.0; S = 0.0; T = 0.0; units = 0.0; sw = 0.0; last = 0.0; nadd = 0; a0 = 0.0
    for i in range(n):
        stopped = False
        if inpos:
            hit = 0; fill = 0.0
            for j in range(seg[i], seg[i + 1]):
                if side == 1:
                    if po[j] <= S:
                        hit = 1; fill = po[j]
                    elif R > 0 and (po[j] > T or (touch and po[j] >= T)):
                        hit = 2; fill = po[j]
                    elif pl[j] <= S:
                        hit = 1; fill = S
                    elif R > 0 and (ph[j] > T or (touch and ph[j] >= T)):
                        hit = 2; fill = T
                else:
                    if po[j] >= S:
                        hit = 1; fill = po[j]
                    elif R > 0 and (po[j] < T or (touch and po[j] <= T)):
                        hit = 2; fill = po[j]
                    elif ph[j] >= S:
                        hit = 1; fill = S
                    elif R > 0 and (pl[j] < T or (touch and pl[j] <= T)):
                        hit = 2; fill = T
                if hit > 0:
                    break
            out_how = hit
            if hit == 0:
                held = i - i_in
                if exitc[i]:
                    out_how = 4; fill = c[i]
                elif held >= H:
                    out_how = 3; fill = c[i]
            if out_how > 0:
                oi[m] = i_in; oo[m] = i; un[m] = units; p0[m] = e0; spx[m] = sw; px[m] = fill
                pts[m] = side * (units * fill - sw); at[m] = a0; how[m] = out_how
                m += 1
                inpos = False
                stopped = out_how == 1 or out_how == 2
            else:
                if nadd < len(ladder):
                    do = False
                    if add_mode == 1 and add_sig[i]:
                        do = True
                    elif add_mode == 2 and side * (c[i] - last) < 0:
                        do = True
                    if do:
                        units += ladder[nadd]; sw += ladder[nadd] * c[i]; last = c[i]; nadd += 1
                continue
        if (not inpos) and (not stopped) and entry[i] and atr_[i] > 0 and i < n - 1:
            inpos = True; i_in = i; e0 = c[i]; a0 = atr_[i]
            S = e0 - side * k * a0; T = e0 + side * R * k * a0
            units = 1.0; sw = e0; last = e0; nadd = 0
    return oi[:m], oo[:m], un[:m], p0[:m], spx[:m], px[:m], pts[:m], at[:m], how[:m]


def simulate(o, h, l, c, atr_, entry, exitc, H, k, R=0.0, side=1, touch=False, add_mode=0, add_sig=None,
             ladder=None, po=None, ph=None, pl=None, seg=None):
    """Trades of one version. entry/exitc: bool per day (signal at that close / strength exit at that close).
    H: time stop (close of the H-th day after entry); k: stop = k x ATR from the first entry; R > 0: target R x k x ATR.
    add_mode 1: add ladder units at closes with add_sig; 2: at closes beyond the last entry price (lower for longs).
    po/ph/pl/seg: the price path (day i = path bars seg[i]..seg[i+1]-1); default = the daily bars themselves."""
    c = np.asarray(c, float); n = len(c)
    if po is None:
        po, ph, pl, seg = np.asarray(o, float), np.asarray(h, float), np.asarray(l, float), np.arange(n + 1)
    a = np.nan_to_num(np.asarray(atr_, float), nan=0.0)
    add_sig = np.zeros(n, np.bool_) if add_sig is None else np.asarray(add_sig, np.bool_)
    ladder = np.zeros(0) if ladder is None else np.asarray(ladder, float)
    r = _sim(c, a, np.asarray(entry, np.bool_), np.asarray(exitc, np.bool_), int(H), float(k), float(R), int(side),
             bool(touch), int(add_mode), add_sig, ladder, np.asarray(po, float), np.asarray(ph, float),
             np.asarray(pl, float), np.asarray(seg, np.int64))
    return pd.DataFrame({"i_in": r[0], "i_out": r[1], "side": int(side), "units": r[2], "px_in": r[3], "sum_px_in": r[4],
                         "px_out": r[5], "pts": r[6], "atr": r[7], "how": [HOW[x] for x in r[8]]})


def simulate_daily(o, h, l, c, atr_, entry, exitc, **kw):
    return simulate(o, h, l, c, atr_, entry, exitc, **kw)


# ------------------------------------------------------------------ pnl and costs
def net_points(tr, pts_cost):
    """Net index points of each position; each unit pays pts_cost a round trip."""
    return tr["pts"].to_numpy(float) - pts_cost * tr["units"].to_numpy(float)


def net_pct(tr, pct_cost=0.0, pts_cost=0.0):
    """Net pnl of each position in % of the first entry price (pct cost charged on each unit's entry price)."""
    p = tr["pts"].to_numpy(float) - pct_cost * tr["sum_px_in"].to_numpy(float) - pts_cost * tr["units"].to_numpy(float)
    return p / tr["px_in"].to_numpy(float) * 100.0


def book(tr, vals, n):
    """Daily series of length n with each trade's value booked on its exit day."""
    out = np.zeros(n)
    np.add.at(out, tr["i_out"].to_numpy(np.int64), np.asarray(vals, float))
    return out


# ------------------------------------------------------------------ robust score
def robust_score(df, col, ordered, categorical):
    """Own value averaged with the +/-1-step neighbours on each ordered setting, within the same categorical group.
    Ordered settings are ranked over their distinct values in df."""
    ranks = {d: {v: i for i, v in enumerate(sorted(df[d].dropna().unique()))} for d in ordered}
    keys = []
    lut = {}
    for idx, row in enumerate(df.itertuples(index=False)):
        r = row._asdict()
        cat = tuple(r[d] for d in categorical)
        o = tuple(ranks[d].get(r[d], -999) for d in ordered)
        keys.append((cat, o))
        lut[(cat, o)] = df[col].iloc[idx]
    out = np.empty(len(df))
    for idx, (cat, o) in enumerate(keys):
        vals = [lut[(cat, o)]]
        for dm in range(len(o)):
            for st in (-1, 1):
                j = list(o); j[dm] += st
                v = lut.get((cat, tuple(j)))
                if v is not None:
                    vals.append(v)
        out[idx] = float(np.nanmean(vals)) if np.isfinite(vals[0]) else np.nan
    return out
