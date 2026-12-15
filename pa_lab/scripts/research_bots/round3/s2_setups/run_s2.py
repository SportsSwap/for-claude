"""R3-S2 runs (ideas 17 TTM Squeeze, 18 Brooks H2, 19 ICT Silver Bullet).

    cd pa_lab/scripts/research_bots/round3/s2_setups
    LAB_UNLOCK=final_test ../../../../.venv/bin/python -I run_s2.py grid USATECHIDXUSD   # full grids, all 3 ideas
    LAB_UNLOCK=final_test ../../../../.venv/bin/python -I run_s2.py grid USA500IDXUSD
    LAB_UNLOCK=final_test ../../../../.venv/bin/python -I run_s2.py report                # picks + checklist reports
"""
import datetime as dt
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import s2_data as D  # noqa: E402
import s2_grid as G  # noqa: E402
import s2_engine as E  # noqa: E402
import s2_setups as S  # noqa: E402

sys.path.insert(0, str(D.LAB / "scripts" / "research_bots" / "bot_a"))
import common as C  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = D.LAB / "results" / "research_bots" / "round3" / "s2_setups"
FOLDER = {"ttm": "ttm_squeeze", "brooks": "brooks_h2", "sb": "silver_bullet"}
IDEA_NAME = {"ttm": "r3_17_ttm_squeeze", "brooks": "r3_18_brooks_h2", "sb": "r3_19_silver_bullet"}
MKT = {"USATECHIDXUSD": {"pts": 1.12, "usd": 2.0, "name": "Nasdaq-100 (MNQ)"},
       "USA500IDXUSD": {"pts": 0.75, "usd": 5.0, "name": "S&P 500 (MES)"}}
IDEAS = ("ttm", "brooks", "sb")
N_ALL = sum(G.n_versions(i) for i in IDEAS)


def grid_path(idea, sym):
    return OUT / FOLDER[idea] / f"grid_{sym}.parquet"


def market(sym):
    a = D.minute_arrays(D.load(sym))
    return a, G.period_bounds(a["days"])


# ------------------------------------------------------------------ grid
def vname(idea, ei, xi):
    vals = [str(v[i]) for (_, v), i in zip(G.dims(idea), list(ei) + list(xi))]
    return ",".join(f"{n}={x}" for (n, _), x in zip(G.dims(idea), vals))


def cmd_grid(sym, ideas=IDEAS):
    a, pb = market(sym)
    for idea in ideas:
        t0 = dt.datetime.now()
        df = G.run_grid(a, idea, pb, MKT[sym]["pts"])
        grid_path(idea, sym).parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(grid_path(idea, sym))
        names = [n for n, _ in G.dims(idea)]
        ne = len(G.ENTRY_DIMS[idea])
        rows = [vname(idea, r[:ne], r[ne:]) for r in df[names].to_numpy()]
        C.log_trials(IDEA_NAME[idea], rows, f"minute 2012-12..2026-11-06 all periods {sym}", bot="R3-S2")
        print(idea, sym, len(df), "versions", (dt.datetime.now() - t0).seconds, "s", flush=True)


# ------------------------------------------------------------------ pick
def robust_pick(df, idea):
    names = [n for n, _ in G.dims(idea)]
    key = [tuple(r) for r in df[names].to_numpy()]
    sh = dict(zip(key, df["sh_real_p1"].to_numpy()))
    rob = lc.robust(sh)
    df = df.copy()
    df["robust_p1"] = [rob[k] for k in key]
    elig = df[df["n_p1"] >= 30]
    best = elig.sort_values("robust_p1", ascending=False).iloc[0]
    return df, best


def decode(idea, row):
    ed, xd = G.ENTRY_DIMS[idea], G.exit_dims(idea)
    ev = {n: v[int(row[n])] for n, v in ed}
    xv = {n: v[int(row[n])] for n, v in xd}
    return ev, xv


