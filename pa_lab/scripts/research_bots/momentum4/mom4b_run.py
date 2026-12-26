"""Momentum 4, tester mom4b: M08 / M09 / M10 on MNQ - data, the 30-version grid, pick reports, luck tests, log.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py data
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py grid
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py report
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py shuffle <n> <seed>
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py placebo
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py rw <n>
    .venv/bin/python -I scripts/research_bots/momentum4/mom4b_run.py log        (ONE append to TRIALS.csv)
Data: Dukascopy NQ minutes Dec 2012 - 31 Dec 2025 only (cut at 00:00 New York 1 Jan 2026), Yahoo ^NDX daily before
the first NQ day (warm-up and the old-years gate; read line by line, stops at the first 2026 line).
Declaration: results/research_bots/momentum4/DECLARATION.md (mom4b addendum).
"""
import datetime as dt
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "momentum_cross"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import mom4b_rules as R  # noqa: E402
import mom4b_sim as S  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "momentum4"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/mom4b")
BARS = SCR / "bars.pkl"
YAHOO = LAB / "data" / "yahoo" / "^NDX.csv"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")
MNQ_PTS, USD, TICK = 1.12, 2.0, 0.25
NNQ_PTS, NNQ_USD = 2.25, 0.2
N_BONF = 186
RULES = ("M08", "M09", "M10")
SCALES = (0.5, 1.0, 2.0)
TFS = ("1D", "4h")
IDEA = {"M08": "mom4_M08_newhigh_trail", "M09": "mom4_M09_clenow", "M10": "mom4_M10_trend_intensity"}
COSTS = {"real": {"cost_pts": MNQ_PTS}, "x2": {"cost_pts": 2 * MNQ_PTS}, "bad_fills": {"cost_pts": MNQ_PTS + 4 * TICK},
         "pct0.005": {"pct": 0.00005}, "pct0.02": {"pct": 0.0002}, "gross": {"cost_pts": 0.0},
         "nnq": {"cost_pts": NNQ_PTS}}


def versions():
    V = []
    for rule in RULES:
        for tf in TFS:
            for s in SCALES:
                for ls in ((False,) if rule == "M08" else (False, True)):
                    V.append({"rule": rule, "tf": tf, "scale": s, "ls": ls})
    return V


def vname(v):
    return f"{v['rule']}_{v['tf']}_s{v['scale']:g}_{'LS' if v['ls'] else 'L'}"


def jdump(obj, f):
    json.dump(obj, open(f, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


# ------------------------------------------------------------------ data
def data():
    import momx_data as MD                      # read-only: the momentum_cross bar builder (18:00 NY anchor)
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "bot_a"))
    import common                               # bot_a load_minutes: logged unlock
    from lab.guard import unlock
    m = common.load_minutes("USATECHIDXUSD")        # reads inside its own logged unlock
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    m = m[m["ts_event"] < CUT].sort_values("ts_event").reset_index(drop=True)
    print("minutes", len(m), m["ts_event"].iloc[0], m["ts_event"].iloc[-1], flush=True)
    b4 = MD.bars_from_minutes(m, 240)
    bd_direct = MD.bars_from_minutes(m, MD.DAY_MIN)
    bd = S.daily_from_4h(b4)
    same = np.allclose(bd[["o", "h", "l", "c"]].to_numpy(), bd_direct[["o", "h", "l", "c"]].to_numpy())
    print("4h bars", len(b4), "days", len(bd), "daily from 4h == daily from minutes:", same, flush=True)
    first = int(bd["day"].iloc[0])
    y = S.read_yahoo(YAHOO, first)
    print("yahoo rows", len(y), dt.date.fromordinal(int(y.day.iloc[0])), dt.date.fromordinal(int(y.day.iloc[-1])))
    SCR.mkdir(parents=True, exist_ok=True)
    with unlock("final_test"):
        pickle.dump({"b4": b4, "yahoo": y}, open(BARS, "wb"))


def load_bars():
    from lab.guard import unlock
    with unlock("final_test"):
        return pickle.load(open(BARS, "rb"))


