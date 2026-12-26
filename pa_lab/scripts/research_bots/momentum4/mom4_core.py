"""Momentum 4/15 shared helpers (stable API for every momentum4 tester). Declaration:
results/research_bots/momentum4/DECLARATION.md (+ addenda). NQ / MNQ only, Dec 2012 - 31 Dec 2025; 2026 never read.

DATA (minute reads happen inside the lab's logged unlock: run with LAB_UNLOCK=final_test)
  read_ndx_daily(path)            Yahoo ^NDX daily (date, open, high, low, close); stops at the first 2026 line.
  load_bars(rebuild=False)        {"4h": bars, "1D": bars} from Dukascopy NQ minutes (bot_a common.load_minutes),
                                  cut before 1 Jan 2026 00:00 NY. 4h bars anchored at 18:00 NY (17:00 hour dropped);
                                  the 1D bar = the 18:00-17:00 NY day = the day's 4h bars joined. Columns day (date
                                  ordinal), slot, o, h, l, c, t_close (UTC ns), gapn (last bar before a hole > 5 days).
                                  Cached in SCR/bars.pkl (re-read inside the unlock).
  daily_from_4h(b4), gap_next(t_close)
  with_warmup(daily, ndx, n_bars=None) -> (W, n_warm): W = DataFrame Open/High/Low/Close (+ day) = Yahoo rows before
                                  the first NQ day (all of them, or the last n_bars), x one constant so Yahoo's close
                                  on the first NQ day equals NQ's, then the NQ rows. Rules read W; trading is on
                                  W.iloc[n_warm:].
  market(tf, bars, ndx=None, n_warm_bars=None) -> dict: W, n_warm, o, h, l, c, day, t_close, gapn, di (index into
                                  days), days (all session days), bpd (bars per day: 1 or 6), tf.
BACKTEST (exposure -> contracts; decide at a bar's close, fill at the next bar's open)
  to_contracts(expo, B=1, long_only=True)   round half up (as Pine math.round), sign kept; long_only clips at 0.
  backtest(o, c, q, gapn, cost_pts=None, pct=None) -> gross, cost, held, changed (per bar) and episodes
                                  (start, end, side, net, max_abs). Each contract changed pays half a round trip
                                  (cost_pts / 2, or pct x fill price / 2). Flat at the close before a data hole and at
                                  the last bar.
  daily_series(r, c, di, ndays) -> (net points per day, net % per day of the previous close, summed over bars).
  run(mk, expo, B=1, long_only=True, cost="real") -> dict(q, r, pts, pct) for 1 contract (results / B).
  COSTS, sharpe, bound, period_masks, period_sharpes(days, pct), robust(dict), dollars(mk, res, usd)
LUCK
  bar_moves, shuffle_moves(o, h, l, c, day, slot, fixed, rng)   moves swapped within (calendar year, slot).
  shuffled_bars(bars, level, rng)  level "1D": daily moves within years (4h untouched, not returned consistent);
                                  "4h": 4h moves within year x slot, daily rebuilt from them. Hole move kept in place.
  day_shift(q, frac), familywise_p, ttest_daily, trade_order_mc, deflated_sharpe, n_trials
  random_walk_daily(n, drift, sigma, seed), random_walk_4h(n_days, drift, sigma, seed)
"""
import datetime as dt
import io
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "bot_a",
          LAB / "scripts" / "research_bots" / "momentum_cross"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "momentum4"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO_NDX = LAB / "data" / "yahoo" / "^NDX.csv"
SCR = Path(os.environ.get("MOM4_SCR", "/tmp/claude-0/s/721108676186/scratchpad/mom4"))
NY = "America/New_York"
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")              # 00:00 New York, 1 Jan 2026
GAP_NS = 5 * 86400 * 10 ** 9
BPY = 252
BPD = {"1D": 1, "4h": 6}
BONF_N = 186                                                   # all declared versions of all 15 rules (addendum)
MNQ_PTS, MNQ_USD, TICK = 1.12, 2.0, 0.25
NNQ_PTS, NNQ_USD = 2.25, 0.2
COSTS = {"real": {"cost_pts": MNQ_PTS}, "x2": {"cost_pts": 2 * MNQ_PTS},
         "bad_fills": {"cost_pts": MNQ_PTS + 4 * TICK}, "pct0.005": {"pct": 0.00005}, "pct0.02": {"pct": 0.0002},
         "nnq": {"cost_pts": NNQ_PTS}, "gross": {"cost_pts": 0.0}}


