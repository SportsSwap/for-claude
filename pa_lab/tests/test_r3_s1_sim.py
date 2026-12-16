"""R3-S1 simulator: honest fills (CLAUDE.md item 2), exit grid mechanics, one position at a time, daily marks."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import s1_sim as M  # noqa: E402

T = 0.25


def book(bars, per_tf=1, sess=None, rth=None, e20=None, atr=None):
    """bars: list of (o, h, l, c) base bars; tf bars group `per_tf` base bars; default one session per 4 bars."""
    a = np.array(bars, float)
    n = len(a)
    base = pd.DataFrame({"o": a[:, 0], "h": a[:, 1], "l": a[:, 2], "c": a[:, 3],
                         "sess": sess if sess is not None else 738000 + np.arange(n) // 4,
                         "rth": rth if rth is not None else np.ones(n, bool)})
    last_b = np.r_[np.arange(per_tf - 1, n, per_tf)]
    if last_b[-1] != n - 1:
        last_b = np.r_[last_b, n - 1]
    ntf = len(last_b)
    F = {"e20": e20 if e20 is not None else np.full(ntf, np.nan), "atr": atr if atr is not None else np.ones(ntf)}
    return M.Book(base, pd.DataFrame({"last_b": last_b}), F)


def sig(j, sd=1, kind=0, live=0, tstop=5, level=np.nan, cancel=np.nan, stop_bar=np.nan, stop_swing=np.nan, atr=1.0):
    one = lambda x: np.atleast_1d(np.asarray(x, float))
    j = np.atleast_1d(j)
    k = len(j)
    rep = lambda x: np.resize(one(x), k)
    return {"j": j.astype(np.int64), "sd": rep(sd).astype(np.int64), "kind": kind, "live": live, "tstop": tstop,
            "level": rep(level), "cancel": rep(cancel), "stop_bar": rep(stop_bar), "stop_swing": rep(stop_swing),
            "atr": rep(atr)}


P0 = {"target": 0.0, "stop": 0, "be": False, "trail": 0, "tstop": False}


def P(**kw):
    p = dict(P0); p.update(kw); return p


FLAT = (100, 100.5, 99.5, 100)


def test_close_entry_stop_fills_on_touch_at_the_stop():
    b = book([FLAT, (100, 100.5, 99.0, 99.5), FLAT, FLAT])
    t = M.trades(b, sig(0, stop_bar=99.0), P())
    assert len(t) == 1 and t.entry[0] == 100 and t.exit[0] == 99.0 and t.exit_b[0] == 1 and t.reason[0] == "stop"


def test_stop_gapped_through_fills_at_the_open():
    b = book([FLAT, (98.0, 98.5, 97.0, 98.0), FLAT, FLAT])
    t = M.trades(b, sig(0, stop_bar=99.0), P())
    assert t.exit[0] == 98.0


def test_target_needs_to_trade_through_unless_touch_mode():
    b = book([FLAT, (100, 102.0, 99.8, 101), (101, 102.25, 100.5, 102), FLAT])
    # risk 1 (stop 99), 2R target = 102: bar 1 touches 102 exactly, bar 2 trades 1 tick through
    t = M.trades(b, sig(0, stop_bar=99.0), P(target=2.0))
    assert t.exit_b[0] == 2 and t.exit[0] == 102.0 and t.reason[0] == "target"
    t = M.trades(b, sig(0, stop_bar=99.0), P(target=2.0), through=False)
    assert t.exit_b[0] == 1 and t.exit[0] == 102.0


def test_stop_comes_first_when_one_bar_reaches_both():
    b = book([FLAT, (100, 103, 98.5, 101), FLAT, FLAT])
    t = M.trades(b, sig(0, stop_bar=99.0), P(target=1.0))
    assert t.exit[0] == 99.0 and t.reason[0] == "stop"


def test_target_gapped_through_fills_at_the_better_open():
    b = book([FLAT, (103, 104, 102.5, 103.5), FLAT, FLAT])
    t = M.trades(b, sig(0, stop_bar=99.0), P(target=1.0))
    assert t.exit[0] == 103.0


def test_short_mirror():
    b = book([FLAT, (100, 100.5, 98.0, 98.5), (98.5, 101.0, 98.4, 100.8), FLAT])
    t = M.trades(b, sig(0, sd=-1, stop_bar=101.0), P(target=1.0))
    assert t.side[0] == -1 and t.exit[0] == 99.0 and t.exit_b[0] == 1
    t = M.trades(b, sig(0, sd=-1, stop_bar=100.75), P())
    assert t.exit[0] == 100.75 and t.exit_b[0] == 2


def test_atr_and_swing_stops():
    b = book([FLAT, (100, 100.5, 98.4, 99), FLAT, FLAT], atr=np.full(4, 1.0))
    t = M.trades(b, sig(0, stop_bar=99.0, stop_swing=98.0, atr=1.0), P(stop=3))   # 1.5 ATR -> 98.5
    assert t.exit[0] == 98.5 and t.risk[0] == 1.5
    t = M.trades(b, sig(0, stop_bar=99.0, stop_swing=98.0, atr=1.0), P(stop=1))   # swing 98.0 not touched
    assert t.reason[0] == "end"


def test_stop_entry_fills_at_level_or_gap_open_and_pessimistic_same_bar_stop():
    # signal bar 0: buy stop 101, cancel/stop 98.75
    s = sig(0, kind=1, live=3, level=101.0, cancel=98.75, stop_bar=98.75)
    b = book([FLAT, (100, 100.8, 99.5, 100.5), (100.6, 101.5, 100.4, 101.2), FLAT, FLAT, FLAT])
    t = M.trades(b, s, P())
    assert t.entry_b[0] == 2 and t.entry[0] == 101.0
    b = book([FLAT, (101.5, 102, 101.2, 101.8), FLAT, FLAT])
    assert M.trades(b, s, P()).entry[0] == 101.5
    b = book([FLAT, (100, 101.5, 98.5, 99), FLAT, FLAT])                      # fills and stops in the same bar
    t = M.trades(b, s, P())
    assert t.entry_b[0] == 1 and t.exit_b[0] == 1 and t.exit[0] == 98.75


def test_stop_entry_cancelled_expired_or_replaced():
    s = sig(0, kind=1, live=2, level=101.0, cancel=98.75, stop_bar=98.75)
    b = book([FLAT, (100, 100.5, 98.5, 99), (99, 102, 99, 101.5), FLAT])     # cancel first, then would fill
    assert len(M.trades(b, s, P())) == 0
    b = book([FLAT, FLAT, FLAT, (100, 102, 99.9, 101.5)])                     # live 2 bars: bar 3 too late
    assert len(M.trades(b, s, P())) == 0
    s2 = sig([0, 1], kind=1, live=2, level=[101.0, 100.75], cancel=[98.75, 99.25], stop_bar=[98.75, 99.25])
    b = book([FLAT, FLAT, (100.6, 100.9, 100.4, 100.8), FLAT, FLAT])
    t = M.trades(b, s2, P())
    assert len(t) == 1 and t.entry[0] == 100.75 and t.stop0[0] == 99.25     # the newer order replaced the old


def test_session_filter_blocks_stop_fills_outside_cash_hours():
    s = sig(0, kind=1, live=3, level=101.0, cancel=98.75, stop_bar=98.75)
    rth = np.array([True, False, True, True])
    b = book([FLAT, (100, 101.5, 100, 101.2), (101, 101.6, 100.9, 101.3), FLAT], rth=rth)
    t = M.trades(b, s, P(), sess_on=True)
    assert t.entry_b[0] == 2 and t.entry[0] == 101.0
    assert M.trades(b, s, P(), sess_on=False).entry_b[0] == 1


def test_break_even_applies_from_the_next_bar():
    # risk 1 (stop 99); bar 1 reaches 101 (1R) and dips to 99.8 in the same bar -> no exit; bar 2 dips to 99.9
    b = book([FLAT, (100, 101.0, 99.8, 100.5), (100.5, 100.6, 99.9, 100.2), FLAT])
    t = M.trades(b, sig(0, stop_bar=99.0), P(be=True))
    assert t.exit_b[0] == 2 and t.exit[0] == 100.0
    assert M.trades(b, sig(0, stop_bar=99.0), P()).reason[0] == "end"


def test_ema_trail_and_chandelier_update_at_bar_closes():
    e20 = np.array([np.nan, 99.5, 100.5, 100.5, 100.5, 100.5])
    bars = [FLAT, (100, 101, 99.6, 100.8), (100.8, 101.2, 100.3, 101), (101, 101.5, 100.1, 101), FLAT, FLAT]
    t = M.trades(book(bars, e20=e20), sig(0, stop_bar=99.0), P(trail=1))
    # after bar 1 the stop rises to 99.25, after bar 2 to 100.25; bar 3's low 100.1 hits it
    assert t.exit_b[0] == 3 and t.exit[0] == 100.25
    atr = np.full(6, 0.5)
    t = M.trades(book(bars, atr=atr), sig(0, stop_bar=99.0), P(trail=2))
    # highest high after bar 2 = 101.2 -> stop 100.2; bar 3 low 100.1 hits it
    assert t.exit_b[0] == 3 and t.exit[0] == 100.2


def test_trail_and_time_stop_act_only_at_higher_bar_closes():
    # tf bars of 2 base bars; time stop 1 bar after the entry bar -> exit at the close of tf bar 1 = base bar 3
    bars = [FLAT, FLAT, FLAT, (100, 100.5, 99.5, 100.3), FLAT, FLAT]
    t = M.trades(book(bars, per_tf=2), sig(0, tstop=1, stop_bar=99.0), P(tstop=True))
    assert t.entry_b[0] == 1 and t.exit_b[0] == 3 and t.exit[0] == 100.3 and t.reason[0] == "time"


def test_max_hold_is_ten_sessions():
    n = 4 * 12
    bars = [FLAT] * n
    t = M.trades(book(bars), sig(0, stop_bar=90.0), P())
    # entry at the close of base bar 0 (session 0); exit at the close of the last bar of session 9 = bar 39
    assert t.exit_b[0] == 39 and t.reason[0] == "maxhold"


def test_one_position_at_a_time():
    bars = [FLAT, FLAT, FLAT, (100, 100.5, 98.5, 99), FLAT, FLAT]
    t = M.trades(book(bars), sig([0, 1, 4], stop_bar=[99.0, 99.0, 99.0]), P(target=0.0))
    assert list(t.entry_b) == [0, 4]


def test_daily_marks_split_the_trade_and_costs_hit_the_exit_day():
    bars = [FLAT, FLAT, FLAT, (100, 101, 100, 101), (101, 102.5, 101, 102), (102, 103.5, 102, 103), FLAT, FLAT]
    b = book(bars)
    s = sig(0, stop_bar=99.0)
    st = M.version_stats(b, s, P(target=3.0), cost_pts=1.0, periods=np.zeros(2, np.int64))
    daily = M.daily_pnl(b, M.trades(b, s, P(target=3.0)), cost_pts=1.0)
    # session 0: 100 -> 101 (+1%); session 1: 101 -> 103 target fill, minus 1 point cost on 100 = 2% - 1%
    assert np.allclose(daily, [1.0, 1.0])
    assert st[M.col("p1", "sum_real")] == pytest.approx(2.0)
    assert st[M.col("p1", "trades")] == 1


def test_grid_rows_equal_single_runs():
    rng = np.random.default_rng(5)
    n = 400
    c = 100 + np.cumsum(rng.normal(0, 0.5, n))
    o = np.r_[100, c[:-1]]
    h = np.maximum(o, c) + rng.random(n) * 0.5
    l = np.minimum(o, c) - rng.random(n) * 0.5
    b = book(list(zip(o, h, l, c)), per_tf=2, e20=pd.Series(c[1::2]).ewm(span=20).mean().to_numpy(),
             atr=np.full(n // 2, 0.8))
    j = np.arange(5, n // 2 - 5, 7)
    sd = np.where(np.arange(len(j)) % 2 == 0, 1, -1)
    lb = b.tf_last_b[j]
    s = sig(j, sd=sd, kind=1, live=3, level=np.where(sd > 0, h[lb] + T, l[lb] - T),
            cancel=np.where(sd > 0, l[lb] - T, h[lb] + T), stop_bar=np.where(sd > 0, l[lb] - T, h[lb] + T),
            stop_swing=np.where(sd > 0, l[lb] - 1, h[lb] + 1), atr=0.8)
    grid = M.exit_grid()
    per = np.zeros(400, np.int64)
    G = M.grid_stats(b, s, grid, cost_pts=0.1, periods=per)
    for v in (0, 17, 101, len(grid) - 1):
        one = M.version_stats(b, s, M.row_params(grid[v]), cost_pts=0.1, periods=per)
        assert np.allclose(G[v], one, equal_nan=True)


def test_period_columns_split_days_and_p23_combines_p2_p3():
    bars = [FLAT, FLAT, FLAT, (100, 101, 100, 101), (101, 102.5, 101, 102), (102, 103.5, 102, 103), FLAT, FLAT]
    b = book(bars)
    st = M.version_stats(b, sig(0, stop_bar=99.0), P(target=3.0), cost_pts=1.0, periods=np.array([0, 1]))
    assert st[M.col("p1", "sum_real")] == pytest.approx(1.0) and st[M.col("p2", "sum_real")] == pytest.approx(1.0)
    assert st[M.col("p23", "sum_real")] == pytest.approx(1.0) and st[M.col("all", "sum_real")] == pytest.approx(2.0)
    assert st[M.col("p1", "trades")] == 1 and st[M.col("p23", "trades")] == 0 and st[M.col("all", "trades")] == 1
    st = M.version_stats(b, sig(0, stop_bar=99.0), P(target=3.0), cost_pts=1.0, periods=np.array([2, 1]))
    assert st[M.col("p23", "trades")] == 1 and st[M.col("p23", "sum_real")] == pytest.approx(2.0)
