"""Tests for R6-T1a's idea definitions (scripts/research_bots/round6/t1a/r6t1a_ideas.py): VIX timing (no look-ahead),
declared version counts, and setups."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1a"))
import r6t1a_ideas as ri  # noqa: E402


def _daily(n=300, seed=1):
    rng = np.random.default_rng(seed)
    c = 1000 + np.cumsum(rng.standard_normal(n) * 10)
    o = c + rng.standard_normal(n) * 3
    h = np.maximum(o, c) + 4; l = np.minimum(o, c) - 4
    return pd.DataFrame({"date": pd.bdate_range("2010-01-04", periods=n), "open": o, "high": h, "low": l, "close": c})


def _vol(dates, seed=2, base=20.0):
    rng = np.random.default_rng(seed)
    c = np.abs(base + np.cumsum(rng.standard_normal(len(dates)))) + 5
    return pd.DataFrame({"date": dates, "open": c * (1 + rng.standard_normal(len(dates)) * 0.02), "high": c * 1.05,
                         "low": c * 0.95, "close": c})


def test_vix_today_close_never_used():
    d = _daily()
    vix = _vol(d.date); v3 = _vol(d.date, 3, 22)
    F = ri.features(d, vix=vix, vix3m=v3, iv=vix.close.to_numpy())
    t = 200
    vix2 = vix.copy(); vix2.loc[t:, "close"] *= 3.0; vix2.loc[t + 1:, "open"] *= 3.0
    v32 = v3.copy(); v32.loc[t:, "close"] *= 0.3
    iv2 = vix2.close.to_numpy()
    G = ri.features(d, vix=vix2, vix3m=v32, iv=iv2)
    for key in ("vix_c1", "vix_o1", "vix_o0", "vix_rsi1", "vix_sma10_1", "ts1", "ivp", "ivsma10"):
        a, b = F[key][:t + 1], G[key][:t + 1]
        assert np.allclose(a, b, equal_nan=True), key
        assert not np.allclose(F[key][t + 1:], G[key][t + 1:], equal_nan=True), key


def test_vix_open_today_is_used_same_day():
    d = _daily(); vix = _vol(d.date)
    F = ri.features(d, vix=vix, vix3m=_vol(d.date, 3), iv=vix.close.to_numpy())
    assert F["vix_o0"][150] == vix.open.iloc[150]
    assert F["vix_c1"][150] == vix.close.iloc[149]
    assert F["vix_o1"][150] == vix.open.iloc[149]


def test_missing_vix_day_gives_no_open_but_carries_close():
    d = _daily(); vix = _vol(d.date).drop(index=[100]).reset_index(drop=True)
    F = ri.features(d, vix=vix, vix3m=_vol(d.date, 3), iv=None)
    assert np.isnan(F["vix_o0"][100])
    assert F["vix_c1"][101] == F["vix_c1"][100]          # the close is carried forward from day 99


def test_declared_version_counts():
    n = {i: len(ri.versions(i)) for i in ri.IDEAS}
    assert n == {"fear_curve": 144, "vix_rsi": 288, "stretch_limit": 126, "reclaim_stop": 72, "smash_day": 144}
    names = [ri.vname(p) for i in ri.IDEAS for p in ri.versions(i)]
    assert len(set(names)) == len(names)


def test_mains_are_declared_versions():
    for idea in ri.IDEAS:
        vs = {ri.vname(p) for p in ri.versions(idea)}
        for m in ri.mains(idea):
            assert ri.vname(m) in vs


def test_smash_setups():
    d = pd.DataFrame({"date": pd.bdate_range("2020-01-01", periods=6),
                      "open": [10, 10, 10, 10, 9.5, 9.6], "high": [11, 11, 11, 10.5, 11, 10.5],
                      "low": [9.05, 9.5, 9.2, 9.1, 8.9, 9.4], "close": [10, 10.5, 9.4, 9.0, 9.3, 10.2]})
    F = ri.features(d)
    naked1 = ri.smash_setup(F, "naked", 1)
    assert naked1.tolist() == [False, False, True, True, False, False]        # close below the prior day's low
    naked3 = ri.smash_setup(F, "naked", 3)
    assert naked3.tolist() == [False, False, False, True, False, False]       # below min low of the 3 days before
    hid = ri.smash_setup(F, "hidden", None)
    assert hid.tolist()[4] and not hid.tolist()[5]                            # up close, IBS < 0.25 on day 4
