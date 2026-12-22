"""Tests for the R7-T4 swing simulator (results/research_bots/round7/t4/COMMON_RULES.md)."""
import sys
from pathlib import Path

import numpy as np
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round7" / "t4"))
import r7t4_sim as S  # noqa: E402

NAN = np.nan


def daily_path(o, h, l):
    n = len(o)
    return {"po": np.asarray(o, float), "ph": np.asarray(h, float), "pl": np.asarray(l, float),
            "seg": np.arange(n + 1), "oidx": np.arange(n)}


def base(n):
    z = np.zeros(n)
    f = np.full(n, NAN)
    return dict(setup=np.zeros(n, np.int8), etype=np.zeros(n, np.int8), el=f.copy(), es=f.copy(),
                valid=np.ones(n, np.int64), sl=f.copy(), ss=f.copy(), tl=f.copy(), ts=f.copy(), xl=f.copy(),
                xs=f.copy(), ul=f.copy(), us=f.copy(), exl=np.zeros(n, bool), exs=np.zeros(n, bool),
                force=np.zeros(n, bool), units=z + 1.0)


def run(c, P, a, H=10, **kw):
    return S.simulate(np.asarray(c, float), P, H=H, **a, **kw)


def test_close_entry_exits_at_first_close_above_level():
    c = [100, 99, 98, 101, 103]
    P = daily_path(c, np.array(c) + 0.5, np.array(c) - 0.5)
    a = base(5); a["setup"][1] = 1; a["ul"][1] = 100.0
    tr = run(c, P, a)
    assert len(tr) == 1
    t = tr.iloc[0]
    assert (t.i_in, t.i_out, t.px_in, t.px_out, t.how) == (1, 3, 99.0, 101.0, "exit")
    assert t.pts == pytest.approx(2.0)


def test_stop_fills_on_touch_and_at_open_when_gapped():
    c = [100, 100, 100]
    # day 1: low touches the stop 98 exactly -> filled at 98
    P = daily_path([100, 100, 100], [101, 101, 101], [99.5, 98.0, 99])
    a = base(3); a["setup"][0] = 1; a["sl"][0] = 98.0
    t = run(c, P, a).iloc[0]
    assert (t.how, t.px_out, t.i_out) == ("stop", 98.0, 1)
    # gap below the stop: filled at the open 96
    P = daily_path([100, 96, 100], [101, 97, 101], [99.5, 95, 99])
    t = run(c, P, a).iloc[0]
    assert (t.how, t.px_out) == ("stop", 96.0)


def test_target_needs_trade_through_touch_variant_fills_on_touch():
    c = [100, 101, 101]
    P = daily_path([100, 100.5, 101], [100.5, 102.0, 101.5], [99.5, 100, 100.5])
    a = base(3); a["setup"][0] = 1; a["tl"][0] = 102.0
    tr = run(c, P, a, H=2)
    assert tr.iloc[0].how == "time"
    tr = run(c, P, a, H=2, touch=True)
    assert (tr.iloc[0].how, tr.iloc[0].px_out) == ("target", 102.0)


def test_same_bar_stop_and_target_is_stop_first():
    c = [100, 100]
    P = daily_path([100, 100], [100.5, 105], [99.5, 95])
    a = base(2); a["setup"][0] = 1; a["sl"][0] = 97.0; a["tl"][0] = 103.0
    t = run(c, P, a).iloc[0]
    assert t.how == "stop" and t.px_out == 97.0


def test_short_side_mirrors():
    c = [100, 101, 98, 97]
    P = daily_path(c, np.array(c) + 0.5, np.array(c) - 0.5)
    a = base(4); a["setup"][0] = -1; a["ss"][0] = 105.0; a["exs"][2] = True
    t = run(c, P, a).iloc[0]
    assert (t.side, t.i_out, t.px_out) == (-1, 2, 98.0)
    assert t.pts == pytest.approx(2.0)


