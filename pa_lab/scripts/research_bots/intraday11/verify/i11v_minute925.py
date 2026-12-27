"""When did the minutes 09:25-09:29 change character? Mean minute range against the calm minutes 09:20-09:24, per half-year, NQ and ES CFDs."""
import sys, datetime as dt, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import i11v_core as V
from lab.guard import unlock
g = V.load_grid()
with unlock("final_test"): z = np.load(V.SCR / "grid_es.npz"); e = {k: z[k] for k in z.files}
out = {}
for nm, G in (("NQ", g), ("ES", e)):
    r = G["h"] - G["l"]; base = np.nanmean(r[:, 80:85], 1)
    p = [f"{dt.date.fromordinal(int(d)).year}H{1 + (dt.date.fromordinal(int(d)).month > 6)}" for d in G["days"]]
    for m in range(85, 90): out[f"{nm} 09:{m-60}"] = pd.Series(r[:, m]).groupby(p).mean() / pd.Series(base).groupby(p).mean()
print(pd.DataFrame(out).round(2).to_string())
q = [f"{dt.date.fromordinal(int(d)).year}-{(dt.date.fromordinal(int(d)).month-1)//3+1}" for d in g["days"]]; r = g["h"] - g["l"]
s = pd.DataFrame({c: pd.Series(r[:, c + 0]).groupby(q).mean() / pd.Series(np.nanmean(r[:, 80:85], 1)).groupby(q).mean() for c in (85, 88)}).round(2)
print(s.loc["2020-1":"2022-4"].T.to_string())
