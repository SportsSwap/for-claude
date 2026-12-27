"""Step 3b: is the jump real? Results in units of the day's normal range (mean of the 20 prior sessions' high-low)."""
import sys, datetime as dt, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
import i11v_core as V
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
g = V.load_grid(); days = g["days"]; yrs = np.array([dt.date.fromordinal(int(d)).year for d in days])


def norm_of(g):
    s = np.nanmax(g["h"][:, 90:], 1) - np.nanmin(g["l"][:, 90:], 1)
    return pd.Series(s).shift(1).rolling(20, min_periods=10).mean().bfill().to_numpy()


norm = norm_of(g)
P = V.PER
rng = np.random.default_rng(0)
for nm, f in (("M01", V.m01), ("I17", V.i17)):
    t, _ = f(g); gross = V.pts(t, 0); net = V.pts(t); nr = norm[t.i]; y = yrs[t.i]
    ug, un = gross / nr * 100, net / nr * 100                       # % of the day's normal range
    df = pd.DataFrame({"y": y, "n": 1, "net$": net * 2, "gross %range": ug, "net %range": un, "cost %range": V.COST / nr * 100,
                       "gross R": gross / t.risk, "win%": (net > 0) * 100., "risk %range": t.risk / nr * 100, "buy": t.side > 0})
    a = df.groupby("y").agg({"n": "size", "net$": "sum", "gross %range": "mean", "net %range": "mean", "cost %range": "mean", "gross R": "mean",
                             "win%": "mean", "risk %range": "mean"})
    a["t(gross)"] = df.groupby("y")["gross %range"].apply(lambda x: x.mean() / x.std() * len(x) ** .5)
    dn = np.zeros(len(days)); dn[t.i] = un; a["Sharpe net, range units"] = [V.sharpe(dn[yrs == k]) for k in a.index]
    print(f"\n=== {nm}"); print(a.round(2).to_string())
    dg = np.zeros(len(days)); dg[t.i] = ug
    for k in ("U", "seen", "p1", "p2", "p3"):
        m = (days >= P[k][0]) & (days < P[k][1]); print(f"  {k}: Sharpe in range units, gross {V.sharpe(dg[m]):.2f} net {V.sharpe(dn[m]):.2f}", end="")
    print()
    mU, mS = (days < P["U"][1]), (days >= P["U"][1])
    s21 = mS & (yrs <= 2021); s22 = yrs >= 2022
    print(f"  May 2019-2021: gross {V.sharpe(dg[s21]):.2f} net {V.sharpe(dn[s21]):.2f} | 2022-2025: gross {V.sharpe(dg[s22]):.2f} net {V.sharpe(dn[s22]):.2f} | 2013-2021 net {V.sharpe(dn[~s22]):.2f}")
    # the same relative cost everywhere: seen years charged what U paid, and U charged what the seen years paid
    cU, cS = np.mean((V.COST / nr)[days[t.i] < P["U"][1]]) * 100, np.mean((V.COST / nr)[days[t.i] >= P["U"][1]]) * 100
    for lab, m, c in (("U at the seen years' cost", mU, cS), ("seen years at U's cost", mS, cU), ("2022-25 at U's cost", s22, cU)):
        z = np.zeros(len(days)); z[t.i] = ug - c; print(f"  {lab} ({c:.2f}% of range): {V.sharpe(z[m]):.2f}")
    A, B = ug[days[t.i] < P["U"][1]], ug[days[t.i] >= P["U"][1]]
    w = stats.ttest_ind(B, A, equal_var=False); se = np.hypot(A.std() / len(A) ** .5, B.std() / len(B) ** .5)
    print(f"  gross per trade, % of range: U {A.mean():.2f} (se {A.std()/len(A)**.5:.2f}), seen {B.mean():.2f} (se {B.std()/len(B)**.5:.2f}); difference p={w.pvalue:.3f}")
    # unknown break date: largest |t| over all splits (20% trimmed), against 2,000 random orders of the same trades
    def sup(x):
        n = len(x); k = np.arange(int(.2 * n), int(.8 * n)); cs = np.cumsum(x); m1 = cs[k - 1] / k; m2 = (cs[-1] - cs[k - 1]) / (n - k)
        z = np.abs(m2 - m1) / (x.std() * np.sqrt(1 / k + 1 / (n - k))); return z.max(), k[z.argmax()]
    s0, k0 = sup(ug); sims = [sup(rng.permutation(ug))[0] for _ in range(2000)]
    print(f"  best single break: {dt.date.fromordinal(int(t.day[k0]))}, |t| {s0:.2f}, p {np.mean(np.array(sims) >= s0):.3f}")

