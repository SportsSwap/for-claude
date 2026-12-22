"""R7-T1 luck test (c): day-shift placebo, family-wise over ALL stage-2 versions of ideas 2-7 (COMMON_RULES.md).

Every version's signal series (with its side) is shifted by s lab sessions (circular inside Dec 2012 - Dec 2025),
each day's own order table kept, the minute engine re-simulates at real cost. Statistic = whole-window NQ Sharpe
(pooled NQ+ES for pre_holiday). s = 63, 68, ..., n - 63.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round7/t1/r7t1_luck.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402
import r7t1_run as rr  # noqa: E402

lc = rd.lc


def shifted(sig, lab, s):
    out = sig.copy()
    idx = np.flatnonzero(lab)
    out[idx] = np.roll(sig[idx], s)
    return out


def sharpe_of(C, tab, sig):
    M = C.M
    r = en.sim_raw(M.P, ri.to_requests(tab, sig, M.lab))
    n = M.n
    if not len(r[0]):
        return np.zeros(n)
    so = M.sess_of_bar(r[4])
    net = r[1] * (r[5] - r[3]) - M.pts
    out = np.zeros(n)
    np.add.at(out, so, net / r[3] * 100.0)
    return out


def main(step=5):
    Cn, Ce = rr.ctx("NQ"), rr.ctx("ES")
    ALL = [p for idea in rr.STAGE2 for p in ri.versions(idea)]
    built = []
    for p in ALL:
        b = {"NQ": ri.build(Cn, p)}
        if p["idea"] in rr.POOLED:
            b["ES"] = ri.build(Ce, p)
        built.append(b)
    nlab = int(Cn.M.lab.sum())
    shifts = np.r_[0, np.arange(63, nlab - 63, step)]
    uni = pd.DatetimeIndex(sorted(set(Cn.M.dates[Cn.M.lab]) | set(Ce.M.dates[Ce.M.lab])))
    pn, pe = uni.get_indexer(Cn.M.dates[Cn.M.lab]), uni.get_indexer(Ce.M.dates[Ce.M.lab])
    mat = np.empty((len(shifts), len(ALL)))
    t0 = time.time()
    for si, s in enumerate(shifts):
        for j, (p, b) in enumerate(zip(ALL, built)):
            tab, sig = b["NQ"]
            dn = sharpe_of(Cn, tab, shifted(sig, Cn.M.lab, s))
            if "ES" in b:
                tab2, sig2 = b["ES"]
                de = sharpe_of(Ce, tab2, shifted(sig2, Ce.M.lab, s))
                x = np.zeros(len(uni)); x[pn] += dn[Cn.M.lab] / 2; x[pe] += de[Ce.M.lab] / 2
                mat[si, j] = lc.sharpe(x)
            else:
                mat[si, j] = lc.sharpe(dn[Cn.M.lab])
        if si % 25 == 0:
            print(f"shift {si}/{len(shifts)} {time.time() - t0:.0f}s", flush=True)
            np.save(rd.SCR / "dayshift_partial.npy", mat[:si + 1])
    np.save(rd.SCR / "dayshift.npy", mat)
    names = pd.DataFrame({"idea": [p["idea"] for p in ALL], "version": [p["name"] for p in ALL]})
    names.to_csv(rd.SCR / "dayshift_names.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
