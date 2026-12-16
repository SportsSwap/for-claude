"""R3-S1 runs: data -> grid of all versions -> p1 picks -> reports, luck tests.

    cd pa_lab; LAB_UNLOCK=final_test NUMBA_NUM_THREADS=2 .venv/bin/python -I \
        scripts/research_bots/round3/s1_pullbacks/run.py <command> [args]

commands: base SYM | grid SYM | rwgrid | picks | report | shuffle N SEED | confirm
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "two_breaks" / "round2", LAB / "scripts" / "research_bots" / "bot_a"):
    sys.path.insert(0, str(p))
import s1_bars as B      # noqa: E402
import s1_signals as S   # noqa: E402
import s1_sim as M       # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round3" / "s1_pullbacks"
CACHE = Path(os.environ.get("R3S1_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r3s1"))
LAST_DAY = dt.date(2026, 11, 6)
COSTS = {"USATECHIDXUSD": (1.12, 2.0, "MNQ"), "USA500IDXUSD": (0.75, 5.0, "MES"),
         "DEUIDXEUR": (None, None, "DAX"), "JPNIDXJPY": (None, None, "Nikkei"), "USSC2000IDXUSD": (None, None, "Russell")}
DIMS = ("tf", "A", "htf", "sess", "target", "stop", "be", "trail", "tstop")
SIZES = (len(S.TFS), 2, 2, 2, len(M.TARGETS), 5, 2, 3, 2)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ data
def load_base(sym):
    f = CACHE / f"base_{sym}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    from lab.guard import unlock
    import cache_loader
    with unlock("final_test"):
        m = cache_loader.cached_minutes(sym)[["ts_event", "open", "high", "low", "close"]]
    b = B.base_bars(m)
    b = b[b.sess <= LAST_DAY.toordinal()].reset_index(drop=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    b.to_parquet(f)
    return b


def periods_of(sess_dates):
    per = np.full(len(sess_dates), -1, np.int64)
    for i, (_, s, e) in enumerate(lc.lab_periods()):
        per[(sess_dates >= s) & (sess_dates < e)] = i
    return per


# ------------------------------------------------------------------ grid
def version_name(idea, tf, A, htf, sess, row):
    t = "none" if row[0] == 0 else f"{row[0]:g}R"
    return (f"{idea}|{tf}m|A={'on' if A else 'off'}|htf={'on' if htf else 'off'}|sess={'on' if sess else 'off'}|"
            f"target={t}|stop={M.STOP_NAMES[int(row[1])]}|be={'on' if row[2] else 'off'}|"
            f"trail={M.TRAILS[int(row[3])]}|time={'on' if row[4] else 'off'}")


def run_grid(base, cost_pts, ideas=S.IDEAS, tfs=S.TFS, tick=S.TICK, verbose=True):
    """All versions -> DataFrame (dims + 44 stats)."""
    mk = S.Market(base, tfs=tfs, tick=tick)
    G = M.exit_grid()
    frames = []
    t0 = time.time()
    per = None
    for tf in tfs:
        d = mk.tf[tf]
        book = M.Book(base, d["bars"], d["F"])
        if per is None:
            per = periods_of(book.sess_dates)
        for idea in ideas:
            for A in (False, True):
                for htf in (False, True):
                    for sess in (False, True):
                        s = mk.signals(idea, tf, A, htf, sess)
                        st = M.grid_stats(book, s, G, cost_pts, per, through=True, sess_on=sess)
                        dims = pd.DataFrame({"idea": idea, "tf": S.TFS.index(tf), "A": int(A), "htf": int(htf),
                                             "sess": int(sess), "target": [M.TARGETS.index(x) for x in G[:, 0]],
                                             "stop": G[:, 1].astype(int), "be": G[:, 2].astype(int),
                                             "trail": G[:, 3].astype(int), "tstop": G[:, 4].astype(int),
                                             "signals": len(s["j"])})
                        df = pd.DataFrame(st, columns=[f"{p}_{x}" for p in M.PERIODS for x in M.STATS])
                        frames.append(pd.concat([dims, df], axis=1))
            if verbose:
                log(f"tf {tf} {idea} done ({time.time() - t0:.0f}s)")
    return pd.concat(frames, ignore_index=True), mk


def name_of(r):
    row = (M.TARGETS[int(r.target)], r.stop, r.be, r.trail, r.tstop)
    return version_name(r.idea, S.TFS[int(r.tf)], r.A, r.htf, r.sess, row)


def cmd_grid(sym):
    base = load_base(sym)
    cost = COSTS[sym][0]
    log(sym, "base bars", len(base), dt.date.fromordinal(int(base.sess.iloc[0])), dt.date.fromordinal(int(base.sess.iloc[-1])))
    g, _ = run_grid(base, cost)
    CACHE.mkdir(parents=True, exist_ok=True)
    g.to_parquet(CACHE / f"grid_{sym}.parquet")
    log("saved", len(g), "versions")


def cmd_rwgrid():
    """The whole grid on a driftless random walk (lab_checks.random_walk_bars, 24h): must show no edge."""
    f = CACHE / "base_RW.parquet"
    if f.exists():
        base = pd.read_parquet(f)
    else:
        m = lc.random_walk_bars(3550, seed=11, start="2012-12-03", session="24h", price0=3000.0)
        base = B.base_bars(m)
        base = base[base.sess <= LAST_DAY.toordinal()].reset_index(drop=True)
        base.to_parquet(f)
    g, _ = run_grid(base, 1.12)
    g.to_parquet(CACHE / "grid_RW.parquet")
    log("saved", len(g))


# ------------------------------------------------------------------ picks (p1 only)
def dims_of(r):
    return tuple(int(getattr(r, k)) for k in DIMS)


def picks(g, min_trades=30):
    """Per idea: robust (neighbour-averaged) p1 real-cost Sharpe, the pick, and the best per bar size."""
    out, per_tf, counts = [], [], []
    for idea, d in g.groupby("idea", sort=False):
        d = d.reset_index(drop=True)
        keys = [tuple(x) for x in d[list(DIMS)].to_numpy()]
        sh = dict(zip(keys, d["p1_sh_real"].to_numpy()))
        rob = lc.robust(sh)
        d["robust_p1"] = [rob[k] for k in keys]
        ok = d["p1_trades"] >= min_trades
        best = d[ok].sort_values("robust_p1", ascending=False).iloc[0]
        out.append(best)
        for tf, dt_ in d[ok].groupby("tf"):
            per_tf.append(dt_.sort_values("robust_p1", ascending=False).iloc[0])
        row = {"idea": idea, "versions": len(d)}
        for p in ("p1", "p2", "p3", "all"):
            row[f"{p}_positive"] = int((d[f"{p}_sum_real"] > 0).sum())
        row["p1_sh>=0.3"] = int((d["p1_sh_real"] >= 0.3).sum())
        row["positive_all_three"] = int(((d.p1_sum_real > 0) & (d.p2_sum_real > 0) & (d.p3_sum_real > 0)).sum())
        row["median_p1_sh"] = float(d.p1_sh_real.median())
        row["best_raw_p1_sh"] = float(d[ok].p1_sh_real.max())
        counts.append(row)
    return pd.DataFrame(out).reset_index(drop=True), pd.DataFrame(per_tf).reset_index(drop=True), pd.DataFrame(counts)


def params_of(r):
    return {"target": M.TARGETS[int(r.target)], "stop": int(r.stop), "be": bool(r.be), "trail": int(r.trail),
            "tstop": bool(r.tstop)}


# ------------------------------------------------------------------ detailed report of one version
def run_version(base, mk, r, through=True):
    tf = S.TFS[int(r.tf)]
    d = mk.tf[tf]
    book = M.Book(base, d["bars"], d["F"])
    s = mk.signals(r.idea, tf, bool(r.A), bool(r.htf), bool(r.sess))
    tr = M.trades(book, s, params_of(r), through=through, sess_on=bool(r.sess))
    tr["day"] = book.sess_ord[tr.exit_b.to_numpy()]
    tr["entry_day"] = book.sess_ord[tr.entry_b.to_numpy()]
    return book, s, tr


def period_rows(book, tr, cost_pts):
    per = periods_of(book.sess_dates)
    rows = []
    for nm, kw in (("real", {"cost_pts": cost_pts}), ("0.005%", {"pct": M.COST_LO}), ("0.02%", {"pct": M.COST_HI})):
        dpn = M.daily_pnl(book, tr, **kw)
        cst = (cost_pts / tr.entry) if nm == "real" else (M.COST_LO / 100 if nm == "0.005%" else M.COST_HI / 100)
        R = (tr.side * (tr.exit - tr.entry) / tr.risk - cst * tr.entry / tr.risk).to_numpy()
        for i, (p, s, e) in enumerate(lc.lab_periods() + [("all", lc.lab_periods()[0][1], lc.lab_periods()[-1][2])]):
            msk = (per == i) if p != "all" else (per >= 0)
            tm = ((tr.entry_day >= s) & (tr.entry_day < e)).to_numpy()
            ts = lc.trade_stats(R[tm])
            rows.append({"cost": nm, "period": p, "sharpe": lc.sharpe(dpn[msk]), "sum_pct": float(dpn[msk].sum()),
                         "dd_pct": lc._dd(dpn[msk]), **ts})
    return pd.DataFrame(rows)


def dollars(tr, cost_pts, usd):
    import common as C
    t = tr[["day", "side", "entry", "exit"]].copy()
    rep = {"all": C.dollar_report(t, cost_pts, usd)}
    for nm, s, e in lc.lab_periods():
        rep[nm] = C.dollar_report(t[(t.day >= s) & (t.day < e)], cost_pts, usd)
    return rep, C.net_usd(t, cost_pts, usd)


def buy_hold(book):
    """Daily % change of holding the index (session closes), per period Sharpe."""
    cl = book.c[book.sess_last_b]
    d = np.r_[0.0, np.diff(cl) / cl[:-1] * 100]
    per = periods_of(book.sess_dates)
    return {p: lc.sharpe(d[per == i]) for i, (p, _, _) in enumerate(lc.lab_periods())} | {"all": lc.sharpe(d[per >= 0])}


def filter_split(base, mk, r, cost_pts, usd):
    """CLAUDE.md item 6: for each filter switched on in the pick, the trades it removes vs keeps (filter-off run)."""
    rows = []
    tf = S.TFS[int(r.tf)]
    for f in ("A", "htf", "sess"):
        if not int(getattr(r, f)):
            continue
        r0 = r.copy(); r0[f] = 0
        book, s0, tr0 = run_version(base, mk, r0)
        s1 = mk.signals(r.idea, tf, bool(r.A), bool(r.htf), bool(r.sess))
        kept = np.isin(tr0.j.to_numpy(), s1["j"])
        if f == "A":
            # the A rule changes the raw signal itself: kept = trades whose signal bar also fires with A on
            raw = S.raw_signals(r.idea, mk.tf[tf]["F"], True)
            kept = raw[tr0.j.to_numpy()] == tr0.side.to_numpy()
        R = ((tr0.side * (tr0.exit - tr0.entry) - cost_pts) / tr0.risk).to_numpy()
        u = ((tr0.side * (tr0.exit - tr0.entry) - cost_pts) * usd).to_numpy()
        p1 = (tr0.entry_day < lc.lab_periods()[0][2]).to_numpy()
        for nm, m in (("kept", kept), ("removed", ~kept)):
            for pn, pm in (("p1", p1), ("p2+p3", ~p1)):
                mm = m & pm
                rows.append({"filter": f, "group": nm, "period": pn, "trades": int(mm.sum()),
                             "avg_R": float(R[mm].mean()) if mm.any() else np.nan, "usd": float(u[mm].sum())})
    return pd.DataFrame(rows)


def md(df, nd=3):
    """DataFrame -> markdown table (no tabulate in the venv)."""
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:,.{nd}f}"
        return str(x)
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join(f(x) for x in r) + " |")
    return "\n".join(lines)


# ------------------------------------------------------------------ slot-shuffle null
def cmd_shuffle(n, seed, sym="USATECHIDXUSD"):
    """n slot-shuffles of the whole span; every version recomputed; one row per shuffle appended to a csv."""
    import s1_luck as L
    base = load_base(sym)
    f = CACHE / f"shuffle_{sym}_{seed}.csv"
    done = len(pd.read_csv(f)) if f.exists() else 0
    for i in range(done, n):
        rng = np.random.default_rng([seed, i])
        g, _ = run_grid(L.shuffled_base(base, rng), COSTS[sym][0], verbose=False)
        row = {"seed": seed, "i": i, **L.shuffle_stats(g, DIMS, SIZES)}
        pd.DataFrame([row]).to_csv(f, mode="a", header=not f.exists(), index=False)
        log(f"shuffle {i + 1}/{n}", {k: round(v, 3) for k, v in row.items() if k.startswith(("max", "repick_max"))})



# ------------------------------------------------------------------ report
NICE = {"holy_grail": "Idea 12 - Raschke Holy Grail", "dna_ema_ha": "Idea 13 - Trader DNA 10/30 EMA + Heikin-Ashi",
        "dna_cci": "Idea 13b - Trader DNA CCI sister", "chew_50ema": "Idea 14 - Chew 50 EMA two-touch + engulfing",
        "raschke_anti": "Idea 15 - Raschke Anti", "hoffman_irb": "Idea 16 - Hoffman inventory retracement bar"}


def describe(r):
    t = M.TARGETS[int(r.target)]
    return (f"{S.TFS[int(r.tf)]}-minute bars; idea switch A {'on' if r.A else 'off'}; higher-timeframe bias "
            f"{'on' if r.htf else 'off'}; cash-session filter {'on' if r.sess else 'off'}; target "
            f"{'none' if t == 0 else f'{t:g}R'}; stop {M.STOP_NAMES[int(r.stop)]}; break-even at 1R "
            f"{'on' if r.be else 'off'}; trailing {M.TRAILS[int(r.trail)]}; time stop "
            f"{'on (' + str(S.SPEC[r.idea][2]) + ' bars)' if r.tstop else 'off'}")


def prior_trials():
    t = pd.read_csv(LAB / "results" / "research_bots" / "TRIALS.csv")
    return int((t.bot != "R3-S1").sum())


def shuffle_sims(sym="USATECHIDXUSD"):
    fs = sorted(CACHE.glob(f"shuffle_{sym}_*.csv"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else None


def holdout_ok(pr):
    q = lambda c, p, k: float(pr[(pr.cost == c) & (pr.period == p)][k].iloc[0])
    return all(q("real", p, "sharpe") >= 0.5 and q("real", p, "sum_pct") > 0 and q("0.02%", p, "sum_pct") > 0
               for p in ("p2", "p3"))


def cmd_report():
    import s1_luck as L
    gN = pd.read_parquet(CACHE / "grid_USATECHIDXUSD.parquet")
    gS = pd.read_parquet(CACHE / "grid_USA500IDXUSD.parquet")
    gR = pd.read_parquet(CACHE / "grid_RW.parquet")
    pk, ptf, cnt = picks(gN)
    pkS, _, cntS = picks(gS)
    pkR, _, cntR = picks(gR)
    OUT.mkdir(parents=True, exist_ok=True)
    keep = ["idea", *DIMS, "robust_p1", "p1_sh_real", "p2_sh_real", "p3_sh_real", "p23_sh_real", "p1_trades",
            "p2_trades", "p3_trades", "p1_sum_real", "p2_sum_real", "p3_sum_real", "p2_sum_hi", "p3_sum_hi"]
    pk[keep].to_csv(OUT / "picks_nasdaq.csv", index=False)
    ptf[keep].to_csv(OUT / "best_per_bar_size_nasdaq.csv", index=False)
    cnt.to_csv(OUT / "version_counts_nasdaq.csv", index=False)
    pkS[keep].to_csv(OUT / "picks_sp500_own_info_only.csv", index=False)
    pkR[keep].to_csv(OUT / "random_walk_picks.csv", index=False)
    cntR.to_csv(OUT / "random_walk_counts.csv", index=False)
    n_trials = len(gN) + prior_trials()
    sd_p1 = float(gN.p1_sh_real.std())
    sims = shuffle_sims()
    baseN, baseS = load_base("USATECHIDXUSD"), load_base("USA500IDXUSD")
    mkN, mkS = S.Market(baseN), S.Market(baseS)
    score = []
    for _, r in pk.iterrows():
        idea = r.idea
        od = OUT / idea
        od.mkdir(exist_ok=True)
        book, s, tr = run_version(baseN, mkN, r)
        pr = period_rows(book, tr, 1.12)
        _, _, trT = run_version(baseN, mkN, r, through=False)
        prT = period_rows(book, trT, 1.12)
        dreal = M.daily_pnl(book, tr, cost_pts=1.12)
        Rr = ((tr.side * (tr.exit - tr.entry) - 1.12) / tr.risk).to_numpy()
        yr = lc.per_year(book.sess_dates, dreal, tr.entry_day.to_numpy(), Rr)
        rep, usd = dollars(tr, 1.12, 2.0)
        fs = filter_split(baseN, mkN, r, 1.12, 2.0)
        p2s = lc.lab_periods()[1][1]
        oos = (tr.entry_day >= p2s).to_numpy()
        tt_all, tt_oos = lc.ttest_R(Rr, n_trials), lc.ttest_R(Rr[oos], n_trials)
        mc = lc.trade_order_mc(usd, n=10000, seed=1)
        per = periods_of(book.sess_dates)
        x = dreal[per == 0]
        from scipy.stats import kurtosis, skew
        dsr, sr0 = L.deflated_sharpe(float(r.p1_sh_real), int(len(x)), n_trials, sd_p1, float(skew(x)),
                                     float(kurtosis(x, fisher=False)))
        bookS, _, trS = run_version(baseS, mkS, r)
        prS = period_rows(bookS, trS, 0.75)
        repS, _ = dollars(trS, 0.75, 5.0)
        bh = buy_hold(book)
        screen = r.p1_sh_real >= 0.3 and r.p1_trades >= 30
        hold = holdout_ok(pr)
        luck = {}
        if sims is not None:
            n = len(sims)
            real = float(r.p23_sh_real)
            luck = {"shuffles": n, "p23_sharpe_real": real,
                    "familywise_p_all_versions": (1 + (sims.max_all >= real).sum()) / (1 + n),
                    "familywise_p_eligible_versions": (1 + (sims.max_eligible >= real).sum()) / (1 + n),
                    "repick_p_max_of_six": (1 + (sims.repick_max >= real).sum()) / (1 + n),
                    "repick_p_this_idea": (1 + (sims[f"repick_{idea}"] >= real).sum()) / (1 + n),
                    "shuffle_max_all_median": float(sims.max_all.median()),
                    "shuffle_repick_max_median": float(sims.repick_max.median())}
        if not screen:
            verdict = "DEAD at the p1 screen (Sharpe < 0.3 or < 30 trades)"
        elif not hold:
            verdict = "FAILS: not Sharpe >= 0.5 and profitable in both p2 and p3 (real cost and 0.02%)"
        elif not luck:
            verdict = "passes periods/costs; shuffle test pending"
        elif luck["familywise_p_all_versions"] > 0.05:
            verdict = f"FAILS the luck test (family-wise shuffle p = {luck['familywise_p_all_versions']:.3f} > 0.05)"
        else:
            verdict = "passes Nasdaq tests; confirmation markets next"
        summ = {"idea": idea, "version": name_of(r), "robust_p1": float(r.robust_p1), "verdict": verdict,
                "ttest_all": tt_all, "ttest_p2p3": tt_oos, "trade_order_mc_usd": mc,
                "deflated_sharpe_prob": dsr, "sharpe_expected_from_luck_p1": sr0, "n_trials": n_trials,
                "luck": luck, "buy_hold_sharpe": bh, "dollars_mnq": rep, "dollars_mes_sp500": repS,
                "exit_reasons": tr.reason.value_counts().to_dict()}
        json.dump(summ, open(od / "summary.json", "w"), indent=1, default=float)
        tr.to_csv(od / "trades_nasdaq_pick.csv", index=False)
        a = rep["all"]
        L_ = [f"# {NICE[idea]}: results (R3-S1, generated {dt.date.today().isoformat()})", "",
              f"Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. {len(gN[gN.idea == idea]):,} versions run on "
              "Nasdaq-100 (and the same on the S&P 500). The pick was made on p1 (Dec 2012 - Sep 2021) only.", "",
              f"**Verdict: {verdict}.**", "",
              f"**The p1 pick:** {describe(r)}.", f"Robust p1 score (Sharpe averaged with its grid neighbours): "
              f"{r.robust_p1:.2f}; its own p1 Sharpe {r.p1_sh_real:.2f}.", "",
              "## Plain words", "",
              f"- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): "
              f"{a['trades']} trades 2012-2026, total ${a['total']:,.0f}; p1 ${rep['p1']['total']:,.0f}, "
              f"p2 ${rep['p2']['total']:,.0f}, p3 ${rep['p3']['total']:,.0f}.",
              f"- Worst month ${a['worst_month']:,.0f}; worst drop ${a['max_dd']:,.0f}; longest losing streak "
              f"{a['longest_losing_streak']} trades; without the best 1% of trades ${a['without_top1pct']:,.0f}.",
              f"- Buys ${a['buys']['usd']:,.0f} ({a['buys']['trades']} trades), sells ${a['sells']['usd']:,.0f} "
              f"({a['sells']['trades']} trades).",
              f"- Simply holding the Nasdaq had a Sharpe of {bh['p1']:.2f} / {bh['p2']:.2f} / {bh['p3']:.2f} "
              "in p1 / p2 / p3.", "",
              "## Periods (daily Sharpe, sum of daily % pnl, trades, win rate, avg R)", "", md(pr), "",
              "## Touch variant (targets fill when price only touches the level)", "",
              md(prT[prT.cost == "real"]), "",
              "## Per year (real MNQ cost)", "", md(yr), "",
              "## Dollars per year, 1 MNQ", "",
              md(pd.DataFrame([{"year": k, "usd": v} for k, v in a["per_year"].items()]), 0), "",
              "## Buys vs sells by period ($, 1 MNQ)", "",
              md(pd.DataFrame([{"period": p, "buys_usd": rep[p]["buys"]["usd"], "buy_trades": rep[p]["buys"]["trades"],
                                "sells_usd": rep[p]["sells"]["usd"], "sell_trades": rep[p]["sells"]["trades"]}
                               for p in ("p1", "p2", "p3")]), 0), "",
              "## What the filters removed (CLAUDE.md item 6; trades of the filter-off run)", "",
              md(fs) if len(fs) else "No filter switched on in the pick.", "",
              "## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)", "",
              md(prS[prS.cost.isin(["real", "0.02%"])]), "",
              f"S&P dollars per 1 MES: total ${repS['all']['total']:,.0f}, p1 ${repS['p1']['total']:,.0f}, "
              f"p2 ${repS['p2']['total']:,.0f}, p3 ${repS['p3']['total']:,.0f}.", "",
              "## Luck tests", "",
              f"- t-test on R per trade (real cost), all trades: t = {tt_all['t']:.2f}, p = {tt_all['p']:.4f}, "
              f"Bonferroni x{n_trials:,} p = {tt_all['p_bonf']:.3f}; p2+p3 only: t = {tt_oos['t']:.2f}, "
              f"p = {tt_oos['p']:.4f}, Bonferroni p = {tt_oos['p_bonf']:.3f}.",
              f"- Deflated Sharpe (p1, {n_trials:,} trials incl. earlier TRIALS.csv rows): probability the true "
              f"Sharpe > 0 = {dsr:.3f}; luck alone would give a best p1 Sharpe of about {sr0:.2f}.",
              f"- Trade-order reshuffle (10,000) worst drop in $: median {mc['dd_median']:,.0f}, 95% "
              f"{mc['dd_p95']:,.0f}, worst {mc['dd_worst']:,.0f}; actual {mc['dd_real']:,.0f}.",
              (f"- Slot-shuffle null ({luck['shuffles']} shuffles, every one of {len(gN):,} versions re-run): real "
               f"p2+p3 Sharpe {luck['p23_sharpe_real']:.2f}; family-wise p (max over all versions) = "
               f"{luck['familywise_p_all_versions']:.3f} (shuffle max median {luck['shuffle_max_all_median']:.2f}); "
               f"over versions with 30+ p1 trades p = {luck['familywise_p_eligible_versions']:.3f}; re-pick null "
               f"(p1 pick re-made in every shuffle, max of the six ideas) p = {luck['repick_p_max_of_six']:.3f}, "
               f"this idea alone p = {luck['repick_p_this_idea']:.3f}." if luck else "- Slot-shuffle: pending."),
              "", "## Exit reasons", "", md(pd.DataFrame([tr.reason.value_counts().to_dict()]), 0), "",
              "## Versions", "",
              md(cnt[cnt.idea == idea].drop(columns="idea")), "",
              "Best robust version per bar size (information only; the pick is the best over all bar sizes):", "",
              md(ptf[ptf.idea == idea][keep[1:]], 2), ""]
        (od / "RESULTS.md").write_text("\n".join(L_))
        q = lambda c, p: float(pr[(pr.cost == c) & (pr.period == p)].sharpe.iloc[0])
        score.append({"idea": NICE[idea], "pick": describe(r), "p1_sharpe": q("real", "p1"),
                      "p2_sharpe": q("real", "p2"), "p3_sharpe": q("real", "p3"),
                      "usd_per_year": a["total"] / ((book.sess_dates[-1] - book.sess_dates[0]) / 365.25),
                      "p1_usd": rep["p1"]["total"], "p2_usd": rep["p2"]["total"], "p3_usd": rep["p3"]["total"],
                      "buys_usd": a["buys"]["usd"], "sells_usd": a["sells"]["usd"],
                      "sp500_p2_sh": float(prS[(prS.cost == "real") & (prS.period == "p2")].sharpe.iloc[0]),
                      "sp500_p3_sh": float(prS[(prS.cost == "real") & (prS.period == "p3")].sharpe.iloc[0]),
                      "fw_p": luck.get("familywise_p_all_versions", np.nan),
                      "repick_p": luck.get("repick_p_max_of_six", np.nan), "dsr": dsr, "verdict": verdict})
        log(idea, verdict)
    sc = pd.DataFrame(score)
    sc.to_csv(OUT / "scoreboard.csv", index=False)
    print(sc.drop(columns="pick").round(3).to_string())



def cmd_trials():
    """Append one TRIALS.csv row per version (bot R3-S1) in a single write; refuses to log twice."""
    import csv
    import io
    f = LAB / "results" / "research_bots" / "TRIALS.csv"
    if (pd.read_csv(f).bot == "R3-S1").any():
        raise SystemExit("R3-S1 rows already in TRIALS.csv")
    g = pd.read_parquet(CACHE / "grid_USATECHIDXUSD.parquet")
    buf = io.StringIO()
    w = csv.writer(buf)
    win = "USATECHIDXUSD all periods, pick on p1 only; same version also on USA500IDXUSD; 2012-12..2026-11-06"
    today = dt.date.today().isoformat()
    for r in g.itertuples(index=False):
        nm = name_of(r)
        w.writerow(["R3-S1", r.idea, nm.split("|", 1)[1], win, today])
    with open(f, "a", newline="") as fh:
        fh.write(buf.getvalue())
    log("logged", len(g), "versions")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "base":
        b = load_base(sys.argv[2]); log(sys.argv[2], len(b))
    elif cmd == "grid":
        cmd_grid(sys.argv[2])
    elif cmd == "rwgrid":
        cmd_rwgrid()
    elif cmd == "shuffle":
        cmd_shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd in ("report", "luck", "confirm", "trials"):
        globals()["cmd_" + cmd](*sys.argv[2:])
    else:
        raise SystemExit(__doc__)
