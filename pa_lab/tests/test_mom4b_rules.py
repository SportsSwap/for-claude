"""Momentum 4, tester mom4b (M08 new high + wide trail, M09 Clenow, M10 Trend Intensity): hand cases for every
formula, the next-open simulator, no look-ahead (truncation), and a random walk with no edge.
Declaration: results/research_bots/momentum4/DECLARATION.md (mom4b addendum)."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum4"))
import mom4b_rules as R  # noqa: E402
import mom4b_sim as S  # noqa: E402


def walk(n, seed=0, sig=0.01, drift=0.0):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(drift, sig, n)))
    o = np.r_[c[0], c[:-1]] * np.exp(rng.normal(0, sig / 4, n))
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, sig / 2, n)))
    l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, sig / 2, n)))
    return o, h, l, c


# ------------------------------------------------------------------ small helpers
def test_scaled_round_half_up():
    assert R.scaled(21, 0.5) == 11 and R.scaled(90, 0.5) == 45 and R.scaled(10, 0.5) == 5
    assert R.scaled(252, 2) == 504 and R.scaled(1, 0.5) == 1 and R.scaled(25, 0.5) == 13


def test_round_half_up():
    assert list(S.round_half_up([0.49, 0.5, 1.5, 2.49, -0.5, -1.5, 0.0])) == [0, 1, 2, 2, -1, -2, 0]


def test_sma_highest():
    x = np.array([1.0, 3, 2, 5, 4])
    assert np.allclose(R.sma(x, 3)[2:], [2, 10 / 3, 11 / 3]) and np.isnan(R.sma(x, 3)[1])
    assert list(R.highest(x, 2)[1:]) == [3, 3, 5, 5]


def test_atr_wilder_hand():
    h = np.array([10.0, 12, 11, 13]); l = np.array([9.0, 10, 9, 11]); c = np.array([9.5, 11, 10, 12])
    a = R.atr_wilder(h, l, c, 2)
    # TR: 1, max(2, 2.5, 0.5)=2.5, max(2, 0, 2)=2, max(2, 3, 1)=3
    assert np.isnan(a[0]) and a[1] == pytest.approx(1.75)
    assert a[2] == pytest.approx((1.75 + 2) / 2) and a[3] == pytest.approx((1.875 + 3) / 2)


def test_linreg_matches_polyfit():
    _, _, _, c = walk(200, 1)
    s, r2 = R.linreg_log(c, 30)
    for t in (29, 77, 199):
        y = np.log(c[t - 29:t + 1]); x = np.arange(30)
        b = np.polyfit(x, y, 1)[0]
        assert s[t] == pytest.approx(b, rel=1e-9)
        assert r2[t] == pytest.approx(np.corrcoef(x, y)[0, 1] ** 2, rel=1e-9)
    assert np.isnan(s[28])


def test_big_move_hand_and_skip():
    c = 100 * np.exp(np.cumsum(np.r_[0, np.tile([0.01, -0.01], 15)]))
    big, ready = R.big_move(c, 10, 4.0, np.zeros(len(c), bool))
    assert not big[10:].any() and ready[10] and not ready[9]
    c2 = c.copy(); c2[15:] *= 1.5                        # one huge return into bar 15
    big2, _ = R.big_move(c2, 10, 2.5, np.zeros(len(c), bool))
    assert big2[15] and big2[24] and not big2[25] and not big2[14]
    skip = np.zeros(len(c), bool); skip[15] = True        # the same move across a data hole is left out
    big3, _ = R.big_move(c2, 10, 2.5, skip)
    assert not big3[15:].any()


def test_tii_hand():
    c = np.array([1.0, 2, 3, 2, 1])
    x = R.tii(c, 2, 2)
    # SMA2: nan, 1.5, 2.5, 2.5, 1.5 -> dev: ., .5, .5, -.5, -.5 ; window 2
    assert np.isnan(x[1]) and x[2] == pytest.approx(100) and x[3] == pytest.approx(50) and x[4] == pytest.approx(0)
    assert R.tii(np.ones(6), 2, 2)[5] == 50.0


# ------------------------------------------------------------------ rule state machines
def test_m08_hand():
    c = np.array([10.0, 11, 12, 11.5, 13, 9, 8, 14])
    hi = R.highest(c, 3)
    a = np.full(len(c), 0.3)
    w = R._m08(c, hi, a, 10.0)              # trail = 3 points below the highest close since entry
    # bar2: 12 is 3-bar high -> in; top 12 -> 13 at bar 4; bar 5: 9 < 13 - 3 = 10 -> out; bar 7: 14 new high -> in
    assert list(w) == [0, 0, 1, 1, 1, 0, 0, 1]


def test_m09_state_machine():
    c = np.array([10.0, 11, 9, 12, 12, 8])
    ma = np.full(6, 10.0)
    score = np.array([0.1, 0.1, 0.1, 0.1, -0.1, -0.1])
    r2 = np.array([0.1, 0.4, 0.4, 0.8, 0.8, 0.6])
    big = np.array([False, False, False, False, False, False])
    ready = np.ones(6, bool)
    w = R._m09(c, ma, score, r2, big, ready, False)
    # bar0: c=10 not > 10 -> flat; bar1 long R2 .4 -> .8; bar2 c<ma -> out; bar3 in (1.0); bar4 score<0 -> out
    assert np.allclose(w, [0, 0.8, 0, 1.0, 0, 0])
    w2 = R._m09(c, ma, score, r2, big, ready, True)
    assert np.allclose(w2, [0, 0.8, 0, 1.0, 0, -1.0])
    big[3] = True
    assert R._m09(c, ma, score, r2, big, ready, False)[3] == 0.0   # a big move blocks the entry
    w3 = R._m09(c, ma, score, np.full(6, 0.05), np.zeros(6, bool), ready, False)
    assert w3[1] == 0.25                                             # weight floor 0.25


def test_m10_state_machine():
    x = np.array([np.nan, 85, 60, 45, 85, 15, 30, 55, 90])
    assert list(R._m10(x, False, 80, 20, 50)) == [0, 1, 1, 0, 1, 0, 0, 0, 1]
    assert list(R._m10(x, True, 80, 20, 50)) == [0, 1, 1, 0, 1, -1, -1, 0, 1]


# ------------------------------------------------------------------ no look-ahead
@pytest.mark.parametrize("rule,ls", [("M08", False), ("M09", False), ("M09", True), ("M10", False), ("M10", True)])
def test_no_lookahead(rule, ls):
    o, h, l, c = walk(900, 3, drift=0.0005)
    B = {"o": o, "h": h, "l": l, "c": c, "skip": np.zeros(900, bool)}
    full = R.weight(rule, B, 0.5, ls, 252.0)
    for cut in (300, 555, 899):
        Bc = {k: v[:cut + 1] for k, v in B.items()}
        assert np.array_equal(R.weight(rule, Bc, 0.5, ls, 252.0), full[:cut + 1])
    v = S.vol(c, "1D")
    for cut in (400, 700):
        assert np.allclose(S.vol(c[:cut + 1], "1D"), v[:cut + 1], equal_nan=True)


# ------------------------------------------------------------------ simulator
def test_sim_hand_next_open_costs_gap():
    o = np.array([100.0, 101, 103, 102, 110, 111])
    c = np.array([100.5, 102, 104, 103, 112, 115])
    gapn = np.array([False, False, False, True, False, False])
    q = np.array([1.0, 2, 2, 2, 0, 0])
    r = S.simulate({"o": o, "c": c, "gapn": gapn}, q, cost_pts=1.0)
    # bar1: buy 1 at open 101 (cost .5) -> 102 : +1 - .5 ; bar2: gap 102->103 x1 = +1, buy 1 more at 103 (.5),
    # 2 x (104-103) = 2 -> 2.5; bar3: gap 2 x (102-104) = -4, 2 x (103-102) = 2, forced close 2 at 103 (cost 1) -> -3;
    # bar4: flat after the hole (no re-entry from the pre-hole decision); bar5 flat (q[4] = 0).
    assert np.allclose(r["pnl"], [0, 0.5, 2.5, -3, 0, 0])
    assert np.allclose(r["held"], [0, 1, 2, 2, 0, 0]) and np.allclose(r["hend"], [0, 1, 2, 0, 0, 0])
    assert np.allclose(r["chg"], [0, 1, 1, 2, 0, 0])
    assert len(r["e_net"]) == 1 and r["e_net"][0] == pytest.approx(0.0) and r["e_max"][0] == 2


def test_sim_flip_and_end():
    o = np.array([10.0, 10, 11, 12]); c = np.array([10.0, 11, 12, 13])
    r = S.simulate({"o": o, "c": c, "gapn": np.zeros(4, bool)}, np.array([1.0, -1, -1, 0]), cost_pts=0.0)
    # bar1 long 10->11 +1; bar2 gap +0, flip to short at 11: -1; bar3 gap -1 (11?) : short 1 from 12 close to 12 open 0,
    # 12 -> 13 short -1, then flat (q[2] = -1 holds bar 3, last bar forced close)
    assert np.allclose(r["pnl"], [0, 1, -1, -1])
    assert list(r["e_side"]) == [1, -1] and np.allclose(r["e_net"], [1, -2])


def test_pct_cost():
    o = np.array([100.0, 200]); c = np.array([100.0, 200])
    r = S.simulate({"o": o, "c": c, "gapn": np.zeros(2, bool)}, np.array([1.0, 1]), pct=0.0002)
    assert r["pnl"][1] == pytest.approx(-200 * 0.0001 * 2)    # in at 200 open, forced out at 200 close


def test_splice_constant():
    y = pd.DataFrame({"day": [1, 2], "o": [50.0, 51], "h": [52.0, 53], "l": [49.0, 50], "c": [51.0, 52]})
    d = pd.DataFrame({"day": [3, 4], "o": [104.0, 105], "h": [106.0, 107], "l": [103.0, 104], "c": [105.0, 106],
                      "t_close": [0, 86400 * 10 ** 9]})
    W, nW = S.splice(y, d)
    assert nW == 2 and W["c"][1] == pytest.approx(104.0) and W["c"][2] == 105.0


# ------------------------------------------------------------------ random walk: no edge
@pytest.mark.parametrize("rule,ls", [("M08", False), ("M09", True), ("M10", True)])
def test_random_walk_no_edge(rule, ls):
    shs = []
    for seed in range(12):
        o, h, l, c = walk(2500, 100 + seed, sig=0.012)
        B = {"o": o, "h": h, "l": l, "c": c, "skip": np.zeros(len(c), bool),
             "gapn": np.zeros(len(c), bool)}
        w = R.weight(rule, B, 1.0, ls, 252.0)
        q = S.round_half_up(S.exposure(w, S.vol(c, "1D")))
        r = S.simulate(B, q, cost_pts=0.0)
        shs.append(S.sharpe(r["pnl"][600:] / np.r_[o[0], c[:-1]][600:]))
    assert abs(np.mean(shs)) < 0.25


# ------------------------------------------------------------------ Pine port check (the vol used in candidate.pine)
def pine_vol(c, span, bpy):
    """Plain-loop copy of the Pine code: EW mean / variance (West recursion), bias factor (2 - a) / (2 - 2a),
    nothing until `span` returns exist (pandas min_periods)."""
    a = 2.0 / (span + 1)
    out = np.full(len(c), np.nan)
    m = vb = None
    cnt = 0
    for t in range(1, len(c)):
        r = c[t] / c[t - 1] - 1
        if m is None:
            m, vb = r, 0.0
        else:
            d = r - m
            m += a * d
            vb = (1 - a) * (vb + a * d * d)
        cnt += 1
        if cnt >= span:
            out[t] = math.sqrt(vb * (2 - a) / (2 - 2 * a)) * math.sqrt(bpy)
    return out


def test_pine_vol_matches_thread_ewvol():
    import mom4_rules as TR
    _, _, _, c = walk(1500, 9)
    raw = TR.ewvol(pd.DataFrame({"Close": c}), span=35, bpy=1e12)   # huge bpy: the floor window never fills
    pv = pine_vol(c, 35, 1e12)
    assert np.allclose(pv[300:], raw.to_numpy()[300:], rtol=1e-6)
