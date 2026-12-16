"""Tests for R4-E's daily simulator and indicators (scripts/research_bots/round4/etf/r4e_core.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round4" / "etf"))
import r4e_core as rc  # noqa: E402


def B(o, h, l, c):
    return rc.Bars(np.array(o, float), np.array(h, float), np.array(l, float), np.array(c, float))


# ------------------------------------------------------------------ indicators
def test_sma_and_rsi_basic():
    c = np.arange(1.0, 11.0)
    s = rc.sma(c, 5)
    assert np.isnan(s[3]) and s[4] == 3.0 and s[9] == 8.0
    r = rc.rsi(c, 2)
    assert np.isnan(r[1]) and r[2] == 100.0
    r2 = rc.rsi(np.array([10, 9, 8, 7, 6.0]), 2)
    assert r2[4] == 0.0


def test_mfi_two_day():
    h = np.array([11, 12, 13, 12.0]); l = np.array([9, 10, 11, 10.0]); c = np.array([10, 11, 12, 11.0])
    v = np.array([100, 100, 100, 100.0])
    m = rc.mfi(h, l, c, v, 2)
    assert np.isnan(m[1])
    assert m[2] == 100.0                       # two up days
    tp = (h + l + c) / 3
    pos = tp[2] * 100; neg = tp[3] * 100
    assert m[3] == pytest.approx(100 * pos / (pos + neg))


def test_macd_long_flags():
    c = np.r_[np.full(300, 100.0), np.linspace(100, 200, 100)]
    on = rc.macd_long(c, 12, 144, 9)
    assert on[-1] and not on[250]


# ------------------------------------------------------------------ simulator
def test_entry_at_close_exit_at_close():
    b = B([10, 10, 10, 10], [11, 11, 11, 13], [9, 9, 9, 9], [10, 10, 11, 12])
    e = np.array([0, 1, 0, 0], bool); x = np.array([0, 0, 0, 1], bool)
    t = rc.simulate(b, e, x)
    assert len(t) == 1 and t.i_in[0] == 1 and t.px_in[0] == 10 and t.i_out[0] == 3 and t.px_out[0] == 12


def test_next_open_entry_and_same_day_exit():
    b = B([10, 9, 10, 10], [11, 11, 11, 13], [9, 8, 9, 9], [10, 10, 11, 12])
    e = np.array([1, 0, 0, 0], bool); x = np.array([0, 1, 0, 0], bool)
    t = rc.simulate(b, e, x, mode="open")
    assert t.i_in[0] == 1 and t.px_in[0] == 9 and t.i_out[0] == 1 and t.px_out[0] == 10


def test_no_entry_on_exit_day_signal():
    b = B([10] * 5, [11] * 5, [9] * 5, [10] * 5)
    e = np.array([1, 0, 1, 1, 0], bool); x = np.array([0, 0, 1, 0, 1], bool)
    t = rc.simulate(b, e, x)
    assert list(t.i_in) == [0, 3] and list(t.i_out) == [2, 4]


def test_stop_touch_and_gap():
    atr = np.full(4, 1.0)
    b = B([10, 10, 9.5, 10], [11, 11, 10, 11], [9, 9, 7.9, 9], [10, 10, 9, 10])
    e = np.array([1, 0, 0, 0], bool); x = np.zeros(4, bool)
    t = rc.simulate(b, e, x, stop_k=2, atr=atr)
    assert t.i_out[0] == 2 and t.px_out[0] == 8.0 and t.how[0] == "stop"
    b2 = B([10, 10, 7.5, 10], [11, 11, 8, 11], [9, 9, 7, 9], [10, 10, 7.8, 10])
    t2 = rc.simulate(b2, e, x, stop_k=2, atr=atr)
    assert t2.px_out[0] == 7.5


def test_target_needs_trade_through_unless_touch():
    atr = np.full(4, 1.0)
    b = B([10, 10, 10, 10], [11, 14, 11, 11], [9, 9.5, 9.5, 9.5], [10, 10, 10, 10])
    e = np.array([1, 0, 0, 0], bool); x = np.zeros(4, bool)
    t = rc.simulate(b, e, x, stop_k=2, tgt_R=2, atr=atr)            # target 14, high exactly 14
    assert len(t) == 1 and t.how[0] == "open"                       # never filled, still open at the end
    t2 = rc.simulate(b, e, x, stop_k=2, tgt_R=2, atr=atr, touch=True)
    assert t2.how[0] == "target" and t2.px_out[0] == 14


def test_stop_first_when_both_inside_bar():
    atr = np.full(3, 1.0)
    b = B([10, 10, 10], [11, 15, 11], [9, 7, 9], [10, 10, 10])
    t = rc.simulate(b, np.array([1, 0, 0], bool), np.zeros(3, bool), stop_k=2, tgt_R=2, atr=atr)
    assert t.how[0] == "stop" and t.px_out[0] == 8


def test_max_hold():
    b = B([10] * 6, [11] * 6, [9] * 6, [10] * 6)
    t = rc.simulate(b, np.array([1, 0, 0, 0, 0, 0], bool), np.zeros(6, bool), max_hold=3)
    assert t.i_out[0] == 3 and t.how[0] == "time"


def test_span_bars_used_after_entry_day():
    atr = np.full(3, 1.0)
    b = B([10, 10, 10], [11, 11, 11], [9, 9, 9], [10, 10, 10])
    b.ls = np.array([9, 9, 7.0]); b.os = np.array([10, 10, 10.0]); b.hs = b.h.copy()
    t = rc.simulate(b, np.array([1, 0, 0], bool), np.zeros(3, bool), stop_k=2, atr=atr)
    assert t.how[0] == "stop" and t.px_out[0] == 8


def test_daily_returns_and_costs():
    b = B([10, 10, 10, 10], [13, 13, 13, 13], [9, 9, 9, 9], [10, 10, 11, 12])
    t = rc.simulate(b, np.array([0, 1, 0, 0], bool), np.array([0, 0, 0, 1], bool))
    r = rc.daily_returns(b, t, cost=0.0)
    assert np.allclose(r, [0, 0, 0.1, 12 / 11 - 1])
    r2 = rc.daily_returns(b, t, cost=0.001)
    assert np.allclose(r2, [0, -0.001, 0.1, 12 / 11 - 1 - 0.001])
    pts = rc.daily_points(b, t, pts_cost=1.0)
    assert np.allclose(pts, [0, 0, 1, 0])


def test_metrics_cagr_and_drop():
    dates = pd.bdate_range("2020-01-01", periods=253)
    r = np.r_[0.0, np.full(252, 0.0)]; r[10] = 0.1; r[20] = -0.5
    m = rc.metrics(dates.values, r)
    assert m["worst_drop"] == pytest.approx(0.5)
    assert m["cagr"] == pytest.approx((1.1 * 0.5) ** (365.25 / (dates[-1] - dates[0]).days) - 1)


def test_random_walk_has_no_edge():
    """The simulator must not create an edge on driftless random data (CLAUDE.md 7d)."""
    sh = []
    for seed in range(30):
        b, d = rc.random_walk(2500, seed)
        r2 = rc.rsi(b.c, 2); s5 = rc.sma(b.c, 5)
        t = rc.simulate(b, (r2 < 10) & (b.c < s5), b.c > s5, mode="open")
        sh.append(rc.metrics(d, rc.daily_returns(b, t, 0.0))["sharpe"])
    assert abs(np.mean(sh)) < 0.15
