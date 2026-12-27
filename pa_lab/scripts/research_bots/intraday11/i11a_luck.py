"""i11a: luck tests, labels, report.json (step `luck`) and the trials log (step `trials`, run once)."""
import datetime as dt
import json

import numpy as np
import pandas as pd

import i11a_run as M

K, R, core, lc, SCR, OUT = M.K, M.R, M.core, M.lc, M.SCR, M.OUT


def _dsr():
    import sys
    p = str(K.LAB / "scripts" / "research_bots" / "momentum_cross")
    if p not in sys.path:
        sys.path.insert(0, p)
    from momx_stats import deflated_sharpe
    return deflated_sharpe


def luck():
    X = np.concatenate([np.load(f) for f in sorted(SCR.glob("shuf_*.npy")) if "999" not in f.name])
    sh = json.load(open(SCR / "sharpes.json"))
    per = list(M.PER); g = K.load_grid(); days = g.days; sma = M.sma_of(g)
    dsr = _dsr(); n_lab = core.n_trials()
    summary = {}
    oth = [pd.read_csv(SCR.parent / f"i11{t}" / "shuf_1.csv") for t in "bc"]       # the other testers' draws (read-only)
    oth = [x.drop(columns=[c for c in x.columns if c == "draw"]).to_numpy() for x in oth]
    nd = min(len(X), *(len(x) for x in oth)); n_all = len(M.VERS) + sum(x.shape[1] for x in oth)
    for r in M.RULES:
        rep = json.load(open(SCR / f"real_{r}.json"))
        jr = [j for j, (q, _) in enumerate(M.VERS) if q == r]
        rep["luck"] = {"shuffle_draws": int(len(X))}
        for who in ("pick", "as_sent"):
            ix = tuple(rep["_ix"][who]); j = M.VERS.index((r, ix)); L = {}
            for f, fn in enumerate(("strict", "tradingview")):
                real = sh[f"{fn}|{r}|{ix}"]; a = per.index("all")
                p = lambda sims, v: round(float((1 + (sims >= v).sum()) / (1 + len(sims))), 4)  # noqa: E731
                tr = M.run(g, sma, r, ix, tv=bool(f)); rr = ((core.gross_pts(tr) - tr["cpt"]) / tr["risk"]).to_numpy()
                usd = core.usd(tr); mc = lc.trade_order_mc(usd, n=10000, seed=0)
                pn = core.daily(tr, days); sd = float(np.std([sh[f"{fn}|{q}|{v}"]["all"] for q, v in M.VERS], ddof=1))
                gr = {q: round(float((core.gross_pts(M.cut(tr, q)) / M.cut(tr, q)["risk"]).mean()), 3) for q in per}
                L[fn] = {"shuffle_single": p(X[:, j, f, a], real["all"]),
                         "shuffle_familywise_rule": p(X[:, jr, f, a].max(1), real["all"]),
                         "shuffle_familywise_33": p(X[:, :, f, a].max(1), real["all"]),
                         f"shuffle_familywise_all_{n_all}": p(np.max([X[:nd, :, f, a].max(1)] + [x[:nd].max(1) for x in oth], axis=0), real["all"]),
                         "shuffle_median_sharpe": round(float(np.median(X[:, j, f, a])), 2),
                         "shuffle_single_U": p(X[:, j, f, per.index("U")], real["U"]),
                         "shuffle_single_seen": p(X[:, j, f, per.index("seen")], real["seen"]),
                         "ttest_R": lc.ttest_R(rr, M.N_BONF), "avg_R_after_costs": round(float(rr.mean()), 3),
                         "ttest_R_U": lc.ttest_R(rr[(tr["day"] < M.PER["U"][1]).to_numpy()], 1),
                         "avg_R_before_costs": gr,
                         "trade_order_drop_usd": {k: round(mc[k], 0) for k in ("dd_real", "dd_median", "dd_p5", "dd_p95", "dd_worst")},
                         "deflated_sharpe": dsr(pn, n_lab, sd)}
            rep["luck"][who] = L
        # label, on the pick, both fill counts
        chk = {}
        for fn in ("strict", "tradingview"):
            q = rep["pick_report"][fn]; t = q["periods"]; h = q["costs"]["hi"]; L = rep["luck"]["pick"][fn]
            chk[fn] = {"p1 robust >= 0.3": rep[f"pick_p1_robust_{fn}"] >= 0.3,
                       "p2 Sharpe >= 0.5": t["p2"]["sharpe"] >= 0.5, "p3 Sharpe >= 0.5": t["p3"]["sharpe"] >= 0.5,
                       "positive at 0.02% cost": min(h[x] for x in ("p1", "p2", "p3")) > 0,
                       "30+ trades in each period": min(t[x]["trades"] for x in ("p1", "p2", "p3")) >= 30,
                       "luck: family-wise p <= 0.05": max(v for k, v in L.items() if "familywise" in k) <= 0.05,
                       "made money over the whole span": t["all"]["usd"] > 0}
        bad = [k for k in chk["strict"] if not (chk["strict"][k] and chk["tradingview"][k])]
        first = "p1 robust >= 0.3" in bad or "made money over the whole span" in bad
        rep["checks"] = chk
        nice = {"p1 robust >= 0.3": f"first screen (2013-21 robust Sharpe {rep['pick_p1_robust_strict']:.2f}, needs 0.30)",
                "p2 Sharpe >= 0.5": "Oct 2021-Jul 2024", "p3 Sharpe >= 0.5": "Aug 2024-Dec 2025", "luck: family-wise p <= 0.05": "luck test"}
        rep["label"] = ("PASSED" if not bad else "PASSED all but luck test" if bad == ["luck: family-wise p <= 0.05"]
                        else ("FAILED - " if first else "NEAR-MISS - failed ") + ", ".join(nice.get(k, k) for k in bad))
        json.dump(rep, open(OUT / r / "report.json", "w"), indent=1, default=float)
        summary[r] = {"label": rep["label"], "pick": rep["pick"], **{w: {k: v for k, v in rep["luck"][w]["strict"].items() if k.startswith("shuffle")
                      or k in ("ttest_R", "deflated_sharpe", "avg_R_before_costs", "trade_order_drop_usd")} for w in ("as_sent", "pick")}}
        json.dump({"rows": per, "sharpe_sims_all_strict": X[:, jr, 0, per.index("all")].round(4).tolist(),
                   "versions": [M.name(*M.VERS[j]) for j in jr]}, open(SCR / f"sims_{r}.json", "w"))
    np.savez(SCR / "shuffles_i11a.npz", X=X, versions=[M.name(*v) for v in M.VERS], periods=per)
    print(nd, "joint draws over", n_all, "versions")
    print(json.dumps(summary, indent=1, default=float))


def trials():
    flag = SCR / "trials_done"
    assert not flag.exists(), "already logged"
    rows = [("intraday11_" + r, M.name(r, ix)) for r, ix in M.VERS]
    for who in ("as_sent", "pick"):
        for r in M.RULES:
            rep = json.load(open(SCR / f"real_{r}.json")); base = rep[who]
            rows += [(f"intraday11_{r}_check", f"{base} | {k}") for k in rep[f"{who}_minute_checks"] if k != "base"]
            if r == "I01":
                rows += [("intraday11_I01_weekday", f"{base} {x}") for x in ("Mon", "Tue", "Wed", "Thu", "every day")]
            if r == "I17":
                rows.append(("intraday11_I17_check", f"{base} | no 09:25 filter"))
    rows = list(dict.fromkeys(rows))
    today = dt.date.today().isoformat()
    txt = "".join(f'i11a,{a},"{b}",NQ 2012-12..2025-12,{today}\n' for a, b in rows)
    with open(core.TRIALS, "a", newline="") as fh:
        fh.write(txt)
    flag.touch(); print(len(rows), "rows logged")
