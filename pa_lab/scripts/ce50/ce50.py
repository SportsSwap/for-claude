"""CE50 opening-range backtest (results/ce50/DECLARATION.md).

    python scripts/ce50/ce50.py run         # 36 versions x NQ, ES -> results/ce50/{all_versions.csv, trades_*.csv.gz, summary.md}
    python scripts/ce50/ce50.py test        # slot-shuffle null (300) for the video's pick and its filter-none twin
    python scripts/ce50/ce50.py synthetic   # everything on random-walk bars: there must be no edge

`run` and `test` read minutes through noise_band_qqq.load_minutes (which may need the lab's unlock to be set by the
person running it); both cut the data at 6 Nov 2026 23:59 New York.
"""
import argparse
import datetime as dt
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import lab_checks as lc  # noqa: E402

OUT = ROOT / "results" / "ce50"
NY = "America/New_York"
TICK = 0.25
END = "2026-11-07"                       # exclusive: the last day read is Fri 6 Nov 2026
EPOCH = 719163                           # date(1970, 1, 1).toordinal()

# minute slots: 0 = 08:00 ... 480 = 16:00 (bars named by their start minute)
NSLOT = 481
S_OPEN, S_SIG = 90, 92                   # 09:30, 09:32
STARTS = {"08:00": 0, "08:30": 30, "09:00": 60}
STOPS = ["trail", "hold"]
OUTS = {"15:00": 420, "15:30": 450, "16:00": 480}
FILTERS = ["none", "outside"]
GRID = {"start": list(STARTS), "stop": STOPS, "out": list(OUTS), "filter": FILTERS}
CLASSES = ["outside", "inside_wick_poked_out", "inside_clean", "on_line"]
COSTS = (0.00005, 0.0002)
PICK = {"start": "08:30", "stop": "trail", "out": "16:00", "filter": "outside"}
TWIN = {**PICK, "filter": "none"}
P2_START = dt.date(2021, 10, 1).toordinal()
END_ORD = dt.date(2026, 11, 7).toordinal()


def bounds():
    d = lambda y, m, dd: dt.date(y, m, dd).toordinal()
    return lc.lab_periods() + [("2016-2022", d(2016, 1, 1), d(2023, 1, 1)), ("2023-2026", d(2023, 1, 1), END_ORD),
                               ("all", d(2012, 12, 1), END_ORD)]


# ------------------------------------------------------------------ data
def prepare(m, tick=TICK, end=END):
    """Cut at `end` (New York, exclusive) and put prices on the tick grid."""
    et = m["ts_event"].dt.tz_convert(NY)
    m = m[et < pd.Timestamp(end, tz=NY)].copy()
    for c in ("open", "high", "low", "close"):
        m[c] = (m[c] / tick).round() * tick
    return m.reset_index(drop=True)


class Grid:
    """Days x minute-slot (08:00..16:00 New York) arrays of 1-minute bars; NaN where a bar is missing."""

    def __init__(self, m):
        loc = m["ts_event"].dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
        dayn = loc.astype("datetime64[D]")
        slot = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64) - 480
        keep = (slot >= 0) & (slot < NSLOT)
        dn = dayn[keep].astype(np.int64) + EPOCH
        slot = slot[keep]
        order = np.lexsort((slot, dn))
        dn, slot = dn[order], slot[order]
        self.days, self.row = np.unique(dn, return_inverse=True)
        self.col = slot
        vals = {c: m[c].to_numpy(float)[keep][order] for c in ("open", "high", "low", "close")}
        self._fill(vals["open"], vals["high"], vals["low"], vals["close"])

    def _fill(self, o, h, l, c):
        shape = (len(self.days), NSLOT)
        self.O, self.H, self.L, self.C = (np.full(shape, np.nan) for _ in range(4))
        for A, v in ((self.O, o), (self.H, h), (self.L, l), (self.C, c)):
            A[self.row, self.col] = v

    def flat(self):
        return self.O[self.row, self.col], self.H[self.row, self.col], self.L[self.row, self.col], self.C[self.row, self.col]

    def with_prices(self, o, h, l, c):
        g = object.__new__(Grid)
        g.days, g.row, g.col = self.days, self.row, self.col
        g._fill(o, h, l, c)
        return g


