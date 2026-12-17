"""R5-M intraday simulators: fills, timing, random walk (results/research_bots/round5/mnq/*/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round5" / "mnq"))
sys.path.insert(0, str(ROOT / "scripts"))
import r5m_core as core  # noqa: E402
import r5m_intraday as I  # noqa: E402
import lab_checks as lc  # noqa: E402

NY = "America/New_York"


def day(date, base, bars=None):
    """390 flat minutes at base; bars = {k: (o, h, l, c)} overrides minute k (later minutes flat at its close)."""
    idx = pd.date_range(f"{date} 09:30", periods=390, freq="1min", tz=NY)
    rows, p = [], base
    for k, t in enumerate(idx):
        if bars and k in bars:
            o, h, l, c = bars[k]
            p = c
        else:
            o = h = l = c = p
        rows.append((t.tz_convert("UTC"), o, h, l, c, 10.0))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close", "volume"])


def grid(days):
    return core.Grid(pd.concat(days, ignore_index=True))


def test_grid_shape_and_prev():
    g = grid([day("2024-03-04", 100.0), day("2024-03-05", 101.0)])
    assert g.c.shape == (2, 390)
    assert g.prev[1] == 100.0


# ---------------------------------------------------------------- ORB
def orb_day(bars):
    return grid([day("2024-03-04", 100.0, bars)])


def test_orb_A_long_at_0935_open_stop_on_touch():
    b = {0: (100, 101, 99.5, 100.5), 4: (100.5, 100.8, 100.4, 100.8), 5: (100.9, 101, 100.9, 101),
         50: (101, 101, 99.5, 99.6)}
    tr = I.orb_trades(orb_day(b), "A", "full", 10)
    assert len(tr) == 1 and tr.side[0] == 1 and tr.entry[0] == 100.9
    assert tr.exit[0] == 99.5 and tr.xbar[0] == 50          # stop = range low 99.5, filled on the touch


def test_orb_target_needs_trade_through_touch_variant_fills():
    # range 99.5..101, buy at 101 (open bar 5), risk 1.5, 1R target 102.5; bar 60 high exactly 102.5
    b = {0: (100, 101, 99.5, 100.5), 4: (100.5, 100.8, 100.4, 100.8), 5: (101, 101, 101, 101),
         60: (101, 102.5, 101, 102)}
    through = I.orb_trades(orb_day(b), "A", "full", 1)
    touch = I.orb_trades(orb_day(b), "A", "full", 1, touch=True)
    assert through.exit[0] == 102 and through.xbar[0] == 389   # not filled on the touch -> out at 16:00
    assert touch.exit[0] == 102.5


def test_orb_stop_gap_fills_at_open():
    b = {0: (100, 101, 99.5, 100.5), 4: (100.5, 100.8, 100.4, 100.8), 5: (101, 101, 101, 101),
         30: (98, 98, 97.5, 97.8)}
    tr = I.orb_trades(orb_day(b), "A", "full", None)
    assert tr.exit[0] == 98.0


def test_orb_B_breakout_fill_and_same_bar_stop_worst_case():
    b = {0: (100, 101, 99.5, 100.5), 4: (100.5, 100.8, 100.4, 100.8), 20: (100.9, 101.2, 99.4, 99.6)}
    tr = I.orb_trades(orb_day(b), "B", "full", 2)
    assert len(tr) == 0                                      # both ends inside one minute -> no trade
    b[20] = (100.9, 101.2, 100.2, 100.3)
    tr = I.orb_trades(orb_day(b), "B", "half", 2)           # entry 101, half stop 100.25 touched in the entry bar
    assert tr.entry[0] == 101 and tr.exit[0] == 100.25


# ---------------------------------------------------------------- last 30
def test_last30_enters_at_1530_close_exits_1600_and_stop():
    d1 = day("2024-03-04", 100.0)
    d2 = day("2024-03-05", 100.0, {100: (100, 102, 100, 102), 389: (102, 103, 102, 103)})
    tr = I.last30_trades(grid([d1, d2]), 0.0, 0.0)
    assert len(tr) == 1 and tr.side[0] == 1 and tr.entry[0] == 102 and tr.exit[0] == 103
    d2 = day("2024-03-05", 100.0, {100: (100, 102, 100, 102), 370: (102, 102, 101.5, 101.8)})
    tr = I.last30_trades(grid([d1, d2]), 0.0, 0.003)
    assert abs(tr.exit[0] - 102 * 0.997) < 1e-9


def test_last30_price_at_1530_not_later():
    d1 = day("2024-03-04", 100.0)
    d2 = day("2024-03-05", 100.0, {360: (100, 101, 100, 101)})   # moves only AFTER 15:30
    tr = I.last30_trades(grid([d1, d2]), 0.0, 0.0)
    assert len(tr) == 0


# ---------------------------------------------------------------- noise area
def test_noise_uses_prior_days_only_and_enters_at_check_close():
    days = [day(f"2024-02-{x:02d}", 100.0, {200: (100, 100.5, 99.5, 100.2)}) for x in range(5, 24) if
            pd.Timestamp(f"2024-02-{x:02d}").weekday() < 5]
    days.append(day("2024-02-26", 100.0, {40: (100, 101, 100, 101)}))
    g = grid(days)
    sig = I.noise_sigma(g, 5)
    assert np.isnan(sig[4]).all() and np.isfinite(sig[5]).all()
    tr = I.noise_trades(g, sig, 1.0, "check")
    last = tr[tr.day == g.days[-1]]
    assert len(last) == 1 and last.side.iloc[0] == 1 and last.ebar.iloc[0] == 59 and last.entry.iloc[0] == 101


# ---------------------------------------------------------------- random walk: no edge
def _rw_grid(n=600, seed=1):
    m = lc.random_walk_bars(n, seed=seed, session="rth")
    return core.Grid(m)


def test_random_walk_no_edge_all_three():
    g = _rw_grid()
    res = []
    sig = I.noise_sigma(g, 14)
    for tr in (I.noise_trades(g, sig, 1.0, "check"), I.noise_trades(g, sig, 1.0, "resting"),
               I.last30_trades(g, 0.0, 0.0), I.orb_trades(g, "A", "full", 10), I.orb_trades(g, "B", "full", 2)):
        r = core.trade_pct(tr)
        t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
        res.append(t)
    assert all(abs(t) < 3.0 for t in res), res
