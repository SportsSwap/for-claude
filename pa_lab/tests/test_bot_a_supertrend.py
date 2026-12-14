"""Bot A Supertrend runner (Job 1 + idea 3): unchanged lab rule on any session's bars."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "bot_a"))
sys.path.insert(0, str(ROOT / "scripts" / "strategy_search"))
sys.path.insert(0, str(ROOT / "scripts"))
import supertrend_any as S  # noqa: E402
import common as C  # noqa: E402
import engine as E  # noqa: E402
import run_r5 as R5  # noqa: E402
import lab_checks as lc  # noqa: E402


def test_trades_from_pos_handles_signal_exit_flip_and_stop():
    c = np.array([100, 101, 102, 103, 104, 105, 106, 107.0])
    day = np.array([1, 1, 1, 1, 1, 1, 1, 1])
    pos = np.array([0, 1, 1, 0, -1, -1, 1, 0.0])
    xpx = np.full(8, np.nan)
    tr = S.trades_from_pos(c, pos, xpx, day)
    # long 101 -> 103 (exit at bar 3 close), short 104 -> 106 (flip at bar 6 close), long 106 -> 107
    assert tr[["side", "entry", "exit"]].values.tolist() == [[1, 101, 103], [-1, 104, 106], [1, 106, 107]]


def test_trades_from_pos_stop_then_reentry_same_bar():
    c = np.array([100, 101, 99, 98.0])
    day = np.ones(4, int)
    pos = np.array([0, 1, -1, 0.0])
    xpx = np.array([np.nan, np.nan, 99.5, np.nan])   # long stopped at 99.5 inside bar 2, short opened at its close
    tr = S.trades_from_pos(c, pos, xpx, day)
    assert tr[["side", "entry", "exit"]].values.tolist() == [[1, 101, 99.5], [-1, 99, 98]]


def rw_bars(tf, n_days=400, seed=3):
    m = lc.random_walk_bars(n_days, seed=seed, session="rth")
    return C.agg_bars(C.session_minutes(m, C.NY, 570, 960), tf)


def test_same_positions_as_the_lab_round5_family_on_15m():
    b = rw_bars(15)
    d = E.Data(b, "stock", "15m")
    lab_pos, lab_x = E.FAMILIES["I2_supertrend"][0](d, mult=3.0, filt="ema200", dir="both", stop=1.0, tgt="signal")
    pos, x = S.positions(b)
    np.testing.assert_array_equal(pos, lab_pos)
    np.testing.assert_array_equal(np.isnan(x), np.isnan(lab_x))
    np.testing.assert_allclose(x[~np.isnan(x)], lab_x[~np.isnan(lab_x)])


def test_trade_list_matches_engine_daily_pnl_at_zero_cost():
    for tf in (10, 15, 30):
        b = rw_bars(tf)
        pos, x = S.positions(b)
        d = E.Data(b, "stock", f"{tf}m")
        pnl, ntr = E.run(d.c, pos, x, d.dayidx, len(d.udays), 0.0)
        tr = S.trades_from_pos(d.c, pos, x, d.day)
        ours = C.daily_pnl(tr, d.udays, pct=0.0)
        assert len(tr) == ntr
        # engine compounds bar by bar inside a trade; trade-level % differs slightly, sums must be close
        assert abs(ours.sum() - pnl.sum()) < 0.05 * max(1.0, np.abs(pnl).sum())


def test_flat_at_the_session_close():
    b = rw_bars(20)
    pos, _ = S.positions(b)
    last = np.r_[b.day.to_numpy()[1:] != b.day.to_numpy()[:-1], True]
    assert (pos[last] == 0).all()


def test_no_entries_after_4h15m():
    b = rw_bars(10)
    pos, _ = S.positions(b)
    prev = np.r_[0.0, pos[:-1]]
    newday = np.r_[True, b.day.to_numpy()[1:] != b.day.to_numpy()[:-1]]
    opened = (pos != 0) & ((prev != pos)) & ~newday
    assert (b.k.to_numpy()[opened] < 270).all()


def test_random_walk_has_no_edge():
    for tf in (10, 15, 20, 30):
        b = rw_bars(tf, n_days=2000, seed=5)
        pos, x = S.positions(b)
        tr = S.trades_from_pos(b.c.to_numpy(float), pos, x, b.day.to_numpy())
        r = tr.side * (tr.exit / tr.entry - 1)
        t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
        assert abs(t) < 3.0, (tf, t)