def range_of(g, start):
    """Range high, low and middle per day (bars from `start` to 09:29 inclusive)."""
    rs = STARTS[start]
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            hi = np.nanmax(g.H[:, rs:S_OPEN], axis=1); lo = np.nanmin(g.L[:, rs:S_OPEN], axis=1)
    return hi, lo, (hi + lo) / 2


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(O, H, L, C, rs, trail, ex, filt, tick):
    """Per day: traded, side, entry, stop0, exit, exit slot, class, range hi, range lo, how (1 stop, 2 time), last stop."""
    D = O.shape[0]
    out = np.full((D, 11), np.nan)
    nb = (NSLOT - S_OPEN + 14) // 15
    bh = np.empty(nb); bl = np.empty(nb)
    for d in range(D):
        out[d, 0] = 0.0
        hi = -np.inf; lo = np.inf
        for s in range(rs, S_OPEN):
            if not np.isnan(H[d, s]):
                hi = max(hi, H[d, s]); lo = min(lo, L[d, s])
        sc = C[d, S_SIG]
        if hi == -np.inf or np.isnan(sc):
            continue
        mid = (hi + lo) / 2
        if sc > mid:
            side = 1
        elif sc < mid:
            side = -1
        else:
            continue
        ch = -np.inf; cl = np.inf
        for s in range(S_OPEN, S_SIG + 1):
            if not np.isnan(H[d, s]):
                ch = max(ch, H[d, s]); cl = min(cl, L[d, s])
        if side == 1:
            cls = 0 if sc > hi else (3 if sc == hi else (1 if ch > hi else 2))
            stop = lo - tick
        else:
            cls = 0 if sc < lo else (3 if sc == lo else (1 if cl < lo else 2))
            stop = hi + tick
        if filt and cls != 0:
            continue
        stop0 = stop
        # 15-minute bars from 09:30 (bin j = slots 90+15j .. 104+15j)
        for j in range(nb):
            bh[j] = np.nan; bl[j] = np.nan
        for s in range(S_OPEN, NSLOT):
            if not np.isnan(H[d, s]):
                j = (s - S_OPEN) // 15
                if np.isnan(bh[j]) or H[d, s] > bh[j]:
                    bh[j] = H[d, s]
                if np.isnan(bl[j]) or L[d, s] < bl[j]:
                    bl[j] = L[d, s]
        ex_px = np.nan; ex_s = -1; how = 0
        lastc = sc; lasts = S_SIG
        for s in range(S_SIG + 1, ex + 1):
            if not np.isnan(O[d, s]):
                if side == 1:
                    if O[d, s] <= stop:
                        ex_px = O[d, s]; how = 1
                    elif L[d, s] <= stop:
                        ex_px = stop; how = 1
                else:
                    if O[d, s] >= stop:
                        ex_px = O[d, s]; how = 1
                    elif H[d, s] >= stop:
                        ex_px = stop; how = 1
                if how == 1:
                    ex_s = s
                    break
                lastc = C[d, s]; lasts = s
                if s == ex:
                    ex_px = C[d, s]; ex_s = s; how = 2
                    break
            # a 15-minute bar ends at this minute's close: the swing one bar back is now known (next bar on)
            if trail and (s - S_OPEN) % 15 == 14:
                m = (s - S_OPEN) // 15
                if m >= 2:
                    j = m - 1
                    if side == 1:
                        if bl[j] < bl[j - 1] and bl[j] < bl[j + 1] and bl[j] - tick > stop:
                            stop = bl[j] - tick
                    else:
                        if bh[j] > bh[j - 1] and bh[j] > bh[j + 1] and bh[j] + tick < stop:
                            stop = bh[j] + tick
        if how == 0:                       # exit minute missing: the last close before it
            ex_px = lastc; ex_s = lasts; how = 2
        out[d, 0] = 1.0; out[d, 1] = side; out[d, 2] = sc; out[d, 3] = stop0; out[d, 4] = ex_px; out[d, 5] = ex_s
        out[d, 6] = cls; out[d, 7] = hi; out[d, 8] = lo; out[d, 9] = how; out[d, 10] = stop
    return out


