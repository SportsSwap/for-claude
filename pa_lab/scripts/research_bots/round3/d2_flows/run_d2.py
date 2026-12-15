"""R3-D2 runner (results/research_bots/round3/d2_flows/COMMON_RULES.md).

    python -I scripts/research_bots/round3/d2_flows/run_d2.py synthetic            # random walks: no edge may appear
    python -I scripts/research_bots/round3/d2_flows/run_d2.py gate IDEA            # Yahoo 1993-2012 gate
    LAB_UNLOCK=final_test python -I .../run_d2.py screen IDEA                       # p1 minute-data screen (p1 only)
    LAB_UNLOCK=final_test python -I .../run_d2.py full IDEA                         # survivors: p1-p3 + luck tests
"""
import argparse
import datetime as dt
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2lib as L  # noqa: E402
import ideas as I  # noqa: E402

GATE = {"QQQ": "1999-03-10", "SPY": "1993-01-29", "^NDX": "1993-01-04", "^GSPC": "1993-01-04"}
P1_END = "2021-09-30"


def fomc_dates():
    return np.array(pd.read_csv(L.HERE / "fomc_dates.csv").date.tolist(), "datetime64[D]")


def add_extras(D, idea, bond="synthetic"):
    if idea == "pension_rebalance":
        if bond == "synthetic":
            D.extra["bond"] = L.synthetic_bond_index(D.dates, start="1992-06-01")
        else:
            D.extra["bond"] = L.align(D.dates, bond, "adjclose")
    elif idea == "fomc_cycle":
        D.extra["fomc"] = fomc_dates()
    else:
        D.extra["vix"] = L.align(D.dates, "^VIX", "close")
    return I.prepare(idea, D)


# ------------------------------------------------------------------ evaluate a grid
def grid_runs(idea, D, engine="auto", vers=None):
    """{version index: run dict (gross)} for every version; plans shared across exit settings."""
    cache, out = {}, {}
    for k, (fam, ix, prm) in enumerate(vers or I.versions(idea)):
        base = (fam,) + tuple((a, b) for a, b in prm.items() if a not in I.EXIT_KEYS)
        if base not in cache:
            cache[base] = I.plan(idea, fam, D, prm)
        a, b, s = cache[base]
        stop, tgt = prm.get("stop"), prm.get("tgt")
        eng = "minute" if (engine == "auto" and D.minutes is not None and (stop or tgt)) else \
            ("daily" if engine == "auto" else engine)
        out[k] = L.run(D, a, b, s, stop, tgt, engine=eng)
    return out


def net_daily(D, tr, pts=None, pct=None):
    return tr["pnl"] - L.cost_pnl(tr, len(D), pts=pts, pct=pct)


def row_stats(D, tr, pnl, mask=None):
    m = np.ones(len(D), bool) if mask is None else mask
    tm = m[tr["exit_day"]] if len(tr["a"]) else np.zeros(0, bool)
    net_tr = pnl  # daily
    x = net_tr[m]
    sh = L.lc.sharpe(x)
    gross_pct = (tr["side"] * (tr["exit_px"] / tr["entry"] - 1) * 100)[tm] if len(tr["a"]) else np.zeros(0)
    return {"trades": int(tm.sum()), "sharpe": sh, "sum_pct": float(x.sum()), "dd_pct": L.lc._dd(x),
            "avg_gross_pct": float(gross_pct.mean()) if len(gross_pct) else np.nan,
            "buys": int((tr["side"][tm] > 0).sum()) if len(tm) else 0}


