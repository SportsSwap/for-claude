"""Bot B stage 1: the daily screen on Yahoo daily bars 1993-2012 (results/research_bots/bot_b/COMMON_RULES.md).

    python -I scripts/research_bots/bot_b/screen_daily.py run IDEA [IDEA ...]   # writes <idea>/daily_screen.md, logs TRIALS.csv
    python -I scripts/research_bots/bot_b/screen_daily.py synthetic             # random-walk daily bars: no edge may appear
"""
import argparse
import csv
import datetime as dt
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "scripts"))
import levels as lv  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = ROOT / "results" / "research_bots" / "bot_b"
TRIALS = ROOT / "results" / "research_bots" / "TRIALS.csv"
YAHOO = ROOT / "data" / "yahoo"
END = "2012-11-30"
MARKETS = {"QQQ": "1999-03-10", "SPY": "1993-01-29", "^NDX": "1993-01-04", "^GSPC": "1993-01-04"}
COSTS = (0.0002, 0.00005)

# idea -> (grid {name: values}, main version, order function(o, h, l, c, at, pre, **prm))
IDEAS = {
    "turtle_soup": ({"N": [10, 20], "R": [1.0, 2.0, 3.0], "H": [1, 5]}, {"N": 20, "R": 2.0, "H": 5},
                    lambda o, h, l, c, at, pre, wk, **p: lv.orders_turtle_soup(o, h, l, c, at, **p)),
    "nr7_bracket": ({"setup": ["NR7", "IDNR4"], "stop": ["opp", "mid"], "exit": ["c1", "c3", "t2"]},
                    {"setup": "NR7", "stop": "opp", "exit": "c1"},
                    lambda o, h, l, c, at, pre, wk, **p: lv.orders_nr(o, h, l, c, at, **p)),
    "oops": ({"g": [0.0, 0.25], "k": [0.5, 1.0], "exit": ["close", "fill"]}, {"g": 0.0, "k": 1.0, "exit": "close"},
             lambda o, h, l, c, at, pre, wk, **p: lv.orders_oops(o, h, l, c, at, pre, **p)),
    "pdhl_fade": ({"b": [0.0, 0.25], "s": [0.5, 1.0], "target": ["pc", "1R"]}, {"b": 0.0, "s": 0.5, "target": "pc"},
                  lambda o, h, l, c, at, pre, wk, **p: lv.orders_pdhl(o, h, l, c, at, **p)),
    "fvg_reference": ({"v": ["lab"]}, {"v": "lab"}, lambda o, h, l, c, at, pre, wk, **p: lv.orders_fvg(o, h, l, c, at)),
    "pdhl_break": ({"b": [0.0, 0.1], "s": [0.5, 1.0], "exit": ["close", "t2"]}, {"b": 0.0, "s": 0.5, "exit": "close"},
                   lambda o, h, l, c, at, pre, wk, **p: lv.orders_pdhl_break(o, h, l, c, at, **p)),
    "week_nr": ({"setup": ["NR4w", "inside"], "stop": ["opp", "mid"], "exit": ["fri", "t2"]},
                {"setup": "NR4w", "stop": "opp", "exit": "fri"},
                lambda o, h, l, c, at, pre, wk, **p: lv.orders_week_nr(o, h, l, c, wk, **p)),
}


def versions(idea):
    grid = IDEAS[idea][0]
    names = list(grid)
    for ix in itertools.product(*[range(len(v)) for v in grid.values()]):
        yield ix, {k: grid[k][i] for k, i in zip(names, ix)}


def vname(prm):
    return ",".join(f"{k}={v}" for k, v in prm.items())


def load_daily(sym, start, end=END):
    d = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    d = d[(d.date >= start) & (d.date <= end)].dropna(subset=["open", "high", "low", "close"])
    d = d[(d.high >= d.low) & (d.open > 0)].reset_index(drop=True)
    d["high"] = d[["open", "high", "close"]].max(axis=1); d["low"] = d[["open", "low", "close"]].min(axis=1)
    return d


