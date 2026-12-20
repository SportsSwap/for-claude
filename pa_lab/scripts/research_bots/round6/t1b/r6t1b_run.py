"""R6-T1b runner: gate (Yahoo 1993-2012), screen (lab window to 31 Dec 2025, p1 pick), reports, luck tests.

    python -I scripts/research_bots/round6/t1b/r6t1b_run.py gate
    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1b/r6t1b_run.py screen [IDEA ...]
    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1b/r6t1b_run.py report [IDEA ...]
    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1b/r6t1b_run.py shuffle SEED0 N
    LAB_UNLOCK=final_test python -I scripts/research_bots/round6/t1b/r6t1b_run.py placebo
    python -I scripts/research_bots/round6/t1b/r6t1b_run.py luck        # combine luck files into LUCK.md
    python -I scripts/research_bots/round6/t1b/r6t1b_run.py rw          # random-walk family run
"""
import csv
import datetime as dt
import io
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(LAB / "scripts"))
import r6t1b_core as rc  # noqa: E402
import r6t1b_ideas as ri  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round6" / "t1b"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r6t1b")
BOT = "R6-T1b"
PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01")]
END = pd.Timestamp("2026-01-01")
P2 = pd.Timestamp("2021-10-01")
COSTS = {"real": None, "0.005%": {"pct_cost": 0.00005}, "0.02%": {"pct_cost": 0.0002}}
WIN_LAB = "Dukascopy minutes NQ+ES 16:00 bars 2012-12..2025-12-31 (p1 pick; p2/p3 shown); Yahoo side data"
WIN_GATE = "gate Yahoo ^NDX+^GSPC daily 1993-01-04..2012-11-30 (side data from its start), 0.02%"


# ------------------------------------------------------------------ small helpers
def period_masks(dates, lab):
    dates = pd.DatetimeIndex(dates)
    lab = np.asarray(lab, bool)
    out = {nm: lab & np.asarray((dates >= a) & (dates < b)) for nm, a, b in PERIODS}
    out["all"] = lab & np.asarray((dates >= PERIODS[0][1]) & (dates < END))
    return out


def log_trials(rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())


def md(df, digits=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if not np.isfinite(x) else (f"{x:,.0f}" if abs(x) >= 1000 else f"{x:.{digits}f}")
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[c].iloc[i]) for c in cols) + " |" for i in range(len(df))])


def daily_from_raw(r, n, pts=0.0, pct=0.0):
    out = np.zeros(n)
    if len(r[0]):
        net = (r[2] * (r[4] - r[3]) - pct * r[2] * r[3] - pts * r[2]) / r[3] * 100.0
        np.add.at(out, r[1], net)
    return out


def cost_kw(M, name):
    return {"pts_cost": M["pts"]} if name == "real" else COSTS[name]


# ------------------------------------------------------------------ market wrapper
def prepare(M):
    """Add features and period masks to a market dict (lab or gate)."""
    M["F"] = ri.features(M["d"], M["A"])
    M["pm"] = period_masks(M["d"].date, M["lab"]) if M.get("path") is not None else None
    return M


def trades(M, p, built=None, daily_bars=False):
    path = None if daily_bars else M.get("path")
    ix = None if path is None else (M["ix_at"], M["ix_px"])
    b = built if built is not None else ri.build(M["F"], p)
    if daily_bars and b["intraday"]:            # no minutes: noise exits run as their ma5 twins
        b = dict(b, exitc=ri.exit_cond(M["F"], "ma5"), intraday=False)
    tr = ri.run(M["F"], p, path=path, ix=ix, mask=M["lab"], built=b)
    if len(tr):
        tr["date_in"] = M["d"].date.to_numpy()[tr.i_in.to_numpy()]
        tr["date_out"] = M["d"].date.to_numpy()[tr.i_out.to_numpy()]
    return tr


def pstats(tr, M, cost="real"):
    n = len(M["d"])
    net = rc.net_pct(tr, **cost_kw(M, cost)) if len(tr) else np.zeros(0)
    daily = rc.book(tr.i_out, net, n) if len(tr) else np.zeros(n)
    ent = tr.i_in.to_numpy(np.int64) if len(tr) else np.zeros(0, np.int64)
    row = {}
    for nm, msk in M["pm"].items():
        tm = msk[ent] if len(ent) else np.zeros(0, bool)
        row[f"{nm}_n"] = int(tm.sum()); row[f"{nm}_sum"] = float(net[tm].sum()); row[f"{nm}_sh"] = lc.sharpe(daily[msk])
    return row, daily


def run_market(M, vs, keep=False):
    rows, keepd = [], {}
    for p in vs:
        tr = trades(M, p)
        r, _ = pstats(tr, M, "real")
        lo, _ = pstats(tr, M, "0.005%")
        hi, _ = pstats(tr, M, "0.02%")
        hold = (tr.i_out - tr.i_in).to_numpy() if len(tr) else np.zeros(0)
        rows.append({"version": ri.vname(p), **r, "lo_all_sh": lo["all_sh"], "lo_all_sum": lo["all_sum"],
                     "hi_all_sh": hi["all_sh"], "hi_all_sum": hi["all_sum"], "hi_p2_sum": hi["p2_sum"],
                     "hi_p3_sum": hi["p3_sum"], "hold_mean": float(hold.mean()) if len(hold) else np.nan})
        if keep:
            keepd[ri.vname(p)] = tr
    return pd.DataFrame(rows), keepd


def pick(idea, res):
    vs = ri.versions(idea)
    ordered, cat = ri.ORDER[idea]
    g = pd.DataFrame(vs)
    own = res["NQ_p1_sh"].to_numpy(float).copy()
    own[res["NQ_p1_n"].to_numpy() < 30] = np.nan
    g["own"] = own
    rob = rc.robust_score(g, "own", ordered=ordered, categorical=cat)
    ctrl = np.array([bool(p.get("ctrl", 0)) for p in vs])
    rob[ctrl] = np.nan
    res = res.copy(); res["robust"] = rob
    best = int(np.nanargmax(rob)) if np.isfinite(rob).any() else None
    return res, best


