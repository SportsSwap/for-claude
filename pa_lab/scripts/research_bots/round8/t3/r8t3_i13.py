"""Idea 13 - ASX closing-auction flush, one night, optional MES hedge (round8/t3/i13_asx_close_flush/DECLARATION.md).
24 versions (q x exit x hedge x gate) + 3 report-only every-day baselines."""
from __future__ import annotations

import itertools as it

import numpy as np
import pandas as pd

import r8t3_data as D
import r8t3_stats as S

AXES = {"D4": ["q", "X", "hedge", "gate"]}
EXITS = ["10:15", "12:00", "16:25"]


def stretch_gate(dates, vol: pd.DataFrame, fallback: pd.DataFrame, max_age=7):
    """True where the vol index's last close dated before d >= 1.05 x mean of its last 10 closes dated before d.
    Falls back to `fallback` (same rule) when vol has no close in the max_age days before d. Returns (gate, used_fb)."""
    def rule(df):
        dd = df.date.to_numpy().astype("datetime64[D]")
        c = df.close.to_numpy(float)
        sma = pd.Series(c).rolling(10).mean().to_numpy()
        k = np.searchsorted(dd, dates) - 1                       # last close dated before d
        kc = np.maximum(k, 0)
        ok = (k >= 0) & np.isfinite(sma[kc])
        return np.where(ok, c[kc] >= 1.05 * sma[kc], False), np.where(k >= 0, (dates - dd[kc]).astype(int), 999)
    g1, age = rule(vol)
    g2, _ = rule(fallback)
    fb = age > max_age
    return np.where(fb, g2, g1), fb


def features(g: D.AsxGrid, es: D.UsMinutes, axvi: pd.DataFrame, vix: pd.DataFrame) -> dict:
    nd = len(g)
    F = {}
    js = D.slot("16:25")
    F["P1625"] = p = g.P("16:25")
    hh = np.nanmax(g.H[:, :js], 1); ll = np.nanmin(g.L[:, :js], 1)
    rng = hh - ll
    F["ibs"] = np.where(rng > 0, (p - ll) / np.where(rng > 0, rng, 1), 0.5)
    F["down"] = p < g.prevC
    first = np.argmax(g.real, 1)
    frac = np.array([g.real[d, first[d]:js].mean() if first[d] < js else 0.0 for d in range(nd)])
    nxt = np.r_[np.arange(1, nd), -1]
    has_next = (nxt >= 0) & np.r_[~g.hole_before[1:], False]
    F["next"] = nxt
    ex = {}
    for x in EXITS:
        px = g.P(x)
        ex[x] = np.where(has_next, px[np.maximum(nxt, 0)], np.nan)
    F["exit_px"] = ex
    F["valid"] = (frac >= 0.8) & np.isfinite(p) & np.isfinite(g.prevC) & has_next & np.isfinite(ex["10:15"])
    # ES at the same instants
    t0 = g.utc_min("16:25")
    F["es0"] = es.price_at(t0)
    F["es_x"] = {}
    for x in EXITS:
        tx = g.utc_min(x)
        F["es_x"][x] = np.where(has_next, es.price_at(tx[np.maximum(nxt, 0)]), np.nan)
    F["hold"] = {x: np.where(has_next, (g.utc_min(x)[np.maximum(nxt, 0)] - t0), np.nan) for x in EXITS}
    y = np.log(ex["10:15"] / p); xr = np.log(F["es_x"]["10:15"] / F["es0"])
    beta = np.full(nd, np.nan)
    okw = np.isfinite(y) & np.isfinite(xr) & F["valid"]
    for d in range(nd):
        lo = max(0, d - 250)
        m = okw[lo:d]
        if m.sum() >= 100:
            xx, yy = xr[lo:d][m], y[lo:d][m]
            vx = xx.var()
            if vx > 0:
                beta[d] = np.clip(np.cov(xx, yy, bias=True)[0, 1] / vx, 0.3, 1.2)
    F["beta"] = beta
    F["gate"], F["gate_fb"] = stretch_gate(g.dates, axvi, vix)
    return F


def versions():
    V = []
    for iq, ix, ih, ig in it.product(range(2), range(3), range(2), range(2)):
        V.append(dict(family="D4", q=iq, X=ix, hedge=ih, gate=ig, pickable=True,
                      name=f"D4 IBS<{[0.15, 0.25][iq]}|X{EXITS[ix]}|hedge {['off', 'on'][ih]}|gate "
                           f"{['off', 'XVI'][ig]}"))
    for ix in range(3):
        V.append(dict(family="BASE", X=ix, hedge=0, gate=0, pickable=False,
                      name=f"BASE every day 16:25 -> next {EXITS[ix]}"))
    return V


