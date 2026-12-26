"""Intraday momentum threshold cross (1/5/15m) on NQ at MNQ costs: build, grid, report, slot shuffle, luck,
random walk, trials log. Declaration: results/research_bots/momentum_intraday/DECLARATION.md (+ addendum 2026-12-26).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py build
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py grid
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py report
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py shuffle <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py luck
    .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py rw <seed>   (then: rwsum)
    .venv/bin/python -I scripts/research_bots/momentum_intraday/momi_run.py log        (ONE append to TRIALS.csv)
Data: Dukascopy NQ minutes Dec 2012 - 31 Dec 2025 only (2026 is never read).
"""
import datetime as dt
import json
import math
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_P = HERE.parent / "momentum_cross"
for p in (_P, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import momx_data as XD  # noqa: E402
import momx_engine as XE  # noqa: E402
import momx_run as XR  # noqa: E402
import momi_data as D  # noqa: E402
import momi_engine as E  # noqa: E402
import momi_stats as S  # noqa: E402

lc = S.lc
OUT = S.XS.LAB / "results" / "research_bots" / "momentum_intraday"
PARENT = S.XS.LAB / "results" / "research_bots" / "momentum_cross"
SCR = Path(os.environ.get("MOMI_SCR", "/tmp/claude-0/s/721108676186/scratchpad/momi"))
GFILE = SCR / "G_NQ_intraday.pkl"
MNQ_PTS, MNQ_USD, TICK = XR.MNQ_PTS, XR.MNQ_USD, XR.TICK
NNQ_PTS, NNQ_USD = XR.NNQ_PTS, XR.NNQ_USD
COSTS = XR.COSTS
GRID_COSTS = {"real": {"cost_pts": MNQ_PTS}, "gross": {"cost_pts": 0.0}, "pct0.005": {"pct": 0.00005},
              "pct0.02": {"pct": 0.0002}}
TODAY = "2026-12-26"
NV = 162


def load_G():
    from lab.guard import unlock
    if GFILE.exists():
        with unlock("final_test"):
            return pickle.load(open(GFILE, "rb"))
    m = D.load_nq()
    G = D.build_all(m)
    SCR.mkdir(parents=True, exist_ok=True)
    with unlock("final_test"):
        pickle.dump(G, open(GFILE, "wb"))
    return G


def jdump(obj, f):
    json.dump(obj, open(f, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


def build():
    t0 = time.time()
    G = load_G()
    print("bars", {D.TF_NAME[tf]: len(G[tf]["c"]) for tf in D.TFS}, "days", len(G["days"]),
          dt.date.fromordinal(int(G["days"][0])), dt.date.fromordinal(int(G["days"][-1])),
          round(time.time() - t0, 1), "s")


# ------------------------------------------------------------------ grid
def grid():
    t0 = time.time()
    G = load_G()
    V = S.versions()
    res = E.run_grid(G, versions=V, costs=GRID_COSTS)
    rows = []
    for v in V:
        nm = S.vname(v)
        r = {**v, "name": nm, **res["real"][nm]}
        for c in ("gross", "pct0.005", "pct0.02"):
            for p in ("sh_p1", "sh_p2", "sh_p3", "sharpe_all", "pts_p1", "pts_p2", "pts_p3", "pts"):
                r[f"{c}_{p}"] = res[c][nm][p]
        rows.append(r)
    pick, sc = S.robust_pick(rows)
    for r in rows:
        r["robust_p1"] = sc[r["name"]]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "grid_162.csv", index=False, float_format="%.4f")
    nyears = {"p1": 8.83, "p2": 2.83, "p3": 1.42}

    def pos_counts(g, pre=""):
        out = {p: int((g[pre + "sh_" + p] > 0).sum()) for p in ("p1", "p2", "p3")}
        out["all_three"] = int(((g[pre + "sh_p1"] > 0) & (g[pre + "sh_p2"] > 0) & (g[pre + "sh_p3"] > 0)).sum())
        out["whole_span"] = int((g[pre + "sharpe_all"] > 0).sum())
        return out

    by_tf = {}
    for tf in S.TFS:
        g = df[df.tf == tf]
        by_tf[S.TFN[tf]] = {
            "versions": int(len(g)), "positive_real": pos_counts(g), "positive_gross": pos_counts(g, "gross_"),
            "mean_sharpe_real": {p: float(g["sh_" + p].mean()) for p in ("p1", "p2", "p3")},
            "mean_sharpe_gross": {p: float(g["gross_sh_" + p].mean()) for p in ("p1", "p2", "p3")},
            "median_gross_pts_per_trade": {p: float(np.median(g[f"gross_pts_{p}"] / g[f"n_{p}"].clip(lower=1)))
                                           for p in ("p1", "p2", "p3")},
            "median_trades_a_year": float(np.median(g["n"] / 13.08)),
            "best_robust": g.sort_values("robust_p1").iloc[-1][["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3"]].to_dict(),
            "by_group_positive_all_three_real": {f"{s}_{f}_{d}": int(((gg.sh_p1 > 0) & (gg.sh_p2 > 0) & (gg.sh_p3 > 0)).sum())
                                                 for (s, f, d), gg in g.groupby(["sess", "filt", "dir"])},
            "by_group_mean_sharpe_all_real": {f"{s}_{f}_{d}": float(gg.sharpe_all.mean())
                                              for (s, f, d), gg in g.groupby(["sess", "filt", "dir"])},
        }
    by_group = {f"{s}_{f}_{d}": {"positive_all_three_real": int(((g.sh_p1 > 0) & (g.sh_p2 > 0) & (g.sh_p3 > 0)).sum()),
                                 "mean_sh_p1": float(g.sh_p1.mean()), "mean_sh_p2": float(g.sh_p2.mean()),
                                 "mean_sh_p3": float(g.sh_p3.mean()), "mean_gross_sh_all": float(g.gross_sharpe_all.mean())}
                for (s, f, d), g in df.groupby(["sess", "filt", "dir"])}
    summ = {"pick": pick["name"], "pick_row": pick, "robust_p1": sc[pick["name"]],
            "positive_real_cost": pos_counts(df), "positive_gross": pos_counts(df, "gross_"),
            "positive_pct0.02": pos_counts(df, "pct0.02_"),
            "first_screen": "pass" if sc[pick["name"]] >= 0.3 else "DEAD (p1 robust Sharpe < 0.3)",
            "sd_sharpe_all_versions": float(df.sharpe_all.std(ddof=1)), "by_timeframe": by_tf, "by_group": by_group,
            "best_raw_p1": df.sort_values("sh_p1").iloc[-1][["name", "sh_p1", "sh_p2", "sh_p3"]].to_dict(),
            "top12_robust": df.sort_values("robust_p1", ascending=False).head(12)[
                ["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "sharpe_all", "n_p1", "n"]].to_dict("records"),
            "secs": round(time.time() - t0, 1)}
    jdump(summ, OUT / "grid_summary.json")
    print(json.dumps({k: summ[k] for k in ("pick", "robust_p1", "positive_real_cost", "positive_gross",
                                           "first_screen")}, default=str))
    print(df.sort_values("robust_p1", ascending=False).head(15)[
        ["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "sharpe_all", "n_p1", "n"]].to_string())
    print(json.dumps(by_tf, indent=1, default=str)[:5000])


# ------------------------------------------------------------------ one version in detail
def detail(G, v, cost_pts=None, pct=None, usd=MNQ_USD, stop_mult=0.0, extra=0.0, full=False, cutoff=False):
    T = G[v["tf"]]
    r = E.run_version(G, v, cutoff=cutoff, stop_mult=stop_mult)
    days = G["days"]
    pts, pc = E.daily_series(T, r, len(days), cost_pts=cost_pts, pct=pct, extra_side_pts=extra)
    net = E.trade_net(r, T["c"], cost_pts=cost_pts, pct=pct, extra_side_pts=extra)
    tr = r["trades"]
    tday = T["day"][tr["exit_i"]]
    out = {"periods": {}}
    for nm in ("p1", "p2", "p3", "all"):
        s, e = S.bound(nm)
        dm = (days >= s) & (days < e); tm = (tday >= s) & (tday < e)
        out["periods"][nm] = {"sharpe": lc.sharpe(pc[dm]), "trades": int(tm.sum()), "net_pts": float(net[tm].sum()),
                              "usd": float(pts[dm].sum() * usd),
                              "pts_per_trade": float(net[tm].mean()) if tm.any() else None}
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
        out["why_exit"] = {k: int((tr["why"] == i).sum()) for i, k in
                           enumerate(("signal", "-", "stop", "gap", "end", "session_1600"))}
        out["_r"], out["_net"], out["_pc"], out["_pts"], out["_T"] = r, net, pc, pts, TT
    return out


strip = XR.strip


def daily_bh(G):
    """Buy and hold 1 MNQ on the daily closes of this data (no position over the 2013 hole), via the parent's code."""
    tl = G[1]["t_close"][G["dlast"]]
    T = {"c": G["dc"], "gapn": D.gap_next(tl), "di": np.arange(len(G["days"]))}
    return XR.buy_hold({XD.DAY_MIN: T, "days": G["days"]})


def filter_effects(G, v):
    """What F1 removes (trades of the unfiltered version whose ENTRY the filter blocks, vs the ones it allows) and
    what S1 removes (whole-day trades entered outside the New York entry window; S2 P&L earned in New York hours vs
    overnight), for version v's settings. Splits are made at entry time (no hindsight)."""
    out = {}
    T = G[v["tf"]]
    base = {**v, "filt": "F0", "dir": "L"}
    a = detail(G, base, cost_pts=MNQ_PTS, full=True)
    fL = {**v, "filt": "F1", "dir": "L"}
    b = detail(G, fL, cost_pts=MNQ_PTS, full=True)
    allowed, _, _ = E.masks(T, fL)
    out["F1_vs_F0"] = {"F0": S.vname(base), "F1": S.vname(fL), "F0_periods": a["periods"], "F1_periods": b["periods"],
                       **E.split_at_entry(allowed, a["_r"]["trades"], a["_net"], MNQ_USD)}
    s2 = {**v, "sess": "S2"}
    s1 = {**v, "sess": "S1"}
    c = detail(G, s2, cost_pts=MNQ_PTS, full=True)
    d1 = detail(G, s1, cost_pts=MNQ_PTS, full=True)
    allowed1, _, _ = E.masks(T, s1)
    pnl = c["_r"]["pnl"]
    sp = E.split_at_entry(allowed1, c["_r"]["trades"], c["_net"], MNQ_USD)
    out["S1_vs_S2"] = {"S2": S.vname(s2), "S1": S.vname(s1), "S2_periods": c["periods"], "S1_periods": d1["periods"],
                       "S2_trades_entered_in_NY_window": sp["kept"], "S2_trades_entered_outside": sp["removed"],
                       "S2_gross_usd_on_NY_session_bars": float(pnl[T["in_s1"]].sum() * MNQ_USD),
                       "S2_gross_usd_on_other_bars": float(pnl[~T["in_s1"]].sum() * MNQ_USD),
                       "S1_own_trades_avg_pts": float(d1["_net"].mean())}
    return out


def parent_pick_daily():
    """The #54 pick (4h k50 z0.5 long, opposite exit) daily % P&L at real cost, from the parent's own bar cache."""
    from lab.guard import unlock
    with unlock("final_test"):
        Gp = pickle.load(open(XR.GFILE, "rb"))
    gs = json.load(open(PARENT / "grid_summary.json"))
    v = {k: gs["pick_row"][k] for k in ("tf", "k", "z", "dir", "exit")}
    a = XR.detail(Gp, v, cost_pts=MNQ_PTS, full=True)
    return Gp["days"], a["_pc"], a["_pts"], json.load(open(PARENT / "pick_report.json"))


def report():
    G = load_G()
    gs = json.load(open(OUT / "grid_summary.json"))
    v = {k: gs["pick_row"][k] for k in ("tf", "k", "z", "sess", "filt", "dir")}
    rep = {"pick": S.vname(v), "version": v, "robust_p1": gs["robust_p1"], "first_screen": gs["first_screen"]}
    main = detail(G, v, cost_pts=MNQ_PTS, full=True)
    rep["real"] = strip(main)
    rep["gross"] = detail(G, v, cost_pts=0.0)["periods"]
    rep["costs"] = {}
    for c, kw in COSTS.items():
        usd = NNQ_USD if c == "nnq" else MNQ_USD
        dd = detail(G, v, usd=usd, full=True, **({"cost_pts": None, **kw} if "pct" in kw else kw))
        rep["costs"][c] = {"periods": dd["periods"], "usd_year": dd["dollars"]["usd_year"],
                           "avg_usd": dd["dollars"]["avg_usd"], "worst_drop": dd["dollars"]["worst_drop"]}
    st = detail(G, v, cost_pts=MNQ_PTS, stop_mult=1.5, full=True)
    rep["atr1.5_stop_report_only"] = {k: st[k] for k in ("periods", "why_exit")} | {
        "dollars": {k: st["dollars"][k] for k in ("usd_year", "avg_usd", "worst_drop", "trades", "win")}}
    cu = detail(G, v, cost_pts=MNQ_PTS, cutoff=True, full=True)
    rep["cutoff_1500_report_only"] = {"periods": cu["periods"], "dollars": {k: cu["dollars"][k] for k in
                                                                            ("usd_year", "avg_usd", "worst_drop", "trades", "win")}}
    bh, bh_pc = daily_bh(G)
    rep["buy_hold"] = bh
    rep["corr_with_buy_hold"] = float(np.corrcoef(main["_pc"], bh_pc)[0, 1])
    # the #54 pick
    pdays, ppc, ppts, prep = parent_pick_daily()
    common, ia, ib = np.intersect1d(G["days"], pdays, return_indices=True)
    rep["vs_54"] = {"name": prep["pick"], "periods": prep["real"]["periods"],
                    "usd_year": prep["real"]["dollars"]["usd_year"], "worst_drop": prep["real"]["dollars"]["worst_drop"],
                    "corr_daily": float(np.corrcoef(main["_pc"][ia], ppc[ib])[0, 1])}
    both = main["_pc"][ia] + ppc[ib]
    rep["vs_54"]["both_together_sharpe_all"] = lc.sharpe(both)
    eq = np.cumsum((main["_pts"][ia] + ppts[ib]) * MNQ_USD)
    rep["vs_54"]["both_together_usd_year_and_worst_drop"] = [float(eq[-1] / 13.08),
                                                             float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())]
    rep["filters"] = filter_effects(G, v)
    rows = pd.read_csv(OUT / "grid_162.csv").to_dict("records")
    rep["neighbours"] = [{k: r[k] for k in ("name", "sh_p1", "sh_p2", "sh_p3", "sharpe_all", "n")}
                         for r in S.neighbours(rows, gs["pick_row"])]
    # luck (a), (b), deflated Sharpe
    rep["ttest_pts_bonf162"] = lc.ttest_R(main["_net"], NV)
    rep["ttest_pct_bonf162"] = lc.ttest_R(main["_net"] / main["_T"]["entry"] * 100, NV)
    rep["trade_order_mc_usd"] = lc.trade_order_mc(main["_net"] * MNQ_USD, n=10000, seed=1)
    n_new = len(trial_rows())
    rep["deflated_sharpe"] = S.deflated_sharpe(main["_pc"], S.n_trials() + n_new, gs["sd_sharpe_all_versions"])
    rep["deflated_sharpe_162_only"] = S.deflated_sharpe(main["_pc"], NV, gs["sd_sharpe_all_versions"])
    # timing, Sydney
    T = G[v["tf"]]
    tr = main["_r"]["trades"]
    pos = main["_r"]["pos"]
    rep["share_of_days_in_a_position"] = float((np.bincount(T["di"], weights=(pos != 0).astype(float),
                                                            minlength=len(G["days"])) > 0).mean())
    rep["share_of_bars_in_a_position"] = float((pos != 0).mean())
    hold_min = (main["_T"]["t_exit"] - main["_T"]["t_entry"]) / 6e10
    rep["hold_minutes_quantiles"] = {q: float(np.quantile(hold_min, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9, 1.0)}
    te = pd.to_datetime(main["_T"]["t_entry"], unit="ns", utc=True)
    tx = pd.to_datetime(main["_T"]["t_exit"], unit="ns", utc=True)
    hrs = lambda t, tz: t.tz_convert(tz).hour.value_counts().sort_index().to_dict()
    rep["entry_hour_new_york"] = hrs(te, XD.NY)
    rep["entry_hour_sydney"] = hrs(te, "Australia/Sydney")
    rep["exit_hour_sydney"] = hrs(tx, "Australia/Sydney")
    syd = pd.Series(list(te.tz_convert("Australia/Sydney").hour) + list(tx.tz_convert("Australia/Sydney").hour))
    rep["orders_in_sydney_00_07"] = float(((syd >= 0) & (syd < 7)).mean())
    rep["orders_in_sydney_22_09"] = float(((syd >= 22) | (syd < 9)).mean())
    jdump(rep, OUT / "pick_report.json")
    Tt = main["_T"]
    pd.DataFrame({"entry_utc": te, "exit_utc": tx, "side": Tt["side"], "entry": Tt["entry"], "exit": Tt["exit"],
                  "net_pts": Tt["net_pts"], "usd_1mnq": Tt["net_pts"] * MNQ_USD,
                  "why": tr["why"]}).to_csv(OUT / "pick_trades.csv", index=False, float_format="%.2f")
    print(json.dumps({k: rep[k] for k in ("pick", "gross", "costs", "buy_hold", "vs_54", "ttest_pts_bonf162",
                                          "deflated_sharpe", "trade_order_mc_usd")}, indent=1, default=str)[:9000])
    print(json.dumps(rep["real"]["dollars"], indent=1, default=str))
    print(json.dumps(rep["filters"], indent=1, default=str)[:6000])


# ------------------------------------------------------------------ slot shuffle
def shuffle(n, seed):
    G = load_G()
    V = S.versions()
    names = [S.vname(v) for v in V]
    rng = np.random.default_rng(seed)
    f = SCR / f"shuffle_seed{seed}.npz"
    mat = np.empty((n, len(V)))
    t0 = time.time()
    for i in range(n):
        co = E.shuffled_closes(G, rng)
        res = E.grid_sharpe_all(G, versions=V, cost_pts=MNQ_PTS, close_only=co, f1=E.f1_all(G, co["D"]))
        mat[i] = [res[nm] for nm in names]
        if i % 10 == 0 or i == n - 1:
            print(i, round(time.time() - t0, 1), "s", flush=True)
            np.savez(f, mat=mat[:i + 1], names=names)
    print("done", n, round(time.time() - t0, 1), "s")


def luck():
    df = pd.read_csv(OUT / "grid_162.csv")
    gs = json.load(open(OUT / "grid_summary.json"))
    mats = [np.load(f)["mat"] for f in sorted(SCR.glob("shuffle_seed*.npz"))]
    mat = np.vstack(mats)
    names = [S.vname(v) for v in S.versions()]
    real = df.set_index("name").loc[names, "sharpe_all"].to_numpy()
    single, fam = lc.familywise_p(real, mat)
    j = names.index(gs["pick"])
    tfm = {tf: np.array([v["tf"] == tf for v in S.versions()]) for tf in S.TFS}
    out = {"n_shuffles": int(mat.shape[0]), "statistic": "whole-span (Dec 2012 - Dec 2025) daily Sharpe at real MNQ cost",
           "pick": gs["pick"], "pick_real": float(real[j]), "pick_single_p": float(single[j]),
           "pick_familywise_p": float(fam[j]), "null_max_median": float(np.median(mat.max(axis=1))),
           "null_max_p95": float(np.percentile(mat.max(axis=1), 95)),
           "null_pick_median": float(np.median(mat[:, j])), "null_pick_p95": float(np.percentile(mat[:, j], 95)),
           "null_mean_all_versions": float(mat.mean()),
           "null_mean_by_tf": {S.TFN[tf]: float(mat[:, m].mean()) for tf, m in tfm.items()},
           "real_mean_by_tf": {S.TFN[tf]: float(real[m].mean()) for tf, m in tfm.items()},
           "versions_single_p_le_0.05": int((single <= 0.05).sum()),
           "versions_familywise_p_le_0.05": int((fam <= 0.05).sum()), "best_version_real": names[int(np.argmax(real))],
           "best_version_real_sharpe": float(real.max()), "best_version_fam_p": float(fam[int(np.argmax(real))]),
           "lowest_single_p": {names[i]: float(single[i]) for i in np.argsort(single)[:5]}}
    jdump(out, OUT / "slot_shuffle.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ random walk
def rw(seed):
    """Whole grid on one full-length driftless random walk (13 years of 24h minutes) and on its mirror image."""
    names = [S.vname(v) for v in S.versions()]
    isL = np.array([v["dir"] == "L" for v in S.versions()])
    out = []
    m = lc.random_walk_bars(3400, seed=seed, session="24h", price0=2700.0)
    for side, mm in (("path", m), ("mirror", _mirror(m, 2700.0))):
        G = D.build_all(mm)
        res = E.run_grid(G, costs={"gross": {"cost_pts": 0.0}, "real": {"cost_pts": MNQ_PTS}})
        sh = np.array([res["gross"][n]["sharpe_all"] for n in names])
        t = np.array([res["gross"][n]["t_pts"] for n in names])
        _, bh = daily_bh(G)
        row = {"seed": seed, "side": side, "path_buy_hold_sharpe": lc.sharpe(bh), "mean_gross": float(sh.mean()),
               "mean_gross_L": float(sh[isL].mean()), "mean_gross_LS": float(sh[~isL].mean()),
               "share_positive_gross": float((sh > 0).mean()), "max_gross": float(sh.max()),
               "share_abs_t_gt_3.5": float(np.nanmean(np.abs(t) > 3.5)),
               "mean_real_cost": float(np.mean([res["real"][n]["sharpe_all"] for n in names])),
               "by_tf_mean_gross": {S.TFN[tf]: float(np.mean([res["gross"][n]["sharpe_all"] for n, v in
                                                               zip(names, S.versions()) if v["tf"] == tf]))
                                    for tf in S.TFS},
               "by_tf_mean_real": {S.TFN[tf]: float(np.mean([res["real"][n]["sharpe_all"] for n, v in
                                                              zip(names, S.versions()) if v["tf"] == tf]))
                                   for tf in S.TFS}}
        out.append(row)
        print(row, flush=True)
        del G
    jdump(out, SCR / f"rw_seed{seed}.json")


def _mirror(m, p0):
    out = m.copy()
    out["open"], out["close"] = p0 ** 2 / m["open"], p0 ** 2 / m["close"]
    out["high"], out["low"] = p0 ** 2 / m["low"], p0 ** 2 / m["high"]
    return out


def rwsum():
    per = []
    for f in sorted(SCR.glob("rw_seed*.json")):
        per += json.load(open(f))
    P = pd.DataFrame(per)
    pair = P.groupby("seed")[["mean_gross", "mean_gross_L", "mean_gross_LS"]].mean()
    out = {"paths": int(len(P)), "per_path": per,
           "mean_over_paths": {c: float(P[c].mean()) for c in ("mean_gross", "mean_gross_L", "mean_gross_LS",
                                                                "share_positive_gross", "share_abs_t_gt_3.5",
                                                                "mean_real_cost", "max_gross")},
           "pair_means_gross": pair.to_dict("index"),
           "se_pair_mean_gross": float(pair["mean_gross"].std(ddof=1) / math.sqrt(len(pair))) if len(pair) > 1 else None,
           "by_tf_mean_real": {tf: float(np.mean([r["by_tf_mean_real"][tf] for r in per])) for tf in ("1m", "5m", "15m")},
           "by_tf_mean_gross": {tf: float(np.mean([r["by_tf_mean_gross"][tf] for r in per])) for tf in ("1m", "5m", "15m")}}
    jdump(out, OUT / "random_walk.json")
    print(json.dumps({k: v for k, v in out.items() if k != "per_path"}, indent=1))


# ------------------------------------------------------------------ extras (report only)
def extras():
    G = load_G()
    gs = json.load(open(OUT / "grid_summary.json"))
    v = {k: gs["pick_row"][k] for k in ("tf", "k", "z", "sess", "filt", "dir")}
    out = {}
    ls = {**v, "dir": "LS", "filt": "F1"}
    b = detail(G, ls, cost_pts=MNQ_PTS, full=True)
    out["LS_same_settings"] = {"name": S.vname(ls), "periods": b["periods"],
                               **{k: b["dollars"][k] for k in ("buys_n", "buys_usd", "sells_n", "sells_usd",
                                                               "usd_year", "worst_drop")}}
    # S2 pick with no new entries from 15:00 New York until the evening reopen (bars ending 15:00-17:00)
    T = G[v["tf"]]
    en = (T["slot"] + 1) * v["tf"]
    late = (en > D.CUTOFF_END) & (en <= DAY_END)
    lo, so, fl = E.masks(T, v)
    M = E.momentum(T["c"], v["k"])
    th = v["z"] * E.lagged_std(M, E.N_STD)
    r = E.sim(T["c"], T["c"], T["c"], T["c"], M, th, v["dir"] == "LS", lo & ~late, so & ~late, fl, T["gapn"], 0.0,
              np.zeros(len(T["c"])), v["k"] + E.N_STD + 1)
    pts, pc = E.daily_series(T, r, len(G["days"]), cost_pts=MNQ_PTS)
    out["no_entries_1500_to_1700_report_only"] = {nm: lc.sharpe(pc[(G["days"] >= S.bound(nm)[0]) &
                                                                    (G["days"] < S.bound(nm)[1])])
                                                  for nm in ("p1", "p2", "p3", "all")}
    out["no_entries_1500_to_1700_report_only"]["usd_year"] = float(pts.sum() * MNQ_USD / 13.08)
    out["no_entries_1500_to_1700_report_only"]["trades"] = int(len(r["trades"]["side"]))
    # per-year buy and hold (1 MNQ, daily closes) next to the pick
    dc = G["dc"]
    yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in G["days"]]).year
    d = np.r_[0.0, np.diff(dc)]
    tl = G[1]["t_close"][G["dlast"]]
    d[1:][D.gap_next(tl)[:-1]] = 0.0
    out["buy_hold_usd_per_year"] = {int(y): float(d[yrs == y].sum() * MNQ_USD) for y in sorted(set(yrs))}
    # matched pairs across the grid: F1 vs F0 (long only) and S1 vs S2, by timeframe (whole-span Sharpe, real cost)
    df = pd.read_csv(OUT / "grid_162.csv").set_index("name")
    pairs = {}
    for tf in S.TFS:
        f1b = s1b = n = 0
        f1d, s1d = [], []
        for k in S.KS:
            for z in S.ZS:
                for sess in S.SESS:
                    a = df.loc[S.vname({"tf": tf, "k": k, "z": z, "sess": sess, "filt": "F0", "dir": "L"})]
                    bb = df.loc[S.vname({"tf": tf, "k": k, "z": z, "sess": sess, "filt": "F1", "dir": "L"})]
                    f1b += int(bb.sharpe_all > a.sharpe_all); f1d.append(bb.sharpe_all - a.sharpe_all); n += 1
                for f, dd in S.FD:
                    a = df.loc[S.vname({"tf": tf, "k": k, "z": z, "sess": "S2", "filt": f, "dir": dd})]
                    bb = df.loc[S.vname({"tf": tf, "k": k, "z": z, "sess": "S1", "filt": f, "dir": dd})]
                    s1b += int(bb.sharpe_all > a.sharpe_all); s1d.append(bb.sharpe_all - a.sharpe_all)
        pairs[S.TFN[tf]] = {"F1_better_than_F0_of": [f1b, n], "F1_minus_F0_mean_sharpe": float(np.mean(f1d)),
                            "S1_better_than_S2_of": [s1b, len(s1d)], "S1_minus_S2_mean_sharpe": float(np.mean(s1d)),
                            "S1_minus_S2_mean_gross_sharpe": float(np.mean(
                                [df.loc[n1.replace("_S2_", "_S1_"), "gross_sharpe_all"] - df.loc[n1, "gross_sharpe_all"]
                                 for n1 in df.index if n1.startswith(S.TFN[tf] + "_") and "_S2_" in n1]))}
    out["matched_pairs_by_timeframe"] = pairs
    # gross vs net by timeframe and session
    tab = {}
    for (tf, sess), g in df.groupby(["tf", "sess"]):
        tab[f"{S.TFN[tf]}_{sess}"] = {
            "positive_net_p1_p2_p3_all3": [int((g.sh_p1 > 0).sum()), int((g.sh_p2 > 0).sum()), int((g.sh_p3 > 0).sum()),
                                           int(((g.sh_p1 > 0) & (g.sh_p2 > 0) & (g.sh_p3 > 0)).sum())],
            "positive_gross_p1_p2_p3_all3": [int((g.gross_sh_p1 > 0).sum()), int((g.gross_sh_p2 > 0).sum()),
                                             int((g.gross_sh_p3 > 0).sum()),
                                             int(((g.gross_sh_p1 > 0) & (g.gross_sh_p2 > 0) & (g.gross_sh_p3 > 0)).sum())],
            "mean_sharpe_all_net_gross": [float(g.sharpe_all.mean()), float(g.gross_sharpe_all.mean())],
            "median_trades_a_year": float(np.median(g.n / 13.08)),
            "median_gross_pts_per_trade_all": float(np.median(g.gross_pts / g.n.clip(lower=1))),
            "cost_share_of_gross_pts_median": float(np.median((g.gross_pts - g.pts) / g.gross_pts.where(g.gross_pts > 0)))}
    out["gross_vs_net_by_tf_session"] = tab
    jdump(out, OUT / "extras.json")
    print(json.dumps(out, indent=1, default=str))


DAY_END = 1380


# ------------------------------------------------------------------ trials
def trial_rows():
    w = "NQ 2012-12..2025-12"
    rows = [f"momi,momentum_intraday,{S.vname(v)},{w},{TODAY}" for v in S.versions()]
    rows += [f"momi,momentum_intraday_atr1.5stop,pick+1.5xATR14 stop,{w},{TODAY}",
             f"momi,momentum_intraday_cutoff1500,pick+15:00 entry cut-off,{w},{TODAY}"]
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
    elif cmd == "rw":
        rw(int(sys.argv[2]))
    else:
        {"build": build, "grid": grid, "report": report, "luck": luck, "rwsum": rwsum, "log": log, "extras": extras}[cmd]()