# ------------------------------------------------------------------ synthetic
def cmd_synthetic(args):
    lines = ["# R3-D2 simulator check on RANDOM-WALK data (no edge may appear)", "",
             f"Generated {dt.date.today()} by run_d2.py synthetic. Driftless daily bars on NYSE days 1995-2012 "
             "(20 series per idea; bonds and VIX also random walks), every declared version, GROSS of costs. "
             "Pooled t = mean gross % per trade / its standard error over all trades of a version in all series.", ""]
    for idea in I.FAMILIES:
        rows = []
        for seed in range(20):
            D = L.random_walk_daily(4500, 1000 + seed)
            rng = np.random.default_rng(seed)
            D.extra["bond"] = np.exp(np.cumsum(rng.normal(0, 0.004, len(D))))
            D.extra["vix"] = 20 * np.exp(np.cumsum(rng.normal(0, 0.05, len(D))) * 0.2)
            D.extra["fomc"] = fomc_dates()
            I.prepare(idea, D)
            for k, tr in grid_runs(idea, D, engine="daily").items():
                g = tr["side"] * (tr["exit_px"] / tr["entry"] - 1) * 100
                rows.append({"v": k, "seed": seed, "n": len(g), "s": g.sum(), "ss": (g ** 2).sum()})
        df = pd.DataFrame(rows).groupby("v").sum()
        mean = df.s / df.n
        sd = np.sqrt(df.ss / df.n - mean ** 2)
        t = mean / (sd / np.sqrt(df.n))
        lines += [f"## {idea}: {len(df)} versions, mean gross % per trade {mean.mean():+.4f} "
                  f"(min {mean.min():+.4f}, max {mean.max():+.4f}); pooled t: mean {t.mean():+.2f}, "
                  f"|t| > 2 in {int((t.abs() > 2).sum())} of {len(t)} (about {0.046 * len(t):.0f} expected by chance), "
                  f"max |t| {t.abs().max():.2f}", ""]
        print(lines[-2], flush=True)
    # minute engine on random-walk minutes (10 series x 300 days, 24h): stops/targets must not create an edge
    res, res_nostop = [], []
    for seed in range(10):
        D = rw_minute_daily(seed)
        for idea in ("fomc_cycle", "mac_reversal"):
            I.prepare(idea, D)
            vers = I.versions(idea)
            for k, tr in grid_runs(idea, D, engine="minute").items():
                g = tr["side"] * (tr["exit_px"] / tr["entry"] - 1) * 100
                (res if (vers[k][2].get("stop") or vers[k][2].get("tgt")) else res_nostop).append(g)
    g, g0 = np.concatenate(res), np.concatenate(res_nostop)
    lines += [f"## Minute engine (1-minute random-walk bars, 10 series x 300 days, ideas 10 and 11): versions WITH "
              f"stops/targets {len(g)} trades, mean gross {g.mean():+.4f}% per trade; the same ideas' no-stop versions "
              f"{len(g0)} trades, {g0.mean():+.4f}% (path drift is shared; stops/targets must not add an edge: "
              f"difference {g.mean() - g0.mean():+.4f}%)", ""]
    print(lines[-2])
    (L.OUT / "synthetic_check.md").write_text("\n".join(lines) + "\n")


def rw_minute_daily(seed, n_days=300):
    m = L.lc.random_walk_bars(n_days, seed=seed, start="2019-01-02", session="24h", price0=10000.0)
    et = m.ts_event.dt.tz_convert(L.NY).dt.tz_localize(None).to_numpy().astype("datetime64[m]")
    day = et.astype("datetime64[D]"); mod = (et - day).astype(np.int64)
    days = np.unique(day)
    days = days[np.is_busday(days, holidays=L._HOL)]
    ci = np.flatnonzero(mod <= 959)
    ci = ci[np.searchsorted(day[ci], days, side="right") - 1]
    mo, mh, ml, mc = (np.round(m[x].to_numpy() / L.TICK) * L.TICK for x in ("open", "high", "low", "close"))
    o, h, l = L._span_ohl(mo, mh, ml, ci)
    D = L.Daily(days, o, h, l, mc[ci], "RWmin", {"mo": mo, "mh": mh, "ml": ml, "mc": mc, "close_idx": ci,
                                                   "late_idx": ci})
    D.extra["fomc"] = fomc_dates(); D.extra["vix"] = np.full(len(D), 20.0)
    return D


