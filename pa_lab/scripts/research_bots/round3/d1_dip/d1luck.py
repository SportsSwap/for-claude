"""R3-D1 luck test (c): day-shuffle null on Dukascopy daily bars (COMMON_RULES.md, luck tests).

From the first p2 day on, every day takes the moves (gap from the last close, high/low/close against its open) of a
random p2+p3 day; NQ and ES take the SAME source date (their link is kept). Statistic: p2+p3 Sharpe at real cost on
the daily-bar simulator, per version (NQ for ideas 1-6, pooled NQ+ES for 7-8). Family-wise = max over ALL versions
of all eight ideas in each shuffle.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/d1luck.py real
    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/d1luck.py sims --seed0 0 --n 250   # chunks
    python -I scripts/research_bots/round3/d1_dip/d1luck.py combine
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402

P2 = pd.Timestamp("2021-10-01")
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/d1luck")
POOLED = ("dip_ensemble", "vol_filter")


def shuffle_days(o, h, l, c, start, idx):
    """Bars from `start` on take the log moves of bar idx[t] (gap from its prior close, high/low/close vs its open)."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    seg = np.arange(start, len(c)); s = np.asarray(idx)[seg]
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[start - 1]) + np.cumsum(g[s] + cc[s])
    logo = logc - cc[s]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc); h2[seg] = np.exp(logo + hh[s]); l2[seg] = np.exp(logo + ll[s])
    return o2, h2, l2, c2


def joint_index(dates_list, start, rng):
    """Source index per market: identity before `start`; from it on, each target DATE gets one random source date
    (shared by all markets) drawn from the dates every market has on/after `start`."""
    common = sorted(set.intersection(*[set(d[d >= start]) for d in dates_list]))
    common = pd.DatetimeIndex(common)
    targets = pd.DatetimeIndex(sorted(set().union(*[set(d[d >= start]) for d in dates_list])))
    src = dict(zip(targets, common[rng.integers(0, len(common), len(targets))]))
    out = []
    for d in dates_list:
        idx = np.arange(len(d))
        for t in np.flatnonzero(d >= start):
            idx[t] = d.get_loc(src[d[t]])
        out.append(idx)
    return out


def daily_pnl(F, p, b, pts):
    """Daily % pnl (net of pts a round trip per unit, booked on exit day) straight from the numba core."""
    n = F["n"]
    a = np.nan_to_num(F["atr"], nan=0.0)
    add_sig = np.zeros(n, np.bool_) if b["add_sig"] is None else np.asarray(b["add_sig"], np.bool_)
    ladder = np.zeros(0) if b["ladder"] is None else np.asarray(b["ladder"], float)
    r = dc._sim(F["c"], a, np.asarray(b["entry"], np.bool_), np.asarray(b["exitc"], np.bool_), int(p["H"]), float(p["k"]),
                float(p["R"]), int(p["side"]), False, int(b["add_mode"]), add_sig, ladder, F["o"], F["h"], F["l"],
                np.arange(n + 1, dtype=np.int64))
    out = np.zeros(n)
    if len(r[0]):
        np.add.at(out, r[1], (r[6] - pts * r[2]) / r[3] * 100.0)
    return out


ALL = [p for idea in ide.IDEAS for p in ide.versions(idea)]


