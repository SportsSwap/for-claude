"""M04 / M07 / M02 / M06: versions, exposure (through the thread's own code in mom4_rules.py), and plain-loop
replicas of exactly what the Pine scripts compute (pine_*), checked against the pandas code in tests.

Exposure = the thread's direction_to_exposure / forecast_to_exposure with vol = ewvol(span 35 days, bars per year
252 days; x bars per day on 4h). Long only clips at 0. Scale multiplies the lookbacks the functions take as
parameters, rounded half up (DECLARATION addendum).
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mom4_rules as R  # noqa: E402

RULES = ("M04", "M07", "M02", "M06")
NAMES = {"M04": "Dynamic speed", "M07": "AHL sigmoid", "M02": "Breakout (Carver)", "M06": "Cubic (Schmidhuber)"}
SCALES = (0.5, 1.0, 2.0)
BASE_PAIRS = ((8, 24), (16, 48), (32, 96))
BASE_LB = (20, 40, 80, 160, 320)
BASE_H = (16, 32, 64, 128, 256)
M02_SETS = {"fast": (20, 40, 80), "all": BASE_LB, "slow": (80, 160, 320)}


def rnd(x):
    return int(math.floor(x + 0.5))


def as_params(rule, scale=1.0):
    if rule == "M04":
        return {"slow": rnd(252 * scale), "fast": rnd(21 * scale)}
    if rule == "M07":
        return {"pairs": tuple((rnd(a * scale), rnd(b * scale)) for a, b in BASE_PAIRS)}
    if rule == "M02":
        return {"lookbacks": tuple(rnd(n * scale) for n in BASE_LB)}
    if rule == "M06":
        return {"horizons": tuple(rnd(h * scale) for h in BASE_H)}
    raise ValueError(rule)


def pstr(rule, p):
    if rule == "M04":
        return f"slow{p['slow']}_fast{p['fast']}"
    if rule == "M07":
        return "pairs" + "-".join(f"{a}/{b}" for a, b in p["pairs"])
    if rule == "M02":
        return "lb" + "-".join(map(str, p["lookbacks"]))
    return "h" + "-".join(map(str, p["horizons"]))


def main_versions():
    """The 18 declared daily long-only versions; ix = grid index for the neighbour score."""
    V = []
    for i, s in enumerate((189, 252, 315)):
        for j, f in enumerate((21, 42, 63)):
            V.append({"rule": "M04", "params": {"slow": s, "fast": f}, "ix": (i, j)})
    for i, sc in enumerate(SCALES):
        V.append({"rule": "M07", "params": as_params("M07", sc), "ix": (i,), "scale": sc})
    for i, nm in enumerate(("fast", "all", "slow")):
        V.append({"rule": "M02", "params": {"lookbacks": M02_SETS[nm]}, "ix": (i,), "set": nm})
    for i, sc in enumerate(SCALES):
        V.append({"rule": "M06", "params": as_params("M06", sc), "ix": (i,), "scale": sc})
    for v in V:
        v["name"] = f"{v['rule']}_1D_{pstr(v['rule'], v['params'])}_L"
        v["as_sent"] = v["params"] == as_params(v["rule"], 1.0)
    return V


def ext_versions(rules=("M04", "M07")):
    """Extension: bar size {1D, 4h} x scale {0.5, 1, 2} x {long only, long/short} = 12 per rule."""
    V = []
    for rule in rules:
        for tf in ("1D", "4h"):
            for d in ("L", "LS"):
                for i, sc in enumerate(SCALES):
                    p = as_params(rule, sc)
                    V.append({"rule": rule, "tf": tf, "dir": d, "scale": sc, "params": p, "ix": (i,),
                              "name": f"{rule}_{tf}_x{sc:g}_{d}"})
    return V


def exposure(rule, W, p, bpd=1, long_only=True):
    """Exposure on every row of W (DataFrame with Close), from the thread's code as given."""
    vol = R.ewvol(W, span=35 * bpd, bpy=252 * bpd)
    if rule == "M04":
        e = R.direction_to_exposure(W, R.dynamic_speed_weight(W, p["slow"], p["fast"]), vol)
    elif rule == "M07":
        e = R.forecast_to_exposure(W, R.ahl_forecast(W, p["pairs"]), vol)
    elif rule == "M02":
        e = R.forecast_to_exposure(W, R.breakout_forecast(W, p["lookbacks"]), vol)
    elif rule == "M06":
        e = R.forecast_to_exposure(W, R.cubic_forecast(W, p["horizons"]), vol)
    else:
        raise ValueError(rule)
    e = e.to_numpy(float)
    return np.maximum(e, 0.0) if long_only else e


# ------------------------------------------------------------------ plain-loop replicas of the Pine code
def ewm_std_loop(x, span):
    """pandas ewm(span, adjust=False, min_periods=span).std() (bias-corrected), as a bar-by-bar recursion."""
    alpha = 2.0 / (span + 1.0)
    out = np.full(len(x), np.nan)
    mean = np.nan; cov = 0.0; sw = 1.0; sw2 = 1.0; ow = 1.0; nobs = 0
    for i, v in enumerate(x):
        obs = not np.isnan(v)
        nobs += obs
        if not np.isnan(mean):
            sw *= 1 - alpha; sw2 *= (1 - alpha) ** 2; ow *= 1 - alpha
            if obs:
                om = mean
                if mean != v:
                    mean = (ow * om + alpha * v) / (ow + alpha)
                cov = (ow * (cov + (om - mean) ** 2) + alpha * (v - mean) ** 2) / (ow + alpha)
                sw += alpha; sw2 += alpha * alpha; ow += alpha
                sw /= ow; sw2 /= ow * ow; ow = 1.0
        elif obs:
            mean = v
        if nobs >= span:
            num = sw * sw; den = num - sw2
            out[i] = math.sqrt((num / den) * cov) if den > 0 and cov >= 0 else np.nan
    return out


