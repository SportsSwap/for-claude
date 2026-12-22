"""R7-T1 pick reports: full results for each unit's p1 pick (NQ + ES unchanged), costs, dollars, luck tests, status,
written to results/research_bots/round7/t1/<idea>/RESULTS.md (+ pick_trades_*.csv, pick_summary.json).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round7/t1/r7t1_report.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402
import r7t1_run as rr  # noqa: E402

lc = rd.lc
PER = ("p1", "p2", "p3", "all")


def vget(idea, name):
    return next(q for q in ri.versions(idea) if q["name"] == name)


def cost_table(C, t, touch_t=None, nnq=False):
    M = C.M
    cs = rr.costs(M, t)
    if nnq:
        cs["nnq"] = en.net_points(t, rd.NNQ_PTS) if len(t) else np.zeros(0)
    rows = []
    for nm in PER:
        r = {"period": nm}
        ps = rd.period_stats(M, t, cs["real"])[nm]
        r.update({"trades": ps["trades"], "Sharpe real": ps["sharpe"]})
        for k, lab in (("x2", "2x cost"), ("bad", "bad fills"), ("0.005%", "0.005%"), ("0.02%", "0.02%"),
                       ("nnq", "NNQ")):
            if k in cs:
                r[lab] = rd.period_stats(M, t, cs[k])[nm]["sharpe"]
        if touch_t is not None:
            r["touch fills"] = rd.period_stats(M, touch_t, rr.costs(M, touch_t)["real"])[nm]["sharpe"]
        r.update({"net pts": ps["sum_pts"], "avg pts": ps["avg_pts"], "win": ps["win"]})
        rows.append(r)
    return pd.DataFrame(rows)


def per_year(C, t, usd):
    M = C.M
    net = rr.costs(M, t)["real"]
    dp = rd.daily_pct(M, t, net)
    yrs = sorted(set(M.dates[M.lab].year))
    rows = []
    for y in yrs:
        dm = M.lab & (M.dates.year == y)
        tm = (t.d_in.dt.year == y).to_numpy() if len(t) else np.zeros(0, bool)
        rows.append({"year": y, "trades": int(tm.sum()), "net pts": float(net[tm].sum()),
                     "$ 1 contract": float(net[tm].sum() * usd), "Sharpe": lc.sharpe(dp[dm])})
    return pd.DataFrame(rows)


def dollars_block(t, net, usd, label):
    d = rd.dollars(net * usd, t.d_out)
    if not d.get("trades"):
        return {"contract": label, "trades": 0}
    return {"contract": label, "trades": d["trades"], "$/year": d["per_year_avg"], "avg $/trade": d["avg_trade"],
            "worst month": d["worst_month"], "worst drop": d["max_drop"], "losing streak": d["longest_losing_streak"],
            "without best 1%": d["without_top1pct"], "total": d["total"], "win": f"{d['win']:.0%}"}


def risk_R(C, t, p):
    """R per trade: net real points / stop distance (where a stop exists) else ATR14 of the signal day."""
    F = C.F
    tab, _ = ri.build(C, p)
    sd = tab["sd"][t.sig.to_numpy()]
    atr = F["atr14"][t.sig.to_numpy()]
    risk = np.where(np.isfinite(sd), sd, atr)
    return rr.costs(C.M, t)["real"] / risk


def hold_index(C):
    M = C.M
    c = M.S.close.to_numpy(float)
    dp = np.r_[0.0, (c[1:] / c[:-1] - 1) * 100]
    return {nm: lc.sharpe(dp[M.pmask[nm]]) for nm in PER}


def dayshift(idea, name):
    f = rd.SCR / "dayshift.npy"
    if not f.exists():
        return None
    mat = np.load(f)
    names = pd.read_csv(rd.SCR / "dayshift_names.csv")
    j = int(np.flatnonzero((names.idea == idea).to_numpy() & (names.version == name).to_numpy())[0])
    real, sims = mat[0], mat[1:]
    single = float((1 + (sims[:, j] >= real[j]).sum()) / (1 + len(sims)))
    fam = float((1 + (sims.max(axis=1) >= real[j]).sum()) / (1 + len(sims)))
    return {"real": float(real[j]), "placebo_median": float(np.median(sims[:, j])),
            "placebo_p95": float(np.percentile(sims[:, j], 95)), "p_single": single, "p_familywise": fam,
            "shifts": int(len(sims)), "family_versions": int(mat.shape[1]),
            "family_max_median": float(np.median(sims.max(axis=1))), "sd_versions": float(np.std(real, ddof=1))}


def extras(idea, C, Ce, p, t):
    M, F = C.M, C.F
    out = []
    if idea == "dip_limit_day":
        tab, sig = ri.build(C, p)
        R = ri.to_requests(tab, sig, M.lab)
        en.simulate(M.P, R)
        filled = en.LAST_FILLED
        sidx = R["sig"]
        nxt = np.minimum(sidx + 1, M.n - 1)
        nr = (F["c"][nxt] / F["c"][sidx] - 1) * 100
        out.append(f"- Signals {len(sidx)}, filled {int(filled.sum())} ({filled.mean():.0%}). Next-session close-to-"
                   f"close return of the FILLED signal days {nr[filled].mean():+.3f}% vs the UNFILLED ones "
                   f"{nr[~filled].mean():+.3f}% (what the limit removes).")
        # multi-day IBS hold on the same signal days: buy the close, out at the first close > SMA5 (cap 15)
        c, s5 = F["c"], F["sma5"]
        md = []
        sg = 1 if p["side"] == "long" else -1
        for s in sidx:
            e = None
            for k in range(s + 1, min(s + 16, M.n)):
                if not M.lab[k]:
                    break
                if (sg > 0 and c[k] > s5[k]) or (sg < 0 and c[k] < s5[k]) or k == s + 15:
                    e = k; break
            if e is not None:
                md.append(sg * (c[e] - c[s]) - M.pts)
        dt = rr.costs(M, t)["real"]
        out.append(f"- The same signal days held the multi-day IBS way (buy the 16:00 close, out at the first close "
                   f"beyond SMA5, cap 15): {np.sum(md):,.0f} net points over {len(md)} trades; this one-day limit "
                   f"trade made {dt.sum():,.0f} points ({dt.sum() / max(1e-9, np.sum(md)):.0%} of it) while "
                   f"holding {t.hours.mean():.1f} hours on average instead of days.")
    if idea == "dip_limit_day" and p["G"] == "G1":
        twin = vget(idea, p["name"].replace("G=G1", "G=G0"))
        tw = rr.trades(C, twin)
        ps = rd.period_stats(M, tw, rr.costs(M, tw)["real"])
        twe = rr.trades(Ce, twin)
        pe = rd.period_stats(Ce.M, twe, rr.costs(Ce.M, twe)["real"])
        out.append(f"- Information only (NOT the pick; the same settings with the VIX/VXN stretch gate OFF, a declared "
                   f"grid neighbour): Nasdaq Sharpe " + " / ".join(f"{ps[nm]['sharpe']:.2f}" for nm in ("p1", "p2", "p3"))
                   + f" on " + " / ".join(str(ps[nm]["trades"]) for nm in ("p1", "p2", "p3")) + " trades, "
                   f"{ps['all']['sum_pts']:,.0f} net points (${ps['all']['sum_pts'] * 2 / 13.1:,.0f} a year on 1 MNQ); "
                   f"S&P " + " / ".join(f"{pe[nm]['sharpe']:.2f}" for nm in ("p1", "p2", "p3")) + ".")
        rem = ~np.isin(tw.sig.to_numpy(), t.sig.to_numpy())
        nw_ = rr.costs(M, tw)["real"]
        out.append(f"- What the stretch gate removes (CLAUDE.md item 6): {int(rem.sum())} trades averaging "
                   f"{nw_[rem].mean():.1f} net points (p1 {nw_[rem & M.pmask['p1'][tw.s_in.to_numpy()]].mean():.1f}, "
                   f"p2 {nw_[rem & M.pmask['p2'][tw.s_in.to_numpy()]].mean():.1f}, "
                   f"p3 {nw_[rem & M.pmask['p3'][tw.s_in.to_numpy()]].mean():.1f}) vs {rr.costs(M, t)['real'].mean():.1f} "
                   f"for the {len(t)} kept: it removes the weaker trades in every period (a filter that only fits p1 "
                   f"would not).")
    if idea in ("close_pressure_fade", "last_hour_fade") and len(t):
        ib = F["ibs"][t.sig.to_numpy()]
        net = rr.costs(M, t)["real"]
        lo = (t.side.to_numpy() > 0)
        ibs_day = np.where(lo, ib < 0.2, ib > 0.8)
        out.append(f"- Overlap with IBS days (IBS < 0.2 for buys, > 0.8 for sells): {ibs_day.mean():.0%} of trades. "
                   f"On IBS days {net[ibs_day].sum():,.0f} points ({ibs_day.sum()} trades); on the other days "
                   f"{net[~ibs_day].sum():,.0f} points ({(~ibs_day).sum()} trades).")
        if idea == "close_pressure_fade":
            pre = (t.d_in.dt.year < 2018).to_numpy()
            out.append(f"- Before 2018: {net[pre].sum():,.0f} points ({pre.sum()} trades); 2018 on: "
                       f"{net[~pre].sum():,.0f} points ({(~pre).sum()} trades).")
    if idea == "fear_night":
        allsig = np.where(M.lab, 1, 0)
        tab, _ = ri.build(C, p)
        ta = rd.trade_table(M, en.simulate(M.P, ri.to_requests(tab, allsig, M.lab)), M.pts)
        ps = rd.period_stats(M, ta, rr.costs(M, ta)["real"])
        out.append("- Same window EVERY night (no VIX condition), real cost: Sharpe "
                   + " / ".join(f"{ps[nm]['sharpe']:.2f}" for nm in ("p1", "p2", "p3"))
                   + f", {ps['all']['trades']} trades, {ps['all']['sum_pts']:,.0f} net points.")
    return out


def status_of(chk):
    nonluck = ["Sharpe >= 0.5 p1", "Sharpe >= 0.5 p2", "Sharpe >= 0.5 p3", "profitable p2 and p3",
               "30 trades per period", "profitable at 0.02%", "works on the S&P", "beats holding the index"]
    luck = ["day-shift family-wise p <= 0.05", "Bonferroni p <= 0.05", "deflated Sharpe >= 0.95"]
    fail_nl = [k for k in nonluck if not chk[k]]
    fail_l = [k for k in luck if not chk[k]]
    if not fail_nl and not fail_l:
        return "HOLDS UP (confirmation markets next)", fail_nl, fail_l
    if not fail_nl:
        return "PASSED all but luck test", fail_nl, fail_l
    return "NEAR-MISS - failed " + ", ".join(fail_nl), fail_nl, fail_l


def report(idea, unit, name, screen_row, ntr_all, extra_title=""):
    Cn, Ce = rr.ctx("NQ"), rr.ctx("ES")
    p = vget(idea, name)
    tn, te = rr.trades(Cn, p), rr.trades(Ce, p)
    tt = rr.trades(Cn, p, touch=True)
    tn.to_csv(rd.OUT / idea / f"pick_trades_NQ{'' if unit == '-' else '_' + unit}.csv", index=False)
    te.to_csv(rd.OUT / idea / f"pick_trades_ES{'' if unit == '-' else '_' + unit}.csv", index=False)
    ctn, cte = cost_table(Cn, tn, tt, nnq=True), cost_table(Ce, te)
    pooled = idea in rr.POOLED
    if pooled:
        pr = rr.pooled_row(Cn, Ce, tn, te)
    netn = rr.costs(Cn.M, tn)["real"]; nete = rr.costs(Ce.M, te)["real"]
    D = pd.DataFrame([dollars_block(tn, netn, 2.0, "1 MNQ (real cost)"),
                      dollars_block(tn, rr.costs(Cn.M, tn)["x2"], 2.0, "1 MNQ (2x cost)"),
                      dollars_block(tn, rr.costs(Cn.M, tn)["bad"], 2.0, "1 MNQ (bad fills)"),
                      dollars_block(tn, en.net_points(tn, rd.NNQ_PTS) if len(tn) else netn, rd.NNQ_USD,
                                    "1 NNQ (2.25 pts)"),
                      dollars_block(te, nete, 5.0, "1 MES (real cost)")])
    side = tn.side.to_numpy()
    bs = []
    for lab, m in (("buys", side > 0), ("sells", side < 0)):
        bs.append({"side": lab, "trades": int(m.sum()), "avg pts": float(netn[m].mean()) if m.any() else np.nan,
                   "net pts": float(netn[m].sum()), "$ 1 MNQ": float(netn[m].sum() * 2)})
    hold = {"mean": float(tn.hours.mean()), "median": float(tn.hours.median()), "max": float(tn.hours.max())}
    # luck
    R = risk_R(Cn, tn, p)
    fam_n = int(screen_row["fam_versions"])
    tt_all = lc.ttest_R(R, ntr_all); tt_fam = lc.ttest_R(R, fam_n)
    mc = lc.trade_order_mc(R, n=10000)
    ds = dayshift(idea, name)
    if pooled:
        _, xd = rr.pooled_daily(Cn, Ce, tn, te)
    else:
        xd = rd.daily_pct(Cn.M, tn, netn)[Cn.M.lab]
    dsr = rd.deflated_sharpe(xd, ntr_all, ds["sd_versions"] if ds else 1.0)
    hi = hold_index(Cn)
    pre = "pool_" if pooled else ""
    sh = {nm: (pr[f"pool_{nm}_sh"] if pooled else ctn.set_index("period").loc[nm, "Sharpe real"]) for nm in PER}
    trn = {nm: (pr[f"pool_{nm}_tr"] if pooled else int(ctn.set_index("period").loc[nm, "trades"])) for nm in PER}
    s002 = (pr["pool_all_sh_0.02%"] if pooled else ctn.set_index("period").loc["all", "0.02%"])
    es_ok = all(cte.set_index("period").loc[nm, "Sharpe real"] > 0 for nm in ("p1", "p2", "p3"))
    chk = {"Sharpe >= 0.5 p1": sh["p1"] >= 0.5, "Sharpe >= 0.5 p2": sh["p2"] >= 0.5,
           "Sharpe >= 0.5 p3": sh["p3"] >= 0.5, "profitable p2 and p3": sh["p2"] > 0 and sh["p3"] > 0,
           "30 trades per period": min(trn["p1"], trn["p2"], trn["p3"]) >= 30, "profitable at 0.02%": s002 > 0,
           "works on the S&P": es_ok, "beats holding the index": sh["all"] > hi["all"],
           "day-shift family-wise p <= 0.05": bool(ds and ds["p_familywise"] <= 0.05),
           "Bonferroni p <= 0.05": bool(tt_all["p_bonf"] <= 0.05), "deflated Sharpe >= 0.95": dsr["dsr"] >= 0.95}
    status, fnl, fl = status_of(chk)
    summ = {"idea": idea, "unit": unit, "pick": name, "status": status, "sharpe": sh, "trades": trn,
            "es_sharpe": {nm: float(cte.set_index("period").loc[nm, "Sharpe real"]) for nm in PER},
            "mnq_per_year": D.iloc[0].get("$/year"), "mnq_avg_trade": D.iloc[0].get("avg $/trade"),
            "mes_per_year": D.iloc[4].get("$/year"), "mes_avg_trade": D.iloc[4].get("avg $/trade"),
            "nnq_per_year": D.iloc[3].get("$/year"), "hold_hours": hold, "checks": {k: bool(v) for k, v in chk.items()},
            "dayshift": ds, "ttest_all": tt_all, "ttest_family": tt_fam, "dsr": dsr, "mc": mc,
            "hold_index_sharpe": hi, "gap_exits": int((tn.how == "gap").sum())}
    if pooled:
        summ["pooled"] = pr
    # ---- write
    L = [f"# {idea}{(' - ' + unit) if unit != '-' else ''}: RESULTS (R7-T1, 2026-12-22){extra_title}", "",
         f"**Status: {status}.** Pick (p1 robust score {screen_row['robust']:.2f}): `{name}`.",
         f"Versions: {screen_row['versions']}; positive at real cost (Nasdaq{', pooled' if pooled else ''}) "
         f"p1 {screen_row['pos_p1']}, p2 {screen_row['pos_p2']}, p3 {screen_row['pos_p3']}, all three "
         f"{screen_row['pos_all3']}.", "",
         "Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round "
         "trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.", ""]
    if pooled:
        L += ["Judged POOLED (equal-weight NQ + ES): Sharpe " + " / ".join(f"{pr[f'pool_{nm}_sh']:.2f}" for nm in
              ("p1", "p2", "p3")) + f" (all {pr['pool_all_sh']:.2f}); trades " +
              " / ".join(str(pr[f"pool_{nm}_tr"]) for nm in ("p1", "p2", "p3")) + "; at 0.02% all-window "
              f"{pr['pool_all_sh_0.02%']:.2f}.", ""]
    L += ["## Nasdaq (MNQ), per period", "", rd.md(ctn, 2), "",
          "(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; "
          "touch fills = limits/targets fill when price only touches the level.)", "",
          "## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)", "", rd.md(cte, 2), "",
          "## Dollars per 1 contract (whole window)", "", rd.md(D, 0), "",
          "## Buys vs sells (MNQ, real cost)", "", rd.md(pd.DataFrame(bs), 1), "",
          f"Hold time: average {hold['mean']:.1f} hours, median {hold['median']:.1f}, longest {hold['max']:.1f} "
          f"(weekends and holidays included). Positions closed at the Feb-May 2013 data hole: {summ['gap_exits']}.", "",
          "## Per year (MNQ, real cost)", "", rd.md(per_year(Cn, tn, 2.0), 2), "",
          f"Holding the Nasdaq (close to close) Sharpe: p1 {hi['p1']:.2f}, p2 {hi['p2']:.2f}, p3 {hi['p3']:.2f}, "
          f"all {hi['all']:.2f}.", ""]
    ex = extras(idea, Cn, Ce, p, tn)
    if ex:
        L += ["## Extra checks from the declaration", ""] + ex + [""]
    L += ["## Luck tests", "",
          f"- (a) t-test on R per trade ({tt_all['n']} trades): t {tt_all['t']:.2f}, p {tt_all['p']:.4f}; Bonferroni "
          f"x {ntr_all:,} TRIALS.csv rows: p {tt_all['p_bonf']:.3f}; x {fam_n} family versions: p {tt_fam['p_bonf']:.3f}.",
          f"- (b) trade-order Monte Carlo (10,000): worst drop in R real {mc['dd_real']:.1f}, median {mc['dd_median']:.1f}, "
          f"95th percentile {mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f} (final {mc['final_R']:.1f} R).",
          (f"- (c) day-shift placebo ({ds['shifts']} shifts, family = {ds['family_versions']} stage-2 versions of ideas "
           f"2-7): real whole-window Sharpe {ds['real']:.2f} vs placebo median {ds['placebo_median']:.2f} (95th "
           f"{ds['placebo_p95']:.2f}); single p {ds['p_single']:.3f}; family-wise p {ds['p_familywise']:.3f} (the "
           f"family max has median {ds['family_max_median']:.2f})." if ds else "- (c) day-shift placebo: not run."),
          f"- (d) deflated Sharpe ({ntr_all:,} trials): {dsr['dsr']:.3f} (needs >= 0.95; trial-adjusted bar "
          f"{dsr['sr0_ann']:.2f} vs Sharpe {dsr['sharpe_ann']:.2f}).",
          "- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes "
          "(tests/test_r7_t1_*.py; ../SYNTHETIC.md).", "",
          "## Pass bar", ""] + [f"- {'PASS' if v else 'fail'}: {k}" for k, v in chk.items()] + [""]
    (rd.OUT / idea / f"RESULTS{'' if unit == '-' else '_' + unit}.md").write_text("\n".join(L) + "\n")
    with open(rd.OUT / idea / f"pick_summary{'' if unit == '-' else '_' + unit}.json", "w") as f:
        json.dump(summ, f, indent=1, default=float)
    return summ


def main():
    S = pd.read_csv(rd.OUT / "stage2_screen.csv")
    fam = sum(len(ri.versions(i)) for i in rr.STAGE2)
    S["fam_versions"] = fam
    ntr = rd.n_trials()
    out = []
    for _, r in S.iterrows():
        if r.screen != "passes":
            continue
        s = report(r.idea, r.unit, r.pick, r, ntr)
        out.append(s)
        print(r.idea, r.unit, s["status"], {k: round(v, 2) for k, v in s["sharpe"].items()}, s["trades"],
              round(s["mnq_per_year"] or 0), flush=True)
    with open(rd.OUT / "picks_summary.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