def _raw(g, prm, tick=TICK):
    return _sim(g.O, g.H, g.L, g.C, STARTS[prm["start"]], prm["stop"] == "trail", OUTS[prm["out"]],
                prm["filter"] == "outside", tick)


def _slot_name(s):
    return f"{(480 + int(s)) // 60:02d}:{(480 + int(s)) % 60:02d}"


def simulate(g, start, stop, out, filt, tick=TICK):
    """One trade a day at most: DataFrame of trades (gross of costs)."""
    raw = _raw(g, {"start": start, "stop": stop, "out": out, "filter": filt}, tick)
    t = np.flatnonzero(raw[:, 0] == 1)
    r = raw[t]
    side = r[:, 1]
    risk = side * (r[:, 2] - r[:, 3])
    return pd.DataFrame({
        "date": [dt.date.fromordinal(int(x)).isoformat() for x in g.days[t]], "day": g.days[t],
        "side": np.where(side == 1, "long", "short"), "entry": r[:, 2], "stop0": r[:, 3], "exit": r[:, 4],
        "exit_time": [_slot_name(s) for s in r[:, 5]], "how": np.where(r[:, 9] == 1, "stop", "time"),
        "R": side * (r[:, 4] - r[:, 2]) / risk, "cls": [CLASSES[int(c)] for c in r[:, 6]],
        "range_hi": r[:, 7], "range_lo": r[:, 8], "stop_last": r[:, 10],
        "pnl_pct_gross": side * (r[:, 4] / r[:, 2] - 1) * 100, "di": t})


def run_version(g, prm, cost):
    """Trades with net pnl % and net R at `cost` (round trip, fraction of price), and the daily pnl % series."""
    tr = simulate(g, prm["start"], prm["stop"], prm["out"], prm["filter"])
    tr["pnl_pct"] = tr["pnl_pct_gross"] - cost * 100
    risk = (tr["entry"] - tr["stop0"]).abs()
    tr["R_net"] = tr["pnl_pct"] / 100 * tr["entry"] / risk
    pnl = np.zeros(len(g.days))
    pnl[tr["di"].to_numpy()] = tr["pnl_pct"].to_numpy()
    return tr, pnl


def daily_pnl_fast(g, prm, cost):
    raw = _raw(g, prm)
    pnl = np.zeros(len(g.days))
    t = raw[:, 0] == 1
    pnl[t] = (raw[t, 1] * (raw[t, 4] / raw[t, 2] - 1) - cost) * 100
    return pnl


# ------------------------------------------------------------------ versions and reports
def versions():
    names = list(GRID)
    for ix in itertools.product(*[range(len(v)) for v in GRID.values()]):
        yield ix, {n: GRID[n][i] for n, i in zip(names, ix)}


def vname(prm):
    return f"{prm['start']}/{prm['stop']}/{prm['out']}/{prm['filter']}"


def md(df, digits=2):
    """Plain markdown table."""
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else ("inf" if np.isinf(x) else f"{x:.{digits}f}")
        return str(x)
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for i in range(len(df)):
        lines.append("| " + " | ".join(f(df[c].iloc[i]) for c in cols) + " |")
    return "\n".join(lines)


PCOLS = ["period", "from", "to", "trades", "win", "avg_R", "sum_R", "pf", "dd_R", "sharpe", "sum_pct", "dd_pct"]


