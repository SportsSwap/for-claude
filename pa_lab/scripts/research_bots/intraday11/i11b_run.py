"""Runner. From pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/intraday11/i11b_run.py <step>
real | shuffle <n> <seed> | rw | report | trials"""
import csv
import datetime as dt
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11b_core as K  # noqa: E402
import i11b_rules as R  # noqa: E402
import momx_stats as XS  # noqa: E402

lc, OUT, SCR = K.lc, K.OUT, K.SCR
RULES = ("I22", "I09", "I21", "I24")


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 5)
    if isinstance(x, np.integer):
        return int(x)
    return x


def grid(D, rule):
    rows = []
    for ix, v in R.versions(rule):
        s, t = K.metrics(R.run(D, rule, v), D.days), K.metrics(R.run(D, rule, v, way=1), D.days)
        rows.append({"version": R.vname(rule, v), "as_sent": v == R.AS_SENT[rule], "ix": ix, "v": v, **s,
                     **{f"tv_{k}": x for k, x in t.items() if k.endswith(("_main", "_usd_yr", "_hi"))}})
    rob = lc.robust({r["ix"]: r["p1_main"] for r in rows})
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    return rows, max(rows, key=lambda r: r["robust_p1"])


def variants(D, rule, v):
    """Report-only versions of the as-sent rule or the pick: {name: trades}."""
    if rule == "I22":
        k, T = v
        return {"no stop": R.i22(D, k, T, stop=False), "decided at the 09:35 close (5-minute chart)": R.i22(D, k, T, dec=4),
                "target must be passed by 1 tick": R.i22(D, k, T, thru=0.25),
                "REMOVED by the band: days inside it": R.i22(D, k, T, inside=True)}
    if rule == "I09":
        H, k = v
        return {"no stop": R.i09(D, H, k, stop=False), "same-time-of-day stdev, 20 days": R.i09(D, H, k, how="tod"),
                "REMOVED by the band: ordinary days": R.i09(D, H, k, inside=True)}
    if rule == "I21":
        m, t = v
        return {"enter at 4 ATR instead": R.i21(D, (4.0, 4.0), t)}
    f = R.feats24(D)
    full = R.i24(D, *v, f=f)
    out = {}
    for nm, kw in (("noise band", {"use_noise": False}), ("efficiency ratio", {"use_er": False}),
                   ("average slope", {"use_slope": False})):
        t = R.i24(D, *v, f=f, **kw)
        key = set(zip(full["day"], full["ebar"], full["side"]))
        out[f"without the {nm}"] = t
        out[f"REMOVED by the {nm}"] = t[[x not in key for x in zip(t["day"], t["ebar"], t["side"])]]
    if v == (0.5, 5.0):
        for a, b in ((0.6, 5.0), (0.6, 7.0), (0.5, 7.0), (0.5, 0.0)):
            out[f"outside the grid: ER {a:g}, " + (f"trail {b:g}" if b else "no trail")] = R.i24(D, a, b, f=f)
    return out


def short(m):
    return {k: m[k] for k in ("trades", "U_main", "p1_main", "p2_main", "p3_main", "all_main", "all_gross", "U_usd_yr",
                              "all_usd_yr", "all_usd_trade")}


def dollars(tr, days):
    r = K.T2.dollar_report(tr, days)
    u = K.usd(tr)
    r["worst_drop_U"] = round(K.drop_usd(u[tr["day"].to_numpy() < K.d(2019, 5, 1)]), 0)
    r["trades_a_year"] = round(len(tr) / ((days[-1] - days[0] + 1) / 365.25), 1)
    r["nano_usd_per_year"] = round(float(K.usd(tr, "nano").sum()) / ((days[-1] - days[0] + 1) / 365.25), 0)
    r["sender_cost_usd_per_year"] = round(float(K.usd(tr, "sender").sum()) / ((days[-1] - days[0] + 1) / 365.25), 0)
    r.update(K.hold(tr))
    r["exits"] = {"target": int((tr["xt"] == 0).sum()), "stop": None, "time": None}
    return r


def bench(D):
    n = len(D.days)
    out = {}
    pc = np.where(D.gap, D.O, np.r_[D.O[0], D.C[:-1]])            # no holding over the 2013 data hole
    ses = K.T2.frame(day=D.days, side=1, entry=D.O, exit=D.C, ebar=0, xbar=D.end)
    out["long every session 09:30-16:00"] = {**short(K.metrics(ses, D.days)), "worst_drop": K.drop_usd(K.usd(ses))}
    chg = (D.C - pc) * 2.0
    p = (D.C / pc - 1) * 100
    h = {"worst_drop": K.drop_usd(chg), "all_usd_yr": round(chg.sum() / ((D.days[-1] - D.days[0]) / 365.25))}
    for nm, a, b in K.bounds():
        m = (D.days >= a) & (D.days < b)
        h[f"{nm}_main"] = round(lc.sharpe(p[m]), 3)
        h[f"{nm}_usd_yr"] = round(chg[m].sum() / ((D.days[m][-1] - D.days[m][0]) / 365.25))
    out["holding 1 MNQ"] = h
    return out, p, n


