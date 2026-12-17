"""R5-C (round 5 crypto: Donchian ensemble, BTC SMA filter, Turtles) - core rules and accounting."""
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round5" / "crypto"))
import r5c_lib as L  # noqa: E402


# ------------------------------------------------------------------ data
def _zip(rows):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", "\n".join(",".join(str(v) for v in r) for r in rows))
    return buf.getvalue()


def test_read_daily_zip_ms_and_us_and_quote_volume():
    ms = 1577836800000  # 2020-01-01
    rows = [[ms, 1, 2, 0.5, 1.5, 10, ms + 1, 15.0, 3, 0, 0, 0],
            [(ms + 86400000) * 1000, 1.5, 2.5, 1, 2, 11, 0, 22.0, 3, 0, 0, 0]]
    d = L.read_daily_zip(_zip(rows))
    assert list(d.date) == [pd.Timestamp("2020-01-01"), pd.Timestamp("2020-01-02")]
    assert list(d.qv) == [15.0, 22.0]
    assert d.c.iloc[1] == 2


def test_excluded_symbols():
    for s in ("USDCUSDT", "FDUSDUSDT", "WBTCUSDT", "BTCUPUSDT", "ETHDOWNUSDT", "EURUSDT", "PAXGUSDT", "BNBBULLUSDT",
              "TUSDUSDT", "USD1USDT"):
        assert L.excluded(s), s
    for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "SUPERUSDT", "JUPUSDT"):
        assert not L.excluded(s), s


def test_cut_at_end_2025():
    d = pd.DataFrame({"date": pd.to_datetime(["2025-12-31", "2026-01-01"]), "c": [1.0, 2.0]})
    assert len(L.cut(d)) == 1


# ------------------------------------------------------------------ Donchian sub-model (paper rules)
def test_donchian_entry_on_new_close_high_and_midpoint_trailing_stop():
    c = np.array([10, 9, 8, 9, 11, 12, 11.6, 11.4, 9.0, 9.5])
    pos = L.donchian_pos(c, 3)
    # day 4: close 11 = max(9, 9, 11) -> enter. stop = mid(9..11)=10. day5 12 new high, mid (9,11,12)->(9+12)/2=10.5
    # day 6: 11.6 > stop 10.5 (set from day 5); mid(11,12,11.6)=11.5 -> stop 11.5 for day 7; day 7 11.4 <= 11.5 -> exit
    assert list(pos[:4]) == [0, 0, 0, 1] or list(pos[:4]) == [0, 0, 0, 0]
    assert pos[4] == 1 and pos[5] == 1 and pos[6] == 1 and pos[7] == 0


def test_donchian_stop_never_lowered():
    c = np.array([1, 2, 3, 4, 3.6, 3.4, 3.2])
    pos = L.donchian_pos(c, 3)
    # entry day 2 (3 = max), stop mid(1,3)=2 ; day 3 mid(2,4)=3 -> stop 3 ; day4 3.6 ok, mid (3,4)=3.5 ; day5 3.4 <=3.5 exit
    assert list(pos) == [0, 0, 1, 1, 1, 0, 0]


def test_donchian_lower_band_exit_variant():
    c = np.array([1, 2, 3, 4, 3.6, 3.4, 3.2])
    pos = L.donchian_pos(c, 3, exit_mode="low")
    # trailing stop = n-day low (never lowered): day2 low 1, day3 2, day4 3 ; day5 3.4 > 3 ; day5 low(3.6..3.4)=3.4;
    # day6 3.2 <= 3.4 -> exit
    assert list(pos) == [0, 0, 1, 1, 1, 1, 0]


def test_combo_weight_uses_vol_target_cap_and_average():
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(rng.normal(0.002, 0.01, 600)))
    w, sig = L.combo_weights(c, lookbacks=(5, 10), target=0.25, cap=2.0)
    vol = pd.Series(c).pct_change().rolling(90).std().to_numpy() * np.sqrt(365)
    p5, p10 = L.donchian_pos(c, 5), L.donchian_pos(c, 10)
    exp = (np.minimum(0.25 / vol, 2.0) * p5 + np.minimum(0.25 / vol, 2.0) * p10) / 2
    ok = ~np.isnan(vol)
    assert np.allclose(w[ok], exp[ok])
    assert np.all(w[~ok] == 0)


# ------------------------------------------------------------------ portfolio engine
def test_engine_single_coin_full_weight_matches_buy_and_hold_with_costs():
    c = np.array([[100.0], [110.0], [99.0], [120.0]])
    W = np.ones_like(c)
    sel = np.ones_like(c, dtype=bool)
    res = L.portfolio(c, W, sel, month_end=np.zeros(4, bool), B=1, cost=0.001)
    # buy at close day0 (cost 0.1%), then hold
    eq = np.cumprod(1 + res["ret"])
    assert res["ret"][0] == pytest.approx(-0.001)
    assert eq[-1] == pytest.approx((1 - 0.001) * 1.2, rel=1e-4)


