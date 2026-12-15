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
import bars as B      # noqa: E402
import signals as S   # noqa: E402
import sim as M       # noqa: E402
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


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "base":
        b = load_base(sys.argv[2]); log(sys.argv[2], len(b))
    elif cmd == "grid":
        cmd_grid(sys.argv[2])
    elif cmd == "rwgrid":
        cmd_rwgrid()
    else:
        raise SystemExit(__doc__)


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
