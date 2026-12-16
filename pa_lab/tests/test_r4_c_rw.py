"""R4-C: on a driftless random walk the simulator must show no edge (CLAUDE.md item 7d)."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round4" / "crypto4h"))
sys.path.insert(0, str(ROOT / "scripts"))
import lab_checks as lc  # noqa: E402
import r4c_data as D  # noqa: E402
import r4c_run as R  # noqa: E402
import r4c_sig as S  # noqa: E402
import r4c_sim as M  # noqa: E402


def test_random_walk_has_no_edge():
    rs = []
    for seed in range(3):
        m = lc.random_walk_bars(700, seed=seed, session="24h", sigma=0.0006)
        it = R.Inst("RW", D.nq_base(m))
        for idea in S.IDEAS:
            for tf in (4, 8):
                res = R.run_version([it], "nq", idea, tf, R.VIDEO_STOP[idea], 2.0, True, True, "ls")
                tr = res[0][1]
                rs.append(M.trade_R(tr, 0, 0.0))
    r = np.concatenate(rs)
    assert len(r) > 1500
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    assert abs(t) < 3.0, (r.mean(), t)
    # and with a cost it loses
    assert (r - 0.05).mean() < 0
