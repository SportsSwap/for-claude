"""R8-T1 idea 2 (dip_oco): full report of the p1 pick -> results/research_bots/round8/t1/dip_oco/RESULTS.md (+ trades,
summary json). Needs the stage-2 grid and the day-shift matrix (r8t1_oco.py grid / luck).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round8/t1/r8t1_oco_report.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402
import r8t1_oco as oc  # noqa: E402

rd, lc = co.rd, co.lc
PER = ("p1", "p2", "p3", "all")
USD = {"NQ": 2.0, "ES": 5.0}


def cost_table(C, t, tt):
    cs = oc.costs(C.M, t)
    rows = []
    for nm in PER:
        r = {"period": nm}
        ps = rd.period_stats(C.M, t, cs["real"])[nm]
        r.update({"trades": ps["trades"], "Sharpe real": ps["sharpe"]})
        for k, lab in (("x2", "2x cost"), ("bad", "bad fills"), ("0.005%", "0.005%"), ("0.02%", "0.02%"),
                       ("nnq", "NNQ")):
            if C.M.mk == "ES" and k == "nnq":
                continue
            r[lab] = rd.period_stats(C.M, t, cs[k])[nm]["sharpe"]
        r["touch fills"] = rd.period_stats(C.M, tt, oc.costs(C.M, tt)["real"])[nm]["sharpe"]
        r.update({"net pts": ps["sum_pts"], "avg pts": ps["avg_pts"], "win": ps["win"]})
        rows.append(r)
    return pd.DataFrame(rows)


def dollars_row(t, net, usd, label):
    d = rd.dollars(net * usd, t.d_out)
    return {"contract": label, "trades": d["trades"], "$/year": d["per_year_avg"], "avg $/trade": d["avg_trade"],
            "worst month": d["worst_month"], "worst drop": d["max_drop"], "losing streak": d["longest_losing_streak"],
            "without best 1%": d["without_top1pct"], "total": d["total"], "win": f"{d['win']:.0%}"}


def per_year(C, t, usd):
    net = oc.costs(C.M, t)["real"]
    dp = rd.daily_pct(C.M, t, net)
    rows = []
    for y in sorted(set(C.M.dates[C.M.lab].year)):
        dm = C.M.lab & (C.M.dates.year == y)
        tm = (t.d_in.dt.year == y).to_numpy()
        rows.append({"year": y, "trades": int(tm.sum()), "net pts": float(net[tm].sum()),
                     "$ 1 contract": float(net[tm].sum() * usd), "Sharpe": lc.sharpe(dp[dm])})
    return pd.DataFrame(rows)


def leg_split(C, t, usd):
    net = oc.costs(C.M, t)["real"]
    rows = []
    for lg in ("limit", "stop"):
        m = (t.leg == lg).to_numpy()
        rows.append({"leg": lg, "trades": int(m.sum()), "avg pts": float(net[m].mean()) if m.any() else np.nan,
                     "net pts": float(net[m].sum()), "$ 1 contract": float(net[m].sum() * usd),
                     "win": float((net[m] > 0).mean()) if m.any() else np.nan})
    return pd.DataFrame(rows)


def extras(C, v, t):
    """Unfilled-limit days' RTH return; gap-through stop fills; ambiguous bars; filter report (non-signal days)."""
    M, F = C.M, C.F
    tab, sig = oc.table(C, v)
    lim = oc.trades(C, v, leg="limit")
    nx = np.maximum(C.T.nxt, 0)
    sd = np.flatnonzero(sig)
    filled = set(lim.sig.to_numpy())
    unf = np.array([s for s in sd if s not in filled])
    o_n, c_n = F["o"][nx], F["c"][nx]
    rth_unf = (c_n[unf] / o_n[unf] - 1) * 100 if len(unf) else np.zeros(0)
    cc_unf = (c_n[unf] / F["c"][unf] - 1) * 100 if len(unf) else np.zeros(0)
    stop_t = t[t.leg == "stop"]
    gap_fill = stop_t.px_in.to_numpy() > np.ceil(tab["U"][stop_t.sig.to_numpy()] / 0.25 - 1e-9) * 0.25
    net = oc.costs(M, t)["real"]
    # filter report: the same OCO after closes with IBS >= 0.25 (what the IBS < 0.25 signal removes)
    with np.errstate(invalid="ignore"):
        other = (F["ibs"] >= 0.25) & C.valid & M.lab
    if v["G"] == "G1":
        other = other & F["stretch"]
    to = oc.trades(C, v, sig=other)
    neto = oc.costs(M, to)["real"]
    po = rd.period_stats(M, to, neto)
    # every day, buy the 09:30 open, sell the 16:00 close (RTH drift baseline)
    lab = np.flatnonzero(M.lab)
    rth_all = (F["c"][lab] / F["o"][lab] - 1) * 100
    return {"signals": int(len(sd)), "limit_fills": int(len(filled)), "unfilled": int(len(unf)),
            "unfilled_rth_avg_pct": float(rth_unf.mean()) if len(unf) else np.nan,
            "unfilled_close_to_close_avg_pct": float(cc_unf.mean()) if len(unf) else np.nan,
            "oco_fills": int(len(t)), "stop_leg_gap_open_fills": int(gap_fill.sum()),
            "stop_leg_gap_open_avg_pts": float(net[(t.leg == "stop").to_numpy()][gap_fill].mean()) if gap_fill.any() else np.nan,
            "ambiguous_bars": int(t.ambiguous.sum()),
            "nonsignal_trades": int(len(to)), "nonsignal_avg_pts": float(neto.mean()) if len(to) else np.nan,
            "nonsignal_sharpe": {k: po[k]["sharpe"] for k in PER},
            "nonsignal_avg_by_period": {k: po[k]["avg_pts"] for k in PER},
            "rth_every_day_avg_pct": float(rth_all.mean()), "rth_every_day_sharpe": lc.sharpe(rth_all)}