class Data:
    def __init__(self):
        import stage2 as s2
        self.M = {mk: s2.Mkt(mk) for mk in ("NQ", "ES")}
        for M in self.M.values():
            M.iv = dl.implied_vol(M.d.date, dl.MARKET[M.mk]["iv"])
        mn, me = self.M["NQ"], self.M["ES"]
        self.uni = pd.DatetimeIndex(sorted(set(mn.d.date[mn.lab]) | set(me.d.date[me.lab])))
        self.pos = {mk: self.uni.get_indexer(M.d.date[M.lab]) for mk, M in self.M.items()}
        self.umask = np.asarray(self.uni >= P2)
        self.mmask = {mk: (M.lab & (M.d.date >= P2).to_numpy()) for mk, M in self.M.items()}
        self.start = {mk: int(np.flatnonzero((M.d.date >= P2).to_numpy())[0]) for mk, M in self.M.items()}

    def stats(self, prices=None):
        """p2+p3 Sharpe of every version in ALL on (possibly shuffled) prices {mk: (o,h,l,c)}."""
        dly = {}
        for mk, M in self.M.items():
            d = M.d.copy()
            if prices is not None:
                d["open"], d["high"], d["low"], d["close"] = prices[mk]
            F = ide.features(d, iv=M.iv)
            cache = {}
            res = {}
            for p in ALL:
                if p["idea"] not in POOLED and mk == "ES":
                    continue
                key = tuple((k, v) for k, v in p.items() if k not in ("H", "k", "R"))
                if key not in cache:
                    b = ide.build(F, p); b["entry"] = b["entry"] & M.lab
                    cache[key] = b
                res[ide.vname(p) + p["idea"]] = daily_pnl(F, p, cache[key], M.pts)
            dly[mk] = res
        out = np.empty(len(ALL))
        for j, p in enumerate(ALL):
            v = ide.vname(p) + p["idea"]
            if p["idea"] in POOLED:
                s = np.zeros(len(self.uni))
                for mk, M in self.M.items():
                    s[self.pos[mk]] += dly[mk][v][M.lab] / 2
                out[j] = dl.lc.sharpe(s[self.umask])
            else:
                out[j] = dl.lc.sharpe(dly["NQ"][v][self.mmask["NQ"]])
        return out

    def shuffled(self, rng):
        mn, me = self.M["NQ"], self.M["ES"]
        ia, ib = joint_index([pd.DatetimeIndex(mn.d.date), pd.DatetimeIndex(me.d.date)], P2, rng)
        out = {}
        for mk, idx in (("NQ", ia), ("ES", ib)):
            M = self.M[mk]
            out[mk] = shuffle_days(M.d.open, M.d.high, M.d.low, M.d.close, self.start[mk], idx)
        return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["real", "sims", "combine"])
    ap.add_argument("--seed0", type=int, default=0)
    ap.add_argument("--n", type=int, default=250)
    a = ap.parse_args(argv)
    SCR.mkdir(parents=True, exist_ok=True)
    if a.cmd == "combine":
        return combine()
    D = Data()
    if a.cmd == "real":
        np.save(SCR / "real.npy", D.stats()); print("real saved", flush=True); return
    sims = []
    t0 = time.time()
    for i in range(a.n):
        rng = np.random.default_rng(20261215 + a.seed0 + i)
        sims.append(D.stats(D.shuffled(rng)))
        if (i + 1) % 10 == 0:
            np.save(SCR / f"sims_{a.seed0}.npy", np.array(sims))
            print(f"seed0 {a.seed0}: {i + 1}/{a.n} {time.time() - t0:.0f}s", flush=True)
    np.save(SCR / f"sims_{a.seed0}.npy", np.array(sims))


def combine():
    real = np.load(SCR / "real.npy")
    sims = np.concatenate([np.load(f) for f in sorted(SCR.glob("sims_*.npy"))])
    names = [ide.vname(p) for p in ALL]; ideas_ = [p["idea"] for p in ALL]
    scr = pd.read_csv(dl.OUT / "stage2_screen.csv")
    pick_j = [next(j for j, (nm, i) in enumerate(zip(names, ideas_)) if i == r.idea and nm == r.pick) for r in scr.itertuples()]
    single, fam_picks = dl.lc.familywise_p(real[pick_j], sims[:, pick_j])
    mx_all = sims.max(axis=1)
    fam_all = [(1 + (mx_all >= real[j]).sum()) / (1 + len(sims)) for j in pick_j]
    res = pd.DataFrame({"idea": scr.idea, "pick": scr.pick, "p2p3_sharpe_daily_sim": real[pick_j],
                        "null_median": np.median(sims[:, pick_j], axis=0), "null_p95": np.percentile(sims[:, pick_j], 95, axis=0),
                        "single_p": single, "familywise_p_picks": fam_picks, "familywise_p_all_versions": fam_all})
    res.to_csv(dl.OUT / "shuffle_test.csv", index=False)
    txt = ("# R3-D1 day-shuffle luck test (round 7's null for daily bars)\n\n"
           f"{len(sims)} shuffles of p2+p3 (Oct 2021 - 6 Nov 2026); NQ and ES take the same random source day. "
           "Statistic: p2+p3 Sharpe at real cost on the daily-bar simulator (NQ for ideas 1-6, pooled NQ+ES for 7-8). "
           f"Family-wise over ALL {len(ALL)} D1 versions: the max of each shuffle has median "
           f"{np.median(mx_all):.2f}, 95th percentile {np.percentile(mx_all, 95):.2f}.\n\n" + dl.md(res, 3) + "\n")
    (dl.OUT / "SHUFFLE_TEST.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