def make_sets(b4, yahoo):
    """Everything a run needs from one 4h bar table (real or shuffled): T4, Td (NQ days), W (warm-up + NQ days)."""
    bd = S.daily_from_4h(b4)
    days = bd["day"].to_numpy(np.int64)
    T4 = S.bars_dict(b4, days)
    Td = S.bars_dict(bd, days)
    W, nW = S.splice(yahoo, bd)
    return {"days": days, "4h": T4, "1D": Td, "W": W, "nW": nW}


class Runner:
    """Weights and vol per version on one data set, cached; contracts q for B; simulations by cost."""

    def __init__(self, D):
        self.D = D
        self.vol = {}
        self.w = {}

    def q(self, v, B=1):
        tf = v["tf"]
        key = (v["rule"], tf, v["scale"], v["ls"])
        if key not in self.w:
            if tf == "1D":
                W, nW = self.D["W"], self.D["nW"]
                if "1D" not in self.vol:
                    self.vol["1D"] = S.vol(W["c"], "1D")
                ww = R.weight(v["rule"], W, v["scale"], v["ls"], S.BPY["1D"])
                self.w[key] = S.exposure(ww, self.vol["1D"])[nW:]
            else:
                T = self.D["4h"]
                if "4h" not in self.vol:
                    self.vol["4h"] = S.vol(T["c"], "4h")
                ww = R.weight(v["rule"], T, v["scale"], v["ls"], S.BPY["4h"])
                self.w[key] = S.exposure(ww, self.vol["4h"])
        return S.round_half_up(self.w[key] * B)

    def run(self, v, cost="real", B=1, q=None):
        T = self.D[v["tf"]]
        qq = self.q(v, B) if q is None else q
        r = S.simulate(T, qq, **COSTS[cost])
        pts, pct = S.daily(T, r, len(self.D["days"]))
        return r, pts / B, pct / B


def period_counts(D, v, r):
    T = D[v["tf"]]
    out = {}
    for nm, (s, e) in S.PERIODS.items():
        msk = (T["day"] >= s) & (T["day"] < e)
        out["chg_" + nm] = float(r["chg"][msk].sum())
    return out


# ------------------------------------------------------------------ grid
def grid():
    t0 = time.time()
    bars = load_bars()
    D = make_sets(bars["b4"], bars["yahoo"])
    RN = Runner(D)
    days = D["days"]
    rows = []
    for v in versions():
        row = {**v, "name": vname(v)}
        for c in ("real", "pct0.005", "pct0.02", "gross", "x2", "bad_fills"):
            r, pts, pct = RN.run(v, c)
            sh = S.period_sharpes(days, pct)
            pre = "" if c == "real" else c + "_"
            for nm, x in sh.items():
                row[f"{pre}sh_{nm}"] = x
            if c == "real":
                row.update(period_counts(D, v, r))
                row["episodes"] = int(len(r["e_net"]))
                row["usd_year"] = float(pts.sum() * USD / ((days[-1] - days[0] + 1) / 365.25))
                held = r["held"] != 0
                row["time_in_market"] = float(np.bincount(D[v["tf"]]["di"], weights=held, minlength=len(days)).astype(bool).mean())
                first_q = np.flatnonzero(RN.q(v) != 0)
                row["first_trade_day"] = dt.date.fromordinal(int(D[v["tf"]]["day"][first_q[0]])).isoformat() if len(first_q) else None
        r5, _, pct5 = RN.run(v, "real", B=5)
        for nm, x in S.period_sharpes(days, pct5).items():
            row[f"B5_sh_{nm}"] = x
        rows.append(row)
        print(row["name"], {k: round(row[k], 2) for k in ("sh_p1", "sh_p2", "sh_p3", "sh_all")},
              int(row["chg_p1"]), flush=True)
    df = pd.DataFrame(rows)
    # robust p1 score: own p1 Sharpe averaged with scale neighbours, same rule, bar size and direction
    df["robust_p1"] = np.nan
    for (rule, tf, ls), g in df.groupby(["rule", "tf", "ls"]):
        sc = lc.robust({(SCALES.index(s),): x for s, x in zip(g["scale"], g["sh_p1"])})
        for i, s in zip(g.index, g["scale"]):
            df.loc[i, "robust_p1"] = sc[(SCALES.index(s),)]
    picks = {}
    for rule in RULES:
        g = df[df.rule == rule]
        elig = g[g.chg_p1 >= 30]
        src = elig if len(elig) else g
        # exact ties (identical p1 series): the as-sent scale 1 first, then daily before 4h (addendum 2026-12-26)
        src = src.assign(_r=src["robust_p1"].round(9), _s=(src["scale"] - 1.0).abs(), _t=(src["tf"] == "4h"))
        best = src.sort_values(["_r", "_s", "_t"], ascending=[False, True, True]).iloc[0]
        picks[rule] = {"name": best["name"], "robust_p1": float(best["robust_p1"]), "eligible_30": bool(len(elig)),
                       "first_screen": "pass" if best["robust_p1"] >= 0.3 else "DEAD (p1 robust Sharpe < 0.3)"}
        pos = {p: int((g[p] > 0).sum()) for p in ("sh_p1", "sh_p2", "sh_p3", "sh_all")}
        pos["all_three"] = int(((g.sh_p1 > 0) & (g.sh_p2 > 0) & (g.sh_p3 > 0)).sum())
        picks[rule]["positive_versions"] = pos
        picks[rule]["n_versions"] = int(len(g))
        g.to_csv(OUT / rule / "versions.csv", index=False, float_format="%.4f") if (OUT / rule).is_dir() else None
    df.to_csv(SCR / "grid30.csv", index=False)
    jdump({"picks": picks, "sd_sharpe_all": float(df.sh_all.std(ddof=1)), "secs": round(time.time() - t0, 1)},
          SCR / "grid_summary.json")
    print(json.dumps(picks, indent=1))


