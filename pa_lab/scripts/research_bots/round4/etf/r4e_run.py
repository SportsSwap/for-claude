"""R4-E runner: every declared version of ideas 1-7 on each instrument, baselines, picks, luck tests, reports.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round4/etf/r4e_run.py grid
    ... r4e_run.py luck [n_sims]
    ... r4e_run.py report
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(LAB / "scripts")); sys.path.insert(0, str(LAB))
import r4e_core as rc  # noqa: E402
import r4e_data as rd  # noqa: E402
import r4e_ideas as ri  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round4" / "etf"
WORK = rd.CACHE
ETF_COST, ETF_STRESS = 0.0002, 0.0005           # per side
MNQ_PTS, MNQ_USD, MNQ_STRESS = 1.12, 2.0, 0.0001   # round trip points, $ per point, per side (0.02% a round trip)
IDEAS = {1: ("connors_rsi2", ["QQQ", "MNQ"]), 2: ("turn_of_month", ["SPY", "MNQ"]),
         3: ("rubber_band", ["SPY", "MNQ"]), 4: ("mfi2", ["QQQ", "MNQ"]), 5: ("iwm_june", ["IWM"]),
         6: ("faber_spy_gld_tlt", ["SPY+GLD+TLT"]), 7: ("xlp_weekly_rsi2", ["XLP"])}
WINDOWS = [("full", None, None), ("train", None, "2022-12-31"), ("test", "2023-01-01", "2025-12-31"),
           ("p1", "2012-12-01", "2021-09-30"), ("p2", "2021-10-01", "2024-07-31"), ("p3", "2024-08-01", "2025-12-31")]


# ------------------------------------------------------------------ data
_CACHE = {}


def inst_df(name):
    if name not in _CACHE:
        if name == "MNQ":
            _CACHE[name] = rd.mnq_daily()
        elif name == "SPY+GLD+TLT":
            ds = [rd.yahoo(s) for s in ("SPY", "GLD", "TLT")]
            m = ds[0][["date", "c"]].rename(columns={"c": "SPY"})
            for s, d in zip(("GLD", "TLT"), ds[1:]):
                m = m.merge(d[["date", "c"]].rename(columns={"c": s}), on="date", how="inner")
            _CACHE[name] = m.reset_index(drop=True)
        else:
            _CACHE[name] = rd.yahoo(name)
    return _CACHE[name]


def tradable(df):
    return ~df["warm"].to_numpy(bool) if "warm" in df else np.ones(len(df), bool)


def window_masks(dates, trad):
    d = pd.to_datetime(pd.Series(dates)).to_numpy()
    out = {}
    for nm, a, b in WINDOWS:
        m = trad.copy()
        if a:
            m &= d >= np.datetime64(a)
        if b:
            m &= d <= np.datetime64(b)
        out[nm] = m
    return out


def qqq_ext_for_mnq(p, mdf):
    """QQQ's MFI(2) entry / exit flags placed on the MNQ calendar by date."""
    q = inst_df("QQQ")
    e, x, *_ = ri.signals(4, q, p)
    s = pd.DataFrame({"date": q.date, "e": e, "x": x}).set_index("date")
    al = s.reindex(pd.to_datetime(mdf.date))
    return al.e.fillna(False).to_numpy(bool), al.x.fillna(False).to_numpy(bool)


# ------------------------------------------------------------------ one run -> daily returns
def daily_series(inst, b, t, stress=False):
    """Daily % (and points for MNQ) at main or stress cost."""
    if inst == "MNQ":
        pc = np.r_[b.c[0], b.c[:-1]]
        if stress:
            return rc.daily_returns(b, t, MNQ_STRESS), None
        pts = rc.daily_points(b, t, MNQ_PTS)
        return pts / pc, pts
    return rc.daily_returns(b, t, ETF_STRESS if stress else ETF_COST), None