# ------------------------------------------------------------------ gate
IWM_START = pd.Timestamp("2000-05-26")


def gate_trades(M, p):
    if p["idea"] == "vote3":                      # declared: the vote's gate starts when IWM exists
        b = ri.build(M["F"], p)
        b = dict(b, entry=b["entry"] & np.asarray(pd.DatetimeIndex(M["d"].date) >= IWM_START))
        return trades(M, p, built=b, daily_bars=True)
    return trades(M, p, daily_bars=True)


def gate_etf_info():
    """Addendum 2026-12-20: noise-band washout on QQQ / SPY bars (real opens), information only."""
    import r6t1b_data as rd
    rows = []
    for mk in ("NQ", "ES"):
        M = prepare(rd.gate_market(mk, bars="etf"))
        n = len(M["d"])
        for p in [q for q in ri.versions("noise_wash") if q["kind"] != "noise"]:
            tr = trades(M, p, daily_bars=True)
            net = rc.net_pct(tr, **COSTS["0.02%"]) if len(tr) else np.zeros(0)
            daily = rc.book(tr.i_out, net, n) if len(tr) else np.zeros(n)
            rows.append({"market": rd.MARKET[mk]["etf"], "version": ri.vname(p), "trades": len(tr),
                         "sum_0.02%": float(net.sum()), "sh_0.02%": lc.sharpe(daily[M["lab"]])})
    return pd.DataFrame(rows)


def gate():
    import r6t1b_data as rd
    G = {mk: prepare(rd.gate_market(mk)) for mk in ("NQ", "ES")}
    rows_all, verdicts, logs = [], [], []
    for idea in ri.IDEAS:
        vs = [p for p in ri.versions(idea) if p.get("kind") != "noise"]
        part = []
        for mk, M in G.items():
            n = len(M["d"])
            for p in vs:
                tr = gate_trades(M, p)
                r = {"market": mk, "version": ri.vname(p)}
                for cn in ("0.02%", "0.005%"):
                    net = rc.net_pct(tr, **COSTS[cn]) if len(tr) else np.zeros(0)
                    daily = rc.book(tr.i_out, net, n) if len(tr) else np.zeros(n)
                    r[f"sum_{cn}"] = float(net.sum()); r[f"sh_{cn}"] = lc.sharpe(daily[M["lab"]])
                r["trades"] = len(tr); r["win"] = float((rc.net_pct(tr, **COSTS["0.02%"]) > 0).mean()) if len(tr) else np.nan
                r["first_trade"] = str(pd.Timestamp(tr.date_in.iloc[0]).date()) if len(tr) else ""
                part.append(r)
        df = pd.DataFrame(part); df.insert(0, "idea", idea)
        rows_all.append(df)
        mn = ri.vname(ri.main(idea))
        nq, es = df[df.market == "NQ"], df[df.market == "ES"]
        m_nq = nq[nq.version == mn].iloc[0]; m_es = es[es.version == mn].iloc[0]
        npos = int((nq["sum_0.02%"] > 0).sum())
        why = []
        if m_nq["sum_0.02%"] <= 0:
            why.append("main version loses on ^NDX")
        if m_es["sum_0.02%"] <= 0:
            why.append("main version loses on ^GSPC")
        if 2 * npos < len(nq):
            why.append(f"only {npos} of {len(nq)} versions positive on ^NDX")
        verdicts.append({"idea": idea, "verdict": "SURVIVES" if not why else "DIES (" + "; ".join(why) + ")",
                         "main": mn, "NQ_main_sum%": m_nq["sum_0.02%"], "NQ_main_sh": m_nq["sh_0.02%"],
                         "NQ_main_trades": m_nq.trades, "ES_main_sum%": m_es["sum_0.02%"], "ES_main_sh": m_es["sh_0.02%"],
                         "NQ_pos": f"{npos}/{len(nq)}", "ES_pos": f"{int((es['sum_0.02%'] > 0).sum())}/{len(es)}",
                         "first_trade_NQ": m_nq.first_trade})
        logs += [(idea, ri.vname(p), WIN_GATE) for p in vs]
        (OUT / idea).mkdir(parents=True, exist_ok=True)
        df.to_csv(OUT / idea / "gate.csv", index=False)
    V = pd.DataFrame(verdicts)
    V.to_csv(OUT / "gate_verdicts.csv", index=False)
    txt = ("# R6-T1b gate: Yahoo daily 1993-01-04 .. 2012-11-30 (old-years check)\n\n"
           f"Generated {dt.date.today()} by r6t1b_run.py gate. ^NDX (Nasdaq) and ^GSPC (S&P) daily bars, daily-bar fills, "
           "0.02% a round trip. Volume rules start when QQQ (1999-03) / SPY volume exists; idea 10 when IWM exists "
           "(2000-05). Noise-exit versions need minutes and are not run here. An idea dies if its MAIN version loses on "
           "either index, or fewer than half its versions make money on ^NDX.\n\n" + md(V) + "\n")
    E = gate_etf_info()
    mn = ri.vname(ri.main("noise_wash"))
    txt += ("\n## Addendum 2026-12-20: noise-band washout on ETF bars (information only)\n\nYahoo ^NDX opens equal the "
            "prior close on most days before 2003 (^GSPC before 2008), so on the index the 'cash-session move' is really "
            "close to close in those years. The same versions on QQQ (from 1999-03) and SPY (from 1993-01) bars, which have "
            "real opens, 0.02% a round trip: QQQ versions positive "
            f"{int((E[E.market == 'QQQ']['sum_0.02%'] > 0).sum())}/24, SPY {int((E[E.market == 'SPY']['sum_0.02%'] > 0).sum())}/24; "
            "main version:\n\n" + md(E[E.version == mn]) + "\n")
    E.to_csv(OUT / "noise_wash" / "gate_etf_info.csv", index=False)
    (OUT / "GATE.md").write_text(txt)
    log_trials(logs + [("noise_wash", "gate info on QQQ/SPY bars: " + ri.vname(p), "gate Yahoo QQQ/SPY 1993..2012-11-30")
                       for p in ri.versions("noise_wash") if p["kind"] != "noise"])
    print(txt)