# ------------------------------------------------------------------ data
def read_ndx_daily(path=YAHOO_NDX):
    """Yahoo ^NDX daily rows before 2026 (the file is read line by line and reading stops at the first 2026 row)."""
    lines = []
    with open(path) as f:
        lines.append(f.readline())
        for ln in f:
            if ln[:4] >= "2026":
                break
            lines.append(ln)
    d = pd.read_csv(io.StringIO("".join(lines)), parse_dates=["date"])
    return d[["date", "open", "high", "low", "close"]].dropna().reset_index(drop=True)


def load_nq_minutes():
    """Dukascopy USATECHIDXUSD minutes before 1 Jan 2026 00:00 NY, via bot_a common.load_minutes (logged unlock)."""
    import common
    m = common.load_minutes("USATECHIDXUSD")
    ts = pd.to_datetime(m["ts_event"], utc=True)
    m = m[ts < CUT].reset_index(drop=True)
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    return m[["ts_event", "open", "high", "low", "close"]]


def gap_next(t_close):
    t = np.asarray(t_close, np.int64)
    return np.r_[np.diff(t) > GAP_NS, False]


def daily_from_4h(b4):
    g = b4.groupby("day", sort=True)
    d = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(),
                      "t_close": g["t_close"].last()}).reset_index()
    d["slot"] = 0
    return d[["day", "slot", "o", "h", "l", "c", "t_close"]]


def build_bars(m):
    import momx_data
    b4 = momx_data.bars_from_minutes(m, 240)[["day", "slot", "o", "h", "l", "c", "t_close"]]
    b4 = b4[b4["day"] <= dt.date(2025, 12, 31).toordinal()].reset_index(drop=True)
    d = daily_from_4h(b4)
    for b in (b4, d):
        b["gapn"] = gap_next(b["t_close"].to_numpy())
    return {"4h": b4, "1D": d}


def load_bars(rebuild=False):
    from lab.guard import unlock
    f = SCR / "bars.pkl"
    if f.exists() and not rebuild:
        with unlock("final_test"):
            return pickle.load(open(f, "rb"))
    B = build_bars(load_nq_minutes())
    SCR.mkdir(parents=True, exist_ok=True)
    pickle.dump(B, open(f, "wb"))
    return B


def with_warmup(daily, ndx, n_bars=None):
    first = int(daily["day"].iloc[0])
    nd = ndx.assign(day=ndx["date"].map(lambda x: x.toordinal()))
    on = nd[nd["day"] == first]
    pre = nd[nd["day"] < first]
    if len(on):
        k = float(daily["c"].iloc[0]) / float(on["close"].iloc[0])
    else:
        k = float(daily["c"].iloc[0]) / float(pre["close"].iloc[-1])
    if n_bars is not None:
        pre = pre.iloc[len(pre) - n_bars:] if n_bars > 0 else pre.iloc[:0]
    W = pd.DataFrame({"Open": np.r_[pre["open"].to_numpy(float) * k, daily["o"].to_numpy(float)],
                      "High": np.r_[pre["high"].to_numpy(float) * k, daily["h"].to_numpy(float)],
                      "Low": np.r_[pre["low"].to_numpy(float) * k, daily["l"].to_numpy(float)],
                      "Close": np.r_[pre["close"].to_numpy(float) * k, daily["c"].to_numpy(float)],
                      "day": np.r_[pre["day"].to_numpy(np.int64), daily["day"].to_numpy(np.int64)]})
    return W, len(pre)


def market(tf, bars, ndx=None, n_warm_bars=None):
    b = bars[tf]
    if tf == "1D" and ndx is not None:
        W, n_warm = with_warmup(b, ndx, n_warm_bars)
    else:
        W = pd.DataFrame({"Open": b["o"].to_numpy(float), "High": b["h"].to_numpy(float),
                          "Low": b["l"].to_numpy(float), "Close": b["c"].to_numpy(float),
                          "day": b["day"].to_numpy(np.int64)})
        n_warm = 0
    days = np.unique(bars["1D"]["day"].to_numpy(np.int64))
    day = b["day"].to_numpy(np.int64)
    return {"tf": tf, "W": W, "n_warm": n_warm, "o": b["o"].to_numpy(float), "h": b["h"].to_numpy(float),
            "l": b["l"].to_numpy(float), "c": b["c"].to_numpy(float), "day": day,
            "slot": b["slot"].to_numpy(np.int64), "t_close": b["t_close"].to_numpy(np.int64),
            "gapn": b["gapn"].to_numpy(bool), "days": days, "di": np.searchsorted(days, day), "bpd": BPD[tf]}


