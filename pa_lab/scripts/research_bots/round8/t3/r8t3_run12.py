"""Run idea 12 end to end and write results/research_bots/round8/t3/i12_asx_after_us_night/RESULTS.md + CSVs.
Run from pa_lab:  .venv/bin/python -I scripts/research_bots/round8/t3/r8t3_run12.py [n_placebo]"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_build as B  # noqa: E402
import r8t3_data as D  # noqa: E402
import r8t3_i12 as I  # noqa: E402
import r8t3_report as R  # noqa: E402
import r8t3_stats as S  # noqa: E402

OUT = S.LAB / "results" / "research_bots" / "round8" / "t3" / "i12_asx_after_us_night"


def skipped_table(g, F):
    ax = D.load_yahoo("^AXJO")
    ax = ax[(ax.date >= "2013-01-07")]
    ay = ax.date.dt.year.value_counts().sort_index()
    yr = g.year
    rows = []
    for y, n in ay.items():
        v1 = int((F["valid"] & F["usok"] & (yr == y)).sum()); v2 = int((F["valid"] & (yr == y)).sum())
        rows.append({"year": y, "ASX trading days (^AXJO)": int(n), "usable D3/G3 (window + US day)": v1,
                     "usable S4 (window)": v2, "skipped D3/G3": int(n) - v1, "skipped S4": int(n) - v2})
    return pd.DataFrame(rows)


def main(n_placebo=1000):
    g = B.get("grid"); es = B.get("us_ES"); nq = B.get("us_NQ")
    F = I.features(g, es, nq)
    rows, tr = I.run_all(g, F)
    rows, best = S.pick(rows, I.AXES)
    rows_t, tr_t = I.run_all(g, F, touch=True)
    rows_v, tr_v = I.run_all(g, F, touch=True, tv=True)
    rows.to_csv(OUT / "all_versions.csv", index=False)
    V = I.versions()
    pk = rows.loc[best]
    t, tt, tv = tr[best], tr_t[best], tr_v[best]
    dates = g.dates
    L = [f"# Idea 12 - ASX after the US night: results (R8-T3, run 2026-12-24)", "",
         "Declared in DECLARATION.md (D3 Sydney relay 72, G3 bad-US-night rebound 36, S4 fade the Wall St gap 24, "
         "mirrors 43; 175 versions). ASX = Dukascopy AUSIDXAUD minutes (Sydney), US = ES/NQ minutes. Data to 31 Dec "
         "2025 only. Main cost: SPI 200 AP (A$25/pt, 2.24 pts a round trip). Strict fills pick; TradingView way beside.",
         "", "## Days used (thin-data rule: the 10:10-16:25 window must be >= 80% full)", "",
         S.md(skipped_table(g, F), 0), ""]
    # versions positive
    L += ["## How many versions are positive (AP real cost, strict fills)", ""]
    vp = []
    for fam in ["D3", "G3", "S4", "D3m", "D3u", "G3m", "NIGHT"]:
        r = rows[rows.family == fam]
        vp.append({"family": fam, "versions": len(r), "p1 > 0": int((r.sh_p1 > 0).sum()),
                   "p2 > 0": int((r.sh_p2 > 0).sum()), "p3 > 0": int((r.sh_p3 > 0).sum()),
                   "all three > 0": int(((r.sh_p1 > 0) & (r.sh_p2 > 0) & (r.sh_p3 > 0)).sum()),
                   "best p1 Sharpe": r.sh_p1.max(), "best robust p1": r.robust.max()})
    L += [S.md(pd.DataFrame(vp)), ""]
    cols = ["name", "n_p1", "n_p2", "n_p3", "sh_p1", "sh_p2", "sh_p3", "bp_p1", "bp_p2", "bp_p3", "robust"]
    L += ["## Top 12 by robust p1 score (pickable versions)", "",
          S.md(rows[rows.pickable].sort_values("robust", ascending=False)[cols].head(12)), "",
          "Each family's own best robust version:", ""]
    fb = rows[rows.pickable].sort_values("robust", ascending=False).groupby("family").head(1)
    L += [S.md(fb[cols]), ""]
    L += ["## Mirrors and the night leg (report only, never picked)", "", S.md(rows[~rows.pickable][cols]), ""]
    # pick
    L += [f"## The p1 pick: {pk['name']}", "",
          f"Robust p1 score {pk['robust']:.2f}; own p1 Sharpe {pk['sh_p1']:.2f} (first screen bar 0.3: "
          f"{'PASSES' if pk['sh_p1'] >= 0.3 else 'FAILS - dead'}).", ""]
    var = {"AP strict (main)": (t, "ap"), "mini SPI strict": (t, "mini"), "0.005% strict": (t, "bp05"),
           "0.02% strict": (t, "bp20"), "2x AP cost": (t, "2x"), "bad fills (+2 pts/side on market & stop)": (t, "bad"),
           "gross (no cost)": (t, "gross"), "AP, touch fills": (tt, "ap"), "AP, TradingView way": (tv, "ap")}
    ct = R.cost_table(var, dates)
    L += ["Sharpe by period, trades and average net basis points a trade:", "", S.md(ct), ""]
    bh = R.buy_hold(g)
    L += [f"Buy-and-hold ASX (day close to day close) Sharpe: p1 {bh['p1']:.2f}, p2 {bh['p2']:.2f}, "
          f"p3 {bh['p3']:.2f}, all {bh['all']:.2f}.", ""]
    L += ["### Per year (AP strict)", "", S.md(S.per_year(t, dates)), ""]
    L += ["### Dollars on 1 contract (strict fills)", "", R.dollar_md(t, dates), ""]
    # extras
    xd = dates[t.day.to_numpy()]
    mon = xd.astype("datetime64[M]").astype(int) % 12 + 1
    r = S.net(t, "ap")
    exd = np.isin(mon, [2, 3, 8, 9])
    h1 = (xd >= np.datetime64("2025-01-01")) & (xd < np.datetime64("2025-06-21"))
    h2 = xd >= np.datetime64("2025-06-23")
    esn = F["es_next"][t.day.to_numpy()]
    L += ["### Extra checks on the pick", "",
          f"- Ex-dividend months (Feb, Mar, Aug, Sep): {exd.sum()} trades, {r[exd].mean() * 1e4:.1f} bp net a trade; "
          f"other months: {(~exd).sum()} trades, {r[~exd].mean() * 1e4:.1f} bp.",
          f"- 2025 H1 (staggered open, to 20 Jun): {h1.sum()} trades, {np.nansum(S.dollars(t, 'ap')[h1]):,.0f} A$ AP; "
          f"2025 H2 (single open from 23 Jun): {h2.sum()} trades, {np.nansum(S.dollars(t, 'ap')[h2]):,.0f} A$ AP.",
          f"- The NEXT US session (ES RTH return, New York date = the ASX date) on the pick's days: mean "
          f"{np.nanmean(esn) * 1e4:.1f} bp (all days {np.nanmean(F['es_next'][F['valid']]) * 1e4:.1f} bp); "
          f"correlation with the ASX trade {pd.Series(r).corr(pd.Series(esn)):.2f}.", ""]
    if pk["family"] == "D3" and pk["U"] > 0:
        base = rows[(rows.family == "D3") & (rows.U == 0) & (rows.G == pk["G"]) & (rows.E == pk["E"])
                    & (rows.X == pk["X"]) & (rows.S == pk["S"])].iloc[0]
        t0 = tr[int(base.vid)]
        rem = t0[~t0.day.isin(t.day)]
        rr = S.net(rem, "ap")
        xr = dates[rem.day.to_numpy()]
        L += [f"- The US weak-close condition (filter check, CLAUDE.md item 6): U0 (any gap-down) has {len(t0)} trades; "
              f"the condition removes {len(rem)}. Removed trades: {rr.mean() * 1e4:.1f} bp net a trade "
              f"(p1 {rr[xr < np.datetime64('2021-10-01')].mean() * 1e4:.1f}, later "
              f"{rr[xr >= np.datetime64('2021-10-01')].mean() * 1e4:.1f}); kept trades {r.mean() * 1e4:.1f} bp. "
              f"U0 Sharpe p1/p2/p3 {base.sh_p1:.2f}/{base.sh_p2:.2f}/{base.sh_p3:.2f}.", ""]
    # luck
    sd_ann = float(rows[rows.family != "NIGHT"].sh_all.std())
    pl_txt, pl = None, None
    if pk["sh_p1"] >= 0.3 and n_placebo:
        pl, sims = I.placebo(g, F, rows, n=n_placebo)
        pl.to_csv(OUT / "placebo.csv", index=False)
        prow = pl[pl.vid == best].iloc[0]
        pl_txt = (f"random-day placebo, {n_placebo} draws, family-wise over {len(pl)} versions (night leg left out: "
                  f"it trades every day): pick's all-period AP Sharpe (bucketed targets) {prow.real_sh_all:.2f}, "
                  f"single p {prow.p_single:.3f}, family-wise p {prow.p_family:.3f}.")
    lb, luck = R.luck_block(t, dates, 175, sd_ann, pl_txt)
    L += ["## Luck tests (the pick)", "", lb, ""]
    rw = pd.read_csv(OUT / "random_walk.csv") if (OUT / "random_walk.csv").exists() else None
    if rw is not None:
        L += [f"- Random walk (same simulator, driftless minutes, {len(rw)} versions x seeds): mean all-period AP-free "
              f"gross Sharpe {rw.sh_gross.mean():.2f}, share of versions with gross Sharpe > 0.5: "
              f"{(rw.sh_gross > 0.5).mean():.1%} (see random_walk.csv).", ""]
    strict = ct.iloc[0]; b20 = ct.iloc[3]
    luck_p = None if pl is None else float(pl[pl.vid == best].p_family.iloc[0])
    vd, why = R.verdict(strict, b20, luck_p)
    L += ["## Verdict", "", f"**{vd}**" + (": " + "; ".join(why) if why else ""), ""]
    (OUT / "RESULTS_tables.md").write_text("\n".join(L))
    with open(D.SCR / "i12_final.pkl", "wb") as fh:
        pickle.dump({"rows": rows, "best": best, "ct": ct, "verdict": vd, "why": why, "luck": luck,
                     "placebo": pl}, fh)
    print("\n".join(L[-40:]))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
