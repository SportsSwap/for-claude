"""R6-T1a stage-2 reports for each pick: periods x costs, years, dollars (MNQ, MES), hold time, touch variant, filter /
missed-trade reports, round-3 baselines on the same days, t-test, trade-order MC, deflated Sharpe, verdict.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1a/r6t1a_report.py
"""
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1a_data as rd  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402
import r6t1a_stage2 as s2  # noqa: E402

lc = rd.lc
r3 = ri.r3
R3_VOL = {"idea": "vol_filter", "side": 1, "sub": "-", "filt": "F2", "m": 1, "trend": 0, "kind": "ma5", "H": 15, "k": 6.0, "R": 0.0}
R3_IBS = {"idea": "ibs", "side": 1, "sub": "long", "theta": 0.2, "trend": 0, "kind": "ma5", "H": 15, "k": 6.0, "R": 0.0}
N_FAMILY = sum(len(ri.versions(i)) for i in ri.IDEAS)


def deflated_sharpe(sr_ann, n_days, n_trials, sd_ann, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014), as round 3."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sd_ann / math.sqrt(252); emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


def n_trials_total():
    t = pd.read_csv(rd.TRIALS, usecols=["bot"])
    return int((t.bot != rd.BOT).sum()) + N_FAMILY


def parse(idea, name):
    return next(p for p in ri.versions(idea) if ri.vname(p) == name)


def dated(tr, M):
    tr = tr.copy()
    if len(tr):
        tr["date_in"] = M.d.date.to_numpy()[tr.i_in.to_numpy()]; tr["date_out"] = M.d.date.to_numpy()[tr.i_out.to_numpy()]
    return tr


def r3_trades(M, p):
    b = r3.build(M.F, p); b["entry"] = b["entry"] & M.lab
    tr = r3.run_version(M.F, p, path={k: M.path[k] for k in ("po", "ph", "pl", "seg")}, built=b)
    tr = tr.rename(columns={"i_in": "i_sig"}); tr["i_in"] = tr["i_sig"]
    return tr


def per_rows(tr, M, label):
    rows = []
    for cn, cost in (("real", {"pts_cost": M.pts}), ("0.005%", {"pct_cost": 0.00005}), ("0.02%", {"pct_cost": 0.0002})):
        net = rd.net_pct(tr, **cost); daily = rd.book(tr, net, len(M.d)); ent = tr.i_in.to_numpy(np.int64)
        for p, msk in M.pmask.items():
            tm = msk[ent]
            rows.append({"market": label, "cost": cn, "period": p, "trades": int(tm.sum()),
                         "win": float((net[tm] > 0).mean()) if tm.any() else np.nan,
                         "avg_pct": float(net[tm].mean()) if tm.any() else np.nan, "sum_pct": float(net[tm].sum()),
                         "sharpe": lc.sharpe(daily[msk])})
    return rows


def pooled_sh(trn, tre, Mn, Me, cost_n=None, cost_e=None):
    uni = pd.DatetimeIndex(sorted(set(Mn.d.date[Mn.lab]) | set(Me.d.date[Me.lab])))
    s = np.zeros(len(uni))
    for tr, M in ((trn, Mn), (tre, Me)):
        dy = rd.book(tr, rd.net_pct(tr, pts_cost=M.pts), len(M.d))
        s[uni.get_indexer(M.d.date[M.lab])] += dy[M.lab] / 2
    return {nm: lc.sharpe(s[(uni >= a) & (uni < b)]) for nm, a, b in rd.PERIODS + [("all", "2012-12-01", "2026-01-01")]}


def money(tr, M):
    if not len(tr):
        return {}
    usd = rd.net_points(tr, M.pts) * M.usd
    rep = rd.dollar_report(usd, M.d.date.to_numpy()[tr.i_out.to_numpy()], tr.units.to_numpy())
    rep["years_span"] = 13.08
    rep["usd_per_year_span"] = rep["total"] / 13.08
    hold = (tr.i_out - tr.i_sig).to_numpy()
    rep["hold_mean"], rep["hold_median"], rep["hold_max"] = float(hold.mean()), float(np.median(hold)), int(hold.max())
    return rep


