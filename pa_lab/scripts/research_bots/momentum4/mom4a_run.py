"""mom4a driver: M01 EWMAC, M05 Straddle score, M14 Trend Core on MNQ (NQ CFD minutes Dec 2012 - Dec 2025).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py grid
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py report
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py shuffle A|B <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py luck
    .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py rw <n paths>
    .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py gate
    .venv/bin/python -I scripts/research_bots/momentum4/mom4a_run.py log        (ONE append to TRIALS.csv)
Results: results/research_bots/momentum4/<M01|M05|M14>/ (versions.csv, report.json, ...), mom4a_*.json.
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
import mom4a_core as K  # noqa: E402
import mom4a_lab as L  # noqa: E402

lc, MS = L.lc, L.MS
OUT = L.OUT
TODAY = "2026-12-26"
N_BONF = 186


def jdump(obj, f):
    json.dump(obj, open(f, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


def rdir(rule):
    d = OUT / rule
    d.mkdir(parents=True, exist_ok=True)
    return d


# ------------------------------------------------------------------ grid
def grid():
    t0 = time.time()
    G = L.load_G()
    Fs = L.frames(G)
    rows = []
    for tf, F in Fs.items():
        for s in L.SCALES:
            E = L.exposures(F, tf, s)
            for r in K.RULES:
                for d in L.DIRS:
                    v = {"rule": r, "tf": tf, "scale": s, "dir": d}
                    q = L.target(E[r], F, d)
                    row = {"name": L.vname(v), **v, "bar": L.TFN[tf]}
                    for cn in ("real", "pct0.005", "pct0.02", "gross"):
                        R, di, pts, pct = L.run(F, q, tf, G, L.COSTS[cn])
                        sh = L.period_sharpes(G, pct)
                        pre = "" if cn == "real" else cn + "_"
                        for p in L.PERIODS:
                            row[f"{pre}sh_{p}"] = round(sh[p], 4)
                        if cn == "real":
                            row["usd_year"] = round(L.money(G, pts * L.MNQ_USD)["usd_year"], 1)
                            row["worst_drop_usd"] = round(L.money(G, pts * L.MNQ_USD)["worst_drop"], 1)
                            rb = L.rebalances_by_period(G, R, di)
                            row.update({f"rebal_{p}": rb[p] for p in L.PERIODS})
                            live = di >= 0
                            row["avg_contracts"] = round(float(np.abs(R["held"][live]).mean()), 3)
                            row["share_bars_held"] = round(float((R["held"][live] != 0).mean()), 3)
                            first = np.flatnonzero(np.asarray(q)[F["n_warm"]:] != 0)
                            row["first_trade_day"] = (dt.date.fromordinal(int(G["days"][di[F["n_warm"] + first[0]]]))
                                                      .isoformat() if len(first) else "")
                    rows.append(row)
    df = pd.DataFrame(rows)
    picks = {}
    for r in K.RULES:
        g = df[df.rule == r].copy()
        rb = {}
        for tf in (L.DAY, L.H4):
            for d in L.DIRS:
                sub = g[(g.tf == tf) & (g.dir == d)]
                sc = lc.robust({(L.SCALES.index(x.scale),): x.sh_p1 for x in sub.itertuples()})
                for x in sub.itertuples():
                    rb[x.name] = sc[(L.SCALES.index(x.scale),)]
        g["robust_p1"] = g.name.map(rb).round(4)
        df.loc[g.index, "robust_p1"] = g["robust_p1"]
        elig = g[g.rebal_p1 >= 30]
        best = (elig if len(elig) else g).sort_values("robust_p1").iloc[-1]
        picks[r] = {"pick": best["name"], "robust_p1": float(best.robust_p1), "eligible_30": bool(len(elig)),
                    "first_screen": "pass" if best.robust_p1 >= 0.3 else "DEAD (p1 robust Sharpe < 0.3)",
                    "positive_real": {p: int((g[f"sh_{p}"] > 0).sum()) for p in ("p1", "p2", "p3")},
                    "positive_all_three": int(((g.sh_p1 > 0) & (g.sh_p2 > 0) & (g.sh_p3 > 0)).sum()),
                    "positive_whole": int((g.sh_all > 0).sum()),
                    "as_sent": f"{r}_1D_x1_L"}
        cols = ["name", "bar", "scale", "dir", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "sh_all", "pct0.02_sh_p1",
                "pct0.02_sh_p2", "pct0.02_sh_p3", "pct0.005_sh_all", "gross_sh_all", "usd_year", "worst_drop_usd",
                "rebal_p1", "rebal_p2", "rebal_p3", "rebal_all", "avg_contracts", "share_bars_held", "first_trade_day"]
        g[cols].to_csv(rdir(r) / "versions.csv", index=False)
    df.to_csv(OUT / "mom4a_grid_36.csv", index=False)
    jdump({"picks": picks, "sd_sharpe_all_versions": float(df.sh_all.std(ddof=1)), "secs": round(time.time() - t0, 1)},
          OUT / "mom4a_grid_summary.json")
    print(json.dumps(picks, indent=1))
    print(df[["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "sh_all", "usd_year", "rebal_p1", "avg_contracts"]]
          .to_string())


# ------------------------------------------------------------------ one version in full
def parse(name):
    r, b, s, d = name.split("_")
    return {"rule": r, "tf": L.DAY if b == "1D" else L.H4, "scale": float(s[1:]), "dir": d}


def detail(G, Fs, v, B=1):
    F = Fs[v["tf"]]
    E = L.exposures(F, v["tf"], v["scale"])
    q = L.target(E[v["rule"]], F, v["dir"], B)
    out = {"name": L.vname(v), "B": B, "costs": {}}
    for cn, kw in L.COSTS.items():
        R, di, pts, pct = L.run(F, q, v["tf"], G, kw, B=B)
        usd = L.NNQ_USD if cn == "nnq" else L.MNQ_USD
        out["costs"][cn] = {**{f"sh_{p}": x for p, x in L.period_sharpes(G, pct).items()},
                            **L.money(G, pts * usd)}
        if cn == "real":
            keep = (R, di, pts, pct)
    R, di, pts, pct = keep
    out["_R"], out["_di"], out["_pts"], out["_pct"], out["_q"], out["_E"] = R, di, pts, pct, q, E[v["rule"]]
    return out


def bar_open_ns(G, tf, F, i):
    """Nominal open time (UTC ns) of frame bar i: 18:00 New York of the session's eve + slot x 4h."""
    j = i - F["n_warm"]
    day = G[tf]["day"][j]
    slot = G[tf]["slot"][j] if tf == L.H4 else 0
    eve = dt.date.fromordinal(int(day) - 1)
    ts = pd.Timestamp(dt.datetime(eve.year, eve.month, eve.day, 18), tz=L.MD.NY) + pd.Timedelta(hours=4 * int(slot))
    return ts.tz_convert("UTC")