def market_results(g, market):
    """All 36 versions at both costs: (version rows, trades of every version, per-version tables)."""
    rows, trades, tabs = [], [], {}
    sh1 = {}
    for ix, prm in versions():
        tr, pnl0 = run_version(g, prm, COSTS[0])
        tr1, pnl1 = run_version(g, prm, COSTS[1])
        tr["R_net_stress"] = tr1["R_net"].to_numpy(); tr["pnl_pct_stress"] = tr1["pnl_pct"].to_numpy()
        pp0 = lc.per_period(g.days, pnl0, tr["day"], tr["R_net"], bounds())
        pp1 = lc.per_period(g.days, pnl1, tr["day"], tr["R_net_stress"], bounds())
        tabs[vname(prm)] = (tr, pnl0, pnl1, pp0, pp1)
        row = {"market": market, "version": vname(prm), **prm}
        for _, p in pp0.iterrows():
            for c in ("trades", "win", "avg_R", "sum_R", "pf", "dd_R", "sharpe", "sum_pct"):
                row[f"{p.period}_{c}"] = p[c]
        for _, p in pp1.iterrows():
            for c in ("avg_R", "sharpe", "sum_pct"):
                row[f"{p.period}_{c}_stress"] = p[c]
        row["avg_R_gross_all"] = float(tr["R"].mean()) if len(tr) else np.nan
        sh1[ix] = row["p1_sharpe"]
        rows.append(row)
        trades.append(tr.drop(columns=["di", "day"]).assign(market=market, version=vname(prm), **prm))
    sc = lc.robust(sh1)
    for (ix, _), row in zip(versions(), rows):
        row["robust_p1"] = sc[ix]
    return pd.DataFrame(rows), pd.concat(trades, ignore_index=True), tabs


def holds_up(row, fam_p=None):
    """Declared bar: Sharpe >= 0.5 and positive in p2 and p3, positive at 0.02% (p2 and p3), shuffle p <= 0.05."""
    ok = all(row[f"{p}_sharpe"] >= 0.5 and row[f"{p}_sum_pct"] > 0 and row[f"{p}_sum_pct_stress"] > 0
             for p in ("p2", "p3"))
    if fam_p is None:
        return ("passes the period/cost part; shuffle test pending" if ok else "FAILS (period/cost part)")
    return "HOLDS UP" if ok and fam_p <= 0.05 else "does NOT hold up"


def market_report(g, market, vdf, tabs, nmc=10000, seed=1):
    L = [f"## {market}", ""]
    tr, pnl0, pnl1, pp0, pp1 = tabs[vname(PICK)]
    L += [f"### The video's pick {vname(PICK)} (cost 0.005% round trip)", "", md(pp0[PCOLS], 3), ""]
    L += ["At 0.02% (stress):", "", md(pp1[PCOLS], 3), ""]
    row = vdf[vdf.version == vname(PICK)].iloc[0]
    L += [f"Verdict so far: **{holds_up(row)}**", ""]
    yy = lc.per_year(g.days, pnl0, tr["day"], tr["R_net"])
    L += ["### Per year (the pick)", "", md(yy[PCOLS], 3), ""]
    # grid
    gcols = ["version", "robust_p1", "p1_sharpe", "p2_sharpe", "p3_sharpe", "p1_avg_R", "p2_avg_R", "p3_avg_R",
             "all_trades", "all_avg_R", "all_sharpe_stress"]
    L += ["### All 36 versions (Sharpe and avg R net of 0.005%; last column at 0.02%)", "",
          md(vdf[gcols].sort_values("robust_p1", ascending=False), 3), ""]
    rk = int((vdf["robust_p1"] > row["robust_p1"]).sum()) + 1
    L += [f"The pick's p1 robust score ranks {rk} of 36.", ""]
    for p in ("p1", "p2", "p3", "2016-2022", "2023-2026", "all"):
        L.append(f"- versions with positive Sharpe in {p}: {int((vdf[f'{p}_sharpe'] > 0).sum())} of 36"
                 f" (at 0.02%: {int((vdf[f'{p}_sharpe_stress'] > 0).sum())})")
    L.append("")
    # classes (the filter's removed trades)
    ttr = tabs[vname(TWIN)][0]
    crow = []
    for name, s, e in bounds():
        for c in CLASSES:
            x = ttr[(ttr.cls == c) & (ttr.day >= s) & (ttr.day < e)]["R_net"].to_numpy()
            crow.append({"period": name, "class": c, **lc.trade_stats(x)})
    L += [f"### Signal-candle classes in the filter-none twin {vname(TWIN)} (the outside filter keeps only 'outside')",
          "", md(pd.DataFrame(crow)[["period", "class", "trades", "win", "avg_R", "sum_R", "pf"]], 3), ""]
    arow = []
    for v, t in tabs.items():
        if v.endswith("/none"):
            arow.append({"version": v, **{c: t[0][t[0].cls == c]["R_net"].mean() for c in CLASSES},
                         **{f"n_{c}": int((t[0].cls == c).sum()) for c in CLASSES}})
    L += ["Avg R by class, all 18 filter-none versions, all periods:", "", md(pd.DataFrame(arow), 3), ""]
    # luck tests
    trow = []
    for v in (PICK, TWIN):
        t = tabs[vname(v)][0]
        for per, msk in (("all", np.ones(len(t), bool)), ("p2+p3", (t.day >= P2_START).to_numpy())):
            a = lc.ttest_R(t["R_net"].to_numpy()[msk], 10); b = lc.ttest_R(t["R_net"].to_numpy()[msk], 36)
            trow.append({"version": vname(v), "period": per, "trades": a["n"], "avg_R": t["R_net"][msk].mean(),
                         "t": a["t"], "p": a["p"], "p_x10": a["p_bonf"], "p_x36": b["p_bonf"]})
    L += ["### t-test on R per trade (net 0.005%), Bonferroni x10 (the video's filters) and x36 (versions)", "",
          md(pd.DataFrame(trow), 4), ""]
    mc = lc.trade_order_mc(tr["R_net"].to_numpy(), n=nmc, seed=seed)
    L += [f"### Trade-order reshuffle ({nmc:,}) of the pick, max drawdown in R", "",
          md(pd.DataFrame([mc]), 1), ""]
    return "\n".join(L), mc


