"""Unit tests for scripts/lab_checks.py (hand-checked numbers)."""
import datetime as dt
import math

import numpy as np
import pandas as pd
import pytest

import lab_checks as lc


def o(y, m, d):
    return dt.date(y, m, d).toordinal()


# ------------------------------------------------------------------ trade / daily summaries
def test_trade_stats_hand_example():
    s = lc.trade_stats(np.array([1.0, -1.0, 2.0, -0.5]))
    assert s["trades"] == 4
    assert s["win"] == pytest.approx(0.5)
    assert s["avg_R"] == pytest.approx(0.375)
    assert s["sum_R"] == pytest.approx(1.5)
    assert s["pf"] == pytest.approx(2.0)          # 3 / 1.5
    assert s["dd_R"] == pytest.approx(1.0)        # cum 1, 0, 2, 1.5


def test_trade_stats_drawdown_counts_from_zero():
    # first trade loses: the drawdown starts from the flat start, not from the first equity point
    assert lc.trade_stats(np.array([-2.0, 1.0]))["dd_R"] == pytest.approx(2.0)


def test_trade_stats_empty_and_no_losers():
    assert lc.trade_stats(np.zeros(0))["trades"] == 0
    assert math.isinf(lc.trade_stats(np.array([1.0, 2.0]))["pf"])


def test_daily_stats_sharpe_and_drawdown():
    x = np.array([1.0, -1.0, 2.0, -3.0, 1.0])
    s = lc.daily_stats(x)
    sd = np.std(x, ddof=1)
    assert s["sharpe"] == pytest.approx(0.0 / sd * math.sqrt(252))
    assert s["sum_pct"] == pytest.approx(0.0)
    assert s["dd_pct"] == pytest.approx(3.0)      # cum 1, 0, 2, -1, 0 -> peak 2, trough -1
    s2 = lc.daily_stats(np.array([0.1, 0.3]))
    assert s2["sharpe"] == pytest.approx(0.2 / np.std([0.1, 0.3], ddof=1) * math.sqrt(252))


def test_per_period_splits_days_and_trades():
    day = np.array([o(2020, 1, 2), o(2020, 1, 3), o(2022, 1, 3), o(2022, 1, 4)])
    pnl = np.array([1.0, 0.0, -1.0, 0.5])
    tday = np.array([o(2020, 1, 2), o(2022, 1, 3), o(2022, 1, 4)])
    r = np.array([2.0, -1.0, 0.5])
    bounds = [("a", o(2019, 1, 1), o(2021, 1, 1)), ("b", o(2021, 1, 1), o(2023, 1, 1))]
    df = lc.per_period(day, pnl, tday, r, bounds)
    assert list(df["period"]) == ["a", "b"]
    assert list(df["trades"]) == [1, 2]
    assert list(df["sum_R"]) == pytest.approx([2.0, -0.5])
    assert list(df["sum_pct"]) == pytest.approx([1.0, -0.5])
    assert list(df["days"]) == [2, 2]


def test_per_year_one_row_per_year():
    day = np.array([o(2020, 1, 2), o(2020, 6, 1), o(2021, 3, 1)])
    df = lc.per_year(day, np.array([1.0, 1.0, -1.0]), day, np.array([1.0, 1.0, -1.0]))
    assert list(df["period"]) == ["2020", "2021"]
    assert list(df["sum_R"]) == pytest.approx([2.0, -1.0])


def test_lab_periods_cover_declared_dates():
    b = dict((n, (s, e)) for n, s, e in lc.lab_periods())
    assert b["p1"][1] == o(2021, 10, 1) and b["p2"] == (o(2021, 10, 1), o(2024, 8, 1))
    assert b["p3"] == (o(2024, 8, 1), o(2026, 11, 7))      # 6 Nov 2026 inclusive


# ------------------------------------------------------------------ robust score
def test_robust_one_dimension():
    sc = lc.robust({(0,): 1.0, (1,): 2.0, (2,): 6.0})
    assert sc[(0,)] == pytest.approx(1.5)
    assert sc[(1,)] == pytest.approx(3.0)
    assert sc[(2,)] == pytest.approx(4.0)


def test_robust_two_dimensions_uses_only_axis_neighbours():
    sh = {(0, 0): 0.0, (0, 1): 1.0, (1, 0): 2.0, (1, 1): 9.0}
    sc = lc.robust(sh)
    assert sc[(0, 0)] == pytest.approx((0 + 2 + 1) / 3)    # diagonal (1,1) not a neighbour


# ------------------------------------------------------------------ t-test
def test_ttest_R_matches_hand_t_and_bonferroni():
    r = np.array([1.0, 2.0, 3.0, -1.0])
    t = r.mean() / (r.std(ddof=1) / 2)
    out = lc.ttest_R(r, n_tests=10)
    assert out["t"] == pytest.approx(t)
    assert out["n"] == 4
    assert 0 < out["p"] < 1
    assert out["p_bonf"] == pytest.approx(min(1.0, out["p"] * 10))
    assert lc.ttest_R(r, n_tests=1000)["p_bonf"] == 1.0