# ------------------------------------------------------------------ screen
_LAB = None


def lab():
    global _LAB
    if _LAB is None:
        import r6t1b_data as rd
        L = rd.Lab()
        for M in L.M.values():
            prepare(M)
        _LAB = L
    return _LAB


def screen(ideas):
    L = lab()
    Mn, Me = L.M["NQ"], L.M["ES"]
    alive = pd.read_csv(OUT / "gate_verdicts.csv").set_index("idea")["verdict"].to_dict()
    summ = []
    for idea in ideas:
        if not str(alive.get(idea, "")).startswith("SURVIVES"):
            print(idea, "died at the gate - not run on the lab window", flush=True)
            continue
        vs = ri.versions(idea)
        t0 = time.time()
        rn, _ = run_market(Mn, vs); re_, _ = run_market(Me, vs)
        res = pd.concat([rn.add_prefix("NQ_").rename(columns={"NQ_version": "version"}),
                         re_.drop(columns="version").add_prefix("ES_")], axis=1)
        res, best = pick(idea, res)
        res.to_csv(OUT / idea / "versions.csv", index=False)
        pk = res.iloc[best]
        reg = [p for p in vs if not p.get("ctrl", 0)]
        regm = np.array([not p.get("ctrl", 0) for p in vs])
        s = {"idea": idea, "versions": len(vs), "pick": pk.version, "robust": pk.robust,
             "p1_sh": pk.NQ_p1_sh, "p2_sh": pk.NQ_p2_sh, "p3_sh": pk.NQ_p3_sh,
             "p1_n": pk.NQ_p1_n, "p2_n": pk.NQ_p2_n, "p3_n": pk.NQ_p3_n,
             "ES_p1_sh": pk.ES_p1_sh, "ES_p2_sh": pk.ES_p2_sh, "ES_p3_sh": pk.ES_p3_sh,
             "pos_p1": f"{int((res.NQ_p1_sh[regm] > 0).sum())}/{len(reg)}",
             "pos_p2": f"{int((res.NQ_p2_sh[regm] > 0).sum())}/{len(reg)}",
             "pos_p3": f"{int((res.NQ_p3_sh[regm] > 0).sum())}/{len(reg)}",
             "screen": "passes first screen" if pk.NQ_p1_sh >= 0.3 else "DEAD (pick p1 Sharpe < 0.3)"}
        summ.append(s)
        log_trials([(idea, ri.vname(p), WIN_LAB) for p in vs])
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()}, f"{time.time() - t0:.0f}s", flush=True)
    S = pd.DataFrame(summ)
    f = OUT / "screen.csv"
    if f.exists() and len(S):
        old = pd.read_csv(f)
        S = pd.concat([old[~old.idea.isin(S.idea)], S], ignore_index=True)
    S.to_csv(f, index=False)
    return S


# ------------------------------------------------------------------ reports
def parse(idea, vname):
    for p in ri.versions(idea) + [dict(ri.ROUND4_MFI)]:
        if ri.vname(p) == vname and p["idea"] == idea:
            return p
    raise KeyError(vname)


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(tr, M):
    usd = rc.net_points(tr, M["pts"]) * M["usd"] if len(tr) else np.zeros(0)
    ed = pd.to_datetime(tr.date_out) if len(tr) else pd.Series([], dtype="datetime64[ns]")
    yrs = pd.Series(usd).groupby(ed.dt.year.to_numpy()).sum() if len(tr) else pd.Series(dtype=float)
    mo = pd.Series(usd).groupby((ed.dt.year * 100 + ed.dt.month).to_numpy()).sum() if len(tr) else pd.Series(dtype=float)
    eq = np.cumsum(usd)
    ntop = math.ceil(0.01 * len(usd))
    span_years = (pd.Timestamp("2025-12-31") - pd.Timestamp("2012-12-01")).days / 365.25
    return {"trades": int(len(usd)), "total": float(usd.sum()), "per_year_avg": float(usd.sum() / span_years),
            "per_year": {int(k): float(v) for k, v in yrs.items()},
            "worst_month": float(mo.min()) if len(mo) else 0.0,
            "max_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(usd) else 0.0,
            "longest_losing_streak": _streak(usd), "worst_trade": float(usd.min()) if len(usd) else 0.0,
            "avg_trade": float(usd.mean()) if len(usd) else 0.0, "win": float((usd > 0).mean()) if len(usd) else np.nan,
            "without_top1pct": float(np.sort(usd)[:len(usd) - ntop].sum()) if len(usd) else 0.0}


def hold_stats(tr):
    h = (tr.i_out - tr.i_in).to_numpy() if len(tr) else np.zeros(0)
    return {"mean": float(h.mean()) if len(h) else np.nan, "median": float(np.median(h)) if len(h) else np.nan,
            "max": int(h.max()) if len(h) else 0}


def deflated_sharpe(pnl, n_tr, sd_ann):
    from scipy.stats import kurtosis, norm, skew
    pnl = np.asarray(pnl, float)
    sr = lc.sharpe(pnl) / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


def split(tr, M, flag, label_on, label_off):
    """Trades split by a day flag on the entry day: count, avg $ and $ total in p1 and in p2+p3 (1 contract)."""
    rows = []
    if not len(tr):
        return pd.DataFrame()
    usd = rc.net_points(tr, M["pts"]) * M["usd"]
    f = np.asarray(flag, bool)[tr.i_in.to_numpy()]
    late = (pd.to_datetime(tr.date_in) >= P2).to_numpy()
    for lab_, sel in ((label_on, f), (label_off, ~f)):
        for nm, pm in (("p1", ~late), ("p2+p3", late)):
            s = sel & pm
            rows.append({"group": lab_, "period": nm, "trades": int(s.sum()),
                         "avg $": float(usd[s].mean()) if s.any() else np.nan, "total $": float(usd[s].sum())})
    return pd.DataFrame(rows)


