"""Tests for R3-D1's daily dip toolkit: indicators and the simulator (scripts/research_bots/round3/d1_dip/dipcore.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round3" / "d1_dip"))
import dipcore as dc  # noqa: E402

NAN = float("nan")


def bars(rows):
    a = np.array(rows, float)
    return a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(), a[:, 3].copy()


def flat_bars(n, px=100.0):
    o = np.full(n, px); return o, o + 1, o - 1, o.copy()


# ------------------------------------------------------------------ indicators
def test_sma_uses_bars_up_to_today():
    c = np.arange(1.0, 11.0)
    s = dc.sma(c, 3)
    assert np.isnan(s[1]) and s[2] == pytest.approx(2.0) and s[9] == pytest.approx(9.0)


def test_rsi_wilder_matches_reference():
    rng = np.random.default_rng(1)
    c = 100 + np.cumsum(rng.standard_normal(200))
    n = 4
    d = np.diff(c)
    up, dn = np.maximum(d, 0), np.maximum(-d, 0)
    au, ad = up[:n].mean(), dn[:n].mean()
    ref = np.full(len(c), NAN)
    ref[n] = 100 - 100 / (1 + au / ad)
    for i in range(n + 1, len(c)):
        au = (au * (n - 1) + up[i - 1]) / n; ad = (ad * (n - 1) + dn[i - 1]) / n
        ref[i] = 100 - 100 / (1 + au / ad)
    got = dc.rsi(c, n)
    assert np.isnan(got[n - 1])
    np.testing.assert_allclose(got[n:], ref[n:], rtol=1e-10)


def test_rsi_all_up_is_100():
    assert dc.rsi(np.arange(1.0, 20.0), 2)[-1] == pytest.approx(100.0)


def test_atr_simple_mean_of_true_ranges():
    o, h, l, c = bars([[10, 11, 9, 10], [10, 12, 10, 11], [11, 11, 8, 9], [9, 10, 9, 10]])
    a = dc.atr(h, l, c, 2)
    # true ranges: -, max(2, |12-10|, |10-10|)=2, max(3, 0, 3)=3, max(1, 1, 0)=1
    assert np.isnan(a[1]) and a[2] == pytest.approx(2.5) and a[3] == pytest.approx(2.0)


def test_ibs_and_flat_day():
    o, h, l, c = bars([[10, 12, 8, 9], [10, 10, 10, 10]])
    x = dc.ibs(h, l, c)
    assert x[0] == pytest.approx(0.25) and np.isnan(x[1])


# ------------------------------------------------------------------ simulator (daily path)
def run(o, h, l, c, entry, exitc=None, H=1, k=6.0, R=0.0, side=1, atr=None, **kw):
    n = len(c)
    atr = np.full(n, 1.0) if atr is None else atr
    exitc = np.zeros(n, bool) if exitc is None else exitc
    return dc.simulate_daily(o, h, l, c, atr, np.asarray(entry, bool), exitc, H=H, k=k, R=R, side=side, **kw)


def test_time_exit_one_day():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 103, 99, 102], [102, 103, 101, 102]])
    t = run(o, h, l, c, [True, False, False], H=1)
    assert len(t) == 1
    r = t.iloc[0]
    assert (r.i_in, r.i_out, r.px_in, r.px_out, r.how) == (0, 1, 100, 102, "time")
    assert r.pts == pytest.approx(2.0)


def test_stop_on_touch_fills_at_stop():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 100.5, 97, 99], [99, 100, 98, 99]])
    t = run(o, h, l, c, [True, False, False], H=3, k=2.0)        # S = 98
    r = t.iloc[0]
    assert (r.i_out, r.px_out, r.how) == (1, 98.0, "stop")


def test_stop_gap_through_fills_at_open():
    o, h, l, c = bars([[100, 101, 99, 100], [96, 97, 95, 96], [96, 97, 95, 96]])
    r = run(o, h, l, c, [True, False, False], H=3, k=2.0).iloc[0]
    assert (r.i_out, r.px_out, r.how) == (1, 96.0, "stop")


def test_target_needs_trade_through_and_touch_variant():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 102, 99.5, 101], [101, 102.5, 100.5, 101]])
    # k = 1, R = 2: S = 99, T = 102. Day 1 high == T (touch only), day 2 trades through.
    r = run(o, h, l, c, [True, False, False], H=10, k=1.0, R=2.0).iloc[0]
    assert (r.i_out, r.px_out, r.how) == (2, 102.0, "target")
    r2 = run(o, h, l, c, [True, False, False], H=10, k=1.0, R=2.0, touch=True).iloc[0]
    assert (r2.i_out, r2.how) == (1, "target")


def test_stop_and_target_same_day_stop_first():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 103, 98.5, 101], [101, 101, 101, 101]])
    r = run(o, h, l, c, [True, False, False], H=10, k=1.0, R=2.0).iloc[0]
    assert (r.i_out, r.px_out, r.how) == (1, 99.0, "stop")


def test_strength_exit_first_close_after_entry_not_entry_day():
    o, h, l, c = flat_bars(6)
    ex = np.array([True, False, False, True, False, False])
    r = run(o, h, l, c, [True] + [False] * 5, exitc=ex, H=15).iloc[0]
    assert (r.i_out, r.how) == (3, "exit")


def test_cap_h_ends_strength_trade():
    o, h, l, c = flat_bars(8)
    r = run(o, h, l, c, [True] + [False] * 7, exitc=np.zeros(8, bool), H=3).iloc[0]
    assert (r.i_out, r.how) == (3, "time")


def test_one_position_at_a_time_and_reentry_at_exit_close():
    o, h, l, c = flat_bars(6)
    t = run(o, h, l, c, [True, True, True, False, False, False], H=2)
    assert list(t.i_in) == [0, 2] and list(t.i_out) == [2, 4]


def test_short_side_mirrors():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 101, 97, 98], [98, 103, 97, 99]])
    r = run(o, h, l, c, [True, False, False], H=1, side=-1).iloc[0]
    assert r.pts == pytest.approx(2.0)
    r = run(o, h, l, c, [True, False, False], H=3, k=2.0, side=-1).iloc[0]   # S = 102, hit on day 2
    assert (r.i_out, r.px_out, r.how) == (2, 102.0, "stop")


def test_scale_in_on_signal_adds_one_unit():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 100, 95, 96], [96, 99, 95, 98], [98, 104, 97, 103]])
    add = np.array([False, True, False, False])
    t = run(o, h, l, c, [True, False, False, False], exitc=np.array([0, 0, 0, 1], bool), H=15, k=6.0,
            add_mode=1, add_sig=add, ladder=np.array([1.0]))
    r = t.iloc[0]
    assert r.units == 2 and r.px_in == 100 and r.i_out == 3
    assert r.pts == pytest.approx((103 - 100) + (103 - 96))


def test_ladder_adds_on_lower_closes_and_caps():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 100, 97, 98], [98, 98, 95, 96], [96, 96, 93, 94],
                       [94, 101, 93, 100]])
    t = run(o, h, l, c, [True, False, False, False, False], exitc=np.array([0, 0, 0, 0, 1], bool), H=15, k=50.0,
            add_mode=2, ladder=np.array([1.0, 2.0]))
    r = t.iloc[0]
    assert r.units == 4                                    # 1 + 1 (at 98) + 2 (at 96); 94 is past the ladder
    assert r.pts == pytest.approx((100 - 100) + (100 - 98) + 2 * (100 - 96))
    assert r.sum_px_in == pytest.approx(100 + 98 + 2 * 96)


def test_stop_uses_first_entry_and_closes_all_units():
    o, h, l, c = bars([[100, 101, 99, 100], [100, 100, 97, 98], [98, 98, 93, 94]])
    t = run(o, h, l, c, [True, False, False], H=15, k=5.0, add_mode=2, ladder=np.array([1.0]))
    r = t.iloc[0]
    assert (r.units, r.i_out, r.px_out, r.how) == (2, 2, 95.0, "stop")
    assert r.pts == pytest.approx((95 - 100) + (95 - 98))


def test_open_trade_at_end_is_dropped():
    o, h, l, c = flat_bars(3)
    assert len(run(o, h, l, c, [False, True, False], H=5)) == 0


def test_no_lookahead_trades_before_change_identical():
    rng = np.random.default_rng(3)
    n = 400
    c = 100 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01)); o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * 1.005; l = np.minimum(o, c) * 0.995
    a = dc.atr(h, l, c, 14)
    ent = dc.ibs(h, l, c) < 0.2
    t1 = dc.simulate_daily(o, h, l, c, a, ent, c > dc.sma(c, 5), H=5, k=2.0)
    c2 = c.copy(); c2[300:] *= 1.3; h2 = h.copy(); h2[300:] *= 1.3; l2 = l.copy(); l2[300:] *= 1.3; o2 = o.copy(); o2[300:] *= 1.3
    a2 = dc.atr(h2, l2, c2, 14)
    t2 = dc.simulate_daily(o2, h2, l2, c2, a2, dc.ibs(h2, l2, c2) < 0.2, c2 > dc.sma(c2, 5), H=5, k=2.0)
    k1 = t1[t1.i_out < 300]; k2 = t2[t2.i_out < 300]
    pd.testing.assert_frame_equal(k1.reset_index(drop=True), k2.reset_index(drop=True))


# ------------------------------------------------------------------ minute path
def test_minute_path_stop_overnight_and_close_exit():
    # daily closes (15:59 bars): day0 100, day1 101, day2 99. path minutes for day1: 99.5, 97.9 (overnight low), 101
    o, h, l, c = bars([[100, 100, 100, 100], [100, 101, 98, 101], [101, 101, 99, 99]])
    po = np.array([100.0, 99.5, 98.5, 100.0, 101.0, 100.0])
    ph = np.array([100.0, 99.6, 98.6, 101.0, 101.0, 100.0])
    pl = np.array([100.0, 99.4, 97.9, 99.9, 100.0, 99.0])
    seg = np.array([0, 1, 4, 6])            # day i's path = minutes seg[i]..seg[i+1]-1
    a = np.full(3, 1.0)
    t = dc.simulate(o, h, l, c, a, np.array([True, False, False]), np.zeros(3, bool), H=2, k=2.0,
                    po=po, ph=ph, pl=pl, seg=seg)
    r = t.iloc[0]
    assert (r.i_out, r.px_out, r.how) == (1, 98.0, "stop")
    t = dc.simulate(o, h, l, c, a, np.array([True, False, False]), np.zeros(3, bool), H=2, k=3.0,
                    po=po, ph=ph, pl=pl, seg=seg)
    assert (t.iloc[0].i_out, t.iloc[0].px_out, t.iloc[0].how) == (2, 99.0, "time")


# ------------------------------------------------------------------ pnl / costs
def test_costs_per_unit_points_and_pct():
    tr = pd.DataFrame({"i_in": [0], "i_out": [1], "side": [1], "units": [2], "px_in": [100.0], "sum_px_in": [196.0],
                       "px_out": [101.0], "pts": [6.0], "atr": [2.0], "how": ["time"]})
    net = dc.net_points(tr, pts_cost=1.0)
    assert net[0] == pytest.approx(4.0)
    pct = dc.net_pct(tr, pct_cost=0.0001)
    assert pct[0] == pytest.approx((6.0 - 0.0001 * 196.0) / 100.0 * 100)


def test_daily_pnl_booked_on_exit_day():
    tr = pd.DataFrame({"i_out": [1, 3, 3]})
    x = dc.book(tr, np.array([1.0, 2.0, 3.0]), 5)
    np.testing.assert_allclose(x, [0, 1, 0, 5, 0])


# ------------------------------------------------------------------ robust score
def test_robust_only_over_ordered_dims_within_category():
    df = pd.DataFrame({"kind": ["a", "a", "a", "b"], "x": [0, 1, 2, 0], "sh": [1.0, 2.0, 3.0, 10.0]})
    r = dc.robust_score(df, "sh", ordered=["x"], categorical=["kind"])
    np.testing.assert_allclose(r, [1.5, 2.0, 2.5, 10.0])


# ------------------------------------------------------------------ random walk
def test_random_walk_no_edge_gross():
    rng = np.random.default_rng(7)
    n = 60000
    gap, move = rng.standard_normal(n) * 0.004, rng.standard_normal(n) * 0.009
    c = 1000 * np.exp(np.cumsum(gap + move))
    o = c * np.exp(-move)
    hi = np.maximum(o, c) * np.exp(np.abs(rng.standard_normal(n)) * 0.004)
    lo = np.minimum(o, c) * np.exp(-np.abs(rng.standard_normal(n)) * 0.004)
    a = dc.atr(hi, lo, c, 14)
    ent = dc.ibs(hi, lo, c) < 0.2
    for H, k, R in ((1, 6.0, 0.0), (5, 2.0, 0.0), (10, 1.0, 2.0)):
        t = dc.simulate_daily(o, hi, lo, c, a, ent, np.zeros(n, bool), H=H, k=k, R=R)
        r = t.pts.to_numpy() / t.atr.to_numpy()
        assert abs(r.mean()) < 3 * r.std() / np.sqrt(len(r)) + 0.01
