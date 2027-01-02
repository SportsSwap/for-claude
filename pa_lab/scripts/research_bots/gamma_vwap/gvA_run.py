"""Runner of tester gvA. From pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/gamma_vwap/gvA_run.py
real NQ | real ES | shuffle <from> <to> | rw"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvA_core as G  # noqa: E402

lc, T2, K = G.lc, G.T2, G.K


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 5)
    return int(x) if isinstance(x, np.integer) else x


def sh(t, days, cost="main"):
    return lc.sharpe(T2.daily(t, days, cost)) if len(t) else 0.0


def bp(t, cost="main"):
    """Average result per trade in hundredths of a percent of price."""
    return float(T2.pct(t, cost).mean() * 100) if len(t) else np.nan


def boot(t, n=4000, seed=0):
    """Average points per trade before / after cost with a 95% range: whole days drawn with replacement."""
    if len(t) < 2:
        return {"n": len(t)}
    g = T2.gross_pts(t); c = float(t["cpt"].iloc[0]); b = T2.pct(t, "gross") * 100
    ix = t.groupby("day").ngroup().to_numpy(); m = ix.max() + 1
    S, N, P = (np.bincount(ix, w, m) for w in (g, np.ones(len(g)), b))
    d = np.random.default_rng(seed).integers(0, m, (n, m))
    k = N[d].sum(axis=1); a = S[d].sum(axis=1) / k; p = P[d].sum(axis=1) / k
    lo, hi = np.percentile(a, [2.5, 97.5]); bl, bh = np.percentile(p, [2.5, 97.5])
    return {"n": len(t), "gross_pts": g.mean(), "gross_lo": lo, "gross_hi": hi, "net_pts": g.mean() - c, "net_lo": lo - c, "net_hi": hi - c,
            "gross_bp": b.mean(), "gross_bp_lo": bl, "gross_bp_hi": bh, "net_bp": bp(t), "net_usd": float(T2.usd(t).mean()),
            "win": float((T2.usd(t) > 0).mean()), "_draws": (a, p)}


def diff(x, y):
    """x minus y, average points and bp per trade, 95% range (independent day draws: seeds differ by construction)."""
    if "_draws" not in x or "_draws" not in y:
        return {}
    a, b = x["_draws"][0] - y["_draws"][0], x["_draws"][1] - y["_draws"][1]
    return {"pts": x["gross_pts"] - y["gross_pts"], "pts_lo": np.percentile(a, 2.5), "pts_hi": np.percentile(a, 97.5),
            "bp": x["gross_bp"] - y["gross_bp"], "bp_lo": np.percentile(b, 2.5), "bp_hi": np.percentile(b, 97.5),
            "share_of_draws_above_0": float((b > 0).mean())}


def strip(x):
    return {k: v for k, v in x.items() if k != "_draws"}


def short(t, days):
    m = K.metrics(t, days)
    return {"trades": len(t), **{f"{p}_sharpe": m[f"{p}_main"] for p in ("p1", "p2", "p3", "all")}, "usd_year": m["all_usd_yr"],
            "usd_trade": m["all_usd_trade"], **strip(boot(t))}


def block_perm(n, rng, size=20):
    """Index that cuts days into blocks of `size` from a random start and puts the blocks in random order."""
    r = np.roll(np.arange(n), -int(rng.integers(n)))
    cut = [r[i:i + size] for i in range(0, n, size)]
    return np.concatenate([cut[i] for i in rng.permutation(len(cut))])


def controls(t, days, R, RV, g, kind, draws=1000, seed=5):
    """The four declared controls for one trade set (all days) and one regime."""
    own, opp, vix = R[g, kind], R[g, G.OPP[kind]], RV[g, kind]
    f = {"gamma": own, "all days": np.ones(len(days), bool), "opposite gamma": opp, "VIX instead": vix}
    b = {k: (x := G.keep(t, m), boot(x, seed=i)) for i, (k, m) in enumerate(f.items())}
    out = {k: {"trades": len(x), "sharpe": sh(x, days), "net_bp": bp(x), "net_usd": float(T2.usd(x).mean()) if len(x) else None,
               **strip(q)} for k, (x, q) in b.items()}
    rng = np.random.default_rng(seed)
    pct = T2.pct(t); row = t["row"].to_numpy(np.int64)
    S, B = np.empty(draws), np.empty(draws)
    for q in range(draws):
        m = own[block_perm(len(days), rng)][row]
        S[q] = lc.sharpe(np.bincount(row[m], pct[m], len(days))); B[q] = pct[m].mean() * 100 if m.any() else -np.inf
    s0, b0 = out["gamma"]["sharpe"], out["gamma"]["net_bp"]
    out["shuffled labels"] = {"sharpe_mean": S.mean(), "sharpe_p95": np.percentile(S, 95), "net_bp_mean": B.mean(), "net_bp_p95": np.percentile(B, 95),
                              "share_beaten_sharpe": (S < s0).mean(), "share_beaten_bp": (B < b0).mean()}
    beats = {k: {"sharpe": s0 > out[k]["sharpe"], "bp": b0 > out[k]["net_bp"], "usd": out["gamma"]["net_usd"] > out[k]["net_usd"]}
             for k in ("all days", "opposite gamma", "VIX instead")}
    beats["95% of shuffled labels"] = {"sharpe": (S < s0).mean() >= 0.95, "bp": (B < b0).mean() >= 0.95}
    out["beats"] = beats
    out["gamma_helps"] = all(v["sharpe"] and v["bp"] for v in beats.values())
    out["brake_minus_gas_gross"] = (lambda x, y: diff(x, y) if kind == "brake" else diff(y, x))(b["gamma"][1], b["opposite gamma"][1])
    return out


def grid(D, rule, A, AT, R):
    rows = []
    for nm, r, g, key, ix in G.versions():
        if r != rule:
            continue
        m = R[g, G.KIND[rule]]
        t, tv = G.keep(A[key], m), G.keep(AT[key], m)
        a, b = K.metrics(t, D.days), K.metrics(tv, D.days)
        rows.append({"rule": rule, "version": nm, "as_sent": nm == G.SENT[rule], "ix": ix, "key": key, "reg": g, **a,
                     "gross_pts_trade": float(T2.gross_pts(t).mean()) if len(t) else None,
                     **{f"tv_{k}": v for k, v in b.items() if k.endswith(("_main", "_usd_yr", "_usd_trade")) or k == "trades"}})
    rob = lc.robust({r["ix"]: r["p1_main"] for r in rows})
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    ok = [r for r in rows if r["p1_n"] >= 30]
    return rows, max(ok or rows, key=lambda r: r["robust_p1"])


def full(t, tv, days):
    """Everything the lab reports on one version."""
    def one(x):
        r = T2.dollar_report(x, days)
        r["trades_a_year"] = len(x) / ((days[-1] - days[0] + 1) / 365.25)
        r.update(K.hold(x)); r["costs"] = T2.cost_table(x, days)
        r["exits"] = {"target": int((x["xt"] == 0).sum()), "time": int(x["timed"].sum()), "stop": int(((x["xt"] == 1) & ~x["timed"]).sum())}
        return {"metrics": K.metrics(x, days), "dollars": r, "avg": strip(boot(x))}
    out = {"strict": one(t), "tv": one(tv)}
    R_ = (T2.gross_pts(t) - t["cpt"]) / t["risk"]
    out["t_R"] = {**lc.ttest_R(R_, 81), "avg_R": float(R_.mean())}
    out["t_pct"] = lc.ttest_R(T2.pct(t), 81)
    out["mc_usd"] = lc.trade_order_mc(T2.usd(t), n=10000)
    return out


def regime_table(A, R, rule):
    """The reel's central claim: the same trades in the brake and in the gas regime, every trade set, all 3 splits."""
    out = {}
    for key, t in A.items():
        if key[0] != rule:
            continue
        for g in G.REG:
            a, b = boot(G.keep(t, R[g, "brake"]), seed=1), boot(G.keep(t, R[g, "gas"]), seed=2)
            out[" | ".join([g, *map(str, key[1:])])] = {"brake": strip(a), "gas": strip(b), "brake_minus_gas_gross": diff(a, b)}
    return out