def real():
    t0 = time.time()
    e, half = K.load()
    D = K.Data(e, half)
    print("days", len(D.days), "half", half.sum(), "no 08:00:", int((~D.has8).sum()),
          {y: int(((~D.has8) & (np.array([dt.date.fromordinal(int(x)).year for x in D.days]) == y)).sum())
           for y in range(2012, 2026)}, f"{time.time() - t0:.0f}s")
    res = {"days": len(D.days), "half_days": int(half.sum()), "days_without_0800": int((~D.has8).sum())}
    res["bench"], hold_p, _ = bench(D)
    for rule in RULES:
        rows, pk = grid(D, rule)
        pd.DataFrame([{k: x for k, x in r.items() if k not in ("ix", "v")} for r in rows]).to_csv(
            OUT / rule / "versions.csv", index=False)
        sent = next(r for r in rows if r["as_sent"])
        rep = {"rule": rule, "n_versions": len(rows), "sent": sent["version"], "pick": pk["version"]}
        for p in ("U", "p1", "p2", "p3", "all"):
            rep[f"versions_positive_{p}"] = int(sum(r[f"{p}_main"] > 0 for r in rows))
        for nm, r in (("sent", sent), ("pick", pk)):
            v = r["v"]
            tr, tv = R.run(D, rule, v), R.run(D, rule, v, way=1)
            q = {"version": r["version"], "strict": {k: x for k, x in r.items() if k not in ("ix", "v")},
                 "tv": K.metrics(tv, D.days), "dollars_strict": dollars(tr, D.days), "dollars_tv": dollars(tv, D.days),
                 "variants": {k: short(K.metrics(t, D.days)) for k, t in variants(D, rule, v).items()}}
            for x in ("strict", "tv"):
                q[f"dollars_{x}"].pop("exits")
            u = {}
            for s, t in (("strict", tr), ("tv", tv)):
                en = np.where(t["xt"] == 0, "target", np.where(t["xbar"] >= np.minimum(D.end[np.searchsorted(D.days, t["day"])],
                                                                v[1] - 571 if rule == "I22" else 389), "time", "stop"))
                u[s] = pd.Series(en).value_counts().to_dict()
            q["exits"] = u
            pt = K.T2.per_trade(tr)
            q["t_pct"] = lc.ttest_R(pt["pct"])
            Rr = (K.T2.gross_pts(tr) - tr["cpt"]) / tr["risk"]
            q["t_R"] = {**lc.ttest_R(Rr), "avg_R": float(Rr.mean())}
            q["mc_usd"] = lc.trade_order_mc(pt["usd"].to_numpy(), n=10000)
            q["corr_with_holding"] = float(np.corrcoef(K.daily(tr, D.days), hold_p)[0, 1])
            rep[nm] = q
        rep["sd_p1"] = float(np.std([r["p1_main"] for r in rows], ddof=1))
        res[rule] = rep
        print(rule, "SENT", sent["version"], [sent[f"{p}_main"] for p in ("U", "p1", "p2", "p3", "all")], "U $/yr", sent["U_usd_yr"],
              "| PICK", pk["version"], pk["robust_p1"], [pk[f"{p}_main"] for p in ("U", "p1", "p2", "p3", "all")],
              "tv", [pk[f"tv_{p}_main"] for p in ("p1", "p2", "p3")], "$/yr", pk["all_usd_yr"], "n", pk["trades"],
              f"{time.time() - t0:.0f}s", flush=True)
    json.dump(clean(res), open(SCR / "real.json", "w"), indent=1)


