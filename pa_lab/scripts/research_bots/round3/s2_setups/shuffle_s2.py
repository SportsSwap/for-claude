"""R3-S2 slot-shuffle luck test (COMMON_RULES.md): minute bars of p2+p3 get the moves of random same-minute-of-day
bars (lab_checks.slot_shuffle, each day keeps its first gap); the whole declared grid of an idea is re-run and the
p2+p3 real-cost Sharpe of every version is stored. Family-wise p = share of shuffles whose max over versions >= the
pick's real value. Data from 80 session days before p2 are kept unshuffled as indicator warm-up.

    LAB_UNLOCK=final_test ../../../../.venv/bin/python -I shuffle_s2.py <idea> <first seed> <last seed excl> [real]
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402

import run_s2 as R  # noqa: E402
import s2_grid as G  # noqa: E402

lc = R.lc
SYM = "USATECHIDXUSD"
WARM_DAYS = 80


def oos_slice():
    a, pb = R.market(SYM)
    d0 = pb[1, 0] - WARM_DAYS
    w0 = int(np.searchsorted(a["mday"], d0))
    n1 = int(np.searchsorted(a["mday"], pb[1, 0])) - w0
    s = {k: a[k][w0:] for k in ("mo", "mh", "ml", "mc", "et_mod")}
    s["mday"] = a["mday"][w0:] - d0
    s["days"] = a["days"][d0:]
    s["day_last"] = a["day_last"][d0:] - w0
    pbs = pb - d0
    pbs[0] = [0, 0]
    return s, pbs, n1


def run(idea, s0, s1, real=False):
    s, pbs, n1 = oos_slice()
    out = R.OUT / R.FOLDER[idea] / "shuffle"
    out.mkdir(parents=True, exist_ok=True)
    if real:
        df = G.run_grid(s, idea, pbs, R.MKT[SYM]["pts"])
        np.save(out / "real_on_slice.npy", df["sh_real_p23"].to_numpy(np.float32))
        return
    for seed in range(s0, s1):
        f = out / f"seed_{seed}.npy"
        if f.exists():
            continue
        t0 = time.time()
        rng = np.random.default_rng(900000 + seed)
        o, h, l, c = lc.slot_shuffle(s["mo"], s["mh"], s["ml"], s["mc"], s["mday"], s["et_mod"], n1, rng)
        sh = dict(s, mo=o, mh=h, ml=l, mc=c)
        df = G.run_grid(sh, idea, pbs, R.MKT[SYM]["pts"])
        np.save(f, df["sh_real_p23"].to_numpy(np.float32))
        print(idea, seed, f"{time.time() - t0:.0f}s max {df.sh_real_p23.max():.3f}", flush=True)


def summary():
    """Family-wise and single p for each idea's pick, and across the shuffled ideas (same seeds), -> shuffle_summary.json"""
    import json
    import pandas as pd
    res, maxes = {}, {}
    for idea in ("ttm", "brooks"):
        out = R.OUT / R.FOLDER[idea] / "shuffle"
        files = sorted(out.glob("seed_*.npy"))
        if not files:
            continue
        sims = np.vstack([np.load(f) for f in files])
        real = np.load(out / "real_on_slice.npy")
        d = pd.read_parquet(R.grid_path(idea, SYM))
        i = int(d[d.n_p1 >= 30].robust_p1.idxmax())
        mx = sims.max(axis=1)
        maxes[idea] = {int(f.stem.split("_")[1]): m for f, m in zip(files, mx)}
        res[idea] = {"shuffles": len(files), "pick_real_p23": float(real[i]),
                     "single_p": float((1 + (sims[:, i] >= real[i]).sum()) / (1 + len(files))),
                     "familywise_p": float((1 + (mx >= real[i]).sum()) / (1 + len(files))),
                     "null_max_mean": float(mx.mean()), "null_max_min": float(mx.min()),
                     "real_max_over_versions": float(real.max())}
    common = sorted(set.intersection(*[set(v) for v in maxes.values()])) if maxes else []
    if common:
        mx2 = np.array([max(maxes[k][s] for k in maxes) for s in common])
        for idea in res:
            res[idea]["familywise_p_both_ideas"] = float((1 + (mx2 >= res[idea]["pick_real_p23"]).sum()) / (1 + len(mx2)))
    json.dump(res, open(R.OUT / "shuffle_summary.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary()
        sys.exit()
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), len(sys.argv) > 4 and sys.argv[4] == "real")
