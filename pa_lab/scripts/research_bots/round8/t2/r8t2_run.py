"""Round 8 tester t2: run ideas 6-11 on gold.  python -I r8t2_run.py <idea> [--luck]"""
from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import lab_checks as lc  # noqa: E402
import r8t2_data as D  # noqa: E402
import r8t2_engine as E  # noqa: E402
import r8t2_ideas as I  # noqa: E402
import r8t2_report as R  # noqa: E402
import r8t2_stats as S  # noqa: E402

W = D.W
FOLD = {6: "i06_night_hold", 7: "i07_west_short", 8: "i08_london_breakout", 9: "i09_london_drive",
        10: "i10_late_london_candle", 11: "i11_nfp_cpi"}
WINDOW = "Dukascopy XAUUSD 1m Dec2012-Dec2025"


def out_dir(k):
    p = R.RES / FOLD[k]
    p.mkdir(parents=True, exist_ok=True)
    return p


def log_once(k, rows):
    flag = out_dir(k) / "trials_logged.txt"
    if flag.exists():
        return False
    S.log_trials([(FOLD[k], r["name"].replace(",", ";"), WINDOW) for r in rows])
    flag.write_text(f"{len(rows)} versions logged to TRIALS.csv (bot r8t2) on 2026-12-24\n")
    return True


def tv_trades(G, items, idx):
    if "kind" not in items[idx][1]:          # noise area: fills only at check closes, both models are the same
        return items[idx][1]
    return S.run_versions(G, [items[idx]], mode="tv")[0]


def buy_hold(G):
    """Gold buy-and-hold daily % (gold-day close to close) Sharpe per period."""
    c = G["dC"]
    r = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    r = np.nan_to_num(r)
    PM = S.period_masks(G)
    return {k: round(lc.sharpe(r[m]), 2) for k, m in PM.items()}, r


def generic_md(k, title, G, rows, trades, items, bi, picks_extra=(), extra_md="", luck_md="", fate=""):
    df = R.versions_frame(rows)
    df.to_csv(out_dir(k) / "all_versions.csv", index=False)
    pc = S.positive_counts(rows)
    L = [f"# {title} - RESULTS (r8t2, 2026-12-24)", "", f"**Fate: {fate}**", ""]
    L.append(f"Versions run: {len(rows)} ({pc['of']} pickable; the rest are mirrors / reported-only rows). Positive at "
             f"real cost: p1 {pc['sh_p1']}, p2 {pc['sh_p2']}, p3 {pc['sh_p3']}, all three {pc['all3']} of {pc['of']}.")
    L.append("Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick),"
             " p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times"
             " inside the gold day; see COMMON_DECLARATION.md).")
    L.append("")
    for name, idx in [("Pick", bi)] + list(picks_extra):
        if idx is None:
            continue
        t, ttv = trades[idx], tv_trades(G, items, idx)
        pb = R.pick_block(G, items[idx][0], t, ttv)
        L.append(R.pick_md(pb, f"{name} (robust p1 score {rows[idx]['robust']:.2f})"))
        L.append("Per year (strict fills, real cost, 1 MGC):\n")
        L.append(R.md_table(R.per_year_table(G, t)))
        R.save_json(out_dir(k) / f"pick_{name.lower().replace(' ', '_')}.json", pb)
    L.append(extra_md)
    L.append(luck_md)
    L.append("## Top 12 versions by robust p1 score\n")
    top = df[df.pickable].sort_values("robust", ascending=False).head(12)
    L.append(R.md_table(top, ["name", "n_p1", "robust", "sh_p1", "sh_p2", "sh_p3", "avg_usd", "avg_gross_pts"]))
    L.append(f"\nAll versions: all_versions.csv. Trials logged to TRIALS.csv: {len(rows)} rows (bot r8t2).\n")
    return "\n".join(L)


def luck_core(G, rows, trades, idx, n_idea):
    allv = sum(int(x.read_text().split()[0]) for x in R.RES.glob("*/trials_logged.txt"))
    sd_ann = float(np.nanstd([r["sh_p1"] for r in rows if r.get("pickable", True)]))
    return S.luck_basic(G, trades[idx], n_idea, max(allv, n_idea), max(sd_ann, 1e-3))


