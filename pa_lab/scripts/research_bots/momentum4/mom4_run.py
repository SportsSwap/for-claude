"""Momentum 4 (M04 / M07 / M02 / M06) on NQ with MNQ costs: main grid (18 daily long-only versions), benchmarks
(buy-and-hold MNQ, the momentum-cross #54 pick), pick reports, the 1993-2012 gate, the extension grid (M04, M07),
luck tests (daily and 4h slot shuffles, day-shift placebo, random walks), and the trials log.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py grid|bench|report|gate|ext
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py shuffle1d <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py shuffle4h <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py placebo <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py rw <n_paths>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4_run.py luck|log
Declaration: results/research_bots/momentum4/DECLARATION.md. Data Dec 2012 - 31 Dec 2025 (2026 never read).
"""
import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mom4_core as C  # noqa: E402
import mom4_four as F  # noqa: E402

OUT = C.OUT
SCR = C.SCR
TODAY = "2026-12-26"
MAIN_COSTS = ("real", "pct0.005", "pct0.02", "x2", "bad_fills", "nnq", "gross")
EXT_RULES_MINE = ("M04", "M07")


def jdump(obj, f):
    Path(f).parent.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(f, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


def ctx():
    B = C.load_bars()
    ndx = C.read_ndx_daily()
    return B, ndx, C.market("1D", B, ndx), C.market("4h", B)


def expo(mk1, mk4, v, long_only=None):
    tf = v.get("tf", "1D")
    mk = mk1 if tf == "1D" else mk4
    lo = (v.get("dir", "L") == "L") if long_only is None else long_only
    return mk, F.exposure(v["rule"], mk["W"], v["params"], bpd=mk["bpd"], long_only=lo)[mk["n_warm"]:]


def p1_rebalances(mk, res):
    s, e = C.bound("p1")
    d = mk["day"]
    return int(((res["r"]["changed"] > 0) & (d >= s) & (d < e)).sum())


def stats_row(mk, e, long_only=True, B=1, costs=MAIN_COSTS, prefix=""):
    row = {}
    for cst in costs:
        res = C.run(mk, e, B=B, long_only=long_only, cost=cst)
        ps = C.period_sharpes(mk["days"], res["pct"])
        for k, x in ps.items():
            row[f"{prefix}{cst}_sh_{k}"] = x
        if cst == "real":
            dl = C.dollars(mk, res, C.NNQ_USD if cst == "nnq" else C.MNQ_USD)
            row[f"{prefix}usd_year"] = dl["usd_year"]
            row[f"{prefix}worst_drop"] = dl["worst_drop"]
            row[f"{prefix}rebal_p1"] = p1_rebalances(mk, res)
            row[f"{prefix}rebal_year"] = dl["rebalances_a_year"]
            row[f"{prefix}days_in_market"] = dl["share_days_in_market"]
            row[f"{prefix}avg_contracts"] = dl["avg_contracts_held"]
            nz = np.flatnonzero(res["q"] != 0)
            row[f"{prefix}first_position"] = (dt.date.fromordinal(int(mk["day"][nz[0]])).isoformat()
                                               if len(nz) else "never")
    return row


def pick_rule(rows, key="real_sh_p1", min_rebal=30):
    sc = C.robust({r["ix"]: r[key] for r in rows})
    for r in rows:
        r["robust_p1"] = sc[r["ix"]]
    elig = [r for r in rows if r["rebal_p1"] >= min_rebal] or rows
    return max(elig, key=lambda r: r["robust_p1"])


# ------------------------------------------------------------------ main grid
def grid():
    t0 = time.time()
    B, ndx, mk1, mk4 = ctx()
    V = F.main_versions()
    out = {"picks": {}, "positive": {}}
    allrows = []
    for rule in F.RULES:
        rows = []
        for v in [x for x in V if x["rule"] == rule]:
            _, e = expo(mk1, mk4, v, long_only=False)
            r = {"name": v["name"], "rule": rule, "params": F.pstr(rule, v["params"]), "ix": v["ix"],
                 "as_sent": v["as_sent"], **stats_row(mk1, e, True)}
            r.update(stats_row(mk1, e, True, B=5, costs=("real", "pct0.02"), prefix="B5_"))
            r.update(stats_row(mk1, e, False, costs=("real",), prefix="LS_"))
            rows.append(r)
        pk = pick_rule(rows)
        for r in rows:
            r["pick"] = r["name"] == pk["name"]
        df = pd.DataFrame(rows)
        df["ix"] = df["ix"].astype(str)
        (OUT / rule).mkdir(parents=True, exist_ok=True)
        df.to_csv(OUT / rule / "versions.csv", index=False, float_format="%.4f")
        out["picks"][rule] = {"name": pk["name"], "robust_p1": pk["robust_p1"],
                              "first_screen": "pass" if pk["robust_p1"] >= 0.3 else "DEAD (p1 robust Sharpe < 0.3)",
                              **{k: pk[k] for k in pk if k.startswith("real_sh") or k.startswith("pct0.02_sh")}}
        allrows += rows
    A = pd.DataFrame(allrows)
    out["positive"] = {p: int((A[f"real_sh_{p}"] > 0).sum()) for p in ("p1", "p2", "p3", "all")}
    out["positive"]["all_three"] = int(((A.real_sh_p1 > 0) & (A.real_sh_p2 > 0) & (A.real_sh_p3 > 0)).sum())
    out["sd_sharpe_all_versions"] = float(A.real_sh_all.std(ddof=1))
    out["secs"] = round(time.time() - t0, 1)
    jdump(out, OUT / "grid_summary.json")
    print(json.dumps(out, indent=1, default=str))
    print(A[["name", "robust_p1", "real_sh_p1", "real_sh_p2", "real_sh_p3", "real_sh_all", "pct0.02_sh_all",
             "usd_year", "worst_drop", "rebal_p1", "pick"]].round(2).to_string())


# ------------------------------------------------------------------ benchmarks
def bench():
    B, ndx, mk1, mk4 = ctx()
    out = {}
    pts, pc = C.buy_hold(mk1)
    eq = np.cumsum(pts * C.MNQ_USD)
    out["buy_hold"] = {"sharpe": C.period_sharpes(mk1["days"], pc),
                       "usd_year": float(pts.sum() * C.MNQ_USD / ((mk1["days"][-1] - mk1["days"][0] + 1) / 365.25)),
                       "worst_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())}
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in mk1["days"]])
    out["buy_hold"]["per_year"] = {int(y): {"sharpe": C.sharpe(pc[dts.year == y]),
                                            "usd": float(pts[dts.year == y].sum() * C.MNQ_USD)}
                                   for y in sorted(set(dts.year))}
    sys.path.insert(0, str(C.LAB / "scripts" / "research_bots" / "momentum_cross"))
    import momx_run
    G = momx_run.load_G()
    assert np.array_equal(G["days"], mk1["days"])
    v = {"tf": 240, "k": 50, "z": 0.5, "dir": "L", "exit": "opp"}
    d = momx_run.detail(G, v, cost_pts=C.MNQ_PTS, full=True)
    out["momx54"] = {"name": "4h_k50_z0.5_L_opp (testing page #54)",
                     "sharpe": {k: d["periods"][k]["sharpe"] for k in ("p1", "p2", "p3", "all")},
                     "usd_year": d["dollars"]["usd_year"], "worst_drop": d["dollars"]["worst_drop"],
                     "per_year": {y: d["per_year"][y]["usd"] for y in d["per_year"]}}
    np.save(SCR / "bench_pc.npy", np.vstack([pc, d["_pc"]]))
    jdump(out, OUT / "benchmarks.json")
    print(json.dumps({k: {kk: out[k][kk] for kk in ("sharpe", "usd_year", "worst_drop")} for k in out}, indent=1))