# ------------------------------------------------------------------ benchmarks
def buy_hold(D):
    T = D["1D"]
    c = T["c"]
    d = np.r_[0.0, np.diff(c)]
    d[1:][T["gapn"][:-1]] = 0.0
    pc = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    pc[1:][T["gapn"][:-1]] = 0.0
    return d, pc


def bench54(D):
    import momx_engine as E                     # read-only: the momentum_cross code
    T = D["4h"]
    r = E.run_version(T["o"], T["h"], T["l"], T["c"], 50, 0.5, False, False, T["gapn"])
    pts, pc = E.daily_series(T, r, len(D["days"]), cost_pts=MNQ_PTS)
    return pts, pc


def money(days, pts_usd):
    """$ figures from daily $ (mark to market)."""
    nyears = (days[-1] - days[0] + 1) / 365.25
    eq = np.cumsum(pts_usd)
    drop = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
    mo = pd.Series(pts_usd).groupby(dts.year * 100 + dts.month).sum()
    yr = pd.Series(pts_usd).groupby(dts.year).sum()
    return {"usd_total": float(eq[-1]), "usd_year": float(eq[-1] / nyears), "worst_drop": drop,
            "worst_month": float(mo.min()), "per_year": {int(k): float(v) for k, v in yr.items()}}


def bench_summary(D, pts, pc):
    days = D["days"]
    out = {"sharpe": S.period_sharpes(days, pc)}
    out.update(money(days, pts * USD))
    return out


# ------------------------------------------------------------------ one pick in detail
def episodes(D, v, r, B=1):
    T = D[v["tf"]]
    tc = T["t_close"]
    s, e = r["e_s"], r["e_e"]
    t_in = tc[np.maximum(s - 1, 0)]
    t_out = tc[e]
    return pd.DataFrame({"side": r["e_side"], "entry_day": T["day"][s], "exit_day": T["day"][e],
                         "net_pts": r["e_net"] / B, "usd": r["e_net"] / B * USD,
                         "pct": r["e_net"] / B / T["o"][s] * 100, "hold_days": (t_out - t_in) / 86400e9,
                         "max_contracts": r["e_max"], "avg_contracts": r["e_cb"] / np.maximum(e - s + 1, 1)})


