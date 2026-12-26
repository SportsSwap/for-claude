"""M15 Close momentum, stress-gated, on NQ / MNQ: prep, grid, report, slot shuffle, random walk, trials log.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4c_run.py prep
    .venv/bin/python -I scripts/research_bots/momentum4/mom4c_run.py grid|report|rw|log
    .venv/bin/python -I scripts/research_bots/momentum4/mom4c_run.py shuffle N SEED

Rules: results/research_bots/momentum4/DECLARATION.md (M15 + M15 addendum 2026-12-26). Data Dec 2012 - 31 Dec 2025.
Outputs: results/research_bots/momentum4/M15/.
"""
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (HERE, LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import mom4c_core as K  # noqa: E402
import mom4c_data as Dm  # noqa: E402

OUT = LAB / "results" / "research_bots" / "momentum4" / "M15"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
SCR = Dm.SCR
TICK = 0.25
NNQ_PTS, NNQ_USD = 2.25, 0.2
COSTS = {"real": {"pts": K.MNQ_PTS}, "x2": {"pts": 2 * K.MNQ_PTS}, "bad_fills": {"pts": K.MNQ_PTS + 4 * TICK},
         "pct0.005": {"pct": 0.00005}, "pct0.02": {"pct": 0.0002}, "gross": {"pts": 0.0}}
N_ALL_RULES = 186


def _d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


BOUNDS = [("p1", _d(2012, 12, 1), _d(2021, 10, 1)), ("p2", _d(2021, 10, 1), _d(2024, 8, 1)),
          ("p3", _d(2024, 8, 1), _d(2026, 1, 1)), ("all", _d(2012, 12, 1), _d(2026, 1, 1))]
VERSIONS = [(g, f, d) for g in (0, 1) for f in (0, 1) for d in (0, 1)]


def vname(v):
    g, f, d = v
    return f"gate={'on' if g == 0 else 'off'},m04={'on' if f == 0 else 'off'},dir={'both' if d == 0 else 'long'}"


def vtrades(F, v, sizing="main"):
    g, f, d = v
    return K.trades(F, gate=(g == 0), filt=(f == 0), long_only=(d == 1), sizing=sizing)


def jdump(obj, f):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, float) and not math.isfinite(o):
            return None
        raise TypeError(type(o))
    Path(f).write_text(json.dumps(obj, indent=1, default=conv))


# ------------------------------------------------------------------ prep (the only step that reads minutes)
def start_stamp_check(m):
    """Mean |high - low| per minute stamp around the 09:30 cash open, 2019 regular days (start-stamped data: the
    jump sits on the minute stamped 09:30)."""
    day, mod = K._local(m)
    yr = (day - 719163).astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    out = {}
    for mm in range(566, 575):
        msk = (mod == mm) & (yr == 2019)
        rng = (m["high"].to_numpy() - m["low"].to_numpy())[msk]
        out[f"{mm // 60:02d}:{mm % 60:02d}"] = float(np.mean(rng))
    return out


def prep():
    m = Dm.load_nq()
    info = {"first_utc": str(m.ts_event.iloc[0]), "last_utc": str(m.ts_event.iloc[-1]), "minutes": int(len(m)),
            "start_stamp_check_mean_range_2019": start_stamp_check(m)}
    B = K.bars5(m)
    used = K.used_days(m)
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez(SCR / "bars.npz", fday=B["fday"], slot=B["slot"], c=B["c"], used=used)
    info["bars5"] = int(len(B["c"])); info["used_days"] = int(len(used))
    print(json.dumps(info, indent=1))
    OUT.mkdir(parents=True, exist_ok=True)
    jdump(info, OUT / "data_check.json")


def load_B():
    z = np.load(SCR / "bars.npz")
    return {"fday": z["fday"], "slot": z["slot"], "c": z["c"]}, z["used"]


def table(B, used, warm=None):
    D, c = K.daily_closes(B)
    if warm is None:
        warm = Dm.warmup(D, c)
    return K.table_from_bars(B, used, D, c, warm), warm


