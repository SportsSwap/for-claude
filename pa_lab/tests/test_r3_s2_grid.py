"""R3-S2 grid runner: per-version stats, grids as declared, and a random-walk run that must show no edge."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s2_setups"))
import s2_data as D  # noqa: E402
import s2_grid as G  # noqa: E402


def test_declared_grid_sizes():
    assert G.n_versions("ttm") == 27648
    assert G.n_versions("brooks") == 26880
    assert G.n_versions("sb") == 28800


def test_vstats_sharpe_trades_and_costs():
    # 4 days, one long trade day 0 -> day 1, one short trade on day 2
    mc = np.array([100., 101, 102, 104, 103, 102, 101, 100.])
    mday = np.array([0, 0, 1, 1, 2, 2, 3, 3])
    day_last = np.array([1, 3, 5, 7])
    tr = (2, np.array([0, 4]), np.array([100., 103]), np.array([3, 5]), np.array([104., 102]), np.array([2., 1]),
          np.array([1, -1]), np.array([0, 1]), np.array([1, 1]))
    pb = np.array([[0, 2], [2, 4], [4, 4], [2, 4], [0, 4]])
    v = G.vstats(tr, mc, mday, day_last, 4, pb, cost_pts=1.0)
    s = dict(zip(G.STAT_COLS, v))
    assert s["n_p1"] == 1 and s["n_p2"] == 1 and s["n_p3"] == 0 and s["n_all"] == 2
    assert np.isclose(s["avgR_p1"], (4 - 1) / 2) and np.isclose(s["avgR_p2"], (1 - 1) / 1)
    assert np.isclose(s["pct_all"], 4 - 1 + (1 / 103 * 100 - 1 / 103 * 100))
    assert s["win_p1"] == 1.0 and s["win_p2"] == 0.0
    assert np.isclose(s["pcthi_p1"], 4 - 0.02)
    pnl = np.array([1 - 1, 3, 0, 0])
    assert np.isclose(s["sh_real_p1"], pnl[:2].mean() / pnl[:2].std(ddof=1) * np.sqrt(252))


def test_random_walk_shows_no_edge():
    import lab_checks as lc
    m = lc.random_walk_bars(400, seed=11, start="2016-01-04")
    a = D.minute_arrays(m)
    pb = G.period_bounds(a["days"], [("a", "2016-01-01", "2016-08-01"), ("b", "2016-08-01", "2017-01-01"),
                                     ("c", "2017-01-01", "2018-01-01")])
    for idea in ("ttm", "brooks", "sb"):
        df = G.run_grid(a, idea, pb, cost_pts=0.0, sample=60, seed=1)
        r = df["avgR_all"].to_numpy()
        n = df["n_all"].to_numpy()
        assert (n > 0).all(), idea
        # no-cost mean R per version scatters around 0: the average across versions is small and both signs occur
        assert abs(np.average(r, weights=n)) < 0.08, (idea, np.average(r, weights=n))
        assert (r > 0).mean() < 0.9 and (r < 0).mean() < 0.9, idea
