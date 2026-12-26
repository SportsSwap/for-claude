"""Tester mom4e: M03 t-stat trend in full + the extension grids of M02 (breakout) and M06 (cubic).
Declaration: results/research_bots/momentum4/DECLARATION.md (mom4e addenda). Run from pa_lab with LAB_UNLOCK=final_test:
  .venv/bin/python -I scripts/research_bots/momentum4/mom4e_run.py main|shuffle|placebo|rw|log
Uses mom4_core (bars, backtest, luck helpers) and mom4_rules (the thread's M02 / M06 code) read-only.
"""
import csv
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
import mom4_core as K  # noqa: E402
import mom4_rules as R  # noqa: E402
import mom4e_tstat as T  # noqa: E402

RULES = ("M03", "M02", "M06")
TFS = ("1D", "4h")
SCALES = (0.5, 1.0, 2.0)
DIRS = ("L", "LS")
WORK = K.SCR.parent / "mom4e"


def scaled(ns, s):
    return tuple(T.half_up(n * s) for n in ns)


def expo_ls(rule, W, scale, bpd, thr=2.0):
    """Long/short exposure at every bar of W (Open/High/Low/Close)."""
    if rule == "M03":
        return T.exposure(W, scale, bpd, thr)
    v = R.ewvol(W, span=35 * bpd, bpy=252 * bpd)
    if rule == "M02":
        f = R.breakout_forecast(W, scaled((20, 40, 80, 160, 320), scale))
    else:
        f = R.cubic_forecast(W, scaled((16, 32, 64, 128, 256), scale))
    return R.forecast_to_exposure(W, f, v).to_numpy(float)


def versions(rules=RULES):
    return [{"rule": r, "tf": t, "scale": s, "dir": d} for r in rules for t in TFS for s in SCALES for d in DIRS]


def vname(v):
    return f"{v['rule']}_{v['tf']}_x{v['scale']:g}_{v['dir']}"


def markets(bars, ndx):
    return {"1D": K.market("1D", bars, ndx), "4h": K.market("4h", bars)}


def exposures(mks, rules=RULES):
    return {(r, t, s): expo_ls(r, mks[t]["W"], s, mks[t]["bpd"])[mks[t]["n_warm"]:]
            for r in rules for t in TFS for s in SCALES}


def run_all(mks, ex, cost="real", rules=RULES):
    return {vname(v): K.run(mks[v["tf"]], ex[(v["rule"], v["tf"], v["scale"])], 1, v["dir"] == "L", cost)
            for v in versions(rules)}


def whole_sharpes(res, days):
    return np.array([K.period_sharpes(days, r["pct"])["all"] for r in res.values()])


def robust_pick(rows, rule):
    """rows: list of dicts with rule/tf/scale/dir/sh_p1/changes_p1. Adds 'robust'; returns the best eligible row."""
    mine = [r for r in rows if r["rule"] == rule]
    for t in TFS:
        for d in DIRS:
            g = {(SCALES.index(r["scale"]),): r for r in mine if r["tf"] == t and r["dir"] == d}
            for ix, sc in K.robust({ix: r["sh_p1"] for ix, r in g.items()}).items():
                g[ix]["robust"] = sc
    ok = [r for r in mine if r["changes_p1"] >= 30] or mine
    return max(ok, key=lambda r: r["robust"])


# ------------------------------------------------------------------ benchmarks
def pick54(b4, days):
    """momentum_cross pick (#54): 4h, k 50, z 0.5, long only, opposite exit, at real cost (its own code)."""
    import momx_engine as E
    c = b4["c"].to_numpy(float)
    r = E.run_version(b4["o"].to_numpy(float), b4["h"].to_numpy(float), b4["l"].to_numpy(float), c, 50, 0.5, False,
                      False, b4["gapn"].to_numpy(bool))
    TT = {"c": c, "di": np.searchsorted(days, b4["day"].to_numpy(np.int64))}
    return E.daily_series(TT, r, len(days), cost_pts=K.MNQ_PTS)


