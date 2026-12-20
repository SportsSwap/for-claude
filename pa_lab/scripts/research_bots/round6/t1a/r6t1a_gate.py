"""R6-T1a stage 1: the gate on Yahoo daily ^NDX / ^GSPC (COMMON_RULES.md). Daily-bar fills (conservative).

    python -I scripts/research_bots/round6/t1a/r6t1a_gate.py [IDEA ...]
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1a_data as rd  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402

START, GEND = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")
FC_START = pd.Timestamp("2007-01-03")


def uses_vix_open(p):
    return p["idea"] == "vix_rsi" and (p["sub"] == "2a" or p.get("R") in ("R1", "R2"))


def data():
    V = rd.vols()
    flat = rd.flat_vix_years(V)
    bad = {y for y, x in flat.items() if x > 0.05}
    out = {}
    for mk, m in rd.MARKET.items():
        d = rd.r3lib.load_yahoo(m["yahoo"], end=GEND)
        F = rd.feats(d, mk, V)
        out[mk] = (d, F)
    return out, flat, bad


def stats(tr, mask, mk):
    t = tr[mask[tr.i_in.to_numpy(np.int64)]] if len(tr) else tr
    n = len(mask)
    row = {"trades": len(t)}
    for lab, kw in (("0.02%", {"pct_cost": 0.0002}), ("0.005%", {"pct_cost": 0.00005}),
                    ("pts", {"pts_cost": rd.MARKET[mk]["pts"]})):
        net = rd.net_pct(t, **kw)
        daily = rd.book(t, net, n)[mask]
        row[f"sum_{lab}"] = float(net.sum()); row[f"sh_{lab}"] = rd.lc.sharpe(daily)
    row["avg_R_gross"] = float((t.pts / t.atr).mean()) if len(t) else np.nan
    row["hold_days"] = float((t.i_out - t.i_sig).mean()) if len(t) else np.nan
    return row


def run_idea(idea, D, bad, standin=False):
    rows = []
    for mk, (d, F) in D.items():
        yrs = d.date.dt.year.to_numpy()
        G = F
        if idea == "fear_curve":
            if standin:
                G = dict(F)
                prox = F["vix_c1"] / pd.Series(F["vix_c1"]).rolling(63, min_periods=63).mean().to_numpy()
                w = (d.date >= FC_START).to_numpy() & np.isfinite(F["ts1"]) & np.isfinite(prox)
                G["ts1"] = prox * float(np.median(F["ts1"][w] / prox[w]))
                win = (d.date >= START).to_numpy() & (d.date < FC_START).to_numpy()
            else:
                win = (d.date >= FC_START).to_numpy()
        else:
            win = (d.date >= START).to_numpy()
        for p in ri.versions(idea):
            m = win & ~np.isin(yrs, list(bad)) if uses_vix_open(p) else win
            tr, _ = ri.run_version(G, p)
            rows.append({"market": mk, "unit": ri.unit(p), "version": ri.vname(p), **stats(tr, m, mk)})
    return pd.DataFrame(rows)


def verdicts(idea, res):
    out = []
    for u in sorted(res.unit.unique()):
        r = res[res.unit == u]; nq = r[r.market == "NQ"]
        main = [ri.vname(m) for m in ri.mains(idea) if ri.unit(m) == u][0]
        mres = {mk: r[(r.market == mk) & (r.version == main)].iloc[0] for mk in ("NQ", "ES")}
        npos = int((nq["sum_0.02%"] > 0).sum())
        lost = [mk for mk, x in mres.items() if x["sum_0.02%"] <= 0]
        alive = not lost and 2 * npos >= len(nq)
        why = ([f"main loses on {'/'.join(lost)}"] if lost else []) + ([f"only {npos}/{len(nq)} positive"] if 2 * npos < len(nq) else [])
        out.append({"idea": idea, "unit": u, "main": main, "alive": alive,
                    "verdict": "SURVIVES" if alive else "DIES (" + "; ".join(why) + ")",
                    "NQ_pos": npos, "versions": len(nq), "ES_pos": int((r[r.market == "ES"]["sum_0.02%"] > 0).sum()),
                    **{f"{mk}_{c}": mres[mk][c] for mk in ("NQ", "ES") for c in ("trades", "sum_0.02%", "sh_0.02%", "sum_pts", "hold_days")}})
    return pd.DataFrame(out)


def main(argv=None):
    ideas = (argv if argv is not None else sys.argv[1:]) or ri.IDEAS
    D, flat, bad = data()
    print("flat-VIX years excluded for VIX-open rules:", sorted(bad), flush=True)
    allv, log = [], []
    for idea in ideas:
        res = run_idea(idea, D, bad)
        res.to_csv(rd.OUT / idea / "gate.csv", index=False)
        ver = verdicts(idea, res)
        txt = [f"# {idea}: gate on Yahoo daily (^NDX, ^GSPC)", "",
               f"Generated {dt.date.today()} by r6t1a_gate.py. Window {'2007-01-03' if idea == 'fear_curve' else '1993-01-04'}"
               " .. 2012-11-30 (entries); daily-bar fills, conservative same-bar stop rule. % of price per position; "
               "Sharpe from daily pnl booked on exit days." + (f" VIX-open rules skip flat-VIX years {sorted(bad)}." if idea == "vix_rsi" else ""), ""]
        for v in ver.itertuples():
            txt.append(f"**{v.unit if v.unit != '-' else idea}: {v.verdict}.** Positive at 0.02%: ^NDX {v.NQ_pos} of {v.versions}, ^GSPC {v.ES_pos}.")
        txt += ["", "## Main version(s)", "", rd.md(ver.drop(columns=["idea", "alive", "verdict"])), ""]
        if idea == "fear_curve":
            si = run_idea(idea, D, bad, standin=True)
            si.to_csv(rd.OUT / idea / "gate_standin_1993_2006.csv", index=False)
            sv = verdicts(idea, si)
            txt += ["## Information only (not binding): 1993-2006 with the stand-in curve (VIX / SMA63 of VIX, scaled)", "",
                    f"Versions positive at 0.02%: ^NDX {sv.NQ_pos.iloc[0]} of {sv.versions.iloc[0]}, ^GSPC {sv.ES_pos.iloc[0]}.", "",
                    rd.md(sv.drop(columns=["idea", "alive", "verdict"])), ""]
        for mk in ("NQ", "ES"):
            r = res[res.market == mk]
            txt += [f"## {mk}: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)", "",
                    rd.md(r.sort_values("sh_0.02%", ascending=False).head(8).drop(columns=["market"])), ""]
        (rd.OUT / idea / "GATE.md").write_text("\n".join(txt))
        allv.append(ver)
        log += [(idea, ri.vname(p), "gate Yahoo ^NDX+^GSPC to 2012-11-30") for p in ri.versions(idea)]
        print(ver[["idea", "unit", "verdict", "NQ_sum_0.02%", "ES_sum_0.02%", "NQ_sh_0.02%", "NQ_trades"]].to_string(), flush=True)
    rd.log_trials(log)
    pd.concat(allv).to_csv(rd.OUT / ("gate_verdicts.csv" if not argv and len(ideas) == 5 else "gate_verdicts_partial.csv"), index=False)


if __name__ == "__main__":
    main()
