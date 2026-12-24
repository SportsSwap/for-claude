"""Verifier r8v2: robustness, cost, spread and random-walk checks on the independent re-implementation
(r8v2_london_bo). Neighbouring windows / exit times other than 16:55 and 19:00 were NOT declared by the tester: they
are verifier sensitivity checks only, never used to pick anything."""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8v2_london_bo as V  # noqa: E402

OUT = V.LAB / "results/research_bots/round8/t2/i08_london_breakout"


def line(T, g, cost=V.RT):
    r = V.report(T, g, cost)
    return {"p1": r["p1"]["sharpe"], "p2": r["p2"]["sharpe"], "p3": r["p3"]["sharpe"], "all": r["all"]["sharpe"],
            "n": r["all"]["n"], "n_p1/p2/p3": f'{r["p1"]["n"]}/{r["p2"]["n"]}/{r["p3"]["n"]}',
            "usd_year": r["all"]["usd_year"], "usd_trade": r["all"]["usd_trade"]}


def random_walk(m, seed):
    """Driftless random walk in log price on the real timestamps; per-minute sd = the real year's sd of minute
    close-to-close log returns (|r| < 1%); open = previous close; the minute's high / low are drawn from the exact
    Brownian-bridge max / min between open and close (continuous path, so a touch fill at the level is exact).
    (A first version built bars from 6 discrete sub-steps: the jump over a level inside a bar then fills stops at the
    level, a ~0.1 pt free gift per fill - that artefact gave +0.2 pts a trade gross; the bridge removes it.)"""
    rng = np.random.default_rng(seed)
    ts = pd.DatetimeIndex(m.ts_event)
    lc = np.log(m.close.to_numpy(float))
    r = np.r_[0.0, np.diff(lc)]
    yr = ts.year.to_numpy()
    sd = np.zeros(len(r))
    for y in np.unique(yr):
        k = yr == y
        rr = r[k]
        sd[k] = np.std(rr[np.abs(rr) < 0.01])
    close = np.cumsum(rng.standard_normal(len(r)) * sd)
    openl = np.r_[0.0, close[:-1]]
    d = close - openl
    u1, u2 = rng.random(len(r)), rng.random(len(r))
    hi = (openl + close + np.sqrt(d * d - 2 * sd * sd * np.log(u1))) / 2
    lo = (openl + close - np.sqrt(d * d - 2 * sd * sd * np.log(u2))) / 2
    p0 = m.close.iloc[0]
    f = lambda x: p0 * np.exp(x)
    return pd.DataFrame({"ts_event": m.ts_event, "open": f(openl), "high": f(hi), "low": f(lo), "close": f(close),
                         "volume": 1.0})