def year_table(trn, Mn, tre, Me):
    rows = {}
    for tr, M, lab in ((trn, Mn, "MNQ"), (tre, Me, "MES")):
        usd = pd.Series(rd.net_points(tr, M.pts) * M.usd).groupby(M.d.date.dt.year.to_numpy()[tr.i_out.to_numpy()]).sum()
        n = pd.Series(1, index=range(len(tr))).groupby(M.d.date.dt.year.to_numpy()[tr.i_in.to_numpy()]).sum()
        for y in range(2012, 2026):
            rows.setdefault(y, {"year": y})
            rows[y][f"{lab}_trades"] = int(n.get(y, 0)); rows[y][f"{lab}_usd"] = float(usd.get(y, 0.0))
    return pd.DataFrame(list(rows.values()))


def subset_stats(tr, M, keep, label):
    t = tr[keep] if len(tr) else tr
    net = rd.net_pct(t, pts_cost=M.pts)
    usd = rd.net_points(t, M.pts) * M.usd if len(t) else np.zeros(0)
    return {"group": label, "trades": int(len(t)), "win": float((net > 0).mean()) if len(t) else np.nan,
            "avg_pct": float(net.mean()) if len(t) else np.nan, "sum_pct": float(net.sum()), "usd_1_contract": float(usd.sum())}


def close_entry_version(p):
    """The same setup bought at the close with a 6 ATR stop and the pick's close exit (for missed-trade reports)."""
    return p


def extra_reports(idea, p, M):
    """Filter / missed-trade reports on NQ and ES (CLAUDE.md item 6)."""
    rows = []
    b = ri.build(M.F, p); setup = b["setup"] & M.lab
    if idea == "fear_curve":
        q = dict(p); trig = ri.setup_signal(M.F, {**p, "g": -1.0}) & M.lab
        contango = trig & ~setup
        tr_in, _ = s2.trades(M, p); tr_out, _ = s2.trades(M, p, setup=contango)
        rows += [subset_stats(tr_in, M, np.ones(len(tr_in), bool), f"{M.mk}: same trigger, curve >= g (taken)"),
                 subset_stats(tr_out, M, np.ones(len(tr_out), bool), f"{M.mk}: same trigger, curve < g (removed)")]
    elif idea == "vix_rsi" and p["sub"] == "2b":
        r0 = ri.setup_signal(M.F, {**p, "R": "R0"}) & M.lab
        tr_in, _ = s2.trades(M, p); tr_out, _ = s2.trades(M, p, setup=r0 & ~setup)
        rows += [subset_stats(tr_in, M, np.ones(len(tr_in), bool), f"{M.mk}: stretch + turn {p['R']} (taken)"),
                 subset_stats(tr_out, M, np.ones(len(tr_out), bool), f"{M.mk}: stretch without the turn (removed)")]
    elif idea == "vix_rsi":
        no_open = (gt := ri.gt)(M.F["vix_rsi1"], p["v"]) & (ri.lt(M.F["rsi2"], 30) if p["idx"] == "rsi30" else ri.lt(M.F["ibs"], 0.2)) \
            & r3.trend(M.F, p["trend"]) & M.lab
        tr_out, _ = s2.trades(M, p, setup=no_open & ~setup)
        tr_in, _ = s2.trades(M, p)
        rows += [subset_stats(tr_in, M, np.ones(len(tr_in), bool), f"{M.mk}: VIX opened up today (taken)"),
                 subset_stats(tr_out, M, np.ones(len(tr_out), bool), f"{M.mk}: VIX did not open up (removed)")]
    elif idea == "stretch_limit":
        for E in ("E1", "E2"):
            q = {**p, "E": E, "f": 0.5}
            q = {k: q[k] for k in ("idea", "E", "s", "f", "exit", "k")}
            tq, oq = s2.trades(M, q)
            rows.append(subset_stats(tq, M, np.ones(len(tq), bool), f"{M.mk}: {E} f=0.5 same s/exit/stop (fill rate {oq.filled.mean():.2f})"))
            if E == "E1":
                unf = np.zeros(M.F["n"], bool); unf[oq.i_sig[~oq.filled].to_numpy()] = True
                e0 = {k: v for k, v in q.items() if k != "f"}; e0["E"] = "E0"
                tu, _ = s2.trades(M, e0, setup=unf & setup)
                rows.append(subset_stats(tu, M, np.ones(len(tu), bool), f"{M.mk}: E1 setups the limit MISSED, bought at the close"))
        tr0, _ = s2.trades(M, p)
        rows.append(subset_stats(tr0, M, np.ones(len(tr0), bool), f"{M.mk}: the pick (E0, close entry)"))
    elif idea == "smash_day":
        tr, od = s2.trades(M, p)
        unf = np.zeros(M.F["n"], bool); unf[od.i_sig[~od.filled].to_numpy()] = True
        q = {"idea": "stretch_limit", "E": "E0", "s": -1.0, "exit": "ma5", "k": 6.0}   # close entry, ma5 exit, 6 ATR
        tu, _ = s2.trades(M, q, setup=unf & setup)
        tf = np.zeros(M.F["n"], bool); tf[od.i_sig[od.filled].to_numpy()] = True
        tc, _ = s2.trades(M, q, setup=tf & setup)
        rows += [subset_stats(tr, M, np.ones(len(tr), bool), f"{M.mk}: the pick (buy stop filled, fill rate {od.filled.mean():.2f})"),
                 subset_stats(tc, M, np.ones(len(tc), bool), f"{M.mk}: the same filled setups bought at the close (ma5 exit)"),
                 subset_stats(tu, M, np.ones(len(tu), bool), f"{M.mk}: setups the buy stop MISSED, bought at the close (ma5 exit)")]
    return rows


