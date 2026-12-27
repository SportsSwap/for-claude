"""After my own results were fixed: run the tester's code beside mine on the shifted candles, find why two rows differ."""
import sys, datetime as dt, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1])); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import i11v_core as V
import i11a_core as K, i11a_rules as RU
g = V.load_grid(); G = K.load_grid(); print("same days", (g["days"] == G.days).all())
for s in (0, 1, 2, 3, 4):
    a = V.i17(g, shift=s)[0]; b = RU.i17(G, 5, 10, None, phase=s)
    m = a.merge(b, on="day", how="outer", suffixes=("", "_t"), indicator=True); x = m[m._merge == "both"]
    e = x[((x.entry - x.entry_t).abs() > 1e-6) | (x.side != x.side_t)]; q = x[((x.exit - x.exit_t).abs() > 1e-6) & ((x.entry - x.entry_t).abs() < 1e-6)]
    print("I17 shift", s, m._merge.value_counts().to_dict(), "entry/side differs", len(e), "exit differs", len(q))
    for r in m[m._merge != "both"].head(6).itertuples(): print("   only", "-", dt.date.fromordinal(int(r.day)), r.entry if r.entry == r.entry else r.entry_t, r.risk if r.risk == r.risk else r.risk_t)
    big = q.assign(d=(q.exit - q.exit_t).abs()).sort_values("d", ascending=False).head(3)
    for r in big.itertuples(): print("   exit", dt.date.fromordinal(int(r.day)), r.side, r.entry, r.exit, r.exit_t, r.why)
for s in (0, 1, 2, 3, 4):
    t = V.m01(g, shift=s)[0]; print("M01 candles", s, "min later", V.summary(g, t).sharpe.round(2).to_dict(), len(t))
t = V.m01(g, late=1)[0]; print("M01 1 min late", V.summary(g, t).sharpe.round(2).to_dict())
for bx in ((55, 85), (50, 90), (70, 90)):
    t = V.m01(g, box=bx)[0]; print("M01 box cols", bx, V.summary(g, t).sharpe.round(2).to_dict())
y14 = g["days"] >= V.o_(2014, 6, 1)
for n, f in (("M01", V.m01), ("I17", V.i17)):
    t = f(g)[0]; d = V.daily(g, t, V.pts(t)); print(n, "June 2014 - Apr 2019 only (after the patchy early data)", round(V.sharpe(d[y14 & (g["days"] < V.PER["U"][1])]), 2))
from scipy.stats import norm
yrs = 1673 / 252; print("SE of Sharpe: U", round((1496 / 252) ** -.5, 2), "seen", round(yrs ** -.5, 2))
mx = np.random.default_rng(0).normal(0, yrs ** -.5, (20000, 95)).max(1); print("best of 95 unrelated no-edge versions over the seen years: median Sharpe", round(np.median(mx), 2), "95th", round(np.quantile(mx, .95), 2), "P(>=1.38)", (mx >= 1.38).mean())