def main():
    m = V.load()
    with open(V.SCR / "prep.pkl", "rb") as f:
        A = pickle.load(f)
    g = A["gdays"]
    T = V.trades(A)
    res = {}
    # ---- 3. reproduction
    res["pick"] = V.report(T, g)
    # ---- costs / spread
    c = {}
    for name, cost in (("real 0.324", V.RT), ("no cost", 0.0), ("+0.2 spread (0.524)", V.RT + 0.2),
                       ("+0.4 spread (0.724)", V.RT + 0.4), ("+0.6 (0.924)", V.RT + 0.6), ("2x real (0.648)", 2 * V.RT)):
        c[name] = line(T, g, cost)
    s = V.daily(T.assign(gross=T.gross - (0.00005 * T.ep - V.RT)), g, V.RT)   # 0.005% of price
    s2 = V.daily(T.assign(gross=T.gross - (0.0002 * T.ep - V.RT)), g, V.RT)   # 0.02% of price
    for nm, ss in (("0.005% of price", s), ("0.02% of price", s2)):
        c[nm] = {p: round(V.sharpe(ss[(ss.index >= a) & (ss.index <= b)]), 2) for p, (a, b) in V.PERIODS.items()}
    be = T.gross.mean()
    c["break-even round-trip cost (pts)"] = round(float(be), 3)
    for p, (a, b) in V.PERIODS.items():
        k = (T.day >= a) & (T.day <= b)
        c[f"break-even cost {p} (pts)"] = round(float(T.gross[k].mean()), 3)
    res["costs"] = c
    # ---- per year
    net = (T.gross - V.RT) * V.USD
    yrs = T.day.dt.year
    res["per_year_usd"] = {int(y): round(float(v), 0) for y, v in net.groupby(yrs).sum().items()}
    res["per_year_usd_plus0.4"] = {int(y): round(float(v), 0) for y, v in
                                   ((T.gross - V.RT - 0.4) * V.USD).groupby(yrs).sum().items()}
    # ---- best trades removed
    o = np.sort(net.to_numpy())[::-1]
    res["total_usd"] = round(float(o.sum()), 0)
    for q in (0.01, 0.05):
        kq = int(round(q * len(o)))
        res[f"total_usd_without_best_{int(q*100)}pct ({kq} trades)"] = round(float(o[kq:].sum()), 0)
    # ---- buys / sells
    res["buys_sells"] = {nm: {"n": int((T.side == sd).sum()), "usd": round(float(net[T.side == sd].sum()), 0),
                              **{p: line(T[T.side == sd], g)[p] for p in ("p1", "p2", "p3")}}
                         for nm, sd in (("buys", 1), ("sells", -1))}
    # ---- first vs second trade of the day
    T["nth"] = T.groupby("ld").cumcount()
    res["first_vs_second_trade"] = {f"trade {k+1}": {"n": int((T.nth == k).sum()), "usd": round(float(net[T.nth == k].sum()), 0),
                                                     "usd_trade": round(float(net[T.nth == k].mean()), 2)}
                                    for k in (0, 1)}
    res["exits"] = {"stop": int(T.stopx.sum()), "time": int((T.stopx == 0).sum())}
    # ---- t-test
    pct = (T.gross - V.RT) / T.ep
    t, p = stats.ttest_1samp(pct, 0.0)
    res["t_test"] = {"t": round(float(t), 2), "p": float(p), "bonf40": min(1.0, float(p) * 40)}
    # ---- fill-order / rule variants
    var = {}
    var["both-touch bars"] = T.attrs["nboth"]
    var["far side first when both touched"] = line(V.trades(A, both="far"), g)
    var["one trade a day (no second trade)"] = line(V.trades(A, two=False), g)
    res["variants"] = var
    # ---- neighbours (verifier sensitivity, not declared)
    nb = {}
    for r0, r1 in (("00:05", "03:05"), ("01:05", "04:05"), ("02:05", "05:05"), ("00:05", "04:05"), ("01:05", "05:05")):
        for xt in ("16:55", "17:00", "18:00", "19:00", "20:00"):
            nb[f"{r0}-{r1} exit {xt}"] = line(V.trades(A, r0=r0, r1=r1, xt=xt), g)
    res["neighbours"] = nb
    print(json.dumps(res, indent=1, default=str))
    # ---- random walk
    rw = []
    for seed in range(20):
        mr = random_walk(m, seed)
        Ar = V.prep(mr)
        Tr = V.trades(Ar)
        r = V.report(Tr, Ar["gdays"])
        rg = V.report(Tr, Ar["gdays"], 0.0)
        rw.append({"seed": seed, "n": len(Tr), "gross_pts_trade": round(float(Tr.gross.mean()), 4),
                   "gross_t": round(float(stats.ttest_1samp(Tr.gross / Tr.ep, 0).statistic), 2),
                   "sh_gross_all": rg["all"]["sharpe"], "sh_real_p1": r["p1"]["sharpe"], "sh_real_p2": r["p2"]["sharpe"],
                   "sh_real_p3": r["p3"]["sharpe"], "sh_real_all": r["all"]["sharpe"]})
        print(rw[-1], flush=True)
    rwd = pd.DataFrame(rw)
    res["random_walk"] = {"seeds": rw, "mean": rwd.mean(numeric_only=True).round(3).to_dict()}
    print(res["random_walk"]["mean"])
    (OUT / "verify_r8v2.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