def baseline_rows(pk_n, pk_e, Mn, Me, pooled):
    out = []
    for nm, bp in (("round-3 Dip buy + VIX stretch pick", R3_VOL), ("plain IBS < 0.2 (round-3 pick)", R3_IBS)):
        bn, be = r3_trades(Mn, bp), r3_trades(Me, bp)
        sh = pooled_sh(bn, be, Mn, Me)
        mn = money(bn, Mn)
        out.append({"rule": nm, "NQ_all_sh": per_sh(bn, Mn), "pool_p1": sh["p1"], "pool_p2": sh["p2"], "pool_p3": sh["p3"],
                    "MNQ_usd_year": mn["usd_per_year_span"], "MNQ_max_drop": mn["max_drop"], "NQ_trades": len(bn),
                    "pick_entries_also_baseline_entries": float(np.isin(pk_n.i_sig, bn.i_sig).mean()) if len(pk_n) else np.nan})
        keep = ~np.isin(pk_n.i_sig, bn.i_sig)
        out[-1]["pick_on_NOT_baseline_days_NQ"] = subset_stats(pk_n, Mn, keep, "")["sum_pct"]
        out[-1]["pick_on_NOT_baseline_days_n"] = int(keep.sum())
    c = Mn.d.close.to_numpy(); r = np.r_[0, np.diff(c) / c[:-1] * 100]
    out.append({"rule": "holding the Nasdaq-100 (MNQ) all the time", "NQ_all_sh": lc.sharpe(r[Mn.lab]),
                "pool_p1": lc.sharpe(r[Mn.pmask["p1"]]), "pool_p2": lc.sharpe(r[Mn.pmask["p2"]]), "pool_p3": lc.sharpe(r[Mn.pmask["p3"]])})
    return out


def per_sh(tr, M):
    return lc.sharpe(rd.book(tr, rd.net_pct(tr, pts_cost=M.pts), len(M.d))[M.lab])