def full_report(G, Fs, name, bh_pct, bh_pts, p54_pct, p54_pts):
    v = parse(name)
    tf = v["tf"]
    F = Fs[tf]
    D = detail(G, Fs, v)
    R, di, pts, pct = D["_R"], D["_di"], D["_pts"], D["_pct"]
    days = G["days"]
    cso, csc = L.cost_side_arrays(R, L.COSTS["real"])
    ep = K.episodes(R, cso, csc)
    ep = {k: x[ep["entry_i"] >= F["n_warm"]] for k, x in ep.items()}
    tcl = np.r_[np.zeros(F["n_warm"], np.int64), G[tf]["t_close"]]
    t_entry = tcl[ep["entry_i"] - 1]
    t_exit = np.where(ep["exit_at_close"], tcl[ep["exit_i"]], tcl[ep["exit_i"] - 1])
    fill_px_in = F["o"][ep["entry_i"]]
    fill_px_out = np.where(ep["exit_at_close"], F["c"][ep["exit_i"]], F["o"][ep["exit_i"]])
    TT = {"side": ep["side"], "entry": fill_px_in, "exit": fill_px_out, "net_pts": ep["net_pts"],
          "t_entry": t_entry, "t_exit": t_exit}
    dol = MS.dollars(TT, days, pts, L.MNQ_PTS, L.MNQ_USD)
    rep = {"name": name, "version": {**v, "tf": L.TFN[tf]}, "costs": D["costs"], "dollars": dol}
    # B = 5 (finer sizing), per contract
    D5 = detail(G, Fs, v, B=5)
    rep["B5_per_contract"] = D5["costs"]["real"]
    rep["B5_avg_contracts_of_10"] = float(np.abs(D5["_R"]["held"][D5["_di"] >= 0]).mean())
    # exposure use
    live = di >= 0
    held = R["held"][live]
    inday = np.bincount(di[live], weights=(held != 0).astype(float), minlength=len(days)) > 0
    rep["time_in_market_days"] = float(inday.mean())
    rep["share_bars_held"] = float((held != 0).mean())
    rep["avg_contracts_all_bars"] = float(np.abs(held).mean())
    rep["avg_contracts_when_held"] = float(np.abs(held[held != 0]).mean()) if (held != 0).any() else 0.0
    rep["contracts_share"] = {int(k): float((held == k).mean()) for k in np.unique(held)}
    rep["mean_exposure_live"] = float(np.asarray(D["_E"])[F["n_warm"]:].mean())
    rep["rebalances"] = L.rebalances_by_period(G, R, di)
    yrs = (days[-1] - days[0] + 1) / 365.25
    rep["rebalances_a_year"] = rep["rebalances"]["all"] / yrs
    rep["episodes"] = {"n": int(len(ep["side"])), "a_year": float(len(ep["side"]) / yrs),
                       "hold_days_quantiles": {str(qq): float(np.quantile((t_exit - t_entry) / 8.64e13, qq))
                                               for qq in (0.1, 0.25, 0.5, 0.75, 0.9, 1.0)} if len(ep["side"]) else {},
                       "max_contracts": {int(k): int((ep["max_contracts"] == k).sum()) for k in
                                         np.unique(ep["max_contracts"])},
                       "exits_at_close_forced": int(ep["exit_at_close"].sum())}
    # without the best 1% of days
    k = math.ceil(0.01 * len(pct))
    top = np.argsort(pct)[-k:]
    m = np.ones(len(pct), bool); m[top] = False
    rep["without_best_1pct_days"] = {"days_removed": int(k), "sharpe_all": lc.sharpe(pct[m]),
                                     "usd_total": float(pts[m].sum() * L.MNQ_USD),
                                     "usd_year": float(pts[m].sum() * L.MNQ_USD / yrs)}
    # long vs short bars
    net_bar = R["pnl"] - K.bar_cost(R, **L.COSTS["real"])
    rep["usd_from_long_episodes"] = float(ep["net_pts"][ep["side"] > 0].sum() * L.MNQ_USD)
    rep["usd_from_short_episodes"] = float(ep["net_pts"][ep["side"] < 0].sum() * L.MNQ_USD)
    # per year with buy and hold and #54
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days]).year
    rep["per_year"] = {int(y): {"sharpe": lc.sharpe(pct[dts == y]), "usd": float(pts[dts == y].sum() * L.MNQ_USD),
                                "buy_hold_usd": float(bh_pts[dts == y].sum() * L.MNQ_USD),
                                "p54_usd": float(p54_pts[dts == y].sum() * L.MNQ_USD),
                                "avg_contracts": float(np.abs(R["held"][live][np.asarray(dts)[di[live]] == y]).mean())}
                       for y in sorted(set(dts))}
    # benchmarks
    bench = {}
    for nm, (bp, bpt) in {"buy_hold": (bh_pct, bh_pts), "p54": (p54_pct, p54_pts)}.items():
        bench[nm] = {**{f"sh_{p}": x for p, x in L.period_sharpes(G, bp).items()}, **L.money(G, bpt * L.MNQ_USD),
                     "corr_daily": float(np.corrcoef(pct, bp)[0, 1])}
    rep["bench"] = bench
    me = D["costs"]["real"]
    bhb = bench["buy_hold"]
    rep["beats_holding"] = {"whole_sharpe_higher": bool(me["sh_all"] > bhb["sh_all"]),
                            "not_below_in_p2_and_p3": bool(me["sh_p2"] >= bhb["sh_p2"] and me["sh_p3"] >= bhb["sh_p3"])}
    rep["beats_p54"] = {"whole_sharpe_higher": bool(me["sh_all"] > bench["p54"]["sh_all"]),
                        "not_below_in_p2_and_p3": bool(me["sh_p2"] >= bench["p54"]["sh_p2"] and
                                                       me["sh_p3"] >= bench["p54"]["sh_p3"])}
    # Sydney clock of decisions (bar close) and fills (next bar open)
    ch = np.flatnonzero((R["chg"] > 0) & (di >= 0) & ~R["forced"])
    fills = pd.DatetimeIndex([bar_open_ns(G, tf, F, i) for i in ch])
    dec = pd.to_datetime(tcl[ch - 1], unit="ns", utc=True)
    rep["sydney_fill_times"] = fills.tz_convert("Australia/Sydney").strftime("%H:%M").value_counts().to_dict()
    rep["sydney_decision_times"] = dec.tz_convert("Australia/Sydney").strftime("%H:%M").value_counts().head(12).to_dict()
    rep["ny_decision_times"] = dec.tz_convert(L.MD.NY).strftime("%H:%M").value_counts().head(8).to_dict()
    # luck (a), (b), deflated Sharpe
    rep["ttest_daily_pct_bonf186"] = lc.ttest_R(pct, N_BONF)
    rep["ttest_episode_usd_bonf186"] = lc.ttest_R(ep["net_pts"] * L.MNQ_USD, N_BONF)
    rep["trade_order_mc_episode_usd"] = lc.trade_order_mc(ep["net_pts"] * L.MNQ_USD, n=10000, seed=1)
    mo = pd.Series(pts * L.MNQ_USD).groupby(pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
                                            .to_period("M")).sum().to_numpy()
    rep["trade_order_mc_month_usd"] = lc.trade_order_mc(mo, n=10000, seed=2)
    gs = json.load(open(OUT / "mom4a_grid_summary.json"))
    rep["deflated_sharpe_all_trials"] = MS.deflated_sharpe(pct, MS.n_trials() + len(trial_rows()),
                                                           gs["sd_sharpe_all_versions"])
    rep["deflated_sharpe_186"] = MS.deflated_sharpe(pct, N_BONF, gs["sd_sharpe_all_versions"])
    # episode list
    pd.DataFrame({"entry_fill_utc": [bar_open_ns(G, tf, F, i) for i in ep["entry_i"]],
                  "exit_utc": pd.to_datetime(t_exit, unit="ns", utc=True), "side": ep["side"],
                  "max_contracts": ep["max_contracts"], "entry_px": fill_px_in, "exit_px": fill_px_out,
                  "net_pts_all_contracts": ep["net_pts"], "usd": ep["net_pts"] * L.MNQ_USD}).to_csv(
        rdir(v["rule"]) / "pick_episodes.csv", index=False, float_format="%.2f")
    return rep


