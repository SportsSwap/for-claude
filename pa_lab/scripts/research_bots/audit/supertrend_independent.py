"""Auditor's independent re-implementation of the Supertrend Day Trade (written from the rule text only,
without importing or reading the lab's strategy_search code).

Rule (as given to the auditor, 2026-12-14):
  15-minute bars of each market's cash session. Supertrend(ATR 10 Wilder, x3) flips at a bar close.
  BUY on a flip up when the close is above the 200-period EMA of 15-minute closes; SELL short on a flip down when
  below it. Enter at that bar's close. Stop 1 x ATR(14) from entry (fills at the stop on a touch, or at the bar's
  open if it gaps through). The opposite flip closes the trade and reverses (if the EMA side and time allow).
  New trades only on bars starting in the first 4h15m of the session. Everything closed at the session close.
  Indicators run continuously across days on the session's 15-minute bars.

Run:  LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/audit/supertrend_independent.py --market NQ
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]           # .../pa_lab
OUT = ROOT / "results" / "research_bots" / "audit"
LAST_DAY = dt.date(2026, 11, 6)                       # never read past this (fresh holdout)

MARKETS = {  # name: (Dukascopy symbol, time zone, session start, session end)
    "NQ": ("USATECHIDXUSD", "America/New_York", "09:30", "16:00"),
    "ES": ("USA500IDXUSD", "America/New_York", "09:30", "16:00"),
    "RTY": ("USSC2000IDXUSD", "America/New_York", "09:30", "16:00"),
    "DAX": ("DEUIDXEUR", "Europe/Berlin", "09:00", "17:30"),
    "NKY": ("JPNIDXJPY", "Asia/Tokyo", "09:00", "15:00"),
}
PERIODS = [("p1", dt.date(2012, 12, 1), dt.date(2021, 10, 1)),
           ("p2", dt.date(2021, 10, 1), dt.date(2024, 8, 1)),
           ("p3", dt.date(2024, 8, 1), dt.date(2026, 11, 7))]


# ------------------------------------------------------------------ indicators
def wilder_atr(h, l, c, n):
    """Average true range with Wilder smoothing; seeded with the simple mean of the first n true ranges.
    The first bar's true range is its high - low; later bars use the previous close."""
    h, l, c = (np.asarray(a, float) for a in (h, l, c))
    pc = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isnan(pc), h - l, np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))))
    out = np.full(len(tr), np.nan)
    if len(tr) < n:
        return out
    out[n - 1] = tr[:n].mean()
    for i in range(n, len(tr)):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


