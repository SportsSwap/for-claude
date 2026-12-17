"""R5-M daily systems: multi-horizon trend and Turtle fills (results/research_bots/round5/mnq/i3_*, i6_*)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round5" / "mnq"))
import r5m_daily as D  # noqa: E402


def test_trend_signal_uses_closes_up_to_t_only():
    c = np.linspace(100, 200, 400)
    s = D.trend_signal(c)
    assert np.isnan(s[251]) and s[300] == 1.0
    c2 = c.copy(); c2[301:] = 1.0                       # change the future
    assert D.trend_signal(c2)[300] == 1.0


def test_trend_positions_change_only_on_rebalance_days():
    dates = pd.bdate_range("2000-01-03", periods=600)
    c = 100 * np.exp(np.cumsum(np.random.default_rng(0).normal(0, 0.01, 600)))
    w, f = D.trend_positions(dates.values, c, "monthly", 20, False)
    ch = np.flatnonzero(np.diff(w) != 0) + 1
    m = D.rebalance_mask(dates.values, "monthly")
    assert m[ch].all()


def test_exposure_pnl_next_day_and_cost():
    c = np.array([100.0, 110.0, 121.0])
    p = D.exposure_pnl(np.array([1.0, 1.0, 0.0]), c, 0.0)
    assert np.allclose(p, [0.0, 10.0, 10.0])
    p = D.exposure_pnl(np.array([1.0, 1.0, 0.0]), c, 2.0)
    assert np.isclose(p[0], -1.0)                        # half of 2 points on 100 = 1%


def _ohlc(n=300, seed=0, drift=0.0):
    rng = np.random.default_rng(seed)
    gap, body = rng.normal(0, 0.004, n), rng.normal(drift, 0.011, n)
    c = 1000 * np.exp(np.cumsum(gap + body))
    o = c / np.exp(body)                                  # open = yesterday's close x gap, close = open x body
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.005, n)))
    l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.005, n)))
    return o, h, l, c


def test_turtle_breakout_fill_at_level_or_gap_open():
    n = 80
    o = np.full(n, 100.0); h = np.full(n, 101.0); l = np.full(n, 99.0); c = np.full(n, 100.0)
    o[70], h[70], l[70], c[70] = 100.0, 103.0, 100.0, 102.5      # breaks the 20-day high 101
    o[71:], h[71:], l[71:], c[71:] = 102.5, 103.0, 102.0, 102.5
    tr, expo, mtm = D.turtle(o, h, l, c, 20, 10, 2.0, 1, False)
    assert tr.empty and expo[70] == 1 and np.isclose(mtm[70], 1.5)   # filled at 101, closed 102.5
    o[70], h[70], l[70], c[70] = 105.0, 106.0, 104.5, 105.5      # gap above
    tr, expo, mtm = D.turtle(o, h, l, c, 20, 10, 2.0, 1, False)
    assert np.isclose(mtm[70], 0.5)                               # filled at the open 105, closed 105.5


def test_turtle_down_day_after_entry_can_stop_up_day_low_first_cannot():
    n = 80
    o = np.full(n, 100.0); h = np.full(n, 100.5); l = np.full(n, 99.5); c = np.full(n, 100.0)
    l[50:60] = 95.0                                              # 20-day low 95, 10-day low 99.5
    # Up day: low 97 happens BEFORE the breakout -> not stopped
    o[70], h[70], l[70], c[70] = 99.0, 101.0, 97.0, 100.8
    o[71:], h[71:], l[71:], c[71:] = 100.8, 101.0, 100.6, 100.8
    tr, expo, _ = D.turtle(o, h, l, c, 20, 10, 2.0, 1, False)
    assert expo[70] == 1
    # down day: open 100, high 101 (entry at 100.5), then low 97 -> stopped at the 10-day low 99.5 first
    o[70], h[70], l[70], c[70] = 100.2, 101.0, 97.0, 97.5
    tr, expo, _ = D.turtle(o, h, l, c, 20, 10, 2.0, 1, False)
    assert expo[70] == 0 and len(tr) == 1 and tr.exit[0] == 99.5


def test_turtle_channel_exit_and_no_lookahead():
    o, h, l, c = _ohlc(400, 3)
    tr, expo, mtm = D.turtle(o, h, l, c, 20, 10, 2.0, 4, True)
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    o2[300:] *= 1.5; h2[300:] *= 1.5; l2[300:] *= 1.5; c2[300:] *= 1.5
    tr2, expo2, _ = D.turtle(o2, h2, l2, c2, 20, 10, 2.0, 4, True)
    assert np.array_equal(expo[:300], expo2[:300])
    assert (tr.units if "units" in tr else True)
    assert len(tr) > 0 and (tr.xi >= tr.ei).all()


def test_turtle_random_walk_no_edge():
    tot, ts = [], []
    for s in range(8):
        o, h, l, c = _ohlc(2500, 100 + s)
        for args in ((20, 10, 2.0, 4, True), (55, 20, 2.0, 4, False)):
            tr, expo, mtm = D.turtle(o, h, l, c, *args)
            ts.append((tr.side * (tr.exit - tr.entry) / tr.entry).to_numpy())
    r = np.concatenate(ts)
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    assert abs(t) < 3.0, t


def test_trend_random_walk_no_edge():
    out = []
    for s in range(10):
        rng = np.random.default_rng(s)
        dates = pd.bdate_range("1990-01-01", periods=3000).values
        c = 1000 * np.exp(np.cumsum(rng.normal(0, 0.012, 3000)))
        w, f = D.trend_positions(dates, c, "monthly", 60, False)
        out.append(D.exposure_pnl(w, c, 0.0)[300:])
    p = np.concatenate(out)
    t = p.mean() / (p.std(ddof=1) / np.sqrt(len(p)))
    assert abs(t) < 3.0, t
