"""mom4d simulator, sizing, pick, shuffles and a random walk with no edge."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
import mom4_rules as MR  # noqa: E402
import mom4d_core as K  # noqa: E402

F = np.array


def test_contracts_round_half_up_with_sign():
    assert K.contracts(F([0.49, 0.5, 1.49, 1.5, 2.0, -0.5, -0.49, np.nan])).tolist() == [0, 1, 1, 2, 2, -1, 0, 0]
    assert K.contracts(F([0.49, 1.13]), 5).tolist() == [2, 6]


def test_decide_at_close_fill_next_open_and_costs():
    o = F([10.0, 11, 13, 12]); c = F([10.5, 12, 12.5, 14])
    r = K.simulate(o, c, F([1, 2, 0, 0]), np.zeros(4, bool), 0)
    # bar0 decides 1 -> filled at o1; bar1 decides 2 -> +1 at o2; bar2 decides 0 -> out at o3
    assert r["held"].tolist() == [0, 1, 2, 0]
    assert r["pnl"].tolist() == [0, 1.0, 1 * (13 - 12) + 2 * (12.5 - 13), 2 * (12 - 12.5)]
    assert r["sides"].tolist() == [0, 1, 1, 2]
    assert r["pnl"].sum() == pytest.approx(-11 - 13 + 2 * 12)
    assert K.net(r, 1.12).tolist() == pytest.approx((r["pnl"] - F([0, 1, 1, 2]) * 0.56).tolist())
    assert K.net(r, None, 0.0002).sum() == pytest.approx(r["pnl"].sum() - 1e-4 * (11 + 13 + 2 * 12))


def test_pct_cost_uses_the_fill_price():
    o = F([10.0, 20, 30]); c = F([10.0, 20, 30])
    r = K.simulate(o, c, F([1, 1, 1]), np.zeros(3, bool), 0)
    # in at 20, forced out at the last close 30
    assert (r["pnl"].sum() - K.net(r, None, 0.01).sum()) == pytest.approx(0.005 * (20 + 30))


def test_reversal_and_last_bar_forced_close():
    o = F([10.0, 11, 13, 12]); c = F([10.5, 12, 12.5, 14])
    r = K.simulate(o, c, F([1, -1, -1, -1]), np.zeros(4, bool), 0)
    assert r["held"].tolist() == [0, 1, -1, -1] and r["sides"].tolist() == [0, 1, 2, 1]


def test_gap_closes_at_last_close_and_waits_one_bar():
    o = F([10.0, 11, 50, 60, 70]); c = F([10.0, 12, 55, 65, 70])
    r = K.simulate(o, c, F([1, 1, 1, 1, 1]), F([False, True, False, False, False]), 0)
    assert r["held"].tolist() == [0, 1, 0, 1, 1]
    assert r["pnl"].tolist() == [0, 1, 0, 5, 5]
    assert r["sides"].tolist() == [0, 2, 0, 1, 1]


def test_start_bar_is_flat():
    o = c = F([1.0, 2, 3, 4])
    r = K.simulate(o, c, F([1, 1, 1, 1]), np.zeros(4, bool), 2)
    assert r["held"].tolist() == [0, 0, 0, 1]


def test_episodes():
    o = F([10.0, 11, 13, 12, 12, 13]); c = F([10.5, 12, 12.5, 14, 13, 15])
    r = K.simulate(o, c, F([1, 2, 0, -1, -1, 0]), np.zeros(6, bool), 0)
    e = K.episodes(r, K.net(r, 1.12))
    assert e.side.tolist() == [1, -1] and e.start.tolist() == [1, 4] and e.end.tolist() == [3, 5]
    assert e.net.sum() == pytest.approx(K.net(r, 1.12).sum())


def test_fast_vol_equals_the_threads_ewvol():
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(0.01 * rng.standard_normal(1500) * (1 + (np.arange(1500) // 300) % 2)))
    ref = MR.ewvol(pd.DataFrame({"Close": c}), 35, 252).to_numpy()
    assert np.allclose(K.vol(c, 1), ref, equal_nan=True, rtol=1e-9)
    ref4 = MR.ewvol(pd.DataFrame({"Close": c}), 210, 1512).to_numpy()
    assert np.allclose(K.vol(c, 6), ref4, equal_nan=True, rtol=1e-9)


def test_exposure_caps_and_long_only():
    v = F([0.2, 0.05, 0.1, np.nan])
    assert K.exposure(F([1, 1.0, -1, 1]), v, True).tolist() == [1, 2, -2, 0]
    assert K.exposure(F([1, 1.0, -1, 1]), v, False).tolist() == [1, 2, 0, 0]


def test_versions_are_30_and_robust_pick():
    V = K.versions()
    assert len(V) == 30 and sum(v["rule"] == "M12" for v in V) == 6
    rows = [{**v, "sh_p1": s, "n_p1": 50} for v, s in zip([x for x in V if x["rule"] == "M12"], [1.0, 0.0, 0.5, .6, .7, .6])]
    best, sc = K.robust_pick(rows)
    assert best["tf"] == "4h" and best["scale"] == 0.5       # (0.6 + 0.7) / 2 = 0.65 beats 0.633 and 0.5


def test_shuffle_keeps_years_moves_and_the_hole():
    n = 600
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(0.01 * rng.standard_normal(n))); o = np.r_[100, c[:-1]] * np.exp(.002 * rng.standard_normal(n))
    h = np.maximum(o, c) * 1.001; l = np.minimum(o, c) * .999
    key = np.arange(n) // 200
    gapn = np.zeros(n, bool); gapn[250] = True
    o2, h2, l2, c2 = K.shuffle(o, h, l, c, key, gapn, 50, np.random.default_rng(1))
    assert np.array_equal(c2[:50], c[:50]) and np.array_equal(o2[:50], o[:50])
    assert np.log(c2[199] / c2[49]) == pytest.approx(np.log(c[199] / c[49]))         # each block keeps its drift
    assert np.log(c2[399] / c2[199]) == pytest.approx(np.log(c[399] / c[199]))
    assert np.log(o2[251] / c2[250]) == pytest.approx(np.log(o[251] / c[250]))       # hole move stays
    assert not np.allclose(c2[60:199], c[60:199]) and (h2 >= np.maximum(o2, c2) - 1e-9).all()


def test_random_walk_no_edge_through_the_whole_code():
    """All 15 daily versions on driftless arithmetic-fair walks at zero cost: mean Sharpe about 0."""
    sh = {}
    for seed in range(40):
        rng = np.random.default_rng(seed)
        r = 0.012 * rng.standard_normal(3600)
        c = 1000 * np.cumprod(1 + r)
        o = np.r_[1000.0, c[:-1]]
        h = np.maximum(o, c) * 1.002; l = np.minimum(o, c) * .998
        B = {"o": o, "h": h, "l": l, "c": c, "gapn": np.zeros(len(c), bool), "start": 1200, "bpd": 1}
        for v in K.versions():
            if v["tf"] == "1D":
                r_ = K.run(B, v)
                x = K.net(r_, 0.0)[1200:] / c[1199:-1]
                sh.setdefault(v["name"], []).append(x.mean() / x.std() * math.sqrt(252))
    m = np.array([np.mean(x) for x in sh.values()])
    se = np.array([np.std(x) / math.sqrt(len(x)) for x in sh.values()])
    assert (np.abs(m) < 3.5 * se).all() and abs(m.mean()) < 0.1
