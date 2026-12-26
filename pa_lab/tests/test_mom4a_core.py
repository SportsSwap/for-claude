"""M01 EWMAC, M05 Straddle score, M14 Trend Core (results/research_bots/momentum4/DECLARATION.md, mom4a addendum
2026-12-26): formulas on small hand cases, the Pine re-creations (EW stdev, erf), the next-open simulator, no
look-ahead, and a random walk with no edge."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
sys.path.insert(0, str(ROOT / "scripts"))
import mom4a_core as K  # noqa: E402
import mom4_rules as TR  # noqa: E402


def gbm(n, seed=0, mu=0.0, sig=0.012, p0=1000.0):
    rng = np.random.default_rng(seed)
    return p0 * np.exp(np.cumsum(mu + sig * rng.standard_normal(n)))


# ------------------------------------------------------------------ small helpers
def test_scaled_rounds_half_up():
    assert K.scaled(21, 0.5) == 11
    assert K.scaled(8, 0.5) == 4
    assert K.scaled(10, 0.5) == 5
    assert K.scaled(60, 0.5) == 30
    assert K.scaled(500, 2) == 1000


def test_contracts_round_half_up_with_sign():
    e = np.array([0.49, 0.5, 1.5, 2.0, -0.5, -1.49, 0.0, np.nan])
    assert list(K.contracts(e, 1)) == [0, 1, 2, 2, -1, -1, 0, 0]
    assert list(K.contracts(np.array([0.3, 0.1]), 5)) == [2, 1]      # 1.5 -> 2, 0.5 -> 1


def test_percentrank_previous_values_only():
    x = np.array([1.0, 2.0, 3.0, 2.5, 0.5, 10.0])
    pr = K.percentrank_prev(x, 3)
    assert np.isnan(pr[:3]).all()
    assert pr[3] == pytest.approx(2 / 3)     # previous 1, 2, 3 -> two <= 2.5
    assert pr[4] == pytest.approx(0.0)       # previous 2, 3, 2.5 -> none <= 0.5
    assert pr[5] == pytest.approx(1.0)


# ------------------------------------------------------------------ M01
def test_ewmac_raw_matches_hand_formula():
    c = pd.Series(gbm(600, 1))
    df = pd.DataFrame({"Close": c})
    vol = TR.ewvol(df)
    comps = K.ewmac_components(df, (8,), vol, 252.0)
    e1 = c.ewm(span=8, adjust=False).mean()
    e2 = c.ewm(span=32, adjust=False).mean()
    raw = (e1 - e2) / (c * vol / math.sqrt(252.0))
    want = TR.scale_forecast(raw)
    pd.testing.assert_series_equal(comps[8], want, check_names=False)


def test_m01_forecast_is_mean_times_113_clipped():
    c = pd.Series(gbm(900, 2, mu=0.001))
    df = pd.DataFrame({"Close": c})
    vol = TR.ewvol(df)
    comps = K.ewmac_components(df, (8, 16, 32, 64), vol, 252.0)
    f = K.m01_forecast(comps, (8, 16, 32, 64))
    m = pd.concat([comps[s] for s in (8, 16, 32, 64)], axis=1).mean(axis=1, skipna=False)
    want = (m * 1.13).clip(-20, 20)
    pd.testing.assert_series_equal(f, want, check_names=False)


# ------------------------------------------------------------------ M05
def test_straddle_score_hand_case():
    c = pd.Series([100.0, 110.0, 105.0, 108.0])
    s = K.straddle_score(c, 3)
    r = np.diff(np.log(c.to_numpy()))
    sd = np.std(r, ddof=1)
    den = sd * math.sqrt(3)
    a = math.log(108 / 105) / den
    b = math.log(110 / 108) / den
    assert np.isnan(s.iloc[:3]).all()
    assert s.iloc[3] == pytest.approx(ndtr(a) - ndtr(b))


def test_m05_forecast_weights():
    c = pd.Series(gbm(1200, 3))
    sh = K.straddle_set(c, (10, 20, 40, 60))
    lo = K.straddle_set(c, (250, 500))
    f = K.m05_forecast(c, 1.0)
    want = 20 * (0.25 * sh + 0.75 * lo)
    pd.testing.assert_series_equal(f, want, check_names=False)
    assert np.nanmax(np.abs(f)) <= 10.0


# ------------------------------------------------------------------ M14
def test_breakout_components_rebuild_thread_breakout():
    df = pd.DataFrame({"Close": gbm(1500, 4, mu=0.0005)})
    lbs = (20, 40, 80, 160, 320)
    comps = [K.breakout_component(df, n) for n in lbs]
    mine = (pd.concat(comps, axis=1).mean(axis=1) * 1.19).clip(-20, 20)
    pd.testing.assert_series_equal(mine, TR.breakout_forecast(df, lbs), check_names=False)


def test_softcap_and_regime_weight():
    assert K.softcap(np.array([10.0]))[0] == pytest.approx(10 * math.exp(-(0.4) ** 2 / 2))
    assert K.softcap(np.array([25.0]))[0] == pytest.approx(10 * 2.5 * math.exp(-0.5))
    up252 = np.array([1.0, 1.0, -1.0, -1.0, 0.0])
    up21 = np.array([-1.0, 1.0, 1.0, -1.0, 1.0])
    assert list(K.fast_weight(up252, up21)) == [0.1, 0.5, 0.6, 0.5, 0.5]


def test_m14_hand_assembly_last_bar():
    """Rebuild the M14 forecast at the last bar by hand from its parts."""
    c = pd.Series(gbm(2200, 5, mu=-0.0004))
    df = pd.DataFrame({"Close": c})
    bpy = 252.0
    vol = TR.ewvol(df)
    P = K.parts(df, 1.0, bpy, vol)
    t = len(c) - 1
    E = P["ewmac"]
    B = {n: K.breakout_component(df, n) for n in (20, 40, 80, 160, 320)}
    fast = np.mean([E[8][t], E[16][t], B[20][t], B[40][t], 20 * P["str_short"][t]])
    slow = np.mean([E[32][t], E[64][t], B[80][t], B[160][t], B[320][t], 20 * P["str_long"][t]])
    r252, r21, r504 = c[t] / c[t - 252] - 1, c[t] / c[t - 21] - 1, c[t] / c[t - 504] - 1
    w = 0.1 if (r252 > 0 and r21 < 0) else 0.6 if (r252 < 0 and r21 > 0) else 0.5
    F = 1.15 * (w * fast + (1 - w) * slow)
    z = F / 10
    F = 10 * z * math.exp(-(z / 2.5) ** 2 / 2)
    v = vol.to_numpy()
    rank = np.mean(v[t - 252:t] <= v[t])
    if F < 0 and r504 < 0 and rank > 2 / 3:
        F *= 0.5
    lr = np.diff(np.log(c.to_numpy()))
    rv = np.std(lr[-126:], ddof=1) * math.sqrt(bpy)
    F *= min(max(0.20 / rv, 0.5), 1.5)
    want = min(max(F / 10 * 0.20 / v[t], -2), 2)
    got = K.exposure_all(df, 1.0, bpy, 1)["M14"]
    assert got.iloc[t] == pytest.approx(want, rel=1e-9)


# ------------------------------------------------------------------ no look-ahead
@pytest.mark.parametrize("rule", ["M01", "M05", "M14"])
@pytest.mark.parametrize("tf_mult", [1, 6])
def test_no_lookahead(rule, tf_mult):
    c = gbm(2600, 6, mu=0.0003)
    t = 2300
    c2 = c.copy()
    c2[t + 1:] *= np.exp(np.cumsum(np.full(len(c) - t - 1, 0.05)))     # wild future
    bpy = 252.0 * tf_mult
    a = K.exposure_all(pd.DataFrame({"Close": c}), 1.0, bpy, tf_mult)[rule].to_numpy()
    b = K.exposure_all(pd.DataFrame({"Close": c2}), 1.0, bpy, tf_mult)[rule].to_numpy()
    np.testing.assert_allclose(a[:t + 1], b[:t + 1], rtol=0, atol=1e-12)
    assert np.abs(a[t + 1:] - b[t + 1:]).max() > 0


# ------------------------------------------------------------------ Pine re-creations
def test_pine_ewm_std_port_matches_pandas():
    r = pd.Series(np.r_[np.nan, np.random.default_rng(7).standard_normal(400) * 0.01])
    want = r.ewm(span=35, adjust=False, min_periods=35).std().to_numpy()
    got = K.pine_ewm_std(r.to_numpy(), 35, 35)
    np.testing.assert_allclose(got[35:], want[35:], rtol=1e-10)
    assert np.isnan(got[:35]).all() and np.isnan(want[:35]).all()


def test_pine_normal_cdf_erf_approx():
    x = np.linspace(-6, 6, 2001)
    assert np.abs(K.pine_phi(x) - ndtr(x)).max() < 2e-7


# ------------------------------------------------------------------ simulator
def test_sim_fills_next_open_and_costs():
    o = np.array([100.0, 101.0, 103.0, 102.0, 104.0])
    c = np.array([100.5, 102.0, 102.5, 103.0, 105.0])
    tgt = np.array([1, 2, 2, 0, 0], dtype=np.int64)
    gap = np.zeros(5, bool)
    R = K.simulate(o, c, tgt, gap)
    assert list(R["held"]) == [0, 1, 2, 2, 0]
    # bar1: buy 1 at the open 101 -> 102 ; bar2: gap 1 x (103-102) + 2 x (102.5-103) ; bar3: 2 x (102-102.5) +
    # 2 x (103-102) ; bar4: 2 x (104-103) then flat at the open
    np.testing.assert_allclose(R["pnl"], [0, 1.0, 1.0 - 1.0, -1.0 + 2.0, 2.0])
    assert list(R["chg"]) == [0, 1, 1, 0, 2]
    np.testing.assert_allclose(R["chg_px"], [0, 101.0, 103.0, 0, 208.0])
    ep = K.episodes(R, cost_side=np.full(5, 0.5))
    assert len(ep["side"]) == 1 and ep["side"][0] == 1
    assert ep["entry_i"][0] == 1 and ep["exit_i"][0] == 4
    assert ep["net_pts"][0] == pytest.approx(1 + 0 + 1 + 2 - 0.5 * 4)


def test_sim_flattens_before_data_hole_and_at_end():
    o = np.array([10.0, 10.0, 11.0, 12.0, 13.0, 14.0])
    c = np.array([10.0, 11.0, 12.0, 13.0, 14.0, 15.0])
    tgt = np.ones(6, np.int64)
    gap = np.array([False, False, True, False, False, False])
    R = K.simulate(o, c, tgt, gap)
    assert list(R["held"]) == [0, 1, 1, 0, 1, 1]
    assert R["chg"][2] == 1 and R["chg_px"][2] == 12.0        # sold at the close before the hole
    assert R["pnl"][3] == 0.0                                  # nothing held over the hole
    assert R["chg"][5] == 1 and R["chg_px"][5] == 15.0        # closed at the last close
    ep = K.episodes(R, cost_side=np.zeros(6))
    assert list(ep["entry_i"]) == [1, 4] and list(ep["exit_i"]) == [2, 5]
    np.testing.assert_allclose(ep["net_pts"], [2.0, 2.0])


def test_episode_sign_flip_splits_costs():
    o = np.array([100.0, 100.0, 104.0, 100.0])
    c = np.array([100.0, 102.0, 101.0, 100.0])
    tgt = np.array([1, -1, -1, -1], np.int64)
    R = K.simulate(o, c, tgt, np.zeros(4, bool))
    assert list(R["held"]) == [0, 1, -1, -1]
    ep = K.episodes(R, cost_side=np.full(4, 0.25))
    assert list(ep["side"]) == [1, -1]
    # long: 100 -> 102 close, gap to 104 = +4, minus buy and sell 0.5 ; short: 104 -> 101 -> 100 = +4, minus 0.5
    np.testing.assert_allclose(ep["net_pts"], [3.5, 3.5])
    np.testing.assert_allclose(R["pnl"].sum() - 0.25 * R["chg"].sum(), 7.0)


# ------------------------------------------------------------------ random walk: no edge
def test_random_walk_no_edge():
    """Driftless daily walks: the average Sharpe over many paths is about 0 for every rule (gross, LS)."""
    sh = {r: [] for r in ("M01", "M05", "M14")}
    for seed in range(24):
        c = gbm(1800, 100 + seed)
        o = np.r_[c[0], c[:-1]] * np.exp(0.002 * np.random.default_rng(seed).standard_normal(len(c)))
        E = K.exposure_all(pd.DataFrame({"Close": c}), 1.0, 252.0, 1)
        for r in sh:
            tgt = K.contracts(E[r].to_numpy(), 5)
            R = K.simulate(o, c, tgt, np.zeros(len(c), bool))
            p = R["pnl"][1:] / c[:-1]
            sh[r].append(p.mean() / p.std() * math.sqrt(252) if p.std() > 0 else 0.0)
    for r, v in sh.items():
        v = np.array(v)
        se = v.std(ddof=1) / math.sqrt(len(v))
        assert abs(v.mean()) < 3 * se + 0.05, (r, v.mean(), se)


# ------------------------------------------------------------------ slot-shuffle null
def test_shuffle_oc_keeps_moves_within_groups():
    sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
    import mom4a_lab as L
    rng = np.random.default_rng(3)
    n = 400
    c = gbm(n, 9)
    o = np.r_[c[0], c[:-1]] * np.exp(0.003 * rng.standard_normal(n))
    grp = np.repeat(np.arange(4), n // 4)
    keep = np.zeros(n, bool)
    keep[150] = True
    o2, c2 = L.shuffle_oc(o, c, grp, keep, np.random.default_rng(5))
    g = lambda oo, cc: np.r_[0.0, np.log(oo[1:] / cc[:-1])]
    m = lambda oo, cc: np.log(cc / oo)
    for k in range(4):
        idx = np.flatnonzero((grp == k) & (np.arange(n) >= 1) & ~keep)
        np.testing.assert_allclose(np.sort(g(o2, c2)[idx]), np.sort(g(o, c)[idx]), atol=1e-12)
        np.testing.assert_allclose(np.sort(m(o2, c2)[idx]), np.sort(m(o, c)[idx]), atol=1e-12)
    pair = lambda oo, cc: (g(oo, cc)[150], m(oo, cc)[150])
    np.testing.assert_allclose(pair(o2, c2), pair(o, c), atol=1e-12)
    assert o2[0] == o[0] and c2[0] == c[0]
    assert not np.allclose(c2, c)
