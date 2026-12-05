"""Round 6: slot-shuffle test for the round-5 day-trading candidates (see DECLARATION_R6.md)."""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402
import run_r4 as R4     # noqa: E402
import run_r5 as R5     # noqa: E402
NS = 5000
CANDS = [("I2_supertrend", "NQ"), ("I4_dmi", "NQ"), ("I8_ichimoku", "NQ"), ("I8_ichimoku", "ES")]


def slot_shuffle(d, a, b, rng):
    """Bars a..b-1: each bar's moves replaced by those of the same time-of-day bar on a random day in a..b-1."""
    g = np.r_[0.0, np.log(d.o[1:] / d.c[:-1])]
    hh, ll, cc = np.log(d.h / d.o), np.log(d.l / d.o), np.log(d.c / d.o)
    idx = np.arange(len(d.c))
    seg_k = d.k[a:b]
    for kk in np.unique(seg_k):
        pool = a + np.flatnonzero(seg_k == kk)
        idx[pool] = rng.choice(pool, size=len(pool), replace=True)
    gg = g[idx].copy()
    first = np.flatnonzero(d.newday[a:b]) + a
    gg[first] = g[first]                         # each day keeps its own overnight gap
    s = object.__new__(E.Data); s.__dict__.update({k: v for k, v in d.__dict__.items() if not k.startswith("_")})
    o, h, l, c = d.o.copy(), d.h.copy(), d.l.copy(), d.c.copy()
    seg = np.arange(a, b)
    logc = np.log(d.c[a - 1]) + np.cumsum(gg[seg] + cc[idx[seg]])
    logo = logc - cc[idx[seg]]
    o[seg] = np.exp(logo); c[seg] = np.exp(logc); h[seg] = np.exp(logo + hh[idx[seg]]); l[seg] = np.exp(logo + ll[idx[seg]])
    h[seg] = np.maximum(h[seg], np.maximum(o[seg], c[seg])); l[seg] = np.minimum(l[seg], np.minimum(o[seg], c[seg]))
    s.o, s.h, s.l, s.c = o, h, l, c
    return s


def sharpe_part(d, fam, prm, which):
    pos, xpx = E.FAMILIES[fam][0](d, **prm)
    pnl, _ = E.run(d.c, np.asarray(pos, float), np.asarray(xpx, float), d.dayidx, len(d.udays), E.COSTS[0])
    return E.sharpe(pnl[(d.dper >= 1) if which == "oos" else (d.dper == 0)])


def worker(args):
    fam, market, params, seeds, which = args
    d = R.make(market, "stock", "15m")
    prm = json.loads(params)
    n1 = int(np.searchsorted(d.day, E.P2[0]))
    a, b = (n1, len(d.c)) if which == "oos" else (1, n1)
    return [sharpe_part(slot_shuffle(d, a, b, np.random.default_rng(sd)), fam, prm, which) for sd in seeds]


def main():
    t0 = time.time()
    p = pd.read_csv(OUT / "picks_r5.csv")
    rows = []
    for fam, mk in CANDS:
        r = p[(p.family == fam) & (p.market == mk) & (p.tf == "15m")].iloc[0]
        d = R.make(mk, "stock", "15m")
        prm = json.loads(r.params)
        out = {"family": fam, "market": mk, "params": r.params}
        for which, ns in (("oos", NS), ("p1", 1000)):
            real = sharpe_part(d, fam, prm, which)
            chunks = [[R.SEED + 7000 * k + s for s in range(k, ns, 4)] for k in range(4)]
            with Pool(4) as pool:
                sims = np.concatenate(pool.map(worker, [(fam, mk, r.params, c, which) for c in chunks]))
            pv = (1 + (sims >= real).sum()) / (1 + len(sims))
            out.update({f"{which}_real": round(real, 3), f"{which}_shuffled_mean": round(float(sims.mean()), 3),
                        f"{which}_shuffled_95": round(float(np.quantile(sims, 0.95)), 3), f"{which}_p": pv})
        out["survivor"] = out["oos_p"] <= 0.05 / len(CANDS)
        rows.append(out)
        print(f"{time.time()-t0:6.0f}s", out, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "round6.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
