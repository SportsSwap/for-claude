"""Momentum threshold cross on NQ (MNQ costs): grid, pick, report, slot shuffle, random walk, trials log.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py grid
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py report
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py shuffle <n> <seed>
    .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py rw
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py luck
    .venv/bin/python -I scripts/research_bots/momentum_cross/momx_run.py log      (ONE append to TRIALS.csv)
Data: Dukascopy NQ minutes Dec 2012 - 31 Dec 2025 only (2026 is never read). Results in
results/research_bots/momentum_cross/.
"""
import datetime as dt
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import momx_data as D  # noqa: E402
import momx_engine as E  # noqa: E402
import momx_stats as S  # noqa: E402

lc = S.lc
OUT = S.LAB / "results" / "research_bots" / "momentum_cross"
SCR = D.SCR
GFILE = SCR / "G_NQ.pkl"
MNQ_PTS, MNQ_USD, TICK = 1.12, 2.0, 0.25
NNQ_PTS, NNQ_USD = 2.25, 0.2                       # E-nano: 0.5-pt tick, slippage in points doubles (round 7 rule)
COSTS = {"real": {"cost_pts": MNQ_PTS}, "x2": {"cost_pts": 2 * MNQ_PTS},
         "bad_fills": {"cost_pts": MNQ_PTS + 4 * TICK}, "pct0.005": {"pct": 0.00005}, "pct0.02": {"pct": 0.0002},
         "nnq": {"cost_pts": NNQ_PTS}}
TODAY = "2026-12-26"


def load_G():
    if GFILE.exists():
        from lab.guard import unlock
        with unlock("final_test"):
            return pickle.load(open(GFILE, "rb"))
    m = D.load_nq()
    G = D.build_all(m)
    SCR.mkdir(parents=True, exist_ok=True)
    pickle.dump(G, open(GFILE, "wb"))
    return G