def splits(D, rule, row, R):
    """Report-only variants and the kept / removed groups of one version."""
    way = 0; kind = G.KIND[rule]; m = R[row["reg"], kind]; kw, ex = G.sets()[row["key"]]
    f = G.sig_a if rule == "A" else G.sig_b
    go = lambda **q: G.keep(G.trades(D, f(D, **{**kw, **q}), ex, way), m)  # noqa: E731
    out = {"TWAP instead of VWAP": go(line="twap")}
    if rule == "A":
        off = go(absorb=False)
        nol = go(line=None)
        out.update({"all signals (absorption off)": off, "  of these: absorption yes": off[off["absorb"]], "  of these: absorption NO (removed)": off[~off["absorb"]],
                    "no VWAP condition": nol, "  of these: above VWAP": nol[nol["above"]], "  of these: below VWAP (removed)": nol[~nol["above"]],
                    "no VWAP, absorption off": go(line=None, absorb=False),
                    "at least TWO earlier touches": go(need=2),
                    "mirror short, close below VWAP": go(side=-1), "mirror short, no VWAP condition": go(side=-1, line=None)})
        x = go(line=None, absorb=False)
        out.update({"  no VWAP, abs. off: above VWAP": x[x["above"]], "  no VWAP, abs. off: below VWAP": x[~x["above"]]})
    return {k: short(v.reset_index(drop=True), D.days) for k, v in out.items()}


