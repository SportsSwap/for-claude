"""Intraday momentum cross: robust pick within session / filter / direction groups, neighbours one step in tf, k, z."""
import sys
from pathlib import Path

import pytest

_B = Path(__file__).resolve().parents[1] / "scripts" / "research_bots"
for _p in (_B / "momentum_cross", _B / "momentum_intraday"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import momi_stats as S  # noqa: E402


def test_robust_pick_averages_neighbours_within_the_group_and_needs_30_trades():
    V = S.versions()
    P = (5, 20, 1.5)
    rows = []
    for v in V:
        sh = 0.0
        if (v["sess"], v["filt"], v["dir"]) == ("S1", "F1", "L"):
            ix = (S.TFS.index(v["tf"]), S.KS.index(v["k"]), S.ZS.index(v["z"]))
            d = sum(abs(a - b) for a, b in zip(ix, (1, 1, 1)))
            sh = 1.2 if d == 0 else (1.0 if d == 1 else 0.0)
        if (v["sess"], v["filt"], v["dir"]) == ("S2", "F0", "L") and (v["tf"], v["k"], v["z"]) == (1, 10, 1.0):
            sh = 3.0                                                          # lone corner spike
        rows.append({**v, "name": S.vname(v), "sh_p1": sh, "n_p1": 100})
    pick, sc = S.robust_pick(rows)
    assert (pick["tf"], pick["k"], pick["z"], pick["sess"], pick["filt"], pick["dir"]) == (*P, "S1", "F1", "L")
    assert sc[pick["name"]] == pytest.approx((1.2 + 6.0) / 7)
    assert len(S.neighbours(rows, pick)) == 6
    for r in rows:
        if r["name"] == pick["name"]:
            r["n_p1"] = 29
    assert S.robust_pick(rows)[0]["name"] != pick["name"]


def test_names():
    v = {"tf": 15, "k": 50, "z": 2.0, "sess": "S1", "filt": "F1", "dir": "LS"}
    assert S.vname(v) == "15m_k50_z2_S1_F1_LS"