def report():
    G = L.load_G()
    Fs = L.frames(G)
    gs = json.load(open(OUT / "mom4a_grid_summary.json"))
    bh_pts, bh_pct = L.buy_hold(G)
    p54_pts, p54_pct = L.pick54(G)
    for r in K.RULES:
        pick = gs["picks"][r]["pick"]
        rep = full_report(G, Fs, pick, bh_pct, bh_pts, p54_pct, p54_pts)
        rep["grid"] = gs["picks"][r]
        a = f"{r}_1D_x1_L"
        if a != pick:
            ra = full_report(G, Fs, a, bh_pct, bh_pts, p54_pct, p54_pts)
            rep["as_sent"] = {k: ra[k] for k in ("costs", "dollars", "time_in_market_days", "avg_contracts_all_bars",
                                                 "rebalances", "bench", "beats_holding")}
            full_report(G, Fs, pick, bh_pct, bh_pts, p54_pct, p54_pts)      # rewrite the pick's episode file
        jdump(rep, rdir(r) / "report.json")
        c = rep["costs"]["real"]
        print(r, pick, {k: round(c[k], 2) for k in ("sh_p1", "sh_p2", "sh_p3", "sh_all")},
              {k: round(c[k]) for k in ("usd_year", "worst_month", "worst_drop")})
    print("buy_hold", L.period_sharpes(G, bh_pct), L.money(G, bh_pts * 2))
    print("p54", L.period_sharpes(G, p54_pct), L.money(G, p54_pts * 2))


