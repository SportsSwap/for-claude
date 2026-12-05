"""Round 7: family-wise (max over 48 picks) slot-shuffle test of the round-5 day-trading picks."""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402
import run_r5 as R5     # noqa: E402
import run_r6 as R6     # noqa: E402
NS = 1000


def picks():
    p = pd.read_csv(OUT / "picks_r5.csv")
    return p[p.tf.isin(["5m", "15m"])].reset_index(drop=True)


def worker(args):
    market, tf, seeds = args
    pk = picks(); pk = pk[(pk.market == market) & (pk.tf == tf)]
    d = R.make(market, "stock", tf)
    n1 = int(np.searchsorted(d.day, E.P2[0]))
    out = np.zeros((len(seeds), len(pk)))
    for i, sd in enumerate(seeds):
        s = R6.slot_shuffle(d, n1, len(d.c), np.random.default_rng(sd))
        for j, (_, r) in enumerate(pk.iterrows()):
            out[i, j] = R6.sharpe_part(s, r.family, json.loads(r.params), "oos")
    return market, tf, list(pk.index), out


def main():
    t0 = time.time()
    pk = picks()
    real = np.zeros(len(pk))
    for (mk, tf), g in pk.groupby(["market", "tf"]):
        d = R.make(mk, "stock", tf)
        for i, r in g.iterrows():
            real[i] = R6.sharpe_part(d, r.family, json.loads(r.params), "oos")
    pk["oos_real"] = real.round(3)
    print("real Sharpes ready", f"{time.time()-t0:.0f}s", flush=True)
    sims = np.full((NS, len(pk)), np.nan)
    tasks = []
    for mk in ("NQ", "ES"):
        for tf in ("5m", "15m"):
            for c in range(8):
                seeds = list(range(R.SEED + 50000 + c, R.SEED + 50000 + NS, 8))
                tasks.append((mk, tf, seeds))
    with Pool(4) as pool:
        results = pool.map(worker, tasks)          # ordered like tasks
    store = {}
    for mk, tf, cols, out in results:
        store.setdefault((mk, tf, tuple(cols)), []).append(out)
    for (mk, tf, cols), outs in store.items():
        sims[:, list(cols)] = np.vstack(outs)[:NS]   # independent shuffles per chart (conservative for the max)
    print(f"shuffles done {time.time()-t0:.0f}s", flush=True)
    mx = np.nanmax(sims, axis=1)
    pk["fw_p"] = [(1 + (mx >= v).sum()) / (1 + NS) for v in pk.oos_real]
    pk["single_p"] = [(1 + (sims[:, j] >= pk.oos_real[j]).sum()) / (1 + NS) for j in range(len(pk))]
    pk["survivor"] = pk.fw_p <= 0.05
    pk.sort_values("fw_p").to_csv(OUT / "round7.csv", index=False)
    print("max-of-48 shuffled: mean %.3f, 95%% %.3f, 99%% %.3f" % (mx.mean(), np.quantile(mx, 0.95), np.quantile(mx, 0.99)))
    print(pk.sort_values("fw_p")[["family", "market", "tf", "params", "oos_real", "single_p", "fw_p", "survivor"]].head(12).to_string())
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