# ------------------------------------------------------------------ backtest
def to_contracts(expo, B=1, long_only=True):
    e = np.nan_to_num(np.asarray(expo, float), nan=0.0) * B
    if long_only:
        e = np.maximum(e, 0.0)
    return (np.sign(e) * np.floor(np.abs(e) + 0.5)).astype(np.int64)


@njit(cache=True)
def _bt(o, c, q, gapn, cps_o, cps_c):
    n = len(c)
    gross = np.zeros(n); cost = np.zeros(n)
    held_a = np.zeros(n, np.int64); changed = np.zeros(n, np.int64)
    es = np.zeros(n, np.int64); ee = np.zeros(n, np.int64); esd = np.zeros(n, np.int64)
    en = np.zeros(n); em = np.zeros(n, np.int64)
    ne = 0
    held = 0; tgt = 0
    ep_s = 0; ep_net = 0.0; ep_max = 0
    for t in range(n):
        for phase in range(2):
            if phase == 0:
                if t == 0:
                    continue
                g = held * (o[t] - c[t - 1])
                gross[t] += g; ep_net += g
                new = tgt; cp = cps_o[t]
            else:
                if not (gapn[t] or t == n - 1):
                    break
                new = 0; cp = cps_c[t]
            if new != held:
                d = abs(new - held)
                cost[t] += d * cp; changed[t] += d
                if held != 0 and (new == 0 or (new > 0) != (held > 0)):
                    ep_net -= abs(held) * cp
                    es[ne] = ep_s; ee[ne] = t; esd[ne] = 1 if held > 0 else -1; en[ne] = ep_net; em[ne] = ep_max
                    ne += 1
                    if new != 0:
                        ep_s = t; ep_net = -abs(new) * cp; ep_max = abs(new)
                elif held == 0:
                    ep_s = t; ep_net = -abs(new) * cp; ep_max = abs(new)
                else:
                    ep_net -= d * cp
                    ep_max = max(ep_max, abs(new))
                held = new
            if phase == 0:
                g2 = held * (c[t] - o[t])
                gross[t] += g2; ep_net += g2
                held_a[t] = held
        if t == 0:
            held_a[t] = 0
        if gapn[t] or t == n - 1:
            tgt = 0
        else:
            tgt = q[t]
    return gross, cost, held_a, changed, es[:ne], ee[:ne], esd[:ne], en[:ne], em[:ne]


def backtest(o, c, q, gapn, cost_pts=None, pct=None):
    o = np.ascontiguousarray(o, np.float64); c = np.ascontiguousarray(c, np.float64)
    if pct is not None:
        cps_o, cps_c = o * pct / 2.0, c * pct / 2.0
    else:
        cps_o = cps_c = np.full(len(c), (cost_pts or 0.0) / 2.0)
    gross, cost, held, changed, es, ee, esd, en, em = _bt(o, c, np.ascontiguousarray(q, np.int64),
                                                          np.ascontiguousarray(gapn, np.bool_), cps_o, cps_c)
    # held: position during each bar (after its open fill; a bar closed out at its close still shows it)
    return {"gross": gross, "cost": cost, "held": held, "changed": changed,
            "episodes": {"start": es, "end": ee, "side": esd, "net": en, "max_abs": em}}


def daily_series(r, c, di, ndays):
    net = np.asarray(r["gross"]) - np.asarray(r["cost"])
    c = np.asarray(c, float)
    prev = np.r_[c[0], c[:-1]]
    pts = np.bincount(di, weights=net, minlength=ndays)
    pct = np.bincount(di, weights=net / prev * 100.0, minlength=ndays)
    return pts, pct


def run(mk, expo, B=1, long_only=True, cost="real", q=None):
    """expo: exposure for every trading bar of mk (len = len(mk['c'])). Results per 1 contract (divided by B)."""
    if q is None:
        q = to_contracts(expo, B, long_only)
    kw = COSTS[cost] if isinstance(cost, str) else cost
    r = backtest(mk["o"], mk["c"], q, mk["gapn"], **kw)
    pts, pct = daily_series(r, mk["c"], mk["di"], len(mk["days"]))
    return {"q": q, "r": r, "pts": pts / B, "pct": pct / B, "B": B}


# ------------------------------------------------------------------ periods and stats
def sharpe(x):
    return lc.sharpe(np.asarray(x, float))


def _d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


PERIODS = [("p1", _d(2012, 12, 1), _d(2021, 10, 1)), ("p2", _d(2021, 10, 1), _d(2024, 8, 1)),
           ("p3", _d(2024, 8, 1), _d(2026, 1, 1))]


