"""R4-E runner: every declared version of ideas 1-7 on each instrument, baselines, picks, luck tests, reports.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round4/etf/r4e_run.py grid
    ... r4e_run.py luck [n_sims]
    ... r4e_run.py report
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(LAB / "scripts")); sys.path.insert(0, str(LAB))
import r4e_core as rc  # noqa: E402
import r4e_data as rd  # noqa: E402
import r4e_ideas as ri  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round4" / "etf"
WORK = rd.CACHE
ETF_COST, ETF_STRESS = 0.0002, 0.0005           # per side
MNQ_PTS, MNQ_USD, MNQ_STRESS = 1.12, 2.0, 0.0001   # round trip points, $ per point, per side (0.02% a round trip)
IDEAS = {1: ("connors_rsi2", ["QQQ", "MNQ"]), 2: ("turn_of_month", ["SPY", "MNQ"]),
         3: ("rubber_band", ["SPY", "MNQ"]), 4: ("mfi2", ["QQQ", "MNQ"]), 5: ("iwm_june", ["IWM"]),
         6: ("faber_spy_gld_tlt", ["SPY+GLD+TLT"]), 7: ("xlp_weekly_rsi2", ["XLP"])}
WINDOWS = [("full", None, None), ("train", None, "2022-12-31"), ("test", "2023-01-01", "2026-11-06"),
           ("p1", "2012-12-01", "2021-09-30"), ("p2", "2021-10-01", "2024-07-31"), ("p3", "2024-08-01", "2026-11-06")]


# ------------------------------------------------------------------ data
_CACHE = {}


def inst_df(name):
    if name not in _CACHE:
        if name == "MNQ":
            _CACHE[name] = rd.mnq_daily()
        elif name == "SPY+GLD+TLT":
            ds = [rd.yahoo(s) for s in ("SPY", "GLD", "TLT")]
            m = ds[0][["date", "c"]].rename(columns={"c": "SPY"})
            for s, d in zip(("GLD", "TLT"), ds[1:]):
                m = m.merge(d[["date", "c"]].rename(columns={"c": s}), on="date", how="inner")
            _CACHE[name] = m.reset_index(drop=True)
        else:
            _CACHE[name] = rd.yahoo(name)
    return _CACHE[name]


def tradable(df):
    return ~df["warm"].to_numpy(bool) if "warm" in df else np.ones(len(df), bool)


def window_masks(dates, trad):
    d = pd.to_datetime(pd.Series(dates)).to_numpy()
    out = {}
    for nm, a, b in WINDOWS:
        m = trad.copy()
        if a:
            m &= d >= np.datetime64(a)
        if b:
            m &= d <= np.datetime64(b)
        out[nm] = m
    return out


def qqq_ext_for_mnq(p, mdf):
    """QQQ's MFI(2) entry / exit flags placed on the MNQ calendar by date."""
    q = inst_df("QQQ")
    e, x, *_ = ri.signals(4, q, p)
    s = pd.DataFrame({"date": q.date, "e": e, "x": x}).set_index("date")
    al = s.reindex(pd.to_datetime(mdf.date))
    return al.e.fillna(False).to_numpy(bool), al.x.fillna(False).to_numpy(bool)


# ------------------------------------------------------------------ one run -> daily returns
def daily_series(inst, b, t, stress=False):
    """Daily % (and points for MNQ) at main or stress cost."""
    if inst == "MNQ":
        pc = np.r_[b.c[0], b.c[:-1]]
        if stress:
            return rc.daily_returns(b, t, MNQ_STRESS), None
        pts = rc.daily_points(b, t, MNQ_PTS)
        return pts / pc, pts
    return rc.daily_returns(b, t, ETF_STRESS if stress else ETF_COST), None


