"""Report-only analysis of the momentum threshold cross (pick 4h_k50_z0.5_L_opp; nothing here changes the pick).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum_cross/analysis/momxa_regimes.py
Reads the tester's bar cache (G_NQ.pkl, cut at 31 Dec 2025) inside the logged unlock and re-runs versions with the
tester's engine (read-only import). Writes JSON to the scratchpad; REGIMES.md is written by hand from it.
"""
import datetime as dt
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import momx_data as D  # noqa: E402
import momx_engine as E  # noqa: E402
import momx_stats as S  # noqa: E402

COST, USD = 1.12, 2.0
OUTJ = Path("/tmp/claude-0/s/721108676186/scratchpad/momxa/momxa_out.json")
PICK = {"tf": 240, "k": 50, "z": 0.5, "dir": "L", "exit": "opp"}


def load_G():
    from lab.guard import unlock
    with unlock("final_test"):
        G = pickle.load(open(D.SCR / "G_NQ.pkl", "rb"))
    assert int(G["days"][-1]) <= D.LAST_DAY
    return G


def run(G, v):
    T = G[v["tf"]]
    return E.run_version(T["o"], T["h"], T["l"], T["c"], v["k"], v["z"], v["dir"] == "LS", v["exit"] == "fade",
                         T["gapn"])


def daily_usd(G, v, r, cost=COST):
    T = G[v["tf"]]
    pts, _ = E.daily_series(T, r, len(G["days"]), cost_pts=cost)
    return pts * USD


def dates(G):
    return pd.to_datetime([dt.date.fromordinal(int(x)) for x in G["days"]])


def maxdd(x):
    eq = np.r_[0.0, np.cumsum(x)]
    return float((np.maximum.accumulate(eq) - eq).max())


def in_mkt_daily(G, v, r):
    """Share of the v-timeframe bars of each day with a position held (position after the previous bar)."""
    T = G[v["tf"]]
    held = np.r_[0, np.abs(r["pos"][:-1])] != 0
    nd = len(G["days"])
    return np.bincount(T["di"], weights=held, minlength=nd) / np.maximum(np.bincount(T["di"], minlength=nd), 1)


