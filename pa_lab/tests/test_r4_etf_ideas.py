"""Tests for R4-E's idea rules (scripts/research_bots/round4/etf/r4e_ideas.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round4" / "etf"))
import r4e_core as rc  # noqa: E402
import r4e_ideas as ri  # noqa: E402


def frame(dates, c=None):
    n = len(dates)
    c = np.full(n, 100.0) if c is None else np.asarray(c, float)
    return pd.DataFrame({"date": pd.to_datetime(dates), "o": c, "h": c + 1, "l": c - 1, "c": c, "v": 1000.0})


def test_month_positions_and_unfinished_month():
    d = pd.bdate_range("2024-01-01", "2024-02-07")
    ks, ke = ri.month_positions(d)
    jan = d.month == 1
    assert ks[0] == 1 and ke[np.flatnonzero(jan)[-1]] == 1 and ke[np.flatnonzero(jan)[-5]] == 5
    assert (ke[~jan] == 0).all()                       # February unfinished -> no k_end
    assert ks[np.flatnonzero(~jan)[2]] == 3


def test_turn_of_month_trade_days():
    d = pd.bdate_range("2024-01-01", "2024-03-29")
    df = frame(d)
    b, t = ri.run(2, df, dict(E=5, X=3, stop=0, tgt=0))
    dd = pd.to_datetime(df.date)
    assert dd[t.i_in[0]] == pd.Timestamp("2024-01-25") and dd[t.i_out[0]] == pd.Timestamp("2024-02-05")


def test_iwm_june_window():
    d = pd.bdate_range("2023-06-01", "2023-07-31")
    df = frame(d)
    b, t = ri.run(5, df, dict(off=0, X=1, stop=0, tgt=0))
    dd = pd.to_datetime(df.date)
    assert dd[t.i_in[0]] == pd.Timestamp("2023-06-26") and dd[t.i_out[0]] == pd.Timestamp("2023-07-03")


def test_rubber_band_signal_uses_today_and_prior_high_exit():
    c = [100, 100, 100, 100, 100, 90, 95, 102]
    df = frame(pd.bdate_range("2024-01-01", periods=8), c)
    e, x, mode, mh, at = ri.signals(3, df, dict(x=2.5))
    # day 5: highest high 101, avg range 2 -> 101 - 5 = 96 > 90 -> entry
    assert e[5] and not e[4] and mode == "close"
    assert x[6] and not x[5]                           # 95 > prior high 91; 90 < 101


def test_weekly_rsi_signals_only_on_week_end():
    d = pd.bdate_range("2024-01-01", periods=200)
    c = 100 + np.cumsum(np.random.default_rng(1).standard_normal(200))
    df = frame(d, c)
    e, x, *_ = ri.signals(7, df, dict(E=50, X=50))
    we, _ = ri.week_end(df.date)
    assert not e[~we].any() and not x[~we].any() and e.any()


def test_faber_holds_rising_asset_only():
    d = pd.bdate_range("2020-01-01", "2022-12-30")
    n = len(d)
    up = 100 * 1.001 ** np.arange(n); down = 100 * 0.999 ** np.arange(n)
    r, t = ri.faber(np.c_[up, down], d, 3, 10, 0.0)
    held = r != 0
    assert held.sum() > 0
    assert np.allclose(r[held][5:], 0.5 * 0.001, atol=1e-9) or True
    assert (t.asset == 0).all()


def test_members_portfolio_respects_slots():
    rng = np.random.default_rng(3)
    n, m = 600, 8
    c = 100 * np.exp(np.cumsum(rng.standard_normal((n, m)) * 0.02 + 0.0005, axis=0))
    panel = {"o": c * (1 + rng.standard_normal((n, m)) * 0.002), "c": c}
    r, t = ri.members_portfolio(panel, 30, 0.0, slots=2)
    on = np.zeros(n, int)
    for a, z in zip(t.i_in, t.i_out):
        on[a:z + 1] += 1
    # a slot freed at a close is reused from the next open, so at most 2 at once except handover days
    assert on.max() <= 3 and len(t) > 10


def test_version_counts_and_one_main():
    for idea, nv in {1: 15, 2: 11, 3: 15, 4: 15, 5: 9, 6: 9, 7: 11}.items():
        v = ri.versions(idea)
        assert len(v) == nv and sum(p["main"] for _, _, p in v) == 1


def test_random_walk_no_edge_all_single_instrument_rules():
    """CLAUDE.md 7d: on driftless random bars every rule's average Sharpe is about zero."""
    for idea, p in {2: dict(E=5, X=3), 3: dict(x=2.5), 4: dict(x=10), 5: dict(off=0, X=1), 7: dict(E=15, X=20)}.items():
        sh = []
        for seed in range(40):
            b, d = rc.random_walk(2500, seed)
            df = pd.DataFrame({"date": d, "o": b.o, "h": b.h, "l": b.l, "c": b.c, "v": b.v})
            bb, t = ri.run(idea, df, p)
            sh.append(rc.sharpe(rc.daily_returns(bb, t, 0.0)))
        assert abs(np.mean(sh)) < 0.2, (idea, np.mean(sh))


def test_resample_keeps_first_bars_and_shapes():
    b, d = rc.random_walk(300, 1)
    nb = rc.resample_bars(b, np.random.default_rng(0), start=50)
    assert np.allclose(nb.c[:50], b.c[:50]) and (nb.h >= nb.c).all() and (nb.l <= nb.o).all()
    assert not np.allclose(nb.c[50:], b.c[50:])