# ------------------------------------------------------------------ placebo (day shift of held contracts)
def placebo(n=1000, seed=11):
    G = L.load_G()
    Fs = L.frames(G)
    V = L.versions()
    Q, real = {}, {}
    for tf, F in Fs.items():
        for s in L.SCALES:
            E = L.exposures(F, tf, s)
            for v in V:
                if v["tf"] == tf and v["scale"] == s:
                    Q[L.vname(v)] = L.target(E[v["rule"]], F, v["dir"])
                    real[L.vname(v)] = lc.sharpe(L.run(F, Q[L.vname(v)], tf, G)[3])
    names = [L.vname(v) for v in V]
    rng = np.random.default_rng(seed)
    mat = np.empty((n, len(names)))
    for i in range(n):
        f = rng.uniform(0.1, 0.9)
        for j, nm in enumerate(names):
            v = parse(nm)
            F = Fs[v["tf"]]
            q = Q[nm].copy()
            w = F["n_warm"]
            live = q[w:]
            q[w:] = np.roll(live, int(f * len(live)))
            mat[i, j] = lc.sharpe(L.run(F, q, v["tf"], G)[3])
    out = familywise(names, np.array([real[x] for x in names]), mat)
    out["n_draws"] = n
    jdump(out, OUT / "mom4a_placebo.json")
    print(json.dumps({r: out["picks"].get(r) for r in K.RULES}, indent=1))