print("\n=== does any extra Dukascopy noise explain it? May 2019-2025 prices made as rough as 2013-14 before the open and to 09:35")
m = np.flatnonzero(days >= P["seen"][0]); u = np.flatnonzero(days < P["U"][1])
sig = np.nanstd(np.diff(np.log(g["c"][m][:, 59:90]), axis=1), axis=1)
base = {n: V.sharpe(V.daily(g, t, V.pts(t))[m]) for n, t in (("M01", V.m01(g)[0]), ("I17", V.i17(g)[0]))}
for lab, k, miss, step in (("bounce as 2014", .42, .03, 0), ("bounce twice that", .84, .03, 0), ("23% of pre-open minutes missing (2013)", 0, .23, 0),
                           ("prices rounded to 1/2000 of a % ... 0.02% steps", 0, 0, 2e-4)):
    out = {"M01": [], "I17": []}
    for r in range(20 if step == 0 else 1):
        h = {a: b.copy() for a, b in g.items()}
        s = np.s_[m[0]:, 60:95]
        e = [np.exp(rng.normal(0, 1, h["o"][s].shape) * k * sig[:, None]) for _ in range(2)]
        h["o"][s] *= e[0]; h["c"][s] *= e[1]
        h["h"][s] = np.fmax(h["h"][s], np.fmax(h["o"][s], h["c"][s])); h["l"][s] = np.fmin(h["l"][s], np.fmin(h["o"][s], h["c"][s]))
        if miss:
            z = rng.random((len(m), 30)) < miss
            for a in "ohlc": h[a][m[0]:, 60:90][z] = np.nan
        if step:
            for a in "ohlc": q = h["c"][m[0]:, [90]] * step; h[a][m[0]:] = np.round(h[a][m[0]:] / q) * q
        for n, f in (("M01", V.m01), ("I17", V.i17)):
            t, _ = f(h, rows=m); out[n].append(V.sharpe(V.daily(g, t, V.pts(t))[m]))
    print(f"  {lab}: " + "; ".join(f"{n} {np.mean(v):.2f} (sd {np.std(v):.2f}, was {base[n]:.2f})" for n, v in out.items()))

print("\n=== the market itself: after the 09:35 open, does price keep going the way of the first 5 minutes? (no stops, no costs)")
O, C = g["o"], g["c"]; d1 = np.sign(C[:, 94] - O[:, 90]); d0 = np.sign(C[:, 89] - O[:, 85])
rest = np.array([C[i, e - 1] for i, e in enumerate(g["end"])]) - O[:, 95]
r2 = rest / norm * 100; ok = np.isfinite(r2)
for lab, k in (("all days", ok), ("09:25 bar agrees", ok & (d0 == d1)), ("09:25 bar disagrees", ok & (d0 == -d1))):
    s = []
    for a, b in ((2013, 2018), (2019, 2021), (2022, 2025)):
        q = k & (yrs >= a) & (yrs <= b); x = (d1 * r2)[q]; s.append(f"{a}-{b}: {x.mean():6.2f}% of range (t {x.mean()/x.std()*len(x)**.5:5.2f}, n {len(x)})")
    print(f"  {lab:22s} " + " | ".join(s))
print("  share of up 09:25 bars / up first bars by year (bid-only drift would tilt it):")
print("  ", {int(y): (round(float((d0[yrs == y] > 0).mean()), 2), round(float((d1[yrs == y] > 0).mean()), 2)) for y in np.unique(yrs)})

print("\n=== same rules on the S&P 500 CFD (same provider; report only, cost 0.75 points)")
f = V.SCR / "grid_es.npz"
from lab.guard import unlock
if f.exists():
    with unlock("final_test"): z = np.load(f); e = {k: z[k] for k in z.files}
else:
    import r5m_data
    e = V.make_grid(r5m_data.load_minutes("USA500IDXUSD"), set(g["days"].tolist()) | set(g["dropped"].tolist())); np.savez(f, **e)
for nm, fn in (("M01", V.m01), ("I17", V.i17)):
    t, _ = fn(e)
    for c in (0, .75):
        q = V.daily(e, t, V.pts(t, c)); ey = np.array([dt.date.fromordinal(int(d)).year for d in e["days"]])
        print(" ", nm, "cost", c, {k: round(V.sharpe(q[(e["days"] >= a) & (e["days"] < b)]), 2) for k, (a, b) in P.items()}, "2022-25", round(V.sharpe(q[ey >= 2022]), 2), "2019.5-21", round(V.sharpe(q[(ey <= 2021) & (e["days"] >= P["seen"][0])]), 2))
