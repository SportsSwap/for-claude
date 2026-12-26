"""Momentum 4: random-walk runs of the whole chain (thread's rules -> exposure -> contracts -> backtester).
No drift: no rule may earn on average. With drift: long-only rules follow the drift (positive)."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum4"))
import mom4_core as C  # noqa: E402
import mom4_four as F  # noqa: E402


def _rw_sharpes(drift, n_paths=24, n=2600, warm=700):
    out = []
    for seed in range(n_paths):
        o, h, l, c = C.random_walk_daily(n + warm, drift=drift, seed=seed)
        W = pd.DataFrame({"Close": c})
        row = []
        for rule in F.RULES:
            e = F.exposure(rule, W, F.as_params(rule, 1.0), bpd=1, long_only=True)[warm:]
            r = C.backtest(o[warm:], c[warm:], C.to_contracts(e, 1), np.zeros(n, bool), cost_pts=0.0)
            pts, pct = C.daily_series(r, c[warm:], np.arange(n), n)
            row.append(C.sharpe(pct))
        out.append(row)
    return np.array(out)


def test_random_walk_no_drift_shows_no_edge():
    S = _rw_sharpes(0.0)
    m, se = S.mean(axis=0), S.std(axis=0, ddof=1) / math.sqrt(len(S))
    assert (np.abs(m) < 3.5 * se + 0.05).all(), (m, se)


def test_random_walk_with_drift_long_only_follows_drift():
    S = _rw_sharpes(0.0008)
    assert (S.mean(axis=0) > 0.2).all(), S.mean(axis=0)
