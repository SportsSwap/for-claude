"""R7-T3 luck tests (COMMON_DECLARATION (c)): placebo dates (ideas 17, 18, 19), day-shift placebo (15, 16),
slot shuffle + label day-shift (20). Family-wise = max over ALL versions of the idea in each draw.
Run: LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round7/t3/r7t3_luck.py <idea> [n]
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r7t3_run as RUN  # noqa: E402
import r7t3_ideas as I  # noqa: E402
import r7t3_report as R  # noqa: E402
import r7t3_data as data  # noqa: E402
import r7t3_engine as E  # noqa: E402

lc = R.lc
KEYS = RUN.KEYS


def load(idea):
    with open(RUN.SCR / f"vers_{idea}.pkl", "rb") as f:
        return pickle.load(f)


def stat_of(idea, runs, basis="real"):
    """p23 and all-period Sharpe on the idea's pick basis (ES or pooled) from {key: (tr, gross)}."""
    ser = {}
    for key in KEYS:
        k = RUN.mkt(key)
        tr, g = runs[key]
        pn = R.net(g, tr, key, cost="real", bad=1.0 if basis == "bad" else 0.0)
        ser[key] = (k.dates, pn)
    if RUN.PICK_ON[idea] == "ES":
        d, p = ser["ES"]
    else:
        d, p = R.pool(ser)
    return lc.sharpe(p[R.mask(d, "p23")]), lc.sharpe(p[R.mask(d, "all")])


def year_counts(dates_idx, k):
    y = k.dates[dates_idx].astype("datetime64[Y]").astype(int) + 1970
    return pd.Series(y).value_counts().to_dict()


def draw_dates(rng, pool_dates, counts):
    """Random dates from the pool: counts[year] per calendar year."""
    py = pool_dates.astype("datetime64[Y]").astype(int) + 1970
    out = []
    for y, c in counts.items():
        cand = pool_dates[py == y]
        if len(cand) == 0:
            continue
        out.append(rng.choice(cand, size=min(c, len(cand)), replace=False))
    return np.sort(np.concatenate(out)) if out else np.zeros(0, "datetime64[D]")


class Fast:
    """Precomputed per-version arrays so a placebo draw is a boolean mask over days."""

    def __init__(self, idea, vers):
        self.idea = idea
        self.keys = KEYS
        self.k = {key: RUN.mkt(key) for key in KEYS}
        alld = np.unique(np.concatenate([self.k[key].dates for key in KEYS]))
        self.union = alld
        self.pos = {key: np.searchsorted(alld, self.k[key].dates) for key in KEYS}
        self.m23 = R.mask(alld, "p23"); self.mall = R.mask(alld, "all")
        self.e23 = {key: R.mask(self.k[key].dates, "p23") for key in KEYS}
        self.eall = {key: R.mask(self.k[key].dates, "all") for key in KEYS}
        self.arr = []
        for v in vers:
            d = {}
            for key in KEYS:
                a = v["all"].get(key)
                if a is None:
                    d[key] = None
                    continue
                bad = 1.0 if v.get("basis") == "bad" else 0.0
                c = R.per_trade_cost_pts(a, key, "real", bad) / a.ep.to_numpy() * 100 if len(a) else np.zeros(0)
                d[key] = (a.dE.to_numpy().astype(int), a.dX.to_numpy().astype(int), a.gE.to_numpy(),
                          a.gX.to_numpy() - c, c)
            self.arr.append(d)

    def pnl(self, j, v, key, idx):
        k = self.k[key]
        n = len(k.dn)
        d = self.arr[j][key]
        if d is None:
            tr, g = RUN.realize(v, key, None, days=idx)
            return R.net(g, tr, key, cost="real", bad=1.0 if v.get("basis") == "bad" else 0.0)
        m = np.zeros(n, bool); m[idx] = True
        dE, dX, gE, gXc, c = d
        sel = m[dE]
        gE_ = np.where(dX[sel] == dE[sel], gE[sel] - c[sel], gE[sel])
        gX_ = np.where(dX[sel] == dE[sel], 0.0, gXc[sel])
        return np.bincount(dE[sel], gE_, n) + np.bincount(dX[sel], gX_, n)

    def stat(self, pn):
        if RUN.PICK_ON[self.idea] == "ES":
            p = pn["ES"]
            return lc.sharpe(p[self.e23["ES"]]), lc.sharpe(p[self.eall["ES"]])
        tot = np.zeros(len(self.union))
        for key in KEYS:
            tot[self.pos[key]] += pn[key]
        tot /= len(KEYS)
        return lc.sharpe(tot[self.m23]), lc.sharpe(tot[self.mall])


