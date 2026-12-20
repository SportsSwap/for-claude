"""R6-T1a luck test (e): every declared version of all five ideas on driftless tick-lattice random-walk minute paths
with independent random VIX / VIX3M series (no edge may appear).

    python -I scripts/research_bots/round6/t1a/r6t1a_synth.py
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1a_core as rc  # noqa: E402
import r6t1a_data as rd  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402


def fake_vol(dates, rng, base):
    lv = np.log(base) + pd.Series(rng.standard_normal(len(dates)) * 0.25).ewm(halflife=8).mean().to_numpy() * 3
    c = np.exp(lv); o = c * np.exp(rng.standard_normal(len(dates)) * 0.03)
    return pd.DataFrame({"date": dates, "open": o, "high": np.maximum(o, c) * 1.02, "low": np.minimum(o, c) * 0.98, "close": c})


def main(nser=8):
    rows = []
    acc = {i: [] for i in ri.IDEAS}
    for s in range(nser):
        d, P = rc.random_walk_path(2500, seed=900 + s)
        rng = np.random.default_rng(50 + s)
        vix = fake_vol(d.date, rng, 18.0); v3 = vix.copy()
        v3["close"] = vix.close.rolling(10, min_periods=1).mean() * 1.1; v3["open"] = v3.close
        F = ri.features(d, vix=vix, vix3m=v3, iv=vix.close.to_numpy())
        for idea in ri.IDEAS:
            for p in ri.versions(idea):
                tr, _ = ri.run_version(F, p, path=P)
                if len(tr):
                    acc[idea].append((tr.pts / tr.atr).to_numpy())
    for idea, a in acc.items():
        r = np.concatenate(a) if a else np.zeros(0)
        t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r))) if len(r) > 1 else np.nan
        rows.append({"idea": idea, "versions": len(ri.versions(idea)), "series": nser, "trades": len(r),
                     "avg_R_gross": float(r.mean()) if len(r) else np.nan, "t_naive": float(t)})
        print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    txt = ("# R6-T1a simulator on RANDOM-WALK minute paths (no edge may appear)\n\n"
           f"Generated {dt.date.today()}. {nser} driftless tick-lattice random walks x 2,500 days x 400 bars "
           "(r6t1a_core.random_walk_path) with random VIX/VIX3M; every declared version of every idea, no costs. "
           "avg R gross = points / ATR14 per trade, pooled over versions (versions overlap heavily, so the naive t "
           "overstates significance).\n\n" + rd.md(df, 4) + "\n")
    (rd.OUT / "SYNTHETIC.md").write_text(txt)


if __name__ == "__main__":
    main()