def familywise(names, real, mat):
    gs = json.load(open(OUT / "mom4a_grid_summary.json"))
    single, fam36 = lc.familywise_p(real, mat)
    out = {"null_mean_all": float(mat.mean()), "picks": {}}
    for r in K.RULES:
        idx = [i for i, x in enumerate(names) if x.startswith(r + "_")]
        _, fam12 = lc.familywise_p(real[idx], mat[:, idx])
        for nm in sorted({gs["picks"][r]["pick"], f"{r}_1D_x1_L"}):
            if nm not in names:
                continue
            j = names.index(nm)
            out["picks"][nm] = {"real": float(real[j]), "single_p": float(single[j]), "fam_p_36": float(fam36[j]),
                                "fam_p_rule12": float(fam12[idx.index(j)]),
                                "null_median": float(np.median(mat[:, j])),
                                "null_p95": float(np.percentile(mat[:, j], 95))}
    out["null_max_median"] = float(np.median(mat.max(axis=1)))
    return out


# ------------------------------------------------------------------ slot shuffles
def shuffle(kind, n, seed):
    G = L.load_G()
    rng = np.random.default_rng(seed)
    names = None
    rows = []
    t0 = time.time()
    f = L.SCR / f"shuffle{kind}_seed{seed}.npz"
    for i in range(n):
        Fs = L.null_A(G, rng) if kind == "A" else L.null_B(G, rng)
        res = L.grid_sharpes(G, Fs)
        if names is None:
            names = sorted(res)
        rows.append([res[x] for x in names])
        if i % 25 == 0 or i == n - 1:
            np.savez(f, mat=np.array(rows), names=names)
            print(kind, i, round(time.time() - t0, 1), "s", flush=True)


