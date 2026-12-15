"""Tests for R3-D1's idea rules and declared version grids (scripts/research_bots/round3/d1_dip/d1ideas.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round3" / "d1_dip"))
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402


def frame(rows, start="2020-01-06"):
    a = np.array(rows, float)
    d = pd.DataFrame({"date": pd.bdate_range(start, periods=len(a)), "open": a[:, 0], "high": a[:, 1],
                      "low": a[:, 2], "close": a[:, 3]})
    return d


def rnd(n=600, seed=0):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01)); o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * 1.004; l = np.minimum(o, c) * 0.996
    return pd.DataFrame({"date": pd.bdate_range("2000-01-03", periods=n), "open": o, "high": h, "low": l, "close": c})


# ------------------------------------------------------------------ declared grids
@pytest.mark.parametrize("idea,n", [("ibs", 632), ("double7", 498), ("three_day_hl", 284), ("rsi25_tps", 600),
                                    ("turnaround_tue", 426), ("nr7", 426), ("dip_ensemble", 426), ("vol_filter", 528)])
def test_version_counts_match_declarations(idea, n):
    v = ide.versions(idea)
    assert len(v) == n
    assert len({ide.vname(p) for p in v}) == n


@pytest.mark.parametrize("idea", list(ide.IDEAS))
def test_main_versions_are_in_grid(idea):
    names = {ide.vname(p) for p in ide.versions(idea)}
    for m in ide.mains(idea):
        assert ide.vname(m) in names


# ------------------------------------------------------------------ signals
def test_three_day_hl_pattern():
    rows = [[100, 110, 95, 105]] * 6 + [[104, 108, 94, 100], [99, 107, 93, 99], [98, 106, 92, 96]]
    F = ide.features(frame(rows))
    s = ide.pattern_3dhl(F)
    assert s[-1] and not s[-2]


def test_mdd_four_of_five_down_and_below_sma5():
    closes = [100, 101, 102, 103, 104, 103, 102, 103, 101, 100]
    rows = [[c, c + 1, c - 1, c] for c in closes]
    F = ide.features(frame(rows))
    s = ide.pattern_mdd(F)
    assert s[-1]                     # last 5 changes: -1,-1,+1,-2,-1 -> 4 down, close 100 < sma5
    assert not s[-3]                 # 2 of last 5 down at index 7


def test_nr7_smallest_range_with_ties():
    rows = [[100, 100 + r, 100 - r, 100] for r in (5, 4, 6, 3, 5, 4, 3)]
    F = ide.features(frame(rows))
    assert ide.nr(F, 7)[-1]
    rows[-1] = [100, 103.5, 96.5, 100]
    assert not ide.nr(ide.features(frame(rows)), 7)[-1]


def test_monday_drop_signal():
    d = frame([[100, 101, 99, 100]] * 5 + [[100, 100.5, 98, 98.4]], start="2020-01-06")   # 2020-01-13 is a Monday
    F = ide.features(d)
    assert ide.monday_drop(F, 0.0, False)[-1]
    assert ide.monday_drop(F, 0.01, False)[-1]
    assert not ide.monday_drop(F, 0.02, False)[-1]
    assert ide.monday_drop(F, 0.0, True)[-1]          # close < open and IBS = 0.16 < 0.2
    assert not ide.monday_drop(F, 0.0, True)[0]


def test_double7_source_exit_is_n_day_high_close():
    d = rnd()
    F = ide.features(d)
    ex = ide.exit_cond(F, "src", 1, {"idea": "double7", "N": 7})
    np.testing.assert_array_equal(ex, dc.highest_close(F["c"], 7))


def test_ensemble_count():
    d = rnd(800, 3)
    F = ide.features(d)
    cnt = ide.ensemble_count(F)
    manual = ((F["ibs"] < 0.2).astype(int) + dc.lowest_close(F["c"], 7).astype(int)
              + (ide.pattern_3dhl(F) | ide.pattern_mdd(F)).astype(int) + (F["rsi4"] < 25).astype(int))
    np.testing.assert_array_equal(cnt, manual)


def test_vol_filters_use_prior_day_implied_vol():
    d = rnd(700, 5)
    iv = pd.Series(np.linspace(10, 40, 700))
    F = ide.features(d, iv=iv.to_numpy())
    f1 = ide.vol_filter(F, "F1")
    iv2 = iv.copy(); iv2.iloc[650] = 1000.0                    # change day 650's VIX close only
    f1b = ide.vol_filter(ide.features(d, iv=iv2.to_numpy()), "F1")
    assert (f1[:651] == f1b[:651]).all()                      # no effect on day 650 itself or before
    f2 = ide.vol_filter(F, "F2"); f2b = ide.vol_filter(ide.features(d, iv=iv2.to_numpy()), "F2")
    assert (f2[:651] == f2b[:651]).all() and f2b[651]


def test_signals_no_lookahead_any_idea():
    d = rnd(700, 9)
    d2 = d.copy(); d2.loc[500:, ["open", "high", "low", "close"]] *= 0.8
    F, F2 = ide.features(d), ide.features(d2)
    for idea in ide.IDEAS:
        for p in ide.versions(idea)[::37]:
            a, b = ide.build(F, p), ide.build(F2, p)
            np.testing.assert_array_equal(a["entry"][:500], b["entry"][:500])
            np.testing.assert_array_equal(a["exitc"][:500], b["exitc"][:500])


def test_run_version_rsi25_scale_in_adds_units():
    d = rnd(1500, 11)
    F = ide.features(d)
    p = [v for v in ide.versions("rsi25_tps") if v["sub"] == "4a" and v["units"] == 2][0]
    tr = ide.run_version(F, p)
    assert tr.units.max() <= 2
    p = [v for v in ide.versions("rsi25_tps") if v["sub"] == "4b" and v["ladder"] == "1-1-2"][0]
    assert ide.run_version(F, p).units.max() <= 4
