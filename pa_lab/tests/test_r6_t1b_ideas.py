"""Tests for R6-T1b ideas 6-12: grids, signals, no look-ahead (scripts/research_bots/round6/t1b/r6t1b_ideas.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1b"))
import r6t1b_ideas as ri  # noqa: E402


def synth(n=700, seed=0):
    rng = np.random.default_rng(seed)
    c = 1000 * np.exp(np.cumsum(rng.standard_normal(n) * 0.012))
    o = c * np.exp(rng.standard_normal(n) * 0.004)
    h = np.maximum(o, c) * (1 + np.abs(rng.standard_normal(n)) * 0.004)
    l = np.minimum(o, c) * (1 - np.abs(rng.standard_normal(n)) * 0.004)
    dates = pd.bdate_range("2010-01-04", periods=n)
    d = pd.DataFrame({"date": dates, "open": o, "high": h, "low": l, "close": c})
    A = {"etf_h": h / 40, "etf_l": l / 40, "etf_c": c / 40, "etf_v": rng.uniform(1, 3, n) * 1e6,
         "iwm_h": h / 50, "iwm_l": l / 50, "iwm_c": (c / 50) * (1 + rng.standard_normal(n) * 0.001),
         "ivp": 20 * np.exp(np.cumsum(rng.standard_normal(n) * 0.05)), "vixp": 20 * np.exp(rng.standard_normal(n) * 0.1),
         "vix3mp": np.full(n, 21.0), "cal": dates.to_numpy(), "other_ibs": rng.uniform(0, 1, n)}
    A["iwm_h"] = np.maximum(A["iwm_h"], A["iwm_c"]); A["iwm_l"] = np.minimum(A["iwm_l"], A["iwm_c"])
    return d, A


COUNTS = {"vol_dip": 216, "band_ibs": 192, "mfi_guard": 72, "vix_fix": 48, "vote3": 24, "noise_wash": 48, "month_flow": 24}


@pytest.mark.parametrize("idea,n", COUNTS.items())
def test_version_counts(idea, n):
    vs = ri.versions(idea)
    assert len(vs) == n and len({ri.vname(p) for p in vs}) == n


def test_family_size_and_mains():
    assert len(ri.all_versions()) == 624
    for idea in ri.IDEAS:
        names = {ri.vname(p) for p in ri.versions(idea)}
        assert ri.vname(ri.main(idea)) in names


def test_controls_only_in_vol_dip():
    ctrl = [p for p in ri.all_versions() if p.get("ctrl", 0)]
    assert len(ctrl) == 54 and all(p["idea"] == "vol_dip" for p in ctrl)


def test_all_caps_within_two_weeks():
    assert max(p["H"] for p in ri.all_versions()) <= 10


def test_no_lookahead_every_idea():
    d, A = synth()
    F = ri.features(d, A)
    t = 500
    d2 = d.copy()
    rng = np.random.default_rng(9)
    for col in ("open", "high", "low", "close"):
        d2.loc[t + 1:, col] = d2.loc[t + 1:, col].to_numpy() * rng.uniform(0.8, 1.2, len(d2) - t - 1)
    d2["high"] = d2[["open", "high", "close"]].max(axis=1); d2["low"] = d2[["open", "low", "close"]].min(axis=1)
    A2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in A.items()}
    for k in ("etf_v", "ivp", "other_ibs", "iwm_c"):
        A2[k][t + 1:] = A2[k][t + 1:] * 1.7
    F2 = ri.features(d2, A2)
    for idea in ri.IDEAS:
        for p in ri.versions(idea)[::7]:
            b1, b2 = ri.build(F, p), ri.build(F2, p)
            assert (b1["entry"][:t + 1] == b2["entry"][:t + 1]).all(), (idea, ri.vname(p))
            assert (b1["exitc"][:t + 1] == b2["exitc"][:t + 1]).all(), (idea, ri.vname(p))
            assert (b1["units"][:t + 1] == b2["units"][:t + 1]).all()


def test_vol_dip_entry_rule():
    d, A = synth()
    F = ri.features(d, A)
    p = {"idea": "vol_dip", "sig": "ibs0.3", "r": 1.5, "gate": "off", "ctrl": 0, "kind": "pdh", "H": 5, "k": 6.0}
    e = ri.build(F, p)["entry"]
    want = (F["c"] < F["pc"]) & (F["ibs"] < 0.3) & (F["relvol"] >= 1.5)
    assert (e == np.nan_to_num(want, nan=0).astype(bool)).all() and e.sum() > 0
    q = dict(p, ctrl=1)
    eq = ri.build(F, q)["entry"]
    assert not (eq & e).any()                      # quiet and loud dips never overlap


def test_mfi_guard_r1_skips_downtrend_backwardation():
    d, A = synth()
    A["vixp"] = np.full(len(d), 25.0); A["vix3mp"] = np.full(len(d), 20.0)      # always backwardated
    F = ri.features(d, A)
    p0 = {"idea": "mfi_guard", "x": 15, "R": "R0", "F": "F0", "H": 5}
    p1 = dict(p0, R="R1")
    e0, e1 = ri.build(F, p0)["entry"], ri.build(F, p1)["entry"]
    below = F["c"] < F["sma200"]
    assert (e1 == (e0 & ~below)).all() and (e0 & below).sum() > 0


def test_mfi_guard_f_settings():
    d, A = synth()
    F = ri.features(d, A)
    b = ri.build(F, {"idea": "mfi_guard", "x": 10, "R": "R0", "F": "F1", "H": 5})
    assert b["fb"] == 2 and b["k"] >= 1000
    b = ri.build(F, {"idea": "mfi_guard", "x": 10, "R": "R0", "F": "F2k2.5", "H": 5})
    assert b["fb"] == 0 and b["k"] == 2.5


def test_vote_units_by_votes():
    d, A = synth()
    F = ri.features(d, A)
    p = {"idea": "vote3", "V": 3, "size": "votes", "kind": "ma5", "H": 7, "k": 6.0}
    b = ri.build(F, p)
    v = F["votes"]
    assert (b["entry"] == (v >= 3)).all()
    assert (b["units"][v >= 5] == 2).all() and (b["units"][(v >= 3) & (v < 5)] == 1).all()


def test_votes_are_count_of_six():
    d, A = synth()
    F = ri.features(d, A)
    assert F["votes"].min() >= 0 and F["votes"].max() <= 6
    i = 400
    want = sum([F["ibs"][i] < 0.25, A["other_ibs"][i] < 0.25, F["iwm_ibs"][i] < 0.25, F["mfi2"][i] < 20,
                F["rsi3"][i] < 20, bool(F["f2"][i])])
    assert F["votes"][i] == want


def test_month_flow_rule():
    d, A = synth()
    F = ri.features(d, A)
    p = {"idea": "month_flow", "win": "4-3", "a_in": 0.4, "kind": "ma5", "H": 5, "k": 6.0}
    e = ri.build(F, p)["entry"]
    w = ri.window(F, "4-3")
    want = (w & (F["ibs"] < 0.4)) | (~w & (F["ibs"] < 0.2) & F["f2"])
    assert (e == want).all()


def test_vix_fix_fade_and_ibs_filter():
    d, A = synth()
    F = ri.features(d, A)
    s = ri.build(F, {"idea": "vix_fix", "ent": "signal", "ibsf": "off", "kind": "ma5", "H": 5, "k": 6.0})["entry"]
    f = ri.build(F, {"idea": "vix_fix", "ent": "fade", "ibsf": "off", "kind": "ma5", "H": 5, "k": 6.0})["entry"]
    fi = ri.build(F, {"idea": "vix_fix", "ent": "fade", "ibsf": "ibs0.3", "kind": "ma5", "H": 5, "k": 6.0})["entry"]
    assert not (s & f).any() and (fi <= f).all() and s.sum() > 0


def test_noise_wash_uses_intraday_exit_only_for_noise_kind():
    d, A = synth()
    F = ri.features(d, A)
    p = {"idea": "noise_wash", "N": 20, "z": 1.5, "vix": "off", "kind": "noise", "H": 5, "k": 6.0}
    b = ri.build(F, p)
    assert b["intraday"] and not b["exitc"].any()
    b2 = ri.build(F, dict(p, kind="ma5"))
    assert not b2["intraday"]
    m, band = F["o"] * 0, None
    want = (F["c"] / F["o"] - 1 <= -1.5 * ri.band(F, 20)) & (F["ibs"] < 0.35)
    assert (b["entry"] == want).all()


def test_band_ibs_rule_and_band_only_control():
    d, A = synth()
    F = ri.features(d, A)
    p = {"idea": "band_ibs", "n_h": 10, "n_r": 25, "m": 2.5, "theta": 0.3, "gate": "off", "kind": "pdh", "H": 10, "k": 6.0}
    e = ri.build(F, p)["entry"]
    e1 = ri.build(F, dict(p, theta=1.0))["entry"]
    assert (e <= e1).all() and e1.sum() >= e.sum()
