"""M01 EWMAC, M05 Straddle score, M14 Trend Core on one close series; next-open simulator; episodes.

Declaration: results/research_bots/momentum4/DECLARATION.md (main text, "all 15 rules" addendum, mom4a addendum of
2026-12-26). The research thread's helpers (ewvol, scale_forecast, forecast_to_exposure, the breakout inner loop) are
used READ-ONLY from mom4_rules.py (another tester's file). Every rolling / ewm / expanding value uses rows up to the
current bar only. Exposures are decided at a bar's close and filled at the next bar's open (simulate()).
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit
from scipy.special import ndtr

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import mom4_rules as TR  # noqa: E402

RULES = ("M01", "M05", "M14")
SPEEDS = (8, 16, 32, 64)
STR_SHORT = (10, 20, 40, 60)
STR_LONG = (250, 500)
BO_FAST = (20, 40)
BO_SLOW = (80, 160, 320)


def scaled(n, s):
    """Lookback n x scale, rounded half up (21 x 0.5 = 11), at least 1."""
    return max(1, int(math.floor(n * s + 0.5)))


def contracts(expo, B=1):
    """floor(|exposure x B| + 0.5) with the exposure's sign (Pine math.round); NaN -> 0."""
    e = np.nan_to_num(np.asarray(expo, float) * B, nan=0.0)
    return (np.sign(e) * np.floor(np.abs(e) + 0.5)).astype(np.int64)


@njit(cache=True)
def percentrank_prev(x, n):
    """Share of the previous n values that are <= the current one (Pine ta.percentrank / 100); NaN until n exist."""
    m = len(x)
    out = np.full(m, np.nan)
    for t in range(n, m):
        if np.isnan(x[t]):
            continue
        cnt = 0
        ok = True
        for j in range(t - n, t):
            if np.isnan(x[j]):
                ok = False
                break
            if x[j] <= x[t]:
                cnt += 1
        if ok:
            out[t] = cnt / n
    return out


# ------------------------------------------------------------------ M01
def ewmac_components(df, speeds, vol, bpy):
    """{f: scaled EWMAC_f forecast}: raw = (EMA f - EMA 4f) / (close x vol / sqrt(bpy)), thread's scale_forecast."""
    c = df.Close
    den = c * vol / math.sqrt(bpy)
    out = {}
    for f in speeds:
        raw = (c.ewm(span=f, adjust=False).mean() - c.ewm(span=4 * f, adjust=False).mean()) / den
        out[f] = TR.scale_forecast(raw)
    return out


def m01_forecast(comps, speeds):
    m = pd.concat([comps[f] for f in speeds], axis=1).mean(axis=1, skipna=False)
    return (m * 1.13).clip(-20, 20)


# ------------------------------------------------------------------ M05
def straddle_score(close, n):
    """Phi(a) - Phi(b), a = ln(C / lowest close n) / (sd sqrt n), b = ln(highest close n / C) / (sd sqrt n),
    sd = sample stdev of the last n one-bar log returns. NaN where not ready or sd = 0."""
    c = pd.Series(np.asarray(close, float))
    r = np.log(c).diff()
    lo = c.rolling(n, min_periods=n).min()
    hi = c.rolling(n, min_periods=n).max()
    den = r.rolling(n, min_periods=n).std() * math.sqrt(n)
    den = den.where(den > 0)
    a = np.log(c / lo) / den
    b = np.log(hi / c) / den
    s = pd.Series(ndtr(a.to_numpy()) - ndtr(b.to_numpy()))
    s[den.isna().to_numpy() | a.isna().to_numpy()] = np.nan
    return s


def straddle_set(close, ns):
    return pd.concat([straddle_score(close, n) for n in ns], axis=1).mean(axis=1, skipna=False)


def m05_forecast(close, scale):
    sh = straddle_set(close, tuple(scaled(n, scale) for n in STR_SHORT))
    lo = straddle_set(close, tuple(scaled(n, scale) for n in STR_LONG))
    return 20 * (0.25 * sh + 0.75 * lo)


