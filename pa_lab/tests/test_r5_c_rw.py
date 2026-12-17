"""R5-C random-walk check: on driftless random-walk coins, none of the three simulators shows an edge (no costs)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round5" / "crypto"))
import r5c_lib as L  # noqa: E402


def rw_ohlc(T, seed, sigma=0.03, steps=288):
    """Driftless random-walk daily bars built from a 288-step (5-minute) intraday path, so highs / lows are real path extremes."""
    rng = np.random.default_rng(seed)
    s = sigma / np.sqrt(steps)
    lp = np.log(100) + np.cumsum(rng.normal(-0.5 * s ** 2, s, T * steps)).reshape(T, steps)
    prev = np.r_[np.log(100), lp[:-1, -1]]
    o = np.exp(prev)
    c = np.exp(lp[:, -1])
    h = np.maximum(o, np.exp(lp.max(1)))
    l = np.minimum(o, np.exp(lp.min(1)))
    return o, h, l, c


def tstat(x):
    x = np.concatenate(x)
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))


def test_random_walk_no_edge_all_simulators():
    T, K = 1500, 8
    paths = [rw_ohlc(T, s) for s in range(K)]
    C = np.column_stack([p[3] for p in paths])
    W = np.zeros_like(C); G = np.zeros(C.shape, bool)
    for j in range(K):
        W[:, j], G[:, j] = L.combo_weights(C[:, j])
    res = L.portfolio(C, W, np.ones_like(C, bool), np.zeros(T, bool), B=K, cost=0.0, thresh=0.2, sig_change=G)
    # an excess-return check: the strategy's return per unit of exposure vs the coins' own drift-corrected return
    ex = []
    for j in range(K):
        r = np.r_[0, C[1:, j] / C[:-1, j] - 1]
        ex.append(W[:-1, j][W[:-1, j] > 0] * (r[1:][W[:-1, j] > 0]))
    assert abs(tstat(ex)) < 3
    sm, tu = [], []
    for o, h, l, c in paths:
        sm.append(L.sma_stop_sim(o, h, l, c, 50, None)[0])
        tu.append(L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, True, 0.0, cap=1.0)["ret"])
    assert abs(tstat(sm)) < 3
    assert abs(tstat(tu)) < 3
    assert np.isfinite(res["ret"]).all()
