"""Run idea 13 and write results/research_bots/round8/t3/i13_asx_close_flush/RESULTS_tables.md + CSVs."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_build as B  # noqa: E402
import r8t3_data as D  # noqa: E402
import r8t3_i13 as I  # noqa: E402
import r8t3_report as R  # noqa: E402
import r8t3_stats as S  # noqa: E402

OUT = S.LAB / "results" / "research_bots" / "round8" / "t3" / "i13_asx_close_flush"


def main(n_placebo=1000):
    g = B.get("grid"); es = B.get("us_ES")
    F = I.features(g, es, D.load_yahoo("^AXVI"), D.load_yahoo("^VIX"))
    rows, tr = I.run_all(g, F)
    rows, best = S.pick(rows, I.AXES)
    rows.to_csv(OUT / "all_versions.csv", index=False)
    dates = g.dates
    pk = rows.loc[best]; t = tr[best]
    cols = ["name", "n_p1", "n_p2", "n_p3", "sh_p1", "sh_p2", "sh_p3", "sh_all", "bp_p1", "bp_p2", "bp_p3", "robust"]
    ax = D.load_yahoo("^AXJO"); ax = ax[ax.date >= "2013-01-07"]
    sk = []
    for y, n in ax.date.dt.year.value_counts().sort_index().items():
        sk.append({"year": y, "ASX days (^AXJO)": int(n), "usable": int((F["valid"] & np.isfinite(F["beta"])
                                                                          & (g.year == y)).sum())})
    sk = pd.DataFrame(sk); sk["skipped"] = sk["ASX days (^AXJO)"] - sk["usable"]
    L = ["# Idea 13 - ASX closing-auction flush, one night (R8-T3, run 2026-12-24)", "",
         "24 declared versions + 3 every-day baselines (report only). Main cost SPI AP 2.24 pts (+ MES 0.75 pts x beta "
         "when hedged). Time exits only: strict, touch and TradingView-way fills are identical here.", "",
         f"XVI gate: ^AXVI used; ^VIX fallback on {int(F['gate_fb'].sum())} days (no ^AXVI close in the 7 days before).",
         "", "## Days used (the session up to 16:25 must be >= 80% full, a next ASX day, a 250-day beta)", "",
         S.md(sk, 0), "", "## All versions (AP real cost)", "", S.md(rows[cols]), ""]
    vp = rows[rows.pickable]
    L += [f"Positive versions: p1 {(vp.sh_p1 > 0).sum()}/24, p2 {(vp.sh_p2 > 0).sum()}/24, p3 {(vp.sh_p3 > 0).sum()}/24, "
          f"all three {((vp.sh_p1 > 0) & (vp.sh_p2 > 0) & (vp.sh_p3 > 0)).sum()}/24.", ""]
    hv = []
    for h in (0, 1):
        r = vp[vp.hedge == h]
        hv.append({"hedge": ["off", "on"][h], "mean p1": r.sh_p1.mean(), "mean p2": r.sh_p2.mean(),
                   "mean p3": r.sh_p3.mean(), "mean all": r.sh_all.mean()})
    L += ["Hedged vs unhedged (mean Sharpe over the 12 versions each):", "", S.md(pd.DataFrame(hv)), ""]
    L += [f"## The p1 pick: {pk['name']}", "", f"Robust p1 {pk['robust']:.2f}; own p1 Sharpe {pk['sh_p1']:.2f} "
          f"(first screen 0.3: {'PASSES' if pk['sh_p1'] >= 0.3 else 'FAILS - dead'}).", ""]
    var = {"AP (main)": (t, "ap"), "mini SPI": (t, "mini"), "0.005%": (t, "bp05"), "0.02%": (t, "bp20"),
           "2x AP cost": (t, "2x"), "bad fills": (t, "bad"), "gross": (t, "gross")}
    ct = R.cost_table(var, dates)
    L += [S.md(ct), ""]
    bh = R.buy_hold(g)
    L += [f"Buy-and-hold ASX Sharpe: p1 {bh['p1']:.2f}, p2 {bh['p2']:.2f}, p3 {bh['p3']:.2f}.", "",
          "### Per year (AP)", "", S.md(S.per_year(t, dates)), "", "### Dollars on 1 contract", "",
          R.dollar_md(t, dates), ""]
    # beta share of the unhedged pnl
    un = rows[(rows.q == pk.q) & (rows.X == pk.X) & (rows.hedge == 0) & (rows.gate == pk.gate)].iloc[0]
    tu = tr[int(un.vid)]
    x_ = I.EXITS[int(pk.X)]
    esr = (F["es_x"][x_] / F["es0"] - 1)[tu.day.to_numpy()]
    ru = S.net(tu, "gross")
    okk = np.isfinite(esr)
    b = np.polyfit(esr[okk], ru[okk], 1)
    r2 = np.corrcoef(esr[okk], ru[okk])[0, 1] ** 2
    L += [f"- Unhedged twin ({un['name']}): regressing its gross trade return on the ES return over the same night: "
          f"slope {b[0]:.2f}, R2 {r2:.2f} (share of the variation that is just US beta); intercept "
          f"{b[1] * 1e4:.1f} bp a trade (the ASX-only part before costs).", ""]
    sd_ann = float(vp.sh_all.std())
    pl_txt = luck_p = None
    if pk["sh_p1"] >= 0.3 and n_placebo:
        pl = I.placebo(g, F, n=n_placebo)
        pl.to_csv(OUT / "placebo.csv", index=False)
        pr = pl[pl.vid == best].iloc[0]
        luck_p = float(pr.p_family)
        pl_txt = (f"random-day placebo, {n_placebo} draws, family-wise over the 24 versions: pick's all-period AP "
                  f"Sharpe {pr.real_sh_all:.2f}, single p {pr.p_single:.3f}, family-wise p {pr.p_family:.3f}.")
    lb, luck = R.luck_block(t, dates, 27, sd_ann, pl_txt)
    L += ["## Luck tests", "", lb, ""]
    rw = OUT / "random_walk.csv"
    if rw.exists():
        d = pd.read_csv(rw)
        L += [f"- Random walk: mean gross Sharpe {d.sh_gross.mean():.2f} over {len(d)} version-seeds; share > 0.5: "
              f"{(d.sh_gross > 0.5).mean():.1%}.", ""]
    vd, why = R.verdict(ct.iloc[0], ct.iloc[3], luck_p)
    L += ["## Verdict", "", f"**{vd}**" + (": " + "; ".join(why) if why else ""), ""]
    (OUT / "RESULTS_tables.md").write_text("\n".join(L))
    with open(D.SCR / "i13_final.pkl", "wb") as fh:
        pickle.dump({"rows": rows, "best": best, "ct": ct, "verdict": vd, "why": why, "luck": luck}, fh)
    print("\n".join(L))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