def bound(name):
    if name == "all":
        return _d(2012, 12, 1), _d(2026, 1, 1)
    return {n: (s, e) for n, s, e in PERIODS}[name]


def period_masks(days):
    days = np.asarray(days)
    return {n: (days >= s) & (days < e) for n, s, e in PERIODS}


def period_sharpes(days, pct):
    out = {}
    for nm in ("p1", "p2", "p3", "all"):
        s, e = bound(nm)
        m = (days >= s) & (days < e)
        out[nm] = sharpe(pct[m])
    return out


def robust(sh):
    return lc.robust(sh)


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(mk, res, usd=MNQ_USD):
    """$ per 1 contract (the run is already divided by B): per year, worst month, worst drop (daily mark to market),
    longest losing streak (episodes), without the best 1% of days, time in market, contracts held, hold times,
    rebalances and episodes a year, per-year Sharpe and $."""
    days = mk["days"]
    du = res["pts"] * usd
    B = res["B"]
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
    mo = pd.Series(du).groupby(dts.year * 100 + dts.month).sum()
    eq = np.cumsum(du)
    drop = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())
    nyears = (days[-1] - days[0] + 1) / 365.25
    k = math.ceil(0.01 * len(du))
    ep = res["r"]["episodes"]
    ep_usd = ep["net"] * usd / B
    tc = mk["t_close"]
    hold_d = (tc[ep["end"]] - tc[np.maximum(ep["start"] - 1, 0)]) / 8.64e13 if len(ep["start"]) else np.zeros(0)
    held = res["r"]["held"]
    inday = np.bincount(mk["di"], weights=(held != 0).astype(float), minlength=len(days)) > 0
    ch = res["r"]["changed"]
    yrs = dts.year
    per_year = {}
    for y in sorted(set(yrs)):
        m = yrs == y
        per_year[int(y)] = {"sharpe": sharpe(res["pct"][m]), "usd": float(du[m].sum())}
    return {"usd_total": float(du.sum()), "usd_year": float(du.sum() / nyears), "worst_month": float(mo.min()),
            "best_month": float(mo.max()), "worst_drop": drop,
            "longest_losing_streak_episodes": _streak(ep_usd), "longest_losing_streak_months": _streak(mo.to_numpy()),
            "usd_year_wo_best1pct_days": float(np.sort(du)[:len(du) - k].sum() / nyears), "n_best1pct_days": k,
            "share_days_in_market": float(inday.mean()), "avg_contracts_held": float(np.abs(held).mean() / B),
            "avg_contracts_when_in": float(np.abs(held[held != 0]).mean() / B) if (held != 0).any() else 0.0,
            "episodes": int(len(ep_usd)), "episodes_a_year": float(len(ep_usd) / nyears),
            "episode_win": float((ep_usd > 0).mean()) if len(ep_usd) else float("nan"),
            "rebalances_a_year": float((ch > 0).sum() / nyears), "contracts_traded_a_year": float(ch.sum() / B / nyears),
            "hold_days_median": float(np.median(hold_d)) if len(hold_d) else 0.0,
            "hold_days_mean": float(hold_d.mean()) if len(hold_d) else 0.0,
            "hold_days_max": float(hold_d.max()) if len(hold_d) else 0.0,
            "long_usd": float(ep_usd[ep["side"] == 1].sum()), "short_usd": float(ep_usd[ep["side"] == -1].sum()),
            "per_year": per_year, "_ep_usd": ep_usd}


def buy_hold(mk):
    """1 contract held close to close on the daily bars of mk (flat over the 2013 hole)."""
    c = mk["c"]
    d = np.r_[0.0, np.diff(c)]
    pc = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    d[1:][mk["gapn"][:-1]] = 0.0
    pc[1:][mk["gapn"][:-1]] = 0.0
    nd = len(mk["days"])
    return np.bincount(mk["di"], weights=d, minlength=nd), np.bincount(mk["di"], weights=pc, minlength=nd)


# ------------------------------------------------------------------ luck
def bar_moves(o, h, l, c):
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    return g, np.log(h / o), np.log(l / o), np.log(c / o)