# ------------------------------------------------------------------ trade-order Monte Carlo
def test_trade_order_mc_ordering_and_sum():
    rng = np.random.default_rng(1)
    r = rng.normal(0.05, 1.0, 300)
    mc = lc.trade_order_mc(r, n=2000, seed=3)
    assert mc["final_R"] == pytest.approx(r.sum())
    assert 0 <= mc["dd_p5"] <= mc["dd_median"] <= mc["dd_p95"] <= mc["dd_worst"]
    assert mc["dd_worst"] <= np.abs(r[r < 0]).sum() + 1e-9
    assert mc == lc.trade_order_mc(r, n=2000, seed=3)        # seeded


def test_trade_order_mc_winners_only_has_no_drawdown():
    mc = lc.trade_order_mc(np.array([1.0, 0.5, 2.0]), n=100, seed=0)
    assert mc["dd_worst"] == 0.0


def test_trade_order_mc_two_losers_worst_is_both():
    # [-1, -1, +5]: some order puts both losers first -> worst drawdown 2
    mc = lc.trade_order_mc(np.array([-1.0, -1.0, 5.0]), n=500, seed=0)
    assert mc["dd_worst"] == pytest.approx(2.0)
    assert mc["dd_real"] == pytest.approx(2.0)


# ------------------------------------------------------------------ slot shuffle
def _bars(n_days=40, per_day=5, seed=0):
    rng = np.random.default_rng(seed)
    day = np.repeat(np.arange(n_days), per_day)
    k = np.tile(np.arange(per_day), n_days)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(day))))
    op = np.r_[100.0, c[:-1]] * np.exp(rng.normal(0, 0.002, len(day)))
    h = np.maximum(op, c) * (1 + rng.uniform(0, 0.003, len(day)))
    l = np.minimum(op, c) * (1 - rng.uniform(0, 0.003, len(day)))
    return op, h, l, c, day, k


def test_slot_shuffle_keeps_early_bars_and_valid_ohlc():
    op, h, l, c, day, k = _bars()
    start = 20 * 5
    o2, h2, l2, c2 = lc.slot_shuffle(op, h, l, c, day, k, start, np.random.default_rng(5))
    assert np.array_equal(o2[:start], op[:start]) and np.array_equal(c2[:start], c[:start])
    assert (h2 >= np.maximum(o2, c2) - 1e-12).all() and (l2 <= np.minimum(o2, c2) + 1e-12).all()
    assert not np.allclose(c2[start:], c[start:])


def test_slot_shuffle_bar_shapes_come_from_same_time_of_day_later_bars():
    op, h, l, c, day, k = _bars()
    start = 20 * 5
    o2, h2, l2, c2 = lc.slot_shuffle(op, h, l, c, day, k, start, np.random.default_rng(7))
    real = np.log(c / op)
    for i in range(start, len(c)):
        pool = np.flatnonzero((k == k[i]) & (np.arange(len(c)) >= start))
        assert np.isclose(real[pool], np.log(c2[i] / o2[i])).any()


def test_slot_shuffle_first_bar_of_day_keeps_real_gap():
    op, h, l, c, day, k = _bars()
    start = 20 * 5
    o2, h2, l2, c2 = lc.slot_shuffle(op, h, l, c, day, k, start, np.random.default_rng(9))
    for i in range(start, len(c), 5):            # first bar of each later day
        assert o2[i] / c2[i - 1] == pytest.approx(op[i] / c[i - 1])


# ------------------------------------------------------------------ family-wise p
def test_familywise_p_hand_example():
    real = np.array([2.0, 1.0])
    sims = np.array([[0.0, 0.0], [3.0, 0.0], [1.0, 1.5]])
    single, fam = lc.familywise_p(real, sims)
    assert single == pytest.approx([0.5, 0.5])      # (1+1)/4 each
    assert fam == pytest.approx([0.5, 0.75])        # row maxima 0, 3, 1.5


# ------------------------------------------------------------------ random-walk bars
def test_random_walk_bars_24h_format():
    m = lc.random_walk_bars(5, seed=1, start="2024-01-01")
    assert list(m.columns) == ["ts_event", "open", "high", "low", "close", "volume"]
    assert str(m["ts_event"].dt.tz) == "UTC"
    et = m["ts_event"].dt.tz_convert("America/New_York")
    assert et.dt.date.nunique() == 5 and (et.dt.day_of_week < 5).all()
    assert len(m) == 5 * 1440
    assert (m["high"] >= m[["open", "close"]].max(axis=1)).all()
    assert (m["low"] <= m[["open", "close"]].min(axis=1)).all()
    assert m["ts_event"].is_monotonic_increasing


def test_random_walk_bars_rth_session_and_seed():
    m = lc.random_walk_bars(3, seed=2, start="2024-03-08", session="rth")
    et = m["ts_event"].dt.tz_convert("America/New_York")
    hm = et.dt.hour * 60 + et.dt.minute
    assert hm.min() == 4 * 60 and hm.max() == 15 * 60 + 59
    assert len(m) == 3 * 720
    m2 = lc.random_walk_bars(3, seed=2, start="2024-03-08", session="rth")
    pd.testing.assert_frame_equal(m, m2)


def test_familywise_p_counts_ties_as_at_least_as_good():
    single, fam = lc.familywise_p(np.array([1.0]), np.array([[1.0], [0.0]]))
    assert single == pytest.approx([2 / 3]) and fam == pytest.approx([2 / 3])