# ------------------------------------------------------------------ stats
def periods(F, tr, **cost):
    days = F.day.to_numpy()
    pc = K.daily_pct(tr, days, **cost)
    usd = K.net_pts(tr, **cost) * K.MNQ_USD
    out = {}
    for nm, s, e in BOUNDS:
        dm = (days >= s) & (days < e)
        tm = (tr.day.to_numpy() >= s) & (tr.day.to_numpy() < e)
        yrs = dm.sum() / 252.0
        out[nm] = {"sharpe": lc.sharpe(pc[dm]), "trades": int(tm.sum()), "usd": float(usd[tm].sum()),
                   "usd_year": float(usd[tm].sum() / yrs), "usd_trade": float(usd[tm].mean()) if tm.any() else 0.0,
                   "win": float((usd[tm] > 0).mean()) if tm.any() else None, "trades_year": float(tm.sum() / yrs)}
    return out, pc


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(F, tr, usd_pt=K.MNQ_USD, **cost):
    u = K.net_pts(tr, **cost) * usd_pt
    dates = pd.to_datetime([dt.date.fromordinal(int(x)) for x in tr.day])
    yr = pd.Series(u).groupby(dates.year).sum()
    nyr = pd.Series(u).groupby(dates.year).size()
    mo = pd.Series(u).groupby(dates.year * 100 + dates.month).sum()
    eq = np.cumsum(u)
    k = math.ceil(0.01 * len(u))
    srt = np.sort(u)
    side = tr.side.to_numpy()
    nyears = (F.day.iloc[-1] - F.day.iloc[0] + 1) / 365.25
    return {"trades": int(len(u)), "usd_total": float(u.sum()), "usd_year": float(u.sum() / nyears),
            "usd_trade": float(u.mean()), "win": float((u > 0).mean()), "trades_a_year": float(len(u) / nyears),
            "worst_month": float(mo.min()), "losing_months_share": float((mo < 0).mean()),
            "worst_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
            "longest_losing_streak": _streak(u), "usd_wo_best1pct": float(srt[:len(srt) - k].sum()), "n_best1pct": k,
            "buys_n": int((side > 0).sum()), "buys_usd": float(u[side > 0].sum()),
            "sells_n": int((side < 0).sum()), "sells_usd": float(u[side < 0].sum()),
            "per_year": {int(y): {"usd": float(v), "trades": int(nyr[y])} for y, v in yr.items()}}


# ------------------------------------------------------------------ grid
def grid():
    B, used = load_B()
    F, _ = table(B, used)
    F.to_parquet(SCR / "F.parquet")
    rows, sh = [], {}
    for v in VERSIONS:
        tr = vtrades(F, v)
        row = {"version": vname(v), "gate": "on" if v[0] == 0 else "off", "m04": "on" if v[1] == 0 else "off",
               "dir": "both" if v[2] == 0 else "long"}
        for c, kw in COSTS.items():
            per, _ = periods(F, tr, **kw)
            for p in ("p1", "p2", "p3", "all"):
                row[f"sh_{p}_{c}"] = round(per[p]["sharpe"], 3)
            if c == "real":
                for p in ("p1", "p2", "p3", "all"):
                    row[f"trades_{p}"] = per[p]["trades"]
                    row[f"usd_year_{p}"] = round(per[p]["usd_year"], 1)
                    row[f"usd_trade_{p}"] = round(per[p]["usd_trade"], 2)
                row["win_all"] = round(per["all"]["win"], 3)
        sh[v] = row["sh_p1_real"]
        rows.append(row)
    rob = lc.robust(sh)
    for r, v in zip(rows, VERSIONS):
        r["robust_p1_real"] = round(rob[v], 3)
    df = pd.DataFrame(rows)
    ok = df[df.trades_p1 >= 30]
    pick = ok.sort_values("robust_p1_real", ascending=False).iloc[0]
    df["pick"] = df.version == pick.version
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "versions.csv", index=False)
    pos = {p: int((df[f"sh_{p}_real"] > 0).sum()) for p in ("p1", "p2", "p3", "all")}
    pos["p1_p2_p3"] = int(((df.sh_p1_real > 0) & (df.sh_p2_real > 0) & (df.sh_p3_real > 0)).sum())
    summ = {"pick": pick.version, "positive_real_of_8": pos, "sd_sharpe_all_versions": float(df.sh_all_real.std()),
            "days": int(len(F)), "first_day": dt.date.fromordinal(int(F.day.iloc[0])).isoformat(),
            "last_day": dt.date.fromordinal(int(F.day.iloc[-1])).isoformat()}
    jdump(summ, OUT / "grid_summary.json")
    print(df[["version", "trades_p1", "sh_p1_real", "sh_p2_real", "sh_p3_real", "sh_all_real", "sh_p1_pct0.005",
              "sh_all_pct0.02", "usd_year_all", "usd_trade_all", "robust_p1_real"]].to_string())
    print(json.dumps(summ, indent=1))