def filter_reports(idea, p, M):
    """Idea-specific 'what the filter removes / adds' tables on Nasdaq (1 MNQ, real cost)."""
    F = M["F"]
    out = []
    tr = trades(M, p)
    b2 = ri.baseline_entry(F, "B2")
    out.append(("Trades shared with plain IBS < 0.2 vs trades only this rule takes", split(tr, M, b2, "also IBS<0.2", "only this rule")))
    if idea == "vol_dip" and not p.get("ctrl", 0):
        twin = dict(p, r=0.0)
        t2 = trades(M, twin)
        out.append((f"The same dip without the volume condition, split by relative volume >= {p['r']} (kept) vs below (removed)",
                    split(t2, M, ~ri._lt(F["relvol"], p["r"]), "loud (kept)", "removed")))
        q = dict(p, ctrl=1, r=0.8)
        tq = trades(M, q)
        dq = dollars(tq, M)
        out.append(("Quiet-dip control (relative volume < 0.8, otherwise the same rule): whole span",
                    pd.DataFrame([{"trades": dq["trades"], "avg $": dq["avg_trade"], "$ a year": dq["per_year_avg"],
                                   "worst drop $": dq["max_drop"]}])))
        if p["gate"] == "F2":
            t3 = trades(M, dict(p, gate="off"))
            out.append(("Without the VIX-stretch gate, split by the gate (kept) vs not (removed)", split(t3, M, F["f2"], "kept", "removed")))
    if idea == "band_ibs":
        t2 = trades(M, dict(p, theta=1.0))
        out.append((f"Band-only twin (no IBS condition), split by IBS < {p['theta']} (kept) vs not (removed)",
                    split(t2, M, ri._lt(F["ibs"], p["theta"]), "kept", "removed")))
        if p["gate"] == "F2":
            t3 = trades(M, dict(p, gate="off"))
            out.append(("Without the VIX-stretch gate", split(t3, M, F["f2"], "kept", "removed")))
    if idea == "mfi_guard":
        if p["R"] != "R0":
            t2 = trades(M, dict(p, R="R0"))
            below = ri._lt(F["c"] - F["sma200"], 0)
            skip = below & (~ri._lt(F["vix_ratio"], 1.0) & np.isfinite(F["vix_ratio"]) if p["R"] == "R1"
                            else ri._gt(F["rv20"], F["rv_q80"]))
            out.append((f"Regime filter {p['R']}: trades it removes (skip days) vs keeps (twin without the filter)",
                        split(t2, M, ~skip, "kept", "removed")))
    if idea == "vix_fix" and p["ibsf"] != "off":
        t2 = trades(M, dict(p, ibsf="off"))
        out.append(("Without the IBS < 0.3 filter", split(t2, M, ri._lt(F["ibs"], 0.3), "kept", "removed")))
    if idea == "vote3":
        brd = ri._lt(F["ibs"], 0.25) & ri._lt(F["other_ibs"], 0.25) & ri._lt(F["iwm_ibs"], 0.25)
        out.append(("Breadth: all three indices closed near the low (v1, v2, v3) vs not", split(tr, M, brd, "all three", "not all three")))
        out.append(("VIX-stretch vote v6 on vs off", split(tr, M, F["f2"], "v6 on", "v6 off")))
    if idea == "noise_wash" and p["vix"] == "F2":
        t2 = trades(M, dict(p, vix="off"))
        out.append(("Without the VIX filter", split(t2, M, F["f2"], "kept", "removed")))
    if idea == "month_flow":
        out.append(("Inside the month-end window vs outside", split(tr, M, ri.window(F, p["win"]), "in window", "outside")))
    return out


def per_year_table(trn, tre, Mn, Me):
    dn, de = dollars(trn, Mn), dollars(tre, Me)
    _, dly = pstats(trn, Mn, "real")
    d = pd.DatetimeIndex(Mn["d"].date)
    rows = []
    for y in range(2012, 2026):
        msk = Mn["pm"]["all"] & np.asarray(d.year == y)
        rows.append({"year": y, "MNQ $": dn["per_year"].get(y, 0.0), "MES $": de["per_year"].get(y, 0.0),
                     "Nasdaq Sharpe": lc.sharpe(dly[msk]) if msk.sum() > 20 else np.nan,
                     "trades": int((pd.to_datetime(trn.date_out).dt.year == y).sum()) if len(trn) else 0})
    return pd.DataFrame(rows)


def compare_rows(Mn, Me, items):
    rows = []
    for name, getter in items:
        trn, tre = getter(Mn), getter(Me)
        r, _ = pstats(trn, Mn, "real"); dn = dollars(trn, Mn); de = dollars(tre, Me)
        rs, _ = pstats(tre, Me, "real")
        rows.append({"rule": name, "Sharpe p1": r["p1_sh"], "Sharpe p2": r["p2_sh"], "Sharpe p3": r["p3_sh"],
                     "Sharpe all": r["all_sh"], "MNQ $/yr": dn["per_year_avg"], "worst month $": dn["worst_month"],
                     "worst drop $": dn["max_drop"], "worst trade $": dn["worst_trade"], "trades": dn["trades"],
                     "MES $/yr": de["per_year_avg"], "MES Sharpe all": rs["all_sh"]})
    return pd.DataFrame(rows)