# ------------------------------------------------------------------ trades of one version
def trade_list(a, idea, ev, xv, prep=None, touch_tgt=False, touch_lim=False):
    prep = prep or G.Prep(a, idea)
    b, ind, s = prep.setups(ev)
    tr = G.simulate_version(a, b, ind, s, idea, xv, touch_tgt, touch_lim)
    t = E.trades_frame(tr)
    t["day"] = a["days"][a["mday"][t.entry_i.to_numpy()]]
    t["entry"] = t.entry_px; t["exit"] = t.exit_px
    t["bar"] = s["bar"][t.setup.to_numpy()]
    t["act"] = s["act"][t.setup.to_numpy()]
    return t, tr


def daily_from(tr, a, **cost):
    return E.daily_mtm(tr, a["mc"], a["mday"], a["day_last"], len(a["days"]), **cost)


def period_rows(a, tr, t, pts):
    """Sharpe / % sum / drawdown / trades per period at real, 0.005% and 0.02% cost."""
    b = lc.lab_periods() + [("p2+p3", lc.lab_periods()[1][1], lc.lab_periods()[2][2]),
                            ("all", lc.lab_periods()[0][1], lc.lab_periods()[-1][2])]
    rows = []
    rR = ((t.side * (t.exit - t.entry) - pts) / t.risk).to_numpy()
    for nm, cost in (("real", {"cost_pts": pts}), ("0.005%", {"cost_pct": G.COST_LO}), ("0.02%", {"cost_pct": G.COST_HI})):
        pnl = daily_from(tr, a, **cost)
        pp = lc.per_period(a["days"], pnl, t.day.to_numpy(), rR, b)
        pp.insert(0, "cost", nm)
        rows.append(pp)
    return pd.concat(rows, ignore_index=True)


def deflated_sharpe(sr_ann, n_days, n_trials, sd_ann, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014), as in scripts/two_breaks/round2/tb2.py."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


FILTER_OFF = {"ttm": {"rising": 0, "daily": 0}, "brooks": {"ematouch": 0, "trend": 0, "sigbar": 0},
              "sb": {"sweep": 0, "mingap": 0}}


def filter_report(a, idea, ev, xv, prep, t, pts, usd):
    """For each filter switched on in the pick: the trades it removes vs keeps (same exits, filter off)."""
    out = []
    for f, off_i in FILTER_OFF[idea].items():
        vals = dict(G.ENTRY_DIMS[idea])[f]
        if ev[f] == vals[off_i]:
            continue
        ev0 = dict(ev); ev0[f] = vals[off_i]
        t0, _ = trade_list(a, idea, ev0, xv, prep)
        key = set(zip(t.act, t.side))
        kept = np.array([(x, s) in key for x, s in zip(t0.act, t0.side)])
        net = (t0.side * (t0.exit - t0.entry) - pts) * usd
        for nm, msk in (("kept", kept), ("removed", ~kept)):
            out.append({"filter": f, "on_value": ev[f], "group": nm, "trades": int(msk.sum()),
                        "usd": round(float(net[msk].sum()), 0),
                        "avg_R": round(float(((t0.side * (t0.exit - t0.entry) - pts) / t0.risk)[msk].mean()), 3)
                        if msk.any() else np.nan,
                        "win": round(float((net[msk] > 0).mean()), 3) if msk.any() else np.nan})
    return out


def buy_hold(a):
    """Daily session close-to-close % of the index (holding 1 contract), per period Sharpe."""
    cl = a["mc"][a["day_last"]]
    pnl = np.r_[0.0, np.diff(cl) / cl[:-1] * 100]
    b = lc.lab_periods() + [("p2+p3", lc.lab_periods()[1][1], lc.lab_periods()[2][2])]
    return lc.per_period(a["days"], pnl, np.array([]), np.array([]), b)[["period", "sharpe", "sum_pct", "dd_pct"]]


