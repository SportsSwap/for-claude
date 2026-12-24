"""Random-walk runs (luck test d): every t3 simulator on driftless synthetic minutes (lab_checks.random_walk_bars,
24h sessions) used as the ASX and as independent ES / NQ minutes. Gross results must show no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_data as D  # noqa: E402
import r8t3_stats as S  # noqa: E402
from r8t3_stats import lc  # noqa: E402

OUT = S.LAB / "results" / "research_bots" / "round8" / "t3"


def worlds(seed, n_days=1300):
    asx = lc.random_walk_bars(n_days, seed=seed, start="2013-01-07", session="24h", price0=5000.0)
    es = lc.random_walk_bars(n_days, seed=seed + 1000, start="2013-01-07", session="24h", price0=1500.0)
    nq = lc.random_walk_bars(n_days, seed=seed + 2000, start="2013-01-07", session="24h", price0=3000.0)
    return D.AsxGrid(asx), D.UsMinutes(es), D.UsMinutes(nq)


def run(idea, seeds=(1, 2, 3, 4, 5, 6)):
    rows = []
    for sd in seeds:
        g, es, nq = worlds(sd)
        if idea == 12:
            import r8t3_i12 as I
            F = I.features(g, es, nq)
            V = I.versions()
            for i, v in enumerate(V):
                t = I.run_version(v, F, g)
                rr = S.period_row(t, g.dates, "gross")
                rows.append({"seed": sd, "name": v["name"], "n": rr["n_all"], "sh_gross": rr["sh_all"],
                             "bp_gross": rr["bp_all"]})
        else:
            mod = __import__(f"r8t3_i{idea}")
            for name, t in mod.rw_runs(g, es):
                rr = S.period_row(t, g.dates, "gross")
                rows.append({"seed": sd, "name": name, "n": rr["n_all"], "sh_gross": rr["sh_all"],
                             "bp_gross": rr["bp_all"]})
    df = pd.DataFrame(rows)
    sub = {12: "i12_asx_after_us_night", 13: "i13_asx_close_flush", 14: "i14_asx_noise_area",
           15: "i15_asx_calendar"}[idea]
    df.to_csv(OUT / sub / "random_walk.csv", index=False)
    return df


if __name__ == "__main__":
    d = run(int(sys.argv[1]))
    print(d.groupby("seed").sh_gross.describe())
    print("share > 0.5:", (d.sh_gross > 0.5).mean(), "mean", d.sh_gross.mean())
