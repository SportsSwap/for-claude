"""Strategy search round 1 (see DECLARATION.md). Run from pa_lab with LAB_UNLOCK=final_test."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E   # noqa: E402
import bars as B     # noqa: E402

NPERM = 200
SEED = 20220103


def make(market, kind, tf):
    d = E.Data(B.load(market, kind, tf), kind, tf)
    if tf == "5m":
        d.atrp = E.daily_atr_pct(d)
    return d


def bh(d):
    pos = np.ones(len(d.c)); pos[-1] = 0
    pnl, _ = E.run(d.c, pos, E.nanx(len(d.c)), d.dayidx, len(d.udays), 0.0)
    return [E.pstats(pnl, d.dper, p)[1] for p in range(3)]


def rows_for(d, fam, market, extra=None):
    rows = []
    res = {c: E.search(d, fam, c) for c in E.COSTS}
    sc, _ = E.robust_scores(res[E.COSTS[0]], d.dper, 0)
    for cost, rr in res.items():
        for prm, ix, pnl, tr, ex in rr:
            row = {"family": fam, "market": market, "kind": d.kind, "tf": d.tf, "params": json.dumps(prm), "cost": cost,
                   "robust_p1": round(sc[ix], 3), "exposure": round(ex, 3), "trades_all": tr}
            for p in range(3):
                s_, sh_, dd_ = E.pstats(pnl, d.dper, p)
                row.update({f"p{p+1}_sum": s_, f"p{p+1}_sharpe": sh_, f"p{p+1}_dd": dd_})
            if extra:
                row.update(extra)
            rows.append(row)
    return rows


def permute(d, intraday, rng):
    """Shuffle bars of a period-1 Data (inside each day if intraday) and rebuild prices."""
    n = len(d.c)
    g = np.r_[0.0, np.log(d.o[1:] / d.c[:-1])]
    hh, ll, cc = np.log(d.h / d.o), np.log(d.l / d.o), np.log(d.c / d.o)
    if intraday:
        key = rng.random(n); key[d.newday] = -1.0
        idx = np.lexsort((key, d.day))
    else:
        idx = np.r_[0, 1 + rng.permutation(n - 1)]
    g2, h2, l2, c2 = g[idx], hh[idx], ll[idx], cc[idx]
    g2[0] = 0.0
    logc = np.log(d.c[0]) + np.cumsum(g2 + c2) - c2[0]
    logo = logc - c2
    s = object.__new__(E.Data)
    s.__dict__.update(d.__dict__)
    s.o = np.exp(logo); s.c = np.exp(logc); s.h = np.exp(logo + h2); s.l = np.exp(logo + l2)
    s.h = np.maximum(s.h, np.maximum(s.o, s.c)); s.l = np.minimum(s.l, np.minimum(s.o, s.c))
    if d.tf == "5m":
        s.atrp = E.daily_atr_pct(s)
    return s


def best_robust(d, fam):
    res = E.search(d, fam, E.COSTS[0])
    sc, _ = E.robust_scores(res, d.dper, 0)
    return max(sc.values())


def perm_test(d, fam, real, intraday):
    rng = np.random.default_rng(SEED)
    d1 = d.slice_p1()
    if d.tf == "5m":
        d1.atrp = E.daily_atr_pct(d1)
    ge = 0
    for i in range(NPERM):
        if best_robust(permute(d1, intraday, rng), fam) >= real:
            ge += 1
    return (ge + 1) / (NPERM + 1)


def pairs_rows(kind, tf):
    """F11: NQ vs ES spread, z-score fade, costs on both legs."""
    a, b = B.load("NQ", kind, tf), B.load("ES", kind, tf)
    m = a.merge(b, on=["day", "k"], suffixes=("_n", "_e"))
    d = E.Data(m.rename(columns={"o_n": "o", "h_n": "h", "l_n": "l", "c_n": "c"}), kind, tf)
    ln, le = np.log(m["c_n"].to_numpy()), np.log(m["c_e"].to_numpy())
    rn, re = np.r_[0, np.diff(m["c_n"].to_numpy()) / m["c_n"].to_numpy()[:-1]], np.r_[0, np.diff(m["c_e"].to_numpy()) / m["c_e"].to_numpy()[:-1]]
    cov = pd.Series(ln).rolling(250).cov(pd.Series(le)); var = pd.Series(le).rolling(250).var()
    beta = (cov / var).to_numpy()
    spread = ln - beta * le
    rows = []
    res = {}
    for cost in E.COSTS:
        res[cost] = []
        for ni, n in enumerate([20, 50, 100]):
            for ki, k in enumerate([1.5, 2.0, 2.5]):
                # z of the spread using today's beta on the last n bars
                z = np.full(len(ln), np.nan)
                sp = pd.Series(spread)
                mu = sp.rolling(n).mean().to_numpy(); sd = sp.rolling(n).std().to_numpy()
                z = (spread - mu) / sd
                with np.errstate(invalid="ignore"):
                    pos = E.state_enter_exit(len(z), z < -k, z >= 0, z > k, z <= 0)
                pos[np.isnan(z)] = 0
                pnl = np.zeros(len(d.udays))
                bprev = np.r_[np.nan, beta[:-1]]
                r = np.r_[0, pos[:-1]] * (rn - np.nan_to_num(bprev) * re) * 100
                ch = np.abs(np.diff(np.r_[0, pos])) * cost / 2 * (1 + np.abs(np.nan_to_num(beta))) * 100
                np.add.at(pnl, d.dayidx, r - ch)
                res[cost].append(({"n": n, "k": k}, (ni, ki), pnl, int((np.diff(np.r_[0, pos]) != 0).sum() // 2), float((pos != 0).mean())))
    sc, _ = E.robust_scores(res[E.COSTS[0]], d.dper, 0)
    for cost, rr in res.items():
        for prm, ix, pnl, tr, ex in rr:
            row = {"family": "F11_pairs", "market": "NQ-ES", "kind": kind, "tf": tf, "params": json.dumps(prm), "cost": cost,
                   "robust_p1": round(sc[ix], 3), "exposure": round(ex, 3), "trades_all": tr}
            for p in range(3):
                s_, sh_, dd_ = E.pstats(pnl, d.dper, p)
                row.update({f"p{p+1}_sum": s_, f"p{p+1}_sharpe": sh_, f"p{p+1}_dd": dd_})
            rows.append(row)
    return rows


def main():
    t0 = time.time()
    rows = []
    bhs = {}
    for market in ("NQ", "ES"):
        for fam, where in E.WHERE.items():
            for kind, tf in where:
                d = make(market, kind, tf)
                key = (market, kind, tf)
                if key not in bhs:
                    bhs[key] = bh(d)
                rows += rows_for(d, fam, market, {"bh_p1": bhs[key][0], "bh_p2": bhs[key][1], "bh_p3": bhs[key][2]})
                print(f"{time.time()-t0:6.0f}s", market, fam, kind, tf, flush=True)
    for kind in ("fut", "stock"):
        for tf in ("1h", "1D"):
            rows += pairs_rows(kind, tf)
            print("pairs", kind, tf, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "all_versions.csv", index=False)
    lo = df[df.cost == E.COSTS[0]]
    picks = lo.sort_values("robust_p1").groupby(["family", "market", "kind", "tf"]).tail(1).copy()
    picks["holds"] = (picks.p2_sum > 0) & (picks.p3_sum > 0) & (picks.p2_sharpe >= 0.5) & (picks.p3_sharpe >= 0.5)
    picks["perm_p"] = np.nan
    for i, r in picks[picks.holds].iterrows():
        if r.family == "F11_pairs":
            continue
        d = make(r.market, r.kind, r.tf)
        picks.loc[i, "perm_p"] = perm_test(d, r.family, r.robust_p1, r.family in E.INTRADAY)
        print("perm", r.family, r.market, r.kind, r.tf, picks.loc[i, "perm_p"], flush=True)
    picks.to_csv(OUT / "picks.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
