"""i11a (I16, M01, I17, I01): hand cases, fills both ways, no look-ahead, flat at the close, shuffle, random walk.
Rules: results/research_bots/intraday11/DECLARATION.md (the sender's-code addendum and the i11a addendum)."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "intraday11"))
import i11a_core as K  # noqa: E402
import i11a_rules as R  # noqa: E402

FRI = dt.date(2019, 5, 10).toordinal()
P0 = 100.0


def col(hhmm):
    return int(hhmm[:2]) * 60 + int(hhmm[3:]) - K.T0


def grid(n=1, day0=FRI, half=()):
    days = np.arange(day0, day0 + n)
    a = np.full((n, K.NC), P0)
    end = np.array([col("13:00") if i in half else col("16:00") for i in range(n)])
    return K.Grid(days, a.copy(), a.copy(), a.copy(), a.copy(), np.ones((n, K.NC), bool), end)


def put(g, t, o, h, l, c, i=0):
    """One minute; everything later is flat at its close."""
    b = col(t)
    g.o[i, b], g.h[i, b], g.l[i, b], g.c[i, b] = o, h, l, c
    for a in (g.o, g.h, g.l, g.c):
        a[i, b + 1:] = c


def boxed(agree=None):
    """Box 99-101 from the 09:00-09:29 minutes; the 09:25 bar up / down / none."""
    g = grid()
    put(g, "09:05", 100, 101, 99, 100)
    if agree:
        put(g, "09:25", 100, 100.5, 99.5, 100 + 0.2 * agree)
        put(g, "09:28", 100 + 0.2 * agree, 100.5, 99.5, 100 + 0.2 * agree)
    return g


def one(t):
    assert len(t) == 1
    return t.iloc[0]


# ------------------------------------------------------------------ I16
def test_i16_first_close_outside_fills_next_open_stop_other_side_target_from_fill():
    g = boxed()
    put(g, "09:41", 100, 101.6, 100, 101.5)            # inside the 09:40 bar, which closes 09:45 at 101.5
    put(g, "09:45", 101.75, 101.75, 101.75, 101.75)    # fill at this open: risk 2.75, target 101.75 + 8.25 = 110
    put(g, "10:30", 101.75, 110.5, 101.75, 110.2)
    t = one(R.i16(g, 5, 3.0))
    assert t.side == 1 and t.entry == 101.75 and t.ebar == col("09:45")
    assert t.exit == pytest.approx(110.0) and t.xbar == col("10:30") and t.xt == 0
    assert t.risk == pytest.approx(2.75)


def test_i16_wick_outside_is_not_a_break_and_box_ignores_0930():
    g = boxed()
    put(g, "09:31", 100, 104, 96, 100)
    assert len(R.i16(g, 5, 3.0)) == 0
    put(g, "09:36", 100, 100, 98, 98.9)
    assert one(R.i16(g, 5, 3.0)).side == -1


def test_i16_minutes_before_0900_are_not_in_the_box():
    g = boxed()
    g.h[0, col("08:58")] = 150.0
    put(g, "09:31", 100, 102, 100, 101.5)
    assert one(R.i16(g, 5, 3.0)).entry == 101.5


def test_target_touch_only_differs_between_strict_and_tradingview():
    g = boxed()
    put(g, "09:31", 100, 101.5, 100, 101.5)            # fill 101.5 at 09:35, stop 99, target 101.5 + 7.5 = 109
    put(g, "11:00", 101.5, 109.0, 101.5, 105)          # only touches 109
    s, tv = one(R.i16(g, 5, 3.0)), one(R.i16(g, 5, 3.0, tv=True))
    assert s.exit == 105 and s.xbar == col("15:59") and s.xt == 1
    assert tv.exit == 109 and tv.xbar == col("11:00") and tv.xt == 0


def test_one_minute_with_stop_and_target_strict_stop_first_tv_by_nearest_end():
    g = boxed()
    put(g, "09:31", 100, 101.5, 100, 101.5)
    put(g, "11:00", 105, 110, 98, 100)                 # open 105: 5 from the high, 7 from the low -> high first
    assert one(R.i16(g, 5, 3.0)).exit == 99
    assert one(R.i16(g, 5, 3.0, tv=True)).exit == 109
    put(g, "11:00", 103, 110, 98, 100)                 # nearer the low -> low first
    assert one(R.i16(g, 5, 3.0, tv=True)).exit == 99


def test_stop_gap_fills_at_open_and_touch_fills_at_stop():
    for tv in (False, True):
        g = boxed()
        put(g, "09:31", 100, 101.5, 100, 101.5)
        put(g, "10:00", 98, 98.5, 97, 98)
        assert one(R.i16(g, 5, 3.0, tv=tv)).exit == 98
        g = boxed()
        put(g, "09:31", 100, 101.5, 100, 101.5)
        put(g, "10:00", 101, 101, 99, 100)
        assert one(R.i16(g, 5, 3.0, tv=tv)).exit == 99


def test_only_the_first_close_outside_counts_one_trade_a_day():
    g = boxed()
    put(g, "09:31", 100, 101.5, 100, 101.5)
    put(g, "10:00", 101, 101, 98.5, 98.5)              # stopped; closes below the box too: no second trade
    t = one(R.i16(g, 5, 3.0))
    assert t.side == 1 and t.exit == 99


def test_no_entry_in_the_last_five_minutes_and_flat_at_the_close():
    g = boxed()
    put(g, "15:49", 100, 101.5, 100, 101.5)            # bar closing 15:50: allowed, out at the 15:59 close
    t = one(R.i16(g, 5, 3.0))
    assert t.ebar == col("15:50") and t.xbar == col("15:59")
    g = boxed()
    put(g, "15:51", 100, 101.5, 100, 101.5)            # bar closing 15:55: too late
    assert len(R.i16(g, 5, 3.0)) == 0


def test_half_day_flat_at_1259():
    g = grid(half=(0,))
    put(g, "09:05", 100, 101, 99, 100)
    put(g, "12:41", 100, 101.5, 100, 101.5)
    put(g, "13:30", 200, 200, 200, 200)
    t = one(R.i16(g, 5, 3.0))
    assert t.exit == 101.5 and t.xbar == col("12:59")


def test_box_needs_20_minutes_and_uses_only_present_ones():
    g = boxed()
    put(g, "09:31", 100, 101.5, 100, 101.5)
    g.present[0, col("09:10"):col("09:21")] = False    # 19 left
    assert len(R.i16(g, 5, 3.0)) == 0
    g.present[0, col("09:20")] = True                  # 20 left
    assert len(R.i16(g, 5, 3.0)) == 1


def test_15_minute_bars_ignore_5_minute_closes():
    g = boxed()
    put(g, "09:31", 100, 101.5, 100, 101.5)
    put(g, "09:44", 101.5, 101.5, 100, 100.5)          # 15-minute bar closes inside
    assert len(R.i16(g, 15, 2.0)) == 0
    put(g, "09:59", 100.5, 102, 100.5, 102)
    assert one(R.i16(g, 15, 2.0)).ebar == col("10:00")


# ------------------------------------------------------------------ M01
def test_m01_agree_trades_disagree_kills_the_day():
    for ag, n in ((1, 1), (-1, 0), (None, 0)):
        g = boxed(ag)
        put(g, "09:31", 100, 101.5, 100, 101.5)
        assert len(R.i16(g, 5, 3.0, agree=True)) == n
        assert len(R.i16(g, 5, 3.0)) == 1
    g = boxed(-1)                                       # the first break disagrees: a later agreeing one is not traded
    put(g, "09:31", 100, 101.5, 100, 101.5)
    put(g, "10:11", 101.5, 101.5, 98, 98)
    assert len(R.i16(g, 5, 3.0, agree=True)) == 0


def test_agree_split_labels_match_the_filter():
    g = boxed(1)
    put(g, "09:31", 100, 101.5, 100, 101.5)
    assert R.agree_dir(g)[0] == 1
    assert R.agree_dir(boxed(-1))[0] == -1 and R.agree_dir(boxed())[0] == 0


# ------------------------------------------------------------------ I17
def test_i17_direction_stop_one_tick_beyond_and_sma():
    g = grid()
    put(g, "09:26", 100, 100.5, 100, 100.5)
    put(g, "09:30", 100.5, 101, 99, 100)
    put(g, "09:34", 100, 101, 100, 100.75)
    up, dn = np.array([1]), np.array([-1])
    t = one(R.i17(g, 5, 10.0, up))
    assert t.side == 1 and t.entry == 100.75 and t.ebar == col("09:35") and t.risk == pytest.approx(2.0)
    assert len(R.i17(g, 5, 10.0, dn)) == 0             # below the average: no buys
    assert len(R.i17(g, 5, 10.0, None)) == 1
    put(g, "10:00", 100.75, 100.75, 98.75, 99)
    assert one(R.i17(g, 5, 10.0, up)).exit == 98.75
    g2 = grid()
    put(g2, "09:26", 100, 100, 99.5, 99.5)             # 09:25 bar down, first bar up
    put(g2, "09:34", 99.5, 101, 99.5, 100.75)
    assert len(R.i17(g2, 5, 10.0, None)) == 0 and len(R.i17(g2, 5, 10.0, None, agree=False)) == 1


def test_i17_no_target_holds_to_the_close():
    g = grid()
    put(g, "09:26", 100, 100.5, 100, 100.5)
    put(g, "09:34", 100.5, 101, 100, 101)
    put(g, "12:00", 101, 500, 101, 400)
    assert one(R.i17(g, 5, None, None)).exit == 400


def test_sma_side_uses_completed_days_only():
    days = np.arange(FRI, FRI + 300)
    close = np.linspace(100, 200, 300)
    nd = np.arange(FRI - 250, FRI + 300)
    ndx = np.r_[np.full(250, 50.0), close / 2]
    s = R.sma_side(days, close, nd, ndx)
    assert (s[2:] == 1).all()                            # warm-up scaled to the lab's level (x2 = 100)
    c2 = close.copy(); c2[150] = 1.0
    s2 = R.sma_side(days, c2, nd, ndx)
    assert (s2[:151] == s[:151]).all() and s2[151] == -1


# ------------------------------------------------------------------ I01
def orb_day(day0=FRI):
    g = grid(day0=day0)
    put(g, "09:40", 100, 101, 99, 100)                  # range 99-101, width 2
    return g


def test_i01_stop_orders_one_tick_beyond_stop_from_fill():
    g = orb_day()
    put(g, "10:05", 100, 101.0, 100, 100.5)             # touches the high only: no fill
    assert len(R.i01(g, 30, 1.0)) == 0
    put(g, "10:07", 100.5, 101.25, 100.5, 101.25)
    put(g, "11:00", 101.25, 101.25, 99.25, 100)
    for tv in (False, True):
        t = one(R.i01(g, 30, 1.0, tv=tv))
        assert t.side == 1 and t.entry == 101.25 and t.exit == 99.25 and t.xbar == col("11:00")


def test_i01_window_friday_only_gap_fill_and_one_cancels_other():
    g = orb_day()
    put(g, "09:59", 100, 101, 99, 100)
    put(g, "15:00", 100, 105, 100, 105)
    assert len(R.i01(g, 30, 1.0)) == 0                  # orders end at 15:00
    g = orb_day()
    put(g, "14:59", 100, 105, 100, 105)
    assert len(R.i01(g, 30, 1.0)) == 1
    g = orb_day()
    put(g, "10:20", 97, 97.5, 96, 97)                   # opens through the sell level: fill at the open
    put(g, "11:20", 97, 103, 97, 103)                   # stop 99 hit; the buy order was cancelled
    t = one(R.i01(g, 30, 1.0))
    assert t.side == -1 and t.entry == 97 and t.exit == 99
    g = orb_day(FRI - 1)
    put(g, "10:20", 100, 103, 100, 103)
    assert len(R.i01(g, 30, 1.0)) == 0 and len(R.i01(g, 30, 1.0, dow=3)) == 1


def test_i01_both_levels_in_one_minute_and_stop_in_entry_minute():
    g = orb_day()
    put(g, "10:05", 100.5, 102, 98, 100)                # nearer the high: up first, then falls through the 99.25 stop
    for tv in (False, True):
        t = one(R.i01(g, 30, 1.0, tv=tv))
        assert t.side == 1 and t.exit == 99.25 and t.xbar == t.ebar
    g = orb_day()
    put(g, "10:05", 99.5, 102, 98.9, 101.5)             # low first (98.9 misses 98.75), then the buy fills at 101.25
    assert one(R.i01(g, 30, 1.0)).exit == 99.25          # strict: the minute's range holds the stop
    t = one(R.i01(g, 30, 1.0, tv=True))
    assert t.exit == 101.5 and t.xbar == col("15:59")


# ------------------------------------------------------------------ no look-ahead, engine cross-check, data, shuffle
def rw_grid(n=300, seed=0):
    m = K.lc.random_walk_bars(n, seed=seed, session="rth")
    return K.grid_from_minutes(m)


RULES = {"i16": lambda g, tv=False: R.i16(g, 5, 3.0, tv=tv), "m01": lambda g, tv=False: R.i16(g, 5, 3.0, agree=True, tv=tv),
         "i17": lambda g, tv=False: R.i17(g, 5, 10.0, None, tv=tv),
         "i01": lambda g, tv=False: R.i01(g, 30, 1.0, dow=None, tv=tv)}


@pytest.mark.parametrize("name", list(RULES))
def test_entries_do_not_change_when_the_future_does(name):
    g = rw_grid(120)
    a = RULES[name](g)
    assert len(a) > 20
    cut = g.copy()
    for d, b in zip(a.day, a.ebar):
        i = int(np.searchsorted(g.days, d))
        first = b + 1                                   # everything after the entry minute is replaced
        for x in (cut.o, cut.h, cut.l, cut.c):
            x[i, first:] = 1.0
    b_ = RULES[name](cut)
    assert (a.day.to_numpy() == b_.day.to_numpy()).all() and (a.side.to_numpy() == b_.side.to_numpy()).all()
    assert np.allclose(a.entry, b_.entry) and (a.ebar.to_numpy() == b_.ebar.to_numpy()).all()


@pytest.mark.parametrize("name", list(RULES))
def test_flat_same_day_and_tv_never_needs_more_than_a_touch(name):
    g = rw_grid(200, 3)
    for tv in (False, True):
        t = RULES[name](g, tv)
        e = g.end[np.searchsorted(g.days, t.day)]
        assert (t.xbar < e).all() and (t.xbar >= t.ebar).all() and t.day.is_unique
        lo, hi = g.l[np.searchsorted(g.days, t.day), t.xbar], g.h[np.searchsorted(g.days, t.day), t.xbar]
        assert (t.exit >= lo - 1e-9).all() and (t.exit <= hi + 1e-9).all()


def test_strict_engine_equals_round7_engine():
    import r7t2_sims as S7
    g = rw_grid(400, 5)
    t = R.i16(g, 5, 3.0)
    ix = np.searchsorted(g.days, t.day)
    n = len(g.days)
    side, eb, st = np.zeros(n), np.zeros(n, np.int64), np.full(n, np.nan)
    side[ix], eb[ix] = t.side, t.ebar
    st[ix] = t.entry - t.side * t.risk
    r = S7._timed(g.o, g.h, g.l, g.c, side != 0, side, eb, True, st, 3.0, K.NC - 1, False)
    assert np.allclose(r[3], t.exit) and (r[5] == t.xbar.to_numpy()).all()


def test_grid_from_minutes_half_day_and_2026_never_read():
    d = [pd.Timestamp("2024-07-02"), pd.Timestamp("2024-07-03"), pd.Timestamp("2025-12-31"), pd.Timestamp("2026-01-02")]
    fr = []
    for x in d:
        last = 780 if x == d[1] else 960
        ts = pd.DatetimeIndex([x + pd.Timedelta(minutes=k) for k in range(480, last)]).tz_localize(K.NY).tz_convert("UTC")
        p = np.arange(480, last, dtype=float)
        fr.append(pd.DataFrame({"ts_event": ts, "open": p, "high": p + 0.5, "low": p - 0.5, "close": p, "volume": 1}))
    g = K.grid_from_minutes(pd.concat(fr, ignore_index=True))
    assert [dt.date.fromordinal(int(x)).isoformat() for x in g.days] == ["2024-07-02", "2024-07-03", "2025-12-31"]
    assert g.o[0, col("09:30")] == 570 and g.c[0, col("15:59")] == 959
    assert list(g.end) == [col("16:00"), col("13:00"), col("16:00")]


def test_shuffle_keeps_minute_of_day_year_and_half_days():
    g = rw_grid(520, 7)
    ix = K.shuffle_groups(g)
    src = K.draw(ix, np.random.default_rng(1))
    n, nc = g.c.shape
    yr = np.array([dt.date.fromordinal(int(x)).year for x in g.days])
    a, b = np.divmod(np.arange(n * nc), nc); sa, sb = np.divmod(src, nc)
    assert (b == sb).all() and (yr[a] == yr[sa]).all() and (a != sa).mean() > 0.9
    s = K.shuffled(g, ix, np.random.default_rng(1))
    assert (s.h >= np.maximum(s.o, s.c) - 1e-9).all() and s.c.shape == g.c.shape
    r = lambda x: np.log(x.c / x.o)  # noqa: E731
    assert np.allclose(r(s).ravel(), r(g).ravel()[src])


def test_random_walk_has_no_edge_after_costs():
    for name, f in RULES.items():
        gross, net = [], []
        for seed in range(4):
            g = rw_grid(1500, 100 + seed)
            t = f(g)
            risk = t.risk.to_numpy()
            gross.append(K.core.gross_pts(t) / risk)
            net.append((K.core.gross_pts(t) - 1.12) / risk)
        x = np.concatenate(gross); y = np.concatenate(net)
        assert abs(x.mean()) < 4 * x.std() / np.sqrt(len(x)), name
        assert y.mean() < x.mean() and y.mean() < 3 * y.std() / np.sqrt(len(y)), name