# ------------------------------------------------------------------ slot-shuffle null
def shuffle_stats(grids, picks, nshuf, seed=20221001, tick=TICK, log=print):
    """Sharpe on p2+p3 of each (market, prm) pick, real and on nshuf slot-shuffled copies of the later periods."""
    real = np.array([lc.sharpe(daily_pnl_fast(grids[mk], prm, COSTS[0])[grids[mk].days >= P2_START])
                     for mk, prm in picks])
    rng = np.random.default_rng(seed)
    sims = np.zeros((nshuf, len(picks)))
    flats = {mk: g.flat() for mk, g in grids.items()}
    for i in range(nshuf):
        for mk, g in grids.items():
            o, h, l, c = flats[mk]
            dayv = g.days[g.row]
            start = int(np.searchsorted(dayv, P2_START))
            o2, h2, l2, c2 = lc.slot_shuffle(o, h, l, c, dayv, g.col, start, rng)
            o2, h2, l2, c2 = ((x / tick).round() * tick for x in (o2, h2, l2, c2))
            h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
            g2 = g.with_prices(o2, h2, l2, c2)
            for j, (pm, prm) in enumerate(picks):
                if pm == mk:
                    sims[i, j] = lc.sharpe(daily_pnl_fast(g2, prm, COSTS[0])[g2.days >= P2_START])
        if (i + 1) % 50 == 0:
            log(f"  shuffles {i + 1}/{nshuf}")
    single, fam = lc.familywise_p(real, sims)
    return pd.DataFrame({"market": [mk for mk, _ in picks], "version": [vname(p) for _, p in picks],
                         "p2p3_sharpe_real": real, "shuffle_median": np.median(sims, axis=0),
                         "shuffle_p95": np.percentile(sims, 95, axis=0), "single_p": single, "familywise_p": fam})


# ------------------------------------------------------------------ commands
def load(market):
    import noise_band_qqq as nb
    return prepare(nb.load_minutes(market))


def do_run(grids, outdir, nmc=10000, title="CE50 opening range: results"):
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    allv, parts = [], [f"# {title}", "",
                       f"Generated {dt.date.today().isoformat()} by scripts/ce50/ce50.py. Rules: results/ce50/DECLARATION.md. "
                       "R and pnl are net of 0.005% a round trip unless marked 0.02% (stress). Sharpe from daily pnl % "
                       "(all days with bars, zero on no-trade days), sqrt(252). Drawdowns are additive.", ""]
    for mk, g in grids.items():
        vdf, trades, tabs = market_results(g, mk)
        allv.append(vdf)
        trades.to_csv(outdir / f"trades_{mk}.csv.gz", index=False)
        text, _ = market_report(g, mk, vdf, tabs, nmc=nmc)
        parts.append(text)
        print(f"{time.time() - t0:6.1f}s {mk}: {len(g.days)} days, 36 versions", flush=True)
    vdf = pd.concat(allv, ignore_index=True)
    vdf.to_csv(outdir / "all_versions.csv", index=False)
    (outdir / "summary.md").write_text("\n".join(parts) + "\n")
    return vdf


