"""Run idea 14 and write results/research_bots/round8/t3/i14_asx_noise_area/RESULTS_tables.md + CSVs."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_build as B  # noqa: E402
import r8t3_data as D  # noqa: E402
import r8t3_i14 as I  # noqa: E402
import r8t3_report as R  # noqa: E402
import r8t3_stats as S  # noqa: E402

OUT = S.LAB / "results" / "research_bots" / "round8" / "t3" / "i14_asx_noise_area"


def main(n_null=200):
    g = B.get("grid")
    px = I.make_px(g)
    rows, tr = I.run_all(g, px)
    rows, best = S.pick(rows, I.AXES)
    rows.to_csv(OUT / "all_versions.csv", index=False)
    dates = g.dates
    cols = ["name", "n_p1", "n_p2", "n_p3", "sh_p1", "sh_p2", "sh_p3", "sh_all", "bp_p1", "bp_p2", "bp_p3", "robust",
            "mini_sh_p1"]
    ax = D.load_yahoo("^AXJO"); ax = ax[ax.date >= "2013-01-07"]
    sk = []
    for y, n in ax.date.dt.year.value_counts().sort_index().items():
        sk.append({"year": y, "ASX days": int(n), "usable T16:25": int((px.valid["16:25"] & (g.year == y)).sum()),
                   "usable G5 (to 16:30)": int((px.valid["16:30"] & (g.year == y)).sum())})
    sk = pd.DataFrame(sk); sk["skipped (T16:25)"] = sk["ASX days"] - sk["usable T16:25"]
    L = ["# Idea 14 - ASX day-session noise area (D7) + early bird (G5) (R8-T3, run 2026-12-24)", "",
         "16 noise-area versions + 6 early-bird baselines, all pickable inside their own family. Main cost SPI AP 2.24 "
         "pts. Market orders at clock prices only: strict, touch and TradingView-way fills are identical.", "",
         "## Days used (window 10:10 - exit >= 80% full)", "", S.md(sk, 0), "", "## All versions (AP real cost)", "",
         S.md(rows[cols]), ""]
    for fam in ("D7", "G5"):
        r = rows[rows.family == fam]
        L += [f"{fam}: positive p1 {(r.sh_p1 > 0).sum()}/{len(r)}, p2 {(r.sh_p2 > 0).sum()}, p3 {(r.sh_p3 > 0).sum()}, "
              f"all three {((r.sh_p1 > 0) & (r.sh_p2 > 0) & (r.sh_p3 > 0)).sum()}.", ""]
    verdicts = {}
    for fam in ("D7", "G5"):
        r = rows[rows.family == fam]
        b = r.robust.idxmax()
        pk = rows.loc[b]; t = tr[b]
        var = {"AP (main)": (t, "ap"), "mini SPI": (t, "mini"), "0.005%": (t, "bp05"), "0.02%": (t, "bp20"),
               "2x AP cost": (t, "2x"), "bad fills": (t, "bad"), "gross": (t, "gross")}
        ct = R.cost_table(var, dates)
        pts = (t.side * (t.xp - t.ep)).to_numpy()
        L += [f"## {fam} p1 pick: {pk['name']}", "",
              f"Robust p1 {pk['robust']:.2f}; own p1 Sharpe {pk['sh_p1']:.2f} (first screen 0.3: "
              f"{'PASSES' if pk['sh_p1'] >= 0.3 else 'FAILS - dead'}).", "", S.md(ct), "",
              f"- Average trade before costs: {pts.mean():.2f} SPI points (cost 2.24 AP / 3.2 mini); "
              f"{len(t)} trades, median hold {np.median(t.hold):.0f} minutes.", ""]
        if fam == "D7":
            ec = t.entry_check.to_numpy()
            ch = np.isin(np.array(I.CHECKS)[ec], ["11:30", "12:00"])
            r_ = S.net(t, "ap")
            L += [f"- Entries at the 11:30/12:00 checks (China data hour): {ch.sum()} trades, {r_[ch].mean() * 1e4:.1f} bp"
                  f" net; other checks {(~ch).sum()} trades, {r_[~ch].mean() * 1e4:.1f} bp.",
                  f"- Buys {(t.side > 0).sum()} trades {r_[t.side > 0].mean() * 1e4:.1f} bp; sells {(t.side < 0).sum()} "
                  f"trades {r_[t.side < 0].mean() * 1e4:.1f} bp.", ""]
            both = rows[(rows.family == "D7") & (rows.m == pk.m) & (rows.N == pk.N) & (rows["T"] == pk["T"])
                        & (rows.side == 0)].iloc[0]
            tb = tr[int(both.vid)]
            key = lambda x: set(zip(x.day, x.ep.round(4)))
            rem = tb[[k not in key(t) for k in zip(tb.day, tb.ep.round(4))]]
            L += [f"- The 'with the overnight gap' filter removes {len(rem)} of {len(tb)} trades; removed trades "
                  f"{S.net(rem, 'ap').mean() * 1e4:.1f} bp net a trade, kept {r_.mean() * 1e4:.1f} bp.", ""]
        L += [f"### {fam} pick per year (AP)", "", S.md(S.per_year(t, dates)), "",
              f"### {fam} pick dollars on 1 contract", "", R.dollar_md(t, dates), ""]
        luck_p = None
        if pk["sh_p1"] >= 0.3 and n_null:
            pl = I.slot_null(g, n_null)
            pl.to_csv(OUT / "slot_shuffle.csv", index=False)
            luck_p = float(pl[pl.vid == b].p_family.iloc[0])
        vd, why = R.verdict(ct.iloc[0], ct.iloc[3], luck_p)
        verdicts[fam] = (pk["name"], vd, why, ct)
        L += [f"**{fam} verdict: {vd}**" + (": " + "; ".join(why) if why else ""), ""]
    rw = OUT / "random_walk.csv"
    if rw.exists():
        d = pd.read_csv(rw)
        L += [f"Random walk: mean gross Sharpe {d.sh_gross.mean():.2f} over {len(d)} version-seeds; share > 0.5: "
              f"{(d.sh_gross > 0.5).mean():.1%}.", ""]
    (OUT / "RESULTS_tables.md").write_text("\n".join(L))
    with open(D.SCR / "i14_final.pkl", "wb") as fh:
        pickle.dump({"rows": rows, "verdicts": verdicts}, fh)
    print("\n".join(L[-60:]))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