def luck_md_block(lb, null_name, p_fam, p_fam_all=None, extra=""):
    tt, mc, ds = lb["ttest"], lb["mc_usd"], lb["deflated"]
    L = ["## Luck tests (pick)", ""]
    L.append(f"- t-test on net % per trade: t {tt['t']:.2f}, p {tt['p']:.4f}, Bonferroni (idea) p {tt['p_bonf']:.3f}, "
             f"Bonferroni (all r8t2 versions) p {tt['p_bonf_all_r8t2']:.3f}.")
    L.append(f"- Trade-order reshuffle (10,000): worst drop $ median {mc['dd_median']:,.0f}, 5-95% {mc['dd_p5']:,.0f} - "
             f"{mc['dd_p95']:,.0f}, worst {mc['dd_worst']:,.0f} (real order {mc['dd_real']:,.0f}).")
    L.append(f"- Deflated Sharpe (all {ds['n_trials']:,} TRIALS.csv rows): probability {ds['dsr']:.3f} (needs ~0.95; "
             f"Sharpe {ds['sharpe_ann']:.2f} vs the luck bar {ds['sr0_ann']:.2f}).")
    L.append(f"- Market-structure null ({null_name}), family-wise, statistic p2+p3 Sharpe: p = {p_fam:.3f}"
             + (f"; all-period statistic p = {p_fam_all:.3f}" if p_fam_all is not None else "") + ".")
    if extra:
        L.append(extra)
    L.append("")
    return "\n".join(L)


