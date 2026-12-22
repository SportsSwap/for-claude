"""R7-T3 result tables for each idea's pick (written to <idea>/full.md and report.json), plus idea-specific checks.
Run: LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round7/t3/r7t3_results.py [ideas]
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r7t3_run as RUN  # noqa: E402
import r7t3_ideas as I  # noqa: E402
import r7t3_report as R  # noqa: E402
import r7t3_data as data  # noqa: E402
import r7t3_cal as cal  # noqa: E402

lc = R.lc
KEYS = RUN.KEYS
VARIANTS = [("real cost", dict(cost="real")), ("2x cost", dict(cost="x2")),
            ("bad fills (+2 ticks/side)", dict(cost="real", bad=1.0)), ("+4 ticks/side", dict(cost="real", bad=2.0)),
            ("0.005%", dict(pct=0.00005)), ("0.02%", dict(pct=0.0002)), ("NNQ / NES cost", dict(cost="nano")),
            ("no cost", dict())]


def load(idea):
    with open(RUN.SCR / f"vers_{idea}.pkl", "rb") as f:
        return pickle.load(f)


def sharpe_table(runs, pooled):
    rows = []
    for lab, kw in VARIANTS:
        ser = {}
        for key in KEYS:
            k = RUN.mkt(key)
            tr, g = runs[key]
            pn = R.net(g, tr, key, **kw)
            ser[key] = (k.dates, pn)
            rows.append({"cost": lab, "market": data.MARKETS[key]["name"], **R.sharpes(k.dates, pn)})
        if pooled:
            d, p = R.pool(ser)
            rows.append({"cost": lab, "market": "pooled", **R.sharpes(d, p)})
    return pd.DataFrame(rows)


def period_trades(runs):
    rows = []
    for key in KEYS:
        k = RUN.mkt(key)
        tr, _ = runs[key]
        c = R.counts(k.dates, tr)
        u = R.period_usd(tr, k.dates, key)
        rows.append({"market": data.MARKETS[key]["name"], **{f"trades {n}": c[n] for n in ("p1", "p2", "p3")},
                     **{f"$ {n}": u[n] for n in ("p1", "p2", "p3")}})
    return pd.DataFrame(rows)


def per_year(runs):
    out = {}
    for key in KEYS:
        k = RUN.mkt(key)
        tr, g = runs[key]
        pn = R.net(g, tr, key, cost="real")
        d = R.dollars(tr, k.dates, key)
        sy = lc.per_year(k.ord, pn, k.ord[tr.dE.astype(int)] if len(tr) else np.zeros(0), np.zeros(len(tr)))
        out[data.MARKETS[key]["name"]] = {"usd": d.get("per_year", {}),
                                         "sharpe": dict(zip(sy.period.astype(int), sy.sharpe.round(2)))}
    years = sorted({y for m in out.values() for y in m["sharpe"]})
    rows = []
    for y in years:
        r = {"year": y}
        for m, v in out.items():
            r[f"{m} $"] = v["usd"].get(y, 0)
            r[f"{m} Sharpe"] = v["sharpe"].get(y, np.nan)
        rows.append(r)
    return pd.DataFrame(rows)


def dollars_block(runs):
    rows = []
    for key in KEYS:
        k = RUN.mkt(key)
        tr, _ = runs[key]
        d = R.dollars(tr, k.dates, key)
        d.pop("per_year", None)
        d2 = R.dollars(tr, k.dates, key, cost="x2"); db = R.dollars(tr, k.dates, key, cost="real", bad=1.0)
        dn = R.dollars(tr, k.dates, key, cost="nano")
        d["usd_per_year_2x_cost"] = d2.get("usd_per_year"); d["usd_per_year_bad_fills"] = db.get("usd_per_year")
        d["usd_per_year_nano_contract"] = dn.get("usd_per_year")
        rows.append({"market": data.MARKETS[key]["name"], **d})
    return pd.DataFrame(rows).set_index("market").T


def luck_block(idea, z, runs):
    df, pick = z["df"], z["pick"]
    on = RUN.PICK_ON[idea]
    tr_all = pd.concat([runs[key][0].assign(key=key) for key in KEYS])
    pct = np.concatenate([R.trade_pct(runs[key][0], key, "real") for key in KEYS if len(runs[key][0])])
    n_idea = 2 * len(df)
    n_t3 = sum(1 for line in open(R.TRIALS) if line.startswith("R7-T3"))
    tt = lc.ttest_R(pct, n_idea)
    tt3 = lc.ttest_R(pct, n_t3)
    ser = {}
    for key in KEYS:
        k = RUN.mkt(key)
        tr, g = runs[key]
        ser[key] = (k.dates, R.net(g, tr, key, cost="real"))
    d, p = (ser["ES"] if on == "ES" else R.pool(ser))
    sd_ann = float(df[f"{on}_all"].std(ddof=1))
    ds = R.deflated(p[R.mask(d, "all")], R.n_trials(), sd_ann)
    mc = {}
    for key in KEYS:
        tr = runs[key][0]
        if len(tr):
            u = R.usd(tr, key)
            m = lc.trade_order_mc(u, 10000, seed=1)
            mc[data.MARKETS[key]["name"]] = {kk: round(v, 0) if isinstance(v, float) else v for kk, v in m.items()}
    f = RUN.OUT / RUN.FOLDER[idea] / "luck_summary.json"
    shuffle = json.load(open(f)) if f.exists() else None
    return {"t_test": {"trades": tt["n"], "t": round(tt["t"], 2), "p": round(tt["p"], 4),
                       "p_bonferroni_idea": round(tt["p_bonf"], 4), "n_idea": n_idea,
                       "p_bonferroni_all_R7T3": round(tt3["p_bonf"], 4), "n_R7T3": n_t3},
            "deflated_sharpe": ds, "trade_order_mc_usd": mc, "market_null": shuffle}


def version_counts(df, idea):
    on = RUN.PICK_ON[idea]
    out = {}
    for basis in (on, "ES", "NQ"):
        c = {n: int((df[f"{basis}_{n}"] > 0).sum()) for n in ("p1", "p2", "p3")}
        c["all three"] = int(((df[f"{basis}_p1"] > 0) & (df[f"{basis}_p2"] > 0) & (df[f"{basis}_p3"] > 0)).sum())
        c["of"] = len(df)
        out[basis] = c
    return out


# ------------------------------------------------------------------ idea extras
def extras(idea, z):
    vers, pick = z["vers"], z["pick"]
    v = vers[pick]
    out = {}
    if idea == 15:
        days, th = I.th_calendar()
        for key in KEYS:
            k = RUN.mkt(key)
            thd = data.align(pd.Series(th, index=days), k.dates, limit=0)
            nxt = np.r_[k.dC[1:] / k.dC[:-1] - 1, np.nan] * 100
            rows = {}
            for s in (0.005, 0.01):
                sig = np.abs(np.nan_to_num(thd)) >= s
                r = -np.sign(thd) * nxt
                for n in ("p1", "p2", "p3", "all"):
                    m = sig & R.mask(k.dates, n) & np.isfinite(r)
                    rows[f"|Th|>={s * 100:.1f}% {n}"] = f"{m.sum()} days, avg next-day {np.nanmean(r[m]):+.3f}%"
            out[f"next-day return after a signal ({data.MARKETS[key]['name']}, signed the paper's way)"] = rows
        for key in KEYS:
            k = RUN.mkt(key)
            tr, _ = v["runs"][key]
            if not len(tr):
                continue
            u = R.usd(tr, key)
            nxt_month = (k.dates.astype("datetime64[M]") + 1).astype("datetime64[D]")
            left = np.busday_count(k.dates, nxt_month, holidays=cal.HOL)
            me = left[tr.dE.astype(int)] <= 5
            vix = data.vix_prev(k.dates)
            med = pd.Series(vix).rolling(252, min_periods=120).median().to_numpy()
            hv = (vix > med)[tr.dE.astype(int)]
            out[f"pick split ({data.MARKETS[key]['name']}, real cost)"] = {
                "month-end week trades": f"{me.sum()} trades ${u[me].sum():.0f}",
                "mid-month trades": f"{(~me).sum()} trades ${u[~me].sum():.0f}",
                "high VIX (above 1-year median)": f"{hv.sum()} trades ${u[hv].sum():.0f}",
                "low VIX": f"{(~hv).sum()} trades ${u[~hv].sum():.0f}"}
        df = z["df"]
        j = int(df[df.NQ_n_p1 >= 20].NQ_p1.idxmax())
        out["MNQ's own best p1 version"] = {c: round(float(df.loc[j, c]), 2) if not isinstance(df.loc[j, c], str) else df.loc[j, c]
                                            for c in ("name", "NQ_p1", "NQ_p2", "NQ_p3")}
    if idea == 16:
        twin = [w for w in vers if w["prm"] == {**v["prm"], "cal": "fixed_T-3"}][0]
        eras = [("Dec 2012-Aug 2017 (T+3)", "2012-12-01", "2017-09-05"), ("Sep 2017-May 2024 (T+2)", "2017-09-05", "2024-05-28"),
                ("Jun 2024-Dec 2025 (T+1)", "2024-05-28", "2026-01-01")]
        rows = []
        for lab, w in (("settlement-adjusted (pick)", v), ("fixed T-3 (placebo calendar)", twin)):
            for key in KEYS:
                k = RUN.mkt(key)
                tr, _ = w["runs"][key]
                u = R.usd(tr, key); pc = R.trade_pct(tr, key)
                dd = k.dates[tr.dE.astype(int)]
                r = {"calendar": lab, "market": data.MARKETS[key]["name"]}
                for en, a, b in eras:
                    m = (dd >= np.datetime64(a)) & (dd < np.datetime64(b))
                    r[en] = f"{m.sum()} tr, ${u[m].sum():.0f}, avg {pc[m].mean() if m.any() else 0:+.2f}%"
                rows.append(r)
        out["settlement eras"] = pd.DataFrame(rows)
        # months the theta filter skips
        prm_none = {**v["prm"], "theta": "none"}
        rows = []
        for key in KEYS:
            k = RUN.mkt(key)
            T = I.month_table(k.dates)
            trn, _ = I.run16(k, T, prm_none)
            tr, _ = v["runs"][key]
            kept = np.isin(trn.dE.to_numpy(), tr.dE.to_numpy())
            u = R.usd(trn, key)
            dd = k.dates[trn.dE.astype(int)]
            for n in ("p1", "p23"):
                m = R.mask(dd, n)
                rows.append({"market": data.MARKETS[key]["name"], "period": n,
                             "kept (window fell)": f"{(kept & m).sum()} tr ${u[kept & m].sum():.0f}",
                             "skipped (window rose)": f"{(~kept & m).sum()} tr ${u[~kept & m].sum():.0f}"})
        out["months the theta filter removes (same entry/exit, real cost)"] = pd.DataFrame(rows)
    if idea == 17:
        rows = []
        for w in vers:
            if w["fam"] not in ("R", "C"):
                continue
            ser = {}
            nn = 0; avg = []
            for key in KEYS:
                k = RUN.mkt(key)
                sets = RUN.event_sets(k)
                tr, g = RUN.realize(w, key, sets, days=sets["fomc_nopc"])
                ser[key] = (k.dates, R.net(g, tr, key, cost="real"))
                nn += len(tr)
                if len(tr):
                    avg.append(R.trade_pct(tr, key).mean())
            d, p = R.pool(ser)
            rows.append({"version": w["name"], "trades": nn, "pooled Sharpe 2013-18": round(lc.sharpe(p[d < np.datetime64("2019-01-01")]), 2),
                         "avg % per trade": round(float(np.mean(avg)), 3) if avg else np.nan})
        out["natural placebo: the same rules on the 2013-2018 meetings WITHOUT a press conference"] = pd.DataFrame(rows)
        twin = [w for w in vers if w["fam"] == "R" and w["prm"] == {**v["prm"], "T": "retrace"}][0]
        rows = []
        for touch in (False, True):
            ser = {}
            for key in KEYS:
                k = RUN.mkt(key)
                a = I.i17_alldays(k, "R", twin["prm"], touch=touch)
                sets = RUN.event_sets(k)
                tr = a[np.isin(a.dE.to_numpy(), sets["fomc_pc"])]
                g = I.gross_from_contrib(tr, len(k.dn))
                ser[key] = (k.dates, R.net(g, tr, key, cost="real"))
            d, p = R.pool(ser)
            rows.append({"retrace target fill": "touch" if touch else "traded through", **R.sharpes(d, p)})
        out[f"touch-only target variant ({twin['name']})"] = pd.DataFrame(rows)
    if idea == 18:
        # complement of the noise area on event days
        rows = []
        for key in KEYS:
            k = RUN.mkt(key)
            sets = RUN.event_sets(k)
            g_all = RUN.noise_alldays(key)["10:00"]
            for lab, sel in (("CPI+NFP days", np.isin(g_all.dE, sets["core"])), ("FOMC days", np.isin(g_all.dE, sets["fomc_all"])),
                             ("non-event days", ~np.isin(g_all.dE, sets["all_ev"]))):
                tr = g_all[sel]
                pc = R.trade_pct(tr, key)
                dd = k.dates[tr.dE.astype(int)]
                r = {"market": data.MARKETS[key]["name"], "days": lab}
                for n in ("p1", "p2", "p3"):
                    m = R.mask(dd, n)
                    r[n] = f"{m.sum()} tr avg {pc[m].mean():+.3f}%"
                rows.append(r)
        out["noise area (first check 10:00) by day type, avg net % per trade at real cost"] = pd.DataFrame(rows)
    return out


def write(idea):
    z = load(idea)
    vers, df, pick = z["vers"], z["df"], z["pick"]
    folder = RUN.OUT / RUN.FOLDER[idea]
    if pick is None:
        return
    v = vers[pick]
    runs = v["real"]
    pooled = RUN.PICK_ON[idea] == "pool"
    parts = [f"# Idea {idea} - full tables for the p1 pick `{v['name']}` (R7-T3, generated)\n"]
    parts.append("## Sharpe by period and cost (daily, annualised)\n" + R.md(sharpe_table(runs, pooled).round(2)))
    bh = pd.DataFrame([{"market": data.MARKETS[key]["name"], **R.buy_hold(RUN.mkt(key))} for key in KEYS])
    parts.append("## Holding the index (Sharpe)\n" + R.md(bh.round(2)))
    parts.append("## Trades and $ per period (1 contract, real cost)\n" + R.md(period_trades(runs)))
    db = dollars_block(runs)
    parts.append("## Dollars, 1 contract, real cost (whole Dec 2012 - Dec 2025)\n" + R.md(db.reset_index().rename(columns={"index": "item"})))
    parts.append("## Per year (real cost)\n" + R.md(per_year(runs)))
    vc = version_counts(df, idea)
    parts.append("## Versions with a positive real-cost Sharpe\n" + "\n".join(f"- {b}: {c}" for b, c in vc.items()))
    lk = luck_block(idea, z, runs)
    parts.append("## Luck tests\n```\n" + json.dumps(lk, indent=1, default=str) + "\n```")
    ex = extras(idea, z)
    for kx, vx in ex.items():
        if isinstance(vx, pd.DataFrame):
            parts.append(f"## {kx}\n" + R.md(vx))
        else:
            parts.append(f"## {kx}\n" + "\n".join(f"- {a}: {b}" for a, b in vx.items()))
    (folder / "full.md").write_text("\n\n".join(parts) + "\n")
    for key in KEYS:
        tr = runs[key][0].copy()
        k = RUN.mkt(key)
        tr["entry_date"] = k.dates[tr.dE.astype(int)]; tr["exit_date"] = k.dates[tr.dX.astype(int)]
        tr["usd_real"] = R.usd(runs[key][0], key)
        tr.to_csv(folder / f"trades_pick_{data.MARKETS[key]['name']}.csv", index=False)
    print(f"idea {idea} written", flush=True)


if __name__ == "__main__":
    for i in ([int(x) for x in sys.argv[1:]] or [15, 16, 17, 18, 19, 20]):
        write(i)
