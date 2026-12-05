"""Round 4: out-of-sample timing test for the frozen picks (see DECLARATION_R4.md)."""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402
import run_r2 as R2     # noqa: E402,F401  (registers G families)
import run_r3 as R3     # noqa: E402
NS = 5000


def permute_from(d, n1, intraday, rng):
    """Shuffle bars from index n1 on (inside each day if intraday); bars before n1 stay real."""
    n = len(d.c)
    g = np.r_[0.0, np.log(d.o[1:] / d.c[:-1])]
    hh, ll, cc = np.log(d.h / d.o), np.log(d.l / d.o), np.log(d.c / d.o)
    tail = np.arange(n1, n)
    if intraday:
        key = rng.random(len(tail)); key[d.newday[n1:]] = -1.0
        idx = tail[np.lexsort((key, d.day[n1:]))]
    else:
        idx = n1 + rng.permutation(n - n1)
    s = object.__new__(E.Data); s.__dict__.update(d.__dict__)
    logc = np.log(d.c[n1 - 1]) + np.cumsum(g[idx] + cc[idx])
    logo = logc - cc[idx]
    o, h, l, c = d.o.copy(), d.h.copy(), d.l.copy(), d.c.copy()
    o[n1:] = np.exp(logo); c[n1:] = np.exp(logc); h[n1:] = np.exp(logo + hh[idx]); l[n1:] = np.exp(logo + ll[idx])
    h[n1:] = np.maximum(h[n1:], np.maximum(o[n1:], c[n1:])); l[n1:] = np.minimum(l[n1:], np.minimum(o[n1:], c[n1:]))
    s.o, s.h, s.l, s.c = o, h, l, c
    if d.tf == "5m":
        s.atrp = E.daily_atr_pct(s)
    return s


def oos_sharpe(d, fam, prm):
    pos, xpx = E.FAMILIES[fam][0](d, **prm)
    pnl, _ = E.run(d.c, np.asarray(pos, float), np.asarray(xpx, float), d.dayidx, len(d.udays), E.COSTS[0])
    return E.sharpe(pnl[d.dper >= 1])


def load_data(r):
    if r.family == "H4_preholiday":
        d = R3.daily_loose(r.market)
    else:
        d = R.make(r.market, r.kind, r.tf)
    if r.family.startswith("H"):
        evs = R3.event_days(); evs["HOL"] = R3.nyse_holidays(); d.ev = evs
    return d


def worker(args):
    r, seeds = args
    d = load_data(r)
    prm = json.loads(r.params)
    n1 = int(np.searchsorted(d.day, E.P2[0]))
    out = []
    for sd in seeds:
        rng = np.random.default_rng(sd)
        if r.family.startswith("H"):
            s = object.__new__(E.Data); s.__dict__.update(d.__dict__)
            fake = R3.placebo_ev(d, r.family, rng)
            s.ev = {k: np.r_[d.ev[k][d.ev[k] < E.P2[0]], fake[k][fake[k] >= E.P2[0]]] for k in d.ev}
        else:
            s = permute_from(d, n1, r.family in E.INTRADAY, rng)
        out.append(oos_sharpe(s, r.family, prm))
    return out


def main():
    t0 = time.time()
    p1 = pd.read_csv(OUT / "picks.csv"); p1["long_only"] = ~p1.params.str.contains('"ls"') & (p1.family != "F11_pairs") \
        & ~p1.family.isin(["F10_gap"])
    p1["beats_bh"] = ~p1.long_only | ((p1.p2_sharpe > p1.bh_p2) & (p1.p3_sharpe > p1.bh_p3))
    p2 = pd.read_csv(OUT / "picks_r2.csv"); p3 = pd.read_csv(OUT / "picks_r3.csv")
    allp = pd.concat([p1.assign(round=1), p2.assign(round=2), p3.assign(round=3)], ignore_index=True)
    cand = allp[allp.holds & allp.beats_bh].copy()
    cand = cand[cand.family != "F11_pairs"]          # pairs would need a joint shuffle; none expected
    print(len(cand), "candidates", flush=True)
    print(cand[["round", "family", "market", "kind", "tf", "params", "p2_sharpe", "p3_sharpe"]].to_string(), flush=True)
    res = []
    for _, r in cand.iterrows():
        d = load_data(r)
        real = oos_sharpe(d, r.family, json.loads(r.params))
        chunks = [list(range(i, NS, 4)) for i in range(4)]
        chunks = [[R.SEED + 1000 * k + s for s in c] for k, c in enumerate(chunks)]
        with Pool(4) as pool:
            sims = np.concatenate(pool.map(worker, [(r, c) for c in chunks]))
        p = (1 + (sims >= real).sum()) / (1 + len(sims))
        res.append({**r.to_dict(), "oos_sharpe": round(real, 3), "shuffle_mean": round(float(sims.mean()), 3),
                    "shuffle_95": round(float(np.quantile(sims, 0.95)), 3), "oos_p": p})
        print(f"{time.time()-t0:6.0f}s", r.family, r.market, r.kind, r.tf, r.params, "real", round(real, 3),
              "shuffled mean", round(float(sims.mean()), 3), "p", round(p, 4), flush=True)
    out = pd.DataFrame(res)
    out["bonferroni"] = 0.05 / max(len(out), 1)
    out["survivor"] = out.oos_p <= out.bonferroni
    out.to_csv(OUT / "round4.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
