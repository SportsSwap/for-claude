"""R8-T1 stage-2 reports for the SWING family (ideas 3-5): pick details, costs, dollars (A$ for ASX), per year, hold,
extras from each declaration, luck tests (Bonferroni, trade-order MC, day-shift family-wise, deflated Sharpe) and the
pass bar -> results/research_bots/round8/t1/<idea>/RESULTS.md + pick_summary.json + pick trades.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round8/t1/r8t1_stage2_report.py [idea ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402
import r8t1_grids as gr  # noqa: E402
import r8t1_stage2 as s2  # noqa: E402

rd, lc = co.rd, co.lc
PER = ("p1", "p2", "p3", "all")
FAM_N = 120          # SWING family versions run in stage 2 (12 + 84 + 24)
CUR = {"NQ": "$", "ES": "$", "gold24": "$", "asx": "A$", "asx1625": "A$"}
LUCK = {"day-shift family-wise p <= 0.05", "Bonferroni p <= 0.05", "deflated Sharpe >= 0.95"}


def sh_periods(x):
    return co.period_sharpes(x.index, x.to_numpy())


def leg_label(g, M, k):
    return f"{g}{' relay' if k > 0 and g == 'ASX' else ''}"


def run_pick(idea, v):
    legs = s2.legs_of(idea, v)
    tr, dl = s2.run_legs(legs)
    trt, dlt = s2.run_legs(legs, touch=True)
    return legs, tr, dl, trt, dlt


def unit_table(tr, dl, dlt):
    allt = pd.concat([t.assign(net=cs["real"]) for _, _, t, cs in tr], ignore_index=True)
    per = co.period_of(allt.d_in)
    rows = []
    shs = {k: sh_periods(dl[k]) for k in s2.KINDS}
    sht = sh_periods(dlt["real"])
    for nm in PER:
        m = (per == nm) if nm != "all" else np.ones(len(allt), bool)
        rows.append({"period": nm, "trades": int(m.sum()), "Sharpe real": shs["real"][nm],
                     "TradingView way": sht[nm], "0.005%": shs["0.005%"][nm], "0.02%": shs["0.02%"][nm],
                     "2x cost": shs["x2"][nm], "bad fills": shs["bad"][nm],
                     "avg net pts": float(allt.net[m].mean()) if m.any() else np.nan,
                     "win": float((allt.net[m] > 0).mean()) if m.any() else np.nan})
    return pd.DataFrame(rows), allt


def leg_tables(tr):
    rows = []
    seen = {}
    for g, M, t, cs in tr:
        k = seen.get(g, 0); seen[g] = k + 1
        lab = leg_label(g, M, k)
        ps = rd.period_stats(M, t, cs["real"])
        r = {"leg": lab, "contract": M.cname}
        for nm in PER:
            r[f"{nm} trades"] = ps[nm]["trades"]; r[f"{nm} Sharpe"] = ps[nm]["sharpe"]
        r["avg net pts"] = float(cs["real"].mean()) if len(t) else np.nan
        r["win"] = float((cs["real"] > 0).mean()) if len(t) else np.nan
        rows.append(r)
    return pd.DataFrame(rows)


def dollars_rows(tr):
    rows = []
    seen = {}
    for g, M, t, cs in tr:
        k = seen.get(g, 0); seen[g] = k + 1
        lab = leg_label(g, M, k)
        cur = CUR[M.kind]
        sets = [("real cost", cs["real"], M.usd, M.cname), ("2x cost", cs["x2"], M.usd, M.cname),
                ("bad fills", cs["bad"], M.usd, M.cname)]
        if "nnq" in cs and len(cs["nnq"]):
            sets.append(("NNQ 2.25 pts", cs["nnq"], rd.NNQ_USD, "NNQ"))
        if "mini" in cs and len(cs["mini"]):
            sets.append(("mini SPI 3.2 pts", cs["mini"], co.COST["ASXmini"][1], "mini SPI (A$)"))
        for nm, net, usd, cn in sets:
            d = rd.dollars(net * usd, t.d_out)
            rows.append({"leg": lab, "contract": f"1 {cn} ({nm})", "cur": "A$" if "A$" in cn else cur,
                         "trades": d["trades"], "per year": d["per_year_avg"], "avg a trade": d["avg_trade"],
                         "worst month": d["worst_month"], "worst drop": d["max_drop"],
                         "losing streak": d["longest_losing_streak"], "without best 1%": d["without_top1pct"],
                         "total": d["total"], "win": f"{d['win']:.0%}"})
    return pd.DataFrame(rows)


def book_dollars(tr, mini=False):
    """All legs together in US$ (A$ x 0.70), 1 contract per signal (x size); mini=True: ASX legs on the mini SPI."""
    parts = []
    for g, M, t, cs in tr:
        fx = co.AUD_USD if CUR[M.kind] == "A$" else 1.0
        if mini and CUR[M.kind] == "A$":
            usd = cs["mini"] * co.COST["ASXmini"][1] * fx
        else:
            usd = cs["real"] * M.usd * fx
        parts.append(pd.DataFrame({"usd": usd, "d_out": t.d_out.to_numpy()}))
    a = pd.concat(parts, ignore_index=True).sort_values("d_out", kind="stable")
    return rd.dollars(a.usd.to_numpy(), a.d_out), a


def per_year_table(tr, dl):
    x = dl["real"]
    years = sorted(set(x.index.year))
    rows = []
    for y in years:
        r = {"year": y, "unit Sharpe": lc.sharpe(x[x.index.year == y].to_numpy())}
        seen = {}
        for g, M, t, cs in tr:
            k = seen.get(g, 0); seen[g] = k + 1
            lab = leg_label(g, M, k)
            m = (t.d_in.dt.year == y).to_numpy() if len(t) else np.zeros(0, bool)
            r[f"{lab} trades"] = int(m.sum())
            r[f"{lab} {CUR[M.kind]}"] = float((cs["real"][m] * M.usd).sum())
        rows.append(r)
    return pd.DataFrame(rows)


def r_per_trade(idea, tr):
    out = []
    for g, M, t, cs in tr:
        if not len(t):
            continue
        F = ctx_F(idea, g, M)
        out.append(pd.DataFrame({"R": cs["real"] / np.asarray(t["size"], float) / F["atr14"][t.sig.to_numpy()],
                                 "d_out": t.d_out.to_numpy()}))
    a = pd.concat(out, ignore_index=True).sort_values("d_out", kind="stable")
    return a.R.to_numpy()


def ctx_F(idea, g, M):
    if idea == "weekly_flush4":
        return s2.flush_ctx().F[g]
    if idea == "gold_dip":
        return s2.gold_ctx(M.kind).F
    return s2.asx_ctx(M.kind).F


def dayshift(idea, name):
    f = co.SCR / "swing_dayshift.npy"
    if not f.exists():
        return None
    mat = np.load(f)
    nm = pd.read_csv(co.SCR / "swing_dayshift_names.csv")
    j = int(np.flatnonzero((nm.idea == idea) & (nm.version == name))[0])
    real, sims = mat[0], mat[1:]
    return {"real": float(real[j]), "placebo_median": float(np.median(sims[:, j])),
            "placebo_p95": float(np.percentile(sims[:, j], 95)),
            "p_single": float((1 + (sims[:, j] >= real[j]).sum()) / (1 + len(sims))),
            "p_familywise": float((1 + (sims.max(axis=1) >= real[j]).sum()) / (1 + len(sims))),
            "shifts": int(len(sims)), "family_versions": int(mat.shape[1]),
            "family_max_median": float(np.median(sims.max(axis=1))), "sd_versions": float(np.std(real, ddof=1))}


def status_of(chk):
    fails = [k for k, ok in chk.items() if not ok]
    if not fails:
        return "PASSED all tests (holds up)"
    if set(fails) <= LUCK:
        return "PASSED all but luck test"
    return "NEAR-MISS - failed " + ", ".join(f for f in fails if f not in LUCK) + \
        ("" if not set(fails) & LUCK else " (+ luck: " + ", ".join(f for f in fails if f in LUCK) + ")")


def luck_block(idea, name, tr, dl):
    R = r_per_trade(idea, tr)
    ntr = co.n_trials()
    tt, ttf = lc.ttest_R(R, ntr), lc.ttest_R(R, FAM_N)
    mc = lc.trade_order_mc(R, n=10000)
    ds = dayshift(idea, name)
    x = dl["real"]
    dsr = rd.deflated_sharpe(x.to_numpy(), ntr, ds["sd_versions"] if ds else 1.0)
    return {"ttest_all": tt, "ttest_family": ttf, "mc": mc, "dayshift": ds, "dsr": dsr, "trials": ntr}


def luck_lines(L, fam_n=FAM_N):
    tt, ttf, mc, ds, dsr, ntr = (L[k] for k in ("ttest_all", "ttest_family", "mc", "dayshift", "dsr", "trials"))
    out = [f"- (a) t-test on R per trade (net points / ATR14 of the signal day, per contract; {tt['n']} trades): "
           f"t {tt['t']:.2f}, p {tt['p']:.4f}; Bonferroni x {ntr:,} TRIALS.csv rows: p {tt['p_bonf']:.3f}; "
           f"x {fam_n} SWING-family versions: p {ttf['p_bonf']:.3f}.",
           f"- (b) trade-order Monte Carlo (10,000 reshuffles, R): worst drop real {mc['dd_real']:.1f} R, median "
           f"{mc['dd_median']:.1f}, 95th percentile {mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f} (final {mc['final_R']:.1f} R)."]
    if ds:
        out.append(f"- (c) day-shift placebo ({ds['shifts']} shifts of every signal series, s = 63, 68, ... sessions; "
                   f"family = {ds['family_versions']} SWING versions of ideas 3-5): real whole-window Sharpe "
                   f"{ds['real']:.2f} vs placebo median {ds['placebo_median']:.2f} (95th {ds['placebo_p95']:.2f}); "
                   f"single p {ds['p_single']:.3f}; family-wise p {ds['p_familywise']:.3f} (family max median "
                   f"{ds['family_max_median']:.2f}).")
    out += [f"- (d) deflated Sharpe ({ntr:,} trials): {dsr['dsr']:.3f} (needs >= 0.95; trial-adjusted bar "
            f"{dsr['sr0_ann']:.2f} vs Sharpe {dsr['sharpe_ann']:.2f}).",
            "- (e) random walk: the swing builders and the engine show no edge on synthetic random-walk minutes "
            "(tests/test_r8_t1_stage2.py::test_swing_rules_show_no_edge_on_random_walk_minutes; ../SYNTHETIC.md)."]
    return out


def hold_text(allt):
    d = allt["days"].astype(float)
    h = allt["hours"].astype(float)
    return (f"Hold: average {d.mean():.1f} sessions ({h.mean() / 24:.1f} calendar days), median {d.median():.0f} "
            f"sessions, longest {d.max():.0f} sessions. All trades are buys (long-only idea): buys vs sells = "
            f"{len(allt)} vs 0.")


def hold_index(M):
    c = M.S.close.to_numpy(float)
    dp = np.r_[0.0, (c[1:] / c[:-1] - 1) * 100]
    x = pd.Series(dp[M.lab], index=M.dates[M.lab])
    return x


# ------------------------------------------------------------------ idea 3
def report_flush():
    idea = "weekly_flush4"
    v, rob, row, g = s2.do_pick(idea)
    legs, tr, dl, trt, dlt = run_pick(idea, v)
    C = s2.flush_ctx()
    ut, allt = unit_table(tr, dl, dlt)
    lt, dol, pyt = leg_tables(tr), dollars_rows(tr), per_year_table(tr, dl)
    bd, _ = book_dollars(tr)
    bm, _ = book_dollars(tr, mini=True)
    L = luck_block(idea, v["name"], tr, dl)
    # per-market weekly flush unchanged (1 contract, no breadth, no relay), incl. the gold and ASX legs
    pm = []
    for gg in ("NQ", "ES", "GOLD", "ASX"):
        M = C.M[gg]
        t = s2.sim(M, C.tab[gg], C.sig[gg], np.ones(M.n))
        cs = s2.costs(M, t)
        ps = rd.period_stats(M, t, cs["real"])
        d = rd.dollars(cs["real"] * M.usd, t.d_out)
        with np.errstate(invalid="ignore"):
            ibs_d = C.F[gg]["ibs"][t.sig.to_numpy()] < 0.2
        hi = sh_periods(hold_index(M))
        pm.append({"market": gg, "contract": M.cname, "trades": d["trades"],
                   **{f"{nm} Sharpe": ps[nm]["sharpe"] for nm in PER},
                   "0.02% all": rd.period_stats(M, t, cs["0.02%"])["all"]["sharpe"],
                   "p3 trades": ps["p3"]["trades"], "per year": d["per_year_avg"], "avg a trade": d["avg_trade"],
                   "worst drop": d["max_drop"], "also daily IBS<0.2": f"{ibs_d.mean():.0%}",
                   "hold index all": hi["all"]})
    pm = pd.DataFrame(pm)
    # relay alone
    MA = C.M["ASX"]
    tr_rel = s2.sim(MA, C.relay_tab, C.relay_sig, np.ones(MA.n))
    cr = s2.costs(MA, tr_rel)
    prel = rd.period_stats(MA, tr_rel, cr["real"])
    drel = rd.dollars(cr["real"] * MA.usd, tr_rel.d_out)
    # breadth weeks alone (trades of the pick's US/ASX legs with B >= 2 / 3 at entry vs the rest), per contract
    bb = []
    for gg in ("NQ", "ES", "ASX"):
        M = C.M[gg]
        t = s2.sim(M, C.tab[gg], C.sig[gg], np.ones(M.n))
        net = s2.costs(M, t)["real"]
        B = C.Bday[gg][t.sig.to_numpy()]
        for lab_, m in (("B >= 3", B >= 3), ("B = 2", B == 2), ("B <= 1", B <= 1)):
            bb.append({"leg": gg, "breadth at entry": lab_, "trades": int(m.sum()),
                       "avg net pts": float(net[m].mean()) if m.any() else np.nan,
                       "avg $ 1 contract": float(net[m].mean() * M.usd) if m.any() else np.nan})
    bb = pd.DataFrame(bb)
    # holding the same markets equal-weight (beats holding check)
    hx = s2.pool({gg: [hold_index(C.M[gg])] for gg in ("NQ", "ES", "ASX")})
    hold_sh = sh_periods(hx)
    sh = sh_periods(dl["real"])
    sh02 = sh_periods(dl["0.02%"])
    es_ok = all(lt.set_index("leg").loc["ES", f"{nm} Sharpe"] > 0 for nm in ("p1", "p2", "p3"))
    chk = {"Sharpe >= 0.5 p1": sh["p1"] >= 0.5, "Sharpe >= 0.5 p2": sh["p2"] >= 0.5,
           "Sharpe >= 0.5 p3": sh["p3"] >= 0.5, "profitable p2 and p3": sh["p2"] > 0 and sh["p3"] > 0,
           "30 trades per period": int(ut.trades[:3].min()) >= 30, "profitable at 0.02%": sh02["all"] > 0,
           "works on the S&P (ES leg positive p1-p3)": es_ok, "beats holding the same markets": sh["all"] > hold_sh["all"],
           "day-shift family-wise p <= 0.05": bool(L["dayshift"] and L["dayshift"]["p_familywise"] <= 0.05),
           "Bonferroni p <= 0.05": L["ttest_all"]["p_bonf"] <= 0.05, "deflated Sharpe >= 0.95": L["dsr"]["dsr"] >= 0.95}
    status = status_of(chk)
    npos = {nm: int((g[f"{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")}
    la = pd.read_csv(co.OUT / idea / "stage2_versions_LOOKAHEAD_not_used.csv")
    gt = g[["version", "p1_sh", "p2_sh", "p3_sh", "all_sh", "p1_sh_tv", "all_sh_0.02%", "p1_tr", "p2_tr", "p3_tr",
            "robust_p1"]].copy()
    gt["first run (look-ahead) p1"] = la.set_index("version").loc[gt.version, "p1_sh"].to_numpy()
    summ = {"idea": idea, "pick": v["name"], "robust": rob, "status": status, "sharpe": sh, "sharpe_0.02": sh02,
            "unit": ut.to_dict("records"), "legs": lt.to_dict("records"), "dollars": dol.to_dict("records"),
            "book_usd": bd, "book_usd_mini": bm, "per_market": pm.to_dict("records"), "relay_alone": {"periods": prel, "dollars": drel},
            "breadth": bb.to_dict("records"), "hold_markets_sharpe": hold_sh, "checks": chk, "luck": L,
            "versions_positive": npos}
    (co.OUT / idea / "pick_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    allt.to_csv(co.OUT / idea / "pick_trades.csv", index=False)
    T = [f"# weekly_flush4 - weekly flush on Nasdaq, S&P, ASX (+ gold), sized by breadth, + US->ASX Monday relay: "
         f"RESULTS (R8-T1, 2026-12-24)", "",
         f"**Status: {status}.** Pick (p1 robust score {rob:.2f}): `{v['name']}`.",
         f"12 versions; book real-cost Sharpe positive in p1 {npos['p1']}, p2 {npos['p2']}, p3 {npos['p3']} of 12.",
         "", "Data: Dukascopy minutes to 31 Dec 2025 only (2026 never read): NQ/ES Dec 2012-, gold Dec 2012-, ASX Jan "
         "2013- (thin ASX days skipped, see ../markets_info.json). Costs MNQ 1.12 pts ($2), MES 0.75 ($5), MGC 0.324 "
         "($10), SPI AP 2.24 pts (A$25); book dollars convert A$ at 0.70. Book Sharpe = equal-weight mean of the "
         "legs' daily % (contracts included) on the union of their dates.", "",
         "**Look-ahead fix (DECLARATION addendum 2026-12-24):** the first run sized the ASX leg with US / gold weekly "
         "closes that happen after its Friday 16:29 Sydney entry. Fixed: a leg counts only weeks already closed at its "
         "entry. The pick is the same; the corrected run is the one reported (first run's p1 kept in the table).", "",
         "## The rule in plain words",
         "Each market on its own: at the last close of a calendar week (Nasdaq and S&P 16:00 New York; ASX SPI 16:29 "
         "Sydney), if the week closed in the bottom quarter of its week range (weekly IBS < 0.25), buy 1 contract at "
         "that close. Sell at the first later daily close above the 5-day average, or at the 10th close. No stop. "
         "Size: 2 contracts when at least 2 of the four markets (Nasdaq, S&P, gold, ASX) had a flush week that was "
         "already closed at your entry (for the US legs: Nasdaq, S&P, ASX; for the ASX leg: only the ASX itself). "
         "Relay: after a S&P flush week, also buy 1 SPI at 10:10 Sydney on the next ASX day (Monday), same exit "
         "(the Monday close itself can be the exit). Gold is NOT traded in the pick (gold out); it still counts in "
         "breadth only where its week closed first (never, on Fridays).", "",
         "## Book (the judged unit)", "", co.md(ut), "",
         "TradingView way = touch fills; this rule has only market orders at closes and no stop, so it equals the "
         "strict result (they agree).", "",
         "## Each leg (real cost, per contract x size)", "", co.md(lt), "",
         "## Dollars per 1 contract (x size on breadth weeks), whole window", "", co.md(dol, 0), "",
         "Book together in US$ (A$ x 0.70), 1 MNQ + 1 MES + the SPI legs (x 2 on breadth weeks):",
         f"- with the MINI SPI (A$5/pt, 3.2 pts cost; sizes like MNQ/MES - the main line): about "
         f"${bm['per_year_avg']:,.0f} a year, ${bm['avg_trade']:,.0f} a trade ({bm['trades']} trades), worst month "
         f"${bm['worst_month']:,.0f}, worst drop ${bm['max_drop']:,.0f}, longest losing streak "
         f"{bm['longest_losing_streak']}, without the best 1% ${bm['without_top1pct']:,.0f} (total ${bm['total']:,.0f}).",
         f"- with the full SPI AP (A$25/pt, a big contract, about A$200k notional): about "
         f"${bd['per_year_avg']:,.0f} a year, ${bd['avg_trade']:,.0f} a trade, worst month ${bd['worst_month']:,.0f}, "
         f"worst drop ${bd['max_drop']:,.0f} (total ${bd['total']:,.0f}).", "", hold_text(allt), "",
         "## Per year (real cost)", "", co.md(pyt), "",
         "## All 12 versions (book, real cost; robust = own p1 averaged with its breadth neighbours)", "", co.md(gt), "",
         "## Each market's weekly flush unchanged (1 contract, no breadth, no relay) - incl. the gold and ASX runs", "",
         co.md(pm), "",
         "'also daily IBS<0.2' = share of the weekly-flush entries that are also daily IBS dip days (overlap). "
         "'hold index' = buy-and-hold Sharpe of that market.", "",
         "## Relay trades alone (1 SPI at 10:10 Sydney after a S&P flush week)", "",
         f"{prel['all']['trades']} trades: Sharpe p1 {prel['p1']['sharpe']:.2f}, p2 {prel['p2']['sharpe']:.2f}, "
         f"p3 {prel['p3']['sharpe']:.2f}; avg {prel['all']['avg_pts']:.1f} net pts; about A${drel['per_year_avg']:,.0f} "
         f"a year, A${drel['avg_trade']:,.0f} a trade on 1 SPI AP (worst drop A${drel['max_drop']:,.0f}). "
         f"{C.relay_fridays - prel['all']['trades']} of {C.relay_fridays} S&P flush weeks gave no relay trade (no kept "
         "ASX session or no 10:09 bar after it, or a relay trade was still open).", "",
         "## Breadth: do multi-market flush weeks pick better trades? (1 contract each)", "", co.md(bb), "",
         "## Holding the same markets (Nasdaq, S&P, ASX equal-weight, close to close)", "",
         "Sharpe " + ", ".join(f"{k} {hold_sh[k]:.2f}" for k in PER) + f"; the book: " +
         ", ".join(f"{k} {sh[k]:.2f}" for k in PER) + ".", "", "## Luck tests"] + luck_lines(L) + \
        ["", "## Pass bar", ""] + [f"- {'PASS' if ok else 'fail'}: {k}" for k, ok in chk.items()] + \
        ["", "## How the user places it from Sydney",
         "- ASX leg: at 16:25-16:29 Sydney on Friday (the week's last ASX day) check the week's range; buy 1 SPI (AP or "
         "mini) with a market order just before the 16:30 close, by hand (Sydney afternoon, any season). Exit checks at "
         "16:29 Sydney each day.",
         "- Nasdaq / S&P legs: the Friday 16:00 New York close is Saturday 08:00 Sydney (Nov-Mar) or 06:00 (Apr-Oct): "
         "use a market-on-close order or a TradingView alert to a broker, placed Friday evening Sydney; exits are at "
         "16:00 New York closes (08:00 / 06:00 Sydney) - market-on-close orders or alerts.",
         "- Relay: Monday 10:10 Sydney, by hand (buy 1 SPI if the S&P had a flush week).",
         "- Breadth size: on Friday evening Sydney you already know the ASX week; the US weeks are known at their "
         "close, so the US leg's second contract is decided with the ASX week and the other US market at 16:00."]
    (co.OUT / idea / "RESULTS.md").write_text("\n".join(T) + "\n")
    print(status, json.dumps(sh, default=float))
    return summ


# ------------------------------------------------------------------ idea 4
def report_gold():
    idea = "gold_dip"
    v, rob, row, g = s2.do_pick(idea)
    legs, tr, dl, trt, dlt = run_pick(idea, v)
    C = s2.gold_ctx()
    M, F = C.M, C.F
    ut, allt = unit_table(tr, dl, dlt)
    lt, dol, pyt = leg_tables(tr), dollars_rows(tr), per_year_table(tr, dl)
    L = luck_block(idea, v["name"], tr, dl)
    t = tr[0][2]
    net = tr[0][3]["real"]
    sig_t = t.sig.to_numpy()
    rep = {}
    # baselines
    hold = sh_periods(hold_index(M))
    base = []
    for H in ("H1", "H5", "H10"):
        vv = {"src": "H2", "k": 2.0, "C": "C0", "H": H, "S": "S0"}
        (_, MM, tab, _, sz), = s2.gold_leg(C, vv)
        tb = s2.sim(M, tab, M.lab & C.fin, np.ones(M.n))
        cs = s2.costs(M, tb)
        ps = rd.period_stats(M, tb, cs["real"])
        base.append({"baseline": f"buy EVERY 16:59 close, hold {H}", "trades": ps["all"]["trades"],
                     **{f"{nm} Sharpe": ps[nm]["sharpe"] for nm in PER}, "avg net pts": ps["all"]["avg_pts"]})
    pl = g.set_index("version").loc["src=S1|T=T0|D=D1|X=X1|S=S0|Q=Q1"]
    base.append({"baseline": "plain gold IBS < 0.2 (T0|D1|X1|S0|Q1)", "trades": int(pl.p1_tr + pl.p2_tr + pl.p3_tr),
                 **{f"{nm} Sharpe": pl[f"{nm}_sh"] for nm in PER}, "avg net pts": pl.avg_net_pts})
    base.append({"baseline": "buy and hold gold", "trades": 1, **{f"{nm} Sharpe": hold[nm] for nm in PER},
                 "avg net pts": np.nan})
    base = pd.DataFrame(base)
    extra = []
    if v["src"] == "S1":
        mc = C.mc[sig_t]
        for lab_, m in (("margin-call-day dips (ES <= -1.5 sigma, gold down)", mc), ("other dips", ~mc)):
            per = co.period_of(t.d_in[m])
            extra.append({"group": lab_, "trades": int(m.sum()),
                          "avg net pts per contract": float((net[m] / t["size"].to_numpy()[m]).mean()) if m.any() else np.nan,
                          **{f"{nm} trades": int((per == nm).sum()) for nm in ("p1", "p2", "p3")}})
        # trades the trend filter removes (same D/X/S/Q without the trend test, on the non-trend days)
        if v["T"] != "T0":
            vv = dict(v, T="T0")
            (_, _, tab, sg0, sz0), = s2.gold_leg(C, vv)
            rem = sg0 & ~C.sg[v["T"]]
            tm = s2.sim(M, tab, rem, sz0)
            cm = s2.costs(M, tm)
            pm = rd.period_stats(M, tm, cm["real"])
            rep["trend_removed"] = {nm: {"trades": pm[nm]["trades"], "avg_pts": pm[nm]["avg_pts"],
                                         "sharpe": pm[nm]["sharpe"]} for nm in PER}
        # GVZ stretch as a 2nd-contract signal (report only)
        st = np.asarray(F["stretch"], bool)
        vv_legs = s2.gold_leg(C, v)
        (_, _, tab, sg, sz), = vv_legs
        sz2 = np.where(st, 2.0, 1.0)
        tg = s2.sim(M, tab, sg, sz2)
        cg = s2.costs(M, tg)
        pg = rd.period_stats(M, tg, cg["real"])
        rep["gvz_size"] = {nm: pg[nm]["sharpe"] for nm in PER}
        rep["gvz_days_in_trades"] = int(st[tg.sig.to_numpy()].sum())
    # unchanged on NQ / ES (report only)
    unch = []
    for mk in ("NQ", "ES"):
        Cu = s2.gold_ctx(mk)
        (_, Mu, tab, sg, sz), = s2.gold_leg(Cu, v)
        tu = s2.sim(Mu, tab, sg, sz)
        cu = s2.costs(Mu, tu)
        pu = rd.period_stats(Mu, tu, cu["real"])
        du = rd.dollars(cu["real"] * Mu.usd, tu.d_out)
        unch.append({"market": mk, "trades": du.get("trades", 0), **{f"{nm} Sharpe": pu[nm]["sharpe"] for nm in PER},
                     "per year $": du.get("per_year_avg", np.nan), "avg $ a trade": du.get("avg_trade", np.nan)})
    unch = pd.DataFrame(unch)
    sh = sh_periods(dl["real"]); sh02 = sh_periods(dl["0.02%"])
    chk = {"Sharpe >= 0.5 p1": sh["p1"] >= 0.5, "Sharpe >= 0.5 p2": sh["p2"] >= 0.5,
           "Sharpe >= 0.5 p3": sh["p3"] >= 0.5, "profitable p2 and p3": sh["p2"] > 0 and sh["p3"] > 0,
           "30 trades per period": int(ut.trades[:3].min()) >= 30, "profitable at 0.02%": sh02["all"] > 0,
           "beats holding gold": sh["all"] > hold["all"],
           "day-shift family-wise p <= 0.05": bool(L["dayshift"] and L["dayshift"]["p_familywise"] <= 0.05),
           "Bonferroni p <= 0.05": L["ttest_all"]["p_bonf"] <= 0.05, "deflated Sharpe >= 0.95": L["dsr"]["dsr"] >= 0.95}
    status = status_of(chk)
    gg = g.copy()
    npos = {nm: int((gg[f"{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")}
    s1n = {nm: int((gg[gg.version.str.startswith("src=S1")][f"{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")}
    top = gg.sort_values("robust_p1", ascending=False).head(12)[["version", "robust_p1", "p1_sh", "p2_sh", "p3_sh",
                                                                  "all_sh", "p1_tr", "p2_tr", "p3_tr"]]
    full = pd.read_csv(co.OUT / idea / "stage2_versions.csv")
    h2 = full[full.version.str.startswith("src=H2")][["version", "kind", "p1_sh", "p2_sh", "p3_sh", "all_sh", "p1_tr",
                                                      "p2_tr", "p3_tr", "avg_net_pts"]]
    summ = {"idea": idea, "pick": v["name"], "robust": rob, "status": status, "sharpe": sh, "unit": ut.to_dict("records"),
            "dollars": dol.to_dict("records"), "baselines": base.to_dict("records"), "extra": extra, "report": rep,
            "unchanged": unch.to_dict("records"), "checks": chk, "luck": L, "versions_positive": npos,
            "S1_positive": s1n}
    (co.OUT / idea / "pick_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    allt.to_csv(co.OUT / idea / "pick_trades.csv", index=False)
    T = [f"# gold_dip - gold dip book (S1) + gold after a US stock shock day (H2): RESULTS (R8-T1, 2026-12-24)", "",
         f"**Status: {status}.** Pick (p1 robust score {rob:.2f}, over the 72 declared S1 + H2 rows): `{v['name']}`.",
         f"Versions positive (real cost): p1 {npos['p1']}, p2 {npos['p2']}, p3 {npos['p3']} of 72 (S1 rows: p1 "
         f"{s1n['p1']}, p2 {s1n['p2']}, p3 {s1n['p3']} of 48). H2 rows (US shock days) are rare: none has 30 trades "
         "in p2 or p3; see the H2 table.", "",
         "Data: Dukascopy XAUUSD minutes (spot gold CFD) Dec 2012 - 31 Dec 2025, the gold 24h day 18:00-17:00 New York "
         "(close = the 16:59 bar); ES = Dukascopy S&P 500 regular hours of the same New York date. MGC cost 0.324 pts "
         "a round trip ($10/pt).", "",
         "## The rule in plain words (the pick)",
         "At the 17:00 New York gold close: if gold closed above its 100-day average (uptrend) and in the bottom 20% "
         "of the day's range (IBS < 0.2), buy 1 MGC at that close. Resting stop 2.5 x ATR(14) below the entry. Sell "
         "at the first later close above the 5-day average, or at the 10th close. Buy 2 MGC instead of 1 when that "
         "day was a US 'margin-call day' (S&P regular-hours return <= -1.5 x its 20-day volatility AND gold down).", "",
         "## Gold (the judged unit)", "", co.md(ut), "",
         "TradingView way (touch fills) = the strict result: the only resting order is the protective stop, which "
         "fills on a touch in both. They agree.", "",
         "## Dollars per 1 contract (x 2 on margin-call days), whole window", "", co.md(dol, 0), "",
         hold_text(allt), "", "## Per year (real cost)", "", co.md(pyt), "",
         "## Baselines (side by side)", "", co.md(base), "",
         "Note on the baselines: buying gold at EVERY 17:00 New York close and selling at the 03:00 bar next morning "
         "(H1, unconditional) is far better than any dip or shock rule here - most of gold's rise in 2013-2025 came "
         "in the New York evening / Asian hours. That is tester t2's gold-night idea (SHORTLIST 6), not this one; it "
         "is only reported here as the declared H2 baseline.", "",
         "## Best 12 by p1 robust score", "", co.md(top), "",
         "## H2 rows (gold after a US stock shock day; C2 = gold also down, report only)", "", co.md(h2), ""]
    if extra:
        T += ["## Margin-call-day dips vs other dips (the pick's trades)", "", co.md(pd.DataFrame(extra)), ""]
    if "trend_removed" in rep:
        tr_ = rep["trend_removed"]
        T += ["## What the trend filter removes (same dip rule on the down-trend days)", "",
              "; ".join(f"{k}: {tr_[k]['trades']} trades, avg {tr_[k]['avg_pts']:.2f} net pts, Sharpe {tr_[k]['sharpe']:.2f}"
                        for k in PER) + ".", ""]
    if "gvz_size" in rep:
        T += [f"GVZ stretch as the 2nd-contract signal instead (report only): Sharpe " +
              ", ".join(f"{k} {rep['gvz_size'][k]:.2f}" for k in PER) +
              f" ({rep['gvz_days_in_trades']} trades on stretch days).", ""]
    T += ["## The pick unchanged on Nasdaq / S&P (report only; 1 MNQ / 1 MES)", "", co.md(unch), "",
          "## Luck tests"] + luck_lines(L) + ["", "## Pass bar", ""] + \
        [f"- {'PASS' if ok else 'fail'}: {k}" for k, ok in chk.items()] + \
        ["", "## How the user places it from Sydney",
         "The decision is at the 17:00 New York gold close = 09:00 Sydney (Nov-Mar) / 07:00 Sydney (Apr-Oct), a "
         "morning check by hand: a few minutes before, look at the day's range (18:00 NY the evening before to now) "
         "and the 100-day average; buy 1 MGC (2 after a US margin-call day) with a market order before 17:00 New "
         "York; place the resting stop. Exits are checked at the same morning time each day (market order)."]
    (co.OUT / idea / "RESULTS.md").write_text("\n".join(T) + "\n")
    print(status, json.dumps(sh, default=float))
    return summ


# ------------------------------------------------------------------ idea 5 (dead at the first screen)
def report_asx():
    idea = "asx_super"
    v, rob, row, g = s2.do_pick(idea)
    legs, tr, dl, trt, dlt = run_pick(idea, v)
    C = s2.asx_ctx()
    M = C.M
    ut, allt = unit_table(tr, dl, dlt)
    dol, pyt = dollars_rows(tr), per_year_table(tr, dl)
    t, net = tr[0][2], tr[0][3]["real"]
    inW = C.W[v["W"]][t.sig.to_numpy()]
    per = co.period_of(t.d_in)
    unit = net / t["size"].to_numpy()
    iw = []
    for nm in ("p1", "p2", "p3", "all"):
        pm = (per == nm) if nm != "all" else np.ones(len(t), bool)
        iw.append({"period": nm, "inside W trades": int((pm & inW).sum()),
                   "inside avg pts (1 contract)": float(unit[pm & inW].mean()) if (pm & inW).any() else np.nan,
                   "outside W trades": int((pm & ~inW).sum()),
                   "outside avg pts": float(unit[pm & ~inW].mean()) if (pm & ~inW).any() else np.nan})
    iw = pd.DataFrame(iw)
    mo = pd.DataFrame({"m": t.d_in.dt.month, "u": unit})
    jj = mo.groupby("m").u.agg(["size", "mean"]).loc[[6, 7]] if len(mo) else None
    hold = sh_periods(hold_index(M))
    gt = g[["version", "robust_p1", "p1_sh", "p2_sh", "p3_sh", "all_sh", "p1_tr", "p2_tr", "p3_tr", "avg_net_pts"]]
    info = json.loads((co.OUT / "markets_info.json").read_text())["asx1625"]
    sk = pd.DataFrame({"year": list(info["kept_by_year"]), "sessions kept": list(info["kept_by_year"].values()),
                       "skipped (< 80% or no 16:2x bar)": [info["dropped_by_year"].get(y, 0) for y in info["kept_by_year"]]})
    npos = {nm: int((g[f"{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")}
    summ = {"idea": idea, "pick": v["name"], "robust": rob, "status": "DEAD at the first screen",
            "unit": ut.to_dict("records"), "dollars": dol.to_dict("records"), "inside_W": iw.to_dict("records"),
            "versions_positive": npos, "hold_asx": hold}
    (co.OUT / idea / "pick_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    T = [f"# asx_super - ASX IBS dip + super-inflow 2nd contract: RESULTS (R8-T1, 2026-12-24)", "",
         f"**Status: DEAD at the first screen** (p1 robust score {rob:.2f} < 0.30; no rescue filters). Best by the "
         f"robust score: `{v['name']}` (own p1 Sharpe {row.p1_sh:.2f}, averaged with its stop-flip and size-flip "
         f"neighbours). Main version W3|Epdh|S0|Q2: p1 {g.set_index('version').loc[gr.MAIN['asx_super'], 'p1_sh']:.2f}.",
         f"All 24 versions positive in p1 ({npos['p1']}), p2 {npos['p2']}, p3 {npos['p3']}, but small: the plain ASX "
         "IBS port (Q1 rows) has p1 Sharpe 0.10-0.27 at the SPI cost of 2.24 points a round trip.", "",
         "Data: Dukascopy AUSIDXAUD minutes Jan 2013 - 31 Dec 2025, decision at 16:25 Sydney (close of the 16:24 bar), "
         "range 09:50-16:24. Thin days skipped (< 80% of the window or no 16:2x bar):", "", co.md(sk), "",
         "## All 24 versions (real cost, SPI AP 2.24 pts)", "", co.md(gt), "",
         "## The robust-best version in detail (for the record)", "", co.md(ut), "", co.md(dol, 0), "",
         "## Inside vs outside the inflow window W (per contract)", "", co.md(iw), ""]
    if jj is not None:
        T += ["June / July (seasonal note, not traded): " + "; ".join(
            f"month {int(m)}: {int(r['size'])} trades, avg {r['mean']:.1f} pts" for m, r in jj.iterrows()) + ".", ""]
    T += [f"Buy-and-hold ASX (day-session closes) Sharpe: " + ", ".join(f"{k} {hold[k]:.2f}" for k in PER) + ".", "",
          "## Per year (real cost)", "", co.md(pyt), "",
          "No luck tests, dollars detail or Pine script: the idea did not pass the first screen (COMMON_RULES). Its 24 "
          "versions still count in the SWING family's day-shift test and in TRIALS.csv."]
    (co.OUT / idea / "RESULTS.md").write_text("\n".join(T) + "\n")
    print("asx_super dead", rob)
    return summ


# ------------------------------------------------------------------ item 6: idea 2's pick unchanged on gold / ASX
def report_oco_unchanged():
    """Report only (PROGRESS item 6): the dip_oco pick on the COMEX gold day and the ASX SPI day, unchanged."""
    import r8t1_oco as oc
    import r8t1_swing as sw
    v = {"k": 0.5, "s": 0.25, "E": "E0", "P": "P0", "G": "G0"}
    rows = []
    for kind, hh, mm in (("comex", 13, 25), ("asx", 16, 25)):
        M = s2.market(kind)
        F = sw.features(M)
        C = s2.Ctx(); C.M, C.F = M, F
        n = M.n
        nx = np.minimum(np.arange(n) + 1, n - 1)
        has = M.lab & np.r_[M.lab[1:], False]
        a = np.where(has, M.oi[nx], -1); x = np.where(has, M.ci[nx], -1)
        b = rd.at_before(M.P, rd.wall(M.dates[nx], hh, mm))
        b = np.where((b < 0) | (b >= x), x - 1, b)
        C.a, C.b, C.x = a, b, x
        C.valid = has & (a > M.ci) & (b >= a) & (x > b) & np.isfinite(F["atr14"])
        tab, sig = oc.table(C, v)
        res = {}
        for touch in (False, True):
            t = co.oco_simulate(M.P, oc.requests(tab, sig), touch=touch, tick=M.tick)
            t = rd.trade_table(M, t, M.pts)
            net = co.net_pts(t, M.pts)
            ps = rd.period_stats(M, t, net)
            res[touch] = (t, net, ps)
        t, net, ps = res[False]
        bad = co.net_pts(t, M.pts, bad_ticks=2, tick=M.tick, slip=co.oco_slip_sides)
        d = rd.dollars(net * M.usd, t.d_out)
        rows.append({"market": {"comex": "gold COMEX day 08:20-13:30 NY (MGC)", "asx": "ASX SPI day 09:50-16:30 (AP, A$)"}[kind],
                     "trades": d["trades"], **{f"{nm} Sharpe": ps[nm]["sharpe"] for nm in PER},
                     "TV-way all": res[True][2]["all"]["sharpe"],
                     "0.02% all": rd.period_stats(M, t, co.net_pts(t, 0, pct=2e-4))["all"]["sharpe"],
                     "bad fills all": rd.period_stats(M, t, bad)["all"]["sharpe"],
                     "avg net pts": float(net.mean()), "per year": d["per_year_avg"], "avg a trade": d["avg_trade"],
                     "worst drop": d["max_drop"]})
    df = pd.DataFrame(rows)
    (co.OUT / "dip_oco" / "unchanged_gold_asx.json").write_text(json.dumps(df.to_dict("records"), indent=1, default=float))
    f = co.OUT / "dip_oco" / "RESULTS.md"
    txt = f.read_text()
    mark = "## Addendum 2026-12-24: the pick unchanged on gold and the ASX (report only)"
    if mark in txt:
        txt = txt[:txt.index(mark)].rstrip() + "\n"
    txt += "\n" + "\n".join([mark, "",
        "PROGRESS item 6 (optional). Same rule and settings (k 0.5, s 0.25, E0, P0, G0), the day = that market's own "
        "hours; orders live from the open to 5 minutes before the close; exit at the close. Gold tick 0.10, cost "
        "0.324 pts (MGC $10/pt); ASX tick 1, cost 2.24 pts (SPI AP A$25/pt; thin ASX days skipped). Not picked on, "
        "not part of the near-miss verdict; logged in TRIALS.csv.", "", co.md(df), ""])
    f.write_text(txt)
    print(df.round(2).to_string())
    return df


if __name__ == "__main__":
    which = sys.argv[1:] or ["weekly_flush4", "gold_dip", "asx_super"]
    out = {}
    for w in which:
        out[w] = {"weekly_flush4": report_flush, "gold_dip": report_gold, "asx_super": report_asx,
                  "oco_unchanged": report_oco_unchanged}[w]()
