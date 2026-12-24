"""Round 8 tester t2: filter-removed trades (CLAUDE.md item 6) for the idea 6 and 8 picks, and the random-walk table
for every simulator (all versions of ideas 6-11 on driftless random walks)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import numpy as np, pandas as pd  # noqa: E401,E402
import lab_checks as lc, r8t2_data as D, r8t2_engine as E, r8t2_ideas as I, r8t2_stats as S, r8t2_report as R  # noqa

W = D.W


def summ(G, t, label):
    PM = S.period_masks(G)
    sh = S.sharpes(G, t, "real", PM)
    nr = E.net(t) * 10
    tp = S.trade_period(G, t)
    return {"rows": label, "trades": len(nr), "n_p1/p2/p3": "/".join(str(int((tp == p).sum())) for p in ("p1", "p2", "p3")),
            "avg_usd": round(float(nr.mean()), 2) if len(nr) else np.nan, "win%": round(float((nr > 0).mean() * 100), 0) if len(nr) else np.nan,
            "sh_p1": round(sh["p1"], 2), "sh_p2": round(sh["p2"], 2), "sh_p3": round(sh["p3"], 2)}


def i6_filter(G):
    """The conditional pick's entry/exit (limit 0.25 ATR below the settle, target COMEX midpoint, else 03:00) on
    signal nights, on the nights the filter removes, and on every night."""
    z, ibs, cx = I.i6_comex_signal(G)
    nd = G["nd"]; wd = I.weekday(G); gd = I.gapdays(G)
    nxt_ok = np.r_[(gd[1:] == 1) | ((gd[1:] == 3) & (wd[1:] == 0)), False]
    lab = np.minimum(np.arange(nd) + 1, nd - 1)
    e18 = D.clock_idx(G, "18:00")[lab]; x3 = D.clock_idx(G, "02:59")[lab]; le = D.clock_idx(G, "02:54")[lab]
    atr_e = G["atr_prev"][lab]
    morn = I.cov(G, D.clock_idx(G, "02:00")[lab], D.clock_idx(G, "08:19")[lab]) >= 0.8
    base = nxt_ok & morn & (cx["cov"] >= 0.8) & ~np.isnan(atr_e) & (I.cov(G, e18, D.clock_idx(G, "07:59")[lab]) >= 0.8)
    mid = (cx["H"] + cx["L"]) / 2
    sig = (z <= -1.0) & (ibs < 0.25)
    rows = []
    for label, m in (("signal nights (the pick)", base & sig), ("nights the filter removes", base & ~sig & ~np.isnan(z)),
                     ("every night", base & ~np.isnan(z))):
        k = np.flatnonzero(m)
        sp = E.spec(len(k), kind=2, a=e18[k], b=le[k], lu=cx["S"][k] - 0.25 * atr_e[k], x=x3[k], tabs_l=mid[k])
        rows.append(summ(G, E.simulate(G, sp), label))
    return pd.DataFrame(rows)


def i8_filter(G):
    """The idea 8 pick on days its range-size rule keeps vs the days it skips (range wider than 1%)."""
    L = lambda h: D.clock_idx(G, h, D.LDN)
    a0, a1, xb = L("01:05"), L("04:05") - 1, L("18:59")
    ok = (a0 >= 0) & (a1 > a0) & (xb > a1)
    a0s, a1s, xbs = np.where(ok, a0, 0), np.where(ok, a1, 1), np.where(ok, xb, 2)
    hi, lo = I.window_hilo(G, a0s, a1s)
    fr = (hi - lo) / G["C"][a1s]
    good = ok & (I.cov(G, a0s, a1s) >= 0.8) & (I.cov(G, a1s + 1, xbs) >= 0.8) & (hi > lo)
    rows = []
    for label, m in (("kept (range <= 1%, the pick)", good & (fr <= 0.01)), ("skipped (range > 1%)", good & (fr > 0.01))):
        k = np.flatnonzero(m)
        sp = E.spec(len(k), kind=1, a=a1s[k] + 1, b=xbs[k] - 1, x=xbs[k], lu=hi[k], ls=lo[k], two=True, sdist=1e9, scap=0.01)
        rows.append(summ(G, E.simulate(G, sp), label))
    return pd.DataFrame(rows)


def rw_all(n_seeds=20):
    out = []
    for seed in range(n_seeds):
        m = lc.random_walk_bars(260, seed=700 + seed, start="2017-01-02", session="24h", price0=1500.0, sigma=0.0003)
        m = m[(m.ts_event.dt.tz_convert(D.NY).dt.hour != 17)].reset_index(drop=True)
        G = D.build_grid(m)
        ev = np.arange(20, G["nd"] - 5, 11)
        items = I.i6_versions(G) + I.i7_versions(G) + I.i8_versions(G) + I.i10_versions(G) + I.i11_versions(G, events=ev)
        for (v, _), t in zip(items, S.run_versions(G, items)):
            out.append(pd.DataFrame({"idea": v["idea"], "name": v["name"], "bp": E.gross(t) / t["ep"] * 1e4}))
        for v, t in I.i9_versions(G):
            out.append(pd.DataFrame({"idea": 9, "name": v["name"], "bp": E.gross(t) / t["ep"] * 1e4}))
    df = pd.concat(out)
    per_v = df.groupby(["idea", "name"]).bp.agg(["size", "mean", "std"]).reset_index()
    per_v["t"] = per_v["mean"] / (per_v["std"] / np.sqrt(per_v["size"]))
    per_i = per_v.groupby("idea").agg(versions=("name", "size"), trades=("size", "sum"), mean_bp=("mean", "mean"),
                                      max_t=("t", "max"), min_t=("t", "min"), share_t_over_2=("t", lambda x: float((x > 2).mean())))
    return per_v, per_i.reset_index()


if __name__ == "__main__":
    G = D.load_gold_grid()
    f6 = i6_filter(G); f8 = i8_filter(G)
    f6.to_csv(R.RES / "i06_night_hold" / "filter_removed.csv", index=False)
    f8.to_csv(R.RES / "i08_london_breakout" / "filter_removed.csv", index=False)
    print(f6.to_string()); print(f8.to_string())
    pv, pi = rw_all()
    pv.to_csv(R.RES / "random_walk_all_versions.csv", index=False)
    pi.to_csv(R.RES / "random_walk_summary.csv", index=False)
    print(pi.to_string())