# ------------------------------------------------------------------ pick reports
def sydney_times():
    from zoneinfo import ZoneInfo
    ny, sy = ZoneInfo(C.NY), ZoneInfo("Australia/Sydney")
    out = {}
    for d in pd.date_range("2025-01-06", "2025-12-29", freq="7D"):
        cl = dt.datetime(d.year, d.month, d.day, 17, 0, tzinfo=ny).astimezone(sy).strftime("%H:%M")
        op = dt.datetime(d.year, d.month, d.day, 18, 0, tzinfo=ny).astimezone(sy).strftime("%H:%M")
        out.setdefault(f"close {cl} / open {op}", []).append(d.strftime("%d %b"))
    return {k: f"{v[0]} - {v[-1]} ({len(v)} weeks)" for k, v in out.items()}


def detail(mk, e, long_only=True, B=1, ndays_bh=None):
    out = {"costs": {}}
    for cst in C.COSTS:
        res = C.run(mk, e, B=B, long_only=long_only, cost=cst)
        dl = C.dollars(mk, res, C.NNQ_USD if cst == "nnq" else C.MNQ_USD)
        out["costs"][cst] = {"sharpe": C.period_sharpes(mk["days"], res["pct"]), "usd_year": dl["usd_year"],
                             "worst_drop": dl["worst_drop"], "worst_month": dl["worst_month"]}
        if cst == "real":
            main, dmain = res, dl
    ep_usd = dmain.pop("_ep_usd")
    out["dollars"] = dmain
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in mk["days"]])
    mo = pd.Series(main["pts"] * C.MNQ_USD).groupby(dts.year * 100 + dts.month).sum().to_numpy()
    out["ttest_daily_bonf"] = C.ttest_daily(main["pct"], C.BONF_N)
    out["ttest_episodes_bonf"] = C.ttest_daily(ep_usd, C.BONF_N) if len(ep_usd) > 2 else None
    out["trade_order_mc_episodes_usd"] = C.trade_order_mc(ep_usd) if len(ep_usd) > 2 else None
    out["trade_order_mc_months_usd"] = C.trade_order_mc(mo)
    out["_pct"] = main["pct"]
    return out


