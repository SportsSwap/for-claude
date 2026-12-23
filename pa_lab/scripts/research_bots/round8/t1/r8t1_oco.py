"""R8-T1 idea 2 (dip_oco): stage 2 on Dukascopy NQ + ES minutes Dec 2012 - Dec 2025, pooled pick, luck tests, report.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round8/t1/r8t1_oco.py grid|luck|report
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402
import r8t1_grids as gr  # noqa: E402

rd, en, lc = co.rd, co.en, co.lc
import r7t1_ideas as ri  # noqa: E402

IDEA = "dip_oco"
OUTD = co.OUT / IDEA
_C = {}
BIG = 1e12


def make_ctx(M):
    C = ri.Ctx(M)
    T = C.T
    nx = np.maximum(T.nxt, 0)
    ci_n = np.where(T.has_next, M.ci[nx], -1)
    oi_n = np.where(T.has_next, M.oi[nx], -1)
    b = T.before(15, 55, "next")
    b = np.where((b < 0) | (b >= ci_n), ci_n - 1, b)
    C.a, C.b, C.x = oi_n, b, ci_n
    C.valid = T.has_next & (oi_n > M.ci) & (b >= oi_n) & (ci_n > b) & np.isfinite(C.F["atr14"])
    return C


def ctx(mk):
    if mk not in _C:
        _C[mk] = make_ctx(rd.market(mk))
    return _C[mk]


def table(C, v, leg=None):
    """Per-session order table + signal mask for version v (leg = None OCO, 'limit' or 'stop' alone)."""
    F = C.F
    c, at = F["c"], F["atr14"]
    with np.errstate(invalid="ignore"):
        s = F["ibs"] < 0.25
    if v["G"] == "G1":
        s = s & F["stretch"]
    k = v.get("k", 0.25); sU = v.get("s", 0.1)
    E = v.get("E", "E0"); P = v.get("P", "P0")
    tab = {"a": C.a, "b": C.b, "x": C.x, "L": c - k * at, "U": c + sU * at, "tL": c.copy(),
           "tU": {"E0": np.full(len(c), np.nan), "E1": 0.5 * at, "E2": 1.0 * at}[E],
           "sU": c - 0.5 * at if P == "P1" else np.full(len(c), np.nan)}
    if leg == "limit":
        tab["U"] = np.full(len(c), BIG)
    elif leg == "stop":
        tab["L"] = np.full(len(c), -BIG)
    return tab, s & C.valid & C.M.lab


def requests(tab, sig):
    idx = np.flatnonzero(sig)
    R = {k: np.asarray(v)[idx] for k, v in tab.items()}
    R["sig"] = idx
    return R


def trades(C, v, leg=None, touch=False, sig=None):
    tab, s = table(C, v, leg)
    if sig is not None:
        s = sig
    t = co.oco_simulate(C.M.P, requests(tab, s), touch=touch)
    return rd.trade_table(C.M, t, C.M.pts)


def costs(M, t):
    if not len(t):
        z = np.zeros(0)
        return {k: z for k in ("real", "x2", "bad", "0.005%", "0.02%", "gross", "nnq")}
    p = M.pts
    return {"real": co.net_pts(t, p), "x2": co.net_pts(t, 2 * p),
            "bad": co.net_pts(t, p, bad_ticks=2, slip=co.oco_slip_sides), "0.005%": co.net_pts(t, 0, pct=5e-5),
            "0.02%": co.net_pts(t, 0, pct=2e-4), "gross": co.net_pts(t, 0), "nnq": co.net_pts(t, rd.NNQ_PTS)}


def pooled(Cn, Ce, tn, te, kind="real"):
    dn = rd.daily_pct(Cn.M, tn, costs(Cn.M, tn)[kind]); de = rd.daily_pct(Ce.M, te, costs(Ce.M, te)[kind])
    s1 = pd.Series(dn[Cn.M.lab], index=Cn.M.dates[Cn.M.lab]); s2 = pd.Series(de[Ce.M.lab], index=Ce.M.dates[Ce.M.lab])
    x = pd.concat([s1, s2], axis=1, sort=True).fillna(0).sum(axis=1) / 2
    return x


def version_row(Cn, Ce, tn, te):
    row = {}
    for mk, C, t in (("NQ", Cn, tn), ("ES", Ce, te)):
        cs = costs(C.M, t)
        ps = rd.period_stats(C.M, t, cs["real"])
        for nm, q in ps.items():
            row[f"{mk}_{nm}_tr"] = q["trades"]; row[f"{mk}_{nm}_sh"] = q["sharpe"]; row[f"{mk}_{nm}_pts"] = q["sum_pts"]
        row[f"{mk}_avg_pts"] = float(cs["real"].mean()) if len(t) else np.nan
    for kind in ("real", "0.02%", "x2", "bad"):
        x = pooled(Cn, Ce, tn, te, kind)
        sh = co.period_sharpes(x.index, x.to_numpy())
        for nm, v in sh.items():
            row[f"pool_{nm}_sh" + ("" if kind == "real" else f"_{kind}")] = v
    for nm in ("p1", "p2", "p3", "all"):
        row[f"pool_{nm}_tr"] = row[f"NQ_{nm}_tr"] + row[f"ES_{nm}_tr"]
    return row


def grid():
    Cn, Ce = ctx("NQ"), ctx("ES")
    rows = []
    t0 = time.time()
    for v in gr.dip_oco_versions():
        r = {"version": v["name"], "kind": "grid"}
        r.update(version_row(Cn, Ce, trades(Cn, v), trades(Ce, v)))
        rows.append(r)
    for v in gr.dip_oco_report_rows():
        vv = dict(v); vv.setdefault("k", 0.25); vv.setdefault("s", 0.1)
        r = {"version": v["name"], "kind": "report"}
        r.update(version_row(Cn, Ce, trades(Cn, vv, v["leg"]), trades(Ce, vv, v["leg"])))
        rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(OUTD / "stage2_versions.csv", index=False)
    co.log_trials([(IDEA, n, "Dukascopy NQ+ES Dec2012-Dec2025 (p1 pick; p2/p3 reported)") for n in df.version])
    print(f"{len(df)} rows {time.time() - t0:.0f}s")
    return df


def do_pick(df=None):
    df = pd.read_csv(OUTD / "stage2_versions.csv") if df is None else df
    vs = gr.dip_oco_versions()
    g = df[df.kind == "grid"].reset_index(drop=True)
    nb = gr.neighbours(vs, {"k": [0.25, 0.5], "s": [0.1, 0.25], "E": ["E1", "E2"]})
    j, rob, robs = co.pick(g.pool_p1_sh.to_numpy(), nb, g.pool_p1_tr.to_numpy())
    return vs[j], rob, g.iloc[j], g, robs


# ------------------------------------------------------------------ luck
def daily_for_sig(C, tab, sig):
    M = C.M
    r = co.oco_raw(M.P, requests(tab, sig))
    out = np.zeros(M.n)
    if len(r[0]):
        so = M.sess_of_bar(r[3])
        net = (r[4] - r[2]) - M.pts
        np.add.at(out, so, net / r[2] * 100)
    return out


def shifted(sig, lab, s):
    out = sig.copy(); idx = np.flatnonzero(lab); out[idx] = np.roll(sig[idx], s)
    return out


def luck(step=5):
    """Day-shift placebo over the whole DAY family run in stage 2 (48 grid + 16 report rows; idea 1 died at the gate)."""
    Cn, Ce = ctx("NQ"), ctx("ES")
    fam = [(v, None) for v in gr.dip_oco_versions()]
    for v in gr.dip_oco_report_rows():
        vv = dict(v); vv.setdefault("k", 0.25); vv.setdefault("s", 0.1)
        fam.append((vv, v["leg"]))
    built = [(table(Cn, v, leg), table(Ce, v, leg)) for v, leg in fam]
    uni = pd.DatetimeIndex(sorted(set(Cn.M.dates[Cn.M.lab]) | set(Ce.M.dates[Ce.M.lab])))
    pn, pe = uni.get_indexer(Cn.M.dates[Cn.M.lab]), uni.get_indexer(Ce.M.dates[Ce.M.lab])
    nlab = int(Cn.M.lab.sum())
    shifts = np.r_[0, np.arange(63, nlab - 63, step)]
    mat = np.empty((len(shifts), len(fam)))
    t0 = time.time()
    for si, s in enumerate(shifts):
        for j, ((tn, sn), (te, se)) in enumerate(built):
            dn = daily_for_sig(Cn, tn, shifted(sn, Cn.M.lab, s) & Cn.valid)
            de = daily_for_sig(Ce, te, shifted(se, Ce.M.lab, s) & Ce.valid)
            x = np.zeros(len(uni)); x[pn] += dn[Cn.M.lab] / 2; x[pe] += de[Ce.M.lab] / 2
            mat[si, j] = lc.sharpe(x)
        if si % 50 == 0:
            print(f"shift {si}/{len(shifts)} {time.time() - t0:.0f}s", flush=True)
    co.SCR.mkdir(parents=True, exist_ok=True)
    np.save(co.SCR / "oco_dayshift.npy", mat)
    pd.DataFrame({"version": [v["name"] for v, _ in fam]}).to_csv(co.SCR / "oco_dayshift_names.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    {"grid": grid, "luck": luck}[sys.argv[1]]()
