"""R6-T1a luck test (c): day-shift placebo, family-wise over ALL 774 versions of the five ideas (COMMON_RULES.md).

Every version's setup series is shifted by s lab days (circular inside the stage-2 window, NQ and ES by the same s),
orders and exits re-simulated on the Dukascopy DAILY bars at real cost. Statistic: whole-window (Dec 2012 - Dec 2025)
Sharpe, pooled NQ+ES for ideas 1-3, NQ for 4-5. s = 63, 68, ... , n - 63.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1a/r6t1a_luck.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1a_core as rc  # noqa: E402
import r6t1a_data as rd  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402
import r6t1a_stage2 as s2  # noqa: E402

lc = rd.lc
ALL = [p for idea in ri.IDEAS for p in ri.versions(idea)]


def fast_daily(M, b, setup):
    F = M.F; n = F["n"]
    r = rc._sim2(F["c"], F["l"], np.nan_to_num(F["atr"], nan=0.0), setup, int(b["otype"]), np.asarray(b["oprice"], float),
                 float(b["k"]), int(b["stopmode"]), int(b["tgtmode"]), float(b["R"]), np.asarray(b["exitc"], np.bool_),
                 bool(b["bail_c"]), bool(b["bail_o"]), int(b["H"]), M.hprev, False, F["o"], F["h"], F["l"], M.seg1,
                 M.oid1, 0.25)
    out = np.zeros(n)
    if len(r[0]):
        np.add.at(out, r[2], (r[7] - M.pts * r[3]) / r[4] * 100.0)
    return out


def shifted(setup, nw, s):
    out = setup.copy()
    out[nw:] = np.roll(setup[nw:], s)
    return out


def main():
    M = s2.markets(); Mn, Me = M["NQ"], M["ES"]
    for X in M.values():
        n = X.F["n"]; X.seg1 = np.arange(n + 1, dtype=np.int64); X.oid1 = np.arange(n, dtype=np.int64)
        X.hprev = np.r_[np.nan, X.F["h"][:-1]]
    uni = pd.DatetimeIndex(sorted(set(Mn.d.date[Mn.lab]) | set(Me.d.date[Me.lab])))
    pn, pe = uni.get_indexer(Mn.d.date[Mn.lab]), uni.get_indexer(Me.d.date[Me.lab])
    nlab = int(Mn.lab.sum())
    shifts = np.r_[0, np.arange(63, nlab - 63, 5)]
    built = []
    for p in ALL:
        bs = {}
        for mk in (("NQ", "ES") if p["idea"] in ri.POOLED else ("NQ",)):
            b = ri.build(M[mk].F, p); b["setup"] = np.asarray(b["setup"] & M[mk].lab, np.bool_)
            bs[mk] = b
        built.append(bs)
    mat = np.empty((len(shifts), len(ALL)))
    t0 = time.time()
    for si, s in enumerate(shifts):
        for j, (p, bs) in enumerate(zip(ALL, built)):
            dn = fast_daily(Mn, bs["NQ"], shifted(bs["NQ"]["setup"], Mn.nw, s))
            if "ES" in bs:
                de = fast_daily(Me, bs["ES"], shifted(bs["ES"]["setup"], Me.nw, s))
                x = np.zeros(len(uni)); x[pn] += dn[Mn.lab] / 2; x[pe] += de[Me.lab] / 2
                mat[si, j] = lc.sharpe(x)
            else:
                mat[si, j] = lc.sharpe(dn[Mn.lab])
        if si % 50 == 0:
            print(f"shift {si}/{len(shifts)} {time.time() - t0:.0f}s", flush=True)
            np.save(rd.SCR / "dayshift_partial.npy", mat[:si + 1])
    np.save(rd.SCR / "dayshift.npy", mat)
    real, sims = mat[0], mat[1:]
    single, _ = lc.familywise_p(real, sims)
    mx = sims.max(axis=1)
    names = [ri.vname(p) for p in ALL]; ideas = [p["idea"] for p in ALL]
    scr = pd.read_csv(rd.OUT / "stage2_screen.csv")
    rows = []
    for r in scr.itertuples():
        j = next(i for i, (nm, idd) in enumerate(zip(names, ideas)) if idd == r.idea and nm == r.pick)
        rows.append({"idea": r.idea, "unit": r.unit, "pick": r.pick, "real_daily_bar_sharpe": real[j],
                     "placebo_median": float(np.median(sims[:, j])), "placebo_p95": float(np.percentile(sims[:, j], 95)),
                     "p_single": float(single[j]), "p_familywise_all_774": float((1 + (mx >= real[j]).sum()) / (1 + len(sims)))})
    res = pd.DataFrame(rows)
    res.to_csv(rd.OUT / "dayshift_test.csv", index=False)
    txt = ("# R6-T1a day-shift placebo (long-only luck test)\n\n"
           f"{len(sims)} shifts of every version's setup days (s = 63..{shifts[-1]} lab days, step 5, circular inside "
           "Dec 2012 - Dec 2025; NQ and ES shifted together); orders/exits re-simulated on daily bars at real cost. "
           f"Family-wise over ALL {len(ALL)} versions of the five ideas: the max of each shift has median {np.median(mx):.2f}, "
           f"95th percentile {np.percentile(mx, 95):.2f}.\n\n" + rd.md(res, 3) + "\n")
    (rd.OUT / "DAYSHIFT_TEST.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