def detail(D, RN, v, cost="real", B=1):
    r, pts, pct = RN.run(v, cost, B)
    days = D["days"]
    usd_per_pt = NNQ_USD if cost == "nnq" else USD
    out = {"sharpe": S.period_sharpes(days, pct)}
    m = money(days, pts * usd_per_pt)
    out.update({k: m[k] for k in ("usd_total", "usd_year", "worst_drop", "worst_month")})
    out["per_period_usd"] = {nm: float(pts[(days >= s) & (days < e)].sum() * usd_per_pt)
                             for nm, (s, e) in S.PERIODS.items()}
    return out, r, pts, pct, m


def report():
    bars = load_bars()
    D = make_sets(bars["b4"], bars["yahoo"])
    RN = Runner(D)
    days = D["days"]
    gs = json.load(open(SCR / "grid_summary.json"))
    df = pd.read_csv(SCR / "grid30.csv")
    bh_pts, bh_pc = buy_hold(D)
    b54_pts, b54_pc = bench54(D)
    BH, B54 = bench_summary(D, bh_pts, bh_pc), bench_summary(D, b54_pts, b54_pc)
    ntr = sum(1 for _ in open(TRIALS)) - 1
    sd_all = gs["sd_sharpe_all"]
    import momx_stats as MS                     # read-only: the lab's deflated Sharpe helper
    allrep = {"buy_hold": BH, "pick54": B54}
    for rule in RULES:
        pk = gs["picks"][rule]
        row = df[df.name == pk["name"]].iloc[0]
        v = {"rule": rule, "tf": row["tf"], "scale": float(row["scale"]), "ls": bool(row["ls"])}
        rep = {"pick": pk, "version": v}
        main, r, pts, pct, m = detail(D, RN, v)
        rep["real"] = main
        rep["per_year"] = {}
        dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
        for y in sorted(set(dts.year)):
            msk = np.asarray(dts.year == y)
            rep["per_year"][int(y)] = {"sharpe": S.sharpe(pct[msk]), "usd": float(pts[msk].sum() * USD),
                                       "bh_usd": float(bh_pts[msk].sum() * USD), "p54_usd": float(b54_pts[msk].sum() * USD)}
        rep["costs"] = {}
        for c in COSTS:
            o, *_ = detail(D, RN, v, c)
            rep["costs"][c] = {"sharpe": o["sharpe"], "usd_year": o["usd_year"], "worst_drop": o["worst_drop"]}
        o5, r5, *_ = detail(D, RN, v, "real", B=5)
        rep["B5_per_contract"] = {"sharpe": o5["sharpe"], "usd_year": o5["usd_year"], "worst_drop": o5["worst_drop"]}
        E = episodes(D, v, r)
        E.to_csv(OUT / rule / "pick_episodes.csv", index=False, float_format="%.4f")
        T = D[v["tf"]]
        held = r["held"]
        inmk = held != 0
        k1 = math.ceil(0.01 * len(E))
        srt = np.sort(E.usd.to_numpy())
        dsrt = np.sort(pts * USD)
        kd = math.ceil(0.01 * len(dsrt))
        streak = cur = 0
        for x in E.usd:
            cur = cur + 1 if x < 0 else 0
            streak = max(streak, cur)
        nyears = (days[-1] - days[0] + 1) / 365.25
        rep["trades"] = {
            "contract_changes": float(r["chg"].sum()), "changes_a_year": float(r["chg"].sum() / nyears),
            "changes_p1": float(row["chg_p1"]), "episodes": int(len(E)), "episodes_a_year": float(len(E) / nyears),
            "win_episodes": float((E.usd > 0).mean()) if len(E) else None,
            "avg_usd_episode": float(E.usd.mean()) if len(E) else None,
            "longest_losing_streak_episodes": int(streak),
            "usd_wo_best1pct_episodes": float(srt[:len(srt) - k1].sum()), "n_best1pct_episodes": k1,
            "usd_wo_best1pct_days": float(dsrt[:len(dsrt) - kd].sum()), "n_best1pct_days": kd,
            "buys": {"n": int((E.side == 1).sum()), "usd": float(E.usd[E.side == 1].sum())},
            "sells": {"n": int((E.side == -1).sum()), "usd": float(E.usd[E.side == -1].sum())},
            "hold_days_median": float(E.hold_days.median()) if len(E) else None,
            "hold_days_p25_p75": [float(E.hold_days.quantile(.25)), float(E.hold_days.quantile(.75))] if len(E) else None,
            "hold_days_max": float(E.hold_days.max()) if len(E) else None,
            "time_in_market_days": float(np.bincount(T["di"], weights=inmk, minlength=len(days)).astype(bool).mean()),
            "time_in_market_bars": float(inmk.mean()),
            "avg_contracts_when_in": float(np.abs(held[inmk]).mean()) if inmk.any() else 0.0,
            "share_bars_2_contracts": float((np.abs(held) >= 2).mean()),
            "best_episode_usd": float(E.usd.max()) if len(E) else None, "worst_episode_usd": float(E.usd.min()) if len(E) else None}
        # luck: t-tests, trade order, deflated Sharpe
        rep["ttest_daily_pct"] = lc.ttest_R(pct, N_BONF)
        rep["ttest_episodes_pct"] = lc.ttest_R(E.pct.to_numpy(), N_BONF)
        rep["trade_order_mc_usd"] = lc.trade_order_mc(E.usd.to_numpy(), n=10000, seed=1)
        mo = pd.Series(pts * USD).groupby(dts.year * 100 + dts.month).sum().to_numpy()
        rep["month_order_mc_usd"] = lc.trade_order_mc(mo, n=10000, seed=2)
        rep["deflated_sharpe_all_trials"] = MS.deflated_sharpe(pct, ntr + 30, sd_all)
        rep["deflated_sharpe_186"] = MS.deflated_sharpe(pct, N_BONF, sd_all)
        rep["corr_buy_hold"] = float(np.corrcoef(pct, bh_pc)[0, 1])
        bhs = BH["sharpe"]
        rep["beats_holding"] = {"whole_span_higher": main["sharpe"]["all"] > bhs["all"],
                                "not_below_in_p2_and_p3": main["sharpe"]["p2"] >= bhs["p2"] and main["sharpe"]["p3"] >= bhs["p3"]}
        rep["vs54"] = {"whole_span_higher": main["sharpe"]["all"] > B54["sharpe"]["all"]}
        # held vs flat days: does the rule pick better days than it skips? (no look-ahead: held from the prior close)
        Td = D["1D"]
        day_held = np.bincount(T["di"], weights=inmk, minlength=len(days)) > 0
        rep["bh_pct_on_held_days"] = float(bh_pc[day_held].mean()) if day_held.any() else None
        rep["bh_pct_on_flat_days"] = float(bh_pc[~day_held].mean()) if (~day_held).any() else None
        # filter check (M09's 4-sigma move filter)
        if rule == "M09":
            rep["filter_check"] = m09_filter_check(D, RN, v)
        # neighbours (scale one step, same bar size and direction)
        nb = df[(df.rule == rule) & (df.tf == v["tf"]) & (df.ls == v["ls"])]
        rep["scale_neighbours"] = nb[["name", "sh_p1", "sh_p2", "sh_p3", "sh_all"]].to_dict("records")
        rep["as_sent"] = df[(df.rule == rule) & (df.tf == "1D") & (df.scale == 1.0) & (~df.ls)][
            ["name", "sh_p1", "sh_p2", "sh_p3", "sh_all", "usd_year"]].to_dict("records")
        rep["gate"] = gate(bars["yahoo"], rule)
        rep["benchmarks"] = {"buy_hold": BH, "pick54": B54}
        jdump(rep, OUT / rule / "pick_report.json")
        allrep[rule] = rep
        print(rule, pk["name"], {k: round(x, 2) for k, x in main["sharpe"].items()}, round(main["usd_year"]),
              round(main["worst_drop"]), "gate", rep["gate"]["sharpe"], flush=True)
    print("BH", BH["sharpe"], round(BH["usd_year"]), round(BH["worst_drop"]))
    print("54", B54["sharpe"], round(B54["usd_year"]), round(B54["worst_drop"]))
    jdump(allrep, SCR / "report_all.json")


