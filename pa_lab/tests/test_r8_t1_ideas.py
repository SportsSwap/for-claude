"""R8-T1 ideas on synthetic driftless random-walk minutes / days: no edge may appear (COMMON_RULES luck test (e)).
Idea 2 (OCO) on random-walk minutes; the swing builders (ideas 3-5 and the gates) on random-walk daily bars."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t1"))
import r8t1_core as co  # noqa: E402
import r8t1_grids as gr  # noqa: E402
import r8t1_oco as oc  # noqa: E402

_SYN = {}


def syn(seed):
    if seed not in _SYN:
        _SYN[seed] = oc.make_ctx(co.rd.synthetic_market(n_days=900, seed=seed, warm=60))
    return _SYN[seed]


def test_oco_grid_has_no_edge_on_random_walk():
    rs = []
    for seed in (1, 2):
        C = syn(seed)
        for v in gr.dip_oco_versions():
            v = dict(v, G="G0")                       # the stretch uses real VIX dates: use every signal here
            t = oc.trades(C, v)
            if len(t) < 20:
                continue
            R = t.pts.to_numpy() / C.F["atr14"][t.sig.to_numpy()]
            rs.append(R)
    allR = np.concatenate(rs)
    m = allR.mean(); se = allR.std(ddof=1) / np.sqrt(len(allR))
    # versions share trades, so this is loose; any real engine bias (e.g. +0.5 R) would show far outside it
    assert abs(m) < 0.03, (m, se)


def test_oco_main_version_gross_t_small_on_random_walk():
    C = syn(3)
    t = oc.trades(C, {"k": 0.25, "s": 0.1, "E": "E0", "P": "P0", "G": "G0"})
    R = t.pts.to_numpy() / C.F["atr14"][t.sig.to_numpy()]
    tstat = R.mean() / (R.std(ddof=1) / np.sqrt(len(R)))
    assert len(t) > 100 and abs(tstat) < 3


def test_daily_swing_ibs_rules_no_edge_on_random_walk():
    rng = np.random.default_rng(7)
    out = []
    for rep in range(20):
        n = 3000
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
        o = np.r_[100, c[:-1]] * np.exp(rng.normal(0, 0.003, n))
        h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.005, n)))
        l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.005, n)))
        ibs = (c - l) / (h - l)
        sma5 = pd.Series(c).rolling(5).mean().to_numpy()
        pdh = np.r_[np.nan, h[:-1]]
        for ok in (c > sma5, c > pdh):
            tr = co.daily_swing(o, h, l, c, ibs < 0.2, ok, 10, np.full(n, np.nan))
            out += [(x[3] / x[2] - 1) for x in tr]
    out = np.array(out)
    t = out.mean() / (out.std(ddof=1) / np.sqrt(len(out)))
    assert abs(t) < 3, (out.mean(), t)
