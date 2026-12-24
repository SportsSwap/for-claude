"""Round 8 tester t2: run many versions at once, period Sharpes, robust pick, dollars, luck helpers, TRIALS log."""
from __future__ import annotations

import datetime as dt
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(LAB / "scripts"))
sys.path.insert(0, str(HERE))
import lab_checks as lc  # noqa: E402
import r8t2_engine as E  # noqa: E402
from r8t2_data import W  # noqa: E402

TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
USD = 10.0                       # MGC $ per point
PERIODS = [("p1", dt.date(2012, 12, 1), dt.date(2021, 10, 1)), ("p2", dt.date(2021, 10, 1), dt.date(2024, 8, 1)),
           ("p3", dt.date(2024, 8, 1), dt.date(2026, 1, 1))]
COSTS = ("real", "gross", "pct005", "pct02", "x2", "bad", "gc")


def period_masks(G):
    d = pd.DatetimeIndex(G["days"].astype("datetime64[ns]"))
    out = {}
    for name, a, b in PERIODS:
        out[name] = np.asarray((d >= pd.Timestamp(a)) & (d < pd.Timestamp(b)))
    out["p23"] = out["p2"] | out["p3"]
    out["all"] = np.ones(len(d), bool)
    return out


def run_versions(G, items, mode="strict"):
    """items = [(version_dict, spec_dict)] -> list of trade dicts (one per version, same order)."""
    sizes = [len(s["kind"]) for _, s in items]
    sp = E.concat([s for _, s in items])
    t = E.simulate(G, sp, mode=mode)
    edges = np.r_[0, np.cumsum(sizes)]
    vid = np.searchsorted(edges, t["sid"], side="right") - 1
    out = []
    for k in range(len(items)):
        msk = vid == k
        d = {kk: v[msk] for kk, v in t.items()}
        d["sid"] = d["sid"] - edges[k]              # row number inside this version's spec
        out.append(d)
    return out