# ------------------------------------------------------------------ 1. regimes
def regimes(G):
    v = PICK
    r = run(G, v)
    du = daily_usd(G, v, r)
    T = G[v["tf"]]
    bh = np.bincount(T["di"], weights=np.r_[0.0, np.diff(T["c"])], minlength=len(G["days"])) * USD
    im = in_mkt_daily(G, v, r)
    dts = dates(G)
    c1 = G[1380]["c"]
    assert len(c1) == len(G["days"])
    out = {"check_total_usd": float(du.sum()), "bh_total_usd": float(bh.sum()), "time_in_mkt": float(im.mean())}
    yrs = {}
    for y in range(2013, 2026):
        m = np.asarray(dts.year == y)
        i = np.flatnonzero(m)
        ret = c1[i[-1]] / c1[i[0] - 1] - 1 if i[0] > 0 else c1[i[-1]] / c1[i[0]] - 1
        yrs[y] = {"nq_pct": float(ret * 100), "pick_usd": float(du[m].sum()), "bh_usd": float(bh[m].sum()),
                  "pick_dd": maxdd(du[m]), "bh_dd": maxdd(bh[m]), "in_mkt": float(im[m].mean())}
    out["years"] = yrs
    # named windows
    W = {"2015-16 China/oil (Jul 2015 - Feb 2016)": ("2015-07-20", "2016-02-11"),
         "2018 Q4 fall (1 Oct - 24 Dec 2018)": ("2018-10-01", "2018-12-24"),
         "2018 Q4 rebound (26 Dec 2018 - 30 Apr 2019)": ("2018-12-26", "2019-04-30"),
         "2020 crash (20 Feb - 23 Mar 2020)": ("2020-02-20", "2020-03-23"),
         "2020 rebound (24 Mar - 31 Aug 2020)": ("2020-03-24", "2020-08-31"),
         "2022 bear (22 Nov 2021 - 28 Dec 2022)": ("2021-11-22", "2022-12-28"),
         "2023 recovery (29 Dec 2022 - 31 Dec 2023)": ("2022-12-29", "2023-12-31"),
         "2025 tariff fall (19 Feb - 8 Apr 2025)": ("2025-02-19", "2025-04-08"),
         "2025 rebound (9 Apr - 31 Dec 2025)": ("2025-04-09", "2025-12-31")}
    win = {}
    for nm, (a, b) in W.items():
        m = np.asarray((dts >= a) & (dts <= b))
        i = np.flatnonzero(m)
        win[nm] = {"nq_pct": float((c1[i[-1]] / c1[i[0] - 1] - 1) * 100), "pick_usd": float(du[m].sum()),
                   "bh_usd": float(bh[m].sum()), "pick_dd": maxdd(du[m]), "bh_dd": maxdd(bh[m]),
                   "in_mkt": float(im[m].mean())}
    out["windows"] = win
    # every NQ fall of 10% or more (daily closes): peak -> trough, trough -> back at the old peak
    eps = []
    pk = 0
    i = 1
    n = len(c1)
    while i < n:
        if c1[i] >= c1[pk]:
            pk = i
            i += 1
            continue
        if c1[i] / c1[pk] - 1 <= -0.10:
            j = i
            tr = i
            while j < n and c1[j] < c1[pk]:
                if c1[j] < c1[tr]:
                    tr = j
                j += 1
            rec = min(j, n - 1)
            f = slice(pk + 1, tr + 1)
            g = slice(tr + 1, rec + 1)
            eps.append({"peak": str(dts[pk].date()), "trough": str(dts[tr].date()), "back": str(dts[rec].date()),
                        "recovered": bool(j < n), "fall_pct": float((c1[tr] / c1[pk] - 1) * 100),
                        "bh_fall_usd": float(bh[f].sum()), "pick_fall_usd": float(du[f].sum()),
                        "in_mkt_fall": float(im[f].mean()),
                        "bh_rise_usd": float(bh[g].sum()), "pick_rise_usd": float(du[g].sum()),
                        "in_mkt_rise": float(im[g].mean())})
            pk = rec
            i = rec + 1
            continue
        i += 1
    out["falls10"] = eps
    # up / down month capture
    mo = pd.DataFrame({"p": du, "b": bh}).groupby(dts.year * 100 + dts.month).sum()
    up, dn = mo[mo.b > 0], mo[mo.b <= 0]
    out["capture"] = {"up_months": int(len(up)), "pick_in_up": float(up.p.sum()), "bh_in_up": float(up.b.sum()),
                      "dn_months": int(len(dn)), "pick_in_dn": float(dn.p.sum()), "bh_in_dn": float(dn.b.sum()),
                      "bh_dd_all": maxdd(bh), "pick_dd_all": maxdd(du)}
    # 5. concentration and flat stretch
    tr = r["trades"]
    net = E.trade_net_pts(r, T["c"], cost_pts=COST) * USD
    s = np.sort(net)[::-1]
    eq = np.cumsum(du)
    hi = np.maximum.accumulate(np.maximum(eq, 0))
    # longest stretch with no new equity high (calendar days); also the three longest separate stretches
    run_hi = -1e18
    lh = 0
    best = (0, 0, 0)
    for t in range(len(eq)):
        if eq[t] > run_hi:
            run_hi = eq[t]
            lh = t
        gap = int(G["days"][t] - G["days"][lh])
        if gap > best[0]:
            best = (gap, lh, t)
    out["conc"] = {"n": int(len(net)), "total": float(net.sum()), "top5": float(s[:5].sum()),
                   "top10": float(s[:10].sum()), "top5_list": [float(x) for x in s[:5]],
                   "top5_dates": [str(dts[np.searchsorted(G["days"], T["day"][tr["entry_i"][j]])].date())
                                  for j in np.argsort(-net)[:5]],
                   "flat_days": best[0], "flat_from": str(dts[best[1]].date()), "flat_to": str(dts[best[2]].date()),
                   "flat_still_open_at_end": bool(best[2] == len(eq) - 1)}
    out["conc"]["profit_wo_top5"] = float(net.sum() - s[:5].sum())
    out["conc"]["profit_wo_top10"] = float(net.sum() - s[:10].sum())
    hi_i = np.flatnonzero(eq > np.r_[-1e18, np.maximum.accumulate(eq)[:-1]])
    st = np.r_[hi_i, len(eq) - 1]
    gaps = sorted(((int(G["days"][st[j + 1]] - G["days"][st[j]]), st[j], st[j + 1]) for j in range(len(st) - 1)),
                  reverse=True)[:3]
    out["conc"]["flat_top3"] = [(g, str(dts[a].date()), str(dts[b].date())) for g, a, b in gaps]
    f = out["falls10"]
    out["falls10_sum"] = {k: float(sum(e[k] for e in f)) for k in
                          ("bh_fall_usd", "pick_fall_usd", "bh_rise_usd", "pick_rise_usd")}
    return out