def n_trials_total():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def report(ideas):
    L = lab()
    Mn, Me = L.M["NQ"], L.M["ES"]
    S = pd.read_csv(OUT / "screen.csv").set_index("idea")
    fam = []
    for idea in ri.IDEAS:
        f = OUT / idea / "versions.csv"
        if f.exists():
            fam.append(pd.read_csv(f).NQ_all_sh.to_numpy())
    sd_ann = float(np.nanstd(np.concatenate(fam))) if fam else 0.5
    ntr = n_trials_total()
    luck = json.loads((OUT / "luck.json").read_text()) if (OUT / "luck.json").exists() else {}
    for idea in ideas:
        if idea not in S.index:
            continue
        s = S.loc[idea]
        p = parse(idea, s.pick)
        trn, tre = trades(Mn, p), trades(Me, p)
        rows = []
        for cn in COSTS:
            r, _ = pstats(trn, Mn, cn); r2, _ = pstats(tre, Me, cn)
            rows.append({"cost": cn, "market": "Nasdaq (MNQ)", **{k: r[k] for k in r}})
            rows.append({"cost": cn, "market": "S&P (MES)", **{k: r2[k] for k in r2}})
        per = pd.DataFrame(rows)
        dn, de = dollars(trn, Mn), dollars(tre, Me)
        hs = hold_stats(trn)
        R = (rc.net_points(trn, Mn["pts"]) / trn.atr.to_numpy()) if len(trn) else np.zeros(0)
        tt_all = lc.ttest_R(R, n_tests=ntr); tt_fam = lc.ttest_R(R, n_tests=624)
        mc = lc.trade_order_mc(R, n=10000, seed=1)
        rn, dly = pstats(trn, Mn, "real")
        dsr, sr0 = deflated_sharpe(dly[Mn["pm"]["all"]], ntr, sd_ann)
        c = Mn["d"].close.to_numpy(float)
        bh = np.r_[0.0, np.diff(c) / c[:-1] * 100]
        bh_sh = lc.sharpe(bh[Mn["pm"]["all"]])
        hi, _ = pstats(trn, Mn, "0.02%")
        lk = luck.get(idea, {})
        checks = {"Sharpe >= 0.5 in p2 and p3 (real cost)": bool(rn["p2_sh"] >= 0.5 and rn["p3_sh"] >= 0.5),
                  "profitable in p2 and p3 (real cost)": bool(rn["p2_sum"] > 0 and rn["p3_sum"] > 0),
                  "profitable at 0.02% (whole span)": bool(hi["all_sum"] > 0),
                  "luck test: family-wise day-shuffle p <= 0.05": (bool(lk["shuffle_fw_p"] <= 0.05) if "shuffle_fw_p" in lk else None)}
        extra = {">= 30 trades in each period": bool(min(rn["p1_n"], rn["p2_n"], rn["p3_n"]) >= 30),
                 f"Bonferroni t-test p <= 0.05 (x{ntr:,} trials)": bool(tt_all["p_bonf"] <= 0.05),
                 "Bonferroni t-test p <= 0.05 (x624, this family)": bool(tt_fam["p_bonf"] <= 0.05),
                 "deflated Sharpe probability >= 0.95": bool(dsr >= 0.95),
                 "day-shift placebo family-wise p <= 0.05": (bool(lk["placebo_fw_p"] <= 0.05) if "placebo_fw_p" in lk else None),
                 "beats holding the Nasdaq (whole-span Sharpe)": bool(rn["all_sh"] > bh_sh),
                 "works on the S&P too (MES p2 and p3 profitable)": bool(per[(per.cost == "real") & (per.market == "S&P (MES)")].iloc[0][["p2_sum", "p3_sum"]].min() > 0)}
        cmp_items = [("THIS PICK", lambda M: trades(M, p)),
                     ("B1 round-3 Dip buy + VIX stretch", lambda M: trades(M, None, built=ri.baseline_build(M["F"], "B1"))),
                     ("B2 plain IBS < 0.2", lambda M: trades(M, None, built=ri.baseline_build(M["F"], "B2")))]
        if idea == "mfi_guard":
            cmp_items.append(("round-4 MFI rule (x10, no filter, cap 10)", lambda M: trades(M, dict(ri.ROUND4_MFI))))
        cmp = compare_rows(Mn, Me, cmp_items)
        extra["beats B1 (VIX stretch) on whole-span Sharpe"] = bool(cmp.iloc[0]["Sharpe all"] > cmp.iloc[1]["Sharpe all"])
        extra["beats B2 (plain IBS) on whole-span Sharpe"] = bool(cmp.iloc[0]["Sharpe all"] > cmp.iloc[2]["Sharpe all"])
        mfi_bar = None
        if idea == "mfi_guard":
            r4 = dollars(trades(Mn, dict(ri.ROUND4_MFI)), Mn)
            mfi_bar = {"worst trade cut": 1 - dn["worst_trade"] / r4["worst_trade"],
                       "worst month cut": 1 - dn["worst_month"] / r4["worst_month"],
                       "worst drop cut": 1 - dn["max_drop"] / r4["max_drop"],
                       "avg trade change": dn["avg_trade"] / r4["avg_trade"] - 1,
                       "round4": {k: r4[k] for k in ("worst_trade", "worst_month", "max_drop", "avg_trade", "per_year_avg")}}
            mfi_bar["passes"] = bool(mfi_bar["worst trade cut"] >= 0.3 and mfi_bar["worst month cut"] >= 0.3
                                     and mfi_bar["worst drop cut"] >= 0.3 and mfi_bar["avg trade change"] >= -0.2)
            checks["MFI extra bar: worst trade/month/drop cut >= 30%, avg trade <= 20% lower"] = mfi_bar["passes"]
        screen_ok = bool(s.p1_sh >= 0.3)
        main_ok = [v for k, v in checks.items() if not k.startswith("luck")]
        lk_ok = checks["luck test: family-wise day-shuffle p <= 0.05"]
        if not screen_ok:
            status = "DEAD - first screen (p1 Sharpe < 0.3)"
        elif all(main_ok) and lk_ok:
            status = "PASSED"
        elif all(main_ok):
            status = "PASSED all but luck test" if lk_ok is False else "PASSED (luck test pending)"
        else:
            failed = [k for k, v in checks.items() if v is False]
            status = "NEAR-MISS - failed " + "; ".join(failed)
        summ = {"idea": idea, "pick": s.pick, "p": p, "status": status, "checks": checks, "extra": extra,
                "periods_real": per[per.cost == "real"].to_dict("records"), "money_MNQ": dn, "money_MES": de,
                "hold_days": hs, "ttest_all": tt_all, "ttest_family": tt_fam, "mc": mc, "dsr": dsr, "dsr_sr0": sr0,
                "buyhold_sharpe_all": bh_sh, "luck": lk, "mfi_bar": mfi_bar, "n_trials": ntr}
        (OUT / idea / "pick_summary.json").write_text(json.dumps(summ, indent=1, default=float))
        trn.to_csv(OUT / idea / "pick_trades_MNQ.csv", index=False); tre.to_csv(OUT / idea / "pick_trades_MES.csv", index=False)
        write_results(idea, s, p, per, dn, de, hs, tt_all, tt_fam, mc, dsr, sr0, bh_sh, checks, extra, cmp,
                      per_year_table(trn, tre, Mn, Me), filter_reports(idea, p, Mn), status, mfi_bar, lk, ntr)
        print(idea, status, flush=True)
    log_trials([("band_ibs", "control: band-only twin of the pick (theta=1)", WIN_LAB)] if "band_ibs" in ideas else [])