def _quantile_window(v, w, minp, q=0.05):
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        win = v[max(0, i - w + 1):i + 1]
        win = np.sort(win[~np.isnan(win)])
        k = len(win)
        if k >= minp:
            pos = q * (k - 1); lo = int(math.floor(pos)); fr = pos - lo
            out[i] = win[lo] + (fr * (win[lo + 1] - win[lo]) if lo + 1 < k else 0.0)
    return out


def _rstd(x, n, minp):
    """Rolling sample stdev over the last n bars, counting only values that exist, needing minp of them."""
    out = np.full(len(x), np.nan)
    for i in range(len(x)):
        w = x[max(0, i - n + 1):i + 1]
        w = w[~np.isnan(w)]
        if len(w) >= max(minp, 2):
            out[i] = w.std(ddof=1)
    return out


def pine_vol(c, bpd=1):
    span, bpy = 35 * bpd, 252 * bpd
    r = np.r_[np.nan, c[1:] / c[:-1] - 1]
    v = ewm_std_loop(r, span) * math.sqrt(bpy)
    fl = _quantile_window(v, int(2 * bpy), int(bpy / 2))
    return np.where(np.isnan(fl), v, np.maximum(v, fl))


def _ema(x, a):
    out = np.full(len(x), np.nan); m = np.nan
    for i, v in enumerate(x):
        if not np.isnan(v):
            m = v if np.isnan(m) else m + a * (v - m)
        out[i] = m
    return out


def _nanmean(cols):
    M = np.vstack(cols)
    k = (~np.isnan(M)).sum(axis=0)
    s = np.nansum(M, axis=0)
    return np.where(k > 0, s / np.maximum(k, 1), np.nan)


def _scale(raw, fallback=None):
    out = np.full(len(raw), np.nan); s = 0.0; k = 0
    for i, v in enumerate(raw):
        if not np.isnan(v):
            s += abs(v); k += 1
        sc = 10.0 / (s / k) if k >= 20 else np.nan
        if fallback is not None and k < 252:
            sc = fallback
        out[i] = min(max(v * sc, -20.0), 20.0) if not np.isnan(v) else np.nan
    return out


def pine_forecast(rule, c, p):
    c = np.asarray(c, float); n = len(c)
    if rule == "M04":
        w = np.zeros(n)
        for t in range(n):
            if t < p["slow"]:
                continue
            S = np.sign(c[t] / c[t - p["slow"]] - 1); F = np.sign(c[t] / c[t - p["fast"]] - 1)
            w[t] = S if S == F else (0.8 if (S > 0 and F < 0) else (0.2 if (S < 0 and F > 0) else 0.0))
        return w
    if rule == "M07":
        us = []
        sdc = _rstd(c, 63, 63)
        for s, l in p["pairs"]:
            y = (_ema(c, 1 / s) - _ema(c, 1 / l)) / sdc
            z = y / _rstd(y, 252, 126)
            us.append(z * np.exp(-z ** 2 / 4) / 0.89)
        return np.clip(20 * _nanmean(us), -20, 20)
    if rule == "M02":
        fs = []
        for nb in p["lookbacks"]:
            raw = np.full(n, np.nan)
            for t in range(nb - 1, n):
                hi, lo = c[t - nb + 1:t + 1].max(), c[t - nb + 1:t + 1].min()
                raw[t] = 40 * (c[t] - (hi + lo) / 2) / (hi - lo) if hi > lo else np.nan
            fs.append(_scale(_ema(raw, 2 / (max(nb // 4, 1) + 1)), 0.82))
        return np.clip(_nanmean(fs) * 1.19, -20, 20)
    if rule == "M06":
        r = np.r_[0.0, np.log(c[1:] / c[:-1])]
        sd = _rstd(r, 252, 60)
        Rv = np.clip(np.where(np.isnan(sd), 0.0, r / np.where(np.isnan(sd), 1.0, sd)), -6, 6)
        fs = []
        for T in p["horizons"]:
            a = math.exp(-2 / T); Mt = math.sqrt(1 - math.exp(-4 / T))
            Nt = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
            psi = phi = 0.0; f = np.empty(n)
            for i, x in enumerate(Rv):
                psi = a * psi + Mt * x
                phi = a * phi + Nt / Mt * psi
                pp = min(max(phi, -2.5), 2.5)
                f[i] = 0.0 if abs(pp) > 1.78 else pp - pp ** 3 / 1.78 ** 2
            fs.append(f)
        raw = np.mean(fs, axis=0)
        raw[np.isnan(sd)] = np.nan
        return _scale(raw)
    raise ValueError(rule)


def pine_exposure(rule, c, p, bpd=1, long_only=True):
    vol = pine_vol(np.asarray(c, float), bpd)
    f = pine_forecast(rule, c, p)
    e = f * 0.20 / vol if rule == "M04" else (f / 10.0) * 0.20 / vol
    e = np.nan_to_num(np.clip(e, -2, 2), nan=0.0)
    return np.maximum(e, 0.0) if long_only else e