def run_one(idea, inst, p, touch=False, df=None):
    df = inst_df(inst) if df is None else df
    if idea == 6:
        cl = df[["SPY", "GLD", "TLT"]].to_numpy(float)
        r, t = ri.faber(cl, df.date, p["fast"], p["slow"], ETF_COST)
        rs, _ = ri.faber(cl, df.date, p["fast"], p["slow"], ETF_STRESS)
        t["ret"] = t.px_out / t.px_in - 1 - 2 * ETF_COST
        return df, t, r, rs, None
    ext = qqq_ext_for_mnq(p, df) if (idea == 4 and inst == "MNQ") else None
    b, t = ri.run(idea, df, p, touch=touch, ext=ext, tradable=tradable(df))
    r, pts = daily_series(inst, b, t)
    rs, _ = daily_series(inst, b, t, stress=True)
    cost = 0.0 if inst == "MNQ" else ETF_COST
    t = t.copy()
    t["ret"] = (t.px_out - t.px_in - (MNQ_PTS if inst == "MNQ" else 0)) / t.px_in - 2 * cost
    if inst == "MNQ":
        t["usd"] = (t.px_out - t.px_in - MNQ_PTS) * MNQ_USD
    return df, t, r, rs, pts


def baselines(inst):
    """{'buy_hold': (t, r, rs, pts), 'macd': ...} on the instrument's tradable days."""
    df = inst_df(inst)
    out = {}
    if inst == "SPY+GLD+TLT":
        cl = df[["SPY", "GLD", "TLT"]].to_numpy(float)
        out["buy_hold"] = (None, ri.equal_hold(cl, df.date, ETF_COST), ri.equal_hold(cl, df.date, ETF_STRESS), None)
        rr, rs = np.zeros(len(df)), np.zeros(len(df))
        for j in range(3):
            b = rc.Bars(cl[:, j], cl[:, j], cl[:, j], cl[:, j])
            on = rc.macd_long(cl[:, j])
            t = rc.simulate(b, on, ~on)
            rr += rc.daily_returns(b, t, ETF_COST) / 3; rs += rc.daily_returns(b, t, ETF_STRESS) / 3
        out["macd"] = (None, rr, rs, None)
        return out
    b = ri.df_bars(df); trad = tradable(df)
    first = np.flatnonzero(trad)[0]
    e = np.zeros(len(df), bool); e[first] = True
    t = rc.simulate(b, e, np.zeros(len(df), bool))
    r, pts = daily_series(inst, b, t); rs, _ = daily_series(inst, b, t, True)
    out["buy_hold"] = (t, r, rs, pts)
    on = rc.macd_long(df.c.to_numpy(float)) & trad
    t = rc.simulate(b, on, ~on)
    r, pts = daily_series(inst, b, t); rs, _ = daily_series(inst, b, t, True)
    out["macd"] = (t, r, rs, pts)
    return out


# ------------------------------------------------------------------ stats
def usd_stats(dates, pts, t, mask):
    """1-contract MNQ dollars inside the window."""
    d = pd.to_datetime(pd.Series(dates))[mask]
    usd = pts[mask] * MNQ_USD
    yrs = max((d.iloc[-1] - d.iloc[0]).days / 365.25, 1e-9)
    mo = pd.Series(usd).groupby((d.dt.year * 100 + d.dt.month).to_numpy()).sum()
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0
    tt = t[mask[t.i_in.to_numpy()]] if t is not None and len(t) else None
    tu = tt.usd.to_numpy() if tt is not None and "usd" in tt else np.zeros(0)
    srt = np.sort(tu); ntop = math.ceil(0.01 * len(tu))
    streak = cur = 0
    for v in tu:
        cur = cur + 1 if v < 0 else 0; streak = max(streak, cur)
    return {"usd_per_year": float(usd.sum() / yrs), "usd_total": float(usd.sum()), "usd_worst_month": float(mo.min()),
            "usd_worst_drop": dd, "usd_losing_streak": int(streak),
            "usd_without_top1pct": float(srt[:len(srt) - ntop].sum()) if len(srt) else 0.0}


