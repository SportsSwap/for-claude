"""Parts 3-5: holding at equal exposure, block bootstrap, timing vs sizing, robustness."""
import json
from mom4v_data import *
from mom4v_rules import *

m = minutes(); b = daily(m); c = close_series(b); vol = ewvol(c); y0 = b.index[0]
FC = {"M07": m07, "M06": m06}
KEYS = ("p1", "p2", "p3", "all", "usd_yr", "dd_usd", "dd_pct", "avg", "in_mkt", "chg")
def show(nm, s): print(f"{nm:46s}", {k: float(v) for k, v in summary(s).items() if k in KEYS})
hold = simulate(b, pd.Series(1.0, b.index)); show("hold 1 MNQ", hold)
R = {k: simulate(b, contracts(exposure(f(c), vol)).loc[y0:]) for k, f in FC.items()}

def boot(x, y, L, n=10000, seed=7):
    """Paired circular block bootstrap of Sharpe(x) - Sharpe(y): 95% interval, share of draws <= 0."""
    rng = np.random.default_rng(seed); x, y = np.asarray(x), np.asarray(y); N = len(x); nb = int(np.ceil(N / L)); out = []
    for _ in range(n // 500):
        idx = (rng.integers(0, N, (500, nb))[:, :, None] + np.arange(L)).reshape(500, -1)[:, :N] % N
        a, d = x[idx], y[idx]
        out.append((a.mean(1) / a.std(1, ddof=1) - d.mean(1) / d.std(1, ddof=1)) * np.sqrt(252))
    o = np.concatenate(out)
    return [round(float(v), 2) for v in (np.percentile(o, 2.5), np.percentile(o, 97.5), (o <= 0).mean())]

raw = (0.20 / vol).clip(0, 2)
def matched(avg):
    """vol sizing with no signal, exposure x k (cap 2, same rounding), k set so average contracts match."""
    lo, hi = 0.05, 5
    for _ in range(50):
        k = (lo + hi) / 2
        if simulate(b, contracts((0.20 / vol * k).clip(0, 2)).loc[y0:]).held.mean() < avg: lo = k
        else: hi = k
    return simulate(b, contracts((0.20 / vol * hi).clip(0, 2)).loc[y0:]), hi
VS = simulate(b, contracts(raw).loc[y0:]); show("vol sizing, no signal (0.20/vol, cap 2)", VS)
for k, s in R.items():
    print("\n=====", k); show(k, s)
    avg = s.held.mean()
    H = hold * avg; print(f"holding x {avg:.3f}: $/yr {H.usd.sum()/((b.index[-1]-y0).days/365.25):.0f} drop ${dd(H.usd):.0f} pct/yr {H.pct.sum()/((b.index[-1]-y0).days/365.25):.1f} drop {dd(H.pct):.1f}% ; rule pct/yr {s.pct.sum()/((b.index[-1]-y0).days/365.25):.1f} drop {dd(s.pct):.1f}%")
    mv, kk = matched(avg); show(f"vol sizing matched, k={kk:.3f}", mv)
    on = simulate(b, (contracts(exposure(FC[k](c), vol)) > 0).astype(float).loc[y0:]); show("signal only: 1 contract when rule is in", on)
    avgf = FC[k](c).loc[y0:].clip(lower=0).mean()
    cs = simulate(b, contracts((FC[k](c) / 10).clip(0, 2)).loc[y0:]); show("signal strength, no vol sizing", cs)
    for nm, z in (("holding", hold), ("vol sizing", VS), ("vol sizing matched", mv)):
        print(f" Sharpe gap vs {nm}: {sharpe(s.pct)-sharpe(z.pct):+.3f}", {L: boot(s.pct, z.pct, L) for L in (21, 63, 126)})
    for nm, z in (("vol sizing matched vs holding", mv), ("vol sizing vs holding", VS)):
        print(f" Sharpe gap {nm}: {sharpe(z.pct)-sharpe(hold.pct):+.3f}", boot(z.pct, hold.pct, 63))
    no22 = s.index.year != 2022
    print(" without 2022: rule", round(sharpe(s.pct[no22]), 2), "holding", round(sharpe(hold.pct[no22]), 2), "vol sizing", round(sharpe(VS.pct[no22]), 2))
    X = np.c_[np.ones(len(s)), VS.pct]; be, *_ = np.linalg.lstsq(X, s.pct.to_numpy(), rcond=None); e = s.pct - X @ be
    se = np.sqrt(e.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0]); print(f" regression on vol sizing: extra {be[0]*252:.1f}%/yr t {be[0]/se:.2f} beta {be[1]:.2f}")
    X = np.c_[np.ones(len(s)), hold.pct]; be, *_ = np.linalg.lstsq(X, s.pct.to_numpy(), rcond=None); e = s.pct - X @ be
    se = np.sqrt(e.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0]); print(f" regression on holding: extra {be[0]*252:.1f}%/yr t {be[0]/se:.2f} beta {be[1]:.2f}")

print("\n===== per-year $ (rule / holding / vol sizing)")
t = pd.DataFrame({**{k: s.usd for k, s in R.items()}, "hold": hold.usd, "vol": VS.usd}); print(t.groupby(t.index.year).sum().round(0).astype(int).to_string())
yrs = (b.index[-1] - y0).days / 365.25
for k, s in [*R.items(), ("hold", hold), ("vol", VS)]:
    r = []
    for q in (0.01, 0.05):
        n = int(np.ceil(q * len(s))); kp = s.pct.sort_values().index[:-n]; ku = np.sort(s.usd)[:-n]
        r.append((q, "Sharpe", round(sharpe(s.pct.loc[kp]), 2), "$/yr", round(ku.sum() / yrs)))
    mo = s.usd.groupby(s.index.to_period("M")).sum(); print(k, "without best days", r, "worst month", round(mo.min()))
print("\n===== robustness")
for k, f in FC.items():
    ex = exposure(f(c), vol)
    show(k + " base", R[k])
    show(k + " fill one day later", simulate(b, contracts(ex).loc[y0:], delay=1))
    for th in (0.4, 0.6): show(f"{k} round up from {th}", simulate(b, contracts(ex, th).loc[y0:]))
    for sp in (25, 50): show(f"{k} vol span {sp}", simulate(b, contracts(exposure(f(c), ewvol(c, sp))).loc[y0:]))
    for h in (17, 19):
        bb = daily(m, h); cc = close_series(bb)
        show(f"{k} day starts {h}:00", simulate(bb, contracts(exposure(f(cc), ewvol(cc))).loc[bb.index[0]:]))
    show(k + " 2x cost", simulate(b, contracts(ex).loc[y0:], half_rt=1.12))
    for w0 in ("1999-06-21", "2009-01-01"):
        cc = c[c.index >= w0]; show(f"{k} history from {w0}", simulate(b, contracts(exposure(f(cc), ewvol(cc))).loc[y0:]))
for h in (17, 19): bb = daily(m, h); show(f"hold, day starts {h}:00", simulate(bb, pd.Series(1.0, bb.index)))
show("hold filled (delay 1)", simulate(b, pd.Series(1.0, b.index), delay=1))
