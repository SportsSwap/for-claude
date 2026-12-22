"""R7-T1 stage 2: every declared version of the ideas that passed (or have no) gate, on Dukascopy NQ and ES minutes
Dec 2012 - Dec 2025; pick on p1 (robust score), first screen.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round7/t1/r7t1_run.py grid
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402

lc = rd.lc
STAGE2 = ["dip_limit_day", "close_pressure_fade", "last_hour_fade", "weak_mornings", "pre_holiday", "fear_night"]
POOLED = {"pre_holiday"}
_CTX = {}


def ctx(mk):
    if mk not in _CTX:
        _CTX[mk] = ri.Ctx(rd.market(mk))
    return _CTX[mk]


def trades(C, p, touch=False, sig_override=None):
    tab, sig = ri.build(C, p)
    if sig_override is not None:
        sig = sig_override
    tr = en.simulate(C.M.P, ri.to_requests(tab, sig, C.M.lab), touch=touch)
    return rd.trade_table(C.M, tr, C.M.pts)


def costs(M, t):
    """Net points per trade for each cost case."""
    if not len(t):
        z = np.zeros(0)
        return {k: z for k in ("real", "x2", "bad", "0.005%", "0.02%", "gross")}
    return {"real": en.net_points(t, M.pts), "x2": en.net_points(t, 2 * M.pts),
            "bad": en.net_points(t, M.pts, bad_ticks=2), "0.005%": en.net_points(t, 0.0, pct=0.00005),
            "0.02%": en.net_points(t, 0.0, pct=0.0002), "gross": en.net_points(t, 0.0)}


def version_row(C, t):
    M = C.M
    cs = costs(M, t)
    row = {}
    ps = rd.period_stats(M, t, cs["real"])
    for nm, v in ps.items():
        row[f"{nm}_tr"] = v["trades"]; row[f"{nm}_sh"] = v["sharpe"]; row[f"{nm}_pts"] = v["sum_pts"]
    for k in ("x2", "bad", "0.02%", "0.005%", "gross"):
        q = rd.period_stats(M, t, cs[k])
        row[f"all_sh_{k}"] = q["all"]["sharpe"]
        for nm in ("p1", "p2", "p3"):
            row[f"{nm}_sh_{k}"] = q[nm]["sharpe"]
    row["avg_pts_real"] = float(cs["real"].mean()) if len(t) else np.nan
    row["hours"] = float(t.hours.mean()) if len(t) else np.nan
    return row


def pooled_daily(Cn, Ce, tn, te, kind="real"):
    """Equal-weight NQ+ES daily % on the union of session dates (half of each market's daily %)."""
    dn = rd.daily_pct(Cn.M, tn, costs(Cn.M, tn)[kind]); de = rd.daily_pct(Ce.M, te, costs(Ce.M, te)[kind])
    uni = pd.DatetimeIndex(sorted(set(Cn.M.dates[Cn.M.lab]) | set(Ce.M.dates[Ce.M.lab])))
    x = np.zeros(len(uni))
    x[uni.get_indexer(Cn.M.dates[Cn.M.lab])] += dn[Cn.M.lab] / 2
    x[uni.get_indexer(Ce.M.dates[Ce.M.lab])] += de[Ce.M.lab] / 2
    return uni, x


def pooled_row(Cn, Ce, tn, te):
    row = {}
    for kind in ("real", "0.02%"):
        uni, x = pooled_daily(Cn, Ce, tn, te, kind)
        for nm, a, b in rd.PERIODS + [("all", "2012-12-01", "2026-01-01")]:
            m = (uni >= a) & (uni < b)
            row[f"pool_{nm}_sh" + ("" if kind == "real" else "_0.02%")] = lc.sharpe(x[m])
            if kind == "real":
                tr = 0
                for C, t in ((Cn, tn), (Ce, te)):
                    if len(t):
                        tr += int(C.M.pmask[nm][t.s_in.to_numpy()].sum())
                row[f"pool_{nm}_tr"] = tr
    return row


def grid():
    Cn, Ce = ctx("NQ"), ctx("ES")
    out = {}
    t0 = time.time()
    for idea in STAGE2:
        rows = []
        for p in ri.versions(idea):
            tn, te = trades(Cn, p), trades(Ce, p)
            r = {"version": p["name"]}
            r.update({f"NQ_{k}": v for k, v in version_row(Cn, tn).items()})
            r.update({f"ES_{k}": v for k, v in version_row(Ce, te).items()})
            if idea in POOLED:
                r.update(pooled_row(Cn, Ce, tn, te))
            rows.append(r)
        df = pd.DataFrame(rows)
        df.to_csv(rd.OUT / idea / "stage2_versions.csv", index=False)
        out[idea] = df
        print(f"{idea}: {len(df)} versions, {time.time() - t0:.0f}s", flush=True)
    return out


def pick(idea, df, side=None):
    """Robust p1 pick (>= 30 p1 trades); returns (row index, robust score)."""
    vs = ri.versions(idea)
    key = "pool_p1_sh" if idea in POOLED else "NQ_p1_sh"
    ntr = "pool_p1_tr" if idea in POOLED else "NQ_p1_tr"
    vals = df[key].to_numpy(float)
    rob = ri.robust_scores(vs, vals)
    ok = df[ntr].to_numpy() >= 30
    if side is not None:
        ok &= np.array([q.get("side") == side for q in vs])
    if not ok.any():
        return None, np.nan, rob
    j = int(np.nanargmax(np.where(ok, rob, -np.inf)))
    return j, float(rob[j]), rob


def screen_all(G=None):
    if G is None:
        G = {i: pd.read_csv(rd.OUT / i / "stage2_versions.csv") for i in STAGE2}
    res = []
    for idea, df in G.items():
        subs = [("long", "long"), ("short", "short")] if idea == "dip_limit_day" else [(None, None)]
        for unit, side in subs:
            j, sc, rob = pick(idea, df, side)
            pre = "pool_" if idea in POOLED else "NQ_"
            mask = np.ones(len(df), bool) if side is None else np.array([q.get("side") == side for q in ri.versions(idea)])
            d = df[mask]
            row = {"idea": idea, "unit": unit or "-", "versions": int(mask.sum())}
            for nm in ("p1", "p2", "p3"):
                row[f"pos_{nm}"] = int((d[f"{pre}{nm}_sh"] > 0).sum())
            row["pos_all3"] = int(((d[f"{pre}p1_sh"] > 0) & (d[f"{pre}p2_sh"] > 0) & (d[f"{pre}p3_sh"] > 0)).sum())
            if j is None:
                row.update({"pick": "none (no version with 30 p1 trades)", "robust": np.nan, "p1": np.nan,
                            "p2": np.nan, "p3": np.nan, "screen": "DEAD"})
            else:
                r = df.iloc[j]
                row.update({"pick": r.version, "robust": sc, "p1": r[f"{pre}p1_sh"], "p2": r[f"{pre}p2_sh"],
                            "p3": r[f"{pre}p3_sh"], "screen": "passes" if r[f"{pre}p1_sh"] >= 0.3 else "DEAD"})
            res.append(row)
    S = pd.DataFrame(res)
    S.to_csv(rd.OUT / "stage2_screen.csv", index=False)
    print(rd.md(S, 2))
    return S


def log_all():
    rows = []
    for idea in ri.IDEAS:
        for p in ri.versions(idea):
            if idea == "weak_close_night":
                win = "Yahoo ^NDX/^GSPC 1993-2012 gate only (E1 versions; died at the gate; E2 not run)"
            elif idea in ("dip_limit_day", "close_pressure_fade", "pre_holiday"):
                win = ("Yahoo ^NDX/^GSPC 1993-2012 gate + Dukascopy USATECHIDXUSD Dec 2012 - 31 Dec 2025 (pick p1) "
                       "and USA500IDXUSD unchanged")
            else:
                win = "Dukascopy USATECHIDXUSD Dec 2012 - 31 Dec 2025 (pick p1) and USA500IDXUSD unchanged"
            rows.append((idea, p["name"], win))
    rd.log_trials(rows)
    print("logged", len(rows))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "grid"
    if cmd == "grid":
        G = grid()
        screen_all(G)
    elif cmd == "screen":
        screen_all()
    elif cmd == "log":
        log_all()
