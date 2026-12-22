"""R7-T3 engine: honest fills (stop touch / gap, target through vs touch, stop before target, same-bar stop on a
stop-entry fill bar), OCO bracket fills, the >5-day data-hole guard, daily-bar walker, daily marking, the noise area
with an allowed-direction filter, the 60/40 threshold signal and the event calendars."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts" / "research_bots" / "round7" / "t3"))
import r7t3_engine as E  # noqa: E402
import r7t3_cal as C  # noqa: E402

TICK = 0.25


def bars(n, base=100.0):
    o = np.full(n, base); h = o + 1.0; l = o - 1.0; c = o.copy()
    t = np.arange(n, dtype=np.int64) + 10_000_000
    return t, o, h, l, c


def one(t, o, h, l, c, ie, ep, side, S=np.nan, T=np.nan, ix=None, same=False, touch=False):
    ix = len(c) - 1 if ix is None else ix
    xi, xp, how = E.exit_walk(t, o, h, l, c, np.array([ie]), np.array([ep], float), np.array([side]),
                              np.array([S], float), np.array([T], float), np.array([ix]), same, touch, TICK)
    return int(xi[0]), float(xp[0]), int(how[0])


def test_stop_touch_and_gap():
    t, o, h, l, c = bars(10)
    l[3] = 95.0
    assert one(t, o, h, l, c, 0, 100.0, 1, S=96.0) == (3, 96.0, 1)
    o[2] = 94.0; l[2] = 93.0
    assert one(t, o, h, l, c, 0, 100.0, 1, S=96.0) == (2, 94.0, 1)
    # short mirror
    t, o, h, l, c = bars(10)
    h[4] = 104.0
    assert one(t, o, h, l, c, 0, 100.0, -1, S=103.0) == (4, 103.0, 1)


def test_target_through_vs_touch_and_stop_first():
    t, o, h, l, c = bars(10)
    h[3] = 103.0                                   # exactly at the target: no through-fill
    assert one(t, o, h, l, c, 0, 100.0, 1, T=103.0)[2] == 0
    assert one(t, o, h, l, c, 0, 100.0, 1, T=103.0, touch=True) == (3, 103.0, 2)
    h[5] = 103.25
    assert one(t, o, h, l, c, 0, 100.0, 1, T=103.0) == (5, 103.0, 2)
    t, o, h, l, c = bars(10)
    h[2] = 105.0; l[2] = 95.0                      # both in one bar -> stop first
    assert one(t, o, h, l, c, 0, 100.0, 1, S=96.0, T=103.0) == (2, 96.0, 1)


def test_time_exit_same_bar_stop_and_hole():
    t, o, h, l, c = bars(10)
    c[6] = 101.5
    assert one(t, o, h, l, c, 0, 100.0, 1, ix=6) == (6, 101.5, 0)
    # entry by a stop order in bar 2 whose low also reaches the protective stop -> stopped in bar 2
    t, o, h, l, c = bars(10)
    l[2] = 98.0
    assert one(t, o, h, l, c, 2, 100.5, 1, S=98.5, same=True) == (2, 98.5, 1)
    assert one(t, o, h, l, c, 2, 100.5, 1, S=98.5, same=False)[2] == 0
    # a gap of more than 5 days closes the trade at the last close before it
    t, o, h, l, c = bars(10)
    t[5:] += 8 * 1440
    c[4] = 100.75
    assert one(t, o, h, l, c, 0, 100.0, 1) == (4, 100.75, 3)


def test_bracket_fill():
    t, o, h, l, c = bars(10)
    h[3] = 102.0
    assert E.bracket_fill(o, h, l, 0, 9, 101.5, 98.0) == (1, 3, 101.5)
    t, o, h, l, c = bars(10)
    o[2] = 97.0; h[2] = 97.5; l[2] = 96.0           # gaps below the sell stop -> filled at the open
    assert E.bracket_fill(o, h, l, 0, 9, 101.5, 98.0) == (-1, 2, 97.0)
    t, o, h, l, c = bars(10)
    o[4] = 100.0; h[4] = 102.0; l[4] = 97.0         # both touched: the level nearer the open fills
    assert E.bracket_fill(o, h, l, 0, 9, 101.25, 98.0) == (1, 4, 101.25)
    assert E.bracket_fill(o, h, l, 0, 3, 101.5, 98.0) == (0, -1, 0.0)


def test_daily_walk_stop_gap_hole_and_marks():
    dates = (np.arange(8) + 19000).astype(np.int64)
    o = np.full(8, 100.0); h = o + 1; l = o - 1; c = np.array([100, 101, 102, 103, 104, 105, 106, 107.0])
    xi, xp, how, pnl = E.daily_walk(o, h, l, c, dates, np.array([0]), np.array([4]), np.array([1]),
                                    np.array([np.nan]), np.array([100.0]), np.array([np.nan]), np.array([np.nan]))
    assert (int(xi[0]), float(xp[0]), int(how[0])) == (4, 104.0, 0)
    assert abs(pnl.sum() - (1 / 100 + 1 / 101 + 1 / 102 + 1 / 103) * 100) < 1e-9
    o2 = o.copy(); o2[2] = 95.0; l2 = l.copy(); l2[2] = 94.0
    xi, xp, how, _ = E.daily_walk(o2, h, l2, c, dates, np.array([0]), np.array([4]), np.array([1]),
                                  np.array([97.0]), np.array([100.0]), np.array([np.nan]), np.array([np.nan]))
    assert (int(xi[0]), float(xp[0]), int(how[0])) == (2, 95.0, 1)
    d2 = dates.copy(); d2[3:] += 30
    xi, xp, how, _ = E.daily_walk(o, h, l, c, d2, np.array([0]), np.array([6]), np.array([1]),
                                  np.array([np.nan]), np.array([100.0]), np.array([np.nan]), np.array([np.nan]))
    assert (int(xi[0]), float(xp[0]), int(how[0])) == (2, 102.0, 3)
    # entry at midday with the rest-of-day low reaching the stop
    xi, xp, how, _ = E.daily_walk(o, h, l, c, dates, np.array([1]), np.array([3]), np.array([1]),
                                  np.array([99.0]), np.array([100.5]), np.array([101.0]), np.array([98.5]))
    assert (int(xi[0]), float(xp[0]), int(how[0])) == (1, 99.0, 1)


def test_mark_minutes_to_days():
    # 3 days, each day's close bar at index 9, 19, 29; a trade from bar 5 (day 0) to bar 25 (day 2)
    c = np.arange(30, dtype=float) + 100.0
    last = np.array([9, 19, 29])
    pnl = E.mark_days(c, last, np.array([5]), np.array([105.0]), np.array([25]), np.array([125.0]), np.array([1]), 3)
    assert np.allclose(pnl, [(109 / 105 - 1) * 100, (119 / 109 - 1) * 100, (125 / 119 - 1) * 100])
    pnl = E.mark_days(c, last, np.array([9]), np.array([109.0]), np.array([15]), np.array([115.0]), np.array([-1]), 3)
    assert np.allclose(pnl, [0.0, -(115 / 109 - 1) * 100, 0.0])


def test_noise_allowed_direction():
    # one day: price runs up from the open and keeps rising -> a long at the first check; long-only keeps it,
    # short-only takes nothing
    n = 390
    o = np.full((1, n), 100.0); c = 100.0 + np.arange(n) * 0.01; c = c[None, :]
    h = np.maximum(o, c) + 0.01; l = np.minimum(o, c) - 0.01
    vw = np.full((1, n), 100.0)
    sig = np.full((1, n), 0.0001)
    checks = np.arange(29, 360, 30)
    for allow, expect in ((2, 1), (1, 1), (-1, 0), (0, 0)):
        out = E.noise_day_trades(o, h, l, c, vw, sig, np.array([100.0]), np.array([100.0]), np.array([True]),
                                 np.array([allow]), checks, 1.0)
        k = out[-1]
        assert k == expect
        if k:
            assert out[1][0] == 1 and abs(out[2][0] - c[0, 29]) < 1e-12 and abs(out[3][0] - c[0, -1]) < 1e-12


def test_threshold_signal_resets():
    n = 40
    eq = 100 * 1.01 ** np.arange(n); bond = np.full(n, 100.0)
    th = E.threshold_signal(eq, bond, np.array([0.005, 0.01, 0.015, 0.02]))
    assert th[0] == 0.0 and th[1] > 0
    assert np.nanmax(th) < 0.02 and np.all(th >= 0)
    # the 0.5% copy resets almost every day, so the signal stays well below the widest band
    assert np.nanmax(th) < 0.0125 + 0.006


def test_calendars():
    half = C.half_days(2013, 2025)
    for d in ("2019-11-29", "2019-12-24", "2019-07-03", "2025-07-03", "2024-12-24"):
        assert np.datetime64(d) in half
    for d in ("2021-12-24", "2015-07-03", "2016-07-01"):
        assert np.datetime64(d) not in half
    fomc = C.fomc_days()
    assert np.datetime64("2013-03-20") in fomc and np.datetime64("2025-12-10") in fomc
    assert not any(fomc > np.datetime64("2025-12-31"))
    pc = C.press_conference(fomc)
    assert pc[list(fomc).index(np.datetime64("2013-03-20"))]
    assert not pc[list(fomc).index(np.datetime64("2013-05-01"))]
    assert pc[list(fomc).index(np.datetime64("2019-05-01"))]
    cpi, nfp = C.release_days("CPI"), C.release_days("NFP")
    assert len(cpi) == 13 * 12 - 1 or len(cpi) >= 150      # Oct 2025 CPI shutdown gap allowed
    assert not any(nfp > np.datetime64("2025-12-31"))
    assert C.settlement_lag(dt.date(2017, 9, 1)) == 3 and C.settlement_lag(dt.date(2024, 6, 3)) == 1
