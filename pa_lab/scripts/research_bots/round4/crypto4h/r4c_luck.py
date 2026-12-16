"""R4-C luck tests: round-7 slot shuffle of 1h bars (volume moves with its bar), shuffled-market runs of the picks,
t-test / trade-order Monte Carlo helpers, random-walk check.

    .venv/bin/python -I scripts/research_bots/round4/crypto4h/r4c_luck.py shuffle MARKET N SEED
    .venv/bin/python -I scripts/research_bots/round4/crypto4h/r4c_luck.py rw
"""
import json
import sys
import time

from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r4c_run as R  # noqa: E402  (adds the lab paths)
import r4c_sig as S
import lab_checks as lc


def slot_shuffle_idx(o, h, l, c, day, k, n1, rng):
    """lab_checks.slot_shuffle, also returning the source bar of every bar (so its volume can go with it)."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    n = len(c)
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    order = n1 + np.argsort(k[n1:], kind="stable")
    ks = k[order]
    starts = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    sizes = np.diff(np.r_[starts, len(ks)])
    grp = np.repeat(np.arange(len(starts)), sizes)
    pick = starts[grp] + (rng.random(len(ks)) * sizes[grp]).astype(np.int64)
    idx = np.arange(n)
    idx[order] = order[pick]
    newday = np.r_[True, day[1:] != day[:-1]]
    gg = g[idx].copy()
    first = np.flatnonzero(newday[n1:]) + n1
    gg[first] = g[first]
    seg = np.arange(n1, n)
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[n1 - 1]) + np.cumsum(gg[seg] + cc[idx[seg]])
    logo = logc - cc[idx[seg]]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc)
    h2[seg] = np.exp(logo + hh[idx[seg]]); l2[seg] = np.exp(logo + ll[idx[seg]])
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    return o2, h2, l2, c2, idx


def shuffled(base, rng, start_day):
    n1 = int(np.searchsorted(base["day"].to_numpy(), start_day))
    o, h, l, c, idx = slot_shuffle_idx(base.o, base.h, base.l, base.c, base["day"].to_numpy(),
                                       base["slot"].to_numpy(), n1, rng)
    out = base.copy()
    out["o"], out["h"], out["l"], out["c"] = o, h, l, c
    out["v"] = base["v"].to_numpy()[idx]
    return out


def picks(market):
    """The 12 judged versions (video + robust pick of each idea) as dict rows."""
    g = pd.read_csv(R.OUT / f"grid_{market}.csv")
    s = json.loads((R.OUT / f"summary_{market}.json").read_text())
    rows = []
    for idea in S.IDEAS:
        d = g[g.idea == idea]
        for tag in ("video", "pick"):
            name = s["ideas"][str(idea)][tag]["version"]
            r = d[d.name == name].iloc[0].to_dict()
            r["tag"] = f"{idea}-{tag}"
            rows.append(r)
    return rows


def stat_col(market):
    return "test_sh_main" if market == "crypto" else "p23_sh_main"


def run_picks(insts, market, rows):
    col = stat_col(market)
    vol = market == "crypto"
    out = []
    for r in rows:
        res = R.run_version(insts, market, int(r["idea"]), int(r["tf"]), float(r["stop"]), float(r["target"]),
                            bool(r["exit"]), vol, r["direction"])
        out.append(R.stats(res, market)[col])
    return out


def shuffle_cmd(market, n, seed):
    rng = np.random.default_rng(seed)
    rows = picks(market)
    start = R.TRAIN_END if market == "crypto" else lc.lab_periods()[1][1]
    bases = R.instruments(market)
    res = []
    t0 = time.time()
    for i in range(n):
        insts = [R.Inst(nm, shuffled(b, rng, start)) for nm, b in bases]
        res.append(run_picks(insts, market, rows))
        if i % 25 == 0:
            R.log(market, seed, i, f"{time.time() - t0:.0f}s")
    f = R.OUT / "luck" / f"shuffle_{market}_{seed}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps({"tags": [r["tag"] for r in rows], "sims": res}))


def rw_cmd():
    rs = []
    for seed in range(5):
        m = lc.random_walk_bars(1500, seed=100 + seed, session="24h", sigma=0.0006)
        import r4c_data as D
        it = R.Inst("RW", D.nq_base(m))
        for idea in S.IDEAS:
            for v in R.versions(idea, "nq"):
                if not v["valid"]:
                    continue
                res = R.run_version([it], "nq", idea, v["tf"], v["stop"], v["target"], v["exit"], True, v["direction"])
                rs.append(R.M.trade_R(res[0][1], 0, 0.0))
    r = np.concatenate(rs)
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    out = {"versions": len(rs), "trades": int(len(r)), "mean_R_no_cost": float(r.mean()), "t": float(t)}
    (R.OUT / "luck").mkdir(exist_ok=True)
    (R.OUT / "luck" / "random_walk.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "shuffle":
        shuffle_cmd(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif sys.argv[1] == "luck":
        luck_cmd(sys.argv[2])
    elif sys.argv[1] == "rw":
        rw_cmd()


def luck_cmd(market="crypto"):
    """For every pick / video that beats both baselines: t-test (Bonferroni), trade-order MC, shuffle p-values."""
    s = json.loads((R.OUT / f"summary_{market}.json").read_text())
    rows = {r["tag"]: r for r in picks(market)}
    insts = [R.Inst(n, b) for n, b in R.instruments(market)]
    k, c = R.cost_sets(market)["main"]
    sims, tags = [], None
    for f in sorted((R.OUT / "luck").glob(f"shuffle_{market}_*.json")):
        d = json.loads(f.read_text())
        tags = d["tags"]; sims += d["sims"]
    sims = np.array(sims)
    out = {"market": market, "n_shuffles": int(len(sims)), "results": {}}
    real = []
    for tg in tags:
        idea, tag = tg.split("-")
        real.append(s["ideas"][idea][tag]["stats"][stat_col(market)])
    single, fam = lc.familywise_p(real, sims) if len(sims) else (None, None)
    n_all = 480
    for i, tg in enumerate(tags):
        idea, tag = tg.split("-")
        info = s["ideas"][idea][tag]
        if not info["beats_both"]:
            continue
        r = rows[tg]
        res = R.run_version(insts, market, int(r["idea"]), int(r["tf"]), float(r["stop"]), float(r["target"]),
                            bool(r["exit"]), market == "crypto", r["direction"])
        tt = R.trades_table(res, market, k, c)
        test = tt[tt.xday >= R.TRAIN_END]
        out["results"][tg] = {
            "version": info["version"], "real_stat": real[i],
            "ttest_all": lc.ttest_R(tt.R, s["ideas"][idea]["versions"]),
            "ttest_test_period": lc.ttest_R(test.R, s["ideas"][idea]["versions"]),
            "ttest_all_bonf_480": lc.ttest_R(tt.R, n_all)["p_bonf"],
            "mc": lc.trade_order_mc(tt.R.to_numpy(), 10000, seed=1),
            "shuffle_single_p": float(single[i]), "shuffle_familywise_p": float(fam[i]),
            "shuffle_median_stat_this_version": float(np.median(sims[:, i])),
            "shuffle_median_family_max": float(np.median(sims.max(axis=1)))}
    (R.OUT / "luck" / f"luck_{market}.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
