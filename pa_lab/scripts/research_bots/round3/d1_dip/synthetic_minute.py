"""R3-D1: the minute-path simulator on random-walk 1-minute bars (lab_checks.random_walk_bars, 24h): no edge may appear.

    python -I scripts/research_bots/round3/d1_dip/synthetic_minute.py
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import d1ideas as ide  # noqa: E402
import d1minute as mn  # noqa: E402

rows = []
paths = []
for s in range(4):
    m = dl.lc.random_walk_bars(1500, seed=40 + s, start="2010-01-04", session="24h")[["ts_event", "open", "high", "low", "close"]]
    d, P = mn.daily_and_path(m, tick=None)
    iv = 20 + np.abs(np.cumsum(np.random.default_rng(90 + s).standard_normal(len(d))) * 0.3)
    paths.append((ide.features(d, iv=iv), {"po": P["po"], "ph": P["ph"], "pl": P["pl"], "seg": P["seg"]}, len(d)))
for idea in ide.IDEAS:
    vs = ide.versions(idea)[::5]
    acc = []
    for F, path, n in paths:
        acc.append(dl.eval_versions(F, vs, np.ones(n, bool), path=path))
    r = pd.concat(acc)
    w = (r.avg_R_gross.fillna(0) * r.trades).sum() / r.trades.sum()
    rows.append({"idea": idea, "versions": len(vs), "series": len(paths), "trades": int(r.trades.sum()), "pooled_avg_R_gross": w,
                 "versions_x_series_positive_share": float((r.avg_R_gross > 0).mean())})
    print(rows[-1], flush=True)
txt = ("# R3-D1 minute-path simulator on RANDOM-WALK minutes (no edge may appear)\n\n"
       f"Generated {dt.date.today().isoformat()}. lab_checks.random_walk_bars (driftless, 24h), 4 series x 1,500 weekdays, "
       "daily bars 09:30-15:59 NY, stops/targets on the minute path, every 5th declared version of each idea, no costs.\n\n"
       + dl.md(pd.DataFrame(rows), 4) + "\n")
(dl.OUT / "synthetic_minute.md").write_text(txt)