def test_engine_threshold_skips_small_vol_rebalances_but_not_signal_changes():
    c = np.full((5, 1), 100.0)
    W = np.array([[0.5], [0.6], [0.75], [0.0], [0.5]])
    sig = np.array([[True], [False], [False], [True], [True]])
    res = L.portfolio(c, W, np.ones_like(c, bool), np.zeros(5, bool), B=1, cost=0.0, thresh=0.2, sig_change=sig)
    assert list(np.round(res["weight"][:, 0], 3)) == [0.5, 0.5, 0.75, 0.0, 0.5]


def test_engine_month_end_equal_sleeves_and_cash_for_empty_slots():
    c = np.array([[100.0, 50.0], [200.0, 50.0], [200.0, 50.0]])
    W = np.ones_like(c)
    sel = np.array([[True, False], [True, True], [True, True]])
    me = np.array([True, True, False])
    res = L.portfolio(c, W, sel, me, B=2, cost=0.0)
    # day0: only coin0 selected, sleeve 1/2 -> account +50% on day1 ; day1 month end: both get 1/2
    assert res["ret"][1] == pytest.approx(0.5)
    assert res["hold"][1, 0] == pytest.approx(res["hold"][1, 1])


def test_engine_funding_charged_on_held_notional():
    c = np.full((3, 1), 100.0)
    F = np.full((3, 1), 0.001)
    res = L.portfolio(c, np.ones_like(c), np.ones_like(c, bool), np.zeros(3, bool), B=1, cost=0.0, funding=F)
    assert res["ret"][1] == pytest.approx(-0.001)


def test_engine_missing_price_forces_exit_at_last_close():
    c = np.array([[100.0], [110.0], [np.nan], [np.nan]])
    res = L.portfolio(c, np.ones_like(c), np.ones_like(c, bool), np.zeros(4, bool), B=1, cost=0.001)
    assert res["hold"][2, 0] == 0
    assert np.all(np.isfinite(res["ret"]))


# ------------------------------------------------------------------ SMA filter
def test_sma_signal_close_above():
    c = np.array([1, 2, 3, 2.0, 1.0, 3.0])
    w = L.sma_weights(c, 3)
    # sma3: nan nan 2 2.333 2 2 -> above: day2 3>2 yes ; day3 2<2.33 no ; day4 no ; day5 3>2 yes
    assert list(w) == [0, 0, 1, 0, 0, 1]


def test_sma_stop_touch_and_wait_for_fresh_cross():
    o = np.array([10, 10, 10, 10, 10, 10, 10.0])
    c = np.array([10, 10, 11, 11, 11, 11, 11.0])
    l = np.array([9.9, 9.9, 10.9, 9.5, 10.9, 10.9, 10.9])
    h = c + 0.1
    ret, held, trades = L.sma_stop_sim(o, h, l, c, sma_len=2, stop=0.10)
    # entry day2 close 11, stop 9.9 ; day3 low 9.5 -> stopped at 9.9 ; no re-entry while close stays above SMA
    assert held[2] == 1 and held[3] == 0 and held[4] == 0 and held[6] == 0
    assert ret[3] == pytest.approx(9.9 / 11 - 1)
    assert len(trades) == 1


# ------------------------------------------------------------------ Turtle
def test_wilder_n():
    h = np.array([2.0] * 25); l = np.array([1.0] * 25); c = np.array([1.5] * 25)
    n = L.wilder_n(h, l, c, 20)
    assert np.isnan(n[18]) and n[19] == pytest.approx(1.0) and n[24] == pytest.approx(1.0)


def test_turtle_entry_at_breakout_level_and_stop_2n():
    # flat 30 days in [99, 101], then a breakout day high 103 (level 101), then crash through stop
    k = 30
    o = np.r_[np.full(k, 100.0), 100.5, 102.0, 95.0]
    h = np.r_[np.full(k, 101.0), 103.0, 102.5, 95.5]
    l = np.r_[np.full(k, 99.0), 100.0, 101.5, 94.0]
    c = np.r_[np.full(k, 100.0), 102.5, 102.0, 95.0]
    res = L.turtle_sim(o, h, l, c, entry=20, exit=10, stop_n=2.0, units_max=1, skip_rule=False, cost=0.0, cap=None)
    t = res["trades"]
    assert len(t) == 1
    assert t[0]["entry"] == pytest.approx(101.0)
    # N = 2 (TR = 2 every day) -> stop 101 - 4 = 97 ; day k+2 opens 95 below the stop -> fills at the open 95
    assert t[0]["exit"] == pytest.approx(95.0)


def test_turtle_unit_size_is_one_percent_per_n():
    k = 30
    o = np.r_[np.full(k, 100.0), 100.5, 102.0]
    h = np.r_[np.full(k, 101.0), 103.0, 102.5]
    l = np.r_[np.full(k, 99.0), 100.0, 101.5]
    c = np.r_[np.full(k, 100.0), 102.5, 102.0]
    res = L.turtle_sim(o, h, l, c, entry=20, exit=10, stop_n=2.0, units_max=1, skip_rule=False, cost=0.0, cap=None)
    # N=2 -> unit = 1% equity / 2 = 0.005 x equity coins ; P&L day k = 0.005*(102.5-101)=0.0075 of equity
    assert res["ret"][k] == pytest.approx(0.005 * 1.5)