def report_idea(idea, mk):
    """mk: {sym: (a, pb)}. Pick on Nasdaq p1, full checklist report for that pick."""
    sym = "USATECHIDXUSD"
    a, pb = mk[sym]
    pts, usd = MKT[sym]["pts"], MKT[sym]["usd"]
    df = pd.read_parquet(grid_path(idea, sym))
    df, best = robust_pick(df, idea)
    ev, xv = decode(idea, best)
    rep = {"idea": idea, "versions": int(len(df)), "pick_entry": ev, "pick_exit": {k: v for k, v in xv.items()},
           "pick_p1_sharpe_real": float(best.sh_real_p1), "pick_robust_p1": float(best.robust_p1)}
    # how many versions are positive
    rep["positive_share"] = {p: float((df[f"sh_real_{p}"] > 0).mean()) for p in ("p1", "p2", "p3", "p23")}
    rep["p1_real_sharpe_quantiles"] = {q: float(df.sh_real_p1.quantile(q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95, 1.0)}
    rep["screen_pass"] = bool(best.sh_real_p1 >= 0.3)
    # best robust version per bar size (for the reader)
    tfdim = G.ENTRY_DIMS[idea][0][0]
    per_tf = []
    for k, g in df[df.n_p1 >= 30].groupby(tfdim):
        r = g.sort_values("robust_p1", ascending=False).iloc[0]
        e2, x2 = decode(idea, r)
        per_tf.append({tfdim: G.ENTRY_DIMS[idea][0][1][k], "robust_p1": round(r.robust_p1, 3),
                       "p1": round(r.sh_real_p1, 3), "p2": round(r.sh_real_p2, 3), "p3": round(r.sh_real_p3, 3),
                       "entry": e2, "exit": x2})
    rep["best_per_bar_size"] = per_tf
    # exits: average p1 real Sharpe by each exit setting (all versions)
    rep["exit_means_p1"] = {n: {str(v[i]): round(float(df[df[n] == i].sh_real_p1.mean()), 3) for i in range(len(v))}
                            for n, v in G.dims(idea)}
    prep = G.Prep(a, idea)
    t, tr = trade_list(a, idea, ev, xv, prep)
    per = period_rows(a, tr, t, pts)
    rep["periods"] = per.round(3).to_dict(orient="records")
    pnl_real = daily_from(tr, a, cost_pts=pts)
    rR = ((t.side * (t.exit - t.entry) - pts) / t.risk).to_numpy()
    rep["per_year_real"] = lc.per_year(a["days"], pnl_real, t.day.to_numpy(), rR).round(3).to_dict(orient="records")
    dl = {"all": C.dollar_report(t, pts, usd)}
    for nm, s0, e0 in lc.lab_periods():
        dl[nm] = C.dollar_report(t[(t.day >= s0) & (t.day < e0)], pts, usd)
    rep["dollars_1_contract"] = dl
    rep["exit_reasons"] = {E.REASONS[k]: int(v) for k, v in t.reason.value_counts().items()}
    rep["avg_hold_minutes_index"] = float((t.exit_i - t.entry_i).median())
    # touch-fill variants
    tt, trt = trade_list(a, idea, ev, xv, prep, touch_tgt=True, touch_lim=True)
    rep["touch_fill_variant"] = period_rows(a, trt, tt, pts).query("cost == 'real'")[
        ["period", "sharpe", "sum_pct", "trades"]].round(3).to_dict(orient="records")
    rep["filters"] = filter_report(a, idea, ev, xv, prep, t, pts, usd)
    # luck: t-test with Bonferroni over all versions of all three ideas, deflated Sharpe, trade-order MC
    oos = t.day.to_numpy() >= lc.lab_periods()[1][1]
    rep["ttest_R_all"] = lc.ttest_R(rR, n_tests=N_ALL)
    rep["ttest_R_p2p3"] = lc.ttest_R(rR[oos], n_tests=N_ALL)
    p1m = (a["days"] >= lc.lab_periods()[0][1]) & (a["days"] < lc.lab_periods()[0][2])
    from scipy.stats import kurtosis, skew
    x = pnl_real[p1m]
    for nm, n in (("idea", len(df)), ("all_three", N_ALL)):
        dsr, sr0 = deflated_sharpe(float(best.sh_real_p1), int(p1m.sum()), n, float(df.sh_real_p1.std()), float(skew(x)),
                                   float(kurtosis(x, fisher=False)))
        rep[f"deflated_sharpe_p1_{nm}"] = {"prob_true_sharpe_gt_0": dsr, "sharpe_needed": sr0}
    usd_tr = (t.side * (t.exit - t.entry) - pts) * usd
    rep["trade_order_mc_usd"] = lc.trade_order_mc(usd_tr.to_numpy(), n=10000, seed=7)
    rep["buy_hold_nasdaq"] = buy_hold(a).round(3).to_dict(orient="records")
    # the same pick, unchanged, on S&P (MES costs)
    if "USA500IDXUSD" in mk:
        a2, _ = mk["USA500IDXUSD"]
        t2, tr2 = trade_list(a2, idea, ev, xv)
        rep["sp500_unchanged"] = period_rows(a2, tr2, t2, MKT["USA500IDXUSD"]["pts"]).query("cost == 'real'")[
            ["period", "sharpe", "sum_pct", "trades", "win"]].round(3).to_dict(orient="records")
        rep["sp500_dollars"] = C.dollar_report(t2, MKT["USA500IDXUSD"]["pts"], MKT["USA500IDXUSD"]["usd"])
        if grid_path(idea, "USA500IDXUSD").exists():
            d2 = pd.read_parquet(grid_path(idea, "USA500IDXUSD"))
            rep["sp500_positive_share"] = {p: float((d2[f"sh_real_{p}"] > 0).mean()) for p in ("p1", "p2", "p3")}
            _, b2 = robust_pick(d2, idea)
            rep["sp500_own_pick_p1"] = {"entry": decode(idea, b2)[0], "exit": decode(idea, b2)[1],
                                        "p1": float(b2.sh_real_p1), "p2": float(b2.sh_real_p2), "p3": float(b2.sh_real_p3)}
    oosr = per[(per.cost == "real") & (per.period == "p2+p3")].iloc[0]
    p2r = per[(per.cost == "real") & (per.period == "p2")].iloc[0]
    p3r = per[(per.cost == "real") & (per.period == "p3")].iloc[0]
    hi = per[(per.cost == "0.02%") & (per.period == "all")].iloc[0]
    rep["pass_bar_parts"] = {"p2p3_sharpe_ge_0.5": bool(oosr.sharpe >= 0.5), "p2_positive": bool(p2r.sum_pct > 0),
                             "p3_positive": bool(p3r.sum_pct > 0), "positive_at_0.02pct": bool(hi.sum_pct > 0)}
    t.to_csv(OUT / FOLDER[idea] / "pick_trades.csv", index=False)
    df.to_parquet(grid_path(idea, sym))           # now with robust_p1
    json.dump(rep, open(OUT / FOLDER[idea] / "report.json", "w"), indent=1, default=lambda o: o.item()
              if hasattr(o, "item") else str(o))
    return rep


def cmd_report(ideas=IDEAS):
    mk = {s: market(s) for s in MKT}
    for idea in ideas:
        rep = report_idea(idea, mk)
        print(idea, "pick", rep["pick_entry"], rep["pick_exit"], "p1", round(rep["pick_p1_sharpe_real"], 3),
              "robust", round(rep["pick_robust_p1"], 3), "screen", rep["screen_pass"], flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "grid":
        cmd_grid(sys.argv[2], tuple(sys.argv[3:]) or IDEAS)
    elif cmd == "report":
        cmd_report(tuple(sys.argv[2:]) or IDEAS)
