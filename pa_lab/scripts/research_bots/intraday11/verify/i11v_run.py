"""Step 1: headline numbers of both rules, both fill counts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import i11v_core as V
pd.set_option("display.width", 200)
g = V.load_grid()
import datetime as dt
print("days", len(g["days"]), "dropped", len(g["dropped"]), "half", int((g["end"] < V.NC).sum()), dt.date.fromordinal(int(g["days"][-1])))
for nm, f in (("M01", V.m01), ("I17", V.i17)):
    for mode in ("strict", "tv"):
        t, s = f(g, mode)
        print("\n", nm, mode, s, t.why.value_counts().to_dict()); print(V.summary(g, t).round(3).to_string())
        t.to_csv(V.SCR / f"{nm}_{mode}.csv", index=False)
