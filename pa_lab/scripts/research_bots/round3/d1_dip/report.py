"""R3-D1 stage 2 reports for each idea's p1 pick: periods, years, dollars, filters, t-test, trade-order MC, deflated
Sharpe, buy-and-hold comparison, verdict (COMMON_RULES.md).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/report.py [IDEA ...]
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
import d1lib as dl  # noqa: E402
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402
import stage2 as s2  # noqa: E402

lc = dl.lc


def deflated_sharpe(sr_ann, n_days, n_trials, sd_ann, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014), as in scripts/two_breaks/round2/tb2.py."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


def n_trials_total():
    t = pd.read_csv(dl.TRIALS)
    mine = sum(len(ide.versions(i)) for i in ide.IDEAS)
    return mine + int((t.bot != dl.BOT).sum()), mine


def parse(vname, idea):
    for p in ide.versions(idea):
        if ide.vname(p) == vname:
            return p
    raise KeyError(vname)


def trades_of(M, p, touch=False):
    b = ide.build(M.F, p); b["entry"] = b["entry"] & M.lab
    tr = ide.run_version(M.F, p, path=M.path, touch=touch, built=b)
    tr["date_in"] = M.d.date.to_numpy()[tr.i_in.to_numpy()] if len(tr) else []
    tr["date_out"] = M.d.date.to_numpy()[tr.i_out.to_numpy()] if len(tr) else []
    return tr


def period_rows(tr, M, label):
    rows = []
    for cn, cost in (("real", {"pts_cost": M.pts}), ("0.005%", {"pct_cost": 0.00005}), ("0.02%", {"pct_cost": 0.0002})):
        net = dc.net_pct(tr, **cost); daily = dc.book(tr, net, len(M.d))
        ent = tr.i_in.to_numpy()
        for p, msk in M.pmask.items():
            tm = msk[ent]
            rows.append({"market": label, "cost": cn, "period": p, "trades": int(tm.sum()), "win": float((net[tm] > 0).mean()) if tm.any() else np.nan,
                         "avg_pct": float(net[tm].mean()) if tm.any() else np.nan, "sum_pct": float(net[tm].sum()),
                         "sharpe": lc.sharpe(daily[msk]), "dd_pct": lc._dd(daily[msk])})
    return rows


def bh_rows(M, label):
    c = M.d.close.to_numpy(); r = np.r_[0, np.diff(c) / c[:-1] * 100]
    return [{"market": label, "period": p, "hold_sharpe": lc.sharpe(r[msk]), "hold_sum_pct": float(r[msk].sum())}
            for p, msk in M.pmask.items()]


def year_rows(tr, M, label):
    net = dc.net_pct(tr, pts_cost=M.pts); daily = dc.book(tr, net, len(M.d))
    usd = dc.net_points(tr, M.pts) * M.usd
    yrs = M.d.date.dt.year.to_numpy()
    out = []
    for y in sorted(set(yrs[M.lab])):
        dm = M.lab & (yrs == y); tm = dm[tr.i_in.to_numpy()]
        um = pd.to_datetime(tr.date_in).dt.year.to_numpy() == y
        out.append({"market": label, "year": int(y), "trades": int(tm.sum()), "sum_pct": float(net[tm].sum()),
                    "sharpe": lc.sharpe(daily[dm]), "usd_1_contract": float(usd[um].sum())})
    return out


def money(tr, M, label):
    usd = dc.net_points(tr, M.pts) * M.usd
    rep = dl.dollar_report(usd, tr.date_out, units=tr.units.to_numpy())
    rep["market"] = label
    side = tr.side.to_numpy()
    rep["buys"] = {"trades": int((side > 0).sum()), "usd": float(usd[side > 0].sum())}
    rep["sells"] = {"trades": int((side < 0).sum()), "usd": float(usd[side < 0].sum())}
    return rep


def filter_report(idea, p, Mn):
    """CLAUDE.md item 6: trades a filter keeps vs removes (real cost, NQ, whole span)."""
    rows = []
    trn = trades_of(Mn, p)
    net = dc.net_pct(trn, pts_cost=Mn.pts)
    if idea == "ibs":
        r2 = Mn.F["rsi2"][trn.i_in.to_numpy()] < 10
        dn = Mn.F["c"][trn.i_in.to_numpy()] < Mn.F["pc"][trn.i_in.to_numpy()]
        for nm, m in (("IBS trades with RSI(2) < 10 too", r2), ("IBS trades with RSI(2) >= 10", ~r2),
                      ("IBS trades on a down day", dn), ("IBS trades on an up day (close near low but up)", ~dn)):
            rows.append({"group": nm, "trades": int(m.sum()), "avg_pct": float(net[m].mean()) if m.any() else np.nan,
                         "sum_pct": float(net[m].sum()), "win": float((net[m] > 0).mean()) if m.any() else np.nan})
    if "trend" in p and p["idea"] != "rsi25_tps":
        other = dict(p); other["trend"] = 1 - p["trend"]
        tro = trades_of(Mn, other)
        no, yes = (trn, tro) if p["trend"] == 0 else (tro, trn)
        kept = set(yes.i_in)
        nn = dc.net_pct(no, pts_cost=Mn.pts)
        m = np.array([i in kept for i in no.i_in])
        rows += [{"group": "200-day filter: trades it keeps", "trades": int(m.sum()), "avg_pct": float(nn[m].mean()) if m.any() else np.nan,
                  "sum_pct": float(nn[m].sum()), "win": float((nn[m] > 0).mean()) if m.any() else np.nan},
                 {"group": "200-day filter: trades it removes", "trades": int((~m).sum()), "avg_pct": float(nn[~m].mean()) if (~m).any() else np.nan,
                  "sum_pct": float(nn[~m].sum()), "win": float((nn[~m] > 0).mean()) if (~m).any() else np.nan}]
    if idea == "vol_filter":
        base = {k: v for k, v in p.items() if k != "filt"}; base["idea"] = "dip_ensemble"
        trb = trades_of(Mn, base)
        nb = dc.net_pct(trb, pts_cost=Mn.pts)
        on = ide.vol_filter(Mn.F, p["filt"])[trb.i_in.to_numpy()]
        rows += [{"group": f"idea 7 trades the {p['filt']} filter keeps", "trades": int(on.sum()), "avg_pct": float(nb[on].mean()),
                  "sum_pct": float(nb[on].sum()), "win": float((nb[on] > 0).mean())},
                 {"group": f"idea 7 trades the {p['filt']} filter removes", "trades": int((~on).sum()), "avg_pct": float(nb[~on].mean()),
                  "sum_pct": float(nb[~on].sum()), "win": float((nb[~on] > 0).mean())}]
    return pd.DataFrame(rows)


def run(idea, Mn, Me, ntot, nmine, sd_p1):
    scr = pd.read_csv(dl.OUT / "stage2_screen.csv").set_index("idea").loc[idea]
    vres = pd.read_csv(dl.OUT / idea / "stage2_versions.csv")
    p = parse(scr.pick, idea)
    trn, tre = trades_of(Mn, p), trades_of(Me, p)
    pooled = idea in s2.POOLED
    per = pd.DataFrame(period_rows(trn, Mn, "NQ") + period_rows(tre, Me, "ES"))
    yrs = pd.DataFrame(year_rows(trn, Mn, "NQ") + year_rows(tre, Me, "ES"))
    bh = pd.DataFrame(bh_rows(Mn, "NQ") + bh_rows(Me, "ES"))
    mon = [money(trn, Mn, "NQ (1 MNQ)"), money(tre, Me, "ES (1 MES)")]
    # pooled daily (real cost)
    pool_row = vres.set_index("version").loc[scr.pick]
    # luck: t-test and MC on R (net points / ATR), NQ (pooled ideas: NQ and ES trades together)
    allt = pd.concat([trn.assign(mk="NQ"), tre.assign(mk="ES")]) if pooled else trn.assign(mk="NQ")
    R = np.r_[dc.net_points(trn, Mn.pts) / trn.atr.to_numpy(),
              dc.net_points(tre, Me.pts) / tre.atr.to_numpy() if pooled else np.zeros(0)]
    tt = lc.ttest_R(R, ntot)
    mc = lc.trade_order_mc(R, n=10000, seed=7)
    key = "pool" if pooled else "NQ"
    p1msk = Mn.pmask["p1"]
    dn = dc.book(trn, dc.net_pct(trn, pts_cost=Mn.pts), len(Mn.d))[p1msk]
    dsr, sr0 = deflated_sharpe(float(pool_row[f"{key}_p1_sh"]), int(p1msk.sum()), ntot, sd_p1,
                               float(stats.skew(dn)), float(stats.kurtosis(dn, fisher=False)))
    touch = None
    if p["kind"] == "rt":
        t2 = trades_of(Mn, p, touch=True)
        touch = pd.DataFrame(period_rows(t2, Mn, "NQ touch-fill targets"))
        touch = touch[touch.cost == "real"]
    filt = filter_report(idea, p, Mn)
    how = trn.groupby("how").size().to_dict()
    # verdict
    get = lambda mk, c, pr, col: float(per[(per.market == mk) & (per.cost == c) & (per.period == pr)][col].iloc[0])
    if pooled:
        sh = {pr: float(pool_row[f"pool_{pr}_sh"]) for pr in ("p1", "p2", "p3")}
        sm = {pr: float(pool_row[f"pool_{pr}_sum"]) for pr in ("p2", "p3")}
        ntr = {pr: get("NQ", "real", pr, "trades") + get("ES", "real", pr, "trades") for pr in ("p1", "p2", "p3")}
    else:
        sh = {pr: get("NQ", "real", pr, "sharpe") for pr in ("p1", "p2", "p3")}
        sm = {pr: get("NQ", "real", pr, "sum_pct") for pr in ("p2", "p3")}
        ntr = {pr: get("NQ", "real", pr, "trades") for pr in ("p1", "p2", "p3")}
    stress = get("NQ", "0.02%", "all", "sum_pct") + (get("ES", "0.02%", "all", "sum_pct") if pooled else 0)
    hold = float(bh[(bh.market == "NQ") & (bh.period == "all")].hold_sharpe.iloc[0])
    allsh = float(pool_row[f"{key}_all_sh"])
    checks = {"Sharpe >= 0.5 in p2 and p3 (real cost)": sh["p2"] >= 0.5 and sh["p3"] >= 0.5,
              "profitable in p2 and p3 (real cost)": sm["p2"] > 0 and sm["p3"] > 0,
              ">= 30 trades in each period": min(ntr.values()) >= 30,
              "profitable at 0.02% (whole span)": stress > 0,
              f"Bonferroni t-test p <= 0.05 (x{ntot:,})": bool(tt["p_bonf"] <= 0.05),
              "deflated Sharpe probability >= 0.95": dsr >= 0.95,
              "beats holding NQ (whole-span Sharpe)": allsh > hold}
    info = {"idea": idea, "pick": scr.pick, "p": p, "sh": sh, "sum": sm, "trades": ntr, "stress_sum_pct": stress,
            "ttest": tt, "mc": mc, "dsr": dsr, "dsr_sr0": sr0, "hold_sharpe_all": hold, "pick_sharpe_all": allsh,
            "checks": checks, "money": mon, "how": how, "n_trials": ntot}
    (dl.OUT / idea / "pick_summary.json").write_text(json.dumps(info, indent=1, default=float))
    trn.to_csv(dl.OUT / idea / "pick_trades_NQ.csv", index=False); tre.to_csv(dl.OUT / idea / "pick_trades_ES.csv", index=False)
    return info, per, yrs, bh, filt, touch, vres


def write_md(info, per, yrs, bh, filt, touch, vres):
    idea = info["idea"]
    key = "pool" if idea in s2.POOLED else "NQ"
    L = [f"# {idea}: stage 2 (Dukascopy minutes) - the p1 pick", "",
         f"Generated {dt.date.today().isoformat()} by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, "
         "../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in "
         "winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).", "",
         f"**Pick (robust p1 score, {'pooled NQ+ES' if key == 'pool' else 'NQ'}):** `{info['pick']}`", "",
         f"Versions positive in p1 / p2 / p3 ({'pooled' if key == 'pool' else 'NQ'}, real cost): "
         f"{int((vres[f'{key}_p1_sh'] > 0).sum())} / {int((vres[f'{key}_p2_sh'] > 0).sum())} / "
         f"{int((vres[f'{key}_p3_sh'] > 0).sum())} of {len(vres)}.", "",
         "## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)", ""]
    L += [f"- {'PASS' if v else 'FAIL'}: {k}" for k, v in info["checks"].items()]
    L += ["", f"Judged Sharpe p1 / p2 / p3: {info['sh']['p1']:.2f} / {info['sh']['p2']:.2f} / {info['sh']['p3']:.2f}; "
          f"whole span {info['pick_sharpe_all']:.2f} vs holding NQ {info['hold_sharpe_all']:.2f}.", "",
          "## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)", "",
          dl.md(per[per.cost == "real"].drop(columns="cost")), "",
          "Other costs:", "", dl.md(per[(per.cost != "real") & (per.period.isin(["p1", "p2", "p3", "all"]))]), "",
          "## Holding the index (same days)", "", dl.md(bh), "",
          "## Dollars per 1 contract (real cost)", ""]
    for m in info["money"]:
        L.append(f"- **{m['market']}**: {m['trades']} trades, total ${m['total']:,.0f}, about ${m['avg_per_year']:,.0f} a year; "
                 f"worst month ${m['worst_month']:,.0f}; worst drop ${m['max_drop']:,.0f}; longest losing streak "
                 f"{m['longest_losing_streak']}; without the best 1% of trades ${m['without_top1pct']:,.0f}; win rate "
                 f"{m['win']:.0%}; buys {m['buys']['trades']} (${m['buys']['usd']:,.0f}), sells {m['sells']['trades']} "
                 f"(${m['sells']['usd']:,.0f}); units {m.get('units_total', 0):.0f}, ${m.get('usd_per_unit', 0):,.0f} per unit.")
    L += ["", "Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):", "", dl.md(yrs, 2), "", f"Exit reasons (NQ): {info['how']}", ""]
    if touch is not None:
        L += ["## Target touch-fill variant (price stopped ON the target counts as filled)", "", dl.md(touch.drop(columns="cost")), ""]
    if len(filt):
        L += ["## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)", "", dl.md(filt), ""]
    tt, mc = info["ttest"], info["mc"]
    L += ["## Luck tests", "",
          f"- t-test on R per trade (net points / ATR14): n {tt['n']}, t {tt['t']:.2f}, p {tt['p']:.2g}, Bonferroni x{info['n_trials']:,} "
          f"(all D1 versions + every other row in TRIALS.csv) p {tt['p_bonf']:.3g}.",
          f"- Trade-order reshuffle (10,000): worst drop in R real {mc['dd_real']:.1f}, median {mc['dd_median']:.1f}, 95% "
          f"{mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f} (final {mc['final_R']:.1f} R).",
          f"- Deflated Sharpe (p1, {info['n_trials']:,} trials): probability {info['dsr']:.3f} (bar 0.95); Sharpe needed just "
          f"to beat the best-of-trials luck {info['dsr_sr0']:.2f}.", ""]
    (dl.OUT / idea / "STAGE2.md").write_text("\n".join(L))


def main(argv=None):
    ideas_ = (argv if argv is not None else sys.argv[1:]) or ide.IDEAS
    Mn, Me = s2.Mkt("NQ"), s2.Mkt("ES")
    ntot, nmine = n_trials_total()
    allv = []
    for i in ide.IDEAS:
        v = pd.read_csv(dl.OUT / i / "stage2_versions.csv")
        allv.append(v["pool_p1_sh"] if i in s2.POOLED else v["NQ_p1_sh"])
    sd_p1 = float(pd.concat(allv).std())
    for idea in ideas_:
        out = run(idea, Mn, Me, ntot, nmine, sd_p1)
        write_md(*out)
        info = out[0]
        print(idea, {k: v for k, v in info["checks"].items()}, round(info["dsr"], 3), f"{info['ttest']['p_bonf']:.3g}", flush=True)


if __name__ == "__main__":
    main()