def run_one(idea, inst, p, touch=False, df=None):
    df = inst_df(inst) if df is None else df
    if idea == 6:
        cl = df[["SPY", "GLD", "TLT"]].to_numpy(float)
        r, t = ri.faber(cl, df.date, p["fast"], p["slow"], ETF_COST)
        rs, _ = ri.faber(cl, df.date, p["fast"], p["slow"], ETF_STRESS)
        t["ret"] = t.px_out / t.px_in - 1 - 2 * ETF_COST
        return df, t, r, rs, None
    ext = qqq_ext_for_mnq(p, df) if (idea == 4 and inst == "MNQ") else None
    b, t = ri.run(idea, df, p, touch=touch, ext=ext, tradable=tradable(df))
    r, pts = daily_series(inst, b, t)
    rs, _ = daily_series(inst, b, t, stress=True)
    cost = 0.0 if inst == "MNQ" else ETF_COST
    t = t.copy()
    t["ret"] = (t.px_out - t.px_in - (MNQ_PTS if inst == "MNQ" else 0)) / t.px_in - 2 * cost
    if inst == "MNQ":
        t["usd"] = (t.px_out - t.px_in - MNQ_PTS) * MNQ_USD
    return df, t, r, rs, pts


def baselines(inst):
    """{'buy_hold': (t, r, rs, pts), 'macd': ...} on the instrument's tradable days."""
    df = inst_df(inst)
    out = {}
    if inst == "SPY+GLD+TLT":
        cl = df[["SPY", "GLD", "TLT"]].to_numpy(float)
        out["buy_hold"] = (None, ri.equal_hold(cl, df.date, ETF_COST), ri.equal_hold(cl, df.date, ETF_STRESS), None)
        rr, rs = np.zeros(len(df)), np.zeros(len(df))
        for j in range(3):
            b = rc.Bars(cl[:, j], cl[:, j], cl[:, j], cl[:, j])
            on = rc.macd_long(cl[:, j])
            t = rc.simulate(b, on, ~on)
            rr += rc.daily_returns(b, t, ETF_COST) / 3; rs += rc.daily_returns(b, t, ETF_STRESS) / 3
        out["macd"] = (None, rr, rs, None)
        return out
    b = ri.df_bars(df); trad = tradable(df)
    first = np.flatnonzero(trad)[0]
    e = np.zeros(len(df), bool); e[first] = True
    t = rc.simulate(b, e, np.zeros(len(df), bool))
    r, pts = daily_series(inst, b, t); rs, _ = daily_series(inst, b, t, True)
    out["buy_hold"] = (t, r, rs, pts)
    on = rc.macd_long(df.c.to_numpy(float)) & trad
    t = rc.simulate(b, on, ~on)
    r, pts = daily_series(inst, b, t); rs, _ = daily_series(inst, b, t, True)
    out["macd"] = (t, r, rs, pts)
    return out


# ------------------------------------------------------------------ stats
def usd_stats(dates, pts, t, mask):
    """1-contract MNQ dollars inside the window."""
    d = pd.to_datetime(pd.Series(dates))[mask]
    usd = pts[mask] * MNQ_USD
    yrs = max((d.iloc[-1] - d.iloc[0]).days / 365.25, 1e-9)
    mo = pd.Series(usd).groupby((d.dt.year * 100 + d.dt.month).to_numpy()).sum()
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0
    tt = t[mask[t.i_in.to_numpy()]] if t is not None and len(t) else None
    tu = tt.usd.to_numpy() if tt is not None and "usd" in tt else np.zeros(0)
    srt = np.sort(tu); ntop = math.ceil(0.01 * len(tu))
    streak = cur = 0
    for v in tu:
        cur = cur + 1 if v < 0 else 0; streak = max(streak, cur)
    return {"usd_per_year": float(usd.sum() / yrs), "usd_total": float(usd.sum()), "usd_worst_month": float(mo.min()),
            "usd_worst_drop": dd, "usd_losing_streak": int(streak),
            "usd_without_top1pct": float(srt[:len(srt) - ntop].sum()) if len(srt) else 0.0}