# ------------------------------------------------------------------ report
def buy_hold(F):
    B, used = load_B()
    D, c = K.daily_closes(B)
    msk = (D >= BOUNDS[0][1]) & (D < BOUNDS[-1][2])
    D, c = D[msk], c[msk]
    d = np.r_[0.0, np.diff(c)]
    pc = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    hole = np.r_[False, np.diff(D) > 5]
    d[hole] = 0.0; pc[hole] = 0.0
    out = {}
    for nm, s, e in BOUNDS:
        dm = (D >= s) & (D < e)
        out[nm] = {"sharpe": lc.sharpe(pc[dm]), "usd_year": float(d[dm].sum() * K.MNQ_USD / (dm.sum() / 252.0))}
    eq = np.cumsum(d * K.MNQ_USD)
    out["worst_drop_usd"] = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in D]).year
    out["per_year_usd"] = {int(y): float(v) for y, v in pd.Series(d * K.MNQ_USD).groupby(yrs).sum().items()}
    return out


def mc54_long_days(days):
    """Days on which the #54 pick (momentum_cross) held its long at 15:30 New York."""
    T = pd.read_csv(LAB / "results" / "research_bots" / "momentum_cross" / "pick_trades.csv")
    t1530 = pd.to_datetime([dt.date.fromordinal(int(x)).isoformat() + " 15:30" for x in days]).tz_localize(K.NY)
    t1530 = t1530.tz_convert("UTC").to_numpy()
    en = pd.to_datetime(T.entry_utc, utc=True).to_numpy(); ex = pd.to_datetime(T.exit_utc, utc=True).to_numpy()
    long = np.zeros(len(days), bool)
    for a, b in zip(en, ex):
        long |= (t1530 > a) & (t1530 < b)
    return long


def removed(F, kept_v, wide_v):
    """Trades of the wider version wide_v that kept_v does not take (the filter's removed trades), vs those kept."""
    a, b = vtrades(F, wide_v), vtrades(F, kept_v)
    inb = np.isin(a.day.to_numpy(), b.day.to_numpy())
    u = K.net_usd(a)
    grp = lambda msk: {"trades": int(msk.sum()), "usd_trade": float(u[msk].mean()) if msk.any() else None,
                       "usd_total": float(u[msk].sum()), "win": float((u[msk] > 0).mean()) if msk.any() else None}
    return {"wider_version": vname(wide_v), "kept": grp(inb), "removed": grp(~inb)}


def deflated(pc, n_tr, sd_ann):
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "momentum_cross"))
    import momx_stats as S
    return S.deflated_sharpe(pc, n_tr, sd_ann)


