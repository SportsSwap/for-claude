"""Step 4: how fragile I17 (no average, 5-minute, 10R) is; step 5: the pass bar items I can recompute."""
import sys, warnings, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import i11v_core as V
pd.set_option("display.width", 220)
g = V.load_grid(); days = g["days"]; K = ["U", "seen", "p1", "p2", "p3", "all"]
def line(t, p=None):
    p = V.pts(t) if p is None else p; s = V.summary(g, t, p); return {**s.sharpe.round(2).to_dict(), "$/yr all": round(s.usd_yr["all"]), "n": len(t)}
R = {}
t, _ = V.i17(g); tv, _ = V.i17(g, "tv")
R["base strict"] = line(t); R["base TV"] = line(tv)
for s in (1, 2, 3, 4): R[f"candle from 09:3{s}"] = line(V.i17(g, shift=s)[0])
for s in (1, 2): R[f"+{s} tick a side"] = line(t, V.pts(t, xticks=s))
R["fill 1 min late"] = line(V.i17(g, late=1)[0])
R["fill 1 min late, TV"] = line(V.i17(g, "tv", late=1)[0])
R["15-minute candle"] = line(V.i17(g, tf=15)[0]); R["5R"] = line(V.i17(g, R=5)[0]); R["no target"] = line(V.i17(g, R=1e6)[0])
R["no 09:25 filter"] = line(V.i17(g, filt=False)[0])
p = V.pts(t); r = p / t.risk.to_numpy()
def drop_best(per):                                   # best 1% (by $) of the trades of each period, removed separately
    keep = np.ones(len(t), bool)
    for a, b in per:
        ix = np.flatnonzero((t.day >= a) & (t.day < b)); n = math.ceil(.01 * len(ix)); keep[ix[np.argsort(p[ix])[::-1][:n]]] = False
    return keep
k1 = drop_best([V.PER["all"]]); k3 = drop_best([V.PER[x] for x in ("p1", "p2", "p3")])
R["without best 1% (whole span)"] = line(t[k1], p[k1]); R["without best 1% (of each period)"] = line(t[k3], p[k3])
R["at 0.02% cost"] = line(t, V.pts(t, 0) - 2e-4 * t.entry.to_numpy())
R["at 0.02% cost, TV"] = line(tv, V.pts(tv, 0) - 2e-4 * tv.entry.to_numpy())
print(pd.DataFrame(R).T.to_string())
print("total $", round(2 * p.sum()), "without best 1%:", round(2 * p[k1].sum()), "(", int((~k1).sum()), "trades )  by period:",
      {k: round(2 * p[k3 & (t.day >= a).to_numpy() & (t.day < b).to_numpy()].sum()) for k, (a, b) in V.PER.items() if k in ("p1", "p2", "p3")})
print("trades by period", {k: int(((t.day >= a) & (t.day < b)).sum()) for k, (a, b) in V.PER.items()})
print("t of R per trade", round(r.mean() / r.std(ddof=1) * len(r) ** .5, 2), "| avg R", round(r.mean(), 3))
# mean of the four shifted candles + the base: what a trader who does not know the 'right' minute would expect
D = [V.daily(g, x, V.pts(x)) for x in [t] + [V.i17(g, shift=s)[0] for s in (1, 2, 3, 4)]]
print("five start minutes averaged:", {k: round(np.mean([V.sharpe(d[(days >= a) & (days < b)]) for d in D]), 2) for k, (a, b) in V.PER.items()})
# robust score on p1: own + neighbours one step away (average on/off is a grid dimension; those come from the tester's list)
own = {k: v["p1"] for k, v in R.items()}
nb = [own["base strict"], own["5R"], own["no target"], own["15-minute candle"]]
print("p1 score from my own four runs", np.round(np.mean(nb), 3), "| with the tester's 200-day-average neighbour 0.28:", np.round(np.mean(nb + [.28]), 3))

print("\nRandom direction, same days, same entry, same stop distance and 10R target, 1,000 draws")
for nm, tt, R_, md in (("I17", t, 10., "strict"), ("I17", tv, 10., "tv"), ("M01", V.m01(g)[0], 3., "strict")):
    both = []
    for s in (1, -1):
        x = []
        for q in tt.itertuples():
            e, _, why = V.run_trade(g, q.i, q.ecol, s, q.entry, q.entry - s * q.risk, q.entry + s * R_ * q.risk, md); x.append((s * (e - q.entry) - V.COST) / q.entry * 100)
        both.append(np.array(x))
    real = np.where(tt.side > 0, both[0], both[1]); assert np.allclose(real, V.pts(tt) / tt.entry * 100)
    rng = np.random.default_rng(7); ii = tt.i.to_numpy(); sims = {k: [] for k in K}; rl = {}
    M = {k: (days >= a) & (days < b) for k, (a, b) in V.PER.items()}
    def sh(v):
        d = np.zeros(len(days)); d[ii] = v; return {k: V.sharpe(d[M[k]]) for k in K}
    rl = sh(real)
    for _ in range(1000):
        s = sh(np.where(rng.random(len(ii)) < .5, both[0], both[1])); [sims[k].append(s[k]) for k in K]
    opp = sh(np.where(tt.side > 0, both[1], both[0]))
    print(nm, md, pd.DataFrame({k: {"real": rl[k], "random median": np.median(sims[k]), "random 95th": np.quantile(sims[k], .95),
          "p": (1 + sum(np.array(sims[k]) >= rl[k])) / 1001, "opposite side": opp[k]} for k in K}).round(3).to_string(), sep="\n")
    lng = sh(both[0]); print("   always long on the same days:", {k: round(v, 2) for k, v in lng.items()})
