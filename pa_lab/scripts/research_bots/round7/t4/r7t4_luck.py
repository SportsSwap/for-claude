"""R7-T4 luck test (c) day-shift placebo, family-wise over ALL versions of the five ideas, and the random-walk run.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round7/t4/r7t4_luck.py dayshift
    python -I scripts/research_bots/round7/t4/r7t4_luck.py synth
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t4_data as rd  # noqa: E402
import r7t4_ideas as ri  # noqa: E402
import r7t4_run as rr  # noqa: E402
import r7t4_sim as rs  # noqa: E402

lc = rd.lc
ALL = [p for idea in ri.IDEAS for p in ri.versions(idea)]


def shift_days(setup, nw, s):
    out = setup.copy()
    out[nw:] = np.roll(setup[nw:], s)
    return out


def shift_weeks(setup, first, nw, k):
    """Roll the values on week-first days (lab part) by k weeks; other days stay 0."""
    out = setup.copy()
    idx = np.flatnonzero(first & (np.arange(len(setup)) >= nw))
    out[idx] = np.roll(setup[idx], k)
    return out


def daily_pct(X, b, setup, P1):
    kw = {k: v for k, v in b.items() if k not in ("H", "setup")}
    tr = rs.simulate(X.F["c"], P1, setup, H=b["H"], fillbar_check=False, tick=0.25, **kw)
    return rr.book(tr, rr.net_pct(tr, pts=X.pts), X.F["n"])


def dayshift():
    M = rr.markets(); Mn, Me = M["NQ"], M["ES"]
    P1 = {mk: rs.gate_path(X.d.open, X.d.high, X.d.low, X.d.close) for mk, X in M.items()}
    uni = pd.DatetimeIndex(sorted(set(Mn.d.date[Mn.lab]) | set(Me.d.date[Me.lab])))
    pn, pe = uni.get_indexer(Mn.d.date[Mn.lab]), uni.get_indexer(Me.d.date[Me.lab])
    nlab = int(Mn.lab.sum())
    nweeks = int((Mn.F["W"]["first"] & Mn.lab).sum())
    nd = len(np.arange(63, nlab - 63, 5)); nk = len(np.arange(13, nweeks - 13))
    J = min(nd, nk)
    draws = [(0, 0)] + [(63 + 5 * j, 13 + j) for j in range(J)]
    built = []
    for p in ALL:
        bs = {}
        for mk in (("NQ", "ES") if p["idea"] in ri.POOLED else ("NQ",)):
            bs[mk] = ri.build(M[mk].F, p, mask=M[mk].lab)
        built.append(bs)
    mat = np.empty((len(draws), len(ALL)))
    t0 = time.time()
    for di, (s, k) in enumerate(draws):
        for j, (p, bs) in enumerate(zip(ALL, built)):
            ser = {}
            for mk, b in bs.items():
                X = M[mk]
                st = (shift_weeks(b["setup"], X.F["W"]["first"], X.nw, k) if p["idea"] == "weekly_or"
                      else shift_days(b["setup"], X.nw, s))
                st = np.where(b["force"] & (p["idea"] != "weekly_or"), 0, st).astype(np.int8)
                ser[mk] = daily_pct(X, b, st, P1[mk])
            if "ES" in ser:
                x = np.zeros(len(uni)); x[pn] += ser["NQ"][Mn.lab] / 2; x[pe] += ser["ES"][Me.lab] / 2
                mat[di, j] = lc.sharpe(x)
            else:
                mat[di, j] = lc.sharpe(ser["NQ"][Mn.lab])
        if di % 50 == 0:
            print(f"draw {di}/{len(draws)} {time.time() - t0:.0f}s", flush=True)
            np.save(rd.SCR / "dayshift_partial.npy", mat[:di + 1])
    np.save(rd.SCR / "dayshift.npy", mat)
    real, sims = mat[0], mat[1:]
    single, _ = lc.familywise_p(real, sims)
    mx = sims.max(axis=1)
    names = [ri.vname(p) for p in ALL]; ideas = [p["idea"] for p in ALL]
    scr = pd.read_csv(rd.OUT / "stage2_screen.csv")
    rows = []
    for r in scr.itertuples():
        j = next(i for i, (nm, idd) in enumerate(zip(names, ideas)) if idd == r.idea and nm == r.pick)
        own = [i for i, idd in enumerate(ideas) if idd == r.idea]
        mxi = sims[:, own].max(axis=1)
        rows.append({"idea": r.idea, "pick": r.pick, "real (daily-bar sim)": real[j],
                     "placebo median": float(np.median(sims[:, j])), "placebo 95%": float(np.percentile(sims[:, j], 95)),
                     "p single": float(single[j]),
                     "p family-wise (idea's own versions)": float((1 + (mxi >= real[j]).sum()) / (1 + len(sims))),
                     f"p family-wise (all {len(ALL)} t4 versions)": float((1 + (mx >= real[j]).sum()) / (1 + len(sims)))})
    res = pd.DataFrame(rows)
    res.to_csv(rd.OUT / "dayshift_test.csv", index=False)
    txt = ("# R7-T4 day-shift placebo (luck test c)\n\n"
           f"{len(sims)} draws. Draw j shifts every version's setup days by 63 + 5j lab days (circular inside Dec 2012 - "
           "Dec 2025, NQ and ES together; the orders use the levels of the day the setup lands on), and for weekly_or the "
           "weekly trade direction by 13 + j weeks (orders stay on real Mondays). Re-simulated on the Dukascopy DAILY bars "
           "(3-piece path) at real cost; statistic = whole-window Sharpe (pooled NQ+ES or NQ, as judged). "
           f"Family-wise over ALL {len(ALL)} versions of the five ideas (incl. washout_thrust, dead at the gate): the max "
           f"of each draw has median {np.median(mx):.2f}, 95th percentile {np.percentile(mx, 95):.2f}.\n\n"
           + rd.md(res, 3) + "\n")
    (rd.OUT / "DAYSHIFT_TEST.md").write_text(txt)
    print(txt)


def synth():
    rows = []
    for seed in range(3):
        d, P = rs.random_walk_path(3300, seed=100 + seed)
        n = len(d)
        rng = np.random.default_rng(seed)
        F = ri.features(d, iv=np.cumsum(rng.standard_normal(n)) * 0.3 + 20, rs=rng.standard_normal(n) * 0.01,
                        rb=rng.standard_normal(n) * 0.004)
        for p in ALL:
            b = ri.build(F, p)
            H = b.pop("H")
            tr = rs.simulate(F["c"], P, H=H, tick=0.25, **b)
            for x in tr.pts:
                rows.append((p["idea"], seed, x))
    df = pd.DataFrame(rows, columns=["idea", "seed", "pts"])
    g = df.groupby("idea").pts.agg(["count", "mean", "std"])
    g["t"] = g["mean"] / (g["std"] / np.sqrt(g["count"]))
    tot = df.pts
    txt = ("# R7-T4 random-walk run (luck test e)\n\n"
           "Every version of all five ideas run with the real simulator on 3 driftless tick-lattice random walks "
           "(3,300 days x 400 one-tick bars each; random implied-vol and flow series), gross points per trade (no cost). "
           "An honest simulator must show no edge: mean points per trade near 0 (|t| < ~2-3, trades overlap across versions "
           "so t is inflated).\n\n" + rd.md(g.reset_index(), 3) +
           f"\n\nAll ideas together: {len(tot)} trades, mean {tot.mean():.3f} points, t {tot.mean() / (tot.std() / np.sqrt(len(tot))):.2f}.\n")
    (rd.OUT / "SYNTHETIC.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"dayshift": dayshift, "synth": synth}[sys.argv[1]]()