def report():
    F = pd.read_parquet(SCR / "F.parquet")
    gs = json.load(open(OUT / "grid_summary.json"))
    v = next(x for x in VERSIONS if vname(x) == gs["pick"])
    rep = {"pick": vname(v)}
    tr = vtrades(F, v)
    rep["costs"] = {}
    for c, kw in COSTS.items():
        per, pc = periods(F, tr, **kw)
        rep["costs"][c] = per
        if c == "real":
            pc_real = pc
    rep["costs"]["nnq"] = {"usd_year": dollars(F, tr, usd_pt=NNQ_USD, pts=NNQ_PTS)["usd_year"],
                           "usd_trade": dollars(F, tr, usd_pt=NNQ_USD, pts=NNQ_PTS)["usd_trade"]}
    rep["dollars_1mnq"] = dollars(F, tr, pts=K.MNQ_PTS)
    days = F.day.to_numpy()
    yrs = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days]).year
    rep["sharpe_per_year"] = {int(y): lc.sharpe(pc_real[yrs == y]) for y in sorted(set(yrs))}
    # sizing variants (report only)
    sz = {}
    for s in ("base2", "skip", "weight"):
        t = vtrades(F, v, sizing=s)
        per, _ = periods(F, t, pts=K.MNQ_PTS)
        d = dollars(F, t, pts=K.MNQ_PTS)
        sz[s] = {"sharpe": {p: per[p]["sharpe"] for p in ("p1", "p2", "p3", "all")}, "trades": d["trades"],
                 "usd_year": d["usd_year"], "usd_trade": d["usd_trade"], "worst_drop": d["worst_drop"],
                 "contracts_traded_mean": float(t.qty.mean()) if len(t) else 0.0}
    rep["sizing_variants"] = sz
    # every version's main dollars (for the table)
    rep["all_versions"] = {}
    for x in VERSIONS:
        t = vtrades(F, x)
        per, _ = periods(F, t, pts=K.MNQ_PTS)
        d = dollars(F, t, pts=K.MNQ_PTS)
        rep["all_versions"][vname(x)] = {"sharpe": {p: per[p]["sharpe"] for p in ("p1", "p2", "p3", "all")},
                                         "usd_year": d["usd_year"], "usd_trade": d["usd_trade"],
                                         "trades_a_year": d["trades_a_year"], "worst_drop": d["worst_drop"],
                                         "buys_usd": d["buys_usd"], "sells_usd": d["sells_usd"],
                                         "usd_wo_best1pct": d["usd_wo_best1pct"]}
    # filters: what each switch removes, for the pick and for the full as-sent rule
    rep["filter_checks"] = {}
    for base in {v, (0, 0, 0)}:
        g, f, d = base
        key = vname(base)
        rep["filter_checks"][key] = {}
        if f == 0:
            rep["filter_checks"][key]["m04_filter"] = removed(F, base, (g, 1, d))
        if g == 0:
            rep["filter_checks"][key]["vol_gate"] = removed(F, base, (1, f, d))
    # gate buckets: plain rule (gate off, filter off, both) by vol rank third
    t0 = vtrades(F, (1, 1, 0))
    rk = F.set_index("day").loc[t0.day, "rank"].to_numpy()
    u0 = K.net_usd(t0)
    rep["plain_rule_by_vol_third"] = {nm: {"trades": int(m.sum()), "usd_trade": float(u0[m].mean())}
                                      for nm, m in (("low", rk <= 1 / 3), ("mid", (rk > 1 / 3) & (rk <= 2 / 3)),
                                                    ("high", rk > 2 / 3))}
    # benchmarks
    rep["buy_hold_1mnq"] = buy_hold(F)
    mc = json.load(open(LAB / "results" / "research_bots" / "momentum_cross" / "pick_report.json"))
    rep["pick54"] = {"name": mc["pick"], "sharpe": {p: mc["real"]["periods"][p]["sharpe"] for p in ("p1", "p2", "p3", "all")},
                     "usd_year": mc["real"]["dollars"]["usd_year"], "usd_trade": mc["real"]["dollars"]["avg_usd"],
                     "worst_drop": mc["real"]["dollars"]["worst_drop"]}
    lg = mc54_long_days(tr.day.to_numpy())
    u = K.net_usd(tr)
    rep["pick_on_days_54_long_vs_flat"] = {
        "54_long": {"trades": int(lg.sum()), "usd_trade": float(u[lg].mean()) if lg.any() else None},
        "54_flat": {"trades": int((~lg).sum()), "usd_trade": float(u[~lg].mean()) if (~lg).any() else None}}
    # luck (a), (b), deflated
    npts = K.net_pts(tr, pts=K.MNQ_PTS)
    rep["ttest_pts"] = {"bonf8": lc.ttest_R(npts, 8), "bonf186": lc.ttest_R(npts, N_ALL_RULES)}
    rep["trade_order_mc_usd"] = lc.trade_order_mc(u, n=10000, seed=1)
    ntr = sum(1 for _ in open(TRIALS)) - 1
    logged = (SCR / ".trials_logged").exists()
    rep["deflated_sharpe_all_trials"] = deflated(pc_real, ntr + (0 if logged else 8), gs["sd_sharpe_all_versions"])
    rep["deflated_sharpe_186"] = deflated(pc_real, N_ALL_RULES, gs["sd_sharpe_all_versions"])
    jdump(rep, OUT / "pick_report.json")
    # trade list
    out = tr.copy()
    out["date"] = [dt.date.fromordinal(int(x)).isoformat() for x in out.day]
    out["net_pts"] = npts; out["usd_1mnq"] = u
    out[["date", "side", "qty", "entry", "exit", "net_pts", "usd_1mnq"]].to_csv(OUT / "pick_trades.csv", index=False,
                                                                                float_format="%.2f")
    small = {k: rep[k] for k in ("pick", "dollars_1mnq", "sizing_variants", "filter_checks", "plain_rule_by_vol_third",
                                 "buy_hold_1mnq", "pick_on_days_54_long_vs_flat", "ttest_pts",
                                 "deflated_sharpe_all_trials")}
    small["real"] = rep["costs"]["real"]
    print(json.dumps(small, indent=1, default=str)[:9000])