def ema(x, n):
    """Exponential moving average, alpha 2/(n+1), seeded with the simple mean of the first n values."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    a = 2.0 / (n + 1)
    out[n - 1] = x[:n].mean()
    for i in range(n, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def supertrend(h, l, c, n=10, mult=3.0):
    """Classic Supertrend on (h+l)/2 with Wilder ATR(n). Returns (trend +1/-1, flip +1 up / -1 down / 0).
    Lower band only ratchets up while the previous close stayed above it (upper band mirrored); trend turns up
    when the close is above the previous upper band, down when below the previous lower band. Starts at +1."""
    h, l, c = (np.asarray(a, float) for a in (h, l, c))
    atr = wilder_atr(h, l, c, n)
    mid = (h + l) / 2
    N = len(c)
    trend = np.zeros(N, int); flip = np.zeros(N, int)
    up_prev = dn_prev = np.nan; tr_prev = 0
    for i in range(N):
        if np.isnan(atr[i]):
            continue
        up = mid[i] - mult * atr[i]; dn = mid[i] + mult * atr[i]
        if not np.isnan(up_prev):
            if c[i - 1] > up_prev:
                up = max(up, up_prev)
            if c[i - 1] < dn_prev:
                dn = min(dn, dn_prev)
        if tr_prev == 0:
            t = 1
        elif tr_prev == -1 and c[i] > dn_prev:
            t = 1
        elif tr_prev == 1 and c[i] < up_prev:
            t = -1
        else:
            t = tr_prev
        trend[i] = t
        if tr_prev != 0 and t != tr_prev:
            flip[i] = t
        up_prev, dn_prev, tr_prev = up, dn, t
    return trend, flip


# ------------------------------------------------------------------ bars
def _hm(s):
    hh, mm = s.split(":")
    return int(hh) * 60 + int(mm)


def last_entry_start(session_start, window_min=255):
    """Start (minutes after midnight) of the last bar that may open a trade: bars starting from the session
    start up to and including start + 4h15m (09:30 -> 13:45, as the published rule '09:30-13:45')."""
    return _hm(session_start) + window_min


def session_bars(minutes, tz, start, end, size=15):
    """Minute bars (ts_event UTC = minute start) -> bars of `size` minutes inside [start, end) local time.
    Columns: day (local date ordinal), start_min (minutes after local midnight), open, high, low, close,
    last_of_day. Bars with no minutes simply do not exist."""
    ts = pd.to_datetime(minutes["ts_event"], utc=True).dt.tz_convert(tz)
    mod = (ts.dt.hour * 60 + ts.dt.minute).to_numpy()
    s, e = _hm(start), _hm(end)
    keep = (mod >= s) & (mod < e)
    m = minutes.loc[keep, ["open", "high", "low", "close"]].copy()
    m["day"] = np.array([d.toordinal() for d in ts[keep].dt.date])
    m["start_min"] = s + (mod[keep] - s) // size * size
    m["_t"] = ts[keep].to_numpy()
    m = m.sort_values("_t")
    g = m.groupby(["day", "start_min"], sort=True)
    b = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(),
                      "close": g.close.last()}).reset_index()
    b["last_of_day"] = b.day.ne(b.day.shift(-1))
    return b


def full_days(minutes, tz, start, end, min_frac=300 / 390, max_late=5):
    """Day ordinals with at least min_frac of the session's minutes and a first minute at most max_late minutes
    after the open (the lab's strategy-search day filter, 300 of 390 minutes, generalised to any session)."""
    ts = pd.to_datetime(minutes["ts_event"], utc=True).dt.tz_convert(tz)
    mod = (ts.dt.hour * 60 + ts.dt.minute).to_numpy()
    s, e = _hm(start), _hm(end)
    keep = (mod >= s) & (mod < e)
    d = pd.DataFrame({"day": [x.toordinal() for x in ts[keep].dt.date], "k": mod[keep] - s})
    c = d.groupby("day").k.agg(["size", "min"])
    return set(c.index[(c["size"] >= min_frac * (e - s)) & (c["min"] <= max_late)])


def filtered_flips(b):
    """Flips that are full signals (flip up with close above the EMA, flip down below it); others set to 0.
    Used for the lab-convention variant where only a full opposite SIGNAL closes a trade."""
    f = b.flip.to_numpy(); c = b.close.to_numpy(float); e = b.ema.to_numpy(float)
    with np.errstate(invalid="ignore"):
        ok = ((f == 1) & (c > e)) | ((f == -1) & (c < e))
    return pd.Series(np.where(ok, f, 0), index=b.index)


def add_indicators(b, st_n=10, st_mult=3.0, ema_n=200, stop_atr_n=14):
    b = b.copy()
    _, b["flip"] = supertrend(b.high, b.low, b.close, st_n, st_mult)
    b["ema"] = ema(b.close, ema_n)
    b["atr14"] = wilder_atr(b.high, b.low, b.close, stop_atr_n)
    return b


# ------------------------------------------------------------------ simulator
def simulate(b, entry_last_start, stop_mult=1.0):
    """One position at a time. Columns needed: day, start_min, open, high, low, close, flip, ema, atr14,
    last_of_day. entry_last_start = last bar start (minutes after midnight) on which a new trade may open."""
    D = b.day.to_numpy(); SM = b.start_min.to_numpy(); O = b.open.to_numpy(float); H = b.high.to_numpy(float)
    L = b.low.to_numpy(float); C = b.close.to_numpy(float); F = b.flip.to_numpy(); E = b.ema.to_numpy(float)
    A = b.atr14.to_numpy(float); LAST = b.last_of_day.to_numpy(bool)
    rows = []
    pos = 0; entry = stop = np.nan; e_i = -1

    def close_trade(i, px, why):
        nonlocal pos
        rows.append((int(D[e_i]), pos, entry, px, stop, why, int(SM[e_i]), int(SM[i]), e_i, i))
        pos = 0

    for i in range(len(C)):
        if pos != 0 and i > e_i:                                   # stop, checked inside the bar
            if pos == 1 and L[i] <= stop:
                close_trade(i, O[i] if O[i] <= stop else stop, "stop")
            elif pos == -1 and H[i] >= stop:
                close_trade(i, O[i] if O[i] >= stop else stop, "stop")
        if pos != 0 and F[i] == -pos:                              # opposite flip at the close
            close_trade(i, C[i], "flip")
        if pos != 0 and LAST[i]:                                   # session close
            close_trade(i, C[i], "close")
        if pos == 0 and not LAST[i] and SM[i] <= entry_last_start and F[i] != 0 \
                and not np.isnan(E[i]) and not np.isnan(A[i]):
            if F[i] == 1 and C[i] > E[i]:
                pos, entry, stop, e_i = 1, C[i], C[i] - stop_mult * A[i], i
            elif F[i] == -1 and C[i] < E[i]:
                pos, entry, stop, e_i = -1, C[i], C[i] + stop_mult * A[i], i
    return pd.DataFrame(rows, columns=["day", "side", "entry", "exit", "stop", "reason", "entry_min", "exit_min",
                                       "entry_bar", "exit_bar"])


# ------------------------------------------------------------------ results
def add_pnl(t, cost_pct=0.005, cost_pts=1.12, usd_per_pt=2.0):
    """pct = % of entry price net of cost_pct a round trip; pts / usd net of cost_pts a round trip."""
    t = t.copy()
    move = t.side * (t.exit - t.entry)
    t["pct"] = move / t.entry * 100 - cost_pct
    t["pts"] = move - cost_pts
    t["usd"] = t.pts * usd_per_pt
    return t


def daily(t, all_days, col):
    s = t.groupby("day")[col].sum()
    return pd.Series(all_days).map(s).fillna(0.0).astype(float).reset_index(drop=True)


def sharpe(x):
    x = np.asarray(x, float)
    if len(x) < 2 or x.std(ddof=1) == 0:
        return 0.0
    return float(x.mean() / x.std(ddof=1) * math.sqrt(252))


def max_drop(x):
    eq = np.cumsum(np.asarray(x, float))
    return float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0


def longest_losing_streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def block(t, days, cost_pct, cost_pts, usd_per_pt):
    """Stats of trades t over trading days `days` (ordinals)."""
    tt = add_pnl(t, cost_pct, cost_pts, usd_per_pt)
    dp = daily(tt, days, "pct"); du = daily(tt, days, "usd"); dpt = daily(tt, days, "pts")
    yrs = len(days) / 252 if len(days) else np.nan
    return {"days": len(days), "trades": len(tt), "trades_per_year": len(tt) / yrs if yrs else np.nan,
            "win": float((tt.pct > 0).mean()) if len(tt) else np.nan,
            "sharpe_pct": sharpe(dp), "sum_pct": float(dp.sum()),
            "sharpe_pts": sharpe(dpt), "usd": float(du.sum()), "usd_per_year": float(du.sum() / yrs) if yrs else np.nan,
            "max_drop_usd": max_drop(du)}


def report(b, t, cost_pct=0.005, stress_pct=0.02, cost_pts=1.12, usd_per_pt=2.0, first_day=None):
    days_all = np.array(sorted(b.day.unique()))
    if first_day is not None:
        days_all = days_all[days_all >= first_day.toordinal()]
        t = t[t.day >= first_day.toordinal()]
    out = {"periods": {}, "years": {}}
    for name, s, e in PERIODS:
        dm = days_all[(days_all >= s.toordinal()) & (days_all < e.toordinal())]
        tm = t[(t.day >= s.toordinal()) & (t.day < e.toordinal())]
        out["periods"][name] = {"base": block(tm, dm, cost_pct, cost_pts, usd_per_pt),
                                "stress": block(tm, dm, stress_pct, cost_pts, usd_per_pt),
                                "no_cost": block(tm, dm, 0.0, 0.0, usd_per_pt)}
    for y in sorted({dt.date.fromordinal(int(d)).year for d in days_all}):
        s, e = dt.date(y, 1, 1).toordinal(), dt.date(y + 1, 1, 1).toordinal()
        dm = days_all[(days_all >= s) & (days_all < e)]
        tm = t[(t.day >= s) & (t.day < e)]
        out["years"][y] = {"base": block(tm, dm, cost_pct, cost_pts, usd_per_pt),
                           "stress": block(tm, dm, stress_pct, cost_pts, usd_per_pt)}
    tt = add_pnl(t, cost_pct, cost_pts, usd_per_pt)
    du = daily(tt, days_all, "usd")
    month = pd.Series(du.values, index=[dt.date.fromordinal(int(d)).strftime("%Y-%m") for d in days_all])
    mon = month.groupby(level=0).sum()
    k = max(1, int(round(len(tt) * 0.01)))
    no_top = tt.sort_values("usd").iloc[:-k] if len(tt) > k else tt.iloc[:0]
    out["all"] = {"base": block(t, days_all, cost_pct, cost_pts, usd_per_pt),
                  "stress": block(t, days_all, stress_pct, cost_pts, usd_per_pt),
                  "worst_month_usd": float(mon.min()), "worst_month": str(mon.idxmin()),
                  "longest_losing_streak_trades": longest_losing_streak(tt.usd.to_numpy()),
                  "usd_without_best_1pct": float(no_top.usd.sum()), "best_1pct_trades": k,
                  "buys": {"trades": int((tt.side == 1).sum()), "usd": float(tt.usd[tt.side == 1].sum()),
                           "pct": float(tt.pct[tt.side == 1].sum())},
                  "sells": {"trades": int((tt.side == -1).sum()), "usd": float(tt.usd[tt.side == -1].sum()),
                            "pct": float(tt.pct[tt.side == -1].sum())},
                  "exit_reasons": tt.reason.value_counts().to_dict(),
                  "first_day": dt.date.fromordinal(int(days_all[0])).isoformat(),
                  "last_day": dt.date.fromordinal(int(days_all[-1])).isoformat()}
    return out


# ------------------------------------------------------------------ data + main
def load_minutes(symbol):
    """Cached Dukascopy minutes through 2026-11-06, read under the logged final_test unlock."""
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
    sys.path.insert(0, str(ROOT / "scripts" / "two_breaks" / "round2"))
    import lab.guard as guard
    from cache_loader import cached_minutes
    with guard.unlock("final_test"):
        m = cached_minutes(symbol)
    m = m[pd.to_datetime(m.ts_event, utc=True) < pd.Timestamp("2026-11-07", tz="UTC")]
    return m.reset_index(drop=True)


def build_bars(market, bars_cache=None):
    """(15-minute session bars, set of full days) for a market; optionally cached in a scratch pickle."""
    if bars_cache is not None and Path(bars_cache).exists():
        obj = pd.read_pickle(bars_cache)
        return obj["bars"], obj["full_days"]
    sym, tz, s, e = MARKETS[market]
    m = load_minutes(sym)
    b, fd = session_bars(m, tz, s, e, 15), full_days(m, tz, s, e)
    if bars_cache is not None:
        pd.to_pickle({"bars": b, "full_days": fd}, bars_cache)
    return b, fd


def run_market(market, cost_pct=0.005, stress_pct=0.02, cost_pts=1.12, usd_per_pt=2.0, entry_window_min=255,
               first_day=None, bars_cache=None, tag=None, lab_conventions=False, data_start=None, save=True):
    """The rule as written. lab_conventions=True adds the lab strategy-search habits (only full days kept,
    only a full opposite SIGNAL closes a trade); data_start drops bars before that date (before indicators)."""
    sym, tz, s, e = MARKETS[market]
    b, fd = build_bars(market, bars_cache)
    b = b[b.day <= LAST_DAY.toordinal()]
    if data_start is not None:
        b = b[b.day >= data_start.toordinal()]
    if lab_conventions:
        b = b[b.day.isin(fd)]
    b = add_indicators(b.reset_index(drop=True))
    if lab_conventions:
        b["flip"] = filtered_flips(b)
    t = simulate(b, entry_last_start=last_entry_start(s, entry_window_min))
    rep = report(b, t, cost_pct, stress_pct, cost_pts, usd_per_pt, first_day)
    last = last_entry_start(s, entry_window_min)
    rep["settings"] = {"market": market, "symbol": sym, "tz": tz, "session": [s, e], "bar_min": 15,
                       "supertrend": [10, 3.0], "ema": 200, "stop_atr": [14, 1.0],
                       "new_trades_on_bars_starting": [s, f"{last // 60:02d}:{last % 60:02d}"],
                       "cost_pct": cost_pct, "stress_pct": stress_pct, "cost_pts": cost_pts,
                       "usd_per_pt": usd_per_pt, "first_day": str(first_day) if first_day else None,
                       "lab_conventions": lab_conventions, "data_start": str(data_start) if data_start else None}
    if save:
        name = tag or market
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"supertrend_{name}.json").write_text(json.dumps(rep, indent=1, default=float))
        add_pnl(t, cost_pct, cost_pts, usd_per_pt).to_csv(OUT / f"supertrend_{name}_trades.csv.gz", index=False)
    return b, t, rep