def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def report():
    B, ndx, mk1, mk4 = ctx()
    gs = json.load(open(OUT / "grid_summary.json"))
    bpc = np.load(SCR / "bench_pc.npy")
    V = {v["name"]: v for v in F.main_versions()}
    n_new = len(trial_rows())
    rep = {"sydney_daily_close_and_open_2025": sydney_times()}
    for rule in F.RULES:
        pk = V[gs["picks"][rule]["name"]]
        _, e_ls = expo(mk1, mk4, pk, long_only=False)
        e = np.maximum(e_ls, 0.0)
        R = {"pick": pk["name"], "main": None}
        d = detail(mk1, e)
        pc = d.pop("_pct")
        R["corr_daily_with_buy_hold"] = float(np.corrcoef(pc, bpc[0])[0, 1])
        R["corr_daily_with_momx54"] = float(np.corrcoef(pc, bpc[1])[0, 1])
        R["deflated_sharpe_all_lab_trials"] = C.deflated_sharpe(pc, C.n_trials() + n_new, gs["sd_sharpe_all_versions"])
        R["deflated_sharpe_186"] = C.deflated_sharpe(pc, C.BONF_N, gs["sd_sharpe_all_versions"])
        R["main"] = d
        d5 = detail(mk1, e, B=5); d5.pop("_pct")
        R["B5"] = {"costs": {k: d5["costs"][k] for k in ("real", "pct0.02")},
                   "dollars": {k: d5["dollars"][k] for k in ("usd_year", "worst_drop", "worst_month",
                                                             "avg_contracts_held", "rebalances_a_year")}}
        dls = detail(mk1, e_ls, long_only=False); dls.pop("_pct")
        R["long_short_report"] = {"costs": {"real": dls["costs"]["real"]},
                                  "long_usd": dls["dollars"]["long_usd"], "short_usd": dls["dollars"]["short_usd"]}
        mkw = C.market("1D", B, ndx, n_warm_bars=600)
        ew = F.exposure(rule, mkw["W"], pk["params"])[mkw["n_warm"]:]
        rw = C.run(mkw, ew)
        R["warmup_600_bars_check"] = C.period_sharpes(mkw["days"], rw["pct"])
        if not pk["as_sent"]:
            va = [v for v in V.values() if v["rule"] == rule and v["as_sent"]][0]
            _, ea = expo(mk1, mk4, va)
            da = detail(mk1, ea); da.pop("_pct")
            R["as_sent"] = {"name": va["name"], "costs": {k: da["costs"][k] for k in ("real", "pct0.02")},
                            "dollars": {k: da["dollars"][k] for k in ("usd_year", "worst_drop")}}
        rep[rule] = R
        print(rule, pk["name"], json.dumps(d["costs"]["real"], default=str), d["dollars"]["usd_year"])
    jdump(rep, OUT / "pick_reports.json")


