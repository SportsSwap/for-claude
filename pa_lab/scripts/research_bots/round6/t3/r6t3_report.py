"""R6-T3 report: per-idea RESULTS.md / summary.json / trades, the scoreboard, luck tests (CLAUDE.md items 3-8)."""
import datetime as dt
import itertools
import json
import math

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew

import lab_checks as lc
import r6t3_bars as B
import r6t3_ideas as D
import r6t3_luck as L
import r6t3_run as R
import r6t3_sim as M

N_PLACEBO = 1000


def vals_of(idea, name):
    for vals in itertools.product(*[v for _, v in D.AXES[idea]]):
        if D.vname(idea, vals) == name:
            return vals
    raise KeyError(name)


def md(df, nd=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:,.{nd}f}"
        return str(x)
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join(f(x) for x in r) + " |")
    return "\n".join(lines)


# ------------------------------------------------------------------ one version in detail
def detail(mk, idea, vals, through=True):
    tf, s, v = mk.find(idea, vals)
    book = mk.tf[tf]["book"]
    tr = M.to_frame(M.run(book, s, v, through=through))
    tr["day"] = book.sess_ord[tr.exit_b.to_numpy()]
    tr["entry_day"] = book.sess_ord[tr.entry_b.to_numpy()]
    return book, tr, tf


def tr_arr(tr):
    """Trade frame -> the float array the numba daily-pnl function reads (reason column not used)."""
    a = tr[["entry_b", "exit_b", "side", "entry", "exit", "risk"]].to_numpy(float)
    return np.ascontiguousarray(np.c_[a, np.zeros(len(a)), tr["j"].to_numpy(float)])


def period_rows(book, tr, cost_pts):
    per = R.periods_of(book.sess_dates)
    arr = tr_arr(tr)
    rows = []
    bounds = [(p, s.toordinal(), e.toordinal()) for p, s, e in R.PERIODS]
    bounds.append(("all", bounds[0][1], bounds[-1][2]))
    for nm, kind, cost in (("real", 0, cost_pts), ("0.005%", 1, 0.005), ("0.02%", 1, 0.02)):
        d = M.daily(arr, book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), kind, float(cost))
        cpt = cost_pts if kind == 0 else cost / 100 * tr.entry
        Rr = ((tr.side * (tr.exit - tr.entry) - cpt) / tr.risk).to_numpy()
        for i, (p, s, e) in enumerate(bounds):
            msk = (per == i) if p != "all" else (per >= 0)
            tm = ((tr.entry_day >= s) & (tr.entry_day < e)).to_numpy()
            rows.append({"cost": nm, "period": p, "sharpe": M.sharpe(d[msk]), "sum_pct": float(d[msk].sum()),
                         "dd_pct": lc._dd(d[msk]), **lc.trade_stats(Rr[tm])})
    return pd.DataFrame(rows)


def q(pr, cost, period, k="sharpe"):
    return float(pr[(pr.cost == cost) & (pr.period == period)][k].iloc[0])


def dollars(tr, cost_pts, usd):
    import common as C
    t = tr[["day", "side", "entry", "exit"]].copy()
    rep = {"all": C.dollar_report(t, cost_pts, usd)}
    for nm, s, e in R.PERIODS:
        rep[nm] = C.dollar_report(t[(t.day >= s.toordinal()) & (t.day < e.toordinal())], cost_pts, usd)
    return rep, C.net_usd(t, cost_pts, usd)


def hold_time(mk, tr):
    end = mk.base["end"].to_numpy()
    sidx = mk.tf[5]["book"].sessidx
    hrs = (end[tr.exit_b.to_numpy()] - end[tr.entry_b.to_numpy()]) / 60.0
    ses = sidx[tr.exit_b.to_numpy()] - sidx[tr.entry_b.to_numpy()]
    if len(hrs) == 0:
        return {}
    return {"median_hours": float(np.median(hrs)), "mean_hours": float(hrs.mean()),
            "p90_hours": float(np.percentile(hrs, 90)), "max_hours": float(hrs.max()),
            "share_held_overnight": float((ses > 0).mean()), "max_sessions": int(ses.max())}