def summary_rows(rep):
    """Flat rows (periods, then years, then all) for tables: Sharpe at the base cost and at the second cost."""
    mk = rep["settings"]["market"]
    spans = list(rep["periods"].items()) + [(str(y), v) for y, v in rep["years"].items()] + [("all", rep["all"])]
    return [{"market": mk, "span": str(k), "sharpe": v["base"]["sharpe_pct"], "sharpe_light": v["stress"]["sharpe_pct"],
             "trades": v["base"]["trades"], "trades_per_year": v["base"]["trades_per_year"],
             "win_pct": 100 * v["base"]["win"] if v["base"]["trades"] else float("nan"),
             "sum_pct": v["base"]["sum_pct"]} for k, v in spans]


def data_status(symbol, cache=ROOT / "vendor_cache" / "dukascopy"):
    """How far a Dukascopy download has got: files, non-empty files, first non-empty day, last file day."""
    fs = sorted(Path(cache, symbol).glob("*_BID.bi5"))
    ne = [f for f in fs if f.stat().st_size > 0]
    return {"symbol": symbol, "files": len(fs), "nonempty": len(ne),
            "first_nonempty": ne[0].name[:10] if ne else None, "last_file": fs[-1].name[:10] if fs else None}


def run_confirm(markets=("DAX", "NKY", "RTY"), cost_pct=0.02, light_pct=0.005, bars_dir=None):
    """Bot A Job 1 cross-check: the rule UNCHANGED on each confirmation market's own cash session, base cost
    0.02% a round trip (Sharpe at 0.005% shown as 'light'). Writes confirm_markets.md and .csv."""
    rows, status = [], []
    for mk in markets:
        status.append(data_status(MARKETS[mk][0]))
        cache = None if bars_dir is None else Path(bars_dir) / f"bars_{mk}.pkl"
        _, _, rep = run_market(mk, cost_pct=cost_pct, stress_pct=light_pct, cost_pts=0.0, usd_per_pt=1.0,
                               bars_cache=cache, tag=f"{mk}_confirm")
        print_report(rep)
        rows += summary_rows(rep)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "confirm_markets.csv", index=False)
    lines = ["# Independent Supertrend Day Trade on the confirmation markets (auditor)", "",
             f"Run {dt.date.today()}; base cost {cost_pct}% a round trip ('light' = {light_pct}%). Data status:", ""]
    lines += [f"- {x['symbol']}: {x['nonempty']} non-empty of {x['files']} day files, first data "
              f"{x['first_nonempty']}, last file {x['last_file']}" for x in status]
    lines += ["", "| market | span | Sharpe | Sharpe light | trades | trades/yr | win % | sum % |", "|" + "---|" * 8]
    lines += [f"| {r.market} | {r.span} | {r.sharpe:.2f} | {r.sharpe_light:.2f} | {r.trades} | "
              f"{r.trades_per_year:.0f} | {r.win_pct:.1f} | {r.sum_pct:.1f} |" for r in df.itertuples()]
    (OUT / "confirm_markets.md").write_text("\n".join(lines) + "\n")
    return df