# ------------------------------------------------------------------ M14
def breakout_component(df, n):
    """The thread's breakout_forecast inner loop for one lookback n (no 1.19, no final clip)."""
    hi = df.Close.rolling(n, min_periods=n).max()
    lo = df.Close.rolling(n, min_periods=n).min()
    raw = 40.0 * (df.Close - (hi + lo) / 2) / (hi - lo).replace(0, np.nan)
    sm = raw.ewm(span=max(n // 4, 1), adjust=False).mean()
    return TR.scale_forecast(sm, fallback=0.82)


def softcap(F):
    z = np.asarray(F, float) / 10.0
    return 10.0 * z * np.exp(-(z / 2.5) ** 2 / 2.0)


def fast_weight(up_long, up_short):
    """Weight on the fast group: 0.1 in a correction (long up, short down), 0.6 in a rebound, else 0.5."""
    a, b = np.asarray(up_long, float), np.asarray(up_short, float)
    return np.where((a > 0) & (b < 0), 0.1, np.where((a < 0) & (b > 0), 0.6, 0.5))


def parts(df, scale, bpy, vol):
    sp = tuple(scaled(f, scale) for f in SPEEDS)
    E = ewmac_components(df, sp, vol, bpy)
    return {"speeds": sp, "ewmac": {f0: E[f] for f0, f in zip(SPEEDS, sp)},
            "str_short": straddle_set(df.Close, tuple(scaled(n, scale) for n in STR_SHORT)),
            "str_long": straddle_set(df.Close, tuple(scaled(n, scale) for n in STR_LONG))}


def m14_forecast(df, scale, bpy, vol, P, tf_mult):
    c = df.Close
    E = P["ewmac"]
    B = {n: breakout_component(df, scaled(n, scale)) for n in BO_FAST + BO_SLOW}
    fast = pd.concat([E[8], E[16], B[20], B[40], 20 * P["str_short"]], axis=1).mean(axis=1, skipna=False)
    slow = pd.concat([E[32], E[64], B[80], B[160], B[320], 20 * P["str_long"]], axis=1).mean(axis=1, skipna=False)
    rl = c / c.shift(scaled(252, scale)) - 1
    rs = c / c.shift(scaled(21, scale)) - 1
    r2y = c / c.shift(scaled(504, scale)) - 1
    w = fast_weight(rl.to_numpy(), rs.to_numpy())
    F = softcap(1.15 * (w * fast.to_numpy() + (1 - w) * slow.to_numpy()))
    rank = percentrank_prev(np.asarray(vol, float), 252)
    halve = (F < 0) & (r2y.to_numpy() < 0) & (rank > 2 / 3)
    F = np.where(halve, 0.5 * F, F)
    lr = np.log(c).diff()
    rv = lr.rolling(126 * tf_mult, min_periods=126 * tf_mult).std().to_numpy() * math.sqrt(bpy)
    F = F * np.clip(0.20 / rv, 0.5, 1.5)
    bad = np.isnan(rl.to_numpy()) | np.isnan(rs.to_numpy()) | np.isnan(r2y.to_numpy()) | np.isnan(rv)
    F[bad] = np.nan
    return pd.Series(F, index=df.index)


# ------------------------------------------------------------------ all three rules on one series
def exposure_all(df, scale, bpy, tf_mult):
    """Long/short exposures {rule: Series} for M01, M05, M14 at one lookback scale (clip at 0 for long only).
    tf_mult = 1 on daily bars, 6 on 4h bars (vol estimators keep their span in days)."""
    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame({"Close": np.asarray(df, float)})
    df = df[["Close"]].reset_index(drop=True)
    vol = TR.ewvol(df, span=35 * tf_mult, bpy=bpy)
    P = parts(df, scale, bpy, vol)
    f01 = m01_forecast(P["ewmac"], SPEEDS)
    f05 = 20 * (0.25 * P["str_short"] + 0.75 * P["str_long"])
    f14 = m14_forecast(df, scale, bpy, vol, P, tf_mult)
    return {"M01": TR.forecast_to_exposure(df, f01, vol), "M05": TR.forecast_to_exposure(df, f05, vol),
            "M14": TR.forecast_to_exposure(df, f14, vol), "_vol": vol}


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _simulate(o, c, tgt, gapn):
    n = len(c)
    held = np.zeros(n, np.int64)
    pnl = np.zeros(n)
    pgap = np.zeros(n)          # part of pnl from the position carried over the gap to this bar's open
    chg = np.zeros(n, np.int64)
    chg_px = np.zeros(n)
    forced = np.zeros(n, np.bool_)
    prev = 0
    flat_next = True
    for t in range(n):
        new = 0 if (t == 0 or flat_next) else tgt[t - 1]
        if t > 0:
            pgap[t] = prev * (o[t] - c[t - 1])
        d = abs(new - prev)
        chg[t] += d
        chg_px[t] += d * o[t]
        pnl[t] = pgap[t] + new * (c[t] - o[t])
        held[t] = new
        prev = new
        flat_next = False
        if gapn[t] or t == n - 1:
            if prev != 0:
                chg[t] += abs(prev)
                chg_px[t] += abs(prev) * c[t]
                forced[t] = True
            prev = 0
            flat_next = True
    return held, pnl, pgap, chg, chg_px, forced


def simulate(o, c, tgt, gapn):
    """Contracts tgt[t] decided at bar t's close are held from bar t+1's open. A position is closed at the close of
    the last bar before a data hole (gapn) and at the last bar. pnl = gross points per bar (all contracts);
    chg = contracts traded at the bar; chg_px = sum of |contracts| x fill price (for % costs)."""
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)
    held, pnl, pgap, chg, chg_px, forced = _simulate(f(o), f(c), np.ascontiguousarray(tgt, dtype=np.int64),
                                                     np.ascontiguousarray(gapn, dtype=np.bool_))
    return {"held": held, "pnl": pnl, "pgap": pgap, "chg": chg, "chg_px": chg_px, "forced": forced,
            "o": f(o), "c": f(c)}


def bar_cost(R, cost_pts=None, pct=None, extra_side_pts=0.0):
    """Cost in points per bar: half a round trip per contract changed (pts), or pct/2 of the fill price."""
    if pct is not None:
        return R["chg_px"] * pct / 2.0 + R["chg"] * extra_side_pts
    return R["chg"] * ((cost_pts or 0.0) / 2.0 + extra_side_pts)


def episodes(R, cost_side, cost_side_close=None):
    """Episodes flat -> held -> flat (a sign flip starts a new one): entry bar (filled at its open), exit bar (filled
    at its open, or at its close when forced), side, max |contracts|, net points after costs. cost_side[t] = cost per
    contract per side at bar t's open, cost_side_close[t] at its close (default the same)."""
    held, pgap, forced = R["held"], R["pgap"], R["forced"]
    pin = R["pnl"] - pgap
    cso = np.asarray(cost_side, float)
    csc = cso if cost_side_close is None else np.asarray(cost_side_close, float)
    n = len(held)
    E = []
    cur = None
    prev = 0
    for t in range(n):
        h = int(held[t])
        if cur is not None:
            cur["net"] += pgap[t]
        if prev != 0 and (h == 0 or np.sign(h) != np.sign(prev)):
            cur["net"] -= abs(prev) * cso[t]
            cur["exit_i"] = t
            cur["exit_at"] = "open"
            E.append(cur)
            cur = None
        if h != 0:
            if cur is None:
                cur = {"entry_i": t, "side": int(np.sign(h)), "net": -abs(h) * cso[t], "max": abs(h)}
            elif abs(h) != abs(prev):
                cur["net"] -= abs(h - prev) * cso[t]
            cur["max"] = max(cur["max"], abs(h))
            cur["net"] += pin[t]
            if forced[t]:
                cur["net"] -= abs(h) * csc[t]
                cur["exit_i"] = t
                cur["exit_at"] = "close"
                E.append(cur)
                cur = None
                h = 0
        prev = h
    return {"entry_i": np.array([e["entry_i"] for e in E], np.int64),
            "exit_i": np.array([e["exit_i"] for e in E], np.int64),
            "exit_at_close": np.array([e["exit_at"] == "close" for e in E], bool),
            "side": np.array([e["side"] for e in E], np.int64),
            "max_contracts": np.array([e["max"] for e in E], np.int64),
            "net_pts": np.array([e["net"] for e in E], float)}


# ------------------------------------------------------------------ Pine re-creations (checked in the tests)
def pine_ewm_std(x, span, minp):
    """Port of pandas ewm(span, adjust=False).std() (bias-corrected online algorithm) as written in the Pine scripts."""
    alpha = 2.0 / (span + 1.0)
    out = np.full(len(x), np.nan)
    mean = cov = 0.0
    sw = sw2 = 0.0
    nobs = 0
    started = False
    for i, v in enumerate(x):
        if np.isnan(v):
            continue
        nobs += 1
        if not started:
            mean, cov, sw, sw2, started = v, 0.0, 1.0, 1.0, True
        else:
            sw *= 1 - alpha
            sw2 *= (1 - alpha) ** 2
            old_wt = 1 - alpha
            old_mean = mean
            mean = (old_wt * old_mean + alpha * v) / (old_wt + alpha)
            cov = (old_wt * (cov + (old_mean - mean) ** 2) + alpha * (v - mean) ** 2) / (old_wt + alpha)
            sw += alpha
            sw2 += alpha ** 2
            sw /= old_wt + alpha
            sw2 /= (old_wt + alpha) ** 2
        if nobs >= minp:
            num = sw * sw
            den = num - sw2
            out[i] = math.sqrt(max(num / den * cov, 0.0)) if den > 0 else np.nan
    return out


def pine_phi(x):
    """Normal CDF from the Abramowitz-Stegun 7.1.26 erf approximation (as in the Pine scripts)."""
    x = np.asarray(x, float)
    z = np.abs(x) / math.sqrt(2.0)
    t = 1.0 / (1.0 + 0.3275911 * z)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t \
        * np.exp(-z * z)
    return 0.5 * (1.0 + np.sign(x) * y)