def bench_stats(days, pts, pct):
    sh = K.period_sharpes(days, pct)
    u = pts * 2.0
    eq = np.cumsum(u)
    mo = pd.Series(u).groupby([dt.date.fromordinal(int(d)).strftime("%Y%m") for d in days]).sum()
    yr = pd.Series(u).groupby([dt.date.fromordinal(int(d)).year for d in days]).sum()
    return {"sharpe": sh, "usd_year": float(u.sum() / ((days[-1] - days[0] + 1) / 365.25)),
            "worst_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
            "worst_month": float(mo.min()), "per_year": {int(k): float(v) for k, v in yr.items()}}


def gate(ndx, rule="M03", scale=1.0):
    """Old-years gate: Yahoo ^NDX daily, long only, 1993 - 30 Nov 2012, 0.02% a round trip."""
    W = ndx.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close"})
    d = W["date"].map(lambda x: x.toordinal()).to_numpy()
    e = expo_ls(rule, W, scale, 1)
    a, b = dt.date(1993, 1, 1).toordinal(), dt.date(2012, 12, 1).toordinal()
    m = (d >= a) & (d < b)
    o, c = W["Open"].to_numpy(float)[m], W["Close"].to_numpy(float)[m]
    q = K.to_contracts(e[m], 1, True)
    r = K.backtest(o, c, q, np.zeros(m.sum(), bool), pct=0.0002)
    _, pct = K.daily_series(r, c, np.arange(m.sum()), int(m.sum()))
    return {"sharpe": K.sharpe(pct), "sum_pct": float(pct.sum()), "positive": bool(pct.sum() > 0),
            "bh_sharpe": K.sharpe(np.r_[0, np.diff(c) / c[:-1]]), "bh_sum_pct": float((np.diff(c) / c[:-1]).sum() * 100)}


# ------------------------------------------------------------------ stages
def load():
    bars = K.load_bars()
    ndx = K.read_ndx_daily()
    return bars, ndx, markets(bars, ndx)


def grid_rows(mks, ex):
    days = mks["1D"]["days"]
    pm = K.period_masks(days)
    real, hi = run_all(mks, ex), run_all(mks, ex, "pct0.02")
    rows = []
    for v in versions():
        n = vname(v); r = real[n]
        sh = K.period_sharpes(days, r["pct"]); sh2 = K.period_sharpes(days, hi[n]["pct"])
        chg = np.bincount(mks[v["tf"]]["di"], weights=(r["r"]["changed"] > 0).astype(float), minlength=len(days))
        D = K.dollars(mks[v["tf"]], r)
        e = ex[(v["rule"], v["tf"], v["scale"])]
        nz = np.flatnonzero(e != 0)
        first = mks[v["tf"]]["day"][nz[0]] if len(nz) else None
        rows.append({"version": n, **v, **{f"sh_{k}": x for k, x in sh.items()},
                     **{f"sh02_{k}": x for k, x in sh2.items()},
                     **{f"changes_{k}": int(chg[m].sum()) for k, m in pm.items()}, "episodes": D["episodes"],
                     "usd_year": D["usd_year"], "worst_month": D["worst_month"], "worst_drop": D["worst_drop"],
                     "losing_streak": D["longest_losing_streak_episodes"], "days_in_market": D["share_days_in_market"],
                     "avg_contracts": D["avg_contracts_held"], "long_usd": D["long_usd"], "short_usd": D["short_usd"],
                     "first_position_day": dt.date.fromordinal(int(first)).isoformat() if first is not None else ""})
    return rows, real