def m09_filter_check(D, RN, v):
    """Episodes of M09 WITHOUT the 4-sigma move filter, split at ENTRY time (no hindsight): removed = the filter was
    blocking (a big move in the window) at the entry decision bar; kept = it was not."""
    T = D[v["tf"]]
    if v["tf"] == "1D":
        W, nW = D["W"], D["nW"]
        P = R.m09_parts(W["c"], v["scale"], S.BPY["1D"], W["skip"])
        ww = R._m09(np.ascontiguousarray(W["c"]), P["ma"], P["score"], P["r2"], np.zeros(len(W["c"]), np.bool_),
                    P["ready"], v["ls"])
        q0 = S.round_half_up(S.exposure(ww, RN.vol["1D"])[nW:])
        big = P["big"][nW:]
    else:
        P = R.m09_parts(T["c"], v["scale"], S.BPY["4h"], T["skip"])
        ww = R._m09(np.ascontiguousarray(T["c"]), P["ma"], P["score"], P["r2"], np.zeros(len(T["c"]), np.bool_),
                    P["ready"], v["ls"])
        q0 = S.round_half_up(S.exposure(ww, RN.vol["4h"]))
        big = P["big"]
    r0, pts0, pct0 = RN.run(v, "real", q=q0)
    E0 = episodes(D, v, r0)
    removed = big[np.maximum(r0["e_s"] - 1, 0)]
    g = lambda msk: {"episodes": int(msk.sum()), "usd": float(E0.usd[msk].sum()),
                     "avg_usd": float(E0.usd[msk].mean()) if msk.any() else None,
                     "win": float((E0.usd[msk] > 0).mean()) if msk.any() else None}
    return {"split": "at the entry decision bar (no hindsight)", "no_filter_sharpe": S.period_sharpes(D["days"], pct0),
            "no_filter_usd_year": float(pts0.sum() * USD / ((D["days"][-1] - D["days"][0] + 1) / 365.25)),
            "kept": g(~removed), "removed": g(removed)}