# ------------------------------------------------------------------ gate
def cmd_gate(args):
    idea = args.idea
    vers = I.versions(idea)
    main_fam, main_prm = I.MAIN[idea]
    main_k = next(k for k, (f, ix, p) in enumerate(vers) if f == main_fam and p == main_prm)
    rows, data = [], {}
    for mk, start in GATE.items():
        if idea == "fomc_cycle":
            start = max(start, "1994-01-03")
        D = L.yahoo_daily(mk, start)
        add_extras(D, idea)
        data[mk] = D
        runs = grid_runs(idea, D, engine="daily")
        for k, tr in runs.items():
            fam, ix, prm = vers[k]
            for cost in (0.02, 0.005):
                pnl = net_daily(D, tr, pct=cost)
                rows.append({"market": mk, "k": k, "version": I.vname(fam, prm), "cost_pct": cost, "main": k == main_k,
                             **row_stats(D, tr, pnl),
                             "buys_sum_pct": float(((tr["side"] * (tr["exit_px"] / tr["entry"] - 1) * 100 - cost))
                                                   [tr["side"] > 0].sum()),
                             "sells_sum_pct": float(((tr["side"] * (tr["exit_px"] / tr["entry"] - 1) * 100 - cost))
                                                    [tr["side"] < 0].sum())})
        print(mk, len(D), str(D.dates[0]), str(D.dates[-1]), flush=True)
    df = pd.DataFrame(rows)
    real = df[df.cost_pct == 0.02]
    q = real[real.market == "QQQ"]
    npos = int((q.sum_pct > 0).sum())
    m = real[real.main].set_index("market")
    lost = [mk for mk in ("QQQ", "SPY") if m.loc[mk, "sum_pct"] <= 0]
    alive = not lost and npos * 2 >= len(q)
    why = []
    if lost:
        why.append("main version loses at 0.02% on " + ", ".join(lost))
    if npos * 2 < len(q):
        why.append(f"only {npos} of {len(q)} versions positive on QQQ")
    verdict = "PASSES the Yahoo gate" if alive else "DIES at the Yahoo gate (" + "; ".join(why) + ")"
    out = L.OUT / idea
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "gate_all_versions.csv", index=False)
    Lns = [f"# {idea}: Yahoo daily gate 1993-2012", "",
           f"Generated {dt.date.today()} by scripts/research_bots/round3/d2_flows/run_d2.py gate. Rules: DECLARATION.md, "
           "../COMMON_RULES.md. Daily bars to 2012-11-30, pnl in % of price, Sharpe from all days' mark-to-market pnl.", "",
           f"**Verdict: {verdict}.** Versions positive on QQQ at 0.02%: {npos} of {len(q)}; "
           f"on SPY: {int((real[real.market == 'SPY'].sum_pct > 0).sum())} of {len(q)}.", "",
           "## Main (paper) version", "",
           L.md(df[df.main][["market", "cost_pct", "trades", "sharpe", "sum_pct", "dd_pct", "avg_gross_pct", "buys",
                             "buys_sum_pct", "sells_sum_pct"]]), ""]
    for mk in GATE:
        x = real[real.market == mk]
        Lns.append(f"- {mk}: versions positive {int((x.sum_pct > 0).sum())}/{len(x)}, median Sharpe "
                   f"{x.sharpe.median():.2f}, best {x.sharpe.max():.2f} ({x.loc[x.sharpe.idxmax(), 'version']})")
    if idea == "pension_rebalance":
        Lns += ["", bond_check(data["SPY"])]
    Lns += ["", "## Families (QQQ and SPY, 0.02%): median Sharpe and share of versions positive", ""]
    real = real.assign(fam=real.version.str.split(":").str[0])
    g = real[real.market.isin(["QQQ", "SPY"])].groupby(["fam", "market"]).agg(
        versions=("sharpe", "size"), median_sharpe=("sharpe", "median"), positive=("sum_pct", lambda x: (x > 0).mean()))
    Lns += [L.md(g.reset_index()), "", "## All versions at 0.02% (QQQ and SPY)", "",
            L.md(real[real.market.isin(["QQQ", "SPY"])][["market", "version", "trades", "sharpe", "sum_pct", "dd_pct",
                                                           "avg_gross_pct", "buys_sum_pct", "sells_sum_pct"]]), ""]
    (out / "gate.md").write_text("\n".join(Lns) + "\n")
    L.log_trials(idea, [I.vname(f, p) for f, ix, p in vers],
                 "gate Yahoo daily " + "/".join(f"{mk} {data[mk].dates[0]}..{data[mk].dates[-1]}" for mk in data))
    print(Lns[4])


def bond_check(D):
    """Share of month-end signals where the synthetic ^TNX bond and IEF give the same sign of Re - Rb (2002-08 on)."""
    ief = L.align(D.dates, "IEF", "adjclose", end=L.GATE_END)
    D2 = L.Daily(D.dates, D.o, D.h, D.l, D.c); D2.extra["bond"] = ief
    a = {e: np.sign(s) for e, Li, s in I.calendar_months(D2, 5)}
    b = {e: np.sign(s) for e, Li, s in I.calendar_months(D, 5)}
    common = [e for e in a if e in b and D.dates[e] >= np.datetime64("2002-09-01")]
    same = np.mean([a[e] == b[e] for e in common]) if common else np.nan
    return (f"Bond-leg check (SPY, W=5): synthetic 10-year bond from ^TNX and IEF give the same signal sign in "
            f"{same:.0%} of {len(common)} months (Sep 2002 - Nov 2012).")