def window_stats(inst, df, t, r, rs, pts, masks):
    rows = {}
    for nm, m in masks.items():
        if m.sum() < 20:
            continue
        dts = df.date.to_numpy()[m]
        s = rc.metrics(dts, r[m])
        s["sharpe_stress"] = rc.sharpe(rs[m]); s["total_stress"] = float(np.prod(1 + rs[m]) - 1)
        if t is not None and len(t):
            tm = m[t.i_in.to_numpy()]
            tr = t.ret.to_numpy()[tm]
            s.update(trades=int(tm.sum()), win=float((tr > 0).mean()) if len(tr) else np.nan,
                     avg_trade=float(tr.mean()) if len(tr) else np.nan)
            if "asset" not in t:
                s["in_market"] = rc.exposure(len(df), t, m)
        if pts is not None:
            s.update(usd_stats(df.date.to_numpy(), pts, t, m))
        rows[nm] = s
    return rows


# ------------------------------------------------------------------ grid
def cmd_grid():
    allrows, trials = [], []
    for idea, (slug, insts) in IDEAS.items():
        vs = ri.versions(idea)
        for inst in insts:
            df = inst_df(inst)
            masks = window_masks(df.date, tradable(df))
            for nm, ix, p in vs:
                _, t, r, rs, pts = run_one(idea, inst, p)
                for w, s in window_stats(inst, df, t, r, rs, pts, masks).items():
                    allrows.append({"idea": idea, "slug": slug, "inst": inst, "version": nm, "ix": json.dumps(ix),
                                    "main": p["main"], "window": w, **s})
                d0 = pd.to_datetime(df.date[tradable(df)]).iloc[0].date()
                trials.append((slug, f"{inst} {nm}", f"{inst} daily {d0}..2025-12-31 (train<=2022, test 2023-2025)"))
            for bn, (t, r, rs, pts) in baselines(inst).items():
                if t is not None:
                    t = t.copy(); t["ret"] = t.px_out / t.px_in - 1
                    if inst == "MNQ":
                        t["usd"] = (t.px_out - t.px_in - MNQ_PTS) * MNQ_USD
                for w, s in window_stats(inst, df, t, r, rs, pts, masks).items():
                    allrows.append({"idea": idea, "slug": slug, "inst": inst, "version": bn, "ix": "", "main": False,
                                    "window": w, **s})
            print(idea, inst, "done", flush=True)
    # idea 1 members (SURVIVORSHIP-BIASED check, never the result)
    panel, mdates = members_panel()
    trad = np.ones(len(mdates), bool)
    masks = window_masks(mdates, trad)
    for thr in (5, 10, 15):
        r, t = ri.members_portfolio(panel, thr, ETF_COST)
        rs, _ = ri.members_portfolio(panel, thr, ETF_STRESS)
        t["ret"] = t.px_out / t.px_in - 1 - 2 * ETF_COST
        for w, s in window_stats("members", pd.DataFrame({"date": mdates}), t, r, rs, None, masks).items():
            allrows.append({"idea": 1, "slug": "connors_rsi2", "inst": "NDX members (BIASED)",
                            "version": f"x={thr} stop=0 tgt=0 max4", "ix": "", "main": thr == 10, "window": w, **s})
        trials.append(("connors_rsi2", f"NDX-members-biased x={thr} max4",
                       "Yahoo current NDX members 1999..2025-12-31 (survivorship-biased)"))
    out = pd.DataFrame(allrows)
    out.to_csv(OUT / "all_versions.csv", index=False)
    pd.DataFrame(trials, columns=["idea", "version", "window"]).to_csv(WORK / "trials_pending.csv", index=False)
    print(len(out), "rows;", len(trials), "trials")


def members_panel():
    q = inst_df("QQQ")
    dates = pd.to_datetime(q.date)
    names = [s.strip() for s in (OUT / "ndx_members_2026-11-06.txt").read_text().split() if s.strip()]
    o, c = [], []
    for s in names:
        f = rd.MEMBERS / f"{s}.csv"
        if not f.exists():
            continue
        d = rd.yahoo(s, folder=rd.MEMBERS).set_index("date").reindex(dates)
        o.append(d.o.to_numpy(float)); c.append(d.c.to_numpy(float))
    return {"o": np.array(o, dtype=float).T, "c": np.array(c, dtype=float).T}, q.date.to_numpy()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "grid"
    if cmd == "grid":
        cmd_grid()