def gate(yahoo, rule):
    """As-sent version (daily, scale 1, long only) on Yahoo ^NDX 1993 - Nov 2012, 1 unit per contract, 0.02%."""
    W = {x: yahoo[x].to_numpy(float) for x in ("o", "h", "l", "c")}
    W["skip"] = np.zeros(len(W["c"]), bool)
    w = R.weight(rule, W, 1.0, False, 252.0)
    q = S.round_half_up(S.exposure(w, S.vol(W["c"], "1D")))
    day = yahoo["day"].to_numpy(np.int64)
    start = dt.date(1993, 1, 1).toordinal()
    q[day < start] = 0.0
    T = {"o": W["o"], "c": W["c"], "gapn": np.zeros(len(day), bool)}
    r = S.simulate(T, q, pct=0.0002)
    prev = np.r_[W["o"][0], W["c"][:-1]]
    pc = r["pnl"] / prev * 100
    msk = day >= start
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in day[msk]])
    yrs = pd.Series(pc[msk]).groupby(dts.year).sum()
    bh = np.r_[0.0, np.diff(W["c"]) / W["c"][:-1] * 100][msk]
    return {"sharpe": round(S.sharpe(pc[msk]), 3), "sum_pct": float(pc[msk].sum()), "alive": bool(pc[msk].sum() > 0),
            "buy_hold_sharpe": round(S.sharpe(bh), 3), "time_in_market": float((r["held"][msk] != 0).mean()),
            "per_year_pct": {int(k): round(float(x), 1) for k, x in yrs.items()},
            "span": [dt.date.fromordinal(int(day[msk][0])).isoformat(), dt.date.fromordinal(int(day[-1])).isoformat()]}