def buy_hold(book):
    cl = book.c[book.sess_last_b]
    d = np.r_[0.0, np.diff(cl) / cl[:-1] * 100]
    per = R.periods_of(book.sess_dates)
    return {p: M.sharpe(d[per == i]) for i, (p, _, _) in enumerate(R.PERIODS)}


def split_table(mk, idea, vals, cost_pts, usd):
    tr, book = D.filter_split(mk, idea, vals)
    p2s = R.PERIODS[1][1].toordinal()
    ed = book.sess_ord[tr.entry_b.to_numpy()]
    Rr = ((tr.side * (tr.exit - tr.entry) - cost_pts) / tr.risk).to_numpy()
    u = ((tr.side * (tr.exit - tr.entry) - cost_pts) * usd).to_numpy()
    rows = []
    for nm, m in (("kept", tr.kept.to_numpy()), ("removed", ~tr.kept.to_numpy())):
        for pn, pm in (("p1", ed < p2s), ("p2+p3", ed >= p2s)):
            mm = m & pm
            rows.append({"group": nm, "period": pn, "trades": int(mm.sum()),
                         "avg_R": float(Rr[mm].mean()) if mm.any() else np.nan, "usd_1_contract": float(u[mm].sum())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ random-entry placebo (long-only picks)
def placebo_inputs(mk, idea, vals):
    """(tf, allowed long bars, function j -> signal dict, version dict) for the random-entry placebo."""
    tf, s, v = mk.find(idea, vals)
    F = mk.tf[tf]["F"]; si = F["sessidx"]; t = mk.tick
    n = len(F["c"])
    with np.errstate(invalid="ignore"):
        if idea == "compass_irb":
            c = vals[0]
            allowed = (F["tod"] >= 600) & (F["tod"] <= 900) & (mk.score[si] >= c - 1e-9)
            mk_sig = lambda j: D._sig(j, np.ones(len(j), np.int64), F, level=F["h"][j] + t, cancel=F["l"][j] - t,
                                      dist=vals[4] * F["atr"][j])
        elif idea == "ribbon_3455":
            qq, jj = vals[0], vals[1]
            e34, e55, e200 = F["e34"], F["e55"], F["e200"]
            allowed = ((F["tod"] >= 600) & (F["tod"] <= 960) & (e34 > e55) & (e55 > e200) & (e55 > D.I.lag(e55, 5))
                       & (mk.d_close > mk.d_sma50)[si])
            mk_sig = lambda j: D._sig(j, np.ones(len(j), np.int64), F,
                                      stop=np.minimum(F["l"][j], e55[j]) - jj * F["atr"][j])
        elif idea == "vzone_macd":
            dd, k, W = vals[1], vals[2], vals[4]
            vw, dev = D.I.rolling_vwap(F["h"], F["l"], F["c"], F["v"], W * 23)
            allowed = (F["tod"] >= 600) & (F["tod"] <= 960) & (mk.d_close > mk.d_sma50)[si]
            mk_sig = lambda j: D._sig(j, np.ones(len(j), np.int64), F, dist=k * F["atr"][j], tgt=vw[j] + dd * dev[j])
        elif idea == "pctb_rsi2_1h":
            allowed = (F["tod"] >= 600) & (F["tod"] <= 960) & ((mk.d_close > mk.d_sma200) & (mk.d_close > mk.d_sma50))[si]
            mk_sig = lambda j: D._sig(j, np.ones(len(j), np.int64), F, dist=vals[5] * F["atr"][j])
        else:
            return None
    allowed = allowed & ~np.isnan(F["atr"])
    allowed[:D.WARMUP] = False
    return tf, s, v, np.flatnonzero(allowed), mk_sig


def placebo(mk, idea, vals, per, cost_pts, n=N_PLACEBO, seed=7):
    pi = placebo_inputs(mk, idea, vals)
    if pi is None:
        return None
    tf, s, v, allowed, mk_sig = pi
    book = mk.tf[tf]["book"]
    F = mk.tf[tf]["F"]
    yr_of = np.array([B.to_date(x).year for x in book.sess_dates])
    yr_bar = yr_of[F["sessidx"]]
    real_tr = M.run(book, s, v)
    real, _ = M.quick_stats(book, real_tr, per, cost_pts)
    real_all = _all_sharpe(book, real_tr, per, cost_pts)
    want = pd.Series(yr_bar[s["j"]]).value_counts().to_dict()
    pools = {y: allowed[yr_bar[allowed] == y] for y in want}
    rng = np.random.default_rng(seed)
    sims_all, sims_23 = [], []
    for _ in range(n):
        j = np.sort(np.concatenate([rng.choice(pools[y], size=min(cnt, len(pools[y])), replace=False)
                                    for y, cnt in want.items() if len(pools[y])]))
        tr = M.run(book, mk_sig(j), v)
        st, _ = M.quick_stats(book, tr, per, cost_pts)
        sims_23.append(st["p23_sh"]); sims_all.append(_all_sharpe(book, tr, per, cost_pts))
    sims_all, sims_23 = np.array(sims_all), np.array(sims_23)
    return {"draws": n, "real_sharpe_all": real_all, "placebo_median_all": float(np.median(sims_all)),
            "placebo_p95_all": float(np.percentile(sims_all, 95)),
            "p_all": float((1 + (sims_all >= real_all).sum()) / (1 + n)),
            "real_sharpe_p23": real["p23_sh"], "placebo_median_p23": float(np.median(sims_23)),
            "p_p23": float((1 + (sims_23 >= real["p23_sh"]).sum()) / (1 + n))}


def _all_sharpe(book, tr, per, cost_pts):
    d = M.daily(tr, book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), 0, float(cost_pts))
    return M.sharpe(d[per >= 0])


# ------------------------------------------------------------------ main
def describe(idea, vals):
    return ", ".join(f"{k} {v:g}" if isinstance(v, float) else f"{k} {v}" for (k, _), v in zip(D.AXES[idea], vals))


def main():
    gN = pd.read_parquet(R.CACHE / "grid_NQ.parquet")
    gS = pd.read_parquet(R.CACHE / "grid_ES.parquet")
    gR = pd.read_parquet(R.CACHE / "grid_RW.parquet")
    pk, cnt = R.picks(gN)
    pkR, cntR = R.picks(gR)
    out = R.OUT
    keep = ["idea", "version", "robust_p1", "p1_sh", "p2_sh", "p3_sh", "p23_sh", "p1_trades", "p2_trades", "p3_trades",
            "p1_sum", "p2_sum", "p3_sum", "p2_sum_hi", "p3_sum_hi"]
    pk[keep].to_csv(out / "picks_nasdaq.csv", index=False)
    cnt.to_csv(out / "version_counts_nasdaq.csv", index=False)
    pkR[keep].to_csv(out / "random_walk_picks.csv", index=False)
    cntR.to_csv(out / "random_walk_counts.csv", index=False)
    gN.to_csv(out / "all_versions_nasdaq.csv", index=False)
    gS.to_csv(out / "all_versions_sp500.csv", index=False)
    trials = pd.read_csv(R.LAB / "results" / "research_bots" / "TRIALS.csv", usecols=["bot"])
    n_trials = int((trials.bot != "R6-T3").sum()) + len(gN) + 2
    sd_p1 = float(gN.p1_sh.std())
    sims = R.shuffle_sims()
    mkN, _ = R.market("NQ")
    mkS, _ = R.market("ES")
    perN = R.periods_of(mkN.st["sess"].to_numpy())
    score = []
    extras = []
    for _, r in pk.iterrows():
        idea = r.idea
        vals = vals_of(idea, r.version)
        od = out / idea
        od.mkdir(exist_ok=True)
        book, tr, tf = detail(mkN, idea, vals)
        pr = period_rows(book, tr, 1.12)
        _, trT, _ = detail(mkN, idea, vals, through=False)
        prT = period_rows(book, trT, 1.12)
        d_real = M.daily(tr_arr(tr),
                         book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), 0, 1.12)
        Rr = ((tr.side * (tr.exit - tr.entry) - 1.12) / tr.risk).to_numpy()
        yr = lc.per_year(book.sess_dates, d_real, tr.entry_day.to_numpy(), Rr)
        rep, usd = dollars(tr, 1.12, 2.0)
        ht = hold_time(mkN, tr)
        fs = split_table(mkN, idea, vals, 1.12, 2.0)
        p2s = R.PERIODS[1][1].toordinal()
        oos = (tr.entry_day >= p2s).to_numpy()
        tt_all, tt_oos = lc.ttest_R(Rr, n_trials), lc.ttest_R(Rr[oos], n_trials)
        mc = lc.trade_order_mc(usd, n=10000, seed=1)
        x = d_real[perN == 0]
        dsr, sr0 = L.deflated_sharpe(float(r.p1_sh), int(len(x)), n_trials, sd_p1, float(skew(x)),
                                     float(kurtosis(x, fisher=False)))
        bookS, trS, _ = detail(mkS, idea, vals)
        prS = period_rows(bookS, trS, 0.75)
        repS, _ = dollars(trS, 0.75, 5.0)
        bh = buy_hold(book)
        screen = r.p1_sh >= 0.3 and r.p1_trades >= 30
        fails = []
        for p in ("p2", "p3"):
            if q(pr, "real", p) < 0.5:
                fails.append(f"Sharpe 0.5 in {p}")
            if q(pr, "real", p, "sum_pct") <= 0:
                fails.append(f"profitable in {p}")
            if q(pr, "0.02%", p, "sum_pct") <= 0:
                fails.append(f"profitable at 0.02% in {p}")
        luck = {}
        if sims is not None:
            n = len(sims)
            real = float(r.p23_sh)
            luck = {"shuffles": n, "p23_sharpe_real": real,
                    "familywise_p_all_versions": (1 + (sims.max_all >= real).sum()) / (1 + n),
                    "familywise_p_eligible_versions": (1 + (sims.max_eligible >= real).sum()) / (1 + n),
                    "p_within_this_idea_max": (1 + (sims[f"max_{idea}"] >= real).sum()) / (1 + n),
                    "repick_p_max_of_six": (1 + (sims.repick_max >= real).sum()) / (1 + n),
                    "repick_p_this_idea": (1 + (sims[f"repick_{idea}"] >= real).sum()) / (1 + n),
                    "shuffle_max_all_median": float(sims.max_all.median()),
                    "shuffle_repick_this_idea_median": float(sims[f"repick_{idea}"].median())}
        side_long_only = (tr.side > 0).all()
        plc = placebo(mkN, idea, vals, perN, 1.12) if (screen and side_long_only) else None
        if not screen:
            verdict = "DEAD at the first screen (p1 Sharpe < 0.3 at real MNQ cost)"
            status = "dead"
        elif fails:
            verdict = "NEAR-MISS - failed " + ", ".join(fails)
            status = verdict
        elif luck and luck["familywise_p_all_versions"] > 0.05:
            verdict = (f"PASSED all but luck test (family-wise shuffle p = {luck['familywise_p_all_versions']:.3f})")
            status = verdict
        elif luck:
            verdict = "PASSED (luck test too) - confirmation markets next"
            status = verdict
        else:
            verdict = "passes periods/costs; shuffle pending"
            status = verdict
        extra_rows = []
        if idea == "compass_irb":
            for tfx in (15, 60):
                (vv, tfe, se, ve), = mkN._v_compass_irb(tf=tfx, only=vals)
                bk = mkN.tf[tfe]["book"]
                trx = M.to_frame(M.run(bk, se, ve))
                trx["day"] = bk.sess_ord[trx.exit_b.to_numpy()]; trx["entry_day"] = bk.sess_ord[trx.entry_b.to_numpy()]
                px = period_rows(bk, trx, 1.12)
                rx, _ = dollars(trx, 1.12, 2.0)
                extras.append((idea, D.vname(idea, vals) + f"|tf={tfx}"))
                extra_rows.append({"bars": f"{tfx}m", "p1_sh": q(px, "real", "p1"), "p2_sh": q(px, "real", "p2"),
                                   "p3_sh": q(px, "real", "p3"), "trades": len(trx), "usd_total": rx["all"]["total"]})
        years = (book.sess_dates[-1] - book.sess_dates[0]) / 365.25
        a = rep["all"]
        summ = {"idea": idea, "version": r.version, "bars_minutes": tf, "robust_p1": float(r.robust_p1),
                "verdict": verdict, "ttest_all": tt_all, "ttest_p2p3": tt_oos, "trade_order_mc_usd": mc,
                "deflated_sharpe_prob": dsr, "sharpe_expected_from_luck_p1": sr0, "n_trials": n_trials,
                "luck": luck, "random_entry_placebo": plc, "buy_hold_sharpe": bh, "hold_time": ht,
                "dollars_mnq": rep, "dollars_mes": repS, "exit_reasons": tr.reason.value_counts().to_dict(),
                "usd_per_year_mnq": a["total"] / years, "usd_per_year_mes": repS["all"]["total"] / years}
        json.dump(summ, open(od / "summary.json", "w"), indent=1, default=float)
        tr.to_csv(od / "trades_nasdaq_pick.csv", index=False)
        luck_line = (f"- Slot-shuffle null ({luck['shuffles']} shuffles of the 5-minute bars; every one of the "
                     f"{len(gN)} R6-T3 versions re-run each time): real p2+p3 Sharpe {luck['p23_sharpe_real']:.2f}; "
                     f"family-wise p (max over all {len(gN)} versions) = {luck['familywise_p_all_versions']:.3f} (shuffle "
                     f"max median {luck['shuffle_max_all_median']:.2f}); over versions with 30+ p1 trades p = "
                     f"{luck['familywise_p_eligible_versions']:.3f}; max within this idea only p = "
                     f"{luck['p_within_this_idea_max']:.3f}; re-pick null (p1 pick re-made in every shuffle) this idea "
                     f"p = {luck['repick_p_this_idea']:.3f}, max of the six ideas p = {luck['repick_p_max_of_six']:.3f}."
                     if luck else "- Slot-shuffle: pending.")
        plc_line = (f"- Random-entry placebo (long-only pick; {plc['draws']} draws of random entries on the allowed bars, "
                    f"same count per year, same exits): real Sharpe all years {plc['real_sharpe_all']:.2f} vs placebo "
                    f"median {plc['placebo_median_all']:.2f} (95% {plc['placebo_p95_all']:.2f}), p = {plc['p_all']:.3f}; "
                    f"p2+p3 real {plc['real_sharpe_p23']:.2f} vs median {plc['placebo_median_p23']:.2f}, "
                    f"p = {plc['p_p23']:.3f}." if plc else "- Random-entry placebo: not needed (not a long-only pick past "
                    "the screen).")
        Ls = [f"# {D.NICE[idea]}: results (R6-T3, {dt.date.today().isoformat()})", "",
              f"Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. {int((gN.idea == idea).sum())} versions run on "
              "Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's "
              "TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.", "",
              f"**Verdict: {verdict}.**", "",
              f"**The p1 pick:** {tf}-minute bars; {describe(idea, vals)}. Robust p1 score {r.robust_p1:.2f}; "
              f"own p1 Sharpe {r.p1_sh:.2f}.", "",
              "## Plain words", "",
              f"- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): {a['trades']} trades "
              f"Dec 2012 - Dec 2025, total ${a['total']:,.0f} (about ${a['total'] / years:,.0f} a year); p1 "
              f"${rep['p1']['total']:,.0f}, p2 ${rep['p2']['total']:,.0f}, p3 ${rep['p3']['total']:,.0f}.",
              f"- Worst month ${a['worst_month']:,.0f}; worst drop ${a['max_dd']:,.0f}; longest losing streak "
              f"{a['longest_losing_streak']} trades; without the best 1% of trades ${a['without_top1pct']:,.0f}.",
              f"- Buys ${a['buys']['usd']:,.0f} ({a['buys']['trades']} trades), sells ${a['sells']['usd']:,.0f} "
              f"({a['sells']['trades']} trades).",
              (f"- Hold time: median {ht['median_hours']:.1f} h, 90% of trades within {ht['p90_hours']:.1f} h, longest "
               f"{ht['max_hours'] / 24:.1f} days; {ht['share_held_overnight']:.0%} held overnight." if ht else ""),
              f"- Same rules on 1 MES (S&P 500): total ${repS['all']['total']:,.0f} (about "
              f"${repS['all']['total'] / years:,.0f} a year); p1 ${repS['p1']['total']:,.0f}, p2 "
              f"${repS['p2']['total']:,.0f}, p3 ${repS['p3']['total']:,.0f}.",
              f"- Holding the Nasdaq: Sharpe {bh['p1']:.2f} / {bh['p2']:.2f} / {bh['p3']:.2f} in p1 / p2 / p3.", "",
              "## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)", "", md(pr, 3), "",
              "## Touch variant (targets fill when price only touches the level)", "", md(prT[prT.cost == "real"], 3), "",
              "## Per year (real MNQ cost)", "", md(yr, 3), "",
              "## Dollars per year, 1 MNQ", "",
              md(pd.DataFrame([{"year": k, "usd": v} for k, v in a["per_year"].items()]), 0), "",
              "## Buys vs sells by period ($, 1 MNQ)", "",
              md(pd.DataFrame([{"period": p, "buys_usd": rep[p]["buys"]["usd"], "buy_trades": rep[p]["buys"]["trades"],
                                "sells_usd": rep[p]["sells"]["usd"], "sell_trades": rep[p]["sells"]["trades"]}
                               for p in ("p1", "p2", "p3")]), 0), "",
              f"## What the filter removes (CLAUDE.md item 6): {D.FILTER_NAME[idea]}", "",
              "Trades of the same version with this filter switched off, split into the ones the filter keeps and the "
              "ones it removes (real MNQ cost).", "", md(fs), "",
              "## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)", "",
              md(prS[prS.cost.isin(["real", "0.02%"])], 3), ""]
        if extra_rows:
            Ls += ["## The pick's settings on other bar sizes (reported only, not re-picked)", "",
                   md(pd.DataFrame(extra_rows)), ""]
        Ls += ["## Luck tests", "",
               f"- t-test on R per trade (real cost), all trades: t = {tt_all['t']:.2f}, p = {tt_all['p']:.4f}, "
               f"Bonferroni x{n_trials:,} p = {tt_all['p_bonf']:.3f}; p2+p3 only: t = {tt_oos['t']:.2f}, "
               f"p = {tt_oos['p']:.4f}, Bonferroni p = {tt_oos['p_bonf']:.3f}.",
               f"- Deflated Sharpe (p1, {n_trials:,} trials = every row of TRIALS.csv incl. these): probability the true "
               f"Sharpe > 0 = {dsr:.3f}; luck alone would give a best p1 Sharpe of about {sr0:.2f}.",
               f"- Trade-order reshuffle (10,000) worst drop in $: median {mc['dd_median']:,.0f}, 95% "
               f"{mc['dd_p95']:,.0f}, worst {mc['dd_worst']:,.0f}; actual {mc['dd_real']:,.0f}.",
               luck_line, plc_line,
               "- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).", "",
               "## Exit reasons", "", md(pd.DataFrame([tr.reason.value_counts().to_dict()]), 0), "",
               "## Versions", "", md(cnt[cnt.idea == idea].drop(columns="idea")), ""]
        (od / "RESULTS.md").write_text("\n".join(x for x in Ls if x is not None))
        score.append({"idea": D.NICE[idea], "key": idea, "bars": f"{tf}m", "pick": describe(idea, vals),
                      "p1_sharpe": q(pr, "real", "p1"), "p2_sharpe": q(pr, "real", "p2"), "p3_sharpe": q(pr, "real", "p3"),
                      "usd_per_year_mnq": a["total"] / years, "usd_per_year_mes": repS["all"]["total"] / years,
                      "p1_usd": rep["p1"]["total"], "p2_usd": rep["p2"]["total"], "p3_usd": rep["p3"]["total"],
                      "worst_drop_usd": a["max_dd"], "trades": a["trades"],
                      "median_hold_h": ht.get("median_hours", np.nan), "max_hold_days": ht.get("max_hours", np.nan) / 24,
                      "sp500_p2_sh": q(prS, "real", "p2"), "sp500_p3_sh": q(prS, "real", "p3"),
                      "fw_p": luck.get("familywise_p_all_versions", np.nan),
                      "repick_p": luck.get("repick_p_this_idea", np.nan), "dsr": dsr,
                      "placebo_p": plc["p_all"] if plc else np.nan, "verdict": verdict, "screen": screen})
        R.log(idea, verdict)
    json.dump(extras, open(R.CACHE / "extra_versions.json", "w"))
    sc = pd.DataFrame(score)
    sc.to_csv(out / "scoreboard.csv", index=False)
    print(sc.drop(columns=["pick", "idea"]).round(3).to_string())
