"""Momentum 4 shared helpers (scripts/research_bots/momentum4/mom4_core.py): contracts from exposure, the
exposure -> contracts backtester (decide at the close, fill at the next open, half a round trip per contract changed,
flat before a data hole, flat at the end), daily sums, bars, warm-up splice, shuffles, day-shift placebo."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum4"))
import mom4_core as C  # noqa: E402


# ------------------------------------------------------------------ contracts
def test_contracts_round_half_up_and_long_only():
    e = np.array([0.49, 0.5, 1.49, 1.5, 2.0, -0.6, np.nan])
    assert list(C.to_contracts(e, 1, long_only=True)) == [0, 1, 1, 2, 2, 0, 0]
    assert list(C.to_contracts(e, 1, long_only=False)) == [0, 1, 1, 2, 2, -1, 0]
    assert list(C.to_contracts(np.array([0.31, 0.29, 2.0]), 5)) == [2, 1, 10]


# ------------------------------------------------------------------ backtester, by hand
def test_backtest_hand_case():
    o = np.array([100, 101, 103, 102, 105.0]); c = np.array([100.5, 102, 104, 101, 106.0])
    q = np.array([1, 2, 0, 0, 0])
    r = C.backtest(o, c, q, np.zeros(5, bool), cost_pts=1.12)
    # bar 1: buy 1 at the open 101 (cost 0.56), +1; bar 2: +1 overnight, buy 1 more at 103 (0.56), +2;
    # bar 3: -4 overnight (2 held 104 -> 102), sell 2 at 102 (1.12)
    assert np.allclose(r["gross"], [0, 1, 3, -4, 0])
    assert np.allclose(r["cost"], [0, 0.56, 0.56, 1.12, 0])
    assert list(r["held"]) == [0, 1, 2, 0, 0] and list(r["changed"]) == [0, 1, 1, 2, 0]
    ep = r["episodes"]
    assert len(ep["side"]) == 1 and ep["start"][0] == 1 and ep["end"][0] == 3
    assert ep["net"][0] == pytest.approx(-2.24) and ep["max_abs"][0] == 2


def test_backtest_flat_before_hole_and_at_end():
    o = np.array([100, 101, 110, 111.0]); c = np.array([100, 102, 111, 112.0])
    gapn = np.array([False, True, False, False])
    r = C.backtest(o, c, np.ones(4, int), gapn, cost_pts=1.12)
    # in at 101, out at the close 102 before the hole; held 0 on bar 2 (its decision fills at bar 3's open);
    # in at 111 on bar 3, out at the last close 112
    assert np.allclose(r["gross"], [0, 1, 0, 1]) and np.allclose(r["cost"], [0, 1.12, 0, 1.12])
    assert list(r["held"]) == [0, 1, 0, 1] and len(r["episodes"]["side"]) == 2


def test_backtest_pct_cost_and_flip():
    o = np.array([100, 100, 200, 200.0]); c = o.copy()
    r = C.backtest(o, c, np.array([1, -1, 0, 0]), np.zeros(4, bool), pct=0.0002)
    # buy 1 at 100: 100 x 0.0001; flip to -1 at 200 = 2 contracts x 200 x 0.0001; cover at 200: 200 x 0.0001
    assert np.allclose(r["cost"], [0, 0.01, 0.04, 0.02])
    assert list(r["episodes"]["side"]) == [1, -1]
    assert np.allclose(r["episodes"]["net"], [100 - 0.01 - 0.02, -0.02 - 0.02])


def test_backtest_no_lookahead_on_decisions():
    rng = np.random.default_rng(0)
    c = 100 + np.cumsum(rng.normal(0, 1, 50)); o = np.r_[c[0], c[:-1]] + rng.normal(0, 0.3, 50)
    q = rng.integers(0, 3, 50)
    a = C.backtest(o, c, q, np.zeros(50, bool), cost_pts=1.12)
    q2 = q.copy(); q2[30] = (q[30] + 1) % 3
    b = C.backtest(o, c, q2, np.zeros(50, bool), cost_pts=1.12)
    net_a, net_b = a["gross"] - a["cost"], b["gross"] - b["cost"]
    assert np.allclose(net_a[:31], net_b[:31]) and not np.allclose(net_a[31:], net_b[31:])


def test_daily_series_sums_bars_of_a_day():
    r = {"gross": np.array([1.0, 2, 3, 4]), "cost": np.array([0, 0.5, 0, 0])}
    c = np.array([100, 100, 200, 200.0])
    pts, pct = C.daily_series(r, c, np.array([0, 0, 1, 1]), 2)
    assert np.allclose(pts, [2.5, 7.0])
    # % of the previous close: bar 0 has no previous close (uses its own), then 1.5/100, 3/100, 4/200
    assert np.allclose(pct, [1 / 100 * 100 + 1.5, 3.0 + 2.0])


# ------------------------------------------------------------------ bars and data
def test_daily_from_4h_bars():
    b = pd.DataFrame({"day": [1, 1, 1, 2, 2], "slot": [0, 1, 2, 0, 1], "o": [10, 11, 12, 13, 14.0],
                      "h": [11, 13, 12.5, 15, 14.5], "l": [9, 10.5, 11, 12, 13.0], "c": [11, 12, 12.2, 14, 14.1],
                      "t_close": [1, 2, 3, 4, 5]})
    d = C.daily_from_4h(b)
    assert list(d["o"]) == [10, 13] and list(d["c"]) == [12.2, 14.1]
    assert list(d["h"]) == [13, 15] and list(d["l"]) == [9, 12] and list(d["t_close"]) == [3, 5]


def test_gap_flag():
    t = np.array([0, 1, 2, 9, 10]) * 86400 * 10 ** 9
    assert list(C.gap_next(t)) == [False, False, True, False, False]


def test_read_ndx_stops_before_2026(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("date,open,high,low,close,adjclose,volume\n2025-12-30,1,2,0.5,1.5,1.5,1\n"
                 "2025-12-31,1.5,2,1,1.8,1.8,1\n2026-01-02,9,9,9,9,9,9\n")
    d = C.read_ndx_daily(f)
    assert len(d) == 2 and d["date"].max() == pd.Timestamp("2025-12-31")


def test_warmup_splice_scales_yahoo():
    ndx = pd.DataFrame({"date": pd.to_datetime(["2012-11-29", "2012-11-30", "2012-12-03"]),
                        "open": [10, 11, 12.0], "high": [10, 11, 12.0], "low": [10, 11, 12.0], "close": [10, 11, 12.0]})
    nq = pd.DataFrame({"day": [pd.Timestamp("2012-12-03").toordinal(), pd.Timestamp("2012-12-04").toordinal()],
                       "o": [24, 25.0], "h": [24, 25.0], "l": [24, 25.0], "c": [24, 26.0]})
    W, n_warm = C.with_warmup(nq, ndx)
    assert n_warm == 2 and np.allclose(W["Close"], [20, 22, 24, 26])      # Yahoo x 2 = NQ / Yahoo on 3 Dec
    assert list(W.columns[:4]) == ["Open", "High", "Low", "Close"]
    W2, n2 = C.with_warmup(nq, ndx, n_bars=1)
    assert n2 == 1 and np.allclose(W2["Close"], [22, 24, 26])


def test_periods_and_robust():
    days = np.array([pd.Timestamp(x).toordinal() for x in ("2012-12-03", "2021-09-30", "2021-10-01", "2024-08-01",
                                                          "2025-12-31")])
    pm = C.period_masks(days)
    assert list(pm["p1"]) == [1, 1, 0, 0, 0] and list(pm["p2"]) == [0, 0, 1, 0, 0] and list(pm["p3"]) == [0, 0, 0, 1, 1]
    s = C.robust({(0,): 1.0, (1,): 0.0, (2,): 2.0})
    assert s[(0,)] == 0.5 and s[(1,)] == 1.0 and s[(2,)] == 1.0


# ------------------------------------------------------------------ luck helpers
def test_shuffle_keeps_moves_within_year_and_slot_and_fixed_bars():
    rng = np.random.default_rng(1)
    n = 40
    day = np.r_[np.full(20, 735000), np.full(20, 735400)] + np.arange(n)          # two calendar years
    slot = np.arange(n) % 2
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))); o = c * np.exp(rng.normal(0, 0.003, n))
    h = np.maximum(o, c) * 1.002; l = np.minimum(o, c) * 0.998
    fixed = np.zeros(n, bool); fixed[25] = True
    o2, h2, l2, c2 = C.shuffle_moves(o, h, l, c, day, slot, fixed, np.random.default_rng(2))
    m1 = C.bar_moves(o, h, l, c); m2 = C.bar_moves(o2, h2, l2, c2)
    yr = (np.asarray(day) - 719163).astype("datetime64[D]").astype("datetime64[Y]").astype(int)
    for y in set(yr):
        for s in (0, 1):
            k = (yr == y) & (slot == s) & ~fixed; k[0] = False
            for j in range(4):
                assert np.allclose(np.sort(m1[j][k]), np.sort(m2[j][k]))
    assert np.allclose([x[25] for x in m1], [x[25] for x in m2]) and c2[0] == c[0] and o2[0] == o[0]
    assert not np.allclose(c, c2)
    assert (h2 >= np.maximum(o2, c2) - 1e-9).all() and (l2 <= np.minimum(o2, c2) + 1e-9).all()


def test_day_shift_is_circular():
    q = np.arange(10)
    assert list(C.day_shift(q, 0.3)) == [7, 8, 9, 0, 1, 2, 3, 4, 5, 6]


def test_familywise_and_ttest():
    single, fam = C.familywise_p(np.array([1.0, 0.0]), np.array([[0.5, 2.0], [1.5, -1.0], [0.2, 0.1]]))
    assert np.allclose(single, [(1 + 1) / 4, (1 + 2) / 4]) and np.allclose(fam, [(1 + 2) / 4, (1 + 3) / 4])
    t = C.ttest_daily(np.array([1.0, 2, 3, 4]), 10)
    assert t["p_bonf"] == pytest.approx(min(1.0, t["p"] * 10))


def test_random_walk_daily_shapes_and_drift():
    o, h, l, c = C.random_walk_daily(5000, drift=0.0, seed=3)
    assert len(c) == 5000 and (h >= np.maximum(o, c)).all() and (l <= np.minimum(o, c)).all()
    r = c[1:] / c[:-1] - 1
    assert abs(r.mean()) < 4 * r.std() / math.sqrt(len(r))
    o, h, l, c = C.random_walk_daily(5000, drift=0.001, seed=3)
    assert (c[1:] / c[:-1] - 1).mean() > 0.0005