# ------------------------------------------------------------------ slot shuffle (c)
def shuffle(n, seed):
    B, used = load_B()
    F0, warm = table(B, used)
    days = F0.day.to_numpy()
    gapn = np.r_[np.diff(B["fday"]) > 5, False]
    rng = np.random.default_rng(seed)
    mat = np.zeros((n, len(VERSIONS)))
    mat_p1 = np.zeros((n, len(VERSIONS)))
    p1 = days < BOUNDS[0][2]
    for i in range(n):
        c2 = K.shuffle_closes(B["c"], B["fday"], B["slot"], gapn, rng)
        B2 = {"fday": B["fday"], "slot": B["slot"], "c": c2}
        D, cd = K.daily_closes(B2)
        F = K.table_from_bars(B2, used, D, cd, warm)
        assert len(F) == len(F0)
        for j, v in enumerate(VERSIONS):
            pc = K.daily_pct(vtrades(F, v), F.day.to_numpy(), pts=K.MNQ_PTS)
            mat[i, j] = lc.sharpe(pc)
            mat_p1[i, j] = lc.sharpe(pc[p1])
    np.savez(SCR / f"shuffle_{seed}.npz", all=mat, p1=mat_p1)
    print("done", n, seed)


def luck():
    fs = sorted(SCR.glob("shuffle_*.npz"))
    mat = np.vstack([np.load(f)["all"] for f in fs]); mp1 = np.vstack([np.load(f)["p1"] for f in fs])
    df = pd.read_csv(OUT / "versions.csv")
    real = df.sh_all_real.to_numpy(); real1 = df.sh_p1_real.to_numpy()
    s, fam = lc.familywise_p(real, mat)
    s1, fam1 = lc.familywise_p(real1, mp1)
    pick = int(np.flatnonzero(df.pick.to_numpy())[0])
    out = {"n_shuffles": int(mat.shape[0]), "files": [f.name for f in fs],
           "statistic": "whole-span (Dec 2012 - Dec 2025) daily Sharpe at real MNQ cost; also p1 only",
           "versions": list(df.version),
           "real_all": list(real), "single_p_all": list(s), "familywise_p_all": list(fam),
           "real_p1": list(real1), "single_p_p1": list(s1), "familywise_p_p1": list(fam1),
           "null_median_all": list(np.median(mat, axis=0)), "null_p95_all": list(np.percentile(mat, 95, axis=0)),
           "pick": df.version[pick], "pick_single_p_all": float(s[pick]), "pick_familywise_p_all": float(fam[pick]),
           "pick_single_p_p1": float(s1[pick]), "pick_familywise_p_p1": float(fam1[pick])}
    jdump(out, OUT / "slot_shuffle.json")
    print(json.dumps({k: out[k] for k in ("n_shuffles", "pick", "pick_single_p_all", "pick_familywise_p_all",
                                          "pick_single_p_p1", "pick_familywise_p_p1")}, indent=1))
    print(pd.DataFrame({"v": df.version, "real": real, "p": s, "fam": fam, "med": out["null_median_all"]}))