# ------------------------------------------------------------------ picks
def picks(d=None):
    """Train-only robust pick (and p1-only pick) per idea x instrument; returns a frame with test vs baselines."""
    d = pd.read_csv(OUT / "all_versions.csv") if d is None else d
    rows = []
    for (idea, inst), g in d[d.ix.notna() & (d.ix != "")].groupby(["idea", "inst"]):
        res = {}
        for per in ("train", "p1"):
            gg = g[g.window == per]
            sh = {tuple(json.loads(i)): s for i, s in zip(gg.ix, gg.sharpe)}
            sc = lc.robust(sh)
            best = max(sc, key=sc.get)
            res[per] = (gg[gg.ix == json.dumps(list(best))].version.iloc[0], sc[best])
        tr = g[g.window == "train"]
        npos = int((tr.sharpe > 0).sum())
        base = d[(d.idea == idea) & (d.inst == inst) & (d.window == "test")].set_index("version").sharpe
        main_v = g[g.main].version.iloc[0]
        for kind, v in (("main", main_v), ("pick", res["train"][0])):
            gv = g[g.version == v].set_index("window")
            rows.append({"idea": idea, "inst": inst, "kind": kind, "version": v,
                         "robust_train": res["train"][1], "p1_pick": res["p1"][0],
                         "positive_train": f"{npos}/{len(tr)}",
                         **{f"sh_{w}": gv.sharpe.get(w, np.nan) for w in ("train", "test", "p1", "p2", "p3")},
                         "sh_stress_full": gv.sharpe_stress.get("full", np.nan),
                         "test_bh": base.get("buy_hold"), "test_macd": base.get("macd"),
                         "beats_both_test": bool(gv.sharpe.get("test", -9) > max(base.get("buy_hold"), base.get("macd")))})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ luck tests
def n_trials_total():
    import csv
    with open(LAB / "results" / "research_bots" / "TRIALS.csv") as f:
        return sum(1 for _ in csv.reader(f)) - 1


def cmd_luck(idea, inst, n_sims=1000, seed=7):
    """t-test (Bonferroni), trade-order MC, resampled-market null (family-wise over all versions), deflated Sharpe."""
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round3" / "d2_flows"))
    import d2lib
    d = pd.read_csv(OUT / "all_versions.csv")
    pk = picks(d); pk = pk[(pk.idea == idea) & (pk.inst == inst)]
    vs = ri.versions(idea)
    df = inst_df(inst)
    full = window_masks(df.date, tradable(df))["full"]
    real = {}
    for nm, ix, p in vs:
        _, t, r, rs, pts = run_one(idea, inst, p)
        real[nm] = rc.sharpe(r[full])
    rng = np.random.default_rng(seed)
    b0 = ri.df_bars(df)
    sims = np.zeros((n_sims, len(vs)))
    start = int(np.flatnonzero(tradable(df))[0]) or 1
    for k in range(n_sims):
        nb = rc.resample_bars(b0, rng, start=start)
        dfk = df.copy()
        dfk["o"], dfk["h"], dfk["l"], dfk["c"] = nb.o, nb.h, nb.l, nb.c
        if "os" in dfk:
            dfk["os"], dfk["hs"], dfk["ls"] = nb.os, nb.hs, nb.ls
        if nb.v is not None:
            dfk["v"] = nb.v
        for j, (nm, ix, p) in enumerate(vs):
            _, t, r, rs, pts = run_one(idea, inst, p, df=dfk)
            sims[k, j] = rc.sharpe(r[full])
    names = [v[0] for v in vs]
    single, fam = lc.familywise_p([real[n] for n in names], sims)
    sd_all = float(np.std(list(real.values()), ddof=1))
    ntot = n_trials_total()
    out = []
    for _, row in pk.iterrows():
        _, t, r, rs, pts = run_one(idea, inst, dict(vs[names.index(row.version)][2]))
        tr = t.ret.to_numpy()
        tt = lc.ttest_R(tr, n_tests=len(vs))
        tt_all = lc.ttest_R(tr, n_tests=ntot)
        mc = lc.trade_order_mc(tr * 100, n=10000)
        dsr, sr0 = d2lib.deflated_sharpe(real[row.version], int(full.sum()), ntot, max(sd_all, 0.1))
        j = names.index(row.version)
        out.append({"kind": row.kind, "version": row.version, "sharpe_full": real[row.version],
                    "trades": len(tr), "t": tt["t"], "p": tt["p"], "p_bonf_idea": tt["p_bonf"],
                    "p_bonf_all_trials": tt_all["p_bonf"], "null_p_single": float(single[j]),
                    "null_p_familywise": float(fam[j]), "deflated_sharpe_prob": dsr, "n_trials_counted": ntot,
                    "mc_dd_real_pct": mc["dd_real"], "mc_dd_median_pct": mc["dd_median"],
                    "mc_dd_p95_pct": mc["dd_p95"], "mc_dd_worst_pct": mc["dd_worst"], "null_sims": n_sims})
    res = pd.DataFrame(out)
    res.to_csv(OUT / f"luck_idea{idea}_{inst}.csv", index=False)
    print(res.round(3).to_string())


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "luck":
    cmd_luck(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1000)


