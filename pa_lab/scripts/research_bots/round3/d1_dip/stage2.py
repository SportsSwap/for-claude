"""R3-D1 stage 2: gate survivors on Dukascopy minutes (NQ = USATECHIDXUSD, ES = USA500IDXUSD), daily bars closing at
16:00 NY, stops/targets on the minute path, p1/p2/p3 (COMMON_RULES.md).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/stage2.py prep          # build + cache bars/path
    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/stage2.py screen [IDEA] # all versions, pick, screen
"""
import argparse
import datetime as dt
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402
import d1minute as mn  # noqa: E402

PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-11-07")]
WINDOW = "stage2 Dukascopy minutes NQ+ES 2012-12..2026-11-06 (p1 pick, p2/p3 shown)"
POOLED = ("dip_ensemble", "vol_filter")


# ------------------------------------------------------------------ data
def prep(mk):
    f = mn.MY_CACHE / f"prep_{mk}.pkl"
    if f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    m = mn.load_minutes(dl.MARKET[mk]["duka"])
    d, P = mn.daily_and_path(m, tick=0.25)
    d = d[d.date <= dl.LAST_DAY].reset_index(drop=True)
    P["seg"] = P["seg"][:len(d) + 1]
    warm = dl.load_yahoo(dl.MARKET[mk]["yahoo"])
    warm = warm[warm.date < d.date.iloc[0]].tail(400)
    out = mn.splice(warm, d, P)
    mn.MY_CACHE.mkdir(parents=True, exist_ok=True)
    with open(f, "wb") as fh:
        pickle.dump(out, fh)
    return out


class Mkt:
    def __init__(self, mk):
        self.mk = mk
        self.d, self.P, self.nw = prep(mk)
        self.F = ide.features(self.d, iv=dl.implied_vol(self.d.date, dl.MARKET[mk]["iv"]))
        self.path = {"po": self.P["po"], "ph": self.P["ph"], "pl": self.P["pl"], "seg": self.P["seg"]}
        self.lab = np.arange(len(self.d)) >= self.nw
        dates = self.d.date
        self.pmask = {p: self.lab & (dates >= a).to_numpy() & (dates < b).to_numpy() for p, a, b in PERIODS}
        self.pmask["all"] = self.lab.copy()
        self.pts, self.usd = dl.MARKET[mk]["pts"], dl.MARKET[mk]["usd"]


def period_stats(tr, M, pre, cost):
    """Per-period trades/sum/Sharpe at a cost; also returns the full daily % series (booked on exit days)."""
    net = dc.net_pct(tr, **cost) if len(tr) else np.zeros(0)
    daily = dc.book(tr, net, len(M.d)) if len(tr) else np.zeros(len(M.d))
    ent = tr["i_in"].to_numpy(np.int64) if len(tr) else np.zeros(0, np.int64)
    row = {}
    for p, msk in M.pmask.items():
        tm = msk[ent] if len(ent) else np.zeros(0, bool)
        row[f"{pre}{p}_n"] = int(tm.sum())
        row[f"{pre}{p}_sum"] = float(net[tm].sum())
        row[f"{pre}{p}_sh"] = dl.lc.sharpe(daily[msk])
    return row, daily


def run_market(M, vs, path=True, keep=False):
    rows, daily, trades, cache = [], {}, {}, {}
    for p in vs:
        key = tuple((k, v) for k, v in p.items() if k not in ("H", "k", "R"))
        if key not in cache:
            cache[key] = ide.build(M.F, p)
        b = dict(cache[key]); b["entry"] = b["entry"] & M.lab
        tr = ide.run_version(M.F, p, path=M.path if path else None, built=b)
        r, dy = period_stats(tr, M, "", {"pts_cost": M.pts})
        r2, _ = period_stats(tr, M, "lo_", {"pct_cost": 0.00005})
        r3, _ = period_stats(tr, M, "hi_", {"pct_cost": 0.0002})
        g = (tr.pts / tr.atr).to_numpy() if len(tr) else np.zeros(0)
        rows.append({"version": ide.vname(p), **r, **{k: v for k, v in r2.items() if k.endswith(("p1_sh", "all_sum", "all_sh"))},
                     **{k: v for k, v in r3.items() if k.endswith(("all_sum", "all_sh", "p2_sum", "p3_sum"))},
                     "avg_R_gross": float(g.mean()) if len(g) else np.nan})
        daily[ide.vname(p)] = dy
        if keep:
            trades[ide.vname(p)] = tr
    return pd.DataFrame(rows), daily, trades


