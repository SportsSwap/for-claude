"""Round 5 stage (b): frozen-rule test on periods 2+3 for the round-5 candidates (see DECLARATION_R5.md)."""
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


def worker(args):
    fam, market, kind, tf, params, seeds = args
    d = R.make(market, kind, tf)
    prm = json.loads(params)
    n1 = int(np.searchsorted(d.day, E.P2[0]))
    out = []
    for sd in seeds:
        s = R4.permute_from(d, n1, R5.is_day(tf), np.random.default_rng(sd))
        for k in ("_sig", "_atr14", "_e200", "_warm"):
            s.__dict__.pop(k, None)
        out.append(R4.oos_sharpe(s, fam, prm))
    return out


def main():
    t0 = time.time()
    p = pd.read_csv(OUT / "picks_r5.csv")
    cand = p[p.holds & p.beats_bh]
    print(len(cand), "candidates", flush=True)
    res = []
    for _, r in cand.iterrows():
        d = R.make(r.market, r.kind, r.tf)
        real = R4.oos_sharpe(d, r.family, json.loads(r.params))
        chunks = [[R.SEED + 1000 * k + s for s in range(k, NS, 4)] for k in range(4)]
        with Pool(4) as pool:
            sims = np.concatenate(pool.map(worker, [(r.family, r.market, r.kind, r.tf, r.params, c) for c in chunks]))
        pv = (1 + (sims >= real).sum()) / (1 + len(sims))
        res.append({**r.to_dict(), "oos_sharpe": round(real, 3), "shuffle_mean": round(float(sims.mean()), 3), "oos_p": pv})
        print(f"{time.time()-t0:6.0f}s", r.family, r.market, r.kind, r.tf, r.params, "real", round(real, 3),
              "shuffled mean", round(float(sims.mean()), 3), "p", round(pv, 4), flush=True)
    out = pd.DataFrame(res)
    if len(out):
        out["bonferroni"] = 0.05 / len(out)
        out["survivor"] = out.oos_p <= out.bonferroni
    out.to_csv(OUT / "round5b.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
