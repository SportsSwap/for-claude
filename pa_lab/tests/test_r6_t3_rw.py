"""R6-T3: every declared version of ideas 20-25 on a driftless random walk shows no edge (CLAUDE.md item 7d)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts" / "research_bots" / "round6" / "t3"))
sys.path.insert(0, str(HERE / "scripts"))
import lab_checks as lc  # noqa: E402
import r6t3_bars as B  # noqa: E402
import r6t3_ideas as D  # noqa: E402


def test_random_walk_grid_has_no_edge():
    m = lc.random_walk_bars(420, seed=5, start="2013-01-01", session="24h", price0=3000.0)
    base = B.base_bars(m)
    days = pd.bdate_range("2012-06-01", "2015-01-01")
    rng = np.random.default_rng(1)
    vol = pd.DataFrame({"date": days, "close": 20 * np.exp(np.cumsum(rng.normal(0, 0.05, len(days))))})
    y = pd.DataFrame({"date": pd.to_datetime([]), "close": np.array([], float)})
    mk = D.Market(base, y, vol)
    per = np.zeros(len(mk.st), np.int64)                 # whole sample as one period
    g = mk.run_all(per, 0.0, full=True)
    assert len(g) == sum(int(np.prod(D.sizes(i))) for i in D.IDEAS) == 384
    med = g.groupby("idea").p1_sh.median()
    # no idea family shows a positive edge even at zero cost (honest fills make it slightly negative)
    assert (med < 0.5).all(), med
    assert g.p1_sh.median() < 0.2
    assert (g.p1_sh > 1.0).mean() < 0.05