def dayshift(name):
    f = co.SCR / "oco_dayshift.npy"
    if not f.exists():
        return None
    mat = np.load(f)
    names = pd.read_csv(co.SCR / "oco_dayshift_names.csv").version.tolist()
    j = names.index(name)
    real, sims = mat[0], mat[1:]
    return {"real": float(real[j]), "placebo_median": float(np.median(sims[:, j])),
            "placebo_p95": float(np.percentile(sims[:, j], 95)),
            "p_single": float((1 + (sims[:, j] >= real[j]).sum()) / (1 + len(sims))),
            "p_familywise": float((1 + (sims.max(axis=1) >= real[j]).sum()) / (1 + len(sims))),
            "shifts": int(len(sims)), "family_versions": int(mat.shape[1]),
            "family_max_median": float(np.median(sims.max(axis=1))), "sd_versions": float(np.std(real, ddof=1))}


def status_of(chk):
    fails = [k for k, v in chk.items() if not v]
    luck = {"day-shift family-wise p <= 0.05", "Bonferroni p <= 0.05", "deflated Sharpe >= 0.95"}
    if not fails:
        return "PASSED all tests (holds up)"
    if set(fails) <= luck:
        return "PASSED all but luck test"
    return "NEAR-MISS - failed " + ", ".join(f for f in fails if f not in luck)