def event_placebo(idea, n=1000, seed=7):
    z = load(idea)
    vers, df, pick = z["vers"], z["df"], z["pick"]
    kES = RUN.mkt("ES")
    sets = RUN.event_sets(kES)
    pools = [RUN.placebo_pool(RUN.mkt(key), idea) for key in KEYS]
    pool_dates = np.intersect1d(pools[0], pools[1])
    counts = {nm: year_counts(sets[nm], kES) for nm in {v["sel"] for v in vers}}
    real = np.array([stat_of(idea, v["real"], v.get("basis", "real")) for v in vers])
    F = Fast(idea, vers)
    # check: the fast path reproduces the real statistic
    for j, v in enumerate(vers):
        if F.arr[j]["ES"] is not None:
            pn = {key: F.pnl(j, v, key, RUN.event_sets(F.k[key])[v["sel"]]) for key in KEYS}
            assert abs(F.stat(pn)[1] - real[j, 1]) < 1e-9, (v["name"], F.stat(pn), real[j])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(vers)))
    sims_all = np.zeros((n, len(vers)))
    t0 = time.time()
    for s in range(n):
        drawn = {nm: draw_dates(rng, pool_dates, c) for nm, c in counts.items()}
        idx = {(nm, key): RUN.day_index(F.k[key], dd) for nm, dd in drawn.items() for key in KEYS}
        for j, v in enumerate(vers):
            pn = {key: F.pnl(j, v, key, idx[(v["sel"], key)]) for key in KEYS}
            sims[s, j], sims_all[s, j] = F.stat(pn)
        if s % 100 == 99:
            print(idea, s + 1, f"{time.time() - t0:.0f}s", flush=True)
    return finish(idea, vers, pick, real, sims, sims_all, "placebo dates")


def finish(idea, vers, pick, real, sims, sims_all, kind):
    names = [v["name"] for v in vers]
    single, fam = lc.familywise_p(real[:, 0], sims)
    single_a, fam_a = lc.familywise_p(real[:, 1], sims_all)
    out = pd.DataFrame({"name": names, "real_p23": real[:, 0], "real_all": real[:, 1], "p_single_p23": single,
                        "p_family_p23": fam, "p_single_all": single_a, "p_family_all": fam_a})
    folder = RUN.OUT / RUN.FOLDER[idea]
    out.to_csv(folder / "luck_placebo.csv", index=False)
    np.save(RUN.SCR / f"luck_sims_{idea}.npy", sims)
    res = {"kind": kind, "draws": int(sims.shape[0]), "pick": names[pick] if pick is not None else None,
           "pick_real_p23": float(real[pick, 0]), "pick_p_single_p23": float(single[pick]),
           "pick_p_family_p23": float(fam[pick]), "pick_real_all": float(real[pick, 1]),
           "pick_p_family_all": float(fam_a[pick]), "null_max_median_p23": float(np.median(sims.max(axis=1)))}
    print(res, flush=True)
    with open(folder / "luck_summary.json", "w") as f:
        import json
        json.dump(res, f, indent=1)
    return res


def dayshift_15(n=1000, seed=11):
    z = load(15)
    vers, pick = z["vers"], z["pick"]
    days, th = I.th_calendar()
    real = np.array([stat_of(15, v["runs"]) for v in vers])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(vers))); sims_all = np.zeros((n, len(vers)))
    t0 = time.time()
    for s in range(n):
        sh = int(rng.integers(20, 61)) * (1 if rng.random() < 0.5 else -1)
        ths = np.roll(th, sh)
        if sh > 0:
            ths[:sh] = np.nan
        else:
            ths[sh:] = np.nan
        thd = {key: data.align(pd.Series(ths, index=days), RUN.mkt(key).dates, limit=0) for key in KEYS}
        for j, v in enumerate(vers):
            runs = {key: I.run15(RUN.mkt(key), thd[key], v["prm"]) for key in KEYS}
            sims[s, j], sims_all[s, j] = stat_of(15, runs)
        if s % 100 == 99:
            print(15, s + 1, f"{time.time() - t0:.0f}s", flush=True)
    return finish(15, vers, pick, real, sims, sims_all, "day-shift placebo (signal moved 20-60 trading days)")


def dayshift_16(n=1000, seed=13):
    z = load(16)
    vers, pick = z["vers"], z["pick"]
    real = np.array([stat_of(16, v["runs"]) for v in vers])
    ctx = {key: (I.month_table(RUN.mkt(key).dates), I.noon_arrays(RUN.mkt(key))) for key in KEYS}
    rng = np.random.default_rng(seed)
    sims = np.full((n, len(vers)), -9.0); sims_all = np.full((n, len(vers)), -9.0)
    cand = np.array([v["candidate"] for v in vers])
    t0 = time.time()
    for s in range(n):
        sh = int(rng.integers(20, 61)) * (1 if rng.random() < 0.5 else -1)
        for j, v in enumerate(vers):
            if not cand[j]:
                continue
            runs = {key: I.run16(RUN.mkt(key), ctx[key][0], v["prm"], sh, ctx[key][1]) for key in KEYS}
            sims[s, j], sims_all[s, j] = stat_of(16, runs)
        if s % 100 == 99:
            print(16, s + 1, f"{time.time() - t0:.0f}s", flush=True)
    real2 = real.copy()
    real2[~cand] = np.nan
    return finish(16, vers, pick, real, sims, sims_all, "day-shift placebo (month calendar moved 20-60 trading days)")


if __name__ == "__main__":
    idea = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    if idea in (17, 18, 19):
        event_placebo(idea, n)
    elif idea == 15:
        dayshift_15(n)
    elif idea == 16:
        dayshift_16(n)
