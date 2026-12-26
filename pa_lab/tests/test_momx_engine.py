"""Momentum threshold cross (results/research_bots/momentum_cross/DECLARATION.md): bars, momentum, threshold,
simulator (fills at the close, LS/L, opp/fade exits, gap close, ATR stop), costs, slot shuffle, random walk."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum_cross"))
import momx_data as D  # noqa: E402
import momx_engine as E  # noqa: E402
import momx_stats as S  # noqa: E402

NY = "America/New_York"


def minutes(start_ny, end_ny, price=100.0, step=0.01, drop17=True):
    loc = pd.date_range(start_ny, end_ny, freq="1min", inclusive="left")
    if drop17:
        loc = loc[loc.hour != 17]
    loc = loc[~((loc.day_of_week == 5) | ((loc.day_of_week == 4) & (loc.hour >= 17)) | ((loc.day_of_week == 6) & (loc.hour < 18)))]
    ts = loc.tz_localize(NY).tz_convert("UTC")
    c = price + step * np.arange(len(ts))
    return pd.DataFrame({"ts_event": ts, "open": c - 0.005, "high": c + 0.2, "low": c - 0.2, "close": c, "volume": 1.0})


# ------------------------------------------------------------------ bars
def test_bars_anchor_at_1800_new_york_and_drop_1700_hour():
    m = minutes("2025-02-09 18:00", "2025-02-12 17:00", drop17=False)      # Sunday evening .. Wednesday 17:00
    B = D.bars_from_minutes(m, 240)
    days = sorted(set(B["day"]))
    assert [pd.Timestamp.fromordinal(d).date().isoformat() for d in days] == ["2025-02-10", "2025-02-11", "2025-02-12"]
    one = B[B["day"] == pd.Timestamp("2025-02-11").toordinal()]
    # 4h bars from 18:00: 18-22, 22-02, 02-06, 06-10, 10-14, 14-17 (3h, the 17:00 hour is dropped)
    assert list(one["slot"]) == [0, 1, 2, 3, 4, 5]
    assert pd.Timestamp(int(one["t_close"].iloc[-1]), unit="ns", tz="UTC").tz_convert(NY).strftime("%H:%M") == "17:00"
    first = one.iloc[0]
    k0 = np.flatnonzero(m.ts_event == pd.Timestamp("2025-02-10 18:00", tz=NY).tz_convert("UTC"))[0]
    k1 = np.flatnonzero(m.ts_event == pd.Timestamp("2025-02-10 21:59", tz=NY).tz_convert("UTC"))[0]
    assert first["o"] == m.open[k0] and first["c"] == m.close[k1]
    assert first["h"] == m.high[k0:k1 + 1].max() and first["l"] == m.low[k0:k1 + 1].min()


def test_daily_bar_is_the_1800_to_1700_day_across_daylight_saving():
    m = minutes("2025-03-06 18:00", "2025-03-12 17:00")                     # DST starts 9 Mar 2025
    B = D.bars_from_minutes(m, 1380)
    assert len(B) == 4                                                       # Fri 7, Mon 10, Tue 11, Wed 12
    for tc in B["t_close"]:
        t = pd.Timestamp(int(tc), unit="ns", tz="UTC").tz_convert(NY)
        assert t.strftime("%H:%M") == "17:00"


def test_higher_bars_from_15m_equal_bars_from_minutes():
    m = minutes("2025-06-01 18:00", "2025-06-06 17:00", step=0.0)
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 1e-3, len(m))))
    m["close"] = c; m["open"] = np.r_[c[0], c[:-1]]
    m["high"] = np.maximum(m.open, m.close) + rng.random(len(m)) * 0.05
    m["low"] = np.minimum(m.open, m.close) - rng.random(len(m)) * 0.05
    b15 = D.bars_from_minutes(m, 15)
    for tf in (60, 240, 1380):
        a = D.bars_from_minutes(m, tf).reset_index(drop=True)
        b = D.bars_from_15m(b15, tf).reset_index(drop=True)
        for col in ("day", "slot", "o", "h", "l", "c", "t_close"):
            np.testing.assert_allclose(a[col].to_numpy(float), b[col].to_numpy(float))


def test_gap_flag_marks_last_bar_before_a_long_hole():
    t = pd.to_datetime(["2013-02-20 20:00", "2013-02-21 20:00", "2013-05-23 20:00", "2013-05-24 20:00"], utc=True)
    g = D.gap_next(t.as_unit("ns").asi8)
    assert list(g) == [False, True, False, False]


# ------------------------------------------------------------------ momentum and threshold
def test_momentum_and_threshold_use_completed_bars_only():
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 1500)))
    k = 20
    M = E.momentum(c, k)
    assert np.isnan(M[:k]).all()
    np.testing.assert_allclose(M[k:], c[k:] / c[:-k] - 1)
    sd = E.lagged_std(M, 200)
    ref = pd.Series(M).rolling(200).std(ddof=0).shift(1).to_numpy()       # 200 bars ending at t-1, Pine's biased stdev
    ok = ~np.isnan(ref)
    assert np.isnan(sd[~ok]).all()
    np.testing.assert_allclose(sd[ok], ref[ok], rtol=1e-9, atol=1e-12)
    assert np.flatnonzero(ok)[0] == k + 200


def test_no_look_ahead_future_prices_do_not_change_the_past():
    rng = np.random.default_rng(3)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 2000)))
    c2 = c.copy(); c2[1500:] *= np.exp(np.cumsum(rng.normal(0, 0.05, 500)))
    out = [E.run_version(x, x, x, x, 10, 1.0, True, True, np.zeros(len(x), bool)) for x in (c, c2)]
    np.testing.assert_array_equal(out[0]["pos"][:1500], out[1]["pos"][:1500])


# ------------------------------------------------------------------ simulator
def _cross_series():
    """Hand-made M and threshold: up-cross at 3, fade (M < 0) at 6, down-cross at 9, up-cross at 12."""
    n = 16
    M = np.array([0, 0, 0, 2, 2, 1, -0.5, -0.5, -0.5, -2, -2, -1, 3, 3, 3, 3], float)
    th = np.ones(n)
    c = 100 + np.arange(n, dtype=float)
    return c, M, th


def test_long_short_reverses_on_the_opposite_cross_and_fills_at_the_close():
    c, M, th = _cross_series()
    r = E.sim(c, c, c, c, M, th, True, False, np.zeros(len(c), bool), np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    pos = r["pos"]
    assert list(pos[:3]) == [0, 0, 0] and pos[3] == 1 and pos[8] == 1 and pos[9] == -1 and pos[11] == -1 and pos[12] == 1
    T = r["trades"]
    assert list(T["side"][:2]) == [1, -1]
    assert T["entry"][0] == c[3] and T["exit"][0] == c[9] and T["entry"][1] == c[9] and T["exit"][1] == c[12]
    assert T["exit_i"][-1] == len(c) - 1                                     # last position closed at the last close


def test_long_only_never_shorts_and_fade_exits_when_momentum_crosses_zero():
    c, M, th = _cross_series()
    r = E.sim(c, c, c, c, M, th, False, True, np.zeros(len(c), bool), np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    assert (r["pos"] >= 0).all()
    T = r["trades"]
    assert T["entry_i"][0] == 3 and T["exit_i"][0] == 6                     # fade: M < 0 at bar 6
    assert T["entry_i"][1] == 12                                             # waits for a NEW cross


def test_fade_with_long_short_waits_for_a_new_cross_then_shorts():
    c, M, th = _cross_series()
    r = E.sim(c, c, c, c, M, th, True, True, np.zeros(len(c), bool), np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    pos = r["pos"]
    assert pos[5] == 1 and pos[6] == 0 and pos[8] == 0 and pos[9] == -1 and pos[12] == 1


def test_costs_one_round_trip_per_position_and_pnl_adds_up():
    c, M, th = _cross_series()
    r = E.sim(c, c, c, c, M, th, True, False, np.zeros(len(c), bool), np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    T = r["trades"]
    cost = 1.12
    net_trades = (T["side"] * (T["exit"] - T["entry"]) - cost).sum()
    net_bars = (r["pnl"] - r["sides"] * cost / 2).sum()
    assert r["sides"].sum() == 2 * len(T["side"])
    assert net_bars == pytest.approx(net_trades)


def test_position_closed_at_last_close_before_a_data_gap_and_no_entry_there():
    c, M, th = _cross_series()
    gap = np.zeros(len(c), bool); gap[5] = True
    r = E.sim(c, c, c, c, M, th, True, False, gap, np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    assert r["pos"][5] == 0 and r["trades"]["exit_i"][0] == 5
    gap2 = np.zeros(len(c), bool); gap2[3] = True                            # cross on the gap bar: no entry
    r2 = E.sim(c, c, c, c, M, th, True, False, gap2, np.ones(len(c), bool), 0.0, np.zeros(len(c)), 1)
    assert r2["pos"][3] == 0


def test_atr_stop_fills_on_touch_or_at_the_open_if_gapped():
    n = 10
    M = np.array([0, 0, 2, 2, 2, 2, 2, 2, 2, 2], float); th = np.ones(n)
    c = np.full(n, 100.0); o = c.copy(); h = c + 1; l = c - 1
    atr = np.full(n, 2.0)                                                    # stop = 100 - 3 x 2 = 94
    l[5] = 94.0                                                              # touch
    r = E.sim(o, h, l, c, M, th, True, False, np.zeros(n, bool), np.ones(n, bool), 3.0, atr, 1)
    assert r["trades"]["exit_i"][0] == 5 and r["trades"]["exit"][0] == 94.0
    o2, l2 = o.copy(), c - 1; o2[5] = 90.0; l2[5] = 89.0                     # gap through
    r2 = E.sim(o2, h, l2, c, M, th, True, False, np.zeros(n, bool), np.ones(n, bool), 3.0, atr, 1)
    assert r2["trades"]["exit"][0] == 90.0
    assert r2["pnl"][5] == pytest.approx(90.0 - 100.0)


def test_entries_blocked_where_not_allowed():
    c, M, th = _cross_series()
    ok = np.ones(len(c), bool); ok[3] = False
    r = E.sim(c, c, c, c, M, th, False, False, np.zeros(len(c), bool), ok, 0.0, np.zeros(len(c)), 1)
    assert r["trades"]["entry_i"][0] == 12


def test_atr_matches_wilder():
    rng = np.random.default_rng(2)
    c = 100 + np.cumsum(rng.normal(0, 1, 300)); h = c + rng.random(300); l = c - rng.random(300)
    a = E.atr(h, l, c, 14)
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[np.nan, c[:-1]]), abs(l - np.r_[np.nan, c[:-1]])))
    tr[0] = h[0] - l[0]
    ref = np.full(300, np.nan); ref[13] = tr[:14].mean()
    for i in range(14, 300):
        ref[i] = (ref[i - 1] * 13 + tr[i]) / 14
    np.testing.assert_allclose(a[13:], ref[13:])


# ------------------------------------------------------------------ shuffle and random walk
def test_slot_shuffle_keeps_returns_per_year_and_slot_and_the_gap_moves():
    rng = np.random.default_rng(5)
    n = 4000
    day = np.repeat(np.arange(n // 40) + pd.Timestamp("2015-12-01").toordinal(), 40)
    slot = np.tile(np.arange(40), n // 40)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 1e-3, n)))
    gapn = np.zeros(n, bool); gapn[1999] = True
    c2 = S.shuffle_closes(c, day, slot, gapn, rng)
    r, r2 = np.diff(np.log(c)), np.diff(np.log(c2))
    assert c2[0] == c[0]
    assert r2[1999] == pytest.approx(r[1999])                                # return across the hole kept
    yr = np.array([pd.Timestamp.fromordinal(int(d)).year for d in day])[1:]
    for y in set(yr):
        for s in (0, 7, 39):
            msk = (yr == y) & (slot[1:] == s)
            np.testing.assert_allclose(np.sort(r[msk]), np.sort(r2[msk]))
    assert not np.allclose(r, r2)


def test_random_walk_shows_no_edge():
    """Krueger's warning: the whole grid on a driftless random walk at zero cost must show no edge."""
    sh, tstats = [], []
    for seed in range(3):
        m = D.lc.random_walk_bars(700, seed=seed, session="24h")
        G = D.build_all(m)
        res = E.run_grid(G, cost_pts=0.0)
        sh += [v["sharpe_all"] for v in res.values()]
        tstats += [v["t_pts"] for v in res.values() if np.isfinite(v["t_pts"])]
    sh = np.array(sh)
    assert abs(sh.mean()) < 0.25
    assert 0.25 < (sh > 0).mean() < 0.75
    assert np.mean(np.abs(tstats) > 3.5) < 0.03                              # Bonferroni-size t almost never