def full_report(mk, e, long_only):
    days = mk["days"]
    out = {"costs": {}}
    for cn in K.COSTS:
        r = K.run(mk, e, 1, long_only, cn)
        usd = K.NNQ_USD if cn == "nnq" else 2.0
        D = K.dollars(mk, r, usd)
        out["costs"][cn] = {**K.period_sharpes(days, r["pct"]), "usd_year": D["usd_year"], "worst_drop": D["worst_drop"]}
    r = K.run(mk, e, 1, long_only)
    D = K.dollars(mk, r)
    ep = D.pop("_ep_usd")
    out["main"] = {**K.period_sharpes(days, r["pct"]), **D}
    out["points_basis"] = K.period_sharpes(days, r["pts"])
    r5 = K.run(mk, e, 5, long_only)
    D5 = K.dollars(mk, r5); D5.pop("_ep_usd"); D5.pop("per_year")
    out["B5"] = {**K.period_sharpes(days, r5["pct"]), **D5}
    n = len(r["pct"]); k = math.ceil(0.01 * n)
    s = r["pct"].copy(); s[np.argsort(s)[-k:]] = 0
    out["wo_best1pct_days"] = K.period_sharpes(days, s)
    out["ttest_daily"] = {"x186": K.ttest_daily(r["pct"], 186), "x12": K.ttest_daily(r["pct"], 12)}
    out["ttest_episodes"] = K.lc.ttest_R(ep, 186)
    out["mc_episodes"] = K.trade_order_mc(ep)
    mo = pd.Series(r["pts"] * 2.0).groupby([dt.date.fromordinal(int(x)).strftime("%Y%m") for x in days]).sum()
    out["mc_months"] = K.trade_order_mc(mo.to_numpy())
    out["contract_hours"] = {str(int(a)): float((r["r"]["held"] == a).mean()) for a in np.unique(r["r"]["held"])}
    return out, r


def stage_main():
    bars, ndx, mks = load()
    check_bars(bars)
    ex = exposures(mks)
    days = mks["1D"]["days"]
    rows, real = grid_rows(mks, ex)
    rep = {"asof": dt.datetime.now().isoformat(timespec="minutes"), "picks": {}, "reports": {}, "bench": {}}
    for rule in RULES:
        rep["picks"][rule] = dict(robust_pick(rows, rule))
    bh = K.buy_hold(mks["1D"]); p54 = pick54(bars["4h"], days)
    rep["bench"] = {"buy_hold": bench_stats(days, *bh), "pick54": bench_stats(days, *p54)}
    sd_ann = float(np.std([r["sh_all"] for r in rows], ddof=1))
    rep["sd_trials_ann"] = sd_ann
    nt = K.n_trials()
    want = {("M03", *(rep["picks"]["M03"][k] for k in ("tf", "scale", "dir"))): "M03_pick",
            ("M03", "1D", 1.0, "LS"): "M03_as_sent",
            ("M03", "1D", 1.0, "L"): "M03_as_sent_long_only"}
    for rule in ("M02", "M06"):
        want[(rule, *(rep["picks"][rule][k] for k in ("tf", "scale", "dir")))] = rule + "_ext_pick"
        want.setdefault((rule, "1D", 1.0, "L"), rule + "_as_sent_long_only")
    for (rule, tf, sc, d), nm in want.items():
        o, r = full_report(mks[tf], ex[(rule, tf, sc)], d == "L")
        o["dsr_all_trials"] = K.deflated_sharpe(r["pct"], nt + 36, sd_ann)
        o["dsr_186"] = K.deflated_sharpe(r["pct"], 186, sd_ann)
        o["corr_buy_hold"] = float(np.corrcoef(r["pct"], bh[1])[0, 1])
        o["corr_54"] = float(np.corrcoef(r["pct"], p54[1])[0, 1])
        rep["reports"][nm] = {"version": f"{rule}_{tf}_x{sc:g}_{d}", **o}
    # what the |t| > 2 threshold removes (M03 pick, report only)
    p = rep["picks"]["M03"]; mk = mks[p["tf"]]
    e0 = expo_ls("M03", mk["W"], p["scale"], mk["bpd"], thr=0.0)[mk["n_warm"]:]
    r0 = K.run(mk, e0, 1, p["dir"] == "L"); r2 = real[p["version"]]
    dq = r0["r"]["held"] - r2["r"]["held"]
    diff = (r0["r"]["gross"] - r2["r"]["gross"]) * 2.0            # $ of the contracts the threshold changes
    D0 = K.dollars(mk, r0)
    rep["threshold_check"] = {"no_threshold": {**K.period_sharpes(days, r0["pct"]), "usd_year": D0["usd_year"],
                                               "worst_drop": D0["worst_drop"]},
                              "bars_threshold_holds_less": int((dq > 0).sum()),
                              "usd_of_contracts_it_leaves_out": float(diff[dq > 0].sum()),
                              "bars_threshold_holds_more": int((dq < 0).sum()),
                              "usd_of_contracts_it_adds": float(-diff[dq < 0].sum()),
                              "bars_same": int((dq == 0).sum())}
    rep["gate_M03"] = {f"x{s:g}": gate(ndx, "M03", s) for s in (1.0,)}
    WORK.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(WORK / "rows.csv", index=False)
    for rule in RULES:
        d = K.OUT / rule; d.mkdir(parents=True, exist_ok=True)
        f = d / ("versions.csv" if rule == "M03" else "extension.csv")
        pd.DataFrame([r for r in rows if r["rule"] == rule]).round(6).to_csv(f, index=False)
    json.dump(rep, open(WORK / "report.json", "w"), indent=1, default=float)
    print(pd.DataFrame(rows)[["version", "sh_p1", "robust", "sh_p2", "sh_p3", "sh_all", "changes_p1", "episodes",
                              "usd_year", "worst_drop", "days_in_market", "first_position_day"]].round(2).to_string())
    print(json.dumps(rep["bench"], default=float)); print(rep["gate_M03"]); print(rep["threshold_check"])


