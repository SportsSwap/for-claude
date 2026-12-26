"""Momentum 4 (results/research_bots/momentum4/DECLARATION.md): the research thread's code (mom4_rules.py) checked
against hand-computed cases, an independent loop version of each formula, and a no-look-ahead (truncation) test.
Also the plain-loop replicas used to check the Pine ports (mom4_four.pine_*) against the pandas code."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum4"))
import mom4_rules as R  # noqa: E402
import mom4_four as F  # noqa: E402


def frame(c):
    return pd.DataFrame({"Close": np.asarray(c, float)})


def rand_close(n, seed=0, sig=0.012, drift=0.0004):
    rng = np.random.default_rng(seed)
    return 100 * np.exp(np.cumsum(rng.normal(drift, sig, n)))


# ------------------------------------------------------------------ hand cases
def test_dynamic_speed_weight_hand():
    w = R.dynamic_speed_weight(frame([10, 11, 12, 11, 10, 11, 13]), slow=3, fast=1)
    # bar 3: S + (11 vs 10), F - (11 vs 12) -> correction 0.8; bar 4: both - -> -1;
    # bar 5: S - (11 vs 12), F + (11 vs 10) -> rebound 0.2; bar 6: both + -> 1; bars 0-2: no slow history -> 0
    assert np.allclose(w.values, [0, 0, 0, 0.8, -1, 0.2, 1])


def test_exposure_functions_hand():
    f = pd.Series([10, 20, -5, np.nan]); v = pd.Series([0.2, 0.1, 0.4, 0.2])
    assert np.allclose(R.forecast_to_exposure(None, f, v).values, [1.0, 2.0, -0.25, 0.0])
    d = pd.Series([1, 0.8, -1]); v2 = pd.Series([0.1, 0.2, 0.05])
    assert np.allclose(R.direction_to_exposure(None, d, v2).values, [2.0, 0.8, -2.0])


def test_scale_forecast_hand():
    raw = pd.Series([5.0] * 300)
    s = R.scale_forecast(raw)
    assert s.iloc[:19].isna().all() and np.allclose(s.iloc[19:], 10.0)       # mean |raw| needs 20 values
    s2 = R.scale_forecast(raw, fallback=0.82)
    assert np.allclose(s2.iloc[:251], 4.1) and np.allclose(s2.iloc[251:], 10.0)   # fallback until 252 values
    raw3 = pd.Series([1.0] * 19 + [100.0])
    assert R.scale_forecast(raw3).iloc[-1] == 20.0                          # 100 x 10 / 5.95 -> clipped at 20


def test_breakout_hand():
    f = R.breakout_forecast(frame([1, 2, 3, 2, 4]), lookbacks=(2,))
    # raw = 40 (c - mid) / (hi - lo): 20, 20, -20, 20; span 1 -> no smoothing; fallback 0.82; x 1.19
    exp = np.array([np.nan, 20, 20, -20, 20]) * 0.82 * 1.19
    assert np.isnan(f.iloc[0]) and np.allclose(f.iloc[1:], exp[1:])


def test_ahl_sigmoid_peak():
    z = math.sqrt(2)
    assert 20 * z * math.exp(-z * z / 4) / 0.89 == pytest.approx(19.27, abs=0.01)


# ------------------------------------------------------------------ independent loop versions
def _ema(x, a):
    out = np.empty(len(x)); m = x[0]
    for i, v in enumerate(x):
        m = v if i == 0 else m + a * (v - m)
        out[i] = m
    return out


def _rstd(x, n, minp):
    out = np.full(len(x), np.nan)
    for i in range(len(x)):
        w = x[max(0, i - n + 1):i + 1]
        w = w[~np.isnan(w)]
        if len(w) >= minp and len(w) > 1:
            out[i] = w.std(ddof=1)
    return out


def _nanmean_rows(cols):
    M = np.vstack(cols)
    out = np.full(M.shape[1], np.nan)
    ok = ~np.isnan(M).all(axis=0)
    out[ok] = np.nanmean(M[:, ok], axis=0)
    return out


def test_ahl_matches_loop():
    c = rand_close(700, 1)
    us = []
    for s, l in ((8, 24), (16, 48), (32, 96)):
        x = _ema(c, 1 / s) - _ema(c, 1 / l)
        y = x / _rstd(c, 63, 63)
        z = y / _rstd(y, 252, 126)
        us.append(z * np.exp(-z ** 2 / 4) / 0.89)
    exp = np.clip(20 * _nanmean_rows(us), -20, 20)
    got = R.ahl_forecast(frame(c)).values
    assert np.allclose(got, exp, equal_nan=True, atol=1e-10)
    assert np.isnan(got[:62 + 125]).all() and not np.isnan(got[62 + 125])


def _scale(raw, fallback=None):
    out = np.full(len(raw), np.nan); s = 0.0; k = 0
    for i, v in enumerate(raw):
        if not np.isnan(v):
            s += abs(v); k += 1
        sc = 10.0 / (s / k) if k >= 20 else np.nan
        if fallback is not None and k < 252:
            sc = fallback
        out[i] = np.clip(v * sc, -20, 20) if not np.isnan(v) else np.nan
    return out


def test_breakout_matches_loop():
    c = rand_close(900, 2)
    fs = []
    for n in (20, 40, 80, 160, 320):
        raw = np.full(len(c), np.nan)
        for i in range(n - 1, len(c)):
            hi, lo = c[i - n + 1:i + 1].max(), c[i - n + 1:i + 1].min()
            raw[i] = 40 * (c[i] - (hi + lo) / 2) / (hi - lo)
        a = 2 / (max(n // 4, 1) + 1)
        sm = np.full(len(c), np.nan); m = np.nan
        for i, v in enumerate(raw):
            if not np.isnan(v):
                m = v if np.isnan(m) else m + a * (v - m)
            sm[i] = m
        fs.append(_scale(sm, 0.82))
    exp = np.clip(_nanmean_rows(fs) * 1.19, -20, 20)
    assert np.allclose(R.breakout_forecast(frame(c)).values, exp, equal_nan=True, atol=1e-10)


def test_cubic_matches_loop():
    c = rand_close(800, 3)
    r = np.r_[0.0, np.diff(np.log(c))]
    sd = _rstd(r, 252, 60)
    Rv = np.clip(np.nan_to_num(r / sd), -6, 6)
    fs = []
    for T in (16, 32, 64, 128, 256):
        a = math.exp(-2 / T); Mt = math.sqrt(1 - math.exp(-4 / T))
        Nt = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
        psi = phi = 0.0; f = np.empty(len(c))
        for i, x in enumerate(Rv):
            psi = a * psi + Mt * x
            phi = a * phi + Nt / Mt * psi
            p = min(max(phi, -2.5), 2.5)
            f[i] = 0.0 if abs(p) > 1.78 else p - p ** 3 / 1.78 ** 2
        fs.append(f)
    raw = np.mean(fs, axis=0)
    raw[np.isnan(sd)] = np.nan
    exp = _scale(raw)
    assert np.allclose(R.cubic_forecast(frame(c)).values, exp, equal_nan=True, atol=1e-10)


def test_cubic_impulse_two_steps():
    T = 16
    a = math.exp(-2 / T); Mt = math.sqrt(1 - math.exp(-4 / T))
    Nt = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
    psi = phi = 0.0; out = []
    for x in (1.0, 0.0):
        psi = a * psi + Mt * x
        phi = a * phi + Nt / Mt * psi
        out.append(phi)
    assert out[0] == pytest.approx(Nt) and out[1] == pytest.approx(2 * a * Nt)


def test_ewvol_floor_and_pandas_recursion():
    c = rand_close(1500, 4)
    v = R.ewvol(frame(c))
    r = pd.Series(c).pct_change()
    raw = r.ewm(span=35, adjust=False, min_periods=35).std() * math.sqrt(252)
    assert np.allclose(F.ewm_std_loop(r.values, 35), raw.values / math.sqrt(252), equal_nan=True, atol=1e-12)
    fl = raw.rolling(504, min_periods=126).quantile(0.05)
    assert np.allclose(v.values, np.maximum(raw, fl.fillna(raw)).values, equal_nan=True)
    # a calm stretch after a wild one: the 5% floor lifts the vol
    wild = rand_close(700, 5, sig=0.03)
    c2 = np.r_[wild, wild[-1] * rand_close(80, 6, sig=0.002, drift=0.0) / 100]
    v2 = R.ewvol(frame(c2)).values
    r2 = pd.Series(c2).pct_change().ewm(span=35, adjust=False, min_periods=35).std().values * math.sqrt(252)
    ok = ~np.isnan(r2)
    assert (v2[ok] >= r2[ok]).all() and v2[-1] > r2[-1] * 1.2


# ------------------------------------------------------------------ no look-ahead
@pytest.mark.parametrize("fn", [lambda d: R.ewvol(d), lambda d: R.dynamic_speed_weight(d), lambda d: R.ahl_forecast(d),
                                lambda d: R.breakout_forecast(d), lambda d: R.cubic_forecast(d)])
def test_no_lookahead_truncation(fn):
    c = rand_close(1200, 7)
    full = fn(frame(c)).values
    for k in (300, 640, 1000):
        part = fn(frame(c[:k])).values
        assert np.allclose(part, full[:k], equal_nan=True, atol=1e-10)


# ------------------------------------------------------------------ Pine replicas (plain loops, as the Pine does)
@pytest.mark.parametrize("rule", ["M04", "M07", "M02", "M06"])
def test_pine_replica_matches_pandas(rule):
    c = rand_close(1600, 8)
    for scale in (0.5, 1.0, 2.0):
        p = F.as_params(rule, scale)
        want = F.exposure(rule, frame(c), p, bpd=1, long_only=False)
        got = F.pine_exposure(rule, c, p, bpd=1, long_only=False)
        ok = ~np.isnan(want)
        assert np.allclose(got[ok], want[ok], atol=1e-6)