def test_stop_entry_fills_at_level_or_worse_open_and_checks_stop_in_fill_bar():
    c = [100, 100, 100, 100]
    P = daily_path([100, 100, 103, 100], [100.5, 102.5, 104, 100.5], [99.5, 99.8, 102.8, 99.5])
    a = base(4); a["setup"][0] = 1; a["etype"][0] = 1; a["el"][0] = 102.0; a["valid"][0] = 2
    a["sl"][0] = 99.0; a["force"][3] = True
    t = run(c, P, a).iloc[0]
    assert (t.i_in, t.px_in, t.how, t.i_out) == (1, 102.0, "force", 3)
    # fill bar also reaches the stop -> stopped in that bar (conservative)
    P2 = daily_path([100, 100, 100, 100], [100.5, 102.5, 101, 100.5], [99.5, 98.5, 99.5, 99.5])
    t = run(c, P2, a).iloc[0]
    assert (t.how, t.i_out, t.px_out) == ("stop", 1, 99.0)
    # without the fill-bar check (gate 3-piece path) it survives the bar
    t = run(c, P2, a, fillbar_check=False).iloc[0]
    assert t.how != "stop" or t.i_out > 1
    # gap above the level: filled at the open 103 on day 2
    a2 = {k: (v.copy() if hasattr(v, "copy") else v) for k, v in a.items()}
    P3 = daily_path([100, 100, 103, 100], [100.5, 101, 104, 100.5], [99.5, 99.8, 102.8, 99.5])
    t = run(c, P3, a2).iloc[0]
    assert (t.i_in, t.px_in) == (2, 103.0)


def test_unfilled_stop_order_expires_after_valid_sessions():
    c = [100] * 5
    P = daily_path(c, [100.5, 101, 101, 103, 101], [99.5] * 5)
    a = base(5); a["setup"][0] = 1; a["etype"][0] = 1; a["el"][0] = 102.0; a["valid"][0] = 2; a["sl"][0] = 95
    assert len(run(c, P, a)) == 0


def test_both_sides_oco_takes_first_level_reached():
    c = [100, 100, 100]
    P = daily_path([100, 100, 100], [100.5, 100.5, 100.5], [99.5, 97.5, 99.5])
    a = base(3); a["setup"][0] = 2; a["etype"][0] = 1; a["el"][0] = 102.0; a["es"][0] = 98.0
    a["valid"][0] = 2; a["sl"][0] = 96.0; a["ss"][0] = 104.0; a["force"][2] = True
    tr = run(c, P, a)
    assert len(tr) == 1 and tr.iloc[0].side == -1 and tr.iloc[0].px_in == 98.0


def test_time_cap_and_force_exit_and_no_entry_on_force_day():
    c = [100, 101, 102, 103, 104]
    P = daily_path(c, np.array(c) + 0.5, np.array(c) - 0.5)
    a = base(5); a["setup"][0] = 1
    t = run(c, P, a, H=2).iloc[0]
    assert (t.how, t.i_out) == ("time", 2)
    a["force"][1] = True
    t = run(c, P, a, H=5).iloc[0]
    assert t.i_out == 1
    b = base(5); b["setup"][1] = 1; b["force"][1] = True
    assert len(run(c, P, b)) == 0


def test_no_new_trade_at_close_of_a_stop_out_day_but_allowed_after_close_exit():
    c = [100, 99, 100, 100]
    P = daily_path([100, 100, 100, 100], [100.5] * 4, [99.5, 97, 99.5, 99.5])
    a = base(4); a["setup"][0] = 1; a["setup"][1] = 1; a["sl"][0] = 98.0; a["sl"][1] = 90
    tr = run(c, P, a, H=1)
    assert len(tr) == 1
    b = base(4); b["setup"][0] = 1; b["setup"][1] = 1
    tr = run(c, P, b, H=1)
    assert list(tr.i_in) == [0, 1]


def test_market_side_count_for_bad_fills():
    c = [100, 100, 100]
    P = daily_path([100, 100, 100], [100.5, 103, 100.5], [99.5, 99.5, 99.5])
    a = base(3); a["setup"][0] = 1; a["tl"][0] = 102.0
    t = run(c, P, a).iloc[0]
    assert t.how == "target" and t.nmkt == 1
    a["tl"][0] = NAN
    t = run(c, P, a, H=1).iloc[0]
    assert t.nmkt == 2


def test_three_piece_gate_path():
    o, h, l, c = np.array([100.0]), np.array([103.0]), np.array([99.0]), np.array([102.0])
    P = S.gate_path(o, h, l, c)
    assert list(P["seg"]) == [0, 3]
    assert list(P["po"]) == [100, 99, 103]
    assert list(P["pl"]) == [99, 99, 102] and list(P["ph"]) == [100, 103, 103]


def test_random_walk_has_no_edge():
    rng = np.random.default_rng(3)
    d, P = S.random_walk_path(3000, seed=5)
    n = len(d)
    c = d.close.to_numpy()
    a = base(n)
    sig = rng.random(n) < 0.1
    a["setup"][sig] = 1
    a["sl"] = c - 15.0; a["tl"] = c + 15.0
    tr = run(c, P, a, H=5)
    assert len(tr) > 200
    se = tr.pts.std() / np.sqrt(len(tr))
    assert abs(tr.pts.mean()) < 3 * se