def shuffle_moves(o, h, l, c, day, slot, fixed, rng):
    """Every bar's moves (gap from the last close, high / low / close against its open) swapped with those of a
    random bar of the same calendar year and slot. Bar 0 and bars marked fixed (e.g. the bar after a data hole) keep
    their own moves. Prices are rebuilt from bar 0."""
    g, hh, ll, cc = bar_moves(o, h, l, c)
    n = len(g)
    yr = (np.asarray(day, np.int64) - 719163).astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64)
    key = yr * 1000 + np.asarray(slot, np.int64)
    free = np.flatnonzero(~np.asarray(fixed, bool))
    free = free[free > 0]
    kf = key[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    idx = np.arange(n)
    idx[a] = b
    g2, h2, l2, c2 = g[idx], hh[idx], ll[idx], cc[idx]
    logc = np.log(c[0]) + np.cumsum(np.r_[0.0, (g2 + c2)[1:]])
    logo = logc - c2
    logo[0] = np.log(o[0])
    O, C = np.exp(logo), np.exp(logc)
    H = np.maximum(np.exp(logo + h2), np.maximum(O, C)); L = np.minimum(np.exp(logo + l2), np.minimum(O, C))
    O[0], H[0], L[0], C[0] = o[0], h[0], l[0], c[0]
    return O, H, L, C


def shuffled_bars(bars, level, rng):
    """New {"4h", "1D"} bars with shuffled moves. level "1D": daily bars shuffled within calendar years (the "4h"
    entry is the real one and must not be used with it); "4h": 4h bars within year x slot, daily rebuilt."""
    def one(b, slot):
        fixed = np.r_[False, b["gapn"].to_numpy(bool)[:-1]]
        O, H, L, C = shuffle_moves(b["o"], b["h"], b["l"], b["c"], b["day"], slot, fixed, rng)
        return b.assign(o=O, h=H, l=L, c=C)
    if level == "1D":
        return {"4h": bars["4h"], "1D": one(bars["1D"], np.zeros(len(bars["1D"]), np.int64))}
    b4 = one(bars["4h"], bars["4h"]["slot"].to_numpy())
    d = daily_from_4h(b4)
    d["gapn"] = bars["1D"]["gapn"].to_numpy()
    return {"4h": b4, "1D": d}


def day_shift(q, frac):
    q = np.asarray(q)
    return np.roll(q, int(round(frac * len(q))))


def familywise_p(real, sims):
    return lc.familywise_p(real, sims)


def ttest_daily(pct, n_tests=BONF_N):
    return lc.ttest_R(pct, n_tests)


def trade_order_mc(x, n=10000, seed=1):
    return lc.trade_order_mc(x, n=n, seed=seed)


def deflated_sharpe(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado probability that the true Sharpe > 0 after n_tr trials (as momentum_cross)."""
    from scipy.stats import kurtosis, norm, skew
    pnl = np.asarray(pnl, float)
    sr_ann = sharpe(pnl)
    sr = sr_ann / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": float(norm.cdf(z)), "sr0_ann": float(sr0 * math.sqrt(252)), "sharpe_ann": float(sr_ann),
            "n_trials": int(n_tr)}


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def random_walk_daily(n, drift=0.0, sigma=0.013, seed=0, price0=2700.0):
    """Daily bars whose close-to-close returns are N(drift, sigma) (arithmetic: with drift 0 the price is a
    martingale, so no rule can earn on average). The open splits each day into an overnight and a day part."""
    rng = np.random.default_rng(seed)
    r = rng.normal(drift, sigma, n); r[0] = 0.0
    c = price0 * np.cumprod(1 + r)
    prev = np.r_[price0, c[:-1]]
    g = rng.normal(0, sigma * 0.3, n)
    o = prev * (1 + g)
    o[0] = price0
    u = np.abs(rng.normal(0, sigma * 0.3, (2, n)))
    h = np.maximum(o, c) * (1 + u[0]); l = np.minimum(o, c) * (1 - u[1])
    return o, h, l, c


def random_walk_4h(n_days, drift=0.0, sigma=0.013, seed=0, price0=2700.0):
    """6 bars a day; returns {"4h": bars, "1D": bars} in load_bars format (no holes)."""
    o, h, l, c = random_walk_daily(n_days * 6, drift / 6, sigma / math.sqrt(6), seed, price0)
    day = 735000 + np.repeat(np.arange(n_days), 6)
    slot = np.tile(np.arange(6), n_days)
    t = ((day - 719163) * 86400 + (slot + 1) * 14400).astype(np.int64) * 10 ** 9
    b4 = pd.DataFrame({"day": day, "slot": slot, "o": o, "h": h, "l": l, "c": c, "t_close": t})
    d = daily_from_4h(b4)
    for b in (b4, d):
        b["gapn"] = False
    return {"4h": b4, "1D": d}
