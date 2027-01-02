"""Joined script results, luck numbers and the report files of tester gvA.
gvA_final.py joint | report | trials"""
import csv
import datetime as dt
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvA_core as G  # noqa: E402
import gvA_proxy as X  # noqa: E402
import gvA_run as U  # noqa: E402

sys.path.insert(0, str(G.LAB / "scripts" / "research_bots" / "momentum_cross"))
import momx_stats as XS  # noqa: E402

lc, T2, K, SCR = G.lc, G.T2, G.K, G.SCR
OUT = G.OUT / "reel"
SETS = {"as_sent": (("A", "roll 60", True, "range high"), ("B", 0.5, "day low"), "sign", "sign"),
        "pick": (("A", "roll 60", True, "120 min"), ("B", 1.0, "120 min"), "sign", "half")}


def candles(D):
    """The same days with whole 5-minute candles on the minute grid: fills walk O-H-L-C of each candle, as on a 5-minute chart."""
    g = {"days": D.days, "half": D.half, "v": np.repeat(D.v5 / 5, 5, axis=1), **{k: np.repeat(D.c5, 5, axis=1) for k in "ohlc"}}
    g["o"][:, ::5] = D.o5; g["h"][:, ::5] = D.h5; g["l"][:, ::5] = D.l5
    return G.Day5(g, D.mk)


def joint():
    out = {}
    for mk in ("NQ", "ES"):
        D = G.Day5(G.load(mk), mk); D5 = candles(D)
        for lab, R in (("gamma", G.regimes(D.days)), ("standin", X.regimes(D.days))):
            for w, (ka, kb, ga, gb) in SETS.items():
                a, b = R[ga, "brake"], R[gb, "gas"]
                t, v, c = G.joint(D, ka, kb, a, b, 0), G.joint(D, ka, kb, a, b, 1), G.joint(D5, ka, kb, a, b, 1)
                r = U.full(t, v, D.days)
                r["tv_5min_candles"] = {"metrics": K.metrics(c, D.days), "usd_year": T2.dollar_report(c, D.days)["usd_per_year"]}
                r["nano_usd_per_year"] = float(T2.usd(t, "nano").sum()) / ((D.days[-1] - D.days[0] + 1) / 365.25)
                r["parts"] = {p: U.short(t[t["part"] == p].reset_index(drop=True), D.days) for p in "AB"}
                out[f"{mk} {lab} {w}"] = r
                t.to_csv(SCR / f"joint_{mk}_{lab}_{w}.csv", index=False)
                m, q = r["strict"]["metrics"], r["tv"]["metrics"]; d = r["strict"]["dollars"]
                print(mk, lab, w, "n", len(t), "strict", [m[f"{p}_main"] for p in ("p1", "p2", "p3", "all")], "tv", [q[f"{p}_main"] for p in ("p1", "p2", "p3", "all")],
                      "tv5", [r["tv_5min_candles"]["metrics"][f"{p}_main"] for p in ("p1", "p2", "p3", "all")], "hi", m["all_hi"], "$/yr", d["usd_per_year"], "$/t", d["avg_usd_per_trade"],
                      "dd", d["worst_drop"], "mo", d["worst_month"], "str", d["longest_losing_streak"], "win", d["win_rate"], "nano", round(r["nano_usd_per_year"]), d["median_min"])
    D = G.Day5(G.load("NQ"))
    pc = np.r_[np.nan, D.c[np.arange(len(D.days)), D.end][:-1]]; C = D.c[np.arange(len(D.days)), D.end]
    pc[np.r_[True, np.diff(D.days) > 5]] = np.nan
    chg = np.nan_to_num(C - pc) * 2; p = np.nan_to_num(C / pc - 1) * 100
    out["hold 1 MNQ"] = {"usd_per_year": chg.sum() / ((D.days[-1] - D.days[0]) / 365.25), "worst_drop": K.drop_usd(chg),
                          **{f"{n}_sharpe": lc.sharpe(p[(D.days >= a) & (D.days < b)]) for n, a, b in K.bounds()}}
    i24 = json.load(open(G.LAB / "results/research_bots/intraday11/I24/report.json"))
    out["#7 unsplit (from I24's report)"] = i24["benchmarks"]["#7 noise area"]
    out["#71 unsplit (from I24's report)"] = {k: i24["pick"]["strict"][k] for k in ("p1_main", "p2_main", "p3_main", "all_main", "all_usd_yr")}
    print(out["hold 1 MNQ"])
    json.dump(U.clean(out), open(SCR / "joint.json", "w"), indent=1)


def luck(j):
    sh = pd.concat([pd.read_csv(f) for f in sorted(SCR.glob("shuf_*.csv"))]).drop_duplicates("draw").sort_values("draw")
    f = G.OUT / "best" / "shuffle_draws.csv"
    other = pd.read_csv(f) if f.exists() else None
    cols = [c for c in sh if c != "draw"]
    out = {"draws": len(sh)}
    D = G.Day5(G.load("NQ"))
    for r in "AB":
        for w, tag in (("as_sent", "as_sent"), ("pick", "pick")):
            q = j[r][w]; x = q["strict"]["metrics"]["all_main"]; c = f"{r}|{q['version']}"
            x = U.sh(pd.read_csv(SCR / f"trades_NQ_{r}_{tag}.csv"), D.days)
            p = lambda a: float((1 + (a >= x).sum()) / (1 + len(a)))  # noqa: E731
            o = {"sharpe": x, "single": p(sh[c]), "family_rule": p(sh[[k for k in cols if k[0] == r]].max(axis=1)), "family_A_and_B": p(sh[cols].max(axis=1)), "null_mean": float(sh[c].mean())}
            if other is not None:
                oc = [k for k in other.columns if k.split("|")[-1] in G.REG]       # gvB's 9 declared versions
                assert len(oc) == 9
                m = sh.merge(other, on="draw")
                o["family_all_81"] = p(m[cols + oc].max(axis=1)); o["draws_all_81"] = len(m)
            pnl = T2.daily(pd.read_csv(SCR / f"trades_NQ_{r}_{tag}.csv"), D.days)
            o["deflated_81"] = XS.deflated_sharpe(pnl, 81, max(j[r]["sd_p1"], 1e-6))
            o["p_bonf_R"] = q["t_R"]["p_bonf"]; o["p_R"] = q["t_R"]["p"]; o["p_bonf_pct"] = q["t_pct"]["p_bonf"]; o["p_pct"] = q["t_pct"]["p"]
            out[f"{r} {w}"] = o
    return out


