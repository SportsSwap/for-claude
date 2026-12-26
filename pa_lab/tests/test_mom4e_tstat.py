"""M03 t-stat trend (results/research_bots/momentum4/DECLARATION.md, addendum "mom4e"): Newey-West t-stat and
Yang-Zhang vol checked by hand, against plain numpy loops, for no look-ahead; a random walk shows no edge."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum4"))
import mom4e_tstat as T  # noqa: E402


def ohlc(n, seed=0, sig=0.012, drift=0.0):
    rng = np.random.default_rng(seed)
    g = rng.normal(0, sig * 0.4, n); m = rng.normal(drift, sig * 0.9, n)
    lc = np.cumsum(g + m); lo = lc - m
    up = np.abs(rng.normal(0, sig * 0.3, n)); dn = np.abs(rng.normal(0, sig * 0.3, n))
    return pd.DataFrame({"Open": 100 * np.exp(lo), "High": 100 * np.exp(np.maximum(lo, lc) + up),
                         "Low": 100 * np.exp(np.minimum(lo, lc) - dn), "Close": 100 * np.exp(lc)})


# ------------------------------------------------------------------ Newey-West t-stat
def test_lag_rule():
    # floor(4 (n/100)^(2/9)): 4 -> 1.96, 63 -> 3.61, 126 -> 4.21, 252 -> 4.91, 504 -> 5.73
    assert [T.nw_lag(n) for n in (4, 63, 126, 252, 504)] == [1, 3, 4, 4, 5]


def test_newey_west_t_by_hand():
    # ln prices 0, 1, 1, 3 on x = 0..3. Sxx = 5, slope = 4.5 / 5 = 0.9, residuals 0.1, 0.2, -0.7, 0.4;
    # z = (x - 1.5) e = -0.15, -0.10, -0.35, 0.60; sum z^2 = 0.515; lag-1 sum = 0.015 + 0.035 - 0.21 = -0.16;
    # Bartlett weight 1 - 1/2; S = 0.515 + 2 x 0.5 x -0.16 = 0.355; t = 0.9 / sqrt(0.355 / 25)
    t = T.nw_tstat(np.exp(np.array([0.0, 1, 1, 3])), 4)
    assert np.isnan(t[:3]).all() and t[3] == pytest.approx(0.9 / math.sqrt(0.355 / 25), rel=1e-9)
    assert t[3] == pytest.approx(7.5526, abs=1e-3)


def test_newey_west_matches_numpy_loop():
    c = ohlc(400, 1)["Close"].to_numpy()
    for n in (63, 126):
        got = T.nw_tstat(c, n)
        L = T.nw_lag(n)
        for i in (n - 1, n + 50, 399):
            y = np.log(c[i - n + 1:i + 1]); X = np.c_[np.ones(n), np.arange(n)]
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            e = y - X @ b; u = X * e[:, None]
            S = u.T @ u
            for l in range(1, L + 1):
                g = u[l:].T @ u[:-l]
                S += (1 - l / (L + 1)) * (g + g.T)
            A = np.linalg.inv(X.T @ X)
            assert got[i] == pytest.approx(b[1] / math.sqrt((A @ S @ A)[1, 1]), rel=1e-6)


def test_weight_is_average_of_two_thresholded_signs():
    t1 = np.array([3.0, 3, -3, 1, 2.0, np.nan]); t2 = np.array([2.5, 0, 5, -2.1, 2.0, 9])
    assert list(T.weight(t1, t2, 2.0)) == [1.0, 0.5, 0.0, -0.5, 0.0, 0.0]    # exactly 2 is not > 2; missing -> 0
    assert list(T.weight(t1, t2, 0.0)[:4]) == [1.0, 0.5, 0.0, 0.0]


# ------------------------------------------------------------------ Yang-Zhang
def test_yang_zhang_by_hand():
    lo = np.array([0.0, 0.01, 0.01]); lh = np.array([0.0, 0.04, 0.03])
    ll = np.array([0.0, -0.01, 0.0]); lc = np.array([0.0, 0.02, 0.03])
    df = pd.DataFrame({"Open": np.exp(lo), "High": np.exp(lh), "Low": np.exp(ll), "Close": np.exp(lc)})
    # overnight 0.01, -0.01 -> var 0.0002; open-close 0.01, 0.02 -> var 0.00005; Rogers-Satchell 0.0012, 0.0003
    # -> mean 0.00075; k = 0.34 / (1.34 + 3) ; var = 0.0002 + k 0.00005 + (1 - k) 0.00075
    k = 0.34 / 4.34
    v = T.yang_zhang(df, 2, 252)
    assert np.isnan(v[:2]).all()
    assert v[2] == pytest.approx(math.sqrt((0.0002 + k * 0.00005 + (1 - k) * 0.00075) * 252), rel=1e-9)
    assert v[2] ** 2 / 252 == pytest.approx(8.95161e-4, abs=1e-9)


def test_yang_zhang_finds_the_true_vol():
    rng = np.random.default_rng(5)
    n, k = 3000, 100
    st = rng.normal(0, 0.012 / math.sqrt(k), (n, k)); p = np.cumsum(st.ravel()).reshape(n, k)
    op = np.r_[0.0, p[:-1, -1]]
    df = pd.DataFrame({"Open": np.exp(op), "Close": np.exp(p[:, -1]),
                       "High": np.exp(np.maximum(op, p.max(1))), "Low": np.exp(np.minimum(op, p.min(1)))})
    assert np.nanmean(T.yang_zhang(df, 63, 252)) == pytest.approx(0.012 * math.sqrt(252), rel=0.12)


def test_vol_floor():
    a = ohlc(700, 2, sig=0.03); b = ohlc(300, 3, sig=0.002)
    b = b * a["Close"].iloc[-1] / b["Open"].iloc[0]
    df = pd.concat([a, b], ignore_index=True)
    raw = T.yang_zhang(df, 63, 252); v = T.yz_vol(df, 63, 252)
    fl = pd.Series(raw).rolling(504, min_periods=126).quantile(0.05)
    assert np.allclose(v, np.fmax(raw, fl), equal_nan=True)
    # just after the market turns calm (under 5% of the 504 bars are calm yet) the floor holds the vol up
    assert (v[762:772] > raw[762:772] * 1.05).all()


# ------------------------------------------------------------------ whole rule
@pytest.mark.parametrize("bpd", [1, 6])
def test_no_lookahead_truncation(bpd):
    df = ohlc(1500, 7)
    full = T.exposure(df, 0.5, bpd)
    for k in (500, 901, 1300):
        assert np.allclose(T.exposure(df.iloc[:k], 0.5, bpd), full[:k], atol=1e-9)


def test_exposure_waits_for_both_windows_and_caps():
    df = ohlc(700, 9, sig=0.004, drift=0.004)
    e = T.exposure(df, 1.0, 1)
    assert (e[:251] == 0).all() and e[-1] == 2.0                 # strong calm trend -> weight 1, capped at 2


def test_random_walk_no_edge():
    from mom4_core import backtest, daily_series, to_contracts
    sh = []
    for s in range(30):
        df = ohlc(3000, 100 + s)
        q = to_contracts(T.exposure(df, 0.5, 1), 1, long_only=False)
        c = df["Close"].to_numpy()
        r = backtest(df["Open"].to_numpy(), c, q, np.zeros(len(c), bool), cost_pts=0.0)
        _, p = daily_series(r, c, np.arange(len(c)), len(c))
        sh.append(p.mean() / p.std() * math.sqrt(252))
    assert abs(np.mean(sh)) < 3 * np.std(sh) / math.sqrt(len(sh)) + 0.03


# ------------------------------------------------------------------ Pine replicas (bar by bar, exactly as the Pine does)
@pytest.mark.parametrize("scale", [0.5, 1.0, 2.0])
def test_pine_m03_replica_matches_lab(scale):
    import mom4e_pine as P
    df = ohlc(1100, 11, drift=0.0005)
    want = T.exposure(df, scale, 1)
    got = P.m03_exposure(df, scale, 1)
    assert np.allclose(got, want, atol=1e-8) and np.abs(want).max() > 0


def test_pine_ewvol_replica_matches_thread_code():
    import mom4_rules as R
    import mom4e_pine as P
    df = ohlc(1100, 12)
    assert np.allclose(P.ewvol(df["Close"].to_numpy(), 35, 252), R.ewvol(df).to_numpy(), equal_nan=True, atol=1e-10)


@pytest.mark.parametrize("rule", ["M02", "M06"])
@pytest.mark.parametrize("scale", [0.5, 2.0])
def test_pine_m02_m06_replicas_match_thread_code(rule, scale):
    import mom4e_pine as P
    import mom4e_run as E
    df = ohlc(1600, 13, drift=0.0004)
    want = E.expo_ls(rule, df, scale, 1)
    got = P.m02_m06_exposure(rule, df["Close"].to_numpy(), E.scaled(P.BASE[rule], scale), 1)
    assert np.allclose(got, want, atol=1e-7) and np.abs(want).max() > 0


# ------------------------------------------------------------------ runner
def test_robust_pick_averages_scale_neighbours_only():
    import mom4e_run as E
    val = {("1D", 0.5): 0.5, ("1D", 1.0): 0.9, ("1D", 2.0): 0.1, ("4h", 0.5): 0.6, ("4h", 1.0): 0.6, ("4h", 2.0): 0.7}
    rows = [{"rule": "M03", "tf": t, "scale": s, "dir": d, "sh_p1": v - (d == "LS"), "changes_p1": 50}
            for (t, s), v in val.items() for d in ("L", "LS")]
    best = E.robust_pick(rows, "M03")
    # 1D: 0.70, 0.50, 0.50; 4h: 0.60, 0.633, 0.65 -> daily x 0.5
    assert (best["tf"], best["scale"], best["dir"]) == ("1D", 0.5, "L") and best["robust"] == pytest.approx(0.7)
    for r in rows:
        r["changes_p1"] = 10 if r["tf"] == "1D" else 50               # too few contract changes -> not eligible
    assert E.robust_pick(rows, "M03")["tf"] == "4h"


def test_scaled_lookbacks_round_half_up():
    import mom4e_run as E
    assert E.scaled((21, 126, 252), 0.5) == (11, 63, 126) and len(E.versions()) == 36
