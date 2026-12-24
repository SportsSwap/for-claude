"""Round 8 tester t2 (gold sessions): fill rules of the generic order engine (strict and TradingView way)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t2"))
import r8t2_engine as E  # noqa: E402

NAN = np.nan


def bars(rows):
    a = np.array(rows, float)
    return {"O": a[:, 0], "H": a[:, 1], "L": a[:, 2], "C": a[:, 3], "gap": np.zeros(len(a), bool)}


def one(G, mode="strict", **kw):
    spec = E.spec(1, **kw)
    t = E.simulate(G, spec, mode=mode, tick=0.1)
    return t


def test_market_entry_time_exit():
    G = bars([[100, 101, 99, 100], [100, 102, 99, 101], [101, 103, 100, 102], [102, 104, 101, 103]])
    t = one(G, kind=0, side=1, a=0, b=0, x=3)
    assert len(t["ep"]) == 1 and t["ep"][0] == 100 and t["xp"][0] == 103 and t["xk"][0] == 0 and t["ei"][0] == 0


def test_stop_touch_and_gap_through():
    G = bars([[100, 100, 100, 100], [100, 100.5, 98.9, 99.5], [99.5, 99.6, 99, 99]])
    t = one(G, kind=0, side=1, a=0, b=0, x=2, sdist=1.0)        # stop 99.0, low 98.9 touches -> fill 99.0
    assert t["xp"][0] == pytest.approx(99.0) and t["xk"][0] == 1
    G = bars([[100, 100, 100, 100], [98.0, 98.5, 97.5, 98.2], [98, 99, 97, 98]])
    t = one(G, kind=0, side=1, a=0, b=0, x=2, sdist=1.0)        # opens through the stop -> fill at the open 98.0
    assert t["xp"][0] == pytest.approx(98.0)


def test_target_needs_trade_through_strict_touch_tv():
    G = bars([[100, 100, 100, 100], [100, 102.0, 99.5, 101.0], [101, 101.5, 100.5, 101]])
    kw = dict(kind=0, side=1, a=0, b=0, x=2, sdist=1.0, tR=2.0)  # target 102.0, high exactly 102.0
    t = one(G, **kw)
    assert t["xk"][0] == 0 and t["xp"][0] == 101            # strict: a touch is not a fill
    t = one(G, mode="tv", **kw)
    assert t["xk"][0] == 2 and t["xp"][0] == pytest.approx(102.0)
    G2 = bars([[100, 100, 100, 100], [100, 102.1, 99.5, 101.0], [101, 101, 101, 101]])
    t = one(G2, **kw)
    assert t["xk"][0] == 2 and t["xp"][0] == pytest.approx(102.0)


def test_both_hit_strict_stop_first_tv_path_order():
    # bar 1 hits stop 99 and target 102.1+; open 101.8 is nearer the high -> TV walks O-H-L-C: target first
    G = bars([[100, 100, 100, 100], [101.8, 102.5, 98.5, 99.0], [99, 99, 99, 99]])
    kw = dict(kind=0, side=1, a=0, b=0, x=2, sdist=1.0, tR=2.0)
    assert one(G, **kw)["xp"][0] == pytest.approx(99.0)
    assert one(G, mode="tv", **kw)["xp"][0] == pytest.approx(102.0)
    # open nearer the low -> O-L-H-C: stop first in TV too
    G = bars([[100, 100, 100, 100], [99.2, 102.5, 98.5, 99.0], [99, 99, 99, 99]])
    assert one(G, mode="tv", **kw)["xp"][0] == pytest.approx(99.0)


def test_stop_entry_oco_gap_and_entry_bar_stop():
    # buy stop 101, sell stop 99, stop = other side (abs). Bar 1 opens 101.5 -> long at 101.5, same bar low 98.8
    # reaches the stop 99 -> stopped in the entry bar (strict worst case)
    G = bars([[100, 100.5, 99.5, 100], [101.5, 101.8, 98.8, 99.2], [99, 99, 99, 99]])
    t = one(G, kind=1, a=1, b=2, x=2, lu=101.0, ls=99.0, sabs_l=99.0, sabs_s=101.0)
    assert t["side"][0] == 1 and t["ep"][0] == pytest.approx(101.5) and t["xp"][0] == pytest.approx(99.0)
    assert len(t["ep"]) == 1


def test_oco_both_sides_one_bar_nearer_open_first():
    G = bars([[100, 100, 100, 100], [99.4, 101.2, 98.9, 100.0], [100, 100, 100, 100]])
    t = one(G, kind=1, a=1, b=2, x=2, lu=101.0, ls=99.0, sabs_l=99.0, sabs_s=101.0)
    assert t["side"][0] == -1 and t["ep"][0] == pytest.approx(99.0)     # 99 is nearer the open 99.4
    assert t["xp"][0] == pytest.approx(101.0)                           # strict: stopped in the entry bar


def test_two_trades_opposite_side_after_first_ends():
    G = bars([[100, 100, 100, 100], [100.5, 101.3, 100.4, 101.0], [100.9, 101.0, 99.3, 99.4],
              [99.4, 99.5, 98.7, 98.8], [98.8, 98.9, 98.0, 98.1]])
    kw = dict(kind=1, a=1, b=4, x=4, lu=101.0, ls=99.0, sdist=1.5)
    t = one(G, two=True, **kw)        # long at 101, stopped at 99.5 in bar 2; short 99.0 fills in bar 3 (next bar)
    assert list(t["side"]) == [1, -1] and t["xp"][0] == pytest.approx(99.5) and t["ep"][1] == pytest.approx(99.0)
    t1 = one(G, two=False, **kw)
    assert len(t1["side"]) == 1


def test_limit_entry_trade_through():
    G = bars([[100, 100, 100, 100], [99.6, 99.8, 99.0, 99.5], [99.5, 99.6, 98.85, 99.0], [99, 100, 99, 100]])
    t = one(G, kind=2, a=1, b=3, x=3, lu=99.0)       # needs a trade at 98.9 or lower: bar 2
    assert t["ei"][0] == 2 and t["ep"][0] == pytest.approx(99.0) and t["xp"][0] == 100
    t = one(G, mode="tv", kind=2, a=1, b=3, x=3, lu=99.0)
    assert t["ei"][0] == 1


def test_close_beyond_entry_every_step():
    # checks at a+4, a+9 (5-minute candle closes); first close above 101 at bar 9
    rows = [[100, 100.5, 99.5, 100]] * 4 + [[100, 101.4, 100, 100.9]] + [[100.9, 101, 100.5, 100.8]] * 4 + \
           [[100.8, 101.6, 100.7, 101.5]] + [[101.5, 102, 101, 101.8]] * 3
    G = bars(rows)
    t = one(G, kind=3, a=0, b=12, x=12, lu=101.0, ls=99.0, step=5)
    assert t["ei"][0] == 9 and t["ep"][0] == pytest.approx(101.5) and t["xp"][0] == pytest.approx(101.8)


def test_break_even_and_trail():
    # long 100, stop 99 (R=1); bar1 high 100.6 -> BE (0.5R) from bar 2; bar 2 low 99.9 -> out at 100
    G = bars([[100, 100, 100, 100], [100.1, 100.6, 100.0, 100.5], [100.4, 100.5, 99.9, 100.0], [100, 100, 100, 100]])
    t = one(G, kind=0, side=1, a=0, b=0, x=3, sdist=1.0, beR=0.5)
    assert t["xp"][0] == pytest.approx(100.0) and t["xk"][0] == 1
    # trail: best 101.6 -> floor(1.6/0.5)=3 -> stop 100 + 1.5 - 1.0 = 100.5
    G = bars([[100, 100, 100, 100], [100.1, 101.6, 100.0, 101.0], [101, 101.1, 100.4, 100.6], [100.6, 101, 100, 100.2]])
    t = one(G, kind=0, side=1, a=0, b=0, x=3, sdist=1.0, beR=0.5, trR=1.0, trS=0.5)
    assert t["xp"][0] == pytest.approx(100.5)


def test_short_side_mirror():
    G = bars([[100, 100, 100, 100], [99.9, 101.05, 99.5, 100.2], [100.2, 100.3, 97.9, 98.0], [98, 98, 98, 98]])
    t = one(G, kind=0, side=-1, a=0, b=0, x=3, sdist=1.0, tR=2.0)   # stop 101 touched at 101.05 in bar 1
    assert t["xp"][0] == pytest.approx(101.0) and t["side"][0] == -1


def test_abs_target_ignored_when_wrong_side_and_gap_close():
    G = bars([[100, 100, 100, 100], [100, 100.5, 99.5, 100], [100, 100.2, 99.9, 100.1], [104, 105, 103, 104]])
    G["gap"][3] = True
    t = one(G, kind=0, side=1, a=0, b=0, x=3, tabs_l=99.0)           # target below entry -> no target
    assert t["xk"][0] == 3 and t["xp"][0] == pytest.approx(100.1)    # closed at the last close before the gap


def test_net_points_costs():
    t = {"side": np.array([1, -1]), "ep": np.array([100.0, 200.0]), "xp": np.array([101.0, 199.0]),
         "ek": np.array([0, 1]), "xk": np.array([0, 2])}
    g = E.gross(t)
    assert np.allclose(g, [1.0, 1.0])
    assert np.allclose(E.net(t, "real"), [1 - 0.324, 1 - 0.324])
    assert np.allclose(E.net(t, "bad"), [1 - 0.324 - 0.4, 1 - 0.324 - 0.2])   # target exit is not a bad fill
    assert np.allclose(E.net(t, "pct02"), [1 - 0.02, 1 - 0.04])
