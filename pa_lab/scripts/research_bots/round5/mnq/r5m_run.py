"""R5-M runner. LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round5/mnq/r5m_run.py <step>
steps: intraday (ideas 1, 2, 7 on NQ and ES), daily (ideas 3, 6), shuffle <n> <seed> (slot-shuffle null for 1/2/7),
dayshift (placebo for 3/6), trials (log every version once).
"""
import datetime as dt
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5m_core as core  # noqa: E402
import r5m_data as data  # noqa: E402
import r5m_intraday as I  # noqa: E402
import r5m_daily as D  # noqa: E402

lc = core.lc
OUT = core.OUT
SCR = data.CACHE

# ------------------------------------------------------------------ grids (as declared)
G1 = {"vm": [1.0, 1.25, 1.5], "L": [14, 20], "exit": ["check", "resting", "check+2R"]}
G2 = {"g": [0.0, 0.25, 0.5, 1.0], "stop": [0.0, 0.0015, 0.003]}
G7 = {"entry": ["A", "B"], "stop": ["full", "half"], "target": [1, 2, 3, 5, 10, None]}
G3 = {"rebal": ["monthly", "weekly", "daily"], "vol_n": [20, 60], "dir": ["long-short", "long-only"]}
G6 = [("S1", s, u, k) for s in (1.5, 2.0, 3.0) for u in (4, 1) for k in (True, False)] + \
     [("S2", s, u, False) for s in (1.5, 2.0, 3.0) for u in (4, 1)]
MAIN = {"i1": (1.0, 14, "check"), "i2": (0.0, 0.0), "i7": ("A", "full", 10), "i3": ("monthly", 60, "long-short"),
        "i6": [("S1", 2.0, 4, True), ("S2", 2.0, 4, False)]}


def vname(idea, v):
    return idea + ":" + ",".join(str(x) for x in v)


def grid_items(G):
    keys = list(G)
    for ix in itertools.product(*[range(len(G[k])) for k in keys]):
        yield ix, tuple(G[k][i] for k, i in zip(keys, ix))


# ------------------------------------------------------------------ metrics
def metrics_intraday(tr, days, mk):
    m = core.MARKETS[mk]
    row = {"trades": len(tr)}
    for nm, kw in (("main", {"cost_pts": m["main"]}), ("lab", {"cost_pts": m["lab"]}), ("x2", {"cost_pts": m["x2"]}),
                   ("lo", {"cost_pct": core.PCT_LO}), ("hi", {"cost_pct": core.PCT_HI}),
                   ("sized", {"cost_pts": m["main"], "sized": True}), ("gross", {})):
        pnl = core.daily_from_trades(tr, days, **kw)
        for p, a, b in core.all_bounds():
            msk = (days >= a) & (days < b)
            row[f"{p}_{nm}"] = round(lc.sharpe(pnl[msk]), 3)
    for p, a, b in core.all_bounds():
        row[f"{p}_trades"] = int(((tr.day >= a) & (tr.day < b)).sum()) if len(tr) else 0
        row[f"{p}_usd"] = round(float(core.usd(tr[(tr.day >= a) & (tr.day < b)], m["main"], m["usd_pt"]).sum()), 0)
    return row


