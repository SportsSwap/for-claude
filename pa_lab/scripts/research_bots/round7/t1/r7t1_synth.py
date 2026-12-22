"""R7-T1 luck test (e): every version of all seven ideas on synthetic random-walk 24-hour minutes (no edge exists).
Writes results/research_bots/round7/t1/SYNTHETIC.md.

    python -I scripts/research_bots/round7/t1/r7t1_synth.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402

lc = rd.lc


def main(n_mk=8, days=1100):
    rows = []
    for s in range(n_mk):
        M = rd.synthetic_market(days, seed=1000 + s, warm=260)
        C = ri.Ctx(M)
        mu = np.log(M.P["pc"][-1] / M.P["pc"][0]) / len(M.P["pc"])
        for idea in ri.IDEAS:
            for p in ri.versions(idea):
                tab, sig = ri.build(C, p)
                tr = rd.trade_table(M, en.simulate(M.P, ri.to_requests(tab, sig, M.lab)), 1.12)
                if len(tr) < 5:
                    continue
                held = (tr.i_out - tr.i_in).to_numpy()
                ex = (tr.pts.to_numpy() / tr.px_in.to_numpy() - tr.side.to_numpy() * mu * held) * 1e4
                dg = rd.daily_pct(M, tr, tr.pts.to_numpy(float))[M.lab]
                dr = rd.daily_pct(M, tr, en.net_points(tr, 1.12))[M.lab]
                rows.append({"market": s, "idea": idea, "version": p["name"], "trades": len(tr),
                             "excess_bp": ex.mean(), "sh_gross": lc.sharpe(dg), "sh_real": lc.sharpe(dr)})
        print("market", s, len(rows), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(rd.SCR / "synthetic_versions.csv", index=False)
    per = df.groupby(["idea", "market"]).excess_bp.mean().groupby("idea")
    summ = pd.DataFrame({"versions x markets": df.groupby("idea").size(),
                         "mean excess bp/trade": df.groupby("idea").excess_bp.mean(),
                         "t over 8 markets": per.mean() / (per.std(ddof=1) / np.sqrt(n_mk)),
                         "share gross Sharpe > 0": df.groupby("idea").sh_gross.apply(lambda x: (x > 0).mean()),
                         "median Sharpe real cost": df.groupby("idea").sh_real.median(),
                         "best Sharpe real cost": df.groupby("idea").sh_real.max()}).reset_index()
    txt = ["# R7-T1 random-walk run (luck test e)", "",
           f"Every version of all seven ideas on {n_mk} synthetic driftless random-walk minute markets "
           f"(lab_checks.random_walk_bars, 24-hour weekdays, {days} days each, price ~10,000, 0.25 tick, sessions "
           "09:30-16:00 built the same way as the lab data; VIX/VXN values come from the real Yahoo dates and so carry "
           "no information about the walk). 'Excess' = gross return per trade less the walk's own realised drift over "
           "the bars held (otherwise a long-only rule just shows the walk's trend). t is over the 8 independent "
           "market means. No edge = excess near 0, |t| small, about half of the gross Sharpes positive, and real-cost "
           "Sharpes below zero.", "", rd.md(summ, 2), ""]
    (rd.OUT / "SYNTHETIC.md").write_text("\n".join(txt))
    print("\n".join(txt))


if __name__ == "__main__":
    main()
