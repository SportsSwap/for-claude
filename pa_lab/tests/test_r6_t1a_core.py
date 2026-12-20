"""Tests for R6-T1a's order simulator (scripts/research_bots/round6/t1a/r6t1a_core.py): next-day limit / buy-stop
entries, honest fills, resting stops and exit limits, first-profitable-open exit, and no edge on a random walk."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1a"))
import r6t1a_core as rc  # noqa: E402


def bars(rows):
    a = np.array(rows, float)
    return a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(), a[:, 3].copy()


def run(rows, setup_days, otype, oprice=None, atr=1.0, **kw):
    o, h, l, c = bars(rows)
    n = len(c)
    setup = np.zeros(n, bool); setup[list(setup_days)] = True
    op = np.full(n, np.nan) if oprice is None else np.asarray(oprice, float)
    return rc.simulate2(o, h, l, c, np.full(n, atr), setup, otype, op, **kw)


# ------------------------------------------------------------------ close entry
def test_close_entry_fills_at_signal_close_and_exits_at_strength_close():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 103, 99, 102), (102, 104, 101, 103)]
    ex = np.array([False, False, True, False])
    tr, _ = run(rows, [1], 0, k=6.0, exitc=ex, H=10)
    assert len(tr) == 1
    t = tr.iloc[0]
    assert (t.i_sig, t.i_in, t.i_out) == (1, 1, 2)
    assert t.px_in == 99 and t.px_out == 102 and t.how == "exit"


def test_close_entry_exit_signal_on_entry_day_is_ignored():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 100, 98, 99.5), (99, 103, 99, 102)]
    ex = np.array([False, True, False, True])
    tr, _ = run(rows, [1], 0, k=6.0, exitc=ex, H=10)
    assert tr.iloc[0].i_out == 3


# ------------------------------------------------------------------ limit entry
def test_limit_fills_only_if_traded_through():
    # limit at 97 (close 99 - 2 x ATR1); day 2 low is exactly 97 -> no fill (touch only); day 3 not valid any more
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (98, 99, 97, 98.5), (98, 99, 96, 98)]
    op = np.array([np.nan, 97.0, np.nan, np.nan])
    tr, orders = run(rows, [1], 1, op, k=6.0, H=2)
    assert len(tr) == 0
    assert orders.filled.tolist() == [False]
    tr2, orders2 = run(rows, [1], 1, op, k=6.0, H=1, touch=True)
    assert len(tr2) == 1 and tr2.iloc[0].px_in == 97 and tr2.iloc[0].i_in == 2
    assert orders2.filled.tolist() == [True]


def test_limit_fill_at_open_when_gapping_below():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (95, 99, 94.5, 98), (98, 99, 97, 98)]
    op = np.array([np.nan, 97.0, np.nan, np.nan])
    tr, _ = run(rows, [1], 1, op, k=6.0, H=1)
    t = tr.iloc[0]
    assert t.px_in == 95 and t.i_in == 2
    assert t.i_out == 3 and t.how == "time" and t.px_out == 98


def test_limit_fill_bar_also_reaching_stop_is_stopped_in_that_bar():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (98, 99, 90, 98), (98, 99, 97, 98)]
    op = np.array([np.nan, 97.0, np.nan, np.nan])
    tr, _ = run(rows, [1], 1, op, k=3.0, H=5)       # stop = fill 97 - 3 = 94; day 2 low 90
    t = tr.iloc[0]
    assert t.how == "stop" and t.px_out == 94 and t.i_out == 2


def test_close_exit_allowed_on_fill_day_for_intraday_fill():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (98, 101, 96, 100.5), (98, 99, 97, 98)]
    op = np.array([np.nan, 97.0, np.nan, np.nan])
    ex = np.array([False, False, True, False])
    tr, _ = run(rows, [1], 1, op, k=6.0, exitc=ex, H=5)
    t = tr.iloc[0]
    assert (t.i_in, t.i_out, t.px_in, t.px_out) == (2, 2, 97, 100.5)


def test_unfilled_order_is_replaced_by_a_new_setup():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 100, 98.5, 98.6), (98, 99, 96, 98), (98, 99, 97, 98)]
    op = np.array([np.nan, 97.0, 96.6, np.nan, np.nan])
    tr, orders = run(rows, [1, 2], 1, op, k=6.0, H=1)
    assert orders.filled.tolist() == [False, True]
    assert tr.iloc[0].px_in == 96.6 and tr.iloc[0].i_sig == 2 and tr.iloc[0].i_in == 3


# ------------------------------------------------------------------ buy stop entry
def test_buy_stop_fills_on_touch_and_at_open_when_gapping_above():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 101, 98.5, 100), (100, 102, 99.5, 101)]
    op = np.array([np.nan, 101.0, np.nan, np.nan])
    tr, _ = run(rows, [1], 2, op, k=6.0, H=1)
    assert tr.iloc[0].px_in == 101 and tr.iloc[0].i_in == 2
    rows[2] = (102, 103, 101.5, 102.5)
    tr, _ = run(rows, [1], 2, op, k=6.0, H=1)
    assert tr.iloc[0].px_in == 102


def test_buy_stop_structural_stop_below_signal_low():
    # stopmode 1: stop = min(signal low, completed-bar lows before the fill bar) - 0.25 ATR, capped at fill - 3 ATR
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 101, 98.5, 100), (100, 100.5, 97.6, 98)]
    op = np.array([np.nan, 100.5, np.nan, np.nan])     # fill 100.5 -> cap 97.5 does not bind; stop 98 - 0.25
    tr, _ = run(rows, [1], 2, op, k=6.0, H=5, stopmode=1)
    t = tr.iloc[0]
    assert t.how == "stop" and t.px_out == pytest.approx(97.75) and t.i_out == 3


def test_r_target_is_risk_multiple_and_needs_trade_through():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 101, 98.5, 100), (100, 103.25, 99.5, 101),
            (101, 103.3, 100, 101)]
    op = np.array([np.nan, 100.5, np.nan, np.nan, np.nan])
    # fill 100.5, stop 97.75, risk 2.75 -> 1R target 103.25: day 3 high == 103.25 (touch only), day 4 through
    tr, _ = run(rows, [1], 2, op, k=6.0, H=5, stopmode=1, tgtmode=1, R=1.0)
    assert tr.iloc[0].how == "target" and tr.iloc[0].i_out == 4 and tr.iloc[0].px_out == pytest.approx(103.25)
    tr, _ = run(rows, [1], 2, op, k=6.0, H=5, stopmode=1, tgtmode=1, R=1.0, touch=True)
    assert tr.iloc[0].i_out == 3


# ------------------------------------------------------------------ exits
def test_prior_high_resting_limit_exit_uses_previous_day_high():
    rows = [(100, 101, 99, 100), (100, 102, 98, 99), (99, 102, 98.5, 100), (100, 102.5, 99.5, 101)]
    tr, _ = run(rows, [1], 0, k=6.0, H=10, tgtmode=2)
    # day 2 level = day 1 high 102: high 102 is a touch only; day 3 level = day 2 high 102, high 102.5 -> through
    t = tr.iloc[0]
    assert t.how == "target" and t.i_out == 3 and t.px_out == 102


def test_first_profitable_open_exit():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 101.5, 98.5, 100), (100.5, 101, 99, 100), (101.5, 102, 101, 101.8)]
    op = np.array([np.nan, 101.0, np.nan, np.nan, np.nan])
    tr, _ = run(rows, [1], 2, op, k=6.0, H=10, bail_o=True)
    t = tr.iloc[0]
    assert t.px_in == 101 and t.i_out == 4 and t.px_out == 101.5 and t.how == "exit"


def test_first_profitable_close_exit_can_be_the_fill_day():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 101.5, 98.5, 101.2), (100.5, 101, 99, 100)]
    op = np.array([np.nan, 101.0, np.nan, np.nan])
    tr, _ = run(rows, [1], 2, op, k=6.0, H=10, bail_c=True)
    assert tr.iloc[0].i_out == 2 and tr.iloc[0].px_out == 101.2


def test_stop_gap_fills_at_open():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (90, 92, 89, 91)]
    tr, _ = run(rows, [1], 0, k=3.0, H=10)
    assert tr.iloc[0].how == "stop" and tr.iloc[0].px_out == 90


def test_add_limit_second_unit():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 100, 96.5, 98), (98, 101, 97, 100.5)]
    op = np.array([np.nan, 97.0, np.nan, np.nan])
    ex = np.array([False, False, False, True])
    tr, _ = run(rows, [1], 3, op, k=6.0, exitc=ex, H=10)
    t = tr.iloc[0]
    assert t.units == 2 and t.px_in == 99 and t.sum_px_in == 99 + 97
    assert t.pts == pytest.approx((100.5 - 99) + (100.5 - 97))


def test_minute_path_order_inside_session():
    # daily bars 0..2; day 2's path: 3 minutes. limit 97: minute 1 trades 96.9 (fill), minute 2 low 93 -> stop 94
    o, h, l, c = bars([(100, 101, 99, 100), (100, 101, 98, 99), (98, 99, 93, 95)])
    po = np.array([100, 100, 98.0, 97.0, 95.0]); ph = np.array([101, 101, 99.0, 97.5, 96.0])
    pl = np.array([99, 98, 97.5, 96.9, 93.0])
    seg = np.array([0, 1, 2, 5]); oidx = np.array([0, 1, 2])
    setup = np.array([False, True, False]); op = np.array([np.nan, 97.0, np.nan])
    tr, _ = rc.simulate2(o, h, l, c, np.ones(3), setup, 1, op, k=3.0, H=5,
                         path={"po": po, "ph": ph, "pl": pl, "seg": seg, "oidx": oidx})
    t = tr.iloc[0]
    assert t.px_in == 97 and t.how == "stop" and t.px_out == 94


# ------------------------------------------------------------------ random walk: no edge
@pytest.mark.parametrize("otype,kw", [(0, {}), (1, {}), (2, {"stopmode": 1}), (2, {"bail_o": True}),
                                      (2, {"stopmode": 1, "tgtmode": 1, "R": 1.0}), (3, {"tgtmode": 2}),
                                      (0, {"bail_c": True})])
def test_random_walk_has_no_edge(otype, kw):
    """Tick-lattice minute random walk (levels on the tick grid): every level fill is a price that traded, so no
    version may show an edge (|t| of the mean R per trade < 3.5)."""
    rs = []
    for s in range(30):
        d, P = rc.random_walk_path(800, seed=s)
        o, h, l, c = (d[x].to_numpy() for x in ("open", "high", "low", "close"))
        atr = np.full(len(c), 5.0)                     # daily sd about 5 points; all offsets on the 0.25 grid
        setup = (c - l) / (h - l) < 0.2
        op = c - 0.5 * atr if otype in (1, 3) else (h + 0.25 if kw.get("bail_o") else c + 0.25 * atr)
        ex = np.r_[False, c[1:] > h[:-1]]
        tr, _ = rc.simulate2(o, h, l, c, atr, setup, otype, op, k=3.0, H=5, exitc=ex, path=P, **kw)
        rs.append((tr.pts / tr.atr).to_numpy())
    r = np.concatenate(rs)
    assert len(r) > 500
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    assert abs(t) < 3.5, (r.mean(), t)