def check_bars(bars):
    """The shared bars equal bars built from the 2026-free minute copy; nothing after 31 Dec 2025."""
    import momx_data
    b = momx_data.bars_from_minutes(momx_data.load_nq(), 240)
    a = bars["4h"]
    assert len(a) == len(b) and np.allclose(a[["o", "h", "l", "c"]], b[["o", "h", "l", "c"]])
    assert a["day"].max() <= dt.date(2025, 12, 31).toordinal()
    print("bars check OK:", len(a), "4h bars,", len(bars["1D"]), "days, last", dt.date.fromordinal(int(a["day"].max())))


def stage_shuffle(n=1000, chunk=50, seed=20261226):
    bars, ndx, mks = load()
    days = mks["1D"]["days"]
    WORK.mkdir(parents=True, exist_ok=True)
    f = WORK / "shuffle.npy"
    S = np.load(f) if f.exists() else np.zeros((0, len(versions())))
    t0 = time.time()
    while len(S) < n:
        new = []
        for i in range(len(S), min(len(S) + chunk, n)):
            b2 = K.shuffled_bars(bars, "4h", np.random.default_rng([seed, i]))
            m2 = markets(b2, ndx)
            new.append(whole_sharpes(run_all(m2, exposures(m2)), days))
        S = np.vstack([S, new]); np.save(f, S)
        print(len(S), round(time.time() - t0), "s", flush=True)


def stage_placebo(n=2000, seed=7):
    bars, ndx, mks = load()
    days = mks["1D"]["days"]
    ex = exposures(mks)
    q = {vname(v): (v["tf"], K.to_contracts(ex[(v["rule"], v["tf"], v["scale"])], 1, v["dir"] == "L")) for v in versions()}
    rng = np.random.default_rng(seed)
    S = np.zeros((n, len(q)))
    for i in range(n):
        u = rng.random()
        for j, (nm, (tf, qq)) in enumerate(q.items()):
            r = K.run(mks[tf], None, q=K.day_shift(qq, u))
            S[i, j] = K.period_sharpes(days, r["pct"])["all"]
    np.save(WORK / "placebo.npy", S)
    print("placebo done", S.shape)


