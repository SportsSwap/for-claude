"""Bot A idea 1, late-day momentum (results/research_bots/bot_a/late_day_momentum/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "bot_a"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import late_day_momentum as L  # noqa: E402
import lab_checks as lc  # noqa: E402

NY = "America/New_York"


def day(date, base, moves=None, drop=()):
    """09:30-16:00 minutes flat at `base`; moves = {"HH:MM": close} sets that minute's close (and later minutes'
    prices until the next move)."""
    idx = pd.date_range(f"{date} 09:30", f"{date} 16:00", freq="1min", tz=NY, inclusive="left")
    p, rows = base, []
    for t in idx:
        hm = t.strftime("%H:%M")
        o = p
        if moves and hm in moves:
            p = moves[hm]
        if hm in drop:
            continue
        rows.append((t.tz_convert("UTC"), o, max(o, p), min(o, p), p))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close"])


def frame(days):
    return pd.concat(days, ignore_index=True)


def test_buy_at_1530_price_after_up_day_exit_at_1600():
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"11:00": 101.0, "15:45": 103.0})])
    g = L.Grid(m)
    tr = L.trades(g, "15:30", 0.0)
    assert len(tr) == 1
    t = tr.iloc[0]
    assert t.side == 1 and t.entry == 101.0 and t.exit == 103.0


def test_price_at_T_is_the_close_of_the_minute_before_T():
    # the 15:29 bar closes at 102 -> that is the 15:30 price; a move inside the 15:30 bar is after entry
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"15:29": 102.0, "15:30": 90.0})])
    t = L.trades(L.Grid(m), "15:30", 0.0).iloc[0]
    assert t.entry == 102.0 and t.side == 1 and t.exit == 90.0


def test_sell_after_down_day_and_1500_version():
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"10:00": 98.0, "15:30": 97.0})])
    t = L.trades(L.Grid(m), "15:00", 0.0).iloc[0]
    assert t.side == -1 and t.entry == 98.0 and t.exit == 97.0


def test_threshold_uses_only_past_sigma():
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2024-01-02", periods=30)
    closes = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates))))
    days = [day(d.date().isoformat(), float(c)) for d, c in zip(dates, closes)]
    g = L.Grid(frame(days))
    sig = g.sigma.copy()
    # change the LAST day's close: its own sigma must not change
    days[-1] = day(dates[-1].date().isoformat(), float(closes[-1]) * 1.5)
    g2 = L.Grid(frame(days))
    assert np.isnan(sig[:21]).all()                     # day i needs the 20 returns up to day i-1's close
    np.testing.assert_allclose(sig[21:], g2.sigma[21:])
    r = closes[1:] / closes[:-1] - 1                    # r[j]: day j -> day j+1
    np.testing.assert_allclose(sig[21], np.std(r[:20], ddof=1))
    np.testing.assert_allclose(sig[29], np.std(r[8:28], ddof=1))


def test_small_move_below_threshold_is_skipped():
    rng = np.random.default_rng(2)
    dates = pd.bdate_range("2024-01-02", periods=25)
    closes = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, len(dates))))   # sigma about 2%
    days = [day(d.date().isoformat(), float(c)) for d, c in zip(dates[:-1], closes[:-1])]
    last = float(closes[-2])
    days.append(day(dates[-1].date().isoformat(), last, {"12:00": last * 1.005}))   # +0.5% << 1 sigma
    g = L.Grid(frame(days))
    assert len(L.trades(g, "15:30", 1.0)) == 0
    assert len(L.trades(g, "15:30", 0.0)[lambda x: x.day == g.days[-1]]) == 1


def test_day_without_the_1559_bar_is_not_used():
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"11:00": 101.0}, drop=("15:59",))])
    assert len(L.Grid(m).days) == 1


def test_random_walk_has_no_edge():
    m = lc.random_walk_bars(2500, seed=7, session="rth")
    g = L.Grid(m)
    for T in L.TIMES:
        for gg in L.GS:
            tr = L.trades(g, T, gg)
            r = tr.side * (tr.exit / tr.entry - 1)
            t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
            assert abs(t) < 3.0, (T, gg, t)