def compare():
    """I24, I09 (and I21, I22) against the lab's noise-area rule, testing page #7 (band 1.5, 20 days, stop at the checks),
    and #54's daily P&L."""
    import r5m_intraday as NI
    e, half = K.load()
    D = K.Data(e, half)
    g = K.T2.C6.load_grid("NQ")
    z = NI.noise_trades(g, NI.noise_sigma(g, 20), 1.5, "check")
    z = K.T2.frame(day=z["day"], side=z["side"], entry=z["entry"], exit=z["exit"], ebar=z["ebar"], xbar=z["xbar"])
    out = {"noise7": {**short(K.metrics(z, D.days)), "worst_drop": K.drop_usd(K.usd(z))}}
    pz = K.daily(z, D.days)
    yrs = (D.days[-1] - D.days[0] + 1) / 365.25
    dl = {}
    for rule in RULES:
        rows = [(v, R.vname(rule, v)) for _, v in R.versions(rule)]
        pick = json.load(open(SCR / "real.json"))[rule]["pick"]["version"]
        for nm, v in (("sent", R.AS_SENT[rule]), ("pick", next(v for v, n in rows if n == pick))):
            t = R.run(D, rule, v)
            p = K.daily(t, D.days); dl[(rule, nm)] = p
            zs = z.groupby(["day", "side"]).agg(eb=("ebar", "min"), xb=("xbar", "max"))
            m = t.merge(zs.reset_index(), on=["day", "side"], how="left")
            same = m["eb"].notna().to_numpy()
            early = (m["ebar"] < m["eb"]).to_numpy() & same
            opp = np.array([(dd, -s) in zs.index for dd, s in zip(t["day"], t["side"])]) & ~same
            u = K.usd(t)
            X = np.c_[np.ones(len(p)), pz]
            b, *_ = np.linalg.lstsq(X, p, rcond=None)
            rs = p - X @ b
            se = np.sqrt(rs @ rs / (len(p) - 2) * np.linalg.inv(X.T @ X)[0, 0])
            cmb = p + pz
            r = {"version": R.vname(rule, v), "trades": len(t), "same_day_same_side_share": same.mean(),
                 "opposite_side_share": opp.mean(), "no_noise_trade_share": 1 - same.mean() - opp.mean(),
                 "entered_before_noise_share_of_same": early.sum() / max(1, same.sum()),
                 "usd_trade_same": u[same].mean(), "usd_trade_opp": u[opp].mean() if opp.any() else None,
                 "usd_trade_none": u[~same & ~opp].mean() if (~same & ~opp).any() else None,
                 "share_of_noise_days_matched": len(set(t["day"][same])) / z["day"].nunique(),
                 "corr_daily": np.corrcoef(p, pz)[0, 1], "alpha_t_vs_noise": b[0] / se, "beta": b[1]}
            for q, a, c in K.bounds():
                k = (D.days >= a) & (D.days < c)
                r[f"both_{q}"] = lc.sharpe(cmb[k]); r[f"noise_{q}"] = lc.sharpe(pz[k]); r[f"own_{q}"] = lc.sharpe(p[k])
            uu = np.zeros(len(D.days)); np.add.at(uu, np.searchsorted(D.days, t["day"]), u)
            np.add.at(uu, np.searchsorted(D.days, z["day"]), K.usd(z))
            r["both_usd_yr"] = uu.sum() / yrs; r["both_worst_drop"] = K.drop_usd(uu)
            out[f"{rule} {nm}"] = r
            print(rule, nm, json.dumps(clean(r)))
    ks = list(dl)
    out["corr_between_rules"] = {f"{a[0]} {a[1]} / {b[0]} {b[1]}": float(np.corrcoef(dl[a], dl[b])[0, 1])
                                 for i, a in enumerate(ks) for b in ks[i + 1:] if a[1] == b[1]}
    print(out["noise7"], clean(out["corr_between_rules"]))
    json.dump(clean(out), open(SCR / "compare.json", "w"), indent=1)


def shuffle(n, seed):
    e, half = K.load()
    S = K.Shuffler(e)
    f = SCR / f"shuf_{seed}.csv"
    done = sum(1 for _ in open(f)) - 1 if f.exists() else 0
    t0 = time.time()
    for q in range(done, n):
        D = K.Data(S.draw(np.random.default_rng([seed, q])), half)
        row = {"draw": q}
        for rule in RULES:
            for _, v in R.versions(rule):
                row[f"{rule}|{R.vname(rule, v)}"] = lc.sharpe(K.daily(R.run(D, rule, v), D.days))
        pd.DataFrame([row]).to_csv(f, mode="a", header=not f.exists(), index=False)
        if q % 20 == 0:
            print(q, f"{time.time() - t0:.0f}s", flush=True)


N_FAMILY = 82 + 95                        # versions declared for the 11 rules + the ~95 the run tried (declaration addenda)


def variant_names(j, rule):
    return sorted({f"{j[rule][w]['version']} | {k}" for w in ("sent", "pick") for k in j[rule][w]["variants"]})