def write_results(idea, s, p, per, dn, de, hs, tt_all, tt_fam, mc, dsr, sr0, bh_sh, checks, extra, cmp, yrs, filt,
                  status, mfi_bar, lk, ntr):
    yn = lambda v: "yes" if v is True else ("no" if v is False else "pending")   # noqa: E731
    L = [f"# Idea {ri.SHORT[idea]} - results (R6-T1b, data to 31 Dec 2025)", "",
         f"**Status: {status}.**", "",
         f"Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `{s.pick}`.",
         f"Hold time: average {hs['mean']:.1f} trading days, median {hs['median']:.0f}, longest {hs['max']} "
         "(entries and exits at the 16:00 New York close; stops rest overnight).", "",
         f"Versions with positive Nasdaq Sharpe at real cost: p1 {s.pos_p1}, p2 {s.pos_p2}, p3 {s.pos_p3} "
         "(control versions not counted).", "",
         "## Periods (pnl in % of price, Sharpe from daily pnl)", "",
         md(per.rename(columns=lambda x: x.replace("_sh", " Sharpe").replace("_sum", " sum %").replace("_n", " trades"))),
         "", "## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)", "",
         md(pd.DataFrame([{"market": "MNQ", **{k: v for k, v in dn.items() if k != "per_year"}},
                          {"market": "MES", **{k: v for k, v in de.items() if k != "per_year"}}])),
         "", "Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of "
         "trades. There are no profit-target limit orders, so the touch-only target variant does not apply.", "",
         "## Per year", "", md(yrs), "",
         "## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)", "", md(cmp), "",
         f"Holding the Nasdaq (close to close, same days): whole-span Sharpe {bh_sh:.2f}.", ""]
    if mfi_bar is not None:
        L += ["## The user's MFI worry: does it lose less when it loses? (vs the round-4 MFI rule, 1 MNQ)", "",
              f"Worst trade cut {mfi_bar['worst trade cut']:.0%}, worst month cut {mfi_bar['worst month cut']:.0%}, "
              f"worst drop cut {mfi_bar['worst drop cut']:.0%}; average trade {mfi_bar['avg trade change']:+.0%}. "
              f"Round-4 rule here: worst trade ${mfi_bar['round4']['worst_trade']:,.0f}, worst month "
              f"${mfi_bar['round4']['worst_month']:,.0f}, worst drop ${mfi_bar['round4']['max_drop']:,.0f}. "
              f"Bar (>= 30% cut on all three, average trade no more than 20% lower): {yn(mfi_bar['passes'])}.", ""]
    L += ["## What the filters remove / add (Nasdaq, 1 MNQ, real cost)", ""]
    for title, df in filt:
        L += [f"**{title}**", "", md(df) if len(df) else "(no trades)", ""]
    L += ["## Luck tests", "",
          f"- t-test on R per trade (net points / ATR14): n {tt_all['n']}, t {tt_all['t']:.2f}, p {tt_all['p']:.2g}; "
          f"Bonferroni x{ntr:,} (all lab trials) p {tt_all['p_bonf']:.3g}; x624 (this family) p {tt_fam['p_bonf']:.3g}.",
          f"- Trade-order Monte Carlo (10,000): real drop {mc['dd_real']:.1f} R; reshuffled median {mc['dd_median']:.1f}, "
          f"5-95% {mc['dd_p5']:.1f}-{mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f} R.",
          f"- Deflated Sharpe probability {dsr:.3f} (threshold Sharpe {sr0:.2f} for {ntr:,} trials).",
          f"- Day-shuffle market-structure null: " + (f"real p2+p3 Sharpe (daily-bar sim) {lk['real']:.2f}; single p "
                                                     f"{lk['shuffle_single_p']:.3f}; family-wise p over all 624 versions "
                                                     f"{lk['shuffle_fw_p']:.3f} ({lk['n_shuffles']} shuffles)." if "shuffle_fw_p" in lk else "pending."),
          f"- Day-shift placebo: " + (f"single p {lk['placebo_single_p']:.3f}; family-wise p {lk['placebo_fw_p']:.3f} "
                                      f"({lk['n_shifts']} shifts)." if "placebo_fw_p" in lk else "pending."),
          "- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; "
          "../RANDOM_WALK.md).", "",
          "## Verdict checks", ""]
    L += [f"- {k}: {yn(v)}" for k, v in checks.items()]
    L += ["", "Also reported (not part of the pass bar):"] + [f"- {k}: {yn(v)}" for k, v in extra.items()]
    (OUT / idea / "RESULTS.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------ luck: day-shuffle and day-shift placebo
def _ma5_twin(F, p):
    b = ri.build(F, p)
    if b["intraday"]:
        b = dict(b, exitc=ri.exit_cond(F, "ma5"), intraday=False)
    return b


def family_stats(M, F, entry_shift=0):
    """Nasdaq p2+p3 Sharpe at real cost, daily-bar simulator, every version of the family."""
    n = F["n"]; lab_ = M["lab"]
    msk = lab_ & np.asarray((pd.DatetimeIndex(M["d"].date) >= P2) & (pd.DatetimeIndex(M["d"].date) < END))
    L0 = int(np.flatnonzero(lab_)[0])
    a = np.nan_to_num(F["atr"], nan=0.0)
    seg = np.arange(n + 1, dtype=np.int64)
    out = []
    for p in ri.all_versions():
        b = _ma5_twin(F, p)
        e = b["entry"] & lab_
        u = b["units"]
        if entry_shift:
            e = e.copy(); u = u.copy()
            e[L0:] = np.roll(e[L0:], entry_shift); u[L0:] = np.roll(u[L0:], entry_shift)
        r = rc._sim(F["c"], F["l"], a, e, b["exitc"], b["H"], b["k"], b["fb"], u, np.full(n, -1, np.int64),
                    np.full(n, np.nan), F["o"], F["h"], F["l"], seg)
        out.append(lc.sharpe(daily_from_raw(r, n, pts=M["pts"])[msk]))
    return np.array(out)


def shuffled_nq(M, rng, other):
    """Nasdaq bars and side data with every day from 1 Oct 2021 taking a random p2+p3 day's moves (all series share
    the source date; implied vol stays on its real date)."""
    d = M["d"]; A = M["A"]
    dates = pd.DatetimeIndex(d.date)
    start = int(np.flatnonzero(M["lab"] & np.asarray(dates >= P2))[0])
    ok = np.arange(len(d)) >= start
    ok &= np.isfinite(A["etf_c"]) & np.isfinite(A["iwm_c"]) & np.isfinite(A["other_ibs"]) & np.isfinite(A["etf_v"])
    src = np.flatnonzero(ok)
    idx = np.arange(len(d))
    idx[start:] = src[rng.integers(0, len(src), len(d) - start)]
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    import r6t1b_shuffle as sh
    o2, h2, l2, c2 = sh.shuffle_days(o, h, l, c, start, idx)
    d2 = d.copy(); d2["open"], d2["high"], d2["low"], d2["close"] = o2, h2, l2, c2
    A2 = dict(A)
    A2["etf_c"], A2["etf_h"], A2["etf_l"] = sh.shuffle_closes(A["etf_c"], A["etf_h"], A["etf_l"], start, idx)
    A2["etf_v"] = A["etf_v"][idx]
    ib = rc.ibs(A["iwm_h"], A["iwm_l"], A["iwm_c"])[idx]
    A2["iwm_h"], A2["iwm_l"], A2["iwm_c"] = np.ones(len(d)), np.zeros(len(d)), ib
    A2["other_ibs"] = A["other_ibs"][idx]
    return d2, A2


def shuffle(seed0, n):
    L = lab(); M = L.M["NQ"]
    SCR.mkdir(parents=True, exist_ok=True)
    if not (SCR / "real_daily.npy").exists():
        np.save(SCR / "real_daily.npy", family_stats(M, M["F"]))
    sims = []
    t0 = time.time()
    for i in range(n):
        rng = np.random.default_rng(20261220 + seed0 + i)
        d2, A2 = shuffled_nq(M, rng, None)
        F2 = ri.features(d2, A2)
        sims.append(family_stats(M, F2))
        if (i + 1) % 10 == 0:
            np.save(SCR / f"shuf_{seed0}.npy", np.array(sims))
            print(f"seed0 {seed0}: {i + 1}/{n} {time.time() - t0:.0f}s", flush=True)
    np.save(SCR / f"shuf_{seed0}.npy", np.array(sims))


def placebo():
    L = lab(); M = L.M["NQ"]
    n_lab = int(M["lab"].sum())
    shifts = list(range(21, n_lab - 20, 5))
    real = family_stats(M, M["F"])
    sims = []
    t0 = time.time()
    for j, s in enumerate(shifts):
        sims.append(family_stats(M, M["F"], entry_shift=s))
        if (j + 1) % 50 == 0:
            print(f"placebo {j + 1}/{len(shifts)} {time.time() - t0:.0f}s", flush=True)
    SCR.mkdir(parents=True, exist_ok=True)
    np.save(SCR / "placebo_real.npy", real); np.save(SCR / "placebo_sims.npy", np.array(sims))


def luck():
    names = [(p["idea"], ri.vname(p)) for p in ri.all_versions()]
    S = pd.read_csv(OUT / "screen.csv")
    res = {}
    rows = []
    real = np.load(SCR / "real_daily.npy") if (SCR / "real_daily.npy").exists() else None
    files = sorted(SCR.glob("shuf_*.npy"))
    sims = np.concatenate([np.load(f) for f in files]) if files else None
    pr = np.load(SCR / "placebo_real.npy") if (SCR / "placebo_real.npy").exists() else None
    ps = np.load(SCR / "placebo_sims.npy") if (SCR / "placebo_sims.npy").exists() else None
    for r in S.itertuples():
        j = names.index((r.idea, r.pick))
        d = {"pick": r.pick}
        if sims is not None:
            single, fw = lc.familywise_p(real[[j]], sims[:, [j]])[0][0], (1 + (sims.max(axis=1) >= real[j]).sum()) / (1 + len(sims))
            d.update(real=float(real[j]), shuffle_single_p=float(single), shuffle_fw_p=float(fw), n_shuffles=int(len(sims)),
                     null_median=float(np.median(sims[:, j])), null_p95=float(np.percentile(sims[:, j], 95)))
        if ps is not None:
            single = (1 + (ps[:, j] >= pr[j]).sum()) / (1 + len(ps))
            fw = (1 + (ps.max(axis=1) >= pr[j]).sum()) / (1 + len(ps))
            d.update(placebo_real=float(pr[j]), placebo_single_p=float(single), placebo_fw_p=float(fw), n_shifts=int(len(ps)),
                     placebo_median=float(np.median(ps[:, j])), placebo_p95=float(np.percentile(ps[:, j], 95)))
        res[r.idea] = d
        rows.append({"idea": r.idea, **{k: v for k, v in d.items() if k != "pick"}})
    (OUT / "luck.json").write_text(json.dumps(res, indent=1))
    txt = ("# R6-T1b luck tests (family-wise over all 624 versions of ideas 6-12)\n\n"
           "Statistic: Nasdaq p2+p3 (Oct 2021 - Dec 2025) Sharpe at real cost on the daily-bar simulator (noise exits run "
           "as their ma5 twins). Day-shuffle: every day from 1 Oct 2021 takes a random p2+p3 day's moves (Nasdaq, QQQ, "
           "IWM and the S&P IBS share the source date; implied vol stays on its date). Day-shift placebo: entry signals "
           "shifted 21, 26, 31, ... days (circular inside the lab window), same exits, real prices.\n\n")
    if sims is not None:
        mx = sims.max(axis=1)
        txt += f"Shuffles: {len(sims)}; family max median {np.median(mx):.2f}, 95th percentile {np.percentile(mx, 95):.2f}.\n"
    if ps is not None:
        mx = ps.max(axis=1)
        txt += f"Placebo shifts: {len(ps)}; family max median {np.median(mx):.2f}, 95th percentile {np.percentile(mx, 95):.2f}.\n"
    txt += "\n" + md(pd.DataFrame(rows), 3) + "\n"
    (OUT / "LUCK.md").write_text(txt)
    log_trials([("family", "day-shuffle null x1000 + day-shift placebo, all 624 versions", "lab p2+p3 shuffled/shifted")])
    print(txt)


# ------------------------------------------------------------------ random walk
def rw_family(seed=0, n=5000):
    """Every version on driftless arithmetic random-walk daily bars with random side data (points pnl has zero
    expectation): trades, t-stat of points per trade, Sharpe of daily points pnl."""
    rng = np.random.default_rng(seed)
    g, mv = rng.standard_normal(n) * 4.0, rng.standard_normal(n) * 12.0
    c = 10000 + np.cumsum(g + mv); o = c - mv
    h = np.maximum(o, c) + np.abs(rng.standard_normal(n)) * 5.0
    l = np.minimum(o, c) - np.abs(rng.standard_normal(n)) * 5.0
    dates = pd.bdate_range("1995-01-02", periods=n)
    d = pd.DataFrame({"date": dates, "open": o, "high": h, "low": l, "close": c})
    ic = c / 40 * (1 + rng.standard_normal(n) * 0.002)
    A = {"etf_h": np.maximum(h / 40, ic), "etf_l": np.minimum(l / 40, ic), "etf_c": ic,
         "etf_v": np.exp(rng.standard_normal(n) * 0.4) * 1e6, "iwm_h": np.ones(n), "iwm_l": np.zeros(n),
         "iwm_c": rng.uniform(0, 1, n), "ivp": 20 * np.exp(np.cumsum(rng.standard_normal(n) * 0.05) * 0.3),
         "vixp": 20 * np.exp(rng.standard_normal(n) * 0.1), "vix3mp": np.full(n, 20.5), "cal": dates.to_numpy(),
         "other_ibs": rng.uniform(0, 1, n)}
    F = ri.features(d, A)
    a = np.nan_to_num(F["atr"], nan=0.0)
    seg = np.arange(n + 1, dtype=np.int64)
    rows = []
    for p in ri.all_versions():
        b = _ma5_twin(F, p)
        r = rc._sim(c, l, a, b["entry"], b["exitc"], b["H"], b["k"], b["fb"], b["units"], np.full(n, -1, np.int64),
                    np.full(n, np.nan), o, h, l, seg)
        pts = r[2] * (r[4] - r[3])
        daily = np.zeros(n); np.add.at(daily, r[1], pts)
        t = pts.mean() / (pts.std(ddof=1) / math.sqrt(len(pts))) if len(pts) > 2 and pts.std() > 0 else 0.0
        rows.append({"idea": p["idea"], "version": ri.vname(p), "trades": len(pts), "t_pts": t,
                     "sharpe": lc.sharpe(daily)})
    return pd.DataFrame(rows)


def rw_report():
    df = pd.concat([rw_family(seed=s, n=6000).assign(seed=s) for s in range(20)], ignore_index=True)
    g = df.groupby("idea").agg(versions=("version", "nunique"), median_sharpe=("sharpe", "median"),
                               mean_t=("t_pts", "mean"), share_abs_t_over_3=("t_pts", lambda x: float((x.abs() > 3).mean())))
    txt = ("# R6-T1b random-walk check\n\nAll 624 versions on 20 driftless random-walk paths of 6,000 daily bars (random "
           "volume, implied vol, IWM and S&P IBS). No edge may appear: median Sharpe near 0, average t near 0. Single paths "
           "swing with how far that path happened to rise or fall (these rules are long only), so only the average over "
           "many paths means anything.\n\n"
           + md(g.reset_index(), 3) + f"\n\nAll versions: median Sharpe {df.sharpe.median():.3f}, share with |t| > 3: "
           f"{(df.t_pts.abs() > 3).mean():.3%}.\n")
    (OUT / "RANDOM_WALK.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "gate":
        gate()
    elif cmd == "screen":
        screen(sys.argv[2:] or ri.IDEAS)
    elif cmd == "report":
        report(sys.argv[2:] or ri.IDEAS)
    elif cmd == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "placebo":
        placebo()
    elif cmd == "luck":
        luck()
    elif cmd == "rw":
        rw_report()