# ------------------------------------------------------------------ screen (p1 only)
def lab_data(idea, mk, end):
    D = L.minutes_daily(mk, end=end)
    if idea == "pension_rebalance":
        D.extra["bond"] = L.align(D.dates, "IEF", "adjclose")
    elif idea == "fomc_cycle":
        D.extra["fomc"] = fomc_dates()
    else:
        D.extra["vix"] = L.align(D.dates, "^VIX", "close")
    return I.prepare(idea, D)


def cmd_screen(args):
    idea = args.idea
    vers = I.versions(idea)
    main_fam, main_prm = I.MAIN[idea]
    main_k = next(k for k, (f, ix, p) in enumerate(vers) if f == main_fam and p == main_prm)
    rows = []
    out = L.OUT / idea
    for mk, (sym, pts, usd) in L.MARKETS.items():
        t0 = time.time()
        D = lab_data(idea, mk, P1_END)
        runs = grid_runs(idea, D)
        p1 = L.period_mask(D.dates, "p1")
        for k, tr in runs.items():
            fam, ix, prm = vers[k]
            r = {"market": mk, "k": k, "fam": fam, "ix": ix, "version": I.vname(fam, prm), "main": k == main_k}
            for nm, kw in (("real", {"pts": pts}), ("lo", {"pct": 0.005}), ("hi", {"pct": 0.02})):
                st = row_stats(D, tr, net_daily(D, tr, **kw), p1)
                r.update({f"{nm}_{a}": b for a, b in st.items()})
            tf = L.trade_frame(D, tr, pts, usd)
            tf = tf[p1[tf.exit_i.to_numpy()]]
            r["usd_total"] = float(tf.usd.sum()); r["usd_per_year"] = float(tf.usd.sum() / 8.83)
            r["cost_share"] = float(pts / tf.pts.mean()) if len(tf) and tf.pts.mean() > 0 else np.nan
            rows.append(r)
        print(f"{time.time() - t0:5.1f}s {mk}: {len(D)} days {D.dates[0]}..{D.dates[-1]}", flush=True)
    df = pd.DataFrame(rows)
    df["robust"] = np.nan
    for mk in L.MARKETS:
        sel = df.market == mk
        df.loc[sel, "robust"] = L.robust_scores(list(zip(df[sel].fam, df[sel].ix)), list(df[sel].real_sharpe))
    df.drop(columns=["ix"]).to_csv(out / "screen_p1_all_versions.csv", index=False)
    Lns = [f"# {idea}: p1 screen on minute data (Dec 2012 - Sep 2021 ONLY)", "",
           f"Generated {dt.date.today()} by run_d2.py screen. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily 16:00 New "
           "York bars from Dukascopy minutes; exits on minutes; Sharpe from all p1 days at REAL cost (MNQ 1.12 pts, "
           "MES 0.75 pts a round trip). Pick = best robust (neighbour-averaged) p1 Sharpe per market. p2/p3 not read.", ""]
    alive_any = False
    picks = {}
    for mk in L.MARKETS:
        x = df[df.market == mk]
        pk = x.loc[x.robust.idxmax()]
        mn = x[x.main].iloc[0]
        dead = pk.real_sharpe < 0.3 or pk.real_trades < 30
        alive_any |= not dead
        picks[mk] = int(pk.k)
        Lns += [f"## {mk} ({'MNQ' if mk == 'NQ' else 'MES'})", "",
                f"- Pick: **{pk.version}**: robust score {pk.robust:.2f}, own p1 Sharpe {pk.real_sharpe:.2f} at real cost "
                f"({pk.lo_sharpe:.2f} at 0.005%, {pk.hi_sharpe:.2f} at 0.02%), {int(pk.real_trades)} trades, "
                f"${pk.usd_per_year:,.0f} a year on 1 contract. **{'DEAD at the screen' if dead else 'passes the screen'}**"
                + (" (p1 Sharpe < 0.3)" if pk.real_sharpe < 0.3 else "") + (" (< 30 trades)" if pk.real_trades < 30 else ""),
                f"- Main (paper) version {mn.version}: p1 Sharpe {mn.real_sharpe:.2f} at real cost, {int(mn.real_trades)} "
                f"trades, ${mn.usd_per_year:,.0f} a year, cost = {mn.cost_share:.0%} of the average gross trade.",
                f"- Versions with p1 Sharpe > 0 at real cost: {int((x.real_sharpe > 0).sum())} of {len(x)}; "
                f">= 0.3: {int((x.real_sharpe >= 0.3).sum())}; >= 0.5: {int((x.real_sharpe >= 0.5).sum())}; median "
                f"{x.real_sharpe.median():.2f}.", ""]
        fam = x.groupby("fam").agg(versions=("k", "size"), median_sharpe=("real_sharpe", "median"),
                                   best_sharpe=("real_sharpe", "max"), positive=("real_sharpe", lambda s: int((s > 0).sum())))
        Lns += [L.md(fam.reset_index()), "", "Top 10 by robust score:", "",
                L.md(x.sort_values("robust", ascending=False).head(10)[
                    ["version", "robust", "real_sharpe", "real_trades", "real_sum_pct", "real_dd_pct", "usd_per_year",
                     "hi_sharpe", "cost_share"]]), ""]
    Lns.insert(4, f"**Screen verdict: {'at least one market passes' if alive_any else 'DEAD in both markets'}.**\n")
    (out / "screen.md").write_text("\n".join(Lns) + "\n")
    L.log_trials(idea, [f"{mk} {I.vname(f, p)}" for mk in L.MARKETS for f, ix, p in vers],
                 "p1 screen Dukascopy daily-from-minutes 2012-12..2021-09 (p2/p3 not read)")
    print("\n".join(Lns[:6]))
    for mk in L.MARKETS:
        print([l for l in Lns if l.startswith("- Pick")])




