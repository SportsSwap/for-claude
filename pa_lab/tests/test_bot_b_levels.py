"""Tests for Bot B's level simulator (scripts/research_bots/bot_b/levels.py)."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "bot_b"))
import levels as lv  # noqa: E402

NAN = float("nan")


def bars(rows):
    a = np.array(rows, float)
    return a[:, 0], a[:, 1], a[:, 2], a[:, 3]


# ------------------------------------------------------------------ daily fills
def test_buy_stop_gap_fills_at_open():
    o, h, l, c = bars([[105, 110, 104, 108]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0)
    assert tr["fill"] == 105 and tr["exit"] == 108 and tr["how"] == "time"


def test_buy_stop_touch_fills_at_level():
    o, h, l, c = bars([[98, 101, 97, 100.5]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0)
    assert tr["fill"] == 100 and tr["exit"] == 100.5


def test_buy_stop_untouched_is_no_trade():
    o, h, l, c = bars([[98, 99.5, 97, 99]])
    assert lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0) is None


def test_entry_day_low_at_stop_counts_as_stopped_even_if_it_may_have_come_first():
    o, h, l, c = bars([[98, 103, 94, 102]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0)
    assert tr["exit"] == 95 and tr["how"] == "stop"


def test_stop_entry_target_on_entry_day_needs_high_through():
    o, h, l, c = bars([[98, 110.5, 97, 104]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 0)
    assert tr["exit"] == 110 and tr["how"] == "target"
    o, h, l, c = bars([[98, 110.0, 97, 104]])          # touch only: not filled
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 0)
    assert tr["exit"] == 104 and tr["how"] == "time"


def test_limit_entry_needs_trade_through():
    o, h, l, c = bars([[102, 104, 100.0, 103]])
    assert lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, NAN), 0, 0) is None
    o, h, l, c = bars([[102, 104, 99.5, 103]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, NAN), 0, 0)
    assert tr["fill"] == 100 and tr["exit"] == 103


def test_limit_entry_target_on_fill_day_only_on_close_through():
    o, h, l, c = bars([[102, 106, 99, 103]])           # high above target may have come before the fill
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, 105.0), 0, 0)
    assert tr["exit"] == 103 and tr["how"] == "time"
    o, h, l, c = bars([[102, 106, 99, 105.5]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, 105.0), 0, 0)
    assert tr["exit"] == 105 and tr["how"] == "target"


def test_limit_filled_at_open_whole_day_after_entry():
    o, h, l, c = bars([[99, 106, 98, 103]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, 105.0), 0, 0)
    assert tr["fill"] == 99 and tr["exit"] == 105


def test_fill_beyond_stop_exits_at_once():
    o, h, l, c = bars([[94, 96, 90, 95]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, NAN), 0, 0)
    assert tr["fill"] == 94 and tr["exit"] == 94 and tr["how"] == "stop"


def test_later_day_gap_through_stop_exits_at_open_and_stop_beats_target():
    o, h, l, c = bars([[98, 101, 97, 100.5], [93, 96, 92, 95]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 1)
    assert tr["exit"] == 93 and tr["exit_day"] == 1
    o, h, l, c = bars([[98, 101, 97, 100.5], [100, 111, 94, 105]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 1)
    assert tr["exit"] == 95 and tr["how"] == "stop"
    o, h, l, c = bars([[98, 101, 97, 100.5], [111, 112, 109, 111]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 1)
    assert tr["exit"] == 111 and tr["how"] == "target"


def test_time_exit_at_end_close():
    o, h, l, c = bars([[98, 101, 97, 100.5], [100, 102, 99, 101], [101, 104, 100, 103]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 2)
    assert tr["exit"] == 103 and tr["exit_day"] == 2


def test_sell_stop_mirror():
    o, h, l, c = bars([[95, 96, 90, 92]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (-1, "stop", 100.0, 105.0, NAN), 0, 0)
    assert tr["fill"] == 95 and tr["exit"] == 92 and tr["side"] == -1
    o, h, l, c = bars([[102, 105.0, 99, 100]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (-1, "stop", 100.0, 105.0, NAN), 0, 0)
    assert tr["fill"] == 100 and tr["exit"] == 105 and tr["how"] == "stop"


def test_limit_fill_can_come_on_a_later_valid_day():
    o, h, l, c = bars([[102, 104, 101, 103], [101, 103, 99, 102]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, NAN), 1, 1)
    assert tr["fill_day"] == 1 and tr["fill"] == 100 and tr["exit"] == 102


def test_oco_both_touched_takes_the_worse():
    o, h, l, c = bars([[100, 106, 94, 99]])
    legs = [(1, "stop", 105.0, 95.0, NAN), (-1, "stop", 95.0, 105.0, NAN)]
    tr = lv.sim_order_daily(o, h, l, c, 0, legs, 0, 0, cost=0.0)
    assert tr["how"] == "stop" and tr["R_net"] == pytest.approx(-1.0)


def test_oco_gap_side_goes_first():
    o, h, l, c = bars([[107, 110, 104, 109]])
    legs = [(1, "stop", 105.0, 95.0, NAN), (-1, "stop", 95.0, 105.0, NAN)]
    tr = lv.sim_order_daily(o, h, l, c, 0, legs, 0, 0, cost=0.0)
    assert tr["side"] == 1 and tr["fill"] == 107 and tr["exit"] == 109


def test_r_and_pnl_net_of_cost():
    o, h, l, c = bars([[98, 101, 97, 102.0]])
    tr = lv.sim_order_daily(o, h, l, c, 0, [(1, "stop", 100.0, 95.0, NAN)], 0, 0, cost=0.0002)
    assert tr["R_net"] == pytest.approx((2.0 - 0.0002 * 100) / 5.0)
    assert tr["pnl_pct"] == pytest.approx(2.0 - 0.02)


# ------------------------------------------------------------------ order rules
def test_atr_is_wilder_from_true_range():
    o, h, l, c = bars([[10, 11, 9, 10]] * 20)
    a = lv.atr(h, l, c, 14)
    assert np.isnan(a[12]) and a[13] == pytest.approx(2.0) and a[19] == pytest.approx(2.0)


def test_turtle_soup_long_setup():
    # 25 days; day 5 sets a 20-day low of 90, day 24 breaks it (low 88) and closes at 89.5
    n = 25
    h = np.full(n, 105.0); l = np.full(n, 95.0); c = np.full(n, 100.0); o = np.full(n, 100.0)
    l[5] = 90.0; l[24] = 88.0; c[24] = 89.5
    orders = lv.orders_turtle_soup(o, h, l, c, np.full(n + 1, 2.0), N=20, R=2.0, H=5)
    assert len(orders) == 1
    od = orders[0]
    assert od["t"] == 25 and od["end"] == 29
    side, kind, E, S, T = od["legs"][0]
    assert (side, kind, E) == (1, "stop", 90.0) and S == pytest.approx(88.0 - 0.1) and T == pytest.approx(90 + 2 * 2.1)


def test_turtle_soup_needs_prior_low_three_days_back_and_close_below():
    n = 25
    h = np.full(n, 105.0); l = np.full(n, 95.0); c = np.full(n, 100.0); o = np.full(n, 100.0)
    l[22] = 90.0; l[24] = 88.0; c[24] = 89.5          # prior low only 2 days earlier
    assert lv.orders_turtle_soup(o, h, l, c, np.full(n + 1, 2.0), N=20, R=2.0, H=5) == []
    l[22] = 95.0; l[5] = 90.0; c[24] = 90.5           # close back above the old low
    assert lv.orders_turtle_soup(o, h, l, c, np.full(n + 1, 2.0), N=20, R=2.0, H=5) == []


def test_nr7_bracket_orders():
    h = np.array([110, 110, 110, 110, 110, 110, 103.0]); l = np.array([100, 100, 100, 100, 100, 100, 101.0])
    o = c = np.full(7, 102.0)
    orders = lv.orders_nr(o, h, l, c, None, setup="NR7", stop="opp", exit="c1")
    assert len(orders) == 1 and orders[0]["t"] == 7 and orders[0]["end"] == 7
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[1][2:4] == (103.0, 101.0) and legs[-1][2:4] == (101.0, 103.0)
    orders = lv.orders_nr(o, h, l, c, None, setup="NR7", stop="mid", exit="t2")
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[1][3] == 102.0 and legs[1][4] == pytest.approx(105.0) and orders[0]["end"] == 9


def test_oops_uses_pre_price_and_gap_size():
    o = np.array([100.0, 100.0]); h = np.array([105.0, 105.0]); l = np.array([95.0, 95.0]); c = np.array([101.0, 101.0])
    pre = np.array([NAN, 94.0])
    at = np.array([NAN, 4.0, 4.0])
    orders = lv.orders_oops(o, h, l, c, at, pre, g=0.0, k=1.0, exit="fill")
    assert len(orders) == 1 and orders[0]["legs"] == [(1, "stop", 95.0, 91.0, 101.0)]
    assert lv.orders_oops(o, h, l, c, at, pre, g=0.25, k=1.0, exit="fill") == []


def test_pdhl_fade_orders():
    o = np.array([100.0]); h = np.array([105.0]); l = np.array([95.0]); c = np.array([101.0])
    at = np.array([NAN, 4.0])
    orders = lv.orders_pdhl(o, h, l, c, at, b=0.25, s=0.5, target="pc")
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[-1] == (-1, "limit", 106.0, 108.0, 101.0)
    assert legs[1] == (1, "limit", 94.0, 92.0, 101.0)
    orders = lv.orders_pdhl(o, h, l, c, at, b=0.0, s=0.5, target="1R")
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[1] == (1, "limit", 95.0, 93.0, 97.0)


def test_fvg_long_order():
    # a = day 0 (high 100), b = day 1, c = day 2 (low 102, close 104): gap 2 >= 0.1 x ATR
    o = np.array([99, 101, 103.0]); h = np.array([100, 103, 106.0]); l = np.array([98, 100.5, 102.0]); c = np.array([99.5, 102, 104.0])
    at = np.array([NAN, 5.0, 5.0, 5.0])
    orders = lv.orders_fvg(o, h, l, c, at)
    assert len(orders) == 1 and orders[0]["t"] == 3 and orders[0]["last_fill"] == 6 and orders[0]["end"] == 6
    side, kind, E, S, T = orders[0]["legs"][0]
    assert (side, kind, E) == (1, "limit", 102.0) and S == pytest.approx(99.5) and T == pytest.approx(102 + 3 * 2.5)


def test_run_daily_one_trade_at_a_time():
    o, h, l, c = bars([[98, 101, 97, 100.5], [100, 101, 99, 100], [100, 101, 99, 100], [100, 101, 99, 100]])
    orders = [{"t": 0, "legs": [(1, "stop", 100.0, 95.0, NAN)], "last_fill": 0, "end": 2},
              {"t": 1, "legs": [(1, "stop", 100.5, 95.0, NAN)], "last_fill": 1, "end": 1},
              {"t": 3, "legs": [(1, "stop", 100.5, 95.0, NAN)], "last_fill": 3, "end": 3}]
    tr = lv.run_daily(o, h, l, c, orders, cost=0.0)
    assert list(tr["entry_day"]) == [0, 3]


# ------------------------------------------------------------------ minute simulator
def mbars(rows):
    a = np.array(rows, float)
    return a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(), a[:, 3].copy()


def one(o, h, l, c, legs, place, last_fill, end, through=0.25):
    L = np.full((1, 2, 5), np.nan)
    for j, (side, kind, E, S, T) in enumerate(legs):
        L[0, j] = [side, 0 if kind == "stop" else 1, E, S, T]
    out = lv.sim_minutes(o, h, l, c, L, np.array([place]), np.array([last_fill]), np.array([end]), through)
    return out[0]


def test_minute_stop_entry_then_target_needs_a_tick_through():
    o, h, l, c = mbars([[99, 100, 98.5, 99.5], [99.5, 101, 99, 100.5], [100.5, 110.0, 100, 109], [109, 110.25, 108, 109]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, 110.0)], 0, 3, 3)
    # cols: filled, side, fill, fill_i, exit, exit_i, how(1 stop 2 target 3 time)
    assert r[0] == 1 and r[2] == 100.0 and r[3] == 0 and r[4] == 110.0 and r[5] == 3 and r[6] == 2
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, 110.0)], 0, 3, 3, through=0.0)   # touch-only variant
    assert r[5] == 2


def test_minute_stop_in_entry_minute_and_stop_before_target():
    o, h, l, c = mbars([[99, 100.5, 94, 96]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, 110.0)], 0, 0, 0)
    assert r[4] == 95.0 and r[6] == 1
    o, h, l, c = mbars([[99, 100.5, 98, 100], [100, 111, 94, 100]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, 110.0)], 0, 1, 1)
    assert r[4] == 95.0 and r[6] == 1


def test_minute_no_target_in_entry_minute_and_time_exit():
    o, h, l, c = mbars([[99, 111, 98, 105], [105, 106, 104, 105.5]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, 110.0)], 0, 1, 1)
    assert r[4] == 105.5 and r[6] == 3


def test_minute_gap_through_stop_fills_at_open():
    o, h, l, c = mbars([[99, 100.5, 98, 100], [93, 94, 92, 93]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, NAN)], 0, 1, 1)
    assert r[4] == 93.0


def test_minute_limit_needs_tick_through_and_short_side():
    o, h, l, c = mbars([[99, 100.0, 98, 99], [99, 100.25, 98, 98.5], [98.5, 99, 97, 97.5]])
    r = one(o, h, l, c, [(-1, "limit", 100.0, 102.0, NAN)], 0, 2, 2)
    assert r[0] == 1 and r[3] == 1 and r[2] == 100.0 and r[4] == 97.5


def test_minute_unfilled_order_expires():
    o, h, l, c = mbars([[99, 99.5, 98, 99], [99, 101, 98, 100]])
    r = one(o, h, l, c, [(1, "stop", 100.0, 95.0, NAN)], 0, 0, 1)
    assert r[0] == 0


def test_minute_oco_first_trigger_wins():
    o, h, l, c = mbars([[100, 100.5, 99.5, 100], [100, 101.5, 100, 101], [101, 101, 98, 98.5]])
    r = one(o, h, l, c, [(1, "stop", 101.0, 99.0, NAN), (-1, "stop", 99.0, 101.0, NAN)], 0, 2, 2)
    assert r[1] == 1 and r[4] == 99.0


def test_minute_one_trade_at_a_time():
    o, h, l, c = mbars([[99, 100.5, 98, 100], [100, 101, 99, 100], [100, 101, 99, 100.5]])
    L = np.full((2, 2, 5), np.nan)
    L[0, 0] = [1, 0, 100.0, 95.0, NAN]; L[1, 0] = [1, 0, 100.5, 95.0, NAN]
    out = lv.sim_minutes(o, h, l, c, L, np.array([0, 1]), np.array([0, 2]), np.array([2, 2]), 0.25)
    assert out[0, 0] == 1 and out[1, 0] == 0


# ------------------------------------------------------------------ "path" mode (addendum 2026-12-14)
def test_path_mode_low_before_entry_does_not_stop():
    # open near the low: path O -> L -> H -> C; the low (94) comes before the buy-stop at 100 fills
    o, h, l, c = bars([[96, 103, 94, 102]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0, mode="path")
    assert tr["exit"] == 102 and tr["how"] == "time"
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0)     # default stays conservative
    assert tr["exit"] == 95


def test_path_mode_high_first_then_low_stops():
    # open near the high: path O -> H -> L -> C; entry on the way up, then the low hits the stop
    o, h, l, c = bars([[99, 101, 94, 96]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, NAN), 0, 0, mode="path")
    assert tr["exit"] == 95 and tr["how"] == "stop"


def test_path_mode_stop_still_beats_target_after_entry():
    o, h, l, c = bars([[99, 111, 85, 96]])          # open nearer the high: O -> H -> L -> C
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "stop", 100.0, 95.0, 110.0), 0, 0, mode="path")
    assert tr["exit"] == 95


def test_path_mode_limit_entry_high_first_target_needs_close():
    # O -> H -> L -> C: high came before the dip that fills the limit; after the fill only L and C remain
    o, h, l, c = bars([[103, 106, 99, 104]])
    tr = lv.sim_leg_daily(o, h, l, c, 0, (1, "limit", 100.0, 95.0, 105.0), 0, 0, mode="path")
    assert tr["exit"] == 104 and tr["how"] == "time"


# ------------------------------------------------------------------ ideas 7 and 8
def test_pdhl_break_orders():
    o = np.array([100.0]); h = np.array([105.0]); l = np.array([95.0]); c = np.array([101.0])
    at = np.array([NAN, 4.0])
    orders = lv.orders_pdhl_break(o, h, l, c, at, b=0.1, s=0.5, exit="t2")
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[1] == (1, "stop", pytest.approx(105.4), pytest.approx(103.4), pytest.approx(109.4))
    assert legs[-1] == (-1, "stop", pytest.approx(94.6), pytest.approx(96.6), pytest.approx(90.6))
    assert orders[0]["t"] == 1 and orders[0]["end"] == 1
    orders = lv.orders_pdhl_break(o, h, l, c, at, b=0.0, s=0.5, exit="close")
    assert math.isnan(orders[0]["legs"][0][4])


def test_week_nr_orders_cover_the_next_week():
    # 4 weeks of 5 days; week 3 (days 15-19) is the narrowest -> orders live days 20-24 (week 4)
    wk = np.repeat(np.arange(5), 5)
    h = np.r_[np.full(15, 110.0), np.full(5, 104.0), np.full(5, 106.0)]
    l = np.r_[np.full(15, 90.0), np.full(5, 99.0), np.full(5, 98.0)]
    o = c = (h + l) / 2
    orders = lv.orders_week_nr(o, h, l, c, wk, setup="NR4w", stop="opp", exit="fri")
    assert len(orders) == 1
    od = orders[0]
    assert (od["t"], od["last_fill"], od["end"]) == (20, 24, 24)
    legs = {lg[0]: lg for lg in od["legs"]}
    assert legs[1][2:4] == (104.0, 99.0) and legs[-1][2:4] == (99.0, 104.0)


def test_week_nr_inside_week_and_t2():
    wk = np.repeat(np.arange(3), 2)
    h = np.array([110, 108, 105, 104, 120, 120.0]); l = np.array([90, 92, 96, 97, 80, 80.0])
    o = c = (h + l) / 2
    orders = lv.orders_week_nr(o, h, l, c, wk, setup="inside", stop="mid", exit="t2")
    assert len(orders) == 1 and orders[0]["t"] == 4 and orders[0]["end"] == 5
    legs = {lg[0]: lg for lg in orders[0]["legs"]}
    assert legs[1] == (1, "stop", 105.0, 100.5, pytest.approx(114.0))