# ------------------------------------------------------------------ gate (Yahoo ^NDX 1993 - Nov 2012)
def gate():
    ndx = C.read_ndx_daily()
    y = ndx[ndx["date"] < pd.Timestamp("2012-12-01")].reset_index(drop=True)
    W = pd.DataFrame({"Close": y["close"].to_numpy(float)})
    start = int(np.searchsorted(y["date"].to_numpy(), np.datetime64("1993-01-01")))
    day = y["date"].map(lambda x: x.toordinal()).to_numpy(np.int64)[start:]
    mk = {"o": y["open"].to_numpy(float)[start:], "c": y["close"].to_numpy(float)[start:],
          "gapn": np.zeros(len(day), bool), "days": day, "di": np.arange(len(day)), "day": day}
    out = {"window": f"{y.date.iloc[start].date()} - {y.date.iloc[-1].date()}", "cost": "0.02% a round trip per unit"}
    bhp = np.r_[0.0, np.diff(mk["c"]) / mk["c"][:-1] * 100]
    out["buy_hold"] = {"sharpe": C.sharpe(bhp), "sum_pct": float(bhp.sum())}
    for rule in F.RULES:
        e = F.exposure(rule, W, F.as_params(rule, 1.0))[start:]
        res = C.run(mk, e, cost="pct0.02")
        net = res["r"]["gross"] - res["r"]["cost"]
        yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in day]).year
        out[rule] = {"sharpe": C.sharpe(res["pct"]), "sum_pct_of_1_unit": float(res["pct"].sum()),
                     "net_index_points": float(net.sum()), "verdict": "alive" if net.sum() > 0 else "DEAD",
                     "by_decade_sharpe": {f"{a}-{b}": C.sharpe(res["pct"][(yrs >= a) & (yrs <= b)])
                                          for a, b in ((1993, 1999), (2000, 2002), (2003, 2007), (2008, 2012))},
                     "days_in_market": float((res["r"]["held"] != 0).mean())}
    out["buy_hold"]["by_decade_sharpe"] = {f"{a}-{b}": C.sharpe(bhp[(yrs >= a) & (yrs <= b)])
                                           for a, b in ((1993, 1999), (2000, 2002), (2003, 2007), (2008, 2012))}
    jdump(out, OUT / "gate_1993_2012.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ extension (M04, M07)
def ext():
    B, ndx, mk1, mk4 = ctx()
    summ = {}
    for rule in EXT_RULES_MINE:
        rows = []
        for v in F.ext_versions((rule,)):
            mk, e = expo(mk1, mk4, v)
            r = {"name": v["name"], "rule": rule, "tf": v["tf"], "dir": v["dir"], "scale": v["scale"],
                 "params": F.pstr(rule, v["params"]), **stats_row(mk, e, v["dir"] == "L")}
            r["ix"] = (("1D", "4h").index(v["tf"]), ("L", "LS").index(v["dir"]), v["ix"][0])
            rows.append(r)
        sc = {}
        for tf in ("1D", "4h"):
            for d in ("L", "LS"):
                g = [r for r in rows if r["tf"] == tf and r["dir"] == d]
                s = C.robust({(r["ix"][2],): r["real_sh_p1"] for r in g})
                for r in g:
                    r["robust_p1"] = s[(r["ix"][2],)]
        elig = [r for r in rows if r["rebal_p1"] >= 30] or rows
        pk = max(elig, key=lambda r: r["robust_p1"])
        for r in rows:
            r["pick"] = r["name"] == pk["name"]
        df = pd.DataFrame(rows); df["ix"] = df["ix"].astype(str)
        df.to_csv(OUT / rule / "extension.csv", index=False, float_format="%.4f")
        v = [x for x in F.ext_versions((rule,)) if x["name"] == pk["name"]][0]
        mk, e = expo(mk1, mk4, v)
        d = detail(mk, e, long_only=v["dir"] == "L"); d.pop("_pct")
        summ[rule] = {"pick": pk["name"], "robust_p1": pk["robust_p1"],
                      "costs": {k: d["costs"][k] for k in ("real", "pct0.02", "x2")},
                      "dollars": strip(d["dollars"]), "ttest_daily_bonf": d["ttest_daily_bonf"],
                      "positive_real": {p: int((df[f"real_sh_{p}"] > 0).sum()) for p in ("p1", "p2", "p3", "all")},
                      "positive_all_three": int(((df.real_sh_p1 > 0) & (df.real_sh_p2 > 0) & (df.real_sh_p3 > 0)).sum())}
        print(rule, df[["name", "robust_p1", "real_sh_p1", "real_sh_p2", "real_sh_p3", "real_sh_all", "usd_year",
                        "worst_drop", "rebal_p1", "first_position", "pick"]].round(2).to_string())
    jdump(summ, OUT / "extension_M04_M07.json")


# ------------------------------------------------------------------ luck: shuffles, placebo, random walk
def all_versions():
    """The 18 main versions, then the 48 extension versions of the four rules (the 66 of the declaration)."""
    return F.main_versions() + F.ext_versions(F.RULES)


def _sharpes(mk1, mk4, V):
    out = np.empty(len(V))
    for i, v in enumerate(V):
        mk, e = expo(mk1, mk4, v)
        res = C.run(mk, e, long_only=v.get("dir", "L") == "L")
        out[i] = C.sharpe(res["pct"])
    return out


def shuffle(level, n, seed):
    B, ndx, mk1, mk4 = ctx()
    V = F.main_versions() if level == "1D" else all_versions()
    rng = np.random.default_rng(seed)
    mat = np.empty((n, len(V)))
    t0 = time.time()
    for i in range(n):
        Bs = C.shuffled_bars(B, level, rng)
        m1 = C.market("1D", Bs, ndx)
        m4 = C.market("4h", Bs) if level == "4h" else None
        mat[i] = _sharpes(m1, m4, V)
        if i % 25 == 0 or i == n - 1:
            print(level, i, round(time.time() - t0, 1), "s", flush=True)
            np.savez(SCR / f"shuffle{level}_seed{seed}.npz", mat=mat[:i + 1], names=[v["name"] for v in V])


def placebo(n, seed):
    B, ndx, mk1, mk4 = ctx()
    V = all_versions()
    Q = []
    for v in V:
        mk, e = expo(mk1, mk4, v)
        Q.append((mk, C.to_contracts(e, 1, v.get("dir", "L") == "L")))
    real = np.array([C.sharpe(C.run(mk, None, q=q)["pct"]) for mk, q in Q])
    rng = np.random.default_rng(seed)
    mat = np.empty((n, len(V)))
    for i in range(n):
        u = rng.uniform(0.05, 0.95)
        mat[i] = [C.sharpe(C.run(mk, None, q=C.day_shift(q, u))["pct"]) for mk, q in Q]
    np.savez(SCR / f"placebo_seed{seed}.npz", mat=mat, real=real, names=[v["name"] for v in V])
    print("placebo done", n)


def rwalk(n_paths):
    B, ndx, mk1, mk4 = ctx()
    c = mk1["c"]
    r = c[1:] / c[:-1] - 1
    r = r[~mk1["gapn"][:-1]]
    mu, sig = float(r.mean()), float(r.std())
    V1 = F.main_versions()
    V4 = [v for v in F.ext_versions(EXT_RULES_MINE) if v["tf"] == "4h"]
    nW, nT = len(mk1["W"]), len(c)
    out = {"daily_mean_return": mu, "daily_sd": sig, "paths": n_paths}
    for lab, drift in (("no_drift", 0.0), ("nq_drift", mu)):
        S1, S1c, S4, BH = [], [], [], []
        for p in range(n_paths):
            o, h, l, cc = C.random_walk_daily(nW, drift, sig, seed=1000 + p, price0=1000.0)
            W = pd.DataFrame({"Close": cc})
            mk = {"o": o[-nT:], "c": cc[-nT:], "gapn": np.zeros(nT, bool), "days": np.arange(nT),
                  "di": np.arange(nT), "day": np.arange(nT)}
            row, rowc = [], []
            for v in V1:
                e = F.exposure(v["rule"], W, v["params"])[-nT:]
                row.append(C.sharpe(C.run(mk, e, cost="gross")["pct"]))
                rowc.append(C.sharpe(C.run(mk, e, cost="pct0.005")["pct"]))
            S1.append(row); S1c.append(rowc)
            BH.append(C.sharpe(np.diff(cc[-nT:]) / cc[-nT:-1]))
            Bq = C.random_walk_4h(nT, drift, sig, seed=5000 + p, price0=1000.0)
            m4 = C.market("4h", Bq)
            S4.append([C.sharpe(C.run(m4, F.exposure(v["rule"], m4["W"], v["params"], bpd=6,
                                                    long_only=v["dir"] == "L"), long_only=v["dir"] == "L",
                                      cost="gross")["pct"]) for v in V4])
        S1, S1c, S4 = np.array(S1), np.array(S1c), np.array(S4)
        se = lambda x: (x.std(axis=0, ddof=1) / math.sqrt(len(x)))
        out[lab] = {"daily_main_mean_sharpe_gross": dict(zip([v["name"] for v in V1], S1.mean(axis=0).round(3))),
                    "daily_main_se": dict(zip([v["name"] for v in V1], se(S1).round(3))),
                    "daily_main_mean_at_0.005pct": float(S1c.mean()),
                    "daily_overall_mean": float(S1.mean()), "path_buy_hold_mean_sharpe": float(np.mean(BH)),
                    "h4_mean_sharpe_gross": dict(zip([v["name"] for v in V4], S4.mean(axis=0).round(3))),
                    "h4_se": dict(zip([v["name"] for v in V4], se(S4).round(3))),
                    "h4_overall_mean_L": float(S4[:, [v["dir"] == "L" for v in V4]].mean()),
                    "h4_overall_mean_LS": float(S4[:, [v["dir"] == "LS" for v in V4]].mean())}
        print(lab, out[lab]["daily_overall_mean"], out[lab]["h4_overall_mean_L"], out[lab]["h4_overall_mean_LS"],
              flush=True)
    jdump(out, OUT / "random_walk.json")


def luck():
    B, ndx, mk1, mk4 = ctx()
    gs = json.load(open(OUT / "grid_summary.json"))
    out = {}
    for level in ("1D", "4h"):
        fs = sorted(SCR.glob(f"shuffle{level}_seed*.npz"))
        if not fs:
            continue
        mat = np.vstack([np.load(f)["mat"] for f in fs])
        names = list(np.load(fs[0])["names"])
        V = F.main_versions() if level == "1D" else all_versions()
        assert names == [v["name"] for v in V]
        real = _sharpes(mk1, mk4, V)
        single, fam = C.familywise_p(real, mat)
        res = {"n_shuffles": int(mat.shape[0]), "n_versions": len(V),
               "null_max_median": float(np.median(mat.max(axis=1))),
               "null_max_p95": float(np.percentile(mat.max(axis=1), 95)), "versions": {}}
        for i, v in enumerate(V):
            res["versions"][v["name"]] = {"real": float(real[i]), "single_p": float(single[i]),
                                          "familywise_p": float(fam[i]), "null_median": float(np.median(mat[:, i])),
                                          "null_p95": float(np.percentile(mat[:, i], 95))}
        out[f"slot_shuffle_{level}"] = res
    fs = sorted(SCR.glob("placebo_seed*.npz"))
    if fs:
        mat = np.vstack([np.load(f)["mat"] for f in fs])
        real = np.load(fs[0])["real"]
        names = list(np.load(fs[0])["names"])
        s18, f18 = C.familywise_p(real[:18], mat[:, :18])
        s66, f66 = C.familywise_p(real, mat)
        out["day_shift_placebo"] = {"n": int(mat.shape[0]), "versions": {
            nm: {"real": float(real[i]), "single_p": float(s66[i]),
                 "familywise_p_18": float(f18[i]) if i < 18 else None, "familywise_p_66": float(f66[i]),
                 "null_median": float(np.median(mat[:, i]))} for i, nm in enumerate(names)}}
    out["picks"] = {r: gs["picks"][r]["name"] for r in F.RULES}
    jdump(out, OUT / "luck.json")
    for r, nm in out["picks"].items():
        print(r, nm, {k: (out[k]["versions"].get(nm) if k in out else None) for k in
                      ("slot_shuffle_1D", "slot_shuffle_4h", "day_shift_placebo")})


# ------------------------------------------------------------------ trials
def trial_rows():
    w = "NQ 2012-12..2025-12"
    rows = [f"mom4,momentum4_main,{v['name']},{w},{TODAY}" for v in F.main_versions()]
    rows += [f"mom4,momentum4_ext,{v['name']},{w},{TODAY}" for v in F.ext_versions(EXT_RULES_MINE)]
    rows += [f"mom4,momentum4_gate,{r}_as_sent_1D_L,NDX 1993..2012-11,{TODAY}" for r in F.RULES]
    rows += [f"mom4,momentum4_report,{r}_pick_B5+LS+warmup600,{w},{TODAY}" for r in F.RULES]
    return rows


def log():
    flag = OUT / ".trials_logged"
    if flag.exists():
        print("already logged"); return
    rows = trial_rows()
    with open(C.TRIALS, "a") as f:
        f.write("".join(r + "\n" for r in rows))
    flag.write_text(f"{len(rows)} rows appended {TODAY}\n")
    print("appended", len(rows))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("shuffle1d", "shuffle4h"):
        shuffle("1D" if cmd == "shuffle1d" else "4h", int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "placebo":
        placebo(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "rw":
        rwalk(int(sys.argv[2]))
    else:
        {"grid": grid, "bench": bench, "report": report, "gate": gate, "ext": ext, "luck": luck, "log": log}[cmd]()