def window_stats(inst, df, t, r, rs, pts, masks):
    rows = {}
    for nm, m in masks.items():
        if m.sum() < 20:
            continue
        dts = df.date.to_numpy()[m]
        s = rc.metrics(dts, r[m])
        s["sharpe_stress"] = rc.sharpe(rs[m]); s["total_stress"] = float(np.prod(1 + rs[m]) - 1)
        if t is not None and len(t):
            tm = m[t.i_in.to_numpy()]
            tr = t.ret.to_numpy()[tm]
            s.update(trades=int(tm.sum()), win=float((tr > 0).mean()) if len(tr) else np.nan,
                     avg_trade=float(tr.mean()) if len(tr) else np.nan)
            if "asset" not in t:
                s["in_market"] = rc.exposure(len(df), t, m)
        if pts is not None:
            s.update(usd_stats(df.date.to_numpy(), pts, t, m))
        rows[nm] = s
    return rows


# ------------------------------------------------------------------ grid
def cmd_grid():
    allrows, trials = [], []
    for idea, (slug, insts) in IDEAS.items():
        vs = ri.versions(idea)
        for inst in insts:
            df = inst_df(inst)
            masks = window_masks(df.date, tradable(df))
            for nm, ix, p in vs:
                _, t, r, rs, pts = run_one(idea, inst, p)
                for w, s in window_stats(inst, df, t, r, rs, pts, masks).items():
                    allrows.append({"idea": idea, "slug": slug, "inst": inst, "version": nm, "ix": json.dumps(ix),
                                    "main": p["main"], "window": w, **s})
                d0 = pd.to_datetime(df.date[tradable(df)]).iloc[0].date()
                trials.append((slug, f"{inst} {nm}", f"{inst} daily {d0}..2026-11-06 (train<=2022, test 2023+)"))
            for bn, (t, r, rs, pts) in baselines(inst).items():
                if t is not None:
                    t = t.copy(); t["ret"] = t.px_out / t.px_in - 1
                    if inst == "MNQ":
                        t["usd"] = (t.px_out - t.px_in - MNQ_PTS) * MNQ_USD
                for w, s in window_stats(inst, df, t, r, rs, pts, masks).items():
                    allrows.append({"idea": idea, "slug": slug, "inst": inst, "version": bn, "ix": "", "main": False,
                                    "window": w, **s})
            print(idea, inst, "done", flush=True)
    # idea 1 members (SURVIVORSHIP-BIASED check, never the result)
    panel, mdates = members_panel()
    trad = np.ones(len(mdates), bool)
    masks = window_masks(mdates, trad)
    for thr in (5, 10, 15):
        r, t = ri.members_portfolio(panel, thr, ETF_COST)
        rs, _ = ri.members_portfolio(panel, thr, ETF_STRESS)
        t["ret"] = t.px_out / t.px_in - 1 - 2 * ETF_COST
        for w, s in window_stats("members", pd.DataFrame({"date": mdates}), t, r, rs, None, masks).items():
            allrows.append({"idea": 1, "slug": "connors_rsi2", "inst": "NDX members (BIASED)",
                            "version": f"x={thr} stop=0 tgt=0 max4", "ix": "", "main": thr == 10, "window": w, **s})
        trials.append(("connors_rsi2", f"NDX-members-biased x={thr} max4",
                       "Yahoo current NDX members 1999..2026-11-06 (survivorship-biased)"))
    out = pd.DataFrame(allrows)
    out.to_csv(OUT / "all_versions.csv", index=False)
    pd.DataFrame(trials, columns=["idea", "version", "window"]).to_csv(WORK / "trials_pending.csv", index=False)
    print(len(out), "rows;", len(trials), "trials")


def members_panel():
    q = inst_df("QQQ")
    dates = pd.to_datetime(q.date)
    names = [s.strip() for s in (OUT / "ndx_members_2026-11-06.txt").read_text().split() if s.strip()]
    o, c = [], []
    for s in names:
        f = rd.MEMBERS / f"{s}.csv"
        if not f.exists():
            continue
        d = rd.yahoo(s, folder=rd.MEMBERS).set_index("date").reindex(dates)
        o.append(d.o.to_numpy()); c.append(d.c.to_numpy())
    return {"o": np.array(o).T, "c": np.array(c).T}, q.date.to_numpy()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "grid"
    if cmd == "grid":
        cmd_grid()