def full_report(tr, days, mk, n_versions, close_for_bh, sd_ann):
    m = core.MARKETS[mk]
    pnl = core.daily_from_trades(tr, days, cost_pts=m["main"])
    r = core.trade_pct(tr, cost_pts=m["main"])
    rep = {"periods": lc.per_period(days, pnl, tr.day.to_numpy(), r, core.all_bounds()).round(3).to_dict("records"),
           "per_year": lc.per_year(days, pnl, tr.day.to_numpy(), r).round(3).to_dict("records"),
           "usd_main": core.dollar_report(tr, m["main"], m["usd_pt"]),
           "usd_lab": core.dollar_report(tr, m["lab"], m["usd_pt"]),
           "usd_x2": core.dollar_report(tr, m["x2"], m["usd_pt"]),
           "buy_hold_1_contract": core.buy_hold_usd(days, close_for_bh, m["usd_pt"]),
           "ttest_net_pct": lc.ttest_R(r, n_versions)}
    if "risk" in tr and (tr.risk > 0).all():
        R = (tr.side * (tr.exit - tr.entry) - m["main"]) / tr.risk
        rep["ttest_R"] = lc.ttest_R(R.to_numpy(), n_versions)
        rep["mc_R"] = lc.trade_order_mc(R.to_numpy(), n=10000)
    rep["mc_usd"] = lc.trade_order_mc(core.usd(tr, m["main"], m["usd_pt"]), n=10000)
    rep["deflated"] = core.deflated_sharpe(pnl, core.n_trials(), sd_ann)
    rep["no_top1pct_sharpe"] = None
    return rep


def pick(rows, G):
    sh = {r["ix"]: r["p1_main"] for r in rows}
    rob = lc.robust(sh)
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    return max(rows, key=lambda r: r["robust_p1"])


# ------------------------------------------------------------------ intraday ideas
def load_grid(mk):
    f = SCR / f"grid_{mk}.npz"
    if f.exists():
        z = np.load(f)
        g = object.__new__(core.Grid)
        g.days, g.o, g.h, g.l, g.c, g.v = (z[k] for k in ("days", "o", "h", "l", "c", "v"))
        g.finish()
        return g
    g = core.Grid(data.load_minutes(core.MARKETS[mk]["sym"]))
    np.savez(f, days=g.days, o=g.o, h=g.h, l=g.l, c=g.c, v=g.v)
    return g


def run_versions(g, mk):
    """All declared versions of ideas 1, 2, 7 on grid g: {idea: [(ix, v, trades)]}."""
    out = {"i1": [], "i2": [], "i7": []}
    sig = {L: I.noise_sigma(g, L) for L in G1["L"]}
    for ix, v in grid_items(G1):
        out["i1"].append((ix, v, I.noise_trades(g, sig[v[1]], v[0], v[2])))
    for ix, v in grid_items(G2):
        out["i2"].append((ix, v, I.last30_trades(g, v[0], v[1])))
    for ix, v in grid_items(G7):
        out["i7"].append((ix, v, I.orb_trades(g, v[0], v[1], v[2])))
    return out