# ------------------------------------------------------------------ reports
def md(df, digits=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:,.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def per_year_table(idea, inst, versions):
    df = inst_df(inst); trad = tradable(df)
    yr = pd.to_datetime(df.date).dt.year.to_numpy()
    cols = {}
    bl = baselines(inst)
    for lab, v in versions:
        if v in bl:
            t, r, rs, pts = bl[v]
        else:
            p = [q for n, _, q in ri.versions(idea) if n == v][0]
            _, t, r, rs, pts = run_one(idea, inst, p)
        s = pd.Series(r[trad]).groupby(yr[trad]).apply(lambda x: np.prod(1 + x) - 1) * 100
        cols[f"{lab} %"] = s
        if pts is not None:
            cols[f"{lab} $"] = pd.Series(pts[trad] * MNQ_USD).groupby(yr[trad]).sum()
    t = pd.DataFrame(cols); t.index.name = "year"
    return t.reset_index()


def filter_report_idea1(inst):
    """Trades the SMA(200) filter removes (signal days with close below SMA200) vs the ones it keeps."""
    df = inst_df(inst); c = df.c.to_numpy(float)
    r2 = rc.rsi(c, 2); s5 = rc.sma(c, 5); s200 = rc.sma(c, 200)
    e = (c < s5) & (r2 < 10) & np.isfinite(s200) & tradable(df)
    b = ri.df_bars(df)
    t = rc.simulate(b, e, c > s5, mode="open")
    above = c[t.i_sig] > s200[t.i_sig]
    cost = MNQ_PTS if inst == "MNQ" else 0
    ret = ((t.px_out - t.px_in - cost) / t.px_in - (0 if inst == "MNQ" else 2 * ETF_COST)).to_numpy() * 100
    rows = []
    for lab, m in (("kept (close above SMA200)", above), ("removed (close below SMA200)", ~above)):
        rows.append({"trades": lab, "n": int(m.sum()), "win": float((ret[m] > 0).mean()), "avg % per trade": float(ret[m].mean()),
                     "sum %": float(ret[m].sum())})
    return pd.DataFrame(rows)


def cmd_report():
    d = pd.read_csv(OUT / "all_versions.csv")
    pk = picks(d)
    pk.to_csv(OUT / "picks.csv", index=False)
    for idea, (slug, insts) in IDEAS.items():
        folder = OUT / f"idea{idea}_{slug}"; folder.mkdir(exist_ok=True)
        L = [f"# Idea {idea}: {slug.replace('_', ' ')} - R4-E results (data to 31 Dec 2025)", "",
             "Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points "
             "a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, "
             "test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.", ""]
        for inst in insts:
            g = d[(d.idea == idea) & (d.inst == inst)]
            pr = pk[(pk.idea == idea) & (pk.inst == inst)]
            pick_v = pr[pr.kind == "pick"].version.iloc[0]
            main_v = pr[pr.kind == "main"].version.iloc[0]
            L += [f"## {inst}", "",
                  f"{len(g[g.window=='train']) - 2} versions; positive Sharpe in train: {pr.positive_train.iloc[0]}. "
                  f"Video rule (MAIN): `{main_v}`. Train robust pick: `{pick_v}`. p1-only pick: `{pr.p1_pick.iloc[0]}`.", ""]
            rows = []
            for lab, v in (("MAIN (video)", main_v), ("train pick", pick_v), ("buy and hold", "buy_hold"), ("MACD 12/144/9", "macd")):
                gv = g[g.version == v].set_index("window")
                rows.append({"version": lab, **{f"Sharpe {w}": gv.sharpe.get(w, np.nan) for w in ("train", "test", "p1", "p2", "p3")},
                             "CAGR full %": gv.cagr.get("full") * 100, "worst drop %": gv.worst_drop.get("full") * 100,
                             "trades": gv.trades.get("full", np.nan) if "trades" in gv else np.nan,
                             "win %": gv.win.get("full", np.nan) * 100 if "win" in gv else np.nan,
                             "Sharpe at stress cost": gv.sharpe_stress.get("full")})
            L += [md(pd.DataFrame(rows)), ""]
            if inst == "MNQ":
                rows = []
                for lab, v in (("MAIN (video)", main_v), ("train pick", pick_v), ("buy and hold", "buy_hold"), ("MACD 12/144/9", "macd")):
                    gv = g[g.version == v].set_index("window")
                    rows.append({"version": lab, "$/yr full": gv.usd_per_year.get("full"), "$/yr test": gv.usd_per_year.get("test"),
                                 "worst month $": gv.usd_worst_month.get("full"), "worst drop $": gv.usd_worst_drop.get("full"),
                                 "longest losing streak": gv.usd_losing_streak.get("full"),
                                 "total $ without best 1% of trades": gv.usd_without_top1pct.get("full"),
                                 "total $": gv.usd_total.get("full")})
                L += ["Dollars for 1 MNQ contract (Dec 2012 - Dec 2025). Long only, so there are no sells.", "",
                      md(pd.DataFrame(rows), 0), ""]
            vs_list = [("MAIN", main_v), ("B&H", "buy_hold")]
            L += ["Per year (MAIN vs buy and hold):", "", md(per_year_table(idea, inst, vs_list), 1), ""]
            if idea == 1:
                L += ["Filter check (CLAUDE.md 6): trades the SMA(200) filter removes vs keeps (threshold 10, main exit):", "",
                      md(filter_report_idea1(inst)), ""]
            beats = pr.beats_both_test.any()
            L += [f"Beats both baselines in the test period (Sharpe): {'YES' if beats else 'no'}.", ""]
            lf = OUT / f"luck_idea{idea}_{inst}.csv"
            if lf.exists():
                L += ["Luck tests:", "", md(pd.read_csv(lf).drop(columns=["n_trials_counted"]), 3), ""]
        if idea == 1:
            g = d[(d.idea == 1) & (d.inst == "NDX members (BIASED)")]
            rows = [{"version": v, **{f"Sharpe {w}": gg.set_index("window").sharpe.get(w) for w in ("train", "test", "p1", "p2", "p3")},
                     "CAGR full %": gg.set_index("window").cagr.get("full") * 100,
                     "worst drop %": gg.set_index("window").worst_drop.get("full") * 100,
                     "trades": gg.set_index("window").trades.get("full")} for v, gg in g.groupby("version")]
            L += ["## SURVIVORSHIP-BIASED check: 4 positions across today's Nasdaq-100 members (NOT the result)", "",
                  "Point-in-time member prices are not available (Yahoo has no prices for removed/delisted members), so "
                  "this uses only the companies in the index in late 2026 - the winners that survived. It flatters any "
                  "buy-the-dip rule and must not be read as what the strategy would have made.", "",
                  md(pd.DataFrame(rows)), ""]
        (folder / "RESULTS.md").write_text("\n".join(L))
        print("wrote", folder / "RESULTS.md")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "report":
    cmd_report()