# ------------------------------------------------------------------ 2-4. grid-wide
def period_of(G, day_arr):
    lab = np.full(len(day_arr), "", object)
    for nm, a, b in S.bounds():
        lab[(day_arr >= a) & (day_arr < b)] = nm
    return lab


def grid(G):
    V = S.versions()
    dts = dates(G)
    pm = S.period_masks(G["days"])
    pm["2022"] = np.asarray(dts.year == 2022)
    pm["falls"] = np.zeros(len(dts), bool)
    for a, b in (("2018-10-01", "2018-12-24"), ("2020-02-20", "2020-03-23"), ("2021-11-22", "2022-12-28"),
                 ("2025-02-19", "2025-04-08")):
        pm["falls"] |= np.asarray((dts >= a) & (dts <= b))
    runs = {}
    rows = []
    for v in V:
        r = run(G, v)
        T = G[v["tf"]]
        runs[S.vname(v)] = r
        tr = r["trades"]
        gross = tr["side"] * (tr["exit"] - tr["entry"])
        per = period_of(G, T["day"][tr["exit_i"]])
        du = daily_usd(G, v, r)
        row = {**v, "name": S.vname(v), "n": int(len(gross))}
        for p in ("p1", "p2", "p3"):
            m = per == p
            row[f"n_{p}"] = int(m.sum())
            row[f"gross_pt_{p}"] = float(gross[m].mean()) if m.any() else np.nan
            row[f"usd_{p}"] = float(du[pm[p]].sum())
            row[f"grossusd_{p}"] = float(daily_usd(G, v, r, cost=0.0)[pm[p]].sum())
        row["gross_pt_all"] = float(gross.mean())
        rows.append(row)
    df = pd.DataFrame(rows)
    out = {}
    # 2. short legs: LS minus L (long legs are identical by construction; checked)
    sl = []
    for v in V:
        if v["dir"] != "LS":
            continue
        vl = {**v, "dir": "L"}
        rL, rS = runs[S.vname(vl)], runs[S.vname(v)]
        tL, tS = rL["trades"], rS["trades"]
        longs = tS["side"] == 1
        same = (np.array_equal(tL["entry_i"], tS["entry_i"][longs])
                and np.array_equal(tL["exit_i"][tL["why"] != 4], tS["exit_i"][longs][tL["why"] != 4]))
        dS = daily_usd(G, v, rS) - daily_usd(G, vl, rL)
        T = G[v["tf"]]
        sh = ~longs
        gsh = (tS["side"] * (tS["exit"] - tS["entry"]))[sh]
        rec = {"name": S.vname(v), "tf": v["tf"], "exit": v["exit"], "long_legs_identical": bool(same),
               "n_short": int(sh.sum()), "short_gross_pt": float(gsh.mean()),
               "short_win": float((gsh - COST > 0).mean())}
        for p, m in pm.items():
            rec[f"short_usd_{p}"] = float(dS[m].sum())
        sl.append(rec)
    sdf = pd.DataFrame(sl)
    out["short"] = {"all_long_legs_identical": bool(sdf.long_legs_identical.all()),
                    "by_tf": {}}
    for tf, g in sdf.groupby("tf"):
        d = {"versions": int(len(g)), "short_gross_pt_mean": float(g.short_gross_pt.mean()),
             "short_win_mean": float(g.short_win.mean())}
        for p in ("p1", "p2", "p3", "2022", "falls"):
            d[f"pos_{p}"] = int((g[f"short_usd_{p}"] > 0).sum())
            d[f"mean_usd_{p}"] = float(g[f"short_usd_{p}"].mean())
        out["short"]["by_tf"][D.TF_NAME[tf]] = d
    best22 = sdf.sort_values("short_usd_2022", ascending=False).head(5)
    out["short"]["best_2022"] = best22[["name", "short_usd_2022", "short_usd_falls", "short_usd_p1", "short_usd_p2",
                                        "short_usd_p3"]].to_dict("records")
    out["short"]["pick_short"] = sdf[sdf.name == "4h_k50_z0.5_LS_opp"].to_dict("records")
    out["short"]["all_three_pos"] = int(((sdf.short_usd_p1 > 0) & (sdf.short_usd_p2 > 0) &
                                         (sdf.short_usd_p3 > 0)).sum())
    out["short"]["total_usd"] = {p: float(sdf[f"short_usd_{p}"].sum()) for p in ("p1", "p2", "p3", "2022", "falls")}
    # 3. fade vs opp: what the fade exit removes, grouped by the opp trade it cuts short
    fz = []
    for v in V:
        if v["exit"] != "opp":
            continue
        vf = {**v, "exit": "fade"}
        ro, rf = runs[S.vname(v)], runs[S.vname(vf)]
        T = G[v["tf"]]
        dc = np.r_[0.0, np.diff(T["c"])]
        po = np.r_[0, ro["pos"][:-1]]
        pf = np.r_[0, rf["pos"][:-1]]
        diff = (po - pf) * dc                     # gross points opp made that fade did not (bar by bar)
        sub = bool(np.all((pf == 0) | (pf == po)))  # fade is in the market only when opp is, same side
        tr = ro["trades"]
        tid = np.full(len(dc), -1)
        for j in range(len(tr["entry_i"])):
            tid[tr["entry_i"][j] + 1: tr["exit_i"][j] + 1] = j
        m = tid >= 0
        per_tr = np.bincount(tid[m], weights=diff[m], minlength=len(tr["entry_i"])) * USD
        outside = float(diff[~m].sum() * USD)
        extra_cost = float((rf["sides"].sum() - ro["sides"].sum()) * COST / 2 * USD)
        gross_o = tr["side"] * (tr["exit"] - tr["entry"]) * USD
        fz.append({"name": S.vname(v), "tf": v["tf"], "dir": v["dir"], "subset": sub,
                   "left_on_table": float(per_tr[per_tr > 0].sum()), "loss_avoided": float(-per_tr[per_tr < 0].sum()),
                   "outside": outside, "extra_cost": extra_cost,
                   "net_effect_fade": float(-per_tr.sum() - outside - extra_cost),
                   "n_opp": int(len(per_tr)), "n_fade": int(len(rf["trades"]["entry_i"])),
                   "cut_trades": int((per_tr != 0).sum()),
                   "left_on_winners": float(per_tr[gross_o > 0].sum()),
                   "removed_on_losers": float(per_tr[gross_o <= 0].sum())})
    fdf = pd.DataFrame(fz)
    out["fade"] = {"all_subset": bool(fdf.subset.all()), "by_tf_dir": {}}
    for (tf, d), g in fdf.groupby(["tf", "dir"]):
        out["fade"]["by_tf_dir"][f"{D.TF_NAME[tf]}_{d}"] = {
            "versions": int(len(g)), **{c: float(g[c].mean()) for c in
                                        ("left_on_table", "loss_avoided", "outside", "extra_cost", "net_effect_fade",
                                         "n_opp", "n_fade", "left_on_winners", "removed_on_losers")},
            "fade_better": int((g.net_effect_fade > 0).sum())}
    pk = fdf[fdf.name == "4h_k50_z0.5_L_opp"].iloc[0].to_dict()
    out["fade"]["pick"] = pk
    # 4. by timeframe
    tfo = {}
    for tf, g in df.groupby("tf"):
        d = {"versions": int(len(g))}
        for p in ("p1", "p2", "p3"):
            d[f"pos_net_{p}"] = int((g[f"usd_{p}"] > 0).sum())
            d[f"pos_gross_{p}"] = int((g[f"grossusd_{p}"] > 0).sum())
            d[f"gross_pt_med_{p}"] = float(g[f"gross_pt_{p}"].median())
        d["pos_net_all3"] = int(((g.usd_p1 > 0) & (g.usd_p2 > 0) & (g.usd_p3 > 0)).sum())
        d["pos_gross_all3"] = int(((g.grossusd_p1 > 0) & (g.grossusd_p2 > 0) & (g.grossusd_p3 > 0)).sum())
        d["gross_pt_med_all"] = float(g.gross_pt_all.median())
        d["gross_pt_mean_all"] = float(g.gross_pt_all.mean())
        d["gross_over_cost_gt1"] = int((g.gross_pt_all > COST).sum())
        d["gross_pos"] = int((g.gross_pt_all > 0).sum())
        d["trades_med"] = float(g.n.median())
        ls_l = {}
        for dd in ("LS", "L"):
            h = g[g.dir == dd]
            ls_l[dd] = {"pos_net_all3": int(((h.usd_p1 > 0) & (h.usd_p2 > 0) & (h.usd_p3 > 0)).sum()),
                        "usd_all_mean": float((h.usd_p1 + h.usd_p2 + h.usd_p3).mean())}
        d["by_dir"] = ls_l
        tfo[D.TF_NAME[tf]] = d
    out["tf"] = tfo
    df.to_csv(OUTJ.parent / "momxa_grid_rerun.csv", index=False)
    return out


def main():
    G = load_G()
    OUTJ.parent.mkdir(parents=True, exist_ok=True)
    res = {"regimes": regimes(G), "grid": grid(G)}
    json.dump(res, open(OUTJ, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print("wrote", OUTJ)


if __name__ == "__main__":
    main()