def stage_rw(n=100):
    """Random walks on 6 bars a day: 3,300 days traded + 800 warm-up days; no drift and with 15% a year drift."""
    out = {}
    for nm, dr in (("no_drift", 0.0), ("drift", 0.15 / 252)):
        A = []
        for s in range(n):
            b = K.random_walk_4h(4100, dr, 0.013, seed=1000 + s)
            first = b["1D"]["day"].iloc[800]
            wu = b["1D"][b["1D"]["day"] < first]
            nd = pd.DataFrame({"date": pd.to_datetime([dt.date.fromordinal(int(x)) for x in wu["day"]]),
                               "open": wu["o"], "high": wu["h"], "low": wu["l"], "close": wu["c"]}).reset_index(drop=True)
            b2 = {k: v[v["day"] >= first].reset_index(drop=True) for k, v in b.items()}
            mk = {"1D": K.market("1D", b2, nd), "4h": K.market("4h", b2)}
            res = run_all(mk, exposures(mk), "gross")
            A.append([K.sharpe(r["pct"]) for r in res.values()] + [K.sharpe(K.buy_hold(mk["1D"])[1])])
        A = np.array(A)
        out[nm] = {"mean": dict(zip([vname(v) for v in versions()] + ["buy_hold"], A.mean(0).round(3).tolist())),
                   "se": float((A.std(0, ddof=1) / math.sqrt(n)).mean()), "n": n}
        print(nm, "mean of all versions", A[:, :-1].mean().round(3), "se per version", round(out[nm]["se"], 3), flush=True)
        json.dump(out, open(WORK / "rw.json", "w"), indent=1)


def stage_eval():
    rows = pd.read_csv(WORK / "rows.csv")
    names = [vname(v) for v in versions()]
    real = rows.set_index("version").loc[names, "sh_all"].to_numpy()
    out = {}
    for nm in ("shuffle", "placebo"):
        S = np.load(WORK / f"{nm}.npy")
        s36, f36 = K.familywise_p(real, S)
        o = {"n": len(S), "versions": {}}
        for k, rule in enumerate(RULES):
            ix = [i for i, v in enumerate(names) if v.startswith(rule)]
            s12, f12 = K.familywise_p(real[ix], S[:, ix])
            for a, i in enumerate(ix):
                o["versions"][names[i]] = {"real": float(real[i]), "null_median": float(np.median(S[:, i])),
                                           "null_p95": float(np.percentile(S[:, i], 95)), "single_p": float(s36[i]),
                                           "family12_p": float(f12[a]), "family36_p": float(f36[i])}
        out[nm] = o
    json.dump(out, open(WORK / "luck.json", "w"), indent=1)
    print(pd.concat({k: pd.DataFrame(v["versions"]).T for k, v in out.items()}, axis=1).round(3).to_string())


def stage_log():
    """One append to TRIALS.csv: 36 grid versions + the report-only no-threshold run."""
    f = K.TRIALS
    if any(ln.startswith("mom4e,") for ln in open(f)):
        print("already logged"); return
    idea = {"M03": "tstat_trend", "M02": "breakout_ext", "M06": "cubic_ext"}
    d = dt.date.today().isoformat()
    L = [["mom4e", idea[v["rule"]], vname(v), "NQ 2012-12..2025-12", d] for v in versions()]
    L.append(["mom4e", "tstat_trend", "M03_pick_no_threshold", "NQ 2012-12..2025-12", d])
    buf = "".join(",".join(x) + "\n" for x in L)
    with open(f, "a") as h:
        h.write(buf)
    print("logged", len(L))


if __name__ == "__main__":
    a = sys.argv[1]
    {"main": stage_main, "shuffle": stage_shuffle, "placebo": stage_placebo, "rw": stage_rw, "eval": stage_eval,
     "log": stage_log}[a](*(int(x) for x in sys.argv[2:]))
