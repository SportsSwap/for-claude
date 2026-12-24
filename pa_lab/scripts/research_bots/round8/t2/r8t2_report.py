"""Round 8 tester t2: generic evaluation of one idea (grid -> pick -> reports -> luck nulls) and markdown output."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

import lab_checks as lc
import r8t2_data as D
import r8t2_engine as E
import r8t2_stats as S

RES = D.LAB / "results" / "research_bots" / "round8" / "t2"
W = D.W


def evaluate(G, items, trades=None):
    """items [(v, spec)] or [(v, trades)] (trades given). Returns rows, trades list, pick index."""
    if trades is None:
        trades = S.run_versions(G, items)
    PM = S.period_masks(G)
    rows = [S.version_row(G, v, t, PM) for (v, _), t in zip(items, trades)]
    bi = S.robust_pick(rows)
    return rows, trades, bi


def per_year_table(G, t):
    if len(t["ep"]) == 0:
        return pd.DataFrame()
    days = G["days"][t["xi"] // W]
    yr = pd.DatetimeIndex(days.astype("datetime64[ns]")).year
    pnl = S.daily_pct(G, t)
    dyr = pd.DatetimeIndex(G["days"].astype("datetime64[ns]")).year
    nr = E.net(t, "real")
    out = []
    for y in sorted(set(dyr)):
        m = yr == y
        out.append({"year": y, "trades": int(m.sum()), "usd_mgc": round(float(nr[m].sum() * 10), 0),
                    "avg_usd": round(float(nr[m].mean() * 10), 1) if m.any() else np.nan,
                    "win%": round(float((nr[m] > 0).mean() * 100), 0) if m.any() else np.nan,
                    "sharpe": round(lc.sharpe(pnl[dyr == y]), 2)})
    return pd.DataFrame(out)


def pick_block(G, v, t, t_tv):
    """Everything reported for a pick (strict main, TradingView way beside it)."""
    PM = S.period_masks(G)
    out = {"version": v["name"]}
    for c in S.COSTS:
        out[f"sharpe_{c}"] = {k: round(x, 2) for k, x in S.sharpes(G, t, c, PM).items()}
    out["sharpe_tv_real"] = {k: round(x, 2) for k, x in S.sharpes(G, t_tv, "real", PM).items()}
    out["dollars_mgc"] = S.dollars(G, t, "real")
    out["dollars_mgc_tv"] = {k: out_v for k, out_v in S.dollars(G, t_tv, "real").items() if k != "per_year"}
    out["dollars_mgc_bad"] = {k: x for k, x in S.dollars(G, t, "bad").items() if k in ("usd_year", "avg_usd")}
    out["dollars_mgc_x2"] = {k: x for k, x in S.dollars(G, t, "x2").items() if k in ("usd_year", "avg_usd")}
    out["dollars_gc"] = {k: x for k, x in S.dollars(G, t, "gc", usd=100.0).items()
                         if k in ("usd_year", "avg_usd", "worst_month", "worst_drop")}
    tp = S.trade_period(G, t)
    out["trades_per_period"] = {p: int((tp == p).sum()) for p in ("p1", "p2", "p3")}
    nr = E.net(t, "real")
    out["usd_per_period"] = {p: round(float(nr[tp == p].sum() * 10), 0) for p in ("p1", "p2", "p3")}
    out["avg_gross_pts"] = float(E.gross(t).mean())
    out["exit_kinds"] = {k: int(c) for k, c in zip(("time", "stop", "target", "gap"), np.bincount(t["xk"], minlength=4))}
    tvp = S.trade_period(G, t_tv)
    ntv = E.net(t_tv, "real")
    out["usd_per_period_tv"] = {p: round(float(ntv[tvp == p].sum() * 10), 0) for p in ("p1", "p2", "p3")}
    return out


def holds_up(pb, v_row):
    s = pb["sharpe_real"]
    checks = {
        "Sharpe >= 0.5 in p1": s["p1"] >= 0.5, "Sharpe >= 0.5 in p2": s["p2"] >= 0.5, "Sharpe >= 0.5 in p3": s["p3"] >= 0.5,
        "profitable p2 and p3 (real cost)": pb["usd_per_period"]["p2"] > 0 and pb["usd_per_period"]["p3"] > 0,
        "profitable p2 and p3 at 0.02%": pb["sharpe_pct02"]["p2"] > 0 and pb["sharpe_pct02"]["p3"] > 0,
        ">= 30 trades per period": min(pb["trades_per_period"].values()) >= 30}
    return checks


# ------------------------------------------------------------------ luck nulls
def slot_shuffle_grid(G, rng):
    """Year-by-year slot shuffle of the flat minute grid (lab_checks.slot_shuffle within each calendar year)."""
    yrs = pd.DatetimeIndex(G["days"].astype("datetime64[ns]")).year.to_numpy()
    O, H, L, C = G["O"].copy(), G["H"].copy(), G["L"].copy(), G["C"].copy()
    slot = np.tile(np.arange(W), G["nd"])
    dayi = np.repeat(np.arange(G["nd"]), W)
    for y in np.unique(yrs):
        dd = np.flatnonzero(yrs == y)
        a, b = dd[0] * W, (dd[-1] + 1) * W
        a0 = max(a - 1, 0)
        o2, h2, l2, c2 = lc.slot_shuffle(O[a0:b], H[a0:b], L[a0:b], C[a0:b], dayi[a0:b], slot[a0:b], a - a0 if a > 0 else 1, rng)
        # keep the level continuous from the (already shuffled) previous year
        O[a0:b], H[a0:b], L[a0:b], C[a0:b] = o2, h2, l2, c2
    G2 = {k: v for k, v in G.items() if k not in ("O", "H", "L", "C")}
    G2.update(O=O, H=H, L=L, C=C)
    D._day_stats(G2)
    return G2


def familywise(real_stat, sims):
    """sims: draws x versions matrix of the statistic -> single (pick column handled by caller) and family p."""
    sims = np.asarray(sims, float)
    mx = np.nanmax(sims, axis=1)
    return float((1 + (mx >= real_stat).sum()) / (1 + len(mx)))


def stat_matrix(G, items_fn, trades_fn=None, key="p23"):
    """Run every version built by items_fn(G) and return the vector of real-cost Sharpes in period `key`."""
    items = items_fn(G)
    trades = trades_fn(G, items) if trades_fn else S.run_versions(G, items)
    PM = S.period_masks(G)
    out = []
    for t in trades:
        pnl = S.daily_pct(G, t)
        out.append(lc.sharpe(pnl[PM[key]]) if key != "all" else lc.sharpe(pnl))
    return np.array(out)


# ------------------------------------------------------------------ markdown
def md_table(df, cols=None, nd=2):
    if df is None or len(df) == 0:
        return "(none)\n"
    cols = cols or list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            x = r[c]
            if c in ("year", "trades", "n_p1", "n_p2", "n_p3", "n") and isinstance(x, (float, np.floating, int, np.integer)) \
                    and not (isinstance(x, float) and np.isnan(x)):
                vals.append(str(int(x)))
            elif isinstance(x, (float, np.floating)):
                vals.append("-" if np.isnan(x) else (f"{x:,.0f}" if abs(x) >= 100 else f"{x:.{nd}f}"))
            else:
                vals.append(str(x))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines) + "\n"


def versions_frame(rows):
    keep = ["family", "name", "pickable", "n_p1", "n_p2", "n_p3", "robust", "sh_p1", "sh_p2", "sh_p3", "sh_gross_p1",
            "sh_pct02_p2", "sh_pct02_p3", "avg_usd", "avg_gross_pts", "usd_p1", "usd_p2", "usd_p3"]
    df = pd.DataFrame(rows)
    for k in keep:
        if k not in df:
            df[k] = np.nan
    return df[keep]


def pick_md(pb, title):
    s, tv = pb["sharpe_real"], pb["sharpe_tv_real"]
    d = pb["dollars_mgc"]
    L = [f"### {title}: `{pb['version']}`", ""]
    L.append("| cost / fill model | p1 | p2 | p3 | all |")
    L.append("|---|---|---|---|---|")
    names = {"real": "real MGC cost (strict fills, MAIN)", "gross": "no cost", "pct005": "0.005% a round trip",
             "pct02": "0.02% a round trip", "x2": "2x real cost", "bad": "bad fills (+2 ticks a side)", "gc": "GC cost view"}
    for c in S.COSTS:
        x = pb[f"sharpe_{c}"]
        L.append(f"| {names[c]} | {x['p1']} | {x['p2']} | {x['p3']} | {x['all']} |")
    L.append(f"| TradingView way (touch fills, O-H-L-C order), real cost | {tv['p1']} | {tv['p2']} | {tv['p3']} | {tv['all']} |")
    L.append("")
    tpp = pb["trades_per_period"]
    L.append(f"- Trades p1/p2/p3: {tpp['p1']} / {tpp['p2']} / {tpp['p3']}; $ per period on 1 MGC: "
             f"{pb['usd_per_period']['p1']:,.0f} / {pb['usd_per_period']['p2']:,.0f} / {pb['usd_per_period']['p3']:,.0f}"
             f" (TradingView way {pb['usd_per_period_tv']['p1']:,.0f} / {pb['usd_per_period_tv']['p2']:,.0f} / "
             f"{pb['usd_per_period_tv']['p3']:,.0f}).")
    L.append(f"- 1 MGC, real cost: ${d['usd_year']:,.0f} a year, ${d['avg_usd']:.2f} a trade (gross "
             f"{pb['avg_gross_pts']:.2f} pts vs 0.324 cost), win rate {d['win']*100:.0f}%, worst month "
             f"${d['worst_month']:,.0f}, worst drop ${d['worst_drop']:,.0f}, longest losing streak "
             f"{d['max_losing_streak']} trades, without the best 1% ({d['n_best1pct']} trades) ${d['usd_wo_best1pct']:,.0f} in total.")
    L.append(f"- Buys {d['buys_n']} trades ${d['buys_usd']:,.0f}; sells {d['sells_n']} trades ${d['sells_usd']:,.0f}. "
             f"Median hold {d['hold_median_min']:.0f} minutes.")
    L.append(f"- 2x cost ${pb['dollars_mgc_x2']['usd_year']:,.0f} a year; bad fills ${pb['dollars_mgc_bad']['usd_year']:,.0f} "
             f"a year; GC ($100/pt) ${pb['dollars_gc']['usd_year']:,.0f} a year (worst drop ${pb['dollars_gc']['worst_drop']:,.0f}). "
             f"Exits: {pb['exit_kinds']}.")
    L.append("")
    return "\n".join(L)


def save_json(path, obj):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if np.isnan(o) else float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return str(o)
    Path(path).write_text(json.dumps(obj, indent=1, default=conv))
