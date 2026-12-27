"""POST HOC (found after the yearly table): Nasdaq began publishing opening-auction data at 09:25 instead of 09:28 on 17 May 2021.
Both rules before and after that outside date, by which 5-minute bar is used as the filter. % of the day's normal range, before costs."""
import sys, datetime as dt, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import i11v_core as V
g = V.load_grid(); D = V.o_(2021, 5, 17); days = g["days"]
s = np.nanmax(g["h"][:, 90:], 1) - np.nanmin(g["l"][:, 90:], 1); norm = pd.Series(s).shift(1).rolling(20, min_periods=10).mean().bfill().to_numpy()
for nm, f in (("M01", V.m01), ("I17", V.i17)):
    t = f(g, filt=False)[0]; ug = V.pts(t, 0) / norm[t.i] * 100; post = (t.day >= D).to_numpy()
    print(nm)
    for a in (60, 65, 70, 75, 80, 85):
        d = np.sign(g["c"][t.i, a + 4] - g["o"][t.i, a]); agree = d == t.side.to_numpy(); dis = d == -t.side.to_numpy(); r = []
        for p in (~post, post):
            A, B = ug[agree & p], ug[dis & p]; diff = A.mean() - B.mean(); se = np.hypot(A.std() / len(A) ** .5, B.std() / len(B) ** .5)
            q = np.zeros(len(days)); tt = t[agree]; q[tt.i] = (V.pts(tt) / tt.entry * 100); m = (days >= D) == p.any() if False else ((days >= D) if p is post else (days < D))
            r.append(f"agree {A.mean():5.2f} disagree {B.mean():5.2f} diff t {diff/se:5.2f}, net Sharpe of agree {V.sharpe(q[m]):5.2f}")
        print(f"  09:{a-60:02d} bar | before: {r[0]} | after: {r[1]}")