def do_test(grids, outdir, nshuf=300):
    picks = [(mk, p) for mk in grids for p in (PICK, TWIN)]
    t0 = time.time()
    res = shuffle_stats(grids, picks, nshuf)
    vpath = outdir / "all_versions.csv"
    if vpath.exists():
        v = pd.read_csv(vpath)
        res["verdict"] = [holds_up(v[(v.market == r.market) & (v.version == r.version)].iloc[0], r.familywise_p)
                          if ((v.market == r.market) & (v.version == r.version)).any() else "" for r in res.itertuples()]
    outdir.mkdir(parents=True, exist_ok=True)
    res.to_csv(outdir / "shuffle_test.csv", index=False)
    txt = (f"# CE50 slot-shuffle test ({nshuf} shuffles of periods 2+3, round 7's null)\n\n"
           "Statistic: daily Sharpe over p2+p3 at 0.005% cost. Family-wise p = max over all listed picks.\n\n"
           + md(res, 3) + "\n")
    (outdir / "shuffle_test.md").write_text(txt)
    print(txt)
    print(f"{time.time() - t0:.0f}s")
    return res


def do_synthetic(n_days=3000, nshuf=100, nmc=10000, outdir=OUT / "synthetic"):
    t0 = time.time()
    grids = {}
    for name, seed in (("RW1", 11), ("RW2", 12)):
        grids[name] = Grid(prepare(lc.random_walk_bars(n_days, seed=seed, start="2015-01-01")))
    print(f"{time.time() - t0:.1f}s built {n_days} random-walk days x 2", flush=True)
    vdf = do_run(grids, outdir, nmc=nmc, title="CE50 on RANDOM-WALK bars (simulator check: there must be no edge)")
    print(f"{time.time() - t0:.1f}s run done", flush=True)
    show = vdf[["market", "version", "all_trades", "avg_R_gross_all", "all_avg_R", "all_avg_R_stress", "all_sharpe",
                "p1_sharpe", "p2_sharpe", "p3_sharpe"]]
    pd.set_option("display.width", 200)
    print(show.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    for mk in grids:
        s = vdf[vdf.market == mk]
        print(f"{mk}: mean over versions avg R gross {s.avg_R_gross_all.mean():+.4f}, net {s.all_avg_R.mean():+.4f}; "
              f"versions with positive all-period Sharpe {int((s.all_sharpe > 0).sum())}/36")
    tr = pd.concat([pd.read_csv(outdir / f"trades_{mk}.csv.gz") for mk in grids])
    for (mk, v), x in tr[tr.version.isin([vname(PICK), vname(TWIN)])].groupby(["market", "version"])["R"]:
        tt = lc.ttest_R(x.to_numpy())
        print(f"{mk} {v}: gross R per trade {x.mean():+.4f} over {len(x)} trades, t={tt['t']:+.2f}, p={tt['p']:.3f}")
    res = do_test(grids, outdir, nshuf=nshuf)
    print(f"{time.time() - t0:.1f}s total")
    return vdf, res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "test", "synthetic"])
    ap.add_argument("--nshuf", type=int, default=None)
    ap.add_argument("--days", type=int, default=3000)
    ap.add_argument("--nmc", type=int, default=10000)
    a = ap.parse_args(argv)
    if a.cmd == "synthetic":
        do_synthetic(a.days, nshuf=a.nshuf or 100, nmc=a.nmc)
        return
    grids = {mk: Grid(load(mk)) for mk in ("NQ", "ES")}
    if a.cmd == "run":
        do_run(grids, OUT, nmc=a.nmc)
    else:
        do_test(grids, OUT, nshuf=a.nshuf or 300)


if __name__ == "__main__":
    main()