def test_turtle_skip_rule_skips_after_winner():
    rng = np.random.default_rng(3)
    c = 100 * np.exp(np.cumsum(rng.normal(0.003, 0.02, 800)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) * 1.01; l = np.minimum(o, c) * 0.99
    a = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, skip_rule=False, cost=0.0, cap=1.0)
    b = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, skip_rule=True, cost=0.0, cap=1.0)
    assert len(b["trades"]) < len(a["trades"])


def test_turtle_cap_limits_exposure():
    rng = np.random.default_rng(4)
    c = 100 * np.exp(np.cumsum(rng.normal(0.002, 0.005, 500)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) * 1.002; l = np.minimum(o, c) * 0.998
    r = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, False, 0.0, cap=1.0)
    assert np.nanmax(r["expo"]) <= 1.0 + 1e-9


# ------------------------------------------------------------------ stats / luck
def test_stats_sharpe_365():
    r = np.array([0.01, -0.005, 0.02, 0.0])
    assert L.sharpe(r) == pytest.approx(r.mean() / r.std(ddof=1) * np.sqrt(365))


def test_day_shift_placebo_zero_shift_reproduces_real():
    rng = np.random.default_rng(1)
    r = rng.normal(0, 0.02, (300, 2))
    w = (rng.random((300, 2)) > 0.5).astype(float)
    real = L.shifted_returns(w, r, 0, cost=0.001)
    exp = (w[:-1] * r[1:]).sum(1) - 0.001 * np.abs(np.diff(w, axis=0)).sum(1)
    assert np.allclose(real[1:], exp)


def test_block_bootstrap_shape_and_mean():
    r = np.random.default_rng(2).normal(0.001, 0.01, 1000)
    s = L.block_bootstrap_sharpe(r, n=200, block=20, seed=0)
    assert s.shape == (200,)
    assert abs(np.median(s) - L.sharpe(r)) < 1.0


def test_turtle_short_side_mirrors_long():
    rng = np.random.default_rng(5)
    c = 100 * np.exp(np.cumsum(rng.normal(0.0, 0.02, 600)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) * 1.01; l = np.minimum(o, c) * 0.99
    # a short on prices p behaves like a long on 1e4/p only approximately, so check sign logic directly:
    s = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 1, False, 0.0, cap=None, side=-1)
    for tr in s["trades"]:
        assert np.sign(tr["ret"]) == np.sign(tr["entry"] - tr["exit"]) or tr["ret"] == 0
        assert tr["entry"] > 0 and tr["exit"] > 0
    # short P&L on a falling market is positive
    cd = 100 * np.exp(np.cumsum(np.full(300, -0.01)))
    od = np.r_[cd[0], cd[:-1]]
    r = L.turtle_sim(od, od * 1.001, cd * 0.999, cd, 20, 10, 2.0, 1, False, 0.0, cap=None, side=-1)
    assert np.prod(1 + r["ret"]) > 1.0


def test_turtle_subbars_resolve_intraday_order():
    # 30 flat days (N=2, 20-day high 101, 10-day low 99), then a day whose hours go DOWN to 96 first, then UP to 103.
    k = 30
    o = np.r_[np.full(k, 100.0), 100.0]; h = np.r_[np.full(k, 101.0), 103.0]
    l = np.r_[np.full(k, 99.0), 96.0]; c = np.r_[np.full(k, 100.0), 102.5]
    daily = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 1, False, 0.0, cap=None)
    assert len(daily["trades"]) == 1          # daily bars: pessimistic order, entered then stopped the same day
    # hourly bars: flat days as one hour each, last day = hour 1 down to 96, hour 2 up to 103
    so = np.r_[o[:k], 100.0, 100.0]; sh = np.r_[h[:k], 100.0, 103.0]
    sl = np.r_[l[:k], 96.0, 100.0]; sc = np.r_[c[:k], 100.0, 102.5]
    sday = np.r_[np.arange(k), k, k]
    hr = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 1, False, 0.0, cap=None, sub=(so, sh, sl, sc, sday))
    assert len(hr["trades"]) == 0 and hr["expo"][k] > 0


def test_turtle_subbars_equal_daily_when_one_subbar_per_day():
    rng = np.random.default_rng(8)
    c = 100 * np.exp(np.cumsum(rng.normal(0.001, 0.02, 400)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) * 1.01; l = np.minimum(o, c) * 0.99
    a = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, True, 0.001, cap=1.0)
    b = L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, True, 0.001, cap=1.0, sub=(o, h, l, c, np.arange(400)))
    assert np.allclose(a["ret"], b["ret"]) and len(a["trades"]) == len(b["trades"])