# ------------------------------------------------------------------ full run (screen survivors only)
def picks_from_screen(idea):
    df = pd.read_csv(L.OUT / idea / "screen_p1_all_versions.csv")
    out = {}
    for mk in L.MARKETS:
        x = df[df.market == mk]
        pk = x.loc[x.robust.idxmax()]
        if pk.real_sharpe >= 0.3 and pk.real_trades >= 30:
            out[mk] = int(pk.k)
    return out


def shuffled(D, rng):
    """Slot-shuffle null on daily bars from Oct 2021 on (COMMON_RULES): every later day takes a random later day's moves."""
    n = len(D)
    start = int(np.searchsorted(D.dates, L.P2_START))
    o2, h2, l2, c2 = L.lc.slot_shuffle(D.o, D.h, D.l, D.c, np.zeros(n, np.int64), np.zeros(n, np.int64), start, rng)
    D2 = D.with_prices(o2, h2, l2, c2)
    return D2


def p23_sharpes(idea, D, pts, vers):
    m = L.period_mask(D.dates, "p2") | L.period_mask(D.dates, "p3")
    runs = grid_runs(idea, D, engine="daily", vers=vers)
    return np.array([L.lc.sharpe(net_daily(D, runs[k], pts=pts)[m]) for k in range(len(vers))])


def per_period_rows(D, tr, pts):
    rows = []
    bh = np.r_[0, D.c[1:] / D.c[:-1] - 1] * 100
    for nm in ("p1", "p2", "p3", "all"):
        m = L.period_mask(D.dates, nm)
        r = {"period": nm, "bh_sharpe": L.lc.sharpe(bh[m])}
        for lab, kw in (("real", {"pts": pts}), ("0.005%", {"pct": 0.005}), ("0.02%", {"pct": 0.02})):
            st = row_stats(D, tr, net_daily(D, tr, **kw), m)
            if lab == "real":
                r.update({"trades": st["trades"], "sharpe_real": st["sharpe"], "sum_pct_real": st["sum_pct"],
                          "dd_pct_real": st["dd_pct"], "avg_gross_pct": st["avg_gross_pct"]})
            else:
                r[f"sharpe_{lab}"] = st["sharpe"]; r[f"sum_pct_{lab}"] = st["sum_pct"]
        rows.append(r)
    return pd.DataFrame(rows)