def real(mk, picks=None, R=None, tag=""):
    t0 = time.time()
    D = G.Day5(G.load(mk), mk)
    R0 = R is None
    R = G.regimes(D.days) if R0 else R(D.days)
    RV = G.regimes_vix(D.days)
    A, AT = G.all_sets(D, 0), G.all_sets(D, 1)
    res = {"market": mk, "days": len(D.days), "half_days": int(D.half.sum()), "vix_sign_cut": RV["cut"],
           "share_of_days": {f"{g} {k}": {p: float(R[g, k][(D.days >= a) & (D.days < b)].mean()) for p, a, b in K.bounds()} for g in G.REG for k in ("brake", "gas")}}
    allrows = []
    for rule in "AB":
        rows, pk = grid(D, rule, A, AT, R)
        allrows += rows
        if picks:
            pk = next(r for r in rows if r["version"] == picks[rule])
        sent = next(r for r in rows if r["as_sent"])
        rep = {"n_versions": len(rows), "sent": sent["version"], "pick_version": pk["version"], "pick_robust_p1": pk["robust_p1"],
               "positive": {p: int(sum(r[f"{p}_main"] > 0 for r in rows)) for p in ("p1", "p2", "p3", "all")},
               "positive_all_periods": int(sum(min(r[f"{p}_main"] for p in ("p1", "p2", "p3")) > 0 for r in rows)),
               "positive_before_cost": int(sum(r["all_gross"] > 0 for r in rows)),
               "versions_gamma_beats_all_four": 0, "regimes": regime_table(A, R, rule)}
        rep["sd_p1"] = float(np.std([r["p1_main"] for r in rows], ddof=1))
        for w, r in (("as_sent", sent), ("pick", pk)):
            m = R[r["reg"], G.KIND[rule]]
            t, tv = G.keep(A[r["key"]], m), G.keep(AT[r["key"]], m)
            rep[w] = {"version": r["version"], "robust_p1": r["robust_p1"], **full(t, tv, D.days),
                      "controls": controls(A[r["key"]], D.days, R, RV, r["reg"], G.KIND[rule]), "splits": splits(D, rule, r, R)}
            t.to_csv(G.SCR / f"trades_{mk}_{rule}_{w}{tag}.csv", index=False)
            tv.to_csv(G.SCR / f"trades_{mk}_{rule}_{w}_tv{tag}.csv", index=False)
        help_ = {}
        for r in rows:
            c = controls(A[r["key"]], D.days, R, RV, r["reg"], G.KIND[rule], draws=200)
            help_[r["version"]] = c["gamma_helps"]; r["gamma_helps"] = c["gamma_helps"]
            r["opposite_bp"] = c["opposite gamma"]["net_bp"]; r["own_bp"] = c["gamma"]["net_bp"]; r["all_days_bp"] = c["all days"]["net_bp"]
            r["vix_bp"] = c["VIX instead"]["net_bp"]; r["labels_beaten_bp"] = c["shuffled labels"]["share_beaten_bp"]
        rep["versions_gamma_beats_all_four"] = int(sum(help_.values()))
        res[rule] = rep
        for w in ("as_sent", "pick"):
            q = rep[w]; s, v = q["strict"]["metrics"], q["tv"]["metrics"]
            print(mk, rule, w, q["version"], "rob", q["robust_p1"], "n", s["trades"], "strict", [s[f"{p}_main"] for p in ("p1", "p2", "p3", "all")],
                  "tv", [v[f"{p}_main"] for p in ("p1", "p2", "p3", "all")], "$/yr", s["all_usd_yr"], "gamma helps", q["controls"]["gamma_helps"])
        print(rule, "positive", rep["positive"], "gross+", rep["positive_before_cost"], "helps in", rep["versions_gamma_beats_all_four"], f"{time.time() - t0:.0f}s", flush=True)
    pd.DataFrame([{k: v for k, v in r.items() if k not in ("ix", "key")} for r in allrows]).to_csv(G.SCR / f"versions_{mk}{tag}.csv", index=False)
    json.dump(clean(res), open(G.SCR / f"real_{mk}{tag}.json", "w"), indent=1)
    return res