def pooled(Mn, Me, dn, de, vs):
    """Equal-weight NQ+ES daily % pnl on the union of their dates; per-period Sharpe and sums."""
    uni = pd.DatetimeIndex(sorted(set(Mn.d.date[Mn.lab]) | set(Me.d.date[Me.lab])))
    pn = uni.get_indexer(Mn.d.date[Mn.lab]); pe = uni.get_indexer(Me.d.date[Me.lab])
    rows = []
    for p in vs:
        v = ide.vname(p)
        s = np.zeros(len(uni)); s[pn] += dn[v][Mn.lab] / 2; s[pe] += de[v][Me.lab] / 2
        r = {"version": v}
        for nm, a, b in PERIODS + [("all", "2012-12-01", "2026-11-07")]:
            msk = (uni >= a) & (uni < b)
            r[f"pool_{nm}_sh"] = dl.lc.sharpe(s[msk]); r[f"pool_{nm}_sum"] = float(s[msk].sum())
        rows.append(r)
    return pd.DataFrame(rows), uni


def pick(idea, res):
    """Robust p1 score (NQ, or pooled for ideas 7-8) over ordered settings within categorical groups."""
    g = ide.grid_df(ide.versions(idea))
    g["version"] = res["version"].to_numpy()
    if idea in POOLED:
        own = res["pool_p1_sh"].to_numpy(float).copy(); ntr = (res["NQ_p1_n"] + res["ES_p1_n"]).to_numpy()
    else:
        own = res["NQ_p1_sh"].to_numpy(float).copy(); ntr = res["NQ_p1_n"].to_numpy()
    own[ntr < 30] = np.nan
    g["own"] = own
    res = res.copy()
    res["robust"] = dc.robust_score(g, "own", ordered=ide.ORDERED, categorical=ide.CATEGORICAL)
    best = int(np.nanargmax(res["robust"].to_numpy())) if np.isfinite(res["robust"]).any() else None
    return res, best


def screen(ideas_list):
    Mn, Me = Mkt("NQ"), Mkt("ES")
    print("NQ", Mn.d.date[Mn.lab].iloc[0].date(), Mn.d.date.iloc[-1].date(), int(Mn.lab.sum()), "days;",
          "ES", Me.d.date[Me.lab].iloc[0].date(), Me.d.date.iloc[-1].date(), int(Me.lab.sum()), "days", flush=True)
    summary = []
    for idea in ideas_list:
        vs = ide.versions(idea)
        rn, dn, _ = run_market(Mn, vs); re, de, _ = run_market(Me, vs)
        res = pd.concat([rn.add_prefix("NQ_").rename(columns={"NQ_version": "version"}),
                         re.drop(columns="version").add_prefix("ES_")], axis=1)
        pool, _ = pooled(Mn, Me, dn, de, vs)
        res = res.merge(pool, on="version")
        res, best = pick(idea, res)
        res.to_csv(dl.OUT / idea / "stage2_versions.csv", index=False)
        key = "pool" if idea in POOLED else "NQ"
        pk = res.iloc[best]
        p1 = pk[f"{key}_p1_sh"]
        alive = bool(p1 >= 0.3)
        npos = int((res[f"{key}_p1_sh"] > 0).sum())
        s = {"idea": idea, "versions": len(vs), "judged_on": key, "pick": pk.version, "robust": pk.robust,
             "p1_sh": p1, "p2_sh": pk[f"{key}_p2_sh"], "p3_sh": pk[f"{key}_p3_sh"],
             "NQ_p1_n": pk.NQ_p1_n, "NQ_p2_n": pk.NQ_p2_n, "NQ_p3_n": pk.NQ_p3_n,
             "ES_p1_sh": pk.ES_p1_sh, "ES_p2_sh": pk.ES_p2_sh, "ES_p3_sh": pk.ES_p3_sh,
             "p1_positive": npos, "p2_positive": int((res[f"{key}_p2_sh"] > 0).sum()),
             "p3_positive": int((res[f"{key}_p3_sh"] > 0).sum()),
             "screen": "passes first screen" if alive else "DEAD (pick p1 Sharpe < 0.3)"}
        summary.append(s)
        dl.log_trials([(idea, ide.vname(p), WINDOW) for p in vs])
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()}, flush=True)
        pd.DataFrame(summary).to_csv(dl.OUT / "stage2_screen_partial.csv", index=False)
    return pd.DataFrame(summary)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prep", "screen"])
    ap.add_argument("ideas", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "prep":
        for mk in ("NQ", "ES"):
            d, P, nw = prep(mk)
            print(mk, len(d), nw, d.date.iloc[nw].date(), d.date.iloc[-1].date(), len(P["po"]), flush=True)
        return
    s = screen(a.ideas or ide.IDEAS)
    s.to_csv(dl.OUT / ("stage2_screen.csv" if not a.ideas else f"stage2_screen_{'_'.join(a.ideas)}.csv"), index=False)


if __name__ == "__main__":
    main()