def removed_by_filter(idea, D, prm, fam, pts, usd):
    """CLAUDE.md item 6: the trades a filter removes (the same version with the filter switched off)."""
    key = {"mag": "off", "trend": "none", "regime": "none"}
    f = [k for k in key if k in prm and prm[k] != key[k]]
    if not f:
        return None
    off = dict(prm); off[f[0]] = key[f[0]]
    a1, b1, s1 = L.merge(*I.plan(idea, fam, D, prm)); a0, b0, s0 = L.merge(*I.plan(idea, fam, D, off))
    kept = set(zip(a1.tolist(), s1.tolist()))
    tr = L.run(D, a0, b0, s0, prm.get("stop"), prm.get("tgt"), engine="minute" if (prm.get("stop") or prm.get("tgt")) else "daily")
    tf = L.trade_frame(D, tr, pts, usd)
    rem = np.array([(int(a), int(s)) not in kept for a, s in zip(tr["a"], tr["side"])])
    rows = []
    for nm in ("p1", "p2", "p3"):
        m = L.period_mask(D.dates, nm)[tf.exit_i.to_numpy()]
        for lab, msk in (("kept", ~rem & m), ("removed", rem & m)):
            x = tf[msk]
            rows.append({"period": nm, "trades": lab, "n": len(x), "usd": x.usd.sum(),
                         "avg_usd": x.usd.mean() if len(x) else np.nan, "win": (x.usd > 0).mean() if len(x) else np.nan})
    return f"Filter `{f[0]}={prm[f[0]]}` vs `{f[0]}={key[f[0]]}` (same other settings, real cost):", pd.DataFrame(rows)


def placebo_fomc(D, vers, pts, nsim, rng):
    real_fomc = D.extra["fomc"]
    m = L.period_mask(D.dates, "p2") | L.period_mask(D.dates, "p3")
    sims = np.zeros((nsim, len(vers)))
    for i in range(nsim):
        sh = int(rng.choice([x for x in range(-15, 16) if x != 0]))
        f = real_fomc.copy()
        late = f >= L.P2_START
        f[late] = np.busday_offset(f[late], sh, roll="forward", holidays=L._HOL)
        D2 = D.with_prices(D.o, D.h, D.l, D.c)
        D2.extra = {"fomc": f}
        D2.extra["wk"] = I.fomc_weeks(D2.dates, f)
        runs = grid_runs("fomc_cycle", D2, engine="daily", vers=vers)
        sims[i] = [L.lc.sharpe(net_daily(D2, runs[k], pts=pts)[m]) for k in range(len(vers))]
    return sims