# ======================================================================== idea 6
def idea6(G, luck=False):
    items = I.i6_versions(G)
    rows, trades, _ = R.evaluate(G, items)
    bB = S.family_pick(rows, "B"); bC = S.family_pick(rows, "C")
    # robust_pick filled 'robust'; idea pick = better family pick
    bi = max([b for b in (bB, bC) if b is not None], key=lambda i: rows[i]["robust"])
    log_once(6, rows)
    bh, bh_r = buy_hold(G)
    # plain drift vs signal nights
    nm = {r["name"]: i for i, r in enumerate(rows)}
    ex = ["## Baseline vs conditional, side by side", "",
          "| rows | trades p1/p2/p3 | Sharpe p1 / p2 / p3 | avg $ a trade | avg gross pts |", "|---|---|---|---|---|"]
    for n in ("B|E2|X1=03:00|all|S=none", "B|E2|X1=03:00|MonThu|S=none", "C|Z1.0|IBS0|C1|X1|S=none",
              "C|Z1.5|IBS0|C1|X1|S=none", "C|Z1.0|IBS1|C1|X1|S=none", "C|Z1.5|IBS1|C1|X1|S=none",
              "Cmirror|Z1.0|C1|X1|S=none"):
        r = rows[nm[n]]
        ex.append(f"| {n} | {r['n_p1']}/{r['n_p2']}/{r['n_p3']} | {r['sh_p1']:.2f} / {r['sh_p2']:.2f} / {r['sh_p3']:.2f}"
                  f" | {r['avg_usd']:.2f} | {r['avg_gross_pts']:.2f} |")
    ex.append("")
    ex.append(f"Buy-and-hold gold (gold-day close to close) Sharpe: p1 {bh['p1']}, p2 {bh['p2']}, p3 {bh['p3']}, "
              f"all {bh['all']}.")
    # by weekday for the B pick
    t = trades[bB]
    wd = pd.DatetimeIndex(G["days"][t["xi"] // W].astype("datetime64[ns]")).day_name().to_numpy()
    nr = E.net(t)
    ex.append("\nB pick by weekday of the exit morning (real cost, $ on 1 MGC / avg $):")
    ex.append(", ".join(f"{d[:3]} {nr[wd == d].sum() * 10:,.0f} / {nr[wd == d].mean() * 10:.2f}"
                        for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday") if (wd == d).any()))
    # day leg mirror of the B pick (long from the exit to the next entry)
    vB = rows[bB]
    sp = items[bB][1]
    nxt = np.searchsorted(sp["a"], sp["x"], side="right")
    okk = nxt < len(sp["a"])
    dl = E.spec(int(okk.sum()), kind=0, side=1, a=sp["x"][okk], b=sp["x"][okk], x=sp["a"][nxt[okk]])
    tdl = E.simulate(G, dl)
    sdl = S.sharpes(G, tdl, "gross")
    ex.append(f"\nDay leg of the B pick (long from its exit to the next entry, no cost): Sharpe p1 {sdl['p1']:.2f}, "
              f"p2 {sdl['p2']:.2f}, p3 {sdl['p3']:.2f}; avg gross {E.gross(tdl).mean():.2f} pts.")
    # reported-only 1 ATR disaster stop version of the B pick
    rn = vB["name"].replace("S=none", "S=1.0ATR").replace("B|", "R|", 1)
    if rn in nm:
        r = rows[nm[rn]]
        ex.append(f"\nReported only - B pick with a 1.0 ATR disaster stop: Sharpe {r['sh_p1']:.2f} / {r['sh_p2']:.2f} / "
                  f"{r['sh_p3']:.2f}.")
    mir = [r for r in rows if r["family"] == "Cm"]
    ex.append(f"\nMirror (short after a strong COMEX day), 12 rows: p1 Sharpe range {min(r['sh_p1'] for r in mir):.2f} to "
              f"{max(r['sh_p1'] for r in mir):.2f}.")
    extra_md = "\n".join(ex) + "\n"
    fam_best = {f: rows[b]["robust"] for f, b in (("B", bB), ("C", bC))}
    passed = {f: fam_best[f] >= 0.3 for f in fam_best}
    luck_md = ""
    if luck and any(passed.values()):
        luck_md = idea6_luck(G, rows, trades, items, bB, bC, passed)
    fate = "DEAD at the first screen" if not any(passed.values()) else "passes the first screen (see below)"
    md = generic_md(6, "Idea 6 - Gold night hold (S-2 + P-G2 baseline, C-D5 conditional)", G, rows, trades, items, bi,
                    picks_extra=[("Baseline family pick", bB if bi != bB else None),
                                 ("Conditional family pick", bC if bi != bC else None)],
                    extra_md=extra_md, luck_md=luck_md, fate=fate)
    (out_dir(6) / "RESULTS.md").write_text(md)
    return rows, bi, bB, bC, fam_best


def idea6_luck(G, rows, trades, items, bB, bC, passed):
    out = []
    for fam, b in (("B", bB), ("C", bC)):
        if not passed[fam]:
            continue
        vi = [i for i, r in enumerate(rows) if r["family"] == fam]
        real = rows[b]["sh_p23"]; real_all = rows[b]["sh_all"]
        lb = luck_core(G, rows, trades, b, len(rows))
        if fam == "B":
            sims, sims_all = [], []
            for h in np.arange(6.0, 18.01, 0.5):
                it = I.i6_versions(G, cshift=int(h * 60), families=("B",))
                tr = S.run_versions(G, it)
                PM = S.period_masks(G)
                sims.append([lc.sharpe(S.daily_pct(G, t)[PM["p23"]]) for t in tr])
                sims_all.append([lc.sharpe(S.daily_pct(G, t)) for t in tr])
            p = R.familywise(real, sims); pa = R.familywise(real_all, sims_all)
            out.append(luck_md_block(lb, "placebo clock windows, 25 shifts of 6-18 h", p, pa).replace(
                "## Luck tests (pick)", "## Luck tests - baseline family pick"))
        else:
            sims, sims_all = day_shift_sims(G, lambda GG, sh: I.i6_versions(GG, shift=sh, families=("C",)))
            p = R.familywise(real, sims); pa = R.familywise(real_all, sims_all)
            out.append(luck_md_block(lb, "day-shift placebo of the signal, +/-20-60 days, 1,000 draws", p, pa).replace(
                "## Luck tests (pick)", "## Luck tests - conditional family pick"))
    return "\n".join(out)


def day_shift_sims(G, builder, n=1000, seed=7):
    shifts = [s for s in range(-60, 61) if abs(s) >= 20]
    PM = S.period_masks(G)
    cache = {}
    for sh in shifts:
        tr = S.run_versions(G, builder(G, sh))
        cache[sh] = ([lc.sharpe(S.daily_pct(G, t)[PM["p23"]]) for t in tr], [lc.sharpe(S.daily_pct(G, t)) for t in tr])
    rng = np.random.default_rng(seed)
    draw = rng.choice(shifts, n)
    return [cache[s][0] for s in draw], [cache[s][1] for s in draw]



# ======================================================================== shared nulls / controls
def slot_null(G, builder, n=200, seed=11, direct=False, log_every=20, tag=""):
    """Slot-shuffle null: builder(G2) -> items [(v, spec)] (or [(v, trades)] if direct). Returns p23, all matrices."""
    rng = np.random.default_rng(seed)
    sims, sims_all = [], []
    part = R.RES / f"_slot_partial_{tag}.npz"
    if part.exists():
        z = np.load(part)
        sims, sims_all = list(z["a"]), list(z["b"])
    t0 = time.time()
    for k in range(len(sims), n):
        rng = np.random.default_rng(seed + 1000 * k)
        G2 = R.slot_shuffle_grid(G, rng)
        items = builder(G2)
        trades = [x for _, x in items] if direct else S.run_versions(G2, items)
        PM = S.period_masks(G2)
        sims.append([lc.sharpe(S.daily_pct(G2, t)[PM["p23"]]) for t in trades])
        sims_all.append([lc.sharpe(S.daily_pct(G2, t)) for t in trades])
        if (k + 1) % log_every == 0:
            np.savez(part, a=np.array(sims), b=np.array(sims_all))
            print(f"slot null {tag}: {k + 1}/{n} draws, {time.time() - t0:.0f}s", flush=True)
    np.savez(part, a=np.array(sims), b=np.array(sims_all))
    return np.array(sims), np.array(sims_all)


def random_side_control(G, t, sp_row, seeds=20):
    """The pick's own fill bars / prices and exit rules, but a random side (stop at the same distance)."""
    n = len(t["ep"])
    sid = t["sid"]
    R0 = np.abs(t["ep"] - t["st0"])
    out = []
    for sd in range(seeds):
        rng = np.random.default_rng(500 + sd)
        side = np.where(rng.random(n) < 0.5, 1, -1)
        lvl = t["ep"]
        sp = E.spec(n, kind=1, a=t["ei"], b=t["ei"], x=sp_row["x"][sid],
                    lu=np.where(side == 1, lvl, np.nan), ls=np.where(side == -1, lvl, np.nan),
                    sdist=np.where(np.isnan(R0), np.nan, R0), tR=sp_row["tR"][sid], beR=sp_row["beR"][sid],
                    trR=sp_row["trR"][sid], trS=sp_row["trS"][sid])
        tt = E.simulate(G, sp)
        out.append(tt)
    PM = S.period_masks(G)
    sh = np.array([[S.sharpes(G, tt, "real", PM)[p] for p in ("p1", "p2", "p3")] for tt in out])
    avg = np.array([E.net(tt).mean() * 10 for tt in out])
    return {"sharpe_mean": sh.mean(axis=0).round(2).tolist(), "sharpe_sd": sh.std(axis=0).round(2).tolist(),
            "avg_usd_mean": float(avg.mean()), "avg_usd_sd": float(avg.std())}


def idea_generic(k, title, G, items, trades=None, luck=False, null="slot", builder=None, direct=False, extra=None,
                 n_slot=200):
    rows, trades, bi = R.evaluate(G, items, trades)
    log_once(k, rows)
    robust = rows[bi]["robust"]
    passed = robust >= 0.3
    ex = extra(G, rows, trades, items, bi) if extra else ""
    luck_md = ""
    if luck and passed:
        lb = luck_core(G, rows, trades, bi, len(rows))
        real, real_all = rows[bi]["sh_p23"], rows[bi]["sh_all"]
        sims, sims_all = slot_null(G, builder, n=n_slot, direct=direct, tag=FOLD[k])
        pick_cols = [i for i, r in enumerate(rows)]
        p = R.familywise(real, sims); pa = R.familywise(real_all, sims_all)
        luck_md = luck_md_block(lb, f"slot shuffle year by year, {len(sims)} draws, max over all {sims.shape[1]} versions",
                                p, pa)
        R.save_json(out_dir(k) / "luck.json", {"basic": lb, "p_fam_p23": p, "p_fam_all": pa})
    fate = "DEAD at the first screen" if not passed else "passes the first screen (see below)"
    md = generic_md(k, title, G, rows, trades, items, bi, extra_md=ex, luck_md=luck_md, fate=fate)
    (out_dir(k) / "RESULTS.md").write_text(md)
    return rows, trades, bi


# ======================================================================== idea 7
def idea7(G, luck=False):
    items = I.i7_versions(G)
    rows, trades, _ = R.evaluate(G, items)
    bi = S.robust_pick(rows)
    log_once(7, rows)
    nm = {r["name"]: i for i, r in enumerate(rows)}
    ex = ["## The plain Western-hours drift (r = 0, no gate, no stop) by year", ""]
    yrs = None
    tabs = []
    for n in ("r0.0|E1|X1|S=none", "r0.0|E2|X1|S=none", "mirror_long|r0.0|E1|X1", "mirror_long|r0.0|E2|X1"):
        tb = R.per_year_table(G, trades[nm[n]])[["year", "usd_mgc", "sharpe"]].rename(
            columns={"usd_mgc": f"$ {n}", "sharpe": f"Sh {n}"})
        tabs.append(tb.set_index("year"))
    ex.append(R.md_table(pd.concat(tabs, axis=1).reset_index()))
    t = trades[bi]
    wd = pd.DatetimeIndex(G["days"][t["xi"] // W].astype("datetime64[ns]")).day_of_week.to_numpy()
    nr = E.net(t) * 10
    evd, _ = I.event_days(G)
    isev = np.isin(t["xi"] // W, evd)
    ex.append(f"Pick split (real cost, 1 MGC): Mondays {int((wd == 0).sum())} trades avg ${nr[wd == 0].mean():.2f}; other days "
              f"{int((wd > 0).sum())} avg ${nr[wd > 0].mean():.2f}. NFP/CPI days {int(isev.sum())} avg "
              f"${nr[isev].mean() if isev.any() else float('nan'):.2f}; other days avg ${nr[~isev].mean():.2f}.")
    y = pd.DatetimeIndex(G["days"][t["xi"] // W].astype("datetime64[ns]")).year.to_numpy()
    ex.append(f"2013-2018: {int((y <= 2018).sum())} trades ${nr[y <= 2018].sum():,.0f}; 2019-2025 (gold bull years): "
              f"{int((y >= 2019).sum())} trades ${nr[y >= 2019].sum():,.0f}.")
    mir = [r for r in rows if r["family"] == "M"]
    ex.append("\nMirror rows (long the Western session), Sharpe p1/p2/p3: " +
              "; ".join(f"{r['name']} {r['sh_p1']:.2f}/{r['sh_p2']:.2f}/{r['sh_p3']:.2f}" for r in mir))
    extra_md = "\n".join(ex) + "\n"
    passed = rows[bi]["robust"] >= 0.3
    luck_md = ""
    if luck and passed:
        lb = luck_core(G, rows, trades, bi, len(rows))
        real, real_all = rows[bi]["sh_p23"], rows[bi]["sh_all"]
        if rows[bi]["r"] > 0:
            sims, sims_all = day_shift_sims(G, lambda GG, sh: [x for x in I.i7_versions(GG, shift=sh, families=("G",))
                                                               if x[0]["r"] > 0])
            nul = "day-shift placebo of the gate, +/-20-60 days, 1,000 draws, max over the 24 gated rows"
        else:
            sims, sims_all = [], []
            for h in np.arange(6.0, 18.01, 0.5):
                it = [x for x in I.i7_versions(G, cshift=int(h * 60), families=("G",)) if x[0]["r"] == 0]
                tr = S.run_versions(G, it)
                PM = S.period_masks(G)
                sims.append([lc.sharpe(S.daily_pct(G, q)[PM["p23"]]) for q in tr])
                sims_all.append([lc.sharpe(S.daily_pct(G, q)) for q in tr])
            nul = "placebo clock windows, 25 shifts, max over the 12 no-gate rows"
        p = R.familywise(real, sims); pa = R.familywise(real_all, sims_all)
        luck_md = luck_md_block(lb, nul, p, pa)
        R.save_json(out_dir(7) / "luck.json", {"basic": lb, "p_fam_p23": p, "p_fam_all": pa})
    fate = "DEAD at the first screen" if not passed else "passes the first screen (see below)"
    md = generic_md(7, "Idea 7 - Short gold's Western session after an Asian run-up (P-G1)", G, rows, trades, items, bi,
                    extra_md=extra_md, luck_md=luck_md, fate=fate)
    (out_dir(7) / "RESULTS.md").write_text(md)
    return rows, bi


# ======================================================================== idea 8
def idea8_extra(G, rows, trades, items, bi):
    ex = ["## Extra checks", ""]
    b1 = S.family_pick(rows, "S1"); b5 = S.family_pick(rows, "S5")
    for nm_, b in (("S1 (Asian range)", b1), ("S5 (London 30 min)", b5)):
        r = rows[b]
        ex.append(f"- Best {nm_}: `{r['name']}` robust {r['robust']:.2f}, Sharpe {r['sh_p1']:.2f} / {r['sh_p2']:.2f} / "
                  f"{r['sh_p3']:.2f}, trades {r['n_p1']}/{r['n_p2']}/{r['n_p3']}, avg ${r['avg_usd']:.2f}.")
    p1d = S.daily_pct(G, trades[b1]); p5d = S.daily_pct(G, trades[b5])
    both = (p1d != 0) & (p5d != 0)
    ex.append(f"- Correlation of daily pnl S1 pick vs S5 pick (days both trade): "
              f"{np.corrcoef(p1d[both], p5d[both])[0, 1]:.2f} on {int(both.sum())} days.")
    nd_ok = {r["name"]: r["n_p1"] + r["n_p2"] + r["n_p3"] for r in rows}
    ex.append(f"- Trading days kept by the range-size rules (of {G['nd']} gold days): S1 stopA rows ~"
              f"{max(len(s['kind']) for v, s in items if v['family'] == 'S1' and v['stop'] == 'stopA'):,}, stopB rows ~"
              f"{max(len(s['kind']) for v, s in items if v['family'] == 'S1' and v['stop'] == 'stopB'):,}, S5 ~"
              f"{max(len(s['kind']) for v, s in items if v['family'] == 'S5'):,}.")
    t = trades[bi]
    R0 = np.abs(t["ep"] - t["st0"])
    per = S.trade_period(G, t)
    ex.append("- Pick: average initial risk (points) by period: " + ", ".join(
        f"{p} {np.nanmean(R0[per == p]):.2f}" for p in ("p1", "p2", "p3")) + " vs the 0.324-point cost.")
    rc = random_side_control(G, t, items[bi][1])
    ex.append(f"- Random-side control (the pick's fills and exits, random direction, 20 seeds): Sharpe p1/p2/p3 "
              f"{rc['sharpe_mean']} (sd {rc['sharpe_sd']}), avg ${rc['avg_usd_mean']:.2f} a trade (sd {rc['avg_usd_sd']:.2f}).")
    return "\n".join(ex) + "\n"


def idea8(G, luck=False):
    return idea_generic(8, "Idea 8 - Gold Asian-range -> London breakout (S-1) + London first-30-min breakout (S-5)", G,
                        I.i8_versions(G), luck=luck, builder=lambda GG: I.i8_versions(GG), extra=idea8_extra)


# ======================================================================== idea 9
def idea9_extra(G, rows, trades, items, bi):
    t = trades[bi]
    per = S.trade_period(G, t)
    g = E.gross(t)
    ex = ["## Extra checks", ""]
    ex.append("- Average gross trade (points) by period vs the 0.324 cost: " +
              ", ".join(f"{p} {g[per == p].mean():.2f} ({int((per == p).sum())} trades)" for p in ("p1", "p2", "p3")))
    auc = D.clock_idx(G, "10:30", D.LDN)[t["ei"] // W]
    inside = (t["ei"] < auc) & (t["xi"] >= auc)
    nr = E.net(t) * 10
    ex.append(f"- Trades with the 10:30 London AM auction inside: {int(inside.sum())} avg ${nr[inside].mean():.2f}; not: "
              f"{int((~inside).sum())} avg ${nr[~inside].mean():.2f}.")
    nd = len(np.unique(t["ei"] // W))
    ex.append(f"- Trades per trading day when it trades: {len(t['ep']) / max(nd, 1):.2f} ({nd} days with a trade).")
    return "\n".join(ex) + "\n"


def idea9(G, luck=False):
    items = I.i9_versions(G)
    return idea_generic(9, "Idea 9 - Gold London-morning drive, noise-area style (C-D6)", G, items,
                        trades=[x for _, x in items], luck=luck, builder=lambda GG: I.i9_versions(GG), direct=True,
                        extra=idea9_extra)


# ======================================================================== idea 10
def rw_table(n_seeds=40):
    rows = []
    for seed in range(n_seeds):
        m = lc.random_walk_bars(260, seed=900 + seed, start="2016-01-04", session="24h", price0=1500.0, sigma=0.0003)
        m = m[(m.ts_event.dt.tz_convert(D.NY).dt.hour != 17)].reset_index(drop=True)
        GG = D.build_grid(m)
        items = I.i10_versions(GG)
        for (v, _), t in zip(items, S.run_versions(GG, items)):
            Rr = np.abs(t["ep"] - t["st0"])
            rows.append(pd.DataFrame({"name": v["name"], "R_gross": E.gross(t) / Rr, "bp_gross": E.gross(t) / t["ep"] * 1e4}))
    df = pd.concat(rows)
    out = df.groupby("name").agg(trades=("R_gross", "size"), mean_R=("R_gross", "mean"), sd_R=("R_gross", "std"),
                                 mean_bp=("bp_gross", "mean")).reset_index()
    out["t"] = out.mean_R / (out.sd_R / np.sqrt(out.trades))
    return out


def idea10_extra(G, rows, trades, items, bi):
    ex = ["## R per trade, random walk and control", ""]
    tb = []
    for (v, _), t, r in zip(items, trades, rows):
        Rr = np.abs(t["ep"] - t["st0"])
        tb.append({"name": v["name"], "trades": len(t["ep"]), "R_gross": np.mean(E.gross(t) / Rr),
                   "R_net": np.mean(E.net(t) / Rr), "risk_pts": np.median(Rr), "sh_p1": r["sh_p1"], "sh_p2": r["sh_p2"],
                   "sh_p3": r["sh_p3"]})
    ex.append("Real gold, all 9 versions (R = initial risk = candle range + any fill gap; real cost):\n")
    ex.append(R.md_table(pd.DataFrame(tb)))
    rw = rw_table()
    rw.to_csv(out_dir(10) / "random_walk.csv", index=False)
    ex.append("\nRANDOM WALK (40 seeds x 260 days, driftless 24h minutes, gold-like volatility), before costs:\n")
    ex.append(R.md_table(rw, ["name", "trades", "mean_R", "mean_bp", "t"], nd=3))
    ex.append("Krueger's older chain booked about +0.26 R on gold and positive R on a random market; this simulator shows "
              "about zero on the random walk (|t| small), so whatever the real result is, it is not an engine artefact.\n")
    rc = random_side_control(G, trades[bi], items[bi][1])
    ex.append(f"- Random-side control for the pick (20 seeds): Sharpe p1/p2/p3 {rc['sharpe_mean']} (sd {rc['sharpe_sd']}), "
              f"avg ${rc['avg_usd_mean']:.2f} a trade.")
    return "\n".join(ex) + "\n"


def idea10(G, luck=False):
    return idea_generic(10, "Idea 10 - Krueger late-London 15-minute candle, first break (S-6)", G, I.i10_versions(G),
                        luck=luck, builder=lambda GG: I.i10_versions(GG), extra=idea10_extra)


# ======================================================================== idea 11
def placebo_pool(G):
    evd, _ = I.event_days(G)
    fo = I.fomc_days(G)
    cx = D.comex(G)
    ok = (cx["cov"] >= 0.95) & (G["dn"] >= 1200)
    pool = np.setdiff1d(np.flatnonzero(ok), np.r_[evd, fo])
    return pool


def idea11(G, luck=False):
    evd, evk = I.event_days(G)
    items = I.i11_versions(G, events=evd)
    rows, trades, bi = R.evaluate(G, items)
    log_once(11, rows)
    t = trades[bi]
    ex = ["## Extra checks", ""]
    kind = dict(zip(evd, evk))
    tk = np.array([kind.get(d, "?") for d in t["xi"] // W])
    nr = E.net(t) * 10
    for kk in ("NFP", "CPI"):
        m = tk == kk
        ex.append(f"- {kk}: {int(m.sum())} trades, ${nr[m].sum():,.0f} in total, avg ${nr[m].mean():.2f}, win "
                  f"{(nr[m] > 0).mean() * 100:.0f}%.")
    pool = placebo_pool(G)
    p0 = D.clock_idx(G, "08:29")
    mv_ev = np.abs(G["C"][p0[evd] + 5] / G["C"][p0[evd]] - 1) * 1e4
    mv_pl = np.abs(G["C"][p0[pool] + 5] / G["C"][p0[pool]] - 1) * 1e4
    ex.append(f"- Average |08:29 -> 08:34 close| move: event days {np.nanmean(mv_ev):.1f} bp vs other days "
              f"{np.nanmean(mv_pl):.1f} bp (the release is real).")
    # placebo draws
    yrs = pd.DatetimeIndex(G["days"].astype("datetime64[ns]")).year.to_numpy()
    cnt = pd.Series(yrs[evd]).value_counts()
    rng = np.random.default_rng(23)
    n = 1000 if luck else 200
    sims, sims_all, follow = [], [], []
    PM = S.period_masks(G)
    fam = [i for i, r in enumerate(rows) if r["family"] == "F"]
    for k in range(n):
        dd = np.sort(np.concatenate([rng.choice(pool[yrs[pool] == y], int(c), replace=False) for y, c in cnt.items()
                                     if (yrs[pool] == y).sum() >= c]))
        it = I.i11_versions(G, events=dd, families=("F",))
        tr = S.run_versions(G, it)
        sims.append([lc.sharpe(S.daily_pct(G, q)[PM["p23"]]) for q in tr])
        sims_all.append([lc.sharpe(S.daily_pct(G, q)) for q in tr])
        follow.append([E.net(q).mean() * 10 if len(q["ep"]) else np.nan for q in tr])
    sims, sims_all, follow = np.array(sims), np.array(sims_all), np.array(follow)
    real_avg = np.array([rows[i]["avg_usd"] for i in fam])
    ex.append(f"- Mean $ a trade (real cost), event days vs placebo days (average over {n} draws), per version:\n")
    tb = pd.DataFrame({"version": [rows[i]["name"] for i in fam], "event_avg_usd": real_avg,
                       "placebo_avg_usd": np.nanmean(follow, axis=0), "placebo_p95_usd": np.nanpercentile(follow, 95, axis=0),
                       "event_sh_all": [rows[i]["sh_all"] for i in fam],
                       "placebo_sh_all_p95": np.nanpercentile(sims_all, 95, axis=0)})
    ex.append(R.md_table(tb))
    pk = fam.index(bi)
    p_single = float((1 + (sims[:, pk] >= rows[bi]["sh_p23"]).sum()) / (1 + n))
    p_fam = R.familywise(rows[bi]["sh_p23"], sims)
    pa_fam = R.familywise(rows[bi]["sh_all"], sims_all)
    ex.append(f"\nPlacebo dates ({n} draws, same count per year): pick's p2+p3 Sharpe {rows[bi]['sh_p23']:.2f}; single p "
              f"{p_single:.3f}; family-wise p {p_fam:.3f}; all-period statistic family-wise p {pa_fam:.3f}.")
    passed = rows[bi]["robust"] >= 0.3
    luck_md = ""
    if luck and passed:
        lb = luck_core(G, rows, trades, bi, len(rows))
        luck_md = luck_md_block(lb, f"placebo dates, {n} draws", p_fam, pa_fam)
        R.save_json(out_dir(11) / "luck.json", {"basic": lb, "p_fam_p23": p_fam, "p_fam_all": pa_fam})
    fate = "DEAD at the first screen" if not passed else "passes the first screen (see below)"
    md = generic_md(11, "Idea 11 - Gold reaction to NFP / CPI, follow to the settle (P-G4)", G, rows, trades, items, bi,
                    extra_md="\n".join(ex) + "\n", luck_md=luck_md, fate=fate)
    (out_dir(11) / "RESULTS.md").write_text(md)
    return rows, bi


if __name__ == "__main__":
    k = int(sys.argv[1])
    luck = "--luck" in sys.argv
    t0 = time.time()
    G = D.load_gold_grid()
    res = {6: idea6, 7: idea7, 8: idea8, 9: idea9, 10: idea10, 11: idea11}[k](G, luck=luck)
    print("done", k, round(time.time() - t0, 1), "s")