def trades_for(days, x, hedge, F, g):
    x_ = EXITS[x]
    ep = F["P1625"][days]; xp = F["exit_px"][x_][days]
    e0, e1, b = F["es0"][days], F["es_x"][x_][days], F["beta"][days]
    if hedge:
        ok = np.isfinite(e0) & np.isfinite(e1) & np.isfinite(b)
        days, ep, xp, e0, e1, b = days[ok], ep[ok], xp[ok], e0[ok], e1[ok], b[ok]
        hr = -b * (e1 / e0 - 1); hc = b * S.MES_RT / e0; hb = b * 2 * S.MES_BAD / e0
    else:
        hr = hc = hb = None
    xday = F["next"][days]
    return S.make_trades(days, xday, np.ones(len(days)), ep, xp, hold=F["hold"][x_][days], hedge=hr, hcost=hc,
                         hbad=hb)


def signal_days(v, F):
    if v["family"] == "BASE":
        sel = F["valid"]
    else:
        q = [0.15, 0.25][v["q"]]
        sel = F["valid"] & (F["ibs"] < q) & F["down"]
        if v["gate"]:
            sel = sel & F["gate"]
    if v["hedge"]:
        sel = sel & np.isfinite(F["beta"])
    else:
        sel = sel & np.isfinite(F["beta"])     # same days for hedged and unhedged rows (beta needs 100 windows)
    return np.flatnonzero(sel)


def run_version(v, F, g):
    return trades_for(signal_days(v, F), v["X"], v["hedge"], F, g)


def run_all(g, F):
    V = versions()
    rows, trades = [], {}
    for i, v in enumerate(V):
        t = run_version(v, F, g)
        trades[i] = t
        r = {**v, "vid": i, **S.period_row(t, g.dates, "ap")}
        for c in ("mini", "bp20", "2x", "bad"):
            pr = S.period_row(t, g.dates, c)
            r.update({f"{c}_sh_{p}": pr[f"sh_{p}"] for p in ("p1", "p2", "p3", "all")})
        rows.append(r)
    return pd.DataFrame(rows), trades


def placebo(g, F, n=1000, seed=13):
    """Random-day placebo: each version's signal days moved to random valid days (with a beta) of the same year."""
    import lab_checks as lc
    V = versions()
    nd = len(g)
    elig_m = F["valid"] & np.isfinite(F["beta"])
    yr = g.year
    pools = {y: np.flatnonzero(elig_m & (yr == y)) for y in np.unique(yr)}
    # every-day outcome for the 6 (exit, hedge) configs, booked on the exit day
    alld = np.flatnonzero(elig_m)
    R, XD = {}, {}
    for x in range(3):
        for h in range(2):
            t = trades_for(alld, x, h, F, g)
            r = np.full(nd, np.nan); xd = np.full(nd, -1)
            r[t.day.to_numpy()] = S.net(t, "ap"); xd[t.day.to_numpy()] = t.xday.to_numpy()
            R[(x, h)], XD[(x, h)] = r, xd

    def stat(v, days):
        r = R[(v["X"], v["hedge"])][days]; xd = XD[(v["X"], v["hedge"])][days]
        ok = np.isfinite(r)
        pnl = np.zeros(nd)
        np.add.at(pnl, xd[ok], r[ok])
        return lc.sharpe(pnl)

    sig = [signal_days(v, F) for v in V]
    real = np.array([stat(v, s) for v, s in zip(V, sig)])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(V)))
    for b in range(n):
        for j, (v, s) in enumerate(zip(V, sig)):
            if v["family"] == "BASE":
                sims[b, j] = -np.inf           # every-day rule: left out of the family-wise max
                continue
            nd_ = np.empty(len(s), np.int64)
            for y in np.unique(yr[s]):
                m = yr[s] == y
                nd_[m] = rng.choice(pools[y], m.sum(), replace=m.sum() > len(pools[y]))
            sims[b, j] = stat(v, nd_)
    single, fam = lc.familywise_p(real, sims)
    return pd.DataFrame({"vid": range(len(V)), "name": [v["name"] for v in V], "real_sh_all": real,
                         "p_single": single, "p_family": fam})


def rw_runs(g, es):
    vix = pd.DataFrame({"date": pd.bdate_range("2012-01-02", "2026-12-31")})
    vix["close"] = 20 + np.random.default_rng(5).standard_normal(len(vix)).cumsum() * 0.1
    F = features(g, es, vix, vix)
    return [(v["name"], run_version(v, F, g)) for v in versions()]