def luck():
    df = pd.read_csv(OUT / "mom4a_grid_36.csv").set_index("name")
    out = {}
    for kind in ("A", "B"):
        fs = sorted(L.SCR.glob(f"shuffle{kind}_seed*.npz"))
        if not fs:
            continue
        names = [str(x) for x in np.load(fs[0])["names"]]
        mat = np.vstack([np.load(f)["mat"] for f in fs])
        real = df.loc[names, "sh_all"].to_numpy()
        o = familywise(names, real, mat)
        o["n_shuffles"] = int(mat.shape[0])
        o["versions"] = len(names)
        out[kind] = o
    out["statistic"] = "whole-span (Dec 2012 - Dec 2025) daily Sharpe at real MNQ cost"
    out["A"] = out.get("A", {})
    out["A"]["what"] = "daily bars' moves swapped within calendar years (18 daily versions; fam_p_36 = over those 18)"
    out["B"] = out.get("B", {})
    out["B"]["what"] = "4h moves swapped within year and slot, daily rebuilt (all 36 versions)"
    jdump(out, OUT / "mom4a_slot_shuffle.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ random walk
def rw(n_paths=10):
    import momx_data as MD
    out = {}
    V = L.versions()
    names = [L.vname(v) for v in V]
    isL = np.array([v["dir"] == "L" for v in V])
    for drift in (0.0, 0.16):
        per = []
        for seed in range(n_paths):
            m = lc.random_walk_bars(3400, seed=seed, session="24h", price0=2700.0)
            if drift:
                yrs = (m["ts_event"] - m["ts_event"].iloc[0]).dt.total_seconds().to_numpy() / (365.25 * 86400)
                g = np.exp(drift * yrs)
                for col in ("open", "high", "low", "close"):
                    m[col] = m[col].to_numpy() * g
            G = MD.build_all(m)
            del m
            Fs = {L.DAY: L.h4_frame({L.H4: G[L.DAY]}), L.H4: L.h4_frame(G)}
            Gd = {"days": G["days"], L.DAY: G[L.DAY], L.H4: G[L.H4]}
            gr = L.grid_sharpes(Gd, Fs, cost_kw=L.COSTS["gross"])
            rc = L.grid_sharpes(Gd, Fs)
            sh = np.array([gr[x] for x in names])
            _, bh = L.buy_hold(Gd)
            row = {"seed": seed, "path_buy_hold_sharpe": lc.sharpe(bh), "mean_gross_L": float(sh[isL].mean()),
                   "mean_gross_LS": float(sh[~isL].mean()),
                   "mean_real_all": float(np.mean([rc[x] for x in names]))}
            for r in K.RULES:
                row[f"{r}_gross_LS"] = float(np.mean([gr[x] for x in names if x.startswith(r) and x.endswith("LS")]))
            per.append(row)
            print(drift, row, flush=True)
        P = pd.DataFrame(per)
        out[f"drift_{drift}"] = {"per_path": per, "mean": {c: float(P[c].mean()) for c in P.columns if c != "seed"},
                                 "se": {c: float(P[c].std(ddof=1) / math.sqrt(len(P))) for c in P.columns
                                        if c != "seed"}}
    jdump(out, OUT / "mom4a_random_walk.json")
    print(json.dumps({k: out[k]["mean"] for k in out}, indent=1))


# ------------------------------------------------------------------ old-years gate
def gate():
    yd, yo, yc = L.yahoo()
    m = yd < L.GATE_END
    yd, yo, yc = yd[m], yo[m], yc[m]
    live = yd >= L.GATE_START
    F = {"o": yo, "c": yc, "live": live, "gapn": np.zeros(len(yc), bool), "n_warm": 0}
    E = K.exposure_all(pd.DataFrame({"Close": yc}), 1.0, 252.0, 1)
    out = {"window": "Yahoo ^NDX 1993-01-04 - 2012-11-30, as-sent daily x1 long only, 0.02% a round trip per unit",
           "opens_equal_prev_close_share_pre2000": float(np.mean(np.isclose(yo[1:], yc[:-1])[yd[1:] <
                                                                                             dt.date(2000, 1, 1).toordinal()]))}
    for r in K.RULES:
        q = L.target(E[r], F, "L")
        R = K.simulate(F["o"], F["c"], q, F["gapn"])
        net = R["pnl"] - K.bar_cost(R, pct=0.0002)
        prev = np.r_[yc[0], yc[:-1]]
        pc = (net / prev * 100)[live]
        dd = yd[live]
        yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in dd]).year
        out[r] = {"net_index_points": float(net[live].sum()), "sum_pct": float(pc.sum()), "sharpe": lc.sharpe(pc),
                  "verdict": "alive" if net[live].sum() > 0 else "DEAD (loses money 1993-2012)",
                  "per_decade_sum_pct": {"1993-1999": float(pc[yrs < 2000].sum()),
                                         "2000-2009": float(pc[(yrs >= 2000) & (yrs < 2010)].sum()),
                                         "2010-2012": float(pc[yrs >= 2010].sum())},
                  "sharpe_2000_2002": lc.sharpe(pc[(yrs >= 2000) & (yrs <= 2002)]),
                  "avg_contracts": float(np.abs(R["held"][live]).mean())}
        bh = np.r_[0.0, np.diff(yc) / yc[:-1] * 100][live]
        out[r]["buy_hold_sharpe"] = lc.sharpe(bh)
        out[r]["buy_hold_sum_pct"] = float(bh.sum())
    jdump(out, OUT / "mom4a_gate.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ trials
def trial_rows():
    w = "NQ 2012-12..2025-12"
    rows = [f"mom4a,{v['rule']},{L.vname(v)},{w},{TODAY}" for v in L.versions()]
    rows += [f"mom4a,{r},gate_{r}_1D_x1_L,NDX 1993..2012-11,{TODAY}" for r in K.RULES]
    return rows


def log():
    flag = OUT / ".mom4a_trials_logged"
    if flag.exists():
        print("already logged")
        return
    rows = trial_rows()
    with open(MS.TRIALS, "a") as f:
        f.write("".join(r + "\n" for r in rows))
    flag.write_text(f"{len(rows)} rows appended {TODAY}\n")
    print("appended", len(rows))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "shuffle":
        shuffle(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "rw":
        rw(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    elif cmd == "placebo":
        placebo()
    else:
        {"grid": grid, "report": report, "luck": luck, "gate": gate, "log": log}[cmd]()