def run_version(d, idea, prm, cost, pre=None, mode="path"):
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    at = lv.atr_before(h, l, c)
    pre = o if pre is None else pre
    dts = pd.to_datetime(d["date"])
    wk = (dts - pd.to_timedelta(dts.dt.day_of_week, unit="D")).dt.strftime("%Y%m%d").astype(int).to_numpy()
    orders = IDEAS[idea][2](o, h, l, c, at, pre, wk, **{k: v for k, v in prm.items() if k != "v"})
    tr = lv.run_daily(o, h, l, c, orders, cost, mode)
    pnl = np.zeros(len(d))
    np.add.at(pnl, tr["exit_day"].to_numpy(int), tr["pnl_pct"].to_numpy())
    return tr, pnl


def summarize(d, tr, pnl):
    st = lc.trade_stats(tr["R_net"].to_numpy())
    yrs = len(d) / 252
    row = {"trades": st["trades"], "per_year": st["trades"] / yrs, "win": st["win"], "avg_R": st["avg_R"],
           "sum_pct": float(pnl.sum()), "sharpe": lc.sharpe(pnl), "dd_pct": lc._dd(pnl)}
    for nm, sd in (("buys", 1), ("sells", -1)):
        x = tr[tr.side == sd]
        row[f"{nm}_n"] = len(x); row[f"{nm}_sum_pct"] = float(x.pnl_pct.sum()); row[f"{nm}_avg_R"] = float(x.R_net.mean()) if len(x) else np.nan
    return row


def md(df, digits=3):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[cc].iloc[i]) for cc in cols) + " |" for i in range(len(df))])


def log_trials(idea, rows, window):
    new = not TRIALS.exists()
    with open(TRIALS, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["bot", "idea", "version", "data_window", "date"])
        for v in rows:
            w.writerow(["B", idea, v, window, dt.date.today().isoformat()])


def screen(idea, data, title_extra="", log=True):
    main = IDEAS[idea][1]
    rows = []
    for mk, d in data.items():
        for ix, prm in versions(idea):
            for cost, mode in ((COSTS[0], "path"), (COSTS[1], "path"), (COSTS[0], "conservative")):
                tr, pnl = run_version(d, idea, prm, cost, mode=mode)
                rows.append({"market": mk, "version": vname(prm), "cost_pct": cost * 100, "mode": mode, "main": prm == main,
                             **summarize(d, tr, pnl), "avg_R_gross": float(tr.R.mean()) if len(tr) else np.nan})
    df = pd.DataFrame(rows)
    real = df[(df.cost_pct == COSTS[0] * 100) & (df["mode"] == "path")]
    cons = df[(df.cost_pct == COSTS[0] * 100) & (df["mode"] == "conservative")]
    m = real[real.main].set_index("market")
    q = real[real.market == "QQQ"] if "QQQ" in data else real[real.market == list(data)[0]]
    nv = q.version.nunique()
    npos = int((q.sum_pct > 0).sum())
    lost = [mk for mk in m.index if mk in ("QQQ", "SPY", "RW1", "RW2") and m.loc[mk, "sum_pct"] <= 0]
    alive = not lost and npos * 2 >= nv
    verdict = ("SURVIVES the daily screen" if alive else
               "DIES at the daily screen (" + ("main version loses on " + ", ".join(lost) if lost else "")
               + ("; " if lost and npos * 2 < nv else "") + (f"only {npos} of {nv} versions positive on QQQ" if npos * 2 < nv else "") + ")")
    L = [f"# {idea}: daily screen{title_extra}", "",
         f"Generated {dt.date.today().isoformat()} by scripts/research_bots/bot_b/screen_daily.py. Rules: DECLARATION.md "
         "and ../COMMON_RULES.md. Yahoo daily bars to 2012-11-30; pnl % per trade net of cost, Sharpe from daily pnl "
         "(all days), drawdown additive in %. Fills: 'path' mode (addendum 2026-12-14 in COMMON_RULES.md).", "",
         f"**Verdict: {verdict}.** Main version {vname(main)}; versions positive on QQQ at 0.02%: {npos} of {nv}.", "",
         "## Main version at 0.02% a round trip", "",
         md(real[real.main][["market", "trades", "per_year", "win", "avg_R", "sum_pct", "sharpe", "dd_pct",
                             "buys_n", "buys_sum_pct", "sells_n", "sells_sum_pct"]]), "",
         "## All versions at 0.02% (and avg R gross of costs)", "",
         md(real[["market", "version", "trades", "win", "avg_R_gross", "avg_R", "sum_pct", "sharpe", "dd_pct",
                  "buys_sum_pct", "sells_sum_pct"]]), "",
         "## All versions at 0.005%", "",
         md(df[(df.cost_pct == COSTS[1] * 100) & (df["mode"] == "path")][["market", "version", "trades", "avg_R", "sum_pct", "sharpe"]]), "",
         "## All versions at 0.02%, fully pessimistic fills (the stop counts on the entry day even if the low came "
         "before the entry; shown only, not judged: on random walks it costs up to ~0.5R a trade)", "",
         md(cons[["market", "version", "trades", "avg_R_gross", "avg_R", "sum_pct", "sharpe"]]), ""]
    if log:
        log_trials(idea, [vname(p) for _, p in versions(idea)],
                   "daily screen Yahoo " + "/".join(f"{mk} {d.date.iloc[0].date()}..{d.date.iloc[-1].date()}" for mk, d in data.items()))
    return "\n".join(L), df, alive