def label(robust, s, tv, fam):
    """The declared bar, strict AND TradingView way."""
    bar = {"p1 robust >= 0.3": robust >= 0.3}
    for nm, m in (("strict", s), ("TradingView way", tv)):
        bar[f"{nm}: Sharpe >= 0.5 in p2 and p3"] = m["p2_main"] >= 0.5 and m["p3_main"] >= 0.5
        bar[f"{nm}: positive at 0.02%"] = m["all_hi"] > 0
    bar["30 trades in every period"] = min(s[f"{p}_n"] for p in ("p1", "p2", "p3")) >= 30
    bar["family-wise luck p <= 0.05"] = fam <= 0.05
    bad = [k for k, v in bar.items() if not v]
    if robust < 0.3:
        return bar, f"FAILED - first screen (p1 robust score {robust:.2f}, needs 0.3)"
    return bar, "PASSED" if not bad else "NEAR-MISS (luck only)" if bad == ["family-wise luck p <= 0.05"] else "FAILED"


def report():
    L = lambda n: json.load(open(SCR / f"{n}.json"))  # noqa: E731
    nq = L("real_NQ"); lk = luck(nq)
    rep = {"what": "VWAP vs gamma flip reel, rules A and B (tester gvA)", "market main": "NQ minutes, 1 MNQ, 1.12 points a round trip", "luck": lk, "random_walk": L("rw"),
           "joined_script": L("joint"), "NQ gamma": nq, "ES gamma": L("real_ES"), "NQ standin": L("real_NQ_proxy"), "ES standin": L("real_ES_proxy"),
           "above both against below both (NQ, gamma)": L("boxes_NQ"), "above both against below both (ES, gamma)": L("boxes_ES"), "above both against below both (NQ, stand-in)": L("boxes_NQ_proxy")}
    rep["labels"] = {}
    for r in "AB":
        for w in ("as_sent", "pick"):
            q = nq[r][w]; fam = lk[f"{r} {w}"]["family_rule"]
            bar, lb = label(q["robust_p1"], q["strict"]["metrics"], q["tv"]["metrics"], fam)
            z = L("real_NQ_proxy")[r][w]
            rep["labels"][f"{r} {w}"] = {"version": q["version"], "label": lb, "bar": bar, "label_with_standin (luck not rerun)": label(z["robust_p1"], z["strict"]["metrics"], z["tv"]["metrics"], 1.0)}
            print(r, w, lb, [k for k, v in bar.items() if not v], json.dumps(U.clean(lk[f"{r} {w}"])))
    OUT.mkdir(exist_ok=True)
    json.dump(U.clean(rep), open(OUT / "report.json", "w"), indent=1)
    vp = pd.read_csv(SCR / "versions_NQ_proxy.csv"); off = vp[vp["version"] == "sign | roll 60 | absorption off | range high"].iloc[0]
    js = rep["joined_script"]
    ex = {"A_p3_trades_standin": L("real_NQ_proxy")["A"]["as_sent"]["strict"]["metrics"]["p3_n"], "ES_A_trades": js["ES standin as_sent"]["parts"]["A"]["trades"],
          "off_trades": int(off["trades"]), "off_usd_trade": float(off["all_usd_trade"])}
    json.dump(ex, open(SCR / "extra.json", "w"), indent=1)
    print(ex)
    v = []
    for mk in ("NQ", "ES"):
        for lab, tag in (("gamma", ""), ("stand-in", "_proxy")):
            d = pd.read_csv(SCR / f"versions_{mk}{tag}.csv"); d.insert(0, "market", mk); d.insert(1, "labels", lab); v.append(d)
    pd.concat(v).to_csv(OUT / "versions.csv", index=False)
    print("draws", lk["draws"], "rows", sum(map(len, v)))


def trials():
    """One append: 72 declared versions, then the report-only ones."""
    nq = json.load(open(SCR / "real_NQ.json"))
    rows = [(f"gamma_vwap_{r}", n) for n, r, *_ in G.versions()]
    for r in "AB":
        rows += [(f"gamma_vwap_{r}", f"report only: {nq[r][w]['version']} | {k.strip()}") for w in ("as_sent", "pick") for k in nq[r][w]["splits"]]
    rows += [("gamma_vwap_A", f"report only: no VWAP, four boxes | {k}") for k in json.load(open(SCR / "boxes_NQ.json"))]
    rows += [("gamma_vwap_AB", f"joined script, {w}, {lab}") for w in SETS for lab in ("gamma", "stand-in")]
    rows += [(f"gamma_vwap_{r}", f"stand-in: {n}") for n, r, *_ in G.versions()]
    buf = io.StringIO(); w = csv.writer(buf); today = dt.date.today().isoformat()
    for a, b in rows:
        w.writerow(["gvA", a, b, "NQ+ES 2012-12..2025-12", today])
    with open(T2.TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())
    print("logged", len(rows))


if __name__ == "__main__":
    {"joint": joint, "report": report, "trials": trials}[sys.argv[1]]()
