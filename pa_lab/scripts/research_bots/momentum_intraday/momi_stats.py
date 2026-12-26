"""Intraday momentum cross: the declared 162-version grid and the robust pick (results/research_bots/
momentum_intraday/DECLARATION.md). Periods, dollars, deflated Sharpe and the shuffle come from momx_stats (parent)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_P = HERE.parent / "momentum_cross"
for p in (_P, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import momx_stats as XS  # noqa: E402

lc = XS.lc
TRIALS = XS.TRIALS
TFS = (1, 5, 15)
KS = (10, 20, 50)
ZS = (1.0, 1.5, 2.0)
SESS = ("S1", "S2")
FD = (("F0", "L"), ("F1", "L"), ("F1", "LS"))
TFN = {1: "1m", 5: "5m", 15: "15m"}
bounds, bound, period_masks, dollars, deflated_sharpe, n_trials = (XS.bounds, XS.bound, XS.period_masks, XS.dollars,
                                                                    XS.deflated_sharpe, XS.n_trials)


def versions():
    return [{"tf": tf, "k": k, "z": z, "sess": s, "filt": f, "dir": d}
            for tf in TFS for k in KS for z in ZS for s in SESS for f, d in FD]


def vname(v):
    return f"{TFN[v['tf']]}_k{v['k']}_z{v['z']:g}_{v['sess']}_{v['filt']}_{v['dir']}"


def group(v):
    return (v["sess"], v["filt"], v["dir"])


def _ix(r):
    return (TFS.index(r["tf"]), KS.index(r["k"]), ZS.index(r["z"]))


def robust_pick(rows, key="sh_p1", min_trades=30):
    """Robust score = own p1 Sharpe averaged with grid neighbours (tf, k, z one step; same session, filter and
    direction). Returns (best eligible row, {name: score})."""
    sc = {}
    for g in {group(r) for r in rows}:
        grp = {_ix(r): r for r in rows if group(r) == g}
        rb = lc.robust({ix: r[key] for ix, r in grp.items()})
        for ix, r in grp.items():
            sc[r["name"]] = rb[ix]
    elig = [r for r in rows if r["n_p1"] >= min_trades]
    return max(elig, key=lambda r: sc[r["name"]]), sc


def neighbours(rows, pick):
    ix = _ix(pick)
    return [r for r in rows if group(r) == group(pick) and sum(abs(a - b) for a, b in zip(ix, _ix(r))) == 1]
