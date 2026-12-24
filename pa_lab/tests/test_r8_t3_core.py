"""R8-T3 core: ASX Sydney day grid (forward fill, price at a clock time, 80% window rule, prior-only ATR, holes),
the US-day-before map (Monday -> Friday, holidays -> none), the minute-walk engine (stop on touch / gap open, targets
only when traded through, touch and TradingView-way variants, limit entries), and random-walk runs with no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8" / "t3"))
import r8t3_data as D  # noqa: E402
import r8t3_engine as E  # noqa: E402


def syd_minutes(days, start="09:50", end="16:30", price=lambda i: 7000.0 + 0.0 * i, skip=()):
    """Synthetic ASX day-session minutes (UTC) for the given Sydney dates."""
    rows = []
    for d in days:
        t = pd.date_range(f"{d} {start}", f"{d} {end}", freq="1min", inclusive="left", tz="Australia/Sydney")
        for k, x in enumerate(t):
            if (str(d), x.strftime("%H:%M")) in skip:
                continue
            p = price(len(rows))
            rows.append((x.tz_convert("UTC"), p, p + 1, p - 1, p, 1.0))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close", "volume"])


def test_grid_ffill_price_at_and_window():
    m = syd_minutes(["2019-03-04", "2019-03-05"], price=lambda i: 7000.0 + i,
                    skip={("2019-03-05", "10:09"), ("2019-03-05", "10:08")})
    g = D.AsxGrid(m)
    assert len(g) == 2
    # price at 10:10 = close of the 10:09 bar; day 2 has 10:08/10:09 missing -> forward-filled from 10:07
    i0 = 400  # second day's first bar index in rows: day 1 has 400 bars
    assert g.P("10:10")[0] == 7000.0 + 19
    assert g.P("10:10")[1] == 7000.0 + i0 + 17
    assert g.C[0, 399] == g.dC[0] == 7000.0 + 399
    assert g.prevC[1] == g.dC[0] and np.isnan(g.prevC[0])
    f = g.full("10:00", "10:10")
    assert f[0] == 1.0 and abs(f[1] - 0.8) < 1e-12
    # filled bars are flat at the last close
    j = D.slot("10:09")
    assert g.H[1, j] == g.L[1, j] == g.C[1, j - 2]


def test_session_late_start_has_no_early_price():
    m = syd_minutes(["2019-03-04"], start="12:00")
    g = D.AsxGrid(m, min_minutes=100)
    assert np.isnan(g.P("10:10")[0]) and not np.isnan(g.P("12:30")[0])


def test_atr_uses_prior_days_only():
    days = pd.bdate_range("2019-03-04", periods=20).strftime("%Y-%m-%d")
    m = syd_minutes(days)
    g = D.AsxGrid(m)
    assert np.all(np.isnan(g.atr(14)[:14]))
    assert np.allclose(g.atr(14)[14:], 2.0)       # every day: high-low 2, flat closes


def test_hole_breaks_previous_close():
    m = syd_minutes(["2019-03-04", "2019-03-12"])  # 8 days apart, no bars in between -> hole > 120 h
    g = D.AsxGrid(m)
    assert g.hole_before[1] and np.isnan(g.prevC[1])


def test_us_day_before_map():
    asx = np.array(["2019-03-04", "2019-03-05", "2019-03-06"], "datetime64[D]")   # Mon, Tue, Wed
    us = np.array(["2019-03-01", "2019-03-04"], "datetime64[D]")                  # Fri, Mon (Tue missing)
    k = D.us_day_before(asx, us)
    assert list(k) == [0, 1, -1]


def test_walk_stop_first_and_through_rule():
    o = np.array([100., 100., 100.]); h = np.array([101., 106., 100.]); l = np.array([99., 94., 99.])
    c = np.array([100., 100., 100.])
    # bar 1 reaches both the stop 95 and the target 105: strict -> stop
    px, j, code = E.walk(o, h, l, c, 0, 3, 1, 95.0, 105.0, 1.0, False, False)
    assert (px, j, code) == (95.0, 1, E.STOP)
    # target only touched (h == tgt) is not a fill under the strict rule, but is with touch
    h2 = np.array([105., 100., 100.]); l2 = np.array([99., 99., 99.])
    px, j, code = E.walk(o, h2, l2, c, 0, 3, 1, -np.inf, 105.0, 1.0, False, False)
    assert code == E.TIME and px == 100.0
    px, j, code = E.walk(o, h2, l2, c, 0, 3, 1, -np.inf, 105.0, 1.0, True, False)
    assert (px, j, code) == (105.0, 0, E.TARGET)


def test_walk_gap_open_and_short_side():
    o = np.array([100., 90.]); h = np.array([101., 91.]); l = np.array([99., 89.]); c = np.array([100., 90.])
    px, j, code = E.walk(o, h, l, c, 0, 2, 1, 95.0, np.inf, 1.0, False, False)
    assert (px, j, code) == (90.0, 1, E.STOP)                  # gapped through the stop: filled at the open
    # short: stop above at 105, target below at 92 traded through by bar 1 (low 89 <= 91) -> gap open 90 is better
    px, j, code = E.walk(o, h, l, c, 0, 2, -1, 105.0, 92.0, 1.0, False, False)
    assert code == E.TARGET and px == 90.0


def test_walk_tradingview_order():
    # open nearer the high -> O-H-L-C: the target above is reached before the stop below
    o = np.array([104.]); h = np.array([106.]); l = np.array([94.]); c = np.array([100.])
    assert E.walk(o, h, l, c, 0, 1, 1, 95.0, 105.0, 1.0, True, True)[2] == E.TARGET
    o = np.array([96.])
    assert E.walk(o, h, l, c, 0, 1, 1, 95.0, 105.0, 1.0, True, True)[2] == E.STOP


def test_limit_entry_through_and_same_bar_stop():
    o = np.array([100., 100., 100.]); h = np.array([100., 100., 100.]); l = np.array([98., 96.5, 90.])
    j, px = E.limit_fill(o, h, l, 0, 3, 1, 98.0, 1.0, False)
    assert (j, px) == (1, 98.0)                                # 98 touched in bar 0, traded through in bar 1
    j, px = E.limit_fill(o, h, l, 0, 3, 1, 98.0, 1.0, True)
    assert (j, px) == (0, 98.0)
    c = np.array([100., 100., 100.])
    r = E.run_one(o, h, l, c, 0, 3, 3, 1, 98.0, 96.0, np.inf, 1.0, False, False)
    assert r[0] == 98.0 and r[1] == 96.0 and r[3] == E.STOP   # filled at 98 in bar 1 whose low 96.5... stop 96 not hit
    # bar 1 low 96.5 > 96, bar 2 low 90 -> stop at 96 in bar 2
    assert r[2] == 2


def test_random_walk_no_edge():
    import lab_checks as lc
    rw = lc.random_walk_bars(600, seed=3, session="24h", price0=7000.0)
    g = D.AsxGrid(rw)
    p10, p1625 = g.P("10:10"), g.P("16:25")
    r = (p1625 - p10) / p10
    gap = (p10 - g.prevC) / g.atr(14)
    ok = np.isfinite(r) & np.isfinite(gap)
    # buy the gap-downs: no edge on a driftless walk
    sel = ok & (gap <= -0.25)
    t = r[sel].mean() / (r[sel].std(ddof=1) / np.sqrt(sel.sum()))
    assert sel.sum() > 50 and abs(t) < 3.0