def shuffle(a, b):
    """Draws a..b-1, NQ, on gvB's grid and seeds."""
    import gvA_shuf as S
    e, half = K.load()
    s = S.Shuf({**e, "half": half})
    R = G.regimes(e["days"])
    f = G.SCR / f"shuf_{a}_{b}.csv"
    done = sum(1 for _ in open(f)) - 1 if f.exists() else 0
    t0 = time.time()
    for q in range(a + done, b):
        D = G.Day5(G.rth({k: v for k, v in s.draw([1, q]).items() if k not in ("idx", "half")}, half))
        A = G.all_sets(D)
        P = {k: T2.pct(t) for k, t in A.items()}
        row = {"draw": q}
        for nm, rule, g, key, _ in G.versions():
            r = A[key]["row"].to_numpy(np.int64); m = R[g, G.KIND[rule]][r]
            row[f"{rule}|{nm}"] = lc.sharpe(np.bincount(r[m], P[key][m], len(D.days)))
        pd.DataFrame([row]).to_csv(f, mode="a", header=not f.exists(), index=False)
        if q % 20 == 0:
            print(q, f"{time.time() - t0:.0f}s", flush=True)


def rw(seeds=(1, 2, 3, 4), n_days=2600):
    """Made-up driftless markets, the real gamma labels laid on them in order."""
    e, _ = K.load()
    R = {k: v[:n_days] for k, v in G.regimes(e["days"]).items()}
    out = []
    for s in seeds:
        m = lc.random_walk_bars(n_days, seed=s, start="2013-01-01", price0=10000.0, session="rth")
        a = {c: m[c].to_numpy(float).reshape(n_days, -1)[:, -390:] for c in ("open", "high", "low", "close", "volume")}
        days = np.array([x.toordinal() for x in pd.bdate_range("2013-01-01", periods=n_days)])
        D = G.Day5({"days": days, "o": a["open"], "h": a["high"], "l": a["low"], "c": a["close"], "v": a["volume"], "half": np.zeros(n_days, bool)})
        for way in (0, 1):
            A = G.all_sets(D, way)
            for nm, rule, g, key, _ in G.versions():
                t = G.keep(A[key], R[g, G.KIND[rule]])
                out.append({"rule": rule, "way": "tv" if way else "strict", "seed": s, "version": nm, "gross": sh(t, days, "gross"), "net": sh(t, days), "gross_bp": bp(t, "gross"), "n": len(t)})
    d = pd.DataFrame(out)
    print(d.groupby(["rule", "way"])[["gross", "net", "gross_bp", "n"]].mean().round(3))
    print(d.groupby(["rule", "way", "seed"])[["gross", "net"]].mean().round(2))
    json.dump(clean(d.groupby(["rule", "way"])[["gross", "net", "gross_bp", "n"]].mean().reset_index().to_dict("records")), open(G.SCR / "rw.json", "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "real":
        real(a[1]) if a[1] == "NQ" else real("ES", picks={r: json.load(open(G.SCR / "real_NQ.json"))[r]["pick"]["version"] for r in "AB"})
    elif a[0] == "shuffle":
        shuffle(int(a[1]), int(a[2]))
    else:
        rw()