def daily_pct(G, t, cost="real"):
    """Daily % pnl over all gold days; each trade booked on the gold day it exits."""
    pnl = np.zeros(G["nd"])
    if len(t["ep"]):
        np.add.at(pnl, np.asarray(t["xi"]) // W, E.net(t, cost) / np.asarray(t["ep"]) * 100.0)
    return pnl


def trade_period(G, t):
    """Period name per trade (by exit day)."""
    d = pd.DatetimeIndex(G["days"][np.asarray(t["xi"]) // W].astype("datetime64[ns]"))
    lab = np.full(len(d), "", object)
    for name, a, b in PERIODS:
        lab[(d >= pd.Timestamp(a)) & (d < pd.Timestamp(b))] = name
    return lab


def sharpes(G, t, cost="real", PM=None):
    PM = PM or period_masks(G)
    pnl = daily_pct(G, t, cost)
    return {k: lc.sharpe(pnl[m]) for k, m in PM.items()}


def version_row(G, v, t, PM=None):
    """One summary row: Sharpe per period for every cost model, trades per period, $ and avg $ (real cost)."""
    PM = PM or period_masks(G)
    row = dict(v)
    tp = trade_period(G, t)
    nr = E.net(t, "real")
    for p in ("p1", "p2", "p3"):
        row[f"n_{p}"] = int((tp == p).sum())
        row[f"usd_{p}"] = float(nr[tp == p].sum() * USD)
    row["n_all"] = int(len(nr))
    row["avg_usd"] = float(nr.mean() * USD) if len(nr) else np.nan
    row["avg_gross_pts"] = float(E.gross(t).mean()) if len(nr) else np.nan
    for c in COSTS:
        s = sharpes(G, t, c, PM)
        for p in ("p1", "p2", "p3", "p23", "all"):
            row[f"sh_{c}_{p}" if c != "real" else f"sh_{p}"] = s[p]
    return row


def robust_pick(rows, min_trades=30):
    """rows: list of dicts with 'family', 'gi' (grid index tuple), 'sh_p1', 'n_p1', 'pickable'.
    Adds 'robust' (own p1 Sharpe averaged with +/-1 neighbours inside the family) and returns the pick's index."""
    fams = {}
    for i, r in enumerate(rows):
        if r.get("pickable", True):
            fams.setdefault(r["family"], {})[tuple(r["gi"])] = i
    for fam, m in fams.items():
        sc = lc.robust({gi: rows[i]["sh_p1"] for gi, i in m.items()})
        for gi, i in m.items():
            rows[i]["robust"] = sc[gi]
    best, bi = -np.inf, None
    for i, r in enumerate(rows):
        if r.get("pickable", True) and r["n_p1"] >= min_trades and r["robust"] > best:
            best, bi = r["robust"], i
    return bi


def family_pick(rows, fam, min_trades=30):
    best, bi = -np.inf, None
    for i, r in enumerate(rows):
        if r["family"] == fam and r.get("pickable", True) and r["n_p1"] >= min_trades and r.get("robust", -9) > best:
            best, bi = r["robust"], i
    return bi


def positive_counts(rows, keys=("sh_p1", "sh_p2", "sh_p3")):
    pk = [r for r in rows if r.get("pickable", True)]
    out = {k: sum(1 for r in pk if r[k] > 0) for k in keys}
    out["all3"] = sum(1 for r in pk if all(r[k] > 0 for k in keys))
    out["of"] = len(pk)
    return out


# ------------------------------------------------------------------ dollars
def dollars(G, t, cost="real", usd=USD):
    """Dollar report per 1 contract (MGC by default)."""
    n = len(t["ep"])
    if n == 0:
        return {"trades": 0}
    order = np.argsort(t["xi"], kind="stable")
    tt = {k: np.asarray(v)[order] for k, v in t.items()}
    usd_tr = E.net(tt, cost) * usd
    days = G["days"][tt["xi"] // W]
    ser = pd.Series(usd_tr, index=pd.DatetimeIndex(days.astype("datetime64[ns]")))
    yearly = ser.groupby(ser.index.year).sum()
    monthly = ser.groupby([ser.index.year, ser.index.month]).sum()
    eq = np.cumsum(usd_tr)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    streak = cur = 0
    for x in usd_tr:
        cur = cur + 1 if x < 0 else 0
        streak = max(streak, cur)
    k = max(1, int(math.ceil(0.01 * n)))
    srt = np.sort(usd_tr)
    nyears = (pd.Timestamp(G["days"][-1]) - pd.Timestamp(G["days"][0])).days / 365.25
    side = tt["side"]
    hold = (tt["xi"] - tt["ei"]).astype(float)
    return {"trades": int(n), "usd_total": float(usd_tr.sum()), "usd_year": float(usd_tr.sum() / nyears),
            "avg_usd": float(usd_tr.mean()), "win": float((usd_tr > 0).mean()),
            "worst_month": float(monthly.min()), "worst_drop": dd, "max_losing_streak": int(streak),
            "usd_wo_best1pct": float(srt[:-k].sum()), "n_best1pct": k,
            "buys_n": int((side == 1).sum()), "buys_usd": float(usd_tr[side == 1].sum()),
            "sells_n": int((side == -1).sum()), "sells_usd": float(usd_tr[side == -1].sum()),
            "hold_median_min": float(np.median(hold)), "hold_mean_min": float(hold.mean()),
            "per_year": {int(y): round(float(v), 0) for y, v in yearly.items()},
            "trades_per_year": {int(y): int(c) for y, c in ser.groupby(ser.index.year).size().items()}}


# ------------------------------------------------------------------ luck
def deflated_sharpe(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado probability that the true Sharpe > 0 after n_tr trials (as round 5's r5m_core)."""
    from scipy.stats import kurtosis, norm, skew
    pnl = np.asarray(pnl, float)
    sr_ann = lc.sharpe(pnl)
    sr = sr_ann / math.sqrt(252)
    sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": round(float(norm.cdf(z)), 4), "sr0_ann": round(float(sr0 * math.sqrt(252)), 3),
            "sharpe_ann": round(sr_ann, 3), "n_trials": int(n_tr)}


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def luck_basic(G, t, n_versions_idea, n_versions_all, sd_ann_versions):
    """t-test on net % per trade (Bonferroni idea / all r8t2), 10,000 trade-order reshuffles ($), deflated Sharpe."""
    r = E.net(t, "real") / np.asarray(t["ep"]) * 100
    tt = lc.ttest_R(r, n_versions_idea)
    tt["p_bonf_all_r8t2"] = float(min(1.0, tt["p"] * n_versions_all)) if not np.isnan(tt["p"]) else np.nan
    usd = E.net({k: np.asarray(v)[np.argsort(t["xi"], kind="stable")] for k, v in t.items()}, "real") * USD
    mc = lc.trade_order_mc(usd, n=10000, seed=1)
    pnl = daily_pct(G, t)
    ds = deflated_sharpe(pnl, max(n_trials(), 2), sd_ann_versions)
    return {"ttest": tt, "mc_usd": mc, "deflated": ds}


def log_trials(rows):
    """rows = [(idea, version, data_window)] -> one append."""
    today = "2026-12-24"
    txt = "".join(f"r8t2,{i},{v},{w},{today}\n" for i, v, w in rows)
    with open(TRIALS, "a") as f:
        f.write(txt)


def fmt(x, nd=2):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "-"
    if isinstance(x, (int, np.integer)):
        return f"{x:,}"
    return f"{x:,.{nd}f}"
