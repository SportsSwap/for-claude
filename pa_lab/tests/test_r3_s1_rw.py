"""R3-S1: on a driftless random walk the whole pipeline (bars, six rules, exits) must show no edge before costs."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import lab_checks as lc  # noqa: E402
import s1_bars as B  # noqa: E402
import s1_signals as S  # noqa: E402
import s1_sim as M  # noqa: E402


def test_random_walk_has_no_edge_before_costs():
    m = lc.random_walk_bars(260, seed=4, start="2015-01-05", session="24h", price0=5000.0)
    base = B.base_bars(m)
    mk = S.Market(base, tfs=(15, 60))
    R = []
    for tf in (15, 60):
        d = mk.tf[tf]
        book = M.Book(base, d["bars"], d["F"])
        for idea in S.IDEAS:
            s = mk.signals(idea, tf, False, False, False, warmup=100)
            for p in ({"target": 2.0, "stop": 0, "be": False, "trail": 0, "tstop": False},
                      {"target": 0.0, "stop": 3, "be": True, "trail": 2, "tstop": True}):
                t = M.trades(book, s, p)
                R.append((t.side * (t.exit - t.entry) / t.risk).to_numpy())
    r = np.concatenate(R)
    assert len(r) > 3000
    t = r.mean() / r.std(ddof=1) * np.sqrt(len(r))
    assert abs(t) < 3.0, (r.mean(), t)