def yahoo_data():
    return {mk: load_daily(mk, s) for mk, s in MARKETS.items() if (YAHOO / f"{mk}.csv").exists()}


def random_walk_daily(n_days, seed):
    m = lc.random_walk_bars(n_days, seed=seed, start="1995-01-02", session="rth")
    et = m.ts_event.dt.tz_convert(lc.NY)
    m = m[(et.dt.hour * 60 + et.dt.minute >= 570)]
    g = m.groupby(m.ts_event.dt.tz_convert(lc.NY).dt.date)
    d = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last()})
    d.index.name = "date"
    d = d.reset_index(); d["date"] = pd.to_datetime(d["date"])
    return d


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "synthetic"])
    ap.add_argument("ideas", nargs="*")
    ap.add_argument("--series", type=int, default=10)
    a = ap.parse_args(argv)
    if a.cmd == "synthetic":
        data = {f"RW{i + 1}": random_walk_daily(4000, 31 + i) for i in range(a.series)}
        parts = ["# Bot B daily screen on RANDOM-WALK bars (simulator check: no edge may appear)", ""]
        for idea in (a.ideas or list(IDEAS)):
            text, df, alive = screen(idea, data, " (random walk)", log=False)
            g = df[(df.cost_pct == COSTS[1] * 100) & (df["mode"] == "path")]
            gc = df[(df.cost_pct == COSTS[0] * 100) & (df["mode"] == "conservative")]
            parts.append(f"## {idea}: mean gross avg R over versions and series {g.avg_R_gross.mean():+.4f} "
                         f"(min {g.avg_R_gross.min():+.4f}, max {g.avg_R_gross.max():+.4f}); trades {int(g.trades.sum())}; "
                         f"pessimistic mode mean {gc.avg_R_gross.mean():+.4f}")
            g = g.assign(w=g.avg_R_gross * g.trades)
            pool = g.groupby("version").agg(trades=("trades", "sum"), w=("w", "sum"),
                                            series_positive=("avg_R_gross", lambda x: int((x > 0).sum())))
            pool["pooled_avg_R_gross"] = pool.w / pool.trades
            parts.append(md(pool.drop(columns="w").reset_index()))
            parts.append("")
            print(parts[-3], flush=True)
        name = "synthetic_daily.md" if not a.ideas else "synthetic_daily_" + "_".join(a.ideas) + ".md"
        (OUT / name).write_text("\n".join(parts) + "\n")
        return
    data = yahoo_data()
    print("markets:", {k: (str(v.date.iloc[0].date()), str(v.date.iloc[-1].date()), len(v)) for k, v in data.items()})
    for idea in a.ideas:
        text, df, alive = screen(idea, data)
        (OUT / idea).mkdir(parents=True, exist_ok=True)
        (OUT / idea / "daily_screen.md").write_text(text + "\n")
        df.to_csv(OUT / idea / "daily_screen.csv", index=False)
        print(text.split("\n")[4], flush=True)


if __name__ == "__main__":
    main()
