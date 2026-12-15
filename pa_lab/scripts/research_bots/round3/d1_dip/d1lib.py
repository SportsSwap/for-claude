"""R3-D1 shared helpers: data loading, running many versions, metrics, dollar reports, TRIALS logging."""
import csv
import datetime as dt
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(LAB / "scripts")); sys.path.insert(0, str(LAB))
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round3" / "d1_dip"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO = LAB / "data" / "yahoo"
LAST_DAY = pd.Timestamp("2026-11-06")
BOT = "R3-D1"
MARKET = {"NQ": {"yahoo": "^NDX", "duka": "USATECHIDXUSD", "pts": 1.12, "usd": 2.0, "iv": ("^VXN", "^VIX")},
          "ES": {"yahoo": "^GSPC", "duka": "USA500IDXUSD", "pts": 0.75, "usd": 5.0, "iv": ("^VIX",)}}


# ------------------------------------------------------------------ data
def load_yahoo(sym, start=None, end=None):
    d = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    d = d[d.date <= LAST_DAY]
    if start is not None:
        d = d[d.date >= start]
    if end is not None:
        d = d[d.date <= end]
    d = d.dropna(subset=["open", "high", "low", "close"])
    d = d[(d.open > 0) & (d.high >= d.low)].reset_index(drop=True)
    d["high"] = d[["open", "high", "close"]].max(axis=1); d["low"] = d[["open", "low", "close"]].min(axis=1)
    return d[["date", "open", "high", "low", "close"]]


def implied_vol(dates, names):
    """Implied-vol close aligned to `dates` (forward filled); the first name wins where it exists."""
    out = pd.Series(np.nan, index=pd.DatetimeIndex(dates))
    for nm in names:
        f = YAHOO / f"{nm}.csv"
        if not f.exists():
            continue
        v = pd.read_csv(f, parse_dates=["date"])
        v = v[v.date <= LAST_DAY].dropna(subset=["close"]).set_index("date")["close"]
        al = v.reindex(out.index.union(v.index)).ffill().reindex(out.index)
        al[al.index < v.index[0]] = np.nan
        out = out.fillna(al)
    return out.to_numpy()


def random_walk_daily(n, seed=0, sigma=12.0, gap=4.0, start=10000.0):
    """Driftless ARITHMETIC daily bars in index points (so points pnl has exactly zero expectation): a gap and an
    open->close move each normal; high/low beyond open/close by a half-normal amount."""
    rng = np.random.default_rng(seed)
    g, mv = rng.standard_normal(n) * gap, rng.standard_normal(n) * sigma
    c = start + np.cumsum(g + mv); o = c - mv
    h = np.maximum(o, c) + np.abs(rng.standard_normal(n)) * sigma * 0.4
    l = np.minimum(o, c) - np.abs(rng.standard_normal(n)) * sigma * 0.4
    return pd.DataFrame({"date": pd.bdate_range("1995-01-02", periods=n), "open": o, "high": h, "low": l, "close": c})


# ------------------------------------------------------------------ metrics
def metrics(tr, day_mask, pct_cost=0.0, pts_cost=0.0):
    """Stats of trades entered on days inside day_mask; daily % pnl booked on exit day over the window days."""
    day_mask = np.asarray(day_mask, bool)
    t = tr[day_mask[tr["i_in"].to_numpy(np.int64)]] if len(tr) else tr
    net = dc.net_pct(t, pct_cost=pct_cost, pts_cost=pts_cost) if len(t) else np.zeros(0)
    daily = dc.book(t, net, len(day_mask))[day_mask] if len(t) else np.zeros(int(day_mask.sum()))
    r = (t["pts"].to_numpy(float) / t["atr"].to_numpy(float)) if len(t) else np.zeros(0)
    return {"trades": int(len(t)), "win": float((net > 0).mean()) if len(t) else np.nan,
            "avg_pct": float(net.mean()) if len(t) else np.nan, "sum_pct": float(net.sum()),
            "sharpe": lc.sharpe(daily), "dd_pct": lc._dd(daily), "avg_R_gross": float(r.mean()) if len(t) else np.nan}


def eval_versions(F, vs, day_mask, pct_cost=0.0, pts_cost=0.0, path=None, keep_trades=False, extra_costs=()):
    """Metrics of every version (one row each); extra_costs = [(label, dict(pct_cost=..)|dict(pts_cost=..))]."""
    rows, trades, cache = [], {}, {}
    for p in vs:
        key = tuple((k, v) for k, v in p.items() if k not in ("H", "k", "R"))
        if key not in cache:
            cache[key] = ide.build(F, p)
        tr = ide.run_version(F, p, path=path, built=cache[key])
        row = {"version": ide.vname(p), **p, **metrics(tr, day_mask, pct_cost=pct_cost, pts_cost=pts_cost)}
        for lab, cst in extra_costs:
            m = metrics(tr, day_mask, **cst)
            row[f"sum_pct_{lab}"] = m["sum_pct"]; row[f"sharpe_{lab}"] = m["sharpe"]
        rows.append(row)
        if keep_trades:
            trades[ide.vname(p)] = tr
    df = pd.DataFrame(rows)
    return (df, trades) if keep_trades else df


# ------------------------------------------------------------------ dollars
def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollar_report(usd, exit_dates, units=None):
    """1-contract dollars per position: per year, worst month, worst drop, longest losing streak, without the best
    1% of trades; per unit too when units are given."""
    usd = np.asarray(usd, float)
    ed = pd.to_datetime(pd.Series(exit_dates))
    yr = pd.Series(usd).groupby(ed.dt.year.to_numpy()).sum()
    mo = pd.Series(usd).groupby((ed.dt.year * 100 + ed.dt.month).to_numpy()).sum()
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max()) if len(usd) else 0.0
    ntop = math.ceil(0.01 * len(usd))
    srt = np.sort(usd)
    out = {"trades": int(len(usd)), "total": float(usd.sum()), "per_year": {int(k): float(v) for k, v in yr.items()},
           "avg_per_year": float(usd.sum() / max(1e-9, len(yr))) if len(yr) else 0.0,
           "worst_month": float(mo.min()) if len(mo) else 0.0, "losing_months_share": float((mo < 0).mean()) if len(mo) else 0.0,
           "max_drop": dd, "longest_losing_streak": _streak(usd),
           "without_top1pct": float(srt[:len(srt) - ntop].sum()) if len(srt) else 0.0,
           "win": float((usd > 0).mean()) if len(usd) else float("nan")}
    if units is not None and len(usd):
        out["units_total"] = float(np.sum(units)); out["usd_per_unit"] = float(usd.sum() / np.sum(units))
    return out


# ------------------------------------------------------------------ logging
def log_trials(rows):
    """rows: [(idea, version, window)] appended in ONE write (other testers append too)."""
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())


def md(df, digits=3):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[cc].iloc[i]) for cc in cols) + " |" for i in range(len(df))])