# ------------------------------------------------------------------ random walk (d)
def rw(n_seeds=12, n_days=1400):
    rows = []
    for seed in range(n_seeds):
        m = lc.random_walk_bars(n_days, seed=100 + seed, start="2013-01-02", session="24h")
        for drift in (0.0, 0.15):
            mm = m
            if drift:
                t = (m.ts_event - m.ts_event.iloc[0]).dt.total_seconds().to_numpy() / (365.25 * 86400)
                f = np.exp(drift * t)
                mm = m.copy()
                for col in ("open", "high", "low", "close"):
                    mm[col] = m[col].to_numpy() * f
            F = K.build(mm)
            for v in VERSIONS:
                tr = vtrades(F, v)
                rows.append({"seed": seed, "drift": drift, "version": vname(v), "trades": len(tr),
                             "sharpe_gross": lc.sharpe(K.daily_pct(tr, F.day.to_numpy(), pts=0.0)),
                             "sharpe_real": lc.sharpe(K.daily_pct(tr, F.day.to_numpy(), pts=K.MNQ_PTS))})
    P = pd.DataFrame(rows)
    g = P.groupby(["drift", "version"]).agg(mean_gross=("sharpe_gross", "mean"), se=("sharpe_gross", "sem"),
                                            mean_real=("sharpe_real", "mean"), trades=("trades", "mean"))
    out = {"n_seeds": n_seeds, "n_days": n_days, "session": "24h, lab_checks.random_walk_bars, driftless and +15%/yr",
           "by_version": {f"{d}|{v}": r for (d, v), r in g.round(4).to_dict("index").items()},
           "mean_gross_no_drift": float(P[P.drift == 0].sharpe_gross.mean()),
           "se_no_drift": float(P[P.drift == 0].groupby("seed").sharpe_gross.mean().sem()),
           "mean_gross_drift": float(P[P.drift > 0].sharpe_gross.mean())}
    jdump(out, OUT / "random_walk.json")
    print(g)
    print({k: out[k] for k in ("mean_gross_no_drift", "se_no_drift", "mean_gross_drift")})


# ------------------------------------------------------------------ trials log (ONE append)
def log():
    flag = SCR / ".trials_logged"
    if flag.exists():
        print("already logged"); return
    import csv
    with open(TRIALS, "a", newline="") as f:
        w = csv.writer(f)
        for v in VERSIONS:
            w.writerow(["mom4c", "M15_close_momentum_stress_gated", vname(v),
                        "NQ 5m 2012-12..2025-12 (p1 pick; p2/p3 shown)", dt.date.today().isoformat()])
    flag.write_text("logged 8 rows\n")
    print("logged 8")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    else:
        {"prep": prep, "grid": grid, "report": report, "luck": luck, "rw": rw, "log": log}[cmd]()
