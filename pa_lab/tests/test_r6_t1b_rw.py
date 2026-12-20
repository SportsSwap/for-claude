"""Random-walk check for R6-T1b: the whole 624-version family on driftless random-walk daily bars shows no edge,
and the pick / period helpers of the runner behave (scripts/research_bots/round6/t1b/r6t1b_run.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1b"))
import r6t1b_run as rr  # noqa: E402
import r6t1b_ideas as ri  # noqa: E402


@pytest.fixture(scope="module")
def rw():
    return pd.concat([rr.rw_family(seed=s, n=5000).assign(seed=s) for s in range(1, 7)], ignore_index=True)


def test_random_walk_family_has_no_edge(rw):
    assert len(rw) == 6 * 624
    assert abs(rw.sharpe.median()) < 0.15
    # each idea's average t-stat of points per trade stays near zero
    g = rw.groupby("idea").t_pts.mean()
    assert (g.abs() < 0.75).all(), g.to_dict()
    assert (rw.t_pts.abs() > 4).mean() < 0.005


def test_random_walk_mains_not_significant(rw):
    mains = {ri.vname(ri.main(i)) for i in ri.IDEAS}
    m = rw[rw.version.isin(mains)].groupby(["idea", "version"]).t_pts.mean()   # one path can be lucky; 6 average out
    assert (m.abs() < 1.5).all(), m.to_string()


def test_period_masks_stop_at_2025():
    dates = pd.to_datetime(["2012-12-03", "2021-09-30", "2021-10-01", "2024-07-31", "2024-08-01", "2025-12-31",
                            "2026-01-02"])
    pm = rr.period_masks(dates, np.ones(len(dates), bool))
    assert list(pm["p1"]) == [1, 1, 0, 0, 0, 0, 0]
    assert list(pm["p2"]) == [0, 0, 1, 1, 0, 0, 0]
    assert list(pm["p3"]) == [0, 0, 0, 0, 1, 1, 0]
    assert not pm["all"][-1]


def test_pick_ignores_controls_and_thin_versions():
    vs = ri.versions("vol_dip")
    res = pd.DataFrame({"version": [ri.vname(p) for p in vs],
                        "NQ_p1_sh": [5.0 if p["ctrl"] else 1.0 for p in vs],
                        "NQ_p1_n": [100] * len(vs)})
    best = vs.index(next(p for p in vs if not p["ctrl"] and p["r"] == 1.5 and p["H"] == 5))
    res.loc[best, "NQ_p1_sh"] = 2.0
    out, b = rr.pick("vol_dip", res)
    assert not vs[b]["ctrl"]
    res.loc[best, "NQ_p1_n"] = 10
    out, b2 = rr.pick("vol_dip", res)
    assert b2 != best