def fomc_week_table(D):
    wk = I.fomc_weeks(D.dates, D.extra["fomc"])
    r = np.r_[np.nan, D.c[1:] / D.c[:-1] - 1] * 100
    rows = []
    for nm in ("p1", "p2", "p3"):
        m = L.period_mask(D.dates, nm)
        row = {"period": nm}
        for w in range(-1, 8):
            x = r[m & (wk == w)]
            row[f"wk{w}"] = np.nanmean(x) * 5 if len(x) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def cmd_full(args):
    idea = args.idea
    vers = I.versions(idea)
    picks = picks_from_screen(idea)
    out = L.OUT / idea
    nb = 6 * len(vers)                       # Bonferroni: versions x (2 screen markets + 4 gate markets)
    Lns = [f"# {idea}: full results p1-p3 and luck tests (screen survivors only)", "",
           f"Generated {dt.date.today()} by run_d2.py full. Rules: DECLARATION.md, ../COMMON_RULES.md. Real cost = "
           "MNQ 1.12 pts ($2/pt) / MES 0.75 pts ($5/pt) a round trip. Sharpe from all days' mark-to-market pnl.", "",
           f"Markets passing the p1 screen: {', '.join(picks) or 'none'}.", ""]
    allrows, verdicts = [], {}
    rng = np.random.default_rng(20261215)
    for mk, kpick in picks.items():
        sym, pts, usd = L.MARKETS[mk]
        D = lab_data(idea, mk, str(L.LAST_DAY))
        runs = grid_runs(idea, D)
        for k, tr in runs.items():
            r = {"market": mk, "version": I.vname(vers[k][0], vers[k][2]), "pick": k == kpick}
            for nm in ("p1", "p2", "p3", "all"):
                msk = L.period_mask(D.dates, nm)
                r[f"{nm}_sharpe"] = L.lc.sharpe(net_daily(D, tr, pts=pts)[msk])
                r[f"{nm}_sum_pct"] = float(net_daily(D, tr, pts=pts)[msk].sum())
            r["all_sum_pct_0.02"] = float(net_daily(D, tr, pct=0.02)[L.period_mask(D.dates, "all")].sum())
            allrows.append(r)
        V = pd.DataFrame([x for x in allrows if x["market"] == mk])
        fam, ix, prm = vers[kpick]
        tr = runs[kpick]
        pp = per_period_rows(D, tr, pts)
        tf = L.trade_frame(D, tr, pts, usd)
        tf = tf[L.period_mask(D.dates, "all")[tf.exit_i.to_numpy()]]
        Lns += [f"## {mk} ({'MNQ' if mk == 'NQ' else 'MES'}): pick {I.vname(fam, prm)}", "",
                L.md(pp, 3), "",
                f"Versions positive at real cost: p1 {int((V.p1_sharpe > 0).sum())}, p2 {int((V.p2_sharpe > 0).sum())}, "
                f"p3 {int((V.p3_sharpe > 0).sum())} of {len(V)}; with Sharpe >= 0.5 in both p2 and p3: "
                f"{int(((V.p2_sharpe >= 0.5) & (V.p3_sharpe >= 0.5)).sum())}.", ""]
        # dollars
        drows = []
        for nm in ("p1", "p2", "p3", "all"):
            x = tf[L.period_mask(D.dates, nm)[tf.exit_i.to_numpy()]]
            d = L.dollars(x)
            d["cost_share"] = pts / x.pts.mean() if len(x) and x.pts.mean() > 0 else np.nan
            drows.append({"period": nm, **d})
        Lns += ["### Dollars, 1 contract, real cost", "", L.md(pd.DataFrame(drows), 1), ""]
        yr = tf.groupby(pd.to_datetime(tf.exit_date).dt.year).agg(trades=("usd", "size"), usd=("usd", "sum"),
                                                                 win=("usd", lambda s: (s > 0).mean()))
        Lns += ["### Per year (real cost, $ on 1 contract)", "", L.md(yr.reset_index(), 2), ""]
        # touch variant
        if prm.get("tgt"):
            a, b, s = I.plan(idea, fam, D, prm)
            t2 = L.run(D, a, b, s, prm.get("stop"), prm.get("tgt"), engine="minute", touch=True)
            Lns += [f"Touch-fill target variant (\"price stopped on the line\"): all-period Sharpe "
                    f"{L.lc.sharpe(net_daily(D, t2, pts=pts)[L.period_mask(D.dates, 'all')]):.2f} vs "
                    f"{pp.sharpe_real.iloc[-1]:.2f}; targets hit {int((tr['how'] == 2).sum())} (through) / "
                    f"{int((t2['how'] == 2).sum())} (touch).", ""]
        # filter
        rf = removed_by_filter(idea, D, prm, fam, pts, usd)
        if rf:
            Lns += ["### What the filter removes (CLAUDE.md item 6)", "", rf[0], "", L.md(rf[1], 1), ""]
        # late execution
        a, b, s = I.plan(idea, fam, D, prm)
        lr = L.late_run(D, a, b, s)
        late_usd = (lr["pts"] - pts) * usd
        on_time = (lr["side"] * (D.c[lr["b"]] - D.c[lr["a"]]) - pts) * usd
        Lns += [f"One hour late (entries and exits at the 16:59 NY minute close, no stops): {len(late_usd)} trades, "
                f"${late_usd.sum():,.0f} total vs ${float(np.sum(on_time)):,.0f} at the 16:00 closes without stops.", ""]
        # luck tests
        t = L.lc.ttest_R(tf.R_net.to_numpy(), nb)
        t23 = L.lc.ttest_R(tf.R_net[pd.to_datetime(tf.exit_date) >= pd.Timestamp("2021-10-01")].to_numpy(), nb)
        mc = L.lc.trade_order_mc(tf.R_net.to_numpy(), n=10000, seed=1)
        p1m = L.period_mask(D.dates, "p1")
        dsr, sr0 = L.deflated_sharpe(V.loc[V.pick, "p1_sharpe"].iloc[0], int(p1m.sum()), len(vers) * 2,
                                     float(V.p1_sharpe.std()))
        Lns += ["### Luck tests", "",
                f"- t-test on net R per trade (1R = ATR(14)), all periods: t {t['t']:.2f}, p {t['p']:.4f}, Bonferroni x{nb} "
                f"p {t['p_bonf']:.3f}; p2+p3 only: t {t23['t']:.2f}, p {t23['p']:.4f}, Bonferroni p {t23['p_bonf']:.3f}.",
                f"- Trade-order reshuffle (10,000): drawdown in R real {mc['dd_real']:.1f}, median {mc['dd_median']:.1f}, "
                f"95% {mc['dd_p95']:.1f}, worst {mc['dd_worst']:.1f}; final {mc['final_R']:.1f} R over {mc['trades']} trades.",
                f"- Deflated Sharpe of the p1 pick (trials {len(vers) * 2}, sd of p1 Sharpe across versions "
                f"{V.p1_sharpe.std():.2f}): probability the true Sharpe > 0 = {dsr:.3f} (expected best-of-trials Sharpe "
                f"from luck {sr0:.2f})."]
        nsh = args.nshuf
        real23 = p23_sharpes(idea, D, pts, vers)
        sims = np.zeros((nsh, len(vers)))
        t0 = time.time()
        for i in range(nsh):
            sims[i] = p23_sharpes(idea, shuffled(D, rng), pts, vers)
            if (i + 1) % 100 == 0:
                print(f"  {mk} shuffles {i + 1}/{nsh} {time.time() - t0:.0f}s", flush=True)
                np.save(out / f"shuffle_sims_{mk}.npy", sims[:i + 1])
        single, famp = L.lc.familywise_p(real23, sims)
        np.save(out / f"shuffle_sims_{mk}.npy", sims)
        Lns += [f"- Slot shuffle ({nsh} shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, "
                f"daily-bar exits): pick real {real23[kpick]:.2f}, shuffle median {np.median(sims[:, kpick]):.2f}, "
                f"95% {np.percentile(sims[:, kpick], 95):.2f}; single p {single[kpick]:.3f}; family-wise p (max over all "
                f"{len(vers)} versions) {famp[kpick]:.3f}."]
        fam_p = famp[kpick]
        if idea == "fomc_cycle":
            ps = placebo_fomc(D, vers, pts, min(nsh, 1000), rng)
            s1, f1 = L.lc.familywise_p(real23, ps)
            Lns += [f"- Placebo FOMC calendar (meetings from Oct 2021 on moved by the same random -15..+15 trading days): "
                    f"single p {s1[kpick]:.3f}, family-wise p {f1[kpick]:.3f}."]
            Lns += ["", "### Average 5-day return (%) by FOMC-cycle week (reported, not judged)", "", L.md(fomc_week_table(D), 3)]
        Lns.append("")
        p2, p3, al = pp.set_index("period").loc["p2"], pp.set_index("period").loc["p3"], pp.set_index("period").loc["all"]
        checks = {"Sharpe >= 0.5 in p2": p2.sharpe_real >= 0.5, "Sharpe >= 0.5 in p3": p3.sharpe_real >= 0.5,
                  "profit p2": p2.sum_pct_real > 0, "profit p3": p3.sum_pct_real > 0,
                  "profit at 0.02% (all)": al["sum_pct_0.02%"] > 0, ">= 30 trades p2": p2.trades >= 30,
                  ">= 30 trades p3": p3.trades >= 30, "family-wise shuffle p <= 0.05": fam_p <= 0.05,
                  "beats holding the index p2+p3 (Sharpe)": (p2.sharpe_real > p2.bh_sharpe) and (p3.sharpe_real > p3.bh_sharpe)}
        failed = [k for k, v in checks.items() if not v]
        verdicts[mk] = ("HOLDS UP (before confirmation markets)" if not failed else "FAILS: " + "; ".join(failed))
        Lns += [f"**Verdict {mk}: {verdicts[mk]}.**", ""]
        print(mk, verdicts[mk], flush=True)
        tf.to_csv(out / f"trades_pick_{mk}.csv", index=False)
    if allrows:
        pd.DataFrame(allrows).to_csv(out / "full_all_versions.csv", index=False)
    (out / "full.md").write_text("\n".join(Lns) + "\n")
    if not args.nolog:
        L.log_trials(idea, [f"{mk} {I.vname(f, p)}" for mk in picks for f, ix, p in vers],
                     "full p1-p3 Dukascopy 2012-12..2026-11-06 (screen survivors), shuffle/placebo nulls")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["synthetic", "gate", "screen", "full"])
    ap.add_argument("--nshuf", type=int, default=1000)
    ap.add_argument("--nolog", action="store_true")
    ap.add_argument("idea", nargs="?")
    a = ap.parse_args(argv)
    {"synthetic": cmd_synthetic, "gate": cmd_gate, "screen": cmd_screen, "full": cmd_full}[a.cmd](a)


if __name__ == "__main__":
    main()
