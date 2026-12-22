"""Tests for the R7-T4 idea builders (results/research_bots/round7/t4/*/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round7" / "t4"))
import r7t4_ideas as I  # noqa: E402
import r7t4_sim as S  # noqa: E402


def frame(dates, c, spread=1.0):
    c = np.asarray(c, float)
    return pd.DataFrame({"date": pd.to_datetime(dates), "open": c, "high": c + spread, "low": c - spread, "close": c})


def test_sigma20_excludes_today():
    c = 100 * np.cumprod(np.r_[1.0, 1 + 0.01 * np.tile([1, -1], 15)])
    s = I.sigma_prior(c, 20)
    r = np.diff(c) / c[:-1]
    assert np.isnan(s[19])
    assert s[21] == pytest.approx(np.std(r[0:20], ddof=1))


def test_washout_within_prior_n_sessions():
    c = np.r_[np.linspace(101, 120, 20), 100, 102, 103, 104]   # day 20 = lowest close of 20
    w = I.washout_recent(c, 20, 3)
    assert not w[20] and w[21] and w[23]
    w1 = I.washout_recent(c, 20, 2)
    assert w1[22] and not w1[23]


def test_week_fields_and_holiday_week():
    dates = ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05",       # Tue-Fri (Monday holiday)
             "2024-01-08", "2024-01-09", "2024-01-10", "2024-01-11", "2024-01-12"]
    d = frame(dates, [10, 11, 12, 9, 20, 21, 22, 23, 24])
    W = I.week_fields(d)
    assert list(W["first"]) == [True, False, False, False, True, False, False, False, False]
    assert list(W["last"]) == [False, False, False, True, False, False, False, False, True]
    assert list(W["left"][:4]) == [3, 2, 1, 0]
    assert W["wtd_high"][3] == 13 and W["wtd_low"][3] == 8 and W["wtd_low"][4] == 19
    # weekly IBS at the week's last close: (9 - 8) / (13 - 8)
    assert W["wibs"][3] == pytest.approx(0.2)
    assert W["wret"][8] == pytest.approx(24 / 9 - 1)


def test_compass_signs():
    c = np.r_[np.linspace(100, 200, 300)]
    cp = I.compass(c)
    assert np.isnan(cp[200]) and cp[299] == pytest.approx(1.0)
    c2 = np.r_[np.linspace(100, 200, 280), np.linspace(199, 180, 20)]
    assert I.compass(c2)[299] == pytest.approx(-1 / 3)


def test_pension_signal_resets_each_copy():
    rs = np.array([0.0, 0.03, 0.0, 0.0])
    rb = np.zeros(4)
    sig = I.pension_signal(rs, rb, deltas=(0.005,))
    w1 = 0.6 * 1.03 / (0.6 * 1.03 + 0.4)
    assert sig[1] == pytest.approx(w1 - 0.6)
    assert sig[2] == pytest.approx(0.0)          # copy reset after day 1 (|dev| >= 0.5%)
    sig2 = I.pension_signal(rs, rb, deltas=(0.02,))
    assert sig2[2] == pytest.approx(w1 - 0.6)     # 2% copy not reset


def test_gap_force_flag():
    d = frame(["2013-02-20", "2013-02-21", "2013-05-23", "2013-05-24"], [1, 2, 3, 4])
    f = I.gap_force(d.date)
    assert list(f) == [False, True, False, False]


def test_every_idea_builds_and_runs_on_a_random_walk():
    dd, P = S.random_walk_path(700, seed=2)
    n = len(dd)
    rng = np.random.default_rng(0)
    ext = {"iv": 20 + rng.standard_normal(n), "rs": rng.standard_normal(n) * 0.01,
           "rb": rng.standard_normal(n) * 0.004}
    F = I.features(dd, **ext)
    tot = {}
    for idea in I.IDEAS:
        vs = I.versions(idea)
        assert len(vs) == I.GRID_SIZE[idea]
        assert len({I.vname(p) for p in vs}) == len(vs)
        pts = []
        for p in vs:
            tr = S.simulate(F["c"], P, H=I.build(F, p)["H"], **{k: v for k, v in I.build(F, p).items() if k != "H"})
            pts += list(tr.pts)
        tot[idea] = pts
    for idea, pts in tot.items():
        assert len(pts) > 20, idea


def test_versions_and_mains_are_declared():
    assert I.GRID_SIZE == {"washout_thrust": 48, "weekly_flush": 32, "bear_rally_fade": 32, "weekly_or": 16,
                           "ibs_pension": 8}
    for idea in I.IDEAS:
        names = {I.vname(p) for p in I.versions(idea)}
        assert I.vname(I.MAIN[idea]) in names