def print_report(rep):
    st_ = rep["settings"]
    print(f"== {st_['market']} ({st_['symbol']}) {st_['session']} {st_['tz']}  {rep['all']['first_day']}.."
          f"{rep['all']['last_day']}")
    print(f"{'':6}{'Sharpe':>8}{'@stress':>8}{'@pts':>8}{'trades/y':>9}{'win%':>6}{'$/yr 1ct':>10}{'maxDD$':>9}")
    for k, v in list(rep["periods"].items()) + [("all", rep["all"])]:
        bb, ss = v["base"], v["stress"]
        print(f"{k:6}{bb['sharpe_pct']:8.2f}{ss['sharpe_pct']:8.2f}{bb['sharpe_pts']:8.2f}{bb['trades_per_year']:9.1f}"
              f"{100 * bb['win']:6.1f}{bb['usd_per_year']:10.0f}{bb['max_drop_usd']:9.0f}")
    print("years:", "  ".join(f"{y}:{v['base']['sharpe_pct']:+.2f}/{v['stress']['sharpe_pct']:+.2f}"
                              for y, v in rep["years"].items()))
    a = rep["all"]
    print(f"worst month ${a['worst_month_usd']:.0f} ({a['worst_month']}), longest losing streak "
          f"{a['longest_losing_streak_trades']} trades, $ without best 1% ({a['best_1pct_trades']} trades) "
          f"{a['usd_without_best_1pct']:.0f}; buys {a['buys']}; sells {a['sells']}; exits {a['exit_reasons']}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", choices=sorted(MARKETS))
    ap.add_argument("--confirm", action="store_true", help="run DAX, Nikkei, Russell at 0.02%% (Bot A Job 1 check)")
    ap.add_argument("--status", action="store_true", help="only show download status of the confirmation markets")
    ap.add_argument("--cost-pct", type=float, default=0.005)
    ap.add_argument("--stress-pct", type=float, default=0.02)
    ap.add_argument("--cost-pts", type=float, default=1.12)
    ap.add_argument("--usd-per-pt", type=float, default=2.0)
    ap.add_argument("--first-day", type=dt.date.fromisoformat, default=None)
    ap.add_argument("--bars-cache", default=None, help="scratch pickle of session bars (a folder with --confirm), to skip re-decoding")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--lab-conventions", action="store_true")
    ap.add_argument("--data-start", type=dt.date.fromisoformat, default=None)
    a = ap.parse_args(argv)
    if a.status:
        for mk in ("DAX", "NKY", "RTY"):
            print(data_status(MARKETS[mk][0]))
        return
    if a.confirm:
        run_confirm(bars_dir=a.bars_cache)
        return
    if a.market is None:
        ap.error("--market, --confirm or --status")
    _, _, rep = run_market(a.market, a.cost_pct, a.stress_pct, a.cost_pts, a.usd_per_pt, first_day=a.first_day,
                           bars_cache=a.bars_cache, tag=a.tag, lab_conventions=a.lab_conventions,
                           data_start=a.data_start)
    print_report(rep)


if __name__ == "__main__":
    main()
