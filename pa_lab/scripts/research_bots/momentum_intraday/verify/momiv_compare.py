"""Tester's grid_162.csv against verify_sample.csv (12) and verify_grid.csv (162)."""
from pathlib import Path
import numpy as np, pandas as pd
O = Path(__file__).resolve().parents[4] / "results" / "research_bots" / "momentum_intraday"
K = ["tf", "k", "z", "session", "filter", "dir"]
t = pd.read_csv(O / "grid_162.csv").rename(columns={"sess": "session", "filt": "filter", "sharpe_all": "sh_all", "n": "n_all"})
for f in ("verify_sample.csv", "verify_grid.csv"):
    j = pd.read_csv(O / f).merge(t, on=K, suffixes=("_v", "_t"))
    print(f, len(j))
    for p in ("p1", "p2", "p3", "all"):
        ds, dn = (j[f"sh_{p}_v"] - j[f"sh_{p}_t"]).abs(), (j[f"n_{p}_v"] - j[f"n_{p}_t"]).abs()
        print(f"  {p}: max Sharpe gap {ds.max():.4f}, versions with a different trade count {(dn > 0).sum()} (max {dn.max()})")
    if len(j) < 20:
        for _, r in j.iterrows():
            print("  ", *[r[x] for x in K], "|", *[f"{r[f'n_{p}_v']}/{r[f'n_{p}_t']} {r[f'sh_{p}_v']:.2f}/{r[f'sh_{p}_t']:.2f} |" for p in ("p1", "p2", "p3")])