def report_unit(row, M, ntot, sd_p1, shift):
    idea, unit, name = row.idea, row.unit, row.pick
    p = parse(idea, name); pooled = idea in ri.POOLED
    Mn, Me = M["NQ"], M["ES"]
    trn, odn = s2.trades(Mn, p); tre, ode = s2.trades(Me, p)
    trn, tre = dated(trn, Mn), dated(tre, Me)
    trn.to_csv(rd.OUT / idea / f"pick{'_' + unit if unit != '-' else ''}_trades_NQ.csv", index=False)
    tre.to_csv(rd.OUT / idea / f"pick{'_' + unit if unit != '-' else ''}_trades_ES.csv", index=False)
    per = pd.DataFrame(per_rows(trn, Mn, "NQ") + per_rows(tre, Me, "ES"))
    psh = pooled_sh(trn, tre, Mn, Me)
    ttn, _ = s2.trades(Mn, p, touch=True)
    touch = per_rows(ttn, Mn, "NQ touch fills")
    touch_sh = {r["period"]: r["sharpe"] for r in touch if r["cost"] == "real"}
    mon = {"MNQ": money(trn, Mn), "MES": money(tre, Me)}
    yrs = year_table(trn, Mn, tre, Me)
    R = np.r_[rd.net_points(trn, Mn.pts) / trn.atr.to_numpy(), rd.net_points(tre, Me.pts) / tre.atr.to_numpy() if pooled else np.zeros(0)]
    tt = lc.ttest_R(R, ntot); mc = lc.trade_order_mc(R, n=10000, seed=7)
    key = "pool" if pooled else "NQ"
    p1 = psh["p1"] if pooled else per[(per.market == "NQ") & (per.cost == "real") & (per.period == "p1")].sharpe.iloc[0]
    dn = rd.book(trn, rd.net_pct(trn, pts_cost=Mn.pts), len(Mn.d))[Mn.pmask["p1"]]
    dsr, sr0 = deflated_sharpe(float(p1), int(Mn.pmask["p1"].sum()), ntot, sd_p1, float(stats.skew(dn)),
                               float(stats.kurtosis(dn, fisher=False)))
    extra = pd.DataFrame(extra_reports(idea, p, Mn) + extra_reports(idea, p, Me))
    base = pd.DataFrame(baseline_rows(trn, tre, Mn, Me, pooled))
    buys = {"NQ_buys": len(trn), "NQ_sells": 0}
    # verdict
    g = lambda mk, c, pr: per[(per.market == mk) & (per.cost == c) & (per.period == pr)].iloc[0]
    sh = {pr: (psh[pr] if pooled else g("NQ", "real", pr).sharpe) for pr in ("p1", "p2", "p3")}
    s_mn = {pr: g("NQ", "real", pr).sum_pct + (g("ES", "real", pr).sum_pct if pooled else 0) for pr in ("p2", "p3")}
    ntr = {pr: g("NQ", "real", pr).trades + (g("ES", "real", pr).trades if pooled else 0) for pr in ("p1", "p2", "p3")}
    stress = g("NQ", "0.02%", "all").sum_pct + (g("ES", "0.02%", "all").sum_pct if pooled else 0)
    checks = {"Sharpe >= 0.5 in p2": sh["p2"] >= 0.5, "Sharpe >= 0.5 in p3": sh["p3"] >= 0.5,
              "profitable p2 and p3 at real cost": min(s_mn.values()) > 0, "30 trades per period": min(ntr.values()) >= 30,
              "profitable at 0.02%": stress > 0, "day-shift family-wise p <= 0.05": shift["p_familywise_all_774"] <= 0.05,
              "Bonferroni t-test p <= 0.05": tt["p_bonf"] <= 0.05, "deflated Sharpe >= 0.95": dsr >= 0.95}
    failed = [k for k, v in checks.items() if not v]
    luck = {"day-shift family-wise p <= 0.05", "Bonferroni t-test p <= 0.05", "deflated Sharpe >= 0.95"}
    if not failed:
        status = "PASSED (confirmation markets next)"
    elif set(failed) <= luck:
        status = "PASSED all but luck test"
    else:
        status = "NEAR-MISS - failed " + "; ".join(k for k in failed if k not in luck)
    summ = {"idea": idea, "unit": unit, "pick": name, "status": status, "failed": failed, "sharpe": sh, "trades": ntr,
            "pool_sharpe": psh, "touch_NQ_sharpe": touch_sh, "stress_sum_pct": stress, "ttest": tt, "mc": mc, "dsr": dsr,
            "dsr_sr0": sr0, "n_trials": ntot, "dayshift": shift, "money": mon, **buys}
    tag = f"_{unit}" if unit != "-" else ""
    json.dump(summ, open(rd.OUT / idea / f"pick{tag}_summary.json", "w"), indent=1, default=float)
    L = [f"# {idea}{' ' + unit if unit != '-' else ''}: stage-2 report of the p1 pick", "",
         f"Generated {dt.date.today()} by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). "
         f"Pick (robust p1 score, {'pooled NQ+ES' if pooled else 'NQ'}): `{name}`.", "",
         f"**Status: {status}.**", "",
         "## Periods x costs (% of price per position; Sharpe of daily pnl)", "", rd.md(per), "",
         f"Pooled NQ+ES real-cost Sharpe: p1 {psh['p1']:.2f}, p2 {psh['p2']:.2f}, p3 {psh['p3']:.2f}, all {psh['all']:.2f}.", "",
         f"Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: " +
         ", ".join(f"{k} {v:.2f}" for k, v in touch_sh.items()), "",
         "## Dollars per 1 contract (real cost)", ""]
    for lab, m in mon.items():
        if m:
            L.append(f"- 1 {lab}: ${m['usd_per_year_span']:,.0f} a year (total ${m['total']:,.0f}, {m['trades']} trades, win {m['win']:.0%}), "
                     f"worst month ${m['worst_month']:,.0f}, worst drop ${m['max_drop']:,.0f}, longest losing streak "
                     f"{m['longest_losing_streak']}, without the best 1% of trades ${m['without_top1pct']:,.0f}; hold "
                     f"{m['hold_mean']:.1f} days on average (median {m['hold_median']:.0f}, longest {m['hold_max']}). All trades are buys.")
    L += ["", "## Per year ($, 1 contract)", "", rd.md(yrs, 0), "",
          "## Filter / missed-trade report (CLAUDE.md item 6)", "", rd.md(extra, 3), "",
          "## Compared with the user's dip rules on the same days (to Dec 2025)", "", rd.md(base, 2), "",
          "## Luck", "",
          f"- t-test on R per trade: n {tt['n']}, t {tt['t']:.2f}, p {tt['p']:.2g}, Bonferroni x{ntot:,} p {tt['p_bonf']:.3f}.",
          f"- Trade-order Monte Carlo (10,000): worst drop in R median {mc['dd_median']:.1f}, 95% {mc['dd_p95']:.1f}, real {mc['dd_real']:.1f}.",
          f"- Deflated Sharpe probability {dsr:.2f} (needs 0.95; benchmark Sharpe {sr0:.2f} for {ntot:,} trials).",
          f"- Day-shift placebo: real daily-bar Sharpe {shift['real_daily_bar_sharpe']:.2f}, placebo median {shift['placebo_median']:.2f}, "
          f"single p {shift['p_single']:.3f}, family-wise over all 774 versions p {shift['p_familywise_all_774']:.3f}.", "",
          "## Checks", ""] + [f"- {k}: {'yes' if v else 'NO'}" for k, v in checks.items()] + [""]
    (rd.OUT / idea / f"STAGE2{tag}.md").write_text("\n".join(L))
    return summ


def main():
    M = s2.markets()
    scr = pd.read_csv(rd.OUT / "stage2_screen.csv")
    shift = pd.read_csv(rd.OUT / "dayshift_test.csv")
    ntot = n_trials_total()
    out = []
    for row in scr.itertuples():
        res = pd.read_csv(rd.OUT / row.idea / "stage2_versions.csv")
        key = "pool" if row.idea in ri.POOLED else "NQ"
        sd_p1 = float(res[f"{key}_p1_sh"].std())
        sh = shift[(shift.idea == row.idea) & (shift.unit == row.unit)].iloc[0].to_dict()
        s = report_unit(row, M, ntot, sd_p1, sh)
        out.append(s)
        print(row.idea, row.unit, s["status"], {k: round(v, 2) for k, v in s["sharpe"].items()},
              round(s["money"]["MNQ"].get("usd_per_year_span", 0)), "t-bonf", round(s["ttest"]["p_bonf"], 3),
              "dsr", round(s["dsr"], 2), "shift", round(sh["p_familywise_all_774"], 3), flush=True)
    json.dump(out, open(rd.OUT / "picks_summary.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
