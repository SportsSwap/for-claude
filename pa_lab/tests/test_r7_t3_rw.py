"""R7-T3: the simulators show no edge on a driftless random walk (CLAUDE.md item 7d). The full-grid random-walk run
is in results/research_bots/round7/t3/random_walk_summary.csv; this is the quick version."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts" / "research_bots" / "round7" / "t3"))
sys.path.insert(0, str(HERE / "scripts"))
import lab_checks as lc  # noqa: E402
import r7t3_data as D  # noqa: E402
import r7t3_ideas as I  # noqa: E402
import r7t3_engine as E  # noqa: E402


def _check(tr):
    assert len(tr) > 50
    r = tr.side.to_numpy() * (tr.xp.to_numpy() / tr.ep.to_numpy() - 1) * 100
    se = r.std(ddof=1) / np.sqrt(len(r))
    assert abs(r.mean()) < 3.5 * se + 0.002


def test_event_rules_on_random_walk():
    m = lc.random_walk_bars(400, seed=5, start="2015-01-05", session="24h", price0=5000.0)
    k = D.Mkt(m, "ES")
    for fam, prm in (("R", {"E": 30, "X": "next16:00", "T": "none"}), ("F", {"m": 0.25, "exit": "16:00"}),
                     ("C", {"exit": "16:00"})):
        _check(I.i17_alldays(k, fam, prm))
    sp = np.random.default_rng(1).normal(0, 0.02, len(k.dn))
    _check(I.i19_alldays(k, sp, {"c": 0.01, "E": 1500, "scope": "all"}))


def test_daily_rule_on_random_walk():
    rw = D.d2lib.random_walk_daily(3000, seed=3)
    th = np.random.default_rng(2).normal(0, 0.006, len(rw))
    res = []
    for seed in range(4):
        rw = D.d2lib.random_walk_daily(3000, seed=seed)
        a, b, side, xi, xp, how, pnl = I.run15_bars(rw.o, rw.o * 0 + rw.h, rw.l, rw.c, rw.dates.astype(np.int64),
                                                    rw.atr, th, {"s": 0.005, "N": 5, "side": "both"})
        res.append(lc.sharpe(pnl))
    assert abs(np.mean(res)) < 0.4