def intraday():
    res = {}
    for mk in ("NQ", "ES"):
        t0 = time.time()
        g = load_grid(mk)
        print(mk, "grid", g.c.shape, dt.date.fromordinal(int(g.days[0])), dt.date.fromordinal(int(g.days[-1])),
              f"{time.time() - t0:.0f}s", flush=True)
        vers = run_versions(g, mk)
        for idea, lst in vers.items():
            rows = []
            for ix, v, tr in lst:
                row = {"ix": ix, "version": vname(idea, v), **metrics_intraday(tr, g.days, mk)}
                rows.append(row)
            res[(mk, idea)] = (rows, {r[1]: r[2] for r in lst}, g)
            pd.DataFrame(rows).drop(columns="ix").to_csv(OUT / f"{idea}_{'noise_area' if idea == 'i1' else 'last30' if idea == 'i2' else 'orb5'}" / f"grid_{mk}.csv", index=False)
        print(mk, "done", f"{time.time() - t0:.0f}s", flush=True)
    folders = {"i1": "i1_noise_area", "i2": "i2_last30", "i7": "i7_orb5"}
    Gs = {"i1": G1, "i2": G2, "i7": G7}
    summary = {}
    for idea in ("i1", "i2", "i7"):
        rows, trs, g = res[("NQ", idea)]
        pk = pick(rows, Gs[idea])
        sd_ann = float(np.std([r["p1_main"] for r in rows], ddof=1))
        v = tuple(Gs[idea][k][i] for k, i in zip(Gs[idea], pk["ix"]))
        tr = trs[v]
        rep = {"pick": pk["version"], "pick_row": {k: x for k, x in pk.items() if k != "ix"},
               "main_version": vname(idea, MAIN[idea]),
               "main_row": {k: x for k, x in rows[[r["version"] for r in rows].index(vname(idea, MAIN[idea]))].items() if k != "ix"},
               "n_versions": len(rows), "versions_positive_p1_main": int(sum(r["p1_main"] > 0 for r in rows)),
               "versions_positive_all_main": int(sum(r["all_main"] > 0 for r in rows)),
               "screen": "DEAD (p1 < 0.3)" if pk["p1_main"] < 0.3 else "survives screen"}
        rep.update(full_report(tr, g.days, "NQ", len(rows), g.last, sd_ann))
        # touch-fill variant of a target version
        if idea == "i7" and v[2] is not None:
            tt = I.orb_trades(g, v[0], v[1], v[2], touch=True)
            rep["touch_variant"] = metrics_intraday(tt, g.days, "NQ")
        if idea == "i1" and v[2] == "check+2R":
            sig = I.noise_sigma(g, v[1])
            rep["touch_variant"] = metrics_intraday(I.noise_trades(g, sig, v[0], v[2], touch=True), g.days, "NQ")
        if idea == "i2" and v[0] > 0:
            allt = I.last30_trades(g, 0.0, v[1])
            rem = allt[~allt.day.isin(set(tr.day))]
            rep["removed_by_filter"] = metrics_intraday(rem, g.days, "NQ")
        if idea == "i1" and v[0] != 1.0:
            base = trs[(1.0, v[1], v[2])]
            rem = base[~base.day.isin(set(tr.day))]
            rep["removed_by_wider_band_days"] = metrics_intraday(rem, g.days, "NQ")
        # same version on the S&P
        es_rows, es_trs, ges = res[("ES", idea)]
        rep["es_same_version"] = {k: x for k, x in es_rows[[r["version"] for r in es_rows].index(pk["version"])].items() if k != "ix"}
        rep["es_usd_main"] = core.dollar_report(es_trs[v], core.MARKETS["ES"]["main"], core.MARKETS["ES"]["usd_pt"])
        rep["es_versions_positive_all_main"] = int(sum(r["all_main"] > 0 for r in es_rows))
        summary[idea] = rep
        with open(OUT / folders[idea] / "summary.json", "w") as f:
            json.dump(rep, f, indent=1, default=str)
        print(idea, "PICK", pk["version"], "p1/p2/p3 main", pk["p1_main"], pk["p2_main"], pk["p3_main"], rep["screen"],
              "| $/yr", rep["usd_main"]["usd_per_year"], flush=True)
    return summary