def jdump(obj, f):
    json.dump(obj, open(f, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


# ------------------------------------------------------------------ grid
def grid():
    t0 = time.time()
    G = load_G()
    print("bars", {D.TF_NAME[tf]: len(G[tf]["c"]) for tf in D.TFS}, "days", len(G["days"]),
          dt.date.fromordinal(int(G["days"][0])), dt.date.fromordinal(int(G["days"][-1])), flush=True)
    V = S.versions()
    res = {c: E.run_grid(G, versions=V, **kw) for c, kw in
           (("real", {"cost_pts": MNQ_PTS}), ("pct0.005", {"cost_pts": None, "pct": 0.00005}),
            ("pct0.02", {"cost_pts": None, "pct": 0.0002}), ("gross", {"cost_pts": 0.0}))}
    rows = []
    for v in V:
        nm = S.vname(v)
        r = {**v, "name": nm, **res["real"][nm]}
        for c in ("pct0.005", "pct0.02", "gross"):
            for p in ("sh_p1", "sh_p2", "sh_p3", "sharpe_all"):
                r[f"{c}_{p}"] = res[c][nm][p]
        rows.append(r)
    pick, sc = S.robust_pick(rows)
    for r in rows:
        r["robust_p1"] = sc[r["name"]]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "grid_144.csv", index=False, float_format="%.4f")
    # theta = 0 baseline (plain momentum sign), same k, timeframes, directions and exits: 48 versions
    V0 = S.versions(zs=(0.0,))
    r0 = E.run_grid(G, versions=V0, cost_pts=MNQ_PTS)
    b0 = pd.DataFrame([{**v, "name": S.vname(v), **r0[S.vname(v)]} for v in V0])
    b0.to_csv(OUT / "baseline_theta0_48.csv", index=False, float_format="%.4f")
    pos = {p: int((df[p] > 0).sum()) for p in ("sh_p1", "sh_p2", "sh_p3")}
    pos["all_three"] = int(((df.sh_p1 > 0) & (df.sh_p2 > 0) & (df.sh_p3 > 0)).sum())
    pos["whole_span"] = int((df.sharpe_all > 0).sum())
    summ = {"pick": pick["name"], "pick_row": pick, "robust_p1": sc[pick["name"]], "positive_real_cost": pos,
            "positive_gross": {p: int((df[f"gross_{p}"] > 0).sum()) for p in ("sh_p1", "sh_p2", "sh_p3")},
            "first_screen": "pass" if sc[pick["name"]] >= 0.3 else "DEAD (p1 robust Sharpe < 0.3)",
            "sd_sharpe_all_versions": float(df.sharpe_all.std(ddof=1)),
            "best_raw_p1": df.sort_values("sh_p1").iloc[-1][["name", "sh_p1", "sh_p2", "sh_p3"]].to_dict(),
            "top10_robust": df.sort_values("robust_p1", ascending=False).head(10)[
                ["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "n_p1"]].to_dict("records"),
            "secs": round(time.time() - t0, 1)}
    jdump(summ, OUT / "grid_summary.json")
    print(json.dumps({k: summ[k] for k in ("pick", "robust_p1", "positive_real_cost", "first_screen")}, default=str))
    print(df.sort_values("robust_p1", ascending=False).head(12)[
        ["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "n_p1", "n"]].to_string())


# ------------------------------------------------------------------ one version in detail
def detail(G, v, cost_pts=None, pct=None, usd=MNQ_USD, stop_mult=0.0, extra=0.0, full=False):
    T = G[v["tf"]]
    r = E.run_version(T["o"], T["h"], T["l"], T["c"], v["k"], v["z"], v["dir"] == "LS", v["exit"] == "fade",
                      T["gapn"], stop_mult=stop_mult)
    days = G["days"]
    pts, pc = E.daily_series(T, r, len(days), cost_pts=cost_pts, pct=pct, extra_side_pts=extra)
    net = E.trade_net_pts(r, T["c"], cost_pts=cost_pts, pct=pct, extra_side_pts=extra)
    tr = r["trades"]
    tday = T["day"][tr["exit_i"]]
    out = {"periods": {}}
    for nm in ("p1", "p2", "p3", "all"):
        s, e = S.bound(nm)
        dm = (days >= s) & (days < e); tm = (tday >= s) & (tday < e)
        out["periods"][nm] = {"sharpe": lc.sharpe(pc[dm]), "trades": int(tm.sum()), "net_pts": float(net[tm].sum()),
                              "usd": float(pts[dm].sum() * usd), "sum_pct": float(pc[dm].sum()),
                              "years": float(dm.sum() / 252.0)}
    if full:
        TT = {"side": tr["side"], "entry": tr["entry"], "exit": tr["exit"], "net_pts": net,
              "t_entry": T["t_close"][tr["entry_i"]], "t_exit": T["t_close"][tr["exit_i"]]}
        out["dollars"] = S.dollars(TT, days, pts, cost_pts or 0.0, usd)
        yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days]).year
        ty = pd.to_datetime(TT["t_exit"], unit="ns", utc=True).year
        out["per_year"] = {int(y): {"sharpe": lc.sharpe(pc[yrs == y]), "usd": float(pts[yrs == y].sum() * usd),
                                    "trades": int((ty == y).sum()),
                                    "win": float((net[ty == y] > 0).mean()) if (ty == y).any() else None}
                           for y in sorted(set(yrs))}
        out["why_exit"] = {k: int((tr["why"] == i).sum()) for i, k in enumerate(("signal", "fade", "stop", "gap", "end"))}
        out["_r"], out["_net"], out["_pc"], out["_pts"], out["_T"] = r, net, pc, pts, TT
    return out


def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def buy_hold(G):
    T = G[D.DAY_MIN]
    c = T["c"]
    d = np.r_[0.0, np.diff(c)]
    d[1:][T["gapn"][:-1]] = 0.0                        # no position over the 2013 hole (same rule)
    pc = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    pc[1:][T["gapn"][:-1]] = 0.0
    days = G["days"]
    pts = np.bincount(T["di"], weights=d, minlength=len(days))
    pcd = np.bincount(T["di"], weights=pc, minlength=len(days))
    out = {}
    for nm in ("p1", "p2", "p3", "all"):
        s, e = S.bound(nm)
        dm = (days >= s) & (days < e)
        out[nm] = {"sharpe": lc.sharpe(pcd[dm]), "usd_year": float(pts[dm].sum() * MNQ_USD / (dm.sum() / 252.0))}
    eq = np.cumsum(pts * MNQ_USD)
    out["worst_drop_usd"] = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    return out, pcd


def theta_filter(G, v):
    """Trades of the theta = 0 version (same tf, k, direction, exit) split by whether the theta version also held the
    same side at some bar of that trade (kept) or never did (skipped by the filter)."""
    T = G[v["tf"]]
    v0 = {**v, "z": 0.0}
    a = detail(G, v0, cost_pts=MNQ_PTS, full=True)
    b = detail(G, v, cost_pts=MNQ_PTS, full=True)
    pos = b["_r"]["pos"]
    tr0 = a["_r"]["trades"]
    net0 = a["_net"]
    kept = np.zeros(len(net0), bool)
    for i in range(len(net0)):
        seg = pos[tr0["entry_i"][i]:tr0["exit_i"][i]]
        kept[i] = bool((seg == tr0["side"][i]).any())
    grp = lambda m: {"trades": int(m.sum()), "avg_pts": float(net0[m].mean()) if m.any() else None,
                     "usd_total": float(net0[m].sum() * MNQ_USD), "win": float((net0[m] > 0).mean()) if m.any() else None}
    return {"theta0_version": S.vname(v0), "theta0_periods": a["periods"], "theta0_dollars": a["dollars"],
            "kept": grp(kept), "skipped": grp(~kept)}


def report():
    G = load_G()
    gs = json.load(open(OUT / "grid_summary.json"))
    v = {k: gs["pick_row"][k] for k in ("tf", "k", "z", "dir", "exit")}
    rep = {"pick": S.vname(v), "version": v}
    main = detail(G, v, cost_pts=MNQ_PTS, full=True)
    rep["real"] = strip(main)
    rep["costs"] = {}
    for c, kw in COSTS.items():
        usd = NNQ_USD if c == "nnq" else MNQ_USD
        dd = detail(G, v, usd=usd, full=True, **({"cost_pts": None, **kw} if "pct" in kw else kw))
        rep["costs"][c] = {"periods": dd["periods"], "usd_year": dd["dollars"]["usd_year"],
                           "avg_usd": dd["dollars"]["avg_usd"], "worst_drop": dd["dollars"]["worst_drop"]}
    st = detail(G, v, cost_pts=MNQ_PTS, stop_mult=3.0, full=True)
    rep["atr3_stop_report_only"] = strip(st)
    bh, bh_pc = buy_hold(G)
    rep["buy_hold"] = bh
    rep["corr_with_buy_hold"] = float(np.corrcoef(main["_pc"], bh_pc)[0, 1])
    rep["theta_filter"] = theta_filter(G, v)
    # neighbours and best k/z per timeframe (the k/theta tuning question)
    df = pd.read_csv(OUT / "grid_144.csv")
    rows = df.to_dict("records")
    nb = S.neighbours(rows, gs["pick_row"])
    rep["neighbours"] = [{"name": r["name"], "sh_p1": r["sh_p1"], "sh_p2": r["sh_p2"], "sh_p3": r["sh_p3"],
                          "sharpe_all": r["sharpe_all"]} for r in nb]
    best = {}
    for tf in S.TFS:
        for d in S.DIRS:
            for e in S.EXITS:
                g = df[(df.tf == tf) & (df.dir == d) & (df.exit == e)]
                b1 = g.sort_values("sh_p1").iloc[-1]
                ba = g.sort_values("sharpe_all").iloc[-1]
                best[f"{S.TFN[tf]}_{d}_{e}"] = {"best_p1_kz": f"k{b1.k} z{b1.z:g}", "best_p1_sh": float(b1.sh_p1),
                                                "best_all_kz": f"k{ba.k} z{ba.z:g}", "best_all_sh": float(ba.sharpe_all),
                                                "n_pos_all_of_9": int((g.sharpe_all > 0).sum()),
                                                "n_pos_p1_of_9": int((g.sh_p1 > 0).sum())}
    rep["best_kz_by_timeframe"] = best
    # luck (a), (b), deflated Sharpe
    rep["ttest_pts_bonf144"] = lc.ttest_R(main["_net"], 144)
    rep["ttest_pct_bonf144"] = lc.ttest_R(main["_net"] / main["_T"]["entry"] * 100, 144)
    rep["trade_order_mc_usd"] = lc.trade_order_mc(main["_net"] * MNQ_USD, n=10000, seed=1)
    n_new = len(trial_rows())
    rep["deflated_sharpe"] = S.deflated_sharpe(main["_pc"], S.n_trials() + n_new, gs["sd_sharpe_all_versions"])
    rep["deflated_sharpe_144_only"] = S.deflated_sharpe(main["_pc"], 144, gs["sd_sharpe_all_versions"])
    jdump(rep, OUT / "pick_report.json")
    # trade list of the pick
    T = main["_T"]
    pd.DataFrame({"entry_utc": pd.to_datetime(T["t_entry"], unit="ns", utc=True),
                  "exit_utc": pd.to_datetime(T["t_exit"], unit="ns", utc=True), "side": T["side"],
                  "entry": T["entry"], "exit": T["exit"], "net_pts": T["net_pts"],
                  "usd_1mnq": T["net_pts"] * MNQ_USD}).to_csv(OUT / "pick_trades.csv", index=False, float_format="%.2f")
    print(json.dumps({k: rep[k] for k in ("pick", "costs", "buy_hold", "ttest_pts_bonf144", "deflated_sharpe")},
                     indent=1, default=str)[:6000])
    print(json.dumps(strip(main)["dollars"], indent=1, default=str))


# ------------------------------------------------------------------ slot shuffle
def shuffle(n, seed):
    G = load_G()
    V = S.versions()
    b15 = G[15]
    gs = json.load(open(OUT / "grid_summary.json"))
    rng = np.random.default_rng(seed)
    mat = np.empty((n, len(V)))
    t0 = time.time()
    for i in range(n):
        c2 = S.shuffle_closes(b15["c"], b15["day"], b15["slot"], b15["gapn"], rng)
        co = {tf: c2[G[tf]["last15"]] for tf in D.TFS}
        res = E.run_grid(G, versions=V, cost_pts=MNQ_PTS, close_only=co)
        mat[i] = [res[S.vname(v)]["sharpe_all"] for v in V]
        if i % 50 == 0:
            print(i, round(time.time() - t0, 1), "s", flush=True)
            np.savez(SCR / f"shuffle_seed{seed}.npz", mat=mat[:i + 1], names=[S.vname(v) for v in V], pick=gs["pick"])
    np.savez(SCR / f"shuffle_seed{seed}.npz", mat=mat, names=[S.vname(v) for v in V], pick=gs["pick"])
    print("done", n, round(time.time() - t0, 1), "s")


def luck():
    df = pd.read_csv(OUT / "grid_144.csv")
    gs = json.load(open(OUT / "grid_summary.json"))
    mats = [np.load(f)["mat"] for f in sorted(SCR.glob("shuffle_seed*.npz"))]
    mat = np.vstack(mats)
    names = [S.vname(v) for v in S.versions()]
    real = df.set_index("name").loc[names, "sharpe_all"].to_numpy()
    single, fam = lc.familywise_p(real, mat)
    j = names.index(gs["pick"])
    out = {"n_shuffles": int(mat.shape[0]), "statistic": "whole-span (Dec 2012 - Dec 2025) daily Sharpe at real MNQ cost",
           "pick": gs["pick"], "pick_real": float(real[j]), "pick_single_p": float(single[j]),
           "pick_familywise_p": float(fam[j]), "null_max_median": float(np.median(mat.max(axis=1))),
           "null_max_p95": float(np.percentile(mat.max(axis=1), 95)),
           "null_pick_median": float(np.median(mat[:, j])), "null_pick_p95": float(np.percentile(mat[:, j], 95)),
           "null_mean_all_versions": float(mat.mean()),
           "versions_familywise_p_le_0.05": int((fam <= 0.05).sum()), "best_version_real": names[int(np.argmax(real))],
           "best_version_fam_p": float(fam[int(np.argmax(real))])}
    jdump(out, OUT / "slot_shuffle.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ random walk
def rw(n_seeds=10):
    """Whole grid on full-length driftless random walks (13 years of 24h minutes each), zero cost and real cost.
    A single random path can end far up or down, so long-only versions follow that path's own drift: the check is
    the average over paths, long-only and long+short separately, next to each path's buy-and-hold Sharpe."""
    out = {}
    names = [S.vname(v) for v in S.versions()]
    isL = np.array([v["dir"] == "L" for v in S.versions()])
    gs = json.load(open(OUT / "grid_summary.json"))
    j = names.index(gs["pick"])
    per = []
    for seed in range(n_seeds):
        m = lc.random_walk_bars(3400, seed=seed, session="24h", price0=2700.0)
        G = D.build_all(m)
        del m
        g = E.run_grid(G, cost_pts=0.0)
        rc = E.run_grid(G, cost_pts=MNQ_PTS)
        sh = np.array([g[n]["sharpe_all"] for n in names])
        t = np.array([g[n]["t_pts"] for n in names])
        _, bh = buy_hold(G)
        row = {"seed": seed, "path_buy_hold_sharpe": lc.sharpe(bh), "mean_gross_L": float(sh[isL].mean()),
               "mean_gross_LS": float(sh[~isL].mean()), "share_positive_gross": float((sh > 0).mean()),
               "pick_gross": float(sh[j]), "max_gross": float(sh.max()),
               "share_abs_t_gt_3.5": float(np.nanmean(np.abs(t) > 3.5)),
               "mean_real_cost": float(np.mean([rc[n]["sharpe_all"] for n in names]))}
        per.append(row)
        print(row, flush=True)
    P = pd.DataFrame(per)
    se = lambda x: float(x.std(ddof=1) / math.sqrt(len(x)))
    out["per_path"] = per
    out["mean_over_paths"] = {c: float(P[c].mean()) for c in P.columns if c != "seed"}
    out["se_over_paths"] = {c: se(P[c]) for c in ("mean_gross_L", "mean_gross_LS", "pick_gross")}
    out["corr_L_vs_path_buy_hold"] = float(np.corrcoef(P.mean_gross_L, P.path_buy_hold_sharpe)[0, 1])
    jdump(out, OUT / "random_walk.json")
    print(json.dumps({k: out[k] for k in ("mean_over_paths", "se_over_paths", "corr_L_vs_path_buy_hold")}, indent=1))


# ------------------------------------------------------------------ extras
def extras():
    """Time in the market, the reel's own long+short rule at the pick's settings (buys vs sells), bar close times."""
    G = load_G()
    gs = json.load(open(OUT / "grid_summary.json"))
    v = {k: gs["pick_row"][k] for k in ("tf", "k", "z", "dir", "exit")}
    out = {}
    a = detail(G, v, cost_pts=MNQ_PTS, full=True)
    T = G[v["tf"]]
    pos = a["_r"]["pos"]
    inpos = np.bincount(T["di"], weights=(pos != 0).astype(float), minlength=len(G["days"])) > 0
    out["share_of_days_in_a_position"] = float(inpos.mean())
    out["share_of_bars_in_a_position"] = float((pos != 0).mean())
    ls = {**v, "dir": "LS"}
    b = detail(G, ls, cost_pts=MNQ_PTS, full=True)
    out["reel_LS_same_settings"] = {"name": S.vname(ls), "periods": b["periods"],
                                    **{k: b["dollars"][k] for k in ("buys_n", "buys_usd", "sells_n", "sells_usd",
                                                                    "usd_year", "worst_drop")}}
    tc = pd.to_datetime(T["t_close"][a["_r"]["trades"]["entry_i"]], unit="ns", utc=True)
    out["entry_close_times_new_york"] = tc.tz_convert(D.NY).strftime("%H:%M").value_counts().to_dict()
    out["entry_close_times_sydney"] = tc.tz_convert("Australia/Sydney").strftime("%H:%M").value_counts().to_dict()
    tx = pd.to_datetime(T["t_close"][a["_r"]["trades"]["exit_i"]], unit="ns", utc=True)
    out["exit_close_times_sydney"] = tx.tz_convert("Australia/Sydney").strftime("%H:%M").value_counts().to_dict()
    syd = pd.Series(list(tc.tz_convert("Australia/Sydney").hour) + list(tx.tz_convert("Australia/Sydney").hour))
    out["orders_in_sydney_sleep_00_07"] = float(((syd >= 0) & (syd < 7)).mean())
    hold_d = (a["_T"]["t_exit"] - a["_T"]["t_entry"]) / 8.64e13
    out["hold_days_quantiles"] = {q: float(np.quantile(hold_d, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9, 1.0)}
    jdump(out, OUT / "extras.json")
    print(json.dumps(out, indent=1, default=str))


# ------------------------------------------------------------------ trials
def trial_rows():
    w = "NQ 2012-12..2025-12"
    rows = [f"momx,momentum_cross,{S.vname(v)},{w},{TODAY}" for v in S.versions()]
    rows += [f"momx,momentum_cross_theta0,{S.vname(v)},{w},{TODAY}" for v in S.versions(zs=(0.0,))]
    rows += [f"momx,momentum_cross_atr3stop,pick+3xATR14 stop,{w},{TODAY}"]
    return rows


def log():
    flag = OUT / ".trials_logged"
    if flag.exists():
        print("already logged"); return
    rows = trial_rows()
    with open(S.TRIALS, "a") as f:
        f.write("".join(r + "\n" for r in rows))
    flag.write_text(f"{len(rows)} rows appended {TODAY}\n")
    print("appended", len(rows))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    else:
        {"grid": grid, "report": report, "rw": rw, "luck": luck, "log": log, "extras": extras}[cmd]()