# ------------------------------------------------------------------ luck: slot shuffle
def shuffle_4h(T, rng):
    """4h moves (gap from the last close, high / low / close against the open) swapped within calendar year and
    time-of-day slot; the move into the bar after a data hole stays in place. Prices rebuilt from the first bar."""
    o, h, l, c = T["o"], T["h"], T["l"], T["c"]
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    yr = (T["day"] - 719163).astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64)
    key = yr * 100 + T["slot"]
    free = np.flatnonzero(~T["skip"])
    free = free[free > 0]
    kf = key[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    idx = np.arange(len(c))
    idx[a] = b
    lc_ = np.log(c[0]) + np.cumsum(np.r_[0.0, (g[idx] + cc[idx])[1:]])
    lo_ = lc_ - cc[idx]
    lo_[0] = np.log(o[0])
    o2, c2 = np.exp(lo_), np.exp(lc_)
    h2 = np.maximum(np.exp(lo_ + hh[idx]), np.maximum(o2, c2))
    l2 = np.minimum(np.exp(lo_ + ll[idx]), np.minimum(o2, c2))
    return o2, h2, l2, c2


def run_all_sharpe(D, cost="real"):
    RN = Runner(D)
    out = []
    for v in versions():
        _, _, pct = RN.run(v, cost)
        out.append(S.sharpe(pct))
    return out


def shuffle(n, seed):
    bars = load_bars()
    b4 = bars["b4"]
    D0 = make_sets(b4, bars["yahoo"])
    T = D0["4h"]
    rng = np.random.default_rng(seed)
    f = SCR / f"shuffle_{seed}.npy"
    res = list(np.load(f)) if f.exists() else []
    t0 = time.time()
    while len(res) < n:
        o2, h2, l2, c2 = shuffle_4h(T, rng)
        b = b4.copy()
        b["o"], b["h"], b["l"], b["c"] = o2, h2, l2, c2
        res.append(run_all_sharpe(make_sets(b, bars["yahoo"])))
        if len(res) % 20 == 0:
            np.save(f, np.array(res))
            print(seed, len(res), round(time.time() - t0), flush=True)
    np.save(f, np.array(res))


def shuffle_summary():
    df = pd.read_csv(SCR / "grid30.csv")
    gs = json.load(open(SCR / "grid_summary.json"))
    sims = np.concatenate([np.load(f) for f in sorted(SCR.glob("shuffle_*.npy"))])
    names = [vname(v) for v in versions()]
    real = df.set_index("name").loc[names, "sh_all"].to_numpy()
    single, fam = lc.familywise_p(real, sims)
    out = {"n_shuffles": int(len(sims)), "statistic": "whole-span (Dec 2012 - Dec 2025) daily Sharpe, real MNQ cost",
           "null_max_median": float(np.median(sims.max(axis=1))), "null_max_p95": float(np.percentile(sims.max(axis=1), 95)),
           "versions_fam_p_le_0.05": int((fam <= 0.05).sum()), "picks": {}}
    for rule in RULES:
        i = names.index(gs["picks"][rule]["name"])
        out["picks"][rule] = {"name": names[i], "real": float(real[i]), "single_p": float(single[i]),
                              "familywise_p": float(fam[i]), "null_median": float(np.median(sims[:, i])),
                              "null_p95": float(np.percentile(sims[:, i], 95))}
    return out


# ------------------------------------------------------------------ luck: day-shift placebo
def placebo(n=1000, seed=7):
    bars = load_bars()
    D = make_sets(bars["b4"], bars["yahoo"])
    RN = Runner(D)
    V = versions()
    names = [vname(v) for v in V]
    real = []
    qs = []
    for v in V:
        q = RN.q(v)
        qs.append(q)
        _, _, pct = RN.run(v, "real", q=q)
        real.append(S.sharpe(pct))
    rng = np.random.default_rng(seed)
    fr = rng.uniform(0.05, 0.95, n)
    sims = np.zeros((n, len(V)))
    for i, x in enumerate(fr):
        for j, v in enumerate(V):
            q = qs[j]
            _, _, pct = RN.run(v, "real", q=np.roll(q, int(round(x * len(q)))))
            sims[i, j] = S.sharpe(pct)
    single, fam = lc.familywise_p(real, sims)
    gs = json.load(open(SCR / "grid_summary.json"))
    out = {"n": n, "picks": {}}
    for rule in RULES:
        i = names.index(gs["picks"][rule]["name"])
        out["picks"][rule] = {"name": names[i], "real": real[i], "single_p": float(single[i]),
                              "familywise_p": float(fam[i]), "null_median": float(np.median(sims[:, i]))}
    jdump(out, SCR / "placebo.json")
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ luck: random walk
def rw(n=200, seed=11):
    bars = load_bars()
    b4 = bars["b4"]
    D0 = make_sets(b4, bars["yahoo"])
    T = D0["4h"]
    lr = np.diff(np.log(T["c"]))
    lr = lr[~T["skip"][1:]]
    sig, mu = float(lr.std()), float(lr.mean())
    hl = float(np.median(np.log(T["h"] / T["l"])))
    y = bars["yahoo"]
    yl = np.diff(np.log(y["c"].to_numpy()))
    ysig = float(yl.std())
    rng = np.random.default_rng(seed)
    out = {}
    for lab, drift in (("no_drift", 0.0), ("drift", mu)):
        sims = []
        for i in range(n):
            ny = len(y)
            yc = np.exp(np.cumsum(rng.normal(drift * 6, ysig, ny)))
            yc *= T["o"][0] / yc[-1]                  # the walk reaches the real first NQ level at the splice
            yy = pd.DataFrame({"day": y["day"], "o": np.r_[yc[0], yc[:-1]], "h": 0.0, "l": 0.0, "c": yc})
            yy["h"] = np.maximum(yy.o, yy.c) * np.exp(np.abs(rng.normal(0, ysig / 2, ny)))
            yy["l"] = np.minimum(yy.o, yy.c) * np.exp(-np.abs(rng.normal(0, ysig / 2, ny)))
            nb = len(T["c"])
            c = yc[-1] * np.exp(np.cumsum(rng.normal(drift, sig, nb)))
            o = np.r_[yc[-1], c[:-1]]
            h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, hl / 2, nb)))
            l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, hl / 2, nb)))
            b = b4.copy()
            b["o"], b["h"], b["l"], b["c"] = o, h, l, c
            Dz = make_sets(b, yy)
            sims.append(run_all_sharpe(Dz) + run_all_sharpe(Dz, "gross"))
            if (i + 1) % 25 == 0:
                print(lab, i + 1, flush=True)
        allsims = np.array(sims)
        names = [vname(v) for v in versions()]
        sims, gsims = allsims[:, :len(names)], allsims[:, len(names):]
        out[lab + "_gross"] = {"n": n, "mean_all_versions": float(gsims.mean()),
                               "per_rule_mean": {rr: float(gsims[:, [k for k, nm in enumerate(names) if nm.startswith(rr)]].mean())
                                                 for rr in RULES},
                               "per_version_mean": dict(zip(names, map(float, gsims.mean(axis=0))))}
        out[lab] = {"n": n, "mean_all_versions": float(sims.mean()),
                    "per_rule_mean": {rr: float(sims[:, [k for k, nm in enumerate(names) if nm.startswith(rr)]].mean())
                                      for rr in RULES},
                    "per_version_mean": dict(zip(names, map(float, sims.mean(axis=0)))),
                    "per_version_p95": dict(zip(names, map(float, np.percentile(sims, 95, axis=0))))}
    out["note"] = ("walk starts at the real first NQ level; '<lab>' = real MNQ cost (1.12 pts), '<lab>_gross' = no cost; "
                   "4h moves normal with the real 4h stdev; daily warm-up also a walk")
    jdump(out, SCR / "rw.json")
    print(json.dumps({k: (v["mean_all_versions"], v["per_rule_mean"]) for k, v in out.items() if k != "note"}))


# ------------------------------------------------------------------ trials log
def log():
    today = "2026-12-26"
    lines = []
    for v in versions():
        lines.append(f"mom4b,{IDEA[v['rule']]},{vname(v)},NQ 2012-12..2025-12,{today}\n")
    with open(TRIALS, "a") as f:
        f.write("".join(lines))
    print("appended", len(lines))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "data":
        data()
    elif cmd == "grid":
        grid()
    elif cmd == "report":
        report()
    elif cmd == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "shufsum":
        jdump(shuffle_summary(), SCR / "shuffle.json")
        print(json.dumps(shuffle_summary(), indent=1))
    elif cmd == "placebo":
        placebo()
    elif cmd == "rw":
        rw(int(sys.argv[2]))
    elif cmd == "log":
        log()