# ------------------------------------------------------------------ slot shuffle (ideas 1, 2, 7)
def shuffle(nsim, seed):
    g = load_grid("NQ")
    n, K = g.c.shape
    day = np.repeat(np.arange(n), K); k = np.tile(np.arange(K), n)
    flat = [a.ravel() for a in (g.o, g.h, g.l, g.c)]
    rng = np.random.default_rng(seed)
    out = []
    t0 = time.time()
    for s in range(nsim):
        o, h, l, c = (x.reshape(n, K) for x in lc.slot_shuffle(*flat, day, k, 1, rng))
        gs = g.replaced(o, h, l, c)
        vers = run_versions(gs, "NQ")
        row = {}
        for idea, lst in vers.items():
            for ix, v, tr in lst:
                pnl = core.daily_from_trades(tr, gs.days, cost_pts=2.0)
                row[vname(idea, v)] = lc.sharpe(pnl)
                row[vname(idea, v) + "|gross"] = lc.sharpe(core.daily_from_trades(tr, gs.days))
        out.append(row)
        if s % 10 == 9:
            pd.DataFrame(out).to_csv(SCR / f"shuffle_{seed}.csv", index=False)
            print(s + 1, f"{time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(out).to_csv(SCR / f"shuffle_{seed}.csv", index=False)


# ------------------------------------------------------------------ daily ideas
def yahoo_arrays(t="^NDX"):
    y = data.load_yahoo(t)
    return (y["date"].values, *(y[c].to_numpy(float) for c in ("open", "high", "low", "close")))


def gate_and_lab_rows(dates, pnl_by_cost, tr, extra=None):
    ords = np.array([pd.Timestamp(x).toordinal() for x in dates])
    row = {}
    bounds = [("gate", core.d(1986, 1, 1), core.d(2012, 12, 1))] + core.all_bounds()
    for nm, pnl in pnl_by_cost.items():
        for p, a, b in bounds:
            msk = (ords >= a) & (ords < b)
            row[f"{p}_{nm}"] = round(lc.sharpe(pnl[msk]), 3)
            if nm == "main":
                row[f"{p}_sum_pct"] = round(float(pnl[msk].sum()), 1)
    return row, ords


def daily():
    dates, O, H, L, C = yahoo_arrays("^NDX")
    cost = {nm: D.cost_pts_series(dates, C, pts) for nm, pts in (("main", 2.0), ("lab", 1.12), ("x2", 4.0))}
    cost["lo"] = C * 0.00005; cost["hi"] = C * 0.0002
    ords = np.array([pd.Timestamp(x).toordinal() for x in dates])
    # ---------------- idea 3
    rows, store = [], {}
    for ix, v in grid_items(G3):
        w, f = D.trend_positions(dates, C, v[0], v[1], v[2] == "long-only")
        pb = {nm: D.exposure_pnl(w, C, cost[nm]) for nm in cost}
        pb["fixed"] = D.exposure_pnl(f, C, cost["main"])
        row, _ = gate_and_lab_rows(dates, pb, None)
        tr = D.direction_trades(dates, C, f)
        lab = tr[tr.day >= core.d(2012, 12, 1)]
        row.update({"ix": ix, "version": vname("i3", v), "fixed_trades_lab": len(lab),
                    "fixed_usd_lab": round(float(core.usd(lab, 2.0, 2.0).sum()), 0),
                    "avg_abs_weight_lab": round(float(np.abs(w[ords >= core.d(2012, 12, 1)]).mean()), 2)})
        rows.append(row); store[v] = (w, f, tr, pb)
    bh = {nm: D.exposure_pnl(np.ones(len(C)), C, cost[nm]) for nm in ("main",)}
    wbh, _ = D.trend_positions(dates, C, "monthly", 60, True)
    r = np.r_[np.nan, C[1:] / C[:-1] - 1.0]
    vol = pd.Series(r).rolling(60).std().to_numpy() * np.sqrt(252)
    wvt = np.nan_to_num(np.minimum(2.0, 0.15 / vol)); wvt = np.where(D.rebalance_mask(dates, "monthly"), wvt, np.nan)
    wvt = pd.Series(wvt).ffill().fillna(0).to_numpy()
    bh["voltarget_hold"] = D.exposure_pnl(wvt, C, cost["main"])
    bhrow, _ = gate_and_lab_rows(dates, {"bh_1x": bh["main"], "bh_voltgt": bh["voltarget_hold"]}, None)
    _daily_report("i3", "i3_multi_trend", rows, store, G3, dates, C, ords, bhrow, sized_key="main")
    # ---------------- idea 6
    rows, store = [], {}
    for j, v in enumerate(G6):
        sysn, sm, u, sk = v
        en, ex = (20, 10) if sysn == "S1" else (55, 20)
        tr, expo, mtm = D.turtle(O, H, L, C, en, ex, sm, u, sk)
        prevc = np.r_[np.nan, C[:-1]]
        pb = {}
        for nm in cost:
            cp = np.zeros(len(C))
            np.add.at(cp, tr.xi.to_numpy(), cost[nm][tr.xi.to_numpy()])
            pb[nm] = np.nan_to_num((mtm - cp) / prevc * 100.0)
        # source sizing: each unit = 1% of equity per 1N
        sz = np.zeros(len(C))
        tdf = tr.copy()
        np.add.at(sz, tdf.xi.to_numpy(), (tdf.side * (tdf.exit - tdf.entry) - cost["main"][tdf.xi.to_numpy()]) / tdf.n_entry)
        pb["sized_closed"] = sz  # % of equity at exit (1 unit = 1% per N)
        row, _ = gate_and_lab_rows(dates, pb, None)
        tro = pd.DataFrame({"day": ords[tr.ei], "xday": ords[tr.xi], "side": tr.side, "entry": tr.entry, "exit": tr.exit})
        lab = tro[tro.day >= core.d(2012, 12, 1)]
        ix = (["S1", "S2"].index(sysn), (1.5, 2.0, 3.0).index(sm), (4, 1).index(u), 0 if sk else 1)
        row.update({"ix": ix, "version": vname("i6", v), "unit_trades_lab": len(lab),
                    "usd_lab_main": round(float(core.usd(lab, 2.0, 2.0).sum()), 0)})
        rows.append(row); store[v] = (expo, expo, tro, pb)
    _daily_report("i6", "i6_turtle", rows, store, None, dates, C, ords, bhrow)


def _daily_report(idea, folder, rows, store, G, dates, C, ords, bhrow, sized_key="main"):
    df = pd.DataFrame(rows)
    df.drop(columns="ix").to_csv(OUT / folder / "grid.csv", index=False)
    sh = {r["ix"]: r["p1_main"] for r in rows}
    rob = lc.robust(sh)
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    picks = [max(rows, key=lambda r: r["robust_p1"])]
    if idea == "i6":
        for s in ("S1", "S2"):
            sub = [r for r in rows if r["version"].startswith(f"i6:{s}")]
            picks.append(max(sub, key=lambda r: r["robust_p1"]))
    sd_ann = float(np.std([r["p1_main"] for r in rows], ddof=1))
    rep = {"n_versions": len(rows), "versions_positive_p1_main": int(sum(r["p1_main"] > 0 for r in rows)),
           "versions_positive_gate_main": int(sum(r["gate_main"] > 0 for r in rows)),
           "buy_and_hold": bhrow, "picks": []}
    keys = list(store)
    for pk in picks:
        v = keys[[vname(idea, k) for k in keys].index(pk["version"])]
        w, f, tr, pb = store[v]
        lab = tr[tr.day >= core.d(2012, 12, 1)].copy()
        msk = ords >= core.d(2012, 12, 1)
        r = core.trade_pct(lab, cost_pts=2.0)
        p = {"pick": pk["version"], "row": {k: x for k, x in pk.items() if k != "ix"},
             "screen": "DEAD (p1 < 0.3)" if pk["p1_main"] < 0.3 else "survives screen",
             "gate": "DEAD (loses 1986-2012)" if pk["gate_sum_pct"] <= 0 else "passes old-years gate",
             "per_year_main": lc.per_year(ords[msk], pb["main"][msk], lab.xday.to_numpy(), r).round(3).to_dict("records"),
             "usd_main": core.dollar_report(lab, 2.0, 2.0), "usd_lab": core.dollar_report(lab, 1.12, 2.0),
             "usd_x2": core.dollar_report(lab, 4.0, 2.0),
             "buy_hold_1_contract": core.buy_hold_usd(ords[msk], C[msk], 2.0),
             "ttest_net_pct_per_trade": lc.ttest_R(r, len(rows)),
             "mc_usd": lc.trade_order_mc(core.usd(lab, 2.0, 2.0), n=10000),
             "deflated": core.deflated_sharpe(pb["main"][msk], core.n_trials(), sd_ann)}
        rep["picks"].append(p)
        print(idea, "PICK", pk["version"], "gate/p1/p2/p3", pk["gate_main"], pk["p1_main"], pk["p2_main"], pk["p3_main"],
              p["screen"], p["gate"], "$/yr", p["usd_main"]["usd_per_year"], flush=True)
    with open(OUT / folder / "summary.json", "w") as fh:
        json.dump(rep, fh, indent=1, default=str)
    np.savez(SCR / f"{idea}_expo.npz", **{vname(idea, k).replace(":", "_"): store[k][1] for k in store})


def trials():
    v = [vname("i1", x) for _, x in grid_items(G1)] + [vname("i2", x) for _, x in grid_items(G2)] + \
        [vname("i7", x) for _, x in grid_items(G7)] + [vname("i3", x) for _, x in grid_items(G3)] + \
        [vname("i6", x) for x in G6]
    v = [x + (" [NQ+ES]" if x[:2] in ("i1", "i2", "i7") else " [NDX 1986-2025]") for x in v]
    core.log_trials("round5", v, "Dec2012-Dec2025 (+1986-2012 gate for daily); pick p1")
    print(len(v), "rows logged; TRIALS rows now", core.n_trials())


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "intraday":
        intraday()
    elif step == "daily":
        daily()
    elif step == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif step == "trials":
        trials()


def _shift_sharpes(expo, C, cost, lo, step=1):
    """Sharpe of exposure shifted by s days (circular inside [lo:]) x next-day return, minus shifted turnover cost."""
    e = expo[lo:]; c = C[lo:]; cp = cost[lo:]
    r = np.r_[0.0, c[1:] / c[:-1] - 1.0]
    n = len(e)
    offs = np.arange(63, n - 63, step)
    out = np.empty(len(offs) + 1)
    for j, s in enumerate(np.r_[0, offs]):
        es = np.roll(e, s)
        held = np.r_[0.0, es[:-1]]
        turn = np.abs(np.diff(np.r_[es[0], es]))
        out[j] = lc.sharpe(held * r - turn * cp / c / 2.0)
    return out


def dayshift():
    dates, O, H, L, C = yahoo_arrays("^NDX")
    ords = np.array([pd.Timestamp(x).toordinal() for x in dates])
    lo = int(np.searchsorted(ords, core.d(2012, 12, 1)))
    cost = D.cost_pts_series(dates, C, 2.0)
    res = {}
    for idea, folder, items in (("i3", "i3_multi_trend", list(grid_items(G3))), ("i6", "i6_turtle", [(None, v) for v in G6])):
        names, mat = [], []
        for _, v in items:
            if idea == "i3":
                e, _ = D.trend_positions(dates, C, v[0], v[1], v[2] == "long-only")
            else:
                en, ex = (20, 10) if v[0] == "S1" else (55, 20)
                _, e, _ = D.turtle(O, H, L, C, en, ex, v[1], v[2], v[3])
            names.append(vname(idea, v)); mat.append(_shift_sharpes(e, C, cost, lo))
        mat = np.array(mat).T          # rows: shift 0 (real), then placebo shifts
        real, sims = mat[0], mat[1:]
        single, fam = lc.familywise_p(real, sims)
        summ = json.load(open(OUT / folder / "summary.json"))
        rep = {}
        for p in summ["picks"]:
            j = names.index(p["pick"])
            rep[p["pick"]] = {"real_close_to_close_sharpe": round(float(real[j]), 3), "p_single": round(float(single[j]), 4),
                              "p_familywise": round(float(fam[j]), 4), "n_shifts": int(len(sims)),
                              "placebo_median": round(float(np.median(sims[:, j])), 3),
                              "placebo_p95": round(float(np.percentile(sims[:, j], 95)), 3)}
        summ["dayshift_placebo"] = rep
        json.dump(summ, open(OUT / folder / "summary.json", "w"), indent=1, default=str)
        print(idea, json.dumps(rep), flush=True)


if __name__ == "__main__" and sys.argv[1] == "dayshift":
    dayshift()
