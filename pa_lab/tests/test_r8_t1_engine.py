"""Tests for R8-T1's OCO entry engine (limit below OR buy stop above, first fill wins) and the daily-close swing exit
helper (scripts/research_bots/round8/t1/r8t1_core.py): fills traded through / on touch / at gap opens, the ambiguous
bar rule (stop leg + its stop checked in that bar), targets, protective stops, time exits, data gaps, and the swing
rule (first close satisfying the rule, capped, stop first on daily bars)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t1"))
import r8t1_core as co  # noqa: E402

NAN = np.nan


def path(rows, gaps=()):
    a = np.array(rows, float)
    g = np.zeros(len(a), bool)
    g[list(gaps)] = True
    return {"po": a[:, 0].copy(), "ph": a[:, 1].copy(), "pl": a[:, 2].copy(), "pc": a[:, 3].copy(), "gap": g}


def oco(P, a=1, b=None, L=99.0, U=101.0, x=None, tL=100.0, tU=NAN, sU=NAN, touch=False, tick=0.25):
    n = len(P["po"])
    b = n - 2 if b is None else b
    x = n - 1 if x is None else x
    R = {k: np.array([v]) for k, v in dict(sig=0, a=a, b=b, L=L, U=U, x=x, tL=tL, tU=tU, sU=sU).items()}
    return co.oco_simulate(P, R, touch=touch, tick=tick)


BASE = (100, 100.5, 99.5, 100)


def test_limit_leg_fills_only_when_traded_through_and_exits_at_target():
    P = path([BASE, (100, 100.5, 99.0, 99.5), (99.5, 100.2, 98.9, 100.0), (100, 100.6, 99.8, 100.4), BASE])
    t = oco(P)
    # bar 1 low == 99.0 is only a touch: no fill; bar 2 trades through 99 -> fill at 99
    assert len(t) == 1 and t.leg.iloc[0] == "limit" and t.i_in.iloc[0] == 2 and t.px_in.iloc[0] == 99.0
    # target 100: bar 3 high 100.6 > 100 -> exit at 100 (bar 2 high 100.2 is in the fill bar: not checked)
    assert t.i_out.iloc[0] == 3 and t.px_out.iloc[0] == 100.0 and t.how.iloc[0] == "target"


def test_touch_variant_fills_on_the_line():
    P = path([BASE, (100, 100.5, 99.0, 99.5), (99.5, 99.9, 99.2, 99.6), BASE])
    t = oco(P, touch=True)
    assert t.i_in.iloc[0] == 1 and t.px_in.iloc[0] == 99.0


def test_stop_leg_fills_on_touch_and_cancels_limit():
    P = path([BASE, (100, 101.0, 99.8, 100.9), (100.9, 101.5, 98.0, 98.5), (98.5, 99, 98, 98.2)])
    t = oco(P)
    assert len(t) == 1 and t.leg.iloc[0] == "stop" and t.i_in.iloc[0] == 1 and t.px_in.iloc[0] == 101.0
    # no target, no stop -> time exit at the close of x
    assert t.i_out.iloc[0] == 3 and t.px_out.iloc[0] == 98.2 and t.how.iloc[0] == "time"


def test_gap_open_above_stop_fills_at_the_open():
    P = path([BASE, (102.0, 102.5, 101.8, 102.2), BASE])
    t = oco(P)
    assert t.leg.iloc[0] == "stop" and t.px_in.iloc[0] == 102.0 and t.i_in.iloc[0] == 1


def test_gap_open_below_limit_fills_at_the_better_open():
    P = path([BASE, (98.0, 98.5, 97.5, 98.2), BASE])
    t = oco(P)
    assert t.leg.iloc[0] == "limit" and t.px_in.iloc[0] == 98.0


def test_ambiguous_bar_takes_the_stop_leg_and_checks_its_stop_in_the_same_bar():
    P = path([BASE, (100, 101.5, 98.5, 100), BASE])
    t = oco(P, sU=99.5)
    assert t.leg.iloc[0] == "stop" and t.px_in.iloc[0] == 101.0
    assert t.how.iloc[0] == "stop" and t.i_out.iloc[0] == 1 and t.px_out.iloc[0] == 99.5
    assert co.oco_simulate.last_ambiguous == 1


def test_stop_leg_target_offset_and_protective_stop():
    # fill at 101, target 101 + 1.0 = 102 traded through on bar 3
    P = path([BASE, (100.5, 101.2, 100.4, 101.1), (101.1, 101.9, 100.8, 101.5), (101.5, 102.3, 101.4, 102.1), BASE])
    t = oco(P, tU=1.0, sU=99.5)
    assert t.how.iloc[0] == "target" and t.px_out.iloc[0] == 102.0 and t.i_out.iloc[0] == 3
    # stop at 99.5 hit on a touch
    P2 = path([BASE, (100.5, 101.2, 100.4, 101.1), (101.1, 101.2, 99.5, 99.8), BASE])
    t2 = oco(P2, tU=1.0, sU=99.5)
    assert t2.how.iloc[0] == "stop" and t2.px_out.iloc[0] == 99.5 and t2.i_out.iloc[0] == 2
    # gap through the stop fills at the open
    P3 = path([BASE, (100.5, 101.2, 100.4, 101.1), (99.0, 99.2, 98.8, 99.0), BASE])
    t3 = oco(P3, tU=1.0, sU=99.5)
    assert t3.px_out.iloc[0] == 99.0


def test_window_end_and_data_gap_cancel():
    P = path([BASE, BASE, (100, 100.2, 98.0, 98.5), BASE])
    assert len(oco(P, b=1)) == 0                       # fill bar 2 is after the window
    P2 = path([BASE, BASE, (100, 100.2, 98.0, 98.5), BASE], gaps=[2])
    assert len(oco(P2, b=2)) == 0                      # gap before bar 2 cancels the order


def test_gap_while_in_trade_exits_at_last_close_before_it():
    P = path([BASE, (100, 100.2, 98.0, 98.5), (98.5, 99, 98.2, 98.8), (99, 99.5, 98.9, 99.2), BASE], gaps=[3])
    t = oco(P, tL=200.0)
    assert t.how.iloc[0] == "gap" and t.i_out.iloc[0] == 2 and t.px_out.iloc[0] == 98.8


def test_slip_sides_counts_stop_entries_and_market_or_stop_exits():
    P = path([BASE, (100, 101.0, 99.8, 100.9), (100.9, 101.5, 100.5, 101.2), BASE])
    t = oco(P)
    assert co.oco_slip_sides(t).tolist() == [2.0]      # stop entry + time exit
    P2 = path([BASE, (100, 100.2, 98.0, 98.5), (98.5, 100.6, 98.4, 100.4), BASE])
    t2 = oco(P2)
    assert co.oco_slip_sides(t2).tolist() == [0.0]     # limit entry + target exit


def test_swing_exit_first_close_meeting_the_rule_capped():
    ok = np.array([False, False, True, False, True, False, False])
    assert co.swing_exit(ok, 0, 10) == 2
    assert co.swing_exit(np.zeros(7, bool), 0, 3) == 3
    assert co.swing_exit(np.zeros(4, bool), 1, 10) == 3          # end of data


def test_daily_swing_sim_stop_first_and_rule_exit():
    o = np.array([100, 100, 97, 99, 101.0]); h = o + 1; l = o - 1; c = o.copy()
    ok = np.array([False, False, False, False, True])
    tr = co.daily_swing(o, h, l, c, sig=np.array([True, False, False, False, False]), ok=ok, cap=10,
                        stop=np.array([2.5, NAN, NAN, NAN, NAN]))
    # stop 97.5: day 2 opens at 97 below it -> exit at the open 97
    assert tr == [(0, 2, 100.0, 97.0, "stop")]
    tr2 = co.daily_swing(o, h, l, c, sig=np.array([True, False, False, False, False]), ok=ok, cap=10,
                         stop=np.full(5, NAN))
    assert tr2 == [(0, 4, 100.0, 101.0, "rule")]