def report():
    """Combine real, shuffle, random walk and the noise-area comparison into one report.json per rule."""
    j = json.load(open(SCR / "real.json"))
    sh = pd.read_csv(SCR / "shuf_1.csv")
    cmpr, rwk = json.load(open(SCR / "compare.json")), json.load(open(SCR / "rw.json"))["mean"]
    cols = [c for c in sh if c != "draw"]
    e, half = K.load()
    D = K.Data(e, half)
    extra = sum(len(variant_names(j, r)) for r in RULES)
    b54 = json.load(open(K.LAB / "results" / "research_bots" / "momentum_cross" / "pick_report.json"))["real"]
    b54 = {**{p: b54["periods"][p]["sharpe"] for p in ("p1", "p2", "p3", "all")},
           "usd_year": b54["dollars"]["usd_year"], "worst_drop": b54["dollars"]["worst_drop"]}
    for rule in RULES:
        rep = j[rule]
        rc = [c for c in cols if c.startswith(rule)]
        vs = {R.vname(rule, v): v for _, v in R.versions(rule)}
        for w in ("sent", "pick"):
            q = rep[w]
            tr = R.run(D, rule, vs[q["version"]])
            pnl = K.daily(tr, D.days)
            x = lc.sharpe(pnl)
            n = len(sh)
            p = lambda a: float((1 + (a >= x).sum()) / (1 + n))  # noqa: E731
            q["luck"] = {"shuffle_draws": n, "shuffle_p_single": p(sh[f"{rule}|{q['version']}"]),
                         "shuffle_p_family_rule": p(sh[rc].max(axis=1)), "shuffle_p_family_i11b_4_rules": p(sh[cols].max(axis=1)),
                         "null_mean_sharpe": float(sh[f"{rule}|{q['version']}"].mean()),
                         "bonferroni_n": N_FAMILY, "p_bonf_pct": min(1, q["t_pct"]["p"] * N_FAMILY),
                         "p_bonf_R": min(1, q["t_R"]["p"] * N_FAMILY),
                         "p_bonf_pct_with_report_only": min(1, q["t_pct"]["p"] * (N_FAMILY + extra)),
                         "p_bonf_R_with_report_only": min(1, q["t_R"]["p"] * (N_FAMILY + extra)),
                         "deflated_all_lab": XS.deflated_sharpe(pnl, XS.n_trials() + N_FAMILY, max(rep["sd_p1"], 1e-6)),
                         "deflated_this_family_only": XS.deflated_sharpe(pnl, N_FAMILY, max(rep["sd_p1"], 1e-6))}
            q["vs_noise_area_7"] = cmpr[f"{rule} {w}"]
        rep["benchmarks"] = {**j["bench"], "#54": b54, "#7 noise area": cmpr["noise7"]}
        rep["random_walk_mean_sharpe"] = {k: v for k, v in rwk.items() if k.startswith(rule)}
        rep["days"] = {k: j[k] for k in ("days", "half_days", "days_without_0800")}
        json.dump(clean(rep), open(OUT / rule / "report.json", "w"), indent=1)
        for w in ("sent", "pick"):
            print(rule, w, rep[w]["version"], json.dumps(clean(rep[w]["luck"])))


def trials():
    j = json.load(open(SCR / "real.json"))
    buf = io.StringIO(); w = csv.writer(buf)
    today = dt.date.today().isoformat(); n = 0
    for rule in RULES:
        for v in [R.vname(rule, v) for _, v in R.versions(rule)] + variant_names(j, rule):
            w.writerow(["i11b", f"intraday11_{rule}", v, "NQ 2012-12..2025-12", today]); n += 1
    with open(XS.TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())
    print("logged", n)


def rw(n_days=2600, seeds=(1, 2, 3, 4)):
    out = {}
    for s in seeds:
        m = lc.random_walk_bars(n_days, seed=s, start="2013-01-01", price0=10000.0)
        loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(K.T2.NY)
        days = np.array(sorted({x.toordinal() for x in loc.dt.date.unique() if x.weekday() < 5}))
        e = K.T2.build_ext(m, days)
        D = K.Data(e, np.zeros(len(days), bool))
        for rule in RULES:
            for way in (0, 1):
                g, a, c = [], [], []
                for _, v in R.versions(rule):
                    t = R.run(D, rule, v, way=way)
                    g.append(lc.sharpe(K.daily(t, days, "gross"))); c.append(lc.sharpe(K.daily(t, days, "main"))); a.append(len(t))
                out[f"{rule} {'TV' if way else 'strict'} seed{s}"] = {"gross_mean": np.mean(g), "net_mean": np.mean(c),
                                                                     "gross_sent": g[4], "net_sent": c[4], "trades": np.mean(a)}
    df = pd.DataFrame(out).T
    df["k"] = [i.rsplit(" ", 1)[0] for i in df.index]
    print(df.groupby("k").mean().round(3)); print(df.round(2).to_string())
    json.dump(clean({"mean": df.groupby("k").mean().to_dict("index"), "each": out}), open(SCR / "rw.json", "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    {"real": real, "rw": rw, "compare": compare, "report": report, "trials": trials}[a[0]]() if a[0] != "shuffle" else shuffle(int(a[1]), int(a[2]))
