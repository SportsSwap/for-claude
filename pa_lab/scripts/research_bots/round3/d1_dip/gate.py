"""R3-D1 stage 1: the gate on Yahoo daily ^NDX / ^GSPC 1993-01-04 .. 2012-11-30 (COMMON_RULES.md).

    python -I scripts/research_bots/round3/d1_dip/gate.py run [IDEA ...]    # writes <idea>/gate.csv, GATE.md; logs TRIALS
    python -I scripts/research_bots/round3/d1_dip/gate.py synthetic         # random-walk daily bars: no edge may appear
"""
import argparse
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import d1ideas as ide  # noqa: E402

START, END = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")
COSTS = [("0.005%", {"pct_cost": 0.00005}), ("1.12pts", {"pts_cost": 1.12})]
WINDOW = "gate Yahoo ^NDX+^GSPC 1993-01-04..2012-11-30"


def gate_data():
    out = {}
    for mk, m in dl.MARKET.items():
        d = dl.load_yahoo(m["yahoo"], end=END)            # earlier days only warm up the indicators
        iv = dl.implied_vol(d.date, m["iv"])
        F = ide.features(d, iv=iv)
        mask = (d.date >= START).to_numpy()
        out[mk] = (d, F, mask)
    return out


def run_idea(idea, data):
    vs = ide.versions(idea)
    parts = []
    for mk, (d, F, mask) in data.items():
        r = dl.eval_versions(F, vs, mask, pct_cost=0.0002, extra_costs=COSTS)
        r.insert(0, "market", mk)
        r["gate_unit"] = [ide.sub_key(p) for p in vs]
        parts.append(r)
    return pd.concat(parts, ignore_index=True)


def verdicts(idea, res):
    rows = []
    for unit in sorted(set(ide.sub_key(p) for p in ide.versions(idea))):
        mains = [m for m in ide.mains(idea) if ide.sub_key(m) == unit]
        u = res[res.gate_unit == unit]
        nq = u[u.market == "NQ"]
        npos, nv = int((nq.sum_pct > 0).sum()), len(nq)
        mres = {}
        for mk in ("NQ", "ES"):
            for m in mains:
                x = u[(u.market == mk) & (u.version == ide.vname(m))].iloc[0]
                mres[mk] = x
        lost = [mk for mk, x in mres.items() if x.sum_pct <= 0]
        alive = not lost and 2 * npos >= nv
        why = []
        if lost:
            why.append("main version loses on " + " and ".join({"NQ": "^NDX", "ES": "^GSPC"}[m] for m in lost))
        if 2 * npos < nv:
            why.append(f"only {npos} of {nv} versions positive on ^NDX")
        rows.append({"idea": idea, "unit": unit, "main": ide.vname(mains[0]), "alive": alive,
                     "verdict": "SURVIVES" if alive else "DIES (" + "; ".join(why) + ")",
                     "npos_NQ": npos, "nversions": nv, "npos_ES": int((u[u.market == "ES"].sum_pct > 0).sum()),
                     **{f"{mk}_{c}": mres[mk][c] for mk in ("NQ", "ES") for c in
                        ("trades", "win", "avg_pct", "sum_pct", "sharpe", "dd_pct", "sum_pct_1.12pts")}})
    return pd.DataFrame(rows)


def report(idea, res, ver):
    L = [f"# {idea}: gate on Yahoo daily 1993-01-04 .. 2012-11-30", "",
         f"Generated {dt.date.today().isoformat()} by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, "
         "../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the "
         "indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl "
         "booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.", ""]
    for v in ver.itertuples():
        L.append(f"**{v.unit if v.unit != '-' else idea}: {v.verdict}.** Versions positive at 0.02%: ^NDX {v.npos_NQ} of "
                 f"{v.nversions}, ^GSPC {v.npos_ES} of {v.nversions}.")
    L += ["", "## Main (source) version(s) at 0.02%", "", dl.md(ver.drop(columns=["idea", "alive", "verdict"])), ""]
    cols = ["trades", "win", "avg_pct", "sum_pct", "sharpe", "dd_pct", "avg_R_gross", "sum_pct_0.005%", "sum_pct_1.12pts"]
    for mk in ("NQ", "ES"):
        r = res[res.market == mk]
        g = r.groupby(["gate_unit", "kind"]).agg(versions=("sum_pct", "size"), positive=("sum_pct", lambda x: int((x > 0).sum())),
                                                 median_sharpe=("sharpe", "median"), best_sharpe=("sharpe", "max")).reset_index()
        L += [f"## {mk}: versions positive by exit kind", "", dl.md(g), "",
              f"## {mk}: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)", "",
              dl.md(r.sort_values("sharpe", ascending=False).head(10)[["version"] + cols]), ""]
    L += ["Full table: gate.csv.", ""]
    return "\n".join(L)


def synthetic(nser=10):
    rows = []
    for idea in ide.IDEAS:
        vs = ide.versions(idea)
        acc = []
        for s in range(nser):
            d = dl.random_walk_daily(5000, seed=100 + s)
            iv = 20 + np.cumsum(np.random.default_rng(500 + s).standard_normal(len(d))) * 0.3
            F = ide.features(d, iv=np.abs(iv) + 5)
            r = dl.eval_versions(F, vs, np.ones(len(d), bool))
            acc.append(r)
        r = pd.concat(acc)
        tr = r.trades.sum()
        w = (r.avg_R_gross.fillna(0) * r.trades).sum() / tr
        rows.append({"idea": idea, "versions": len(vs), "series": nser, "trades": int(tr), "pooled_avg_R_gross": w,
                     "mean_version_avg_R_gross": r.avg_R_gross.mean(), "min": r.avg_R_gross.min(), "max": r.avg_R_gross.max()})
        print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    txt = ("# R3-D1 gate simulator on RANDOM-WALK daily bars (no edge may appear)\n\n"
           f"Generated {dt.date.today().isoformat()}. Driftless arithmetic random walks (d1lib.random_walk_daily), {nser} "
           "series x 5,000 days, every declared version of every idea, no costs. avg R gross = points / ATR14.\n\n"
           + dl.md(df, 4) + "\n")
    (dl.OUT / "synthetic_gate.md").write_text(txt)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "synthetic"])
    ap.add_argument("ideas", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "synthetic":
        synthetic(); return
    data = gate_data()
    for mk, (d, F, mask) in data.items():
        print(mk, d.date.iloc[0].date(), d.date.iloc[-1].date(), int(mask.sum()), "gate days", flush=True)
    allver, log = [], []
    for idea in (a.ideas or ide.IDEAS):
        res = run_idea(idea, data)
        ver = verdicts(idea, res)
        res.to_csv(dl.OUT / idea / "gate.csv", index=False)
        (dl.OUT / idea / "GATE.md").write_text(report(idea, res, ver))
        allver.append(ver)
        log += [(idea, ide.vname(p), WINDOW) for p in ide.versions(idea)]
        print(ver[["idea", "unit", "verdict", "NQ_sum_pct", "ES_sum_pct", "NQ_sharpe"]].to_string(), flush=True)
    dl.log_trials(log)
    v = pd.concat(allver, ignore_index=True)
    v.to_csv(dl.OUT / "gate_verdicts.csv", index=False)


if __name__ == "__main__":
    main()
