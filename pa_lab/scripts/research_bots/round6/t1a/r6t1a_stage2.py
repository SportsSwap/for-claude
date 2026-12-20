"""R6-T1a stage 2: gate survivors on Dukascopy minutes to 31 Dec 2025, p1 pick, first screen (COMMON_RULES.md).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1a/r6t1a_stage2.py prep
    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1a/r6t1a_stage2.py screen [IDEA ...]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1a_data as rd  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402

lc = rd.lc
WINDOW = "stage2 Dukascopy minutes NQ+ES 2012-12..2025-12-31 (p1 pick, p2/p3 shown)"
SURVIVORS = ["fear_curve", "vix_rsi", "stretch_limit", "smash_day"]


def markets():
    V = rd.vols()
    return {mk: rd.Mkt(mk, V) for mk in ("NQ", "ES")}


def trades(M, p, touch=False, setup=None, daily=False):
    b = ri.build(M.F, p)
    s = (b["setup"] if setup is None else setup) & M.lab
    tr, orders = ri.run_version(M.F, p, path=None if daily else M.path, touch=touch, built=b, setup=s)
    return tr, orders


def period_stats(tr, M, pre, cost):
    net = rd.net_pct(tr, **cost)
    daily = rd.book(tr, net, len(M.d))
    ent = tr.i_in.to_numpy(np.int64) if len(tr) else np.zeros(0, np.int64)
    row = {}
    for p, msk in M.pmask.items():
        tm = msk[ent] if len(ent) else np.zeros(0, bool)
        row[f"{pre}{p}_n"] = int(tm.sum()); row[f"{pre}{p}_sum"] = float(net[tm].sum())
        row[f"{pre}{p}_sh"] = lc.sharpe(daily[msk])
    return row, daily


def run_market(M, vs):
    rows, dly = [], {}
    for p in vs:
        tr, orders = trades(M, p)
        r, dy = period_stats(tr, M, "", {"pts_cost": M.pts})
        r2, _ = period_stats(tr, M, "lo_", {"pct_cost": 0.00005})
        r3, _ = period_stats(tr, M, "hi_", {"pct_cost": 0.0002})
        rows.append({"version": ri.vname(p), **r, "lo_all_sh": r2["lo_all_sh"], "hi_all_sum": r3["hi_all_sum"],
                     "hi_p2_sum": r3["hi_p2_sum"], "hi_p3_sum": r3["hi_p3_sum"],
                     "fill_rate": float(orders.filled.mean()) if len(orders) else np.nan,
                     "hold_days": float((tr.i_out - tr.i_sig).mean()) if len(tr) else np.nan})
        dly[ri.vname(p)] = dy
    return pd.DataFrame(rows), dly


def pooled(Mn, Me, dn, de, names):
    uni = pd.DatetimeIndex(sorted(set(Mn.d.date[Mn.lab]) | set(Me.d.date[Me.lab])))
    pn, pe = uni.get_indexer(Mn.d.date[Mn.lab]), uni.get_indexer(Me.d.date[Me.lab])
    rows = []
    for v in names:
        s = np.zeros(len(uni)); s[pn] += dn[v][Mn.lab] / 2; s[pe] += de[v][Me.lab] / 2
        r = {"version": v}
        for nm, a, b in rd.PERIODS + [("all", "2012-12-01", "2026-01-01")]:
            msk = (uni >= a) & (uni < b)
            r[f"pool_{nm}_sh"] = lc.sharpe(s[msk]); r[f"pool_{nm}_sum"] = float(s[msk].sum())
        rows.append(r)
    return pd.DataFrame(rows), uni


def pick(idea, res, vs):
    """Robust p1 score per unit (vix_rsi: 2a and 2b separately)."""
    g = ri.grid_df(idea, vs); g["version"] = res.version.to_numpy()
    key = "pool" if idea in ri.POOLED else "NQ"
    own = res[f"{key}_p1_sh"].to_numpy(float).copy()
    ntr = (res.NQ_p1_n + res.ES_p1_n).to_numpy() if key == "pool" else res.NQ_p1_n.to_numpy()
    own[ntr < 30] = np.nan
    g["own"] = own
    res = res.copy(); res["unit"] = [ri.unit(p) for p in vs]; res["robust"] = np.nan
    picks = {}
    for u in res.unit.unique():
        m = (res.unit == u).to_numpy()
        sc = ri.dc.robust_score(g[m].reset_index(drop=True), "own", ri.ORDERED[idea], ri.CATEGORICAL[idea])
        res.loc[m, "robust"] = sc
        if np.isfinite(sc).any():
            picks[u] = int(np.flatnonzero(m)[int(np.nanargmax(sc))])
    return res, picks, key


def screen(ideas):
    M = markets(); Mn, Me = M["NQ"], M["ES"]
    print("NQ", Mn.d.date[Mn.lab].iloc[0].date(), Mn.d.date.iloc[-1].date(), "ES", Me.d.date[Me.lab].iloc[0].date(),
          Me.d.date.iloc[-1].date(), flush=True)
    summ = []
    for idea in ideas:
        vs = ri.versions(idea); names = [ri.vname(p) for p in vs]
        rn, dn = run_market(Mn, vs); re_, de = run_market(Me, vs)
        res = pd.concat([rn.add_prefix("NQ_").rename(columns={"NQ_version": "version"}),
                         re_.drop(columns="version").add_prefix("ES_")], axis=1)
        res = res.merge(pooled(Mn, Me, dn, de, names)[0], on="version")
        res, picks, key = pick(idea, res, vs)
        res.to_csv(rd.OUT / idea / "stage2_versions.csv", index=False)
        for u, j in picks.items():
            pk = res.iloc[j]; um = res.unit == u
            s = {"idea": idea, "unit": u, "versions": int(um.sum()), "judged_on": key, "pick": pk.version,
                 "robust": pk.robust, "p1_sh": pk[f"{key}_p1_sh"], "p2_sh": pk[f"{key}_p2_sh"], "p3_sh": pk[f"{key}_p3_sh"],
                 "NQ_p1_sh": pk.NQ_p1_sh, "NQ_p2_sh": pk.NQ_p2_sh, "NQ_p3_sh": pk.NQ_p3_sh,
                 "ES_p1_sh": pk.ES_p1_sh, "ES_p2_sh": pk.ES_p2_sh, "ES_p3_sh": pk.ES_p3_sh,
                 "n_p1": int(pk.NQ_p1_n + (pk.ES_p1_n if key == "pool" else 0)),
                 "n_p2": int(pk.NQ_p2_n + (pk.ES_p2_n if key == "pool" else 0)),
                 "n_p3": int(pk.NQ_p3_n + (pk.ES_p3_n if key == "pool" else 0)),
                 "p1_pos": int((res[um][f"{key}_p1_sh"] > 0).sum()), "p2_pos": int((res[um][f"{key}_p2_sh"] > 0).sum()),
                 "p3_pos": int((res[um][f"{key}_p3_sh"] > 0).sum()),
                 "screen": "passes first screen" if pk[f"{key}_p1_sh"] >= 0.3 else "DEAD (pick p1 Sharpe < 0.3)"}
            summ.append(s)
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()}, flush=True)
        rd.log_trials([(idea, n, WINDOW) for n in names])
        pd.DataFrame(summ).to_csv(rd.OUT / "stage2_screen_partial.csv", index=False)
    return pd.DataFrame(summ)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[0] == "prep":
        for mk in ("NQ", "ES"):
            d, P, nw = rd.prep(mk)
            print(mk, len(d), nw, d.date.iloc[nw].date(), d.date.iloc[-1].date(), len(P["po"]),
                  "oidx ok", bool((P["oidx"] >= P["seg"][:-1]).all() and (P["oidx"] < P["seg"][1:]).all()), flush=True)
        return
    s = screen(a[1:] or SURVIVORS)
    s.to_csv(rd.OUT / "stage2_screen.csv", index=False)


if __name__ == "__main__":
    main()
