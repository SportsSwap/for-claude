"""Auditor's independent Supertrend Day Trade (scripts/research_bots/audit/supertrend_independent.py).

Small hand-made inputs; each test names the rule it pins down.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "audit"))
import supertrend_independent as st  # noqa: E402


# ------------------------------------------------------------------ indicators
def test_wilder_atr_constant_range_equals_range_and_is_nan_before_warmup():
    h = np.full(30, 101.0); l = np.full(30, 99.0); c = np.full(30, 100.0)
    a = st.wilder_atr(h, l, c, 10)
    assert np.isnan(a[:9]).all()
    assert np.allclose(a[9:], 2.0)


def test_wilder_atr_uses_previous_close_and_wilder_smoothing():
    # TRs 1, 2, 3 (closes at the middle); bar 3 gaps up: prev close 100, h 106 l 104 -> TR = 6
    h = np.array([100.5, 101, 101.5, 106.0]); l = np.array([99.5, 99, 98.5, 104.0]); c = np.array([100, 100, 100, 105.0])
    a = st.wilder_atr(h, l, c, 3)
    assert a[2] == pytest.approx(2.0)                      # seed = simple mean of first 3 TRs (1+2+3)/3
    assert a[3] == pytest.approx((2.0 * 2 + 6.0) / 3)       # Wilder: (prev*(n-1) + TR)/n


def test_ema_seeded_with_sma_then_recursive():
    x = np.array([1, 2, 3, 4, 5.0])
    e = st.ema(x, 3)
    assert np.isnan(e[:2]).all()
    assert e[2] == pytest.approx(2.0)
    assert e[3] == pytest.approx(0.5 * 4 + 0.5 * 2.0)
    assert e[4] == pytest.approx(0.5 * 5 + 0.5 * 3.0)


def test_supertrend_flips_up_after_downtrend_breaks_upper_band():
    # falls for 20 bars, then rips up: exactly one flip up, at a bar after the turn, none before
    c = np.r_[np.linspace(120, 100, 20), np.linspace(101, 130, 15)]
    h = c + 0.5; l = c - 0.5
    trend, flip = st.supertrend(h, l, c, 5, 3.0)
    ups = np.flatnonzero(flip == 1)
    assert len(ups) == 1 and ups[0] >= 20
    assert (trend[ups[0]:] == 1).all()
    assert (flip[:20] != 1).all()


def test_supertrend_band_ratchets_and_flip_down_on_close_below_lower_band():
    c = np.r_[np.linspace(100, 130, 20), np.linspace(129, 100, 15)]
    h = c + 0.5; l = c - 0.5
    trend, flip = st.supertrend(h, l, c, 5, 3.0)
    downs = np.flatnonzero(flip == -1)
    assert len(downs) == 1 and downs[0] >= 20
    assert trend[downs[0] - 1] == 1 and trend[downs[0]] == -1


# ------------------------------------------------------------------ session bars
def _minutes(local_day, start, end, tz, price_fn=lambda i: 100.0):
    idx = pd.date_range(f"{local_day} {start}", f"{local_day} {end}", freq="1min", tz=tz, inclusive="left")
    p = np.array([price_fn(i) for i in range(len(idx))], float)
    return pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + 1, "low": p - 1,
                         "close": p, "volume": 1.0})


def test_session_bars_15m_new_york_keeps_only_cash_session_and_aggregates_ohlc():
    m = _minutes("2024-03-12", "08:00", "17:00", "America/New_York", lambda i: 100.0 + i)
    b = st.session_bars(m, "America/New_York", "09:30", "16:00", 15)
    assert len(b) == 26
    first = b.iloc[0]
    # 09:30 is minute index 90 from 08:00
    assert first.start_min == 9 * 60 + 30
    assert first.open == 190 and first.close == 204 and first.high == 205 and first.low == 189
    assert b.iloc[-1].start_min == 15 * 60 + 45
    assert b.last_of_day.sum() == 1 and bool(b.iloc[-1].last_of_day)


def test_session_bars_follow_local_time_across_dst():
    # 9 March 2024 is a Saturday; US DST starts 10 March. Both days must start at 09:30 local.
    m = pd.concat([_minutes("2024-03-08", "09:00", "16:30", "America/New_York"),
                   _minutes("2024-03-11", "09:00", "16:30", "America/New_York")])
    b = st.session_bars(m, "America/New_York", "09:30", "16:00", 15)
    assert len(b) == 52
    assert (b.groupby("day").start_min.min() == 570).all()


# ------------------------------------------------------------------ simulator
def _bars(rows):
    """rows: (day, start_min, o, h, l, c, flip, ema, atr14); last bar of each day marked."""
    df = pd.DataFrame(rows, columns=["day", "start_min", "open", "high", "low", "close", "flip", "ema", "atr14"])
    df["last_of_day"] = df.day.ne(df.day.shift(-1))
    return df


def test_buy_at_flip_close_above_ema_then_exit_at_session_close():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 90, 5), (1, 585, 100, 104, 99, 103, 0, 90, 5),
               (1, 600, 103, 106, 102, 105, 0, 90, 5)])
    t = st.simulate(b, entry_last_start=825)
    assert len(t) == 1
    r = t.iloc[0]
    assert r.side == 1 and r.entry == 100 and r.exit == 105 and r.reason == "close" and r.stop == 95


def test_no_buy_when_close_not_above_ema():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 100, 5), (1, 585, 100, 104, 99, 103, 0, 100, 5)])
    assert len(st.simulate(b, entry_last_start=825)) == 0


def test_sell_short_on_flip_down_below_ema():
    b = _bars([(1, 570, 100, 101, 99, 100, -1, 110, 4), (1, 585, 100, 101, 97, 98, 0, 110, 4)])
    t = st.simulate(b, entry_last_start=825)
    assert t.iloc[0].side == -1 and t.iloc[0].stop == 104 and t.iloc[0].exit == 98


def test_stop_fills_at_stop_on_touch():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 90, 5), (1, 585, 100, 101, 95, 97, 0, 90, 5),
               (1, 600, 97, 99, 96, 98, 0, 90, 5)])
    r = st.simulate(b, entry_last_start=825).iloc[0]
    assert r.reason == "stop" and r.exit == 95


def test_stop_fills_at_open_when_price_gaps_through():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 90, 5), (1, 585, 93, 94, 90, 92, 0, 90, 5)])
    r = st.simulate(b, entry_last_start=825).iloc[0]
    assert r.reason == "stop" and r.exit == 93


def test_stop_not_checked_on_entry_bar():
    # entry bar's own low is below entry - ATR, but the trade starts at that bar's close
    b = _bars([(1, 570, 100, 101, 80, 100, 1, 90, 5), (1, 585, 100, 102, 99, 101, 0, 90, 5)])
    r = st.simulate(b, entry_last_start=825).iloc[0]
    assert r.reason == "close" and r.exit == 101


def test_opposite_flip_closes_and_reverses():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 99, 5), (1, 585, 100, 101, 97, 98, -1, 99, 5),
               (1, 600, 98, 98, 95, 96, 0, 99, 5)])
    t = st.simulate(b, entry_last_start=825)
    assert list(t.side) == [1, -1]
    assert t.iloc[0].exit == 98 and t.iloc[0].reason == "flip"
    assert t.iloc[1].entry == 98 and t.iloc[1].exit == 96


def test_opposite_flip_closes_even_when_ema_blocks_the_reverse():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 90, 5), (1, 585, 100, 101, 97, 98, -1, 90, 5),
               (1, 600, 98, 98, 95, 96, 0, 90, 5)])
    t = st.simulate(b, entry_last_start=825)
    assert len(t) == 1 and t.iloc[0].reason == "flip" and t.iloc[0].exit == 98


def test_no_new_trade_on_bar_starting_after_entry_window_but_flip_still_exits():
    b = _bars([(1, 810, 100, 101, 99, 100, 1, 90, 5),      # 13:30 entry allowed
               (1, 840, 100, 101, 97, 98, -1, 120, 5),     # 14:00 flip down below EMA: exit, no reverse
               (1, 855, 98, 99, 96, 97, 0, 120, 5)])
    t = st.simulate(b, entry_last_start=825)
    assert len(t) == 1 and t.iloc[0].reason == "flip"


def test_entry_allowed_on_bar_starting_exactly_at_window_end():
    b = _bars([(1, 825, 100, 101, 99, 100, 1, 90, 5), (1, 840, 100, 102, 99, 101, 0, 90, 5)])
    assert len(st.simulate(b, entry_last_start=825)) == 1


def test_never_holds_overnight():
    b = _bars([(1, 945, 100, 101, 99, 100, 0, 90, 5),
               (2, 570, 100, 101, 99, 100, 1, 90, 5), (2, 945, 100, 103, 99, 102, 0, 90, 5),
               (3, 570, 110, 111, 109, 110, 0, 90, 5)])
    t = st.simulate(b, entry_last_start=825)
    assert len(t) == 1 and t.iloc[0].day == 2 and t.iloc[0].exit == 102


def test_flip_on_last_bar_of_day_opens_nothing():
    b = _bars([(1, 570, 100, 101, 99, 100, 1, 90, 5),     # only bar of day 1 = its last bar
               (2, 570, 100, 101, 99, 100, 0, 90, 5)])
    assert len(st.simulate(b, entry_last_start=825)) == 0


# ------------------------------------------------------------------ results
def test_trade_pnl_pct_and_points_costs():
    t = pd.DataFrame({"day": [1, 1], "side": [1, -1], "entry": [100.0, 200.0], "exit": [101.0, 198.0]})
    out = st.add_pnl(t, cost_pct=0.005, cost_pts=1.12, usd_per_pt=2.0)
    assert out.pct.tolist() == pytest.approx([1.0 - 0.005, 1.0 - 0.005])
    assert out.usd.tolist() == pytest.approx([(1 - 1.12) * 2, (2 - 1.12) * 2])


def test_daily_series_counts_days_without_trades_as_zero():
    t = pd.DataFrame({"day": [2, 2, 4], "pct": [0.5, -0.2, 1.0]})
    d = st.daily(t, all_days=[1, 2, 3, 4], col="pct")
    assert d.tolist() == pytest.approx([0.0, 0.3, 0.0, 1.0])


def test_sharpe_daily_annualised():
    x = np.array([1.0, -1.0, 1.0, -1.0, 2.0])
    assert st.sharpe(x) == pytest.approx(x.mean() / x.std(ddof=1) * np.sqrt(252))


def test_entry_window_4h15_from_0930_allows_bars_starting_up_to_1345():
    assert st.last_entry_start("09:30", 255) == 13 * 60 + 45
    assert st.last_entry_start("09:00", 255) == 13 * 60 + 15


# ------------------------------------------------------------------ lab-convention variants (for explaining gaps)
def test_filtered_flips_keep_only_flips_on_the_right_side_of_the_ema():
    b = pd.DataFrame({"flip": [1, 1, -1, -1, 0], "close": [10, 10, 10, 10, 10.0], "ema": [9, 11, 11, 9, 9.0]})
    assert st.filtered_flips(b).tolist() == [1, 0, -1, 0, 0]


def test_full_days_drops_days_with_few_minutes_or_a_late_first_minute():
    full = _minutes("2024-03-12", "09:30", "16:00", "America/New_York")
    half = _minutes("2024-03-13", "09:30", "13:00", "America/New_York")        # 210 minutes
    late = _minutes("2024-03-14", "09:40", "16:00", "America/New_York")        # first minute 10 late
    days = st.full_days(pd.concat([full, half, late]), "America/New_York", "09:30", "16:00")
    assert days == {pd.Timestamp("2024-03-12").date().toordinal()}


def test_no_look_ahead_trades_before_a_cut_do_not_change_when_later_bars_are_removed():
    rng = np.random.default_rng(1)
    n_days, per = 60, 26
    c = 100 * np.exp(np.cumsum(rng.standard_normal(n_days * per) * 0.002))
    o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) * 1.001; l = np.minimum(o, c) * 0.999
    b = pd.DataFrame({"day": np.repeat(np.arange(n_days), per), "start_min": np.tile(570 + 15 * np.arange(per), n_days),
                      "open": o, "high": h, "low": l, "close": c})
    b["last_of_day"] = b.day.ne(b.day.shift(-1))
    full = st.simulate(st.add_indicators(b, ema_n=20), 825)
    cut = 40
    part = st.simulate(st.add_indicators(b[b.day < cut].reset_index(drop=True), ema_n=20), 825)
    assert len(full) > 10
    pd.testing.assert_frame_equal(full[full.day < cut].reset_index(drop=True), part)


def test_summary_rows_flattens_periods_years_and_all():
    blk = {"sharpe_pct": 1.0, "trades": 10, "trades_per_year": 50.0, "win": 0.4, "sum_pct": 3.0}
    rep = {"settings": {"market": "DAX"}, "periods": {"p1": {"base": blk, "stress": blk}},
           "years": {2020: {"base": blk, "stress": blk}}, "all": {"base": blk, "stress": blk}}
    rows = st.summary_rows(rep)
    assert [r["span"] for r in rows] == ["p1", "2020", "all"]
    assert rows[0] == {"market": "DAX", "span": "p1", "sharpe": 1.0, "sharpe_light": 1.0, "trades": 10,
                       "trades_per_year": 50.0, "win_pct": 40.0, "sum_pct": 3.0}


def test_data_status_counts_nonempty_files_and_first_day(tmp_path):
    d = tmp_path / "SYM"; d.mkdir()
    (d / "2013-01-01_BID.bi5").write_bytes(b"")
    (d / "2013-01-02_BID.bi5").write_bytes(b"x")
    (d / "2013-01-03_BID.bi5").write_bytes(b"y")
    s = st.data_status("SYM", cache=tmp_path)
    assert s == {"symbol": "SYM", "files": 3, "nonempty": 2, "first_nonempty": "2013-01-02", "last_file": "2013-01-03"}