def main():
    v, rob, row, g, robs = oc.do_pick()
    name = v["name"]
    Cn, Ce = oc.ctx("NQ"), oc.ctx("ES")
    tn, te = oc.trades(Cn, v), oc.trades(Ce, v)
    ttn, tte = oc.trades(Cn, v, touch=True), oc.trades(Ce, v, touch=True)
    netn, nete = oc.costs(Cn.M, tn)["real"], oc.costs(Ce.M, te)["real"]
    ctn, cte = cost_table(Cn, tn, ttn), cost_table(Ce, te, tte)
    dol = pd.DataFrame([dollars_row(tn, netn, 2.0, "1 MNQ (real cost)"),
                        dollars_row(tn, oc.costs(Cn.M, tn)["x2"], 2.0, "1 MNQ (2x cost)"),
                        dollars_row(tn, oc.costs(Cn.M, tn)["bad"], 2.0, "1 MNQ (bad fills)"),
                        dollars_row(tn, oc.costs(Cn.M, tn)["nnq"], rd.NNQ_USD, "1 NNQ (2.25 pts)"),
                        dollars_row(te, nete, 5.0, "1 MES (real cost)"),
                        dollars_row(te, oc.costs(Ce.M, te)["bad"], 5.0, "1 MES (bad fills)")])
    pyn, pye = per_year(Cn, tn, 2.0), per_year(Ce, te, 5.0)
    lsn, lse = leg_split(Cn, tn, 2.0), leg_split(Ce, te, 5.0)
    exn, exe = extras(Cn, v, tn), extras(Ce, v, te)
    # luck: pooled R per trade (net real / ATR14 of the signal day)
    Rn = netn / Cn.F["atr14"][tn.sig.to_numpy()]; Re = nete / Ce.F["atr14"][te.sig.to_numpy()]
    R = np.r_[Rn, Re]
    ntr_all = co.n_trials()
    fam_n = 64
    tt_all, tt_fam = lc.ttest_R(R, ntr_all), lc.ttest_R(R, fam_n)
    mc = lc.trade_order_mc(Rn, n=10000)
    ds = dayshift(name)
    xd = oc.pooled(Cn, Ce, tn, te)
    dsr = rd.deflated_sharpe(xd.to_numpy(), ntr_all, ds["sd_versions"] if ds else 1.0)
    c = Cn.M.S.close.to_numpy(float)
    dp = np.r_[0.0, (c[1:] / c[:-1] - 1) * 100]
    hold_ix = {nm: lc.sharpe(dp[Cn.M.pmask[nm]]) for nm in PER}
    sh = {nm: float(row[f"pool_{nm}_sh"]) for nm in PER}
    trn = {nm: int(row[f"pool_{nm}_tr"]) for nm in PER}
    es_ok = all(cte.set_index("period").loc[nm, "Sharpe real"] > 0 for nm in ("p1", "p2", "p3"))
    chk = {"Sharpe >= 0.5 p1": sh["p1"] >= 0.5, "Sharpe >= 0.5 p2": sh["p2"] >= 0.5, "Sharpe >= 0.5 p3": sh["p3"] >= 0.5,
           "profitable p2 and p3": sh["p2"] > 0 and sh["p3"] > 0, "30 trades per period": min(trn["p1"], trn["p2"], trn["p3"]) >= 30,
           "profitable at 0.02%": row["pool_all_sh_0.02%"] > 0, "works on the S&P": es_ok,
           "beats holding the index": sh["all"] > hold_ix["all"],
           "day-shift family-wise p <= 0.05": bool(ds and ds["p_familywise"] <= 0.05),
           "Bonferroni p <= 0.05": tt_all["p_bonf"] <= 0.05, "deflated Sharpe >= 0.95": dsr["dsr"] >= 0.95}
    status = status_of(chk)
    gg = g
    npos = {nm: int((gg[f"pool_{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")}
    hold = {"mean": float(tn.hours.mean()), "median": float(tn.hours.median()), "max": float(tn.hours.max())}
    summ = {"idea": oc.IDEA, "pick": name, "robust": rob, "status": status, "pooled_sharpe": sh, "pooled_trades": trn,
            "nq_sharpe": {nm: float(ctn.set_index("period").loc[nm, "Sharpe real"]) for nm in PER},
            "es_sharpe": {nm: float(cte.set_index("period").loc[nm, "Sharpe real"]) for nm in PER},
            "dollars": dol.to_dict("records"), "extras_nq": exn, "extras_es": exe, "ttest_all": tt_all,
            "ttest_family": tt_fam, "mc": mc, "dayshift": ds, "dsr": dsr, "checks": chk, "hold_hours": hold,
            "hold_index": hold_ix, "versions_positive": npos, "trials": ntr_all}
    (oc.OUTD / "pick_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    tn.to_csv(oc.OUTD / "pick_trades_NQ.csv", index=False); te.to_csv(oc.OUTD / "pick_trades_ES.csv", index=False)
    pooled_tab = pd.DataFrame([{"period": nm, "trades": trn[nm], "Sharpe real": sh[nm],
                                "0.02%": row[f"pool_{nm}_sh_0.02%"], "2x cost": row[f"pool_{nm}_sh_x2"],
                                "bad fills": row[f"pool_{nm}_sh_bad"]} for nm in PER])
    L = [f"# dip_oco - Dip-day OCO long (limit below OR buy stop above): RESULTS (R8-T1, 2026-12-23)", "",
         f"**Status: {status}.** Pick (p1 robust score {rob:.2f}, pooled NQ + ES): `{name}`.",
         f"Versions: 48 (+16 report-only single-leg rows); pooled real-cost Sharpe positive in p1 {npos['p1']}, "
         f"p2 {npos['p2']}, p3 {npos['p3']} of 48.", "",
         "Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). MNQ 1.12 pts ($2/pt), MES 0.75 pts "
         "($5/pt) a round trip. Sharpe from daily % pnl on all sessions of the period.", "",
         "## The rule in plain words",
         "After a 16:00 New York close in the bottom quarter of the day's range (IBS < 0.25), place two buy orders for "
         "the next session, one cancels the other: a buy limit 0.5 x ATR14 below the close, and a buy stop 0.25 x ATR14 "
         "above it. Whichever fills first is the trade; the other is cancelled. Limit leg: sell at a resting target at "
         "the prior close, else at the 16:00 close. Stop leg: sell at the 16:00 close. No stop. No VIX gate.", "",
         "## Pooled NQ + ES (the judged unit)", "", co.md(pooled_tab), "",
         "## Nasdaq (MNQ)", "", co.md(ctn), "", "## S&P 500 (MES), unchanged", "", co.md(cte), "",
         "## Dollars per 1 contract (whole window)", "", co.md(dol, 0), "",
         "## Which leg made the money", "", "Nasdaq:", "", co.md(lsn), "", "S&P:", "", co.md(lse), "",
         f"Hold: average {hold['mean']:.1f} hours, median {hold['median']:.1f}, longest {hold['max']:.1f} (MNQ). "
         "All trades are buys (long-only idea).", "",
         "## Per year (MNQ, real cost)", "", co.md(pyn), "", "## Per year (MES, real cost)", "", co.md(pye), "",
         "## Extra checks from the declaration (and CLAUDE.md item 6)"]
    for mk, ex in (("Nasdaq", exn), ("S&P", exe)):
        L += [f"- {mk}: {ex['signals']} signals; the limit alone would fill {ex['limit_fills']}; the OCO filled "
              f"{ex['oco_fills']}. Signal days the limit would NOT fill: {ex['unfilled']}, next-session RTH return "
              f"(09:30 open -> 16:00) {ex['unfilled_rth_avg_pct']:+.3f}% on average vs close-to-close "
              f"{ex['unfilled_close_to_close_avg_pct']:+.3f}% (the rest is the overnight gap). Stop-leg fills at a "
              f"gapped open: {ex['stop_leg_gap_open_fills']} (avg {ex['stop_leg_gap_open_avg_pts']:.2f} net pts). "
              f"Ambiguous bars (both legs in one minute): {ex['ambiguous_bars']}.",
              f"- {mk}, what the IBS < 0.25 signal removes: the same OCO after the other closes (IBS >= 0.25) made "
              f"{ex['nonsignal_trades']} trades averaging {ex['nonsignal_avg_pts']:.2f} net pts (per period avg "
              + ", ".join(f"{k} {ex['nonsignal_avg_by_period'][k]:.2f}" for k in ("p1", "p2", "p3"))
              + "; Sharpe " + ", ".join(f"{k} {ex['nonsignal_sharpe'][k]:.2f}" for k in ("p1", "p2", "p3"))
              + f"). Buying every 09:30 open and selling at 16:00: avg {ex['rth_every_day_avg_pct']:+.3f}%, "
              f"Sharpe {ex['rth_every_day_sharpe']:.2f}."]
    L += ["", f"Holding the Nasdaq (close to close) Sharpe: " + ", ".join(f"{k} {hold_ix[k]:.2f}" for k in PER) + ".", "",
          "## Luck tests",
          f"- (a) t-test on R per trade (pooled NQ + ES, {tt_all['n']} trades): t {tt_all['t']:.2f}, p {tt_all['p']:.4f}; "
          f"Bonferroni x {ntr_all:,} TRIALS.csv rows: p {tt_all['p_bonf']:.3f}; x {fam_n} family versions: p {tt_fam['p_bonf']:.3f}.",
          f"- (b) trade-order Monte Carlo (10,000, MNQ R): worst drop real {mc['dd_real']:.1f} R, median {mc['dd_median']:.1f}, "
          f"95th percentile {mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f} (final {mc['final_R']:.1f} R)."]
    if ds:
        L.append(f"- (c) day-shift placebo ({ds['shifts']} shifts, family = {ds['family_versions']} stage-2 versions): real "
                 f"pooled Sharpe {ds['real']:.2f} vs placebo median {ds['placebo_median']:.2f} (95th {ds['placebo_p95']:.2f}); "
                 f"single p {ds['p_single']:.3f}; family-wise p {ds['p_familywise']:.3f} (family max median {ds['family_max_median']:.2f}).")
    L += [f"- (d) deflated Sharpe ({ntr_all:,} trials): {dsr['dsr']:.3f} (needs >= 0.95; trial-adjusted bar "
          f"{dsr['sr0_ann']:.2f} vs Sharpe {dsr['sharpe_ann']:.2f}).",
          "- (e) random walk: the OCO engine and all 48 versions show no edge on synthetic random-walk minutes "
          "(tests/test_r8_t1_engine.py, tests/test_r8_t1_ideas.py; ../SYNTHETIC.md).", "", "## Pass bar", ""]
    L += [f"- {'PASS' if ok else 'fail'}: {k}" for k, ok in chk.items()]
    L += ["", "## How the user places it from Sydney",
          "Fully resting: after the 16:00 New York close (08:00 Sydney in summer, 06:00 in winter) check IBS; if < 0.25 "
          "place the OCO pair (buy limit + buy stop, one cancels other) with the limit's attached target at the prior "
          "close, all good for the next day session. Exit at 16:00 New York: by hand at 08:00 Sydney (Oct-Mar) or a "
          "timed / market-on-close order (Apr-Sep, 06:00 Sydney). Broker note: many brokers support OCO entry pairs "
          "for futures; otherwise a TradingView alert to a broker bridge."]
    (oc.OUTD / "RESULTS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    print(json.dumps({k: summ[k] for k in ("status", "pooled_sharpe", "nq_sharpe", "es_sharpe")}, default=float))
    return summ


if __name__ == "__main__":
    main()
