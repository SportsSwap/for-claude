"""R6-T2 shared code: grids (round-5 regular-hours minute grids, cut at 31 Dec 2025), daily session features with
Yahoo warm-up, VXN/VIX features (prior close only), costs, trade -> daily pnl, metrics, trials log.

Declarations: results/research_bots/round6/t2/COMMON_DECLARATION.md and */DECLARATION.md.
Trade frames: day (entry day ordinal), xday (exit day ordinal), side (+1/-1), entry, exit, risk (points), ebar, xbar.
"""
import csv
import datetime as dt
import io
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round5" / "mnq"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import r5m_core as R5  # noqa: E402  (Grid, dollar_report, deflated_sharpe, buy_hold_usd)

OUT = LAB / "results" / "research_bots" / "round6" / "t2"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
SCR = Path(os.environ.get("R6T2_SCR", "/tmp/claude-0/s/721108676186/scratchpad/r6t2"))
R5CACHE = Path(os.environ.get("R5M_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r5m"))
YAHOO = LAB / "data" / "yahoo"
BOT = "R6-T2"
RTH = 390
LAST_DAY = dt.date(2025, 12, 31).toordinal()

# costs: points a round trip; $ per point
MARKETS = {"NQ": {"usd_pt": 2.0, "main": 1.12, "high": 2.00, "x2": 2.24, "vol": "^VXN", "alt": "^VIX",
                  "yahoo": "^NDX", "name": "MNQ"},
           "ES": {"usd_pt": 5.0, "main": 0.75, "high": 1.10, "x2": 1.50, "vol": "^VIX", "alt": "^VIX",
                  "yahoo": "^GSPC", "name": "MES"}}
PCT_LO, PCT_HI = 0.00005, 0.0002
TICK = 0.25


def d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


def all_bounds():
    """p1, p2, p3 (to 31 Dec 2025) and the whole window, end exclusive."""
    return [("p1", d(2012, 12, 1), d(2021, 10, 1)), ("p2", d(2021, 10, 1), d(2024, 8, 1)),
            ("p3", d(2024, 8, 1), d(2026, 1, 1)), ("all", d(2012, 12, 1), d(2026, 1, 1))]


# ------------------------------------------------------------------ data
def grid_from_arrays(days, o, h, l, c, v):
    g = object.__new__(R5.Grid)
    g.days, g.o, g.h, g.l, g.c, g.v = days, o, h, l, c, v
    g.finish()
    return g


def load_grid(mk):
    """The round-5 regular-hours grid of NQ or ES (built from the cut minutes), read inside the logged unlock."""
    from lab.guard import unlock
    with unlock("final_test"):
        z = np.load(R5CACHE / f"grid_{mk}.npz")
        arr = {k: z[k] for k in ("days", "o", "h", "l", "c", "v")}
    keep = arr["days"] <= LAST_DAY
    return grid_from_arrays(*(arr[k][keep] for k in ("days", "o", "h", "l", "c", "v")))


def load_yahoo(t):
    y = pd.read_csv(YAHOO / f"{t}.csv", parse_dates=["date"])
    y = y[y["date"] <= pd.Timestamp(dt.date.fromordinal(LAST_DAY))].dropna(subset=["open", "high", "low", "close"])
    y = y[(y["close"] > 0)]
    y["ord"] = [x.toordinal() for x in y["date"].dt.date]
    return y.reset_index(drop=True)


# ------------------------------------------------------------------ indicators (TradingView definitions)
def rma(x, n):
    """Wilder smoothing as ta.rma: seeded with the SMA of the first n valid values."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    ok = np.flatnonzero(np.isfinite(x))
    if len(ok) < n:
        return out
    s = ok[0]
    if s + n > len(x):
        return out
    out[s + n - 1] = np.mean(x[s:s + n])
    a = 1.0 / n
    for i in range(s + n, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1]) if np.isfinite(x[i]) else out[i - 1]
    return out


def rsi(x, n):
    """ta.rsi(x, n) on a series x (uses its changes)."""
    x = np.asarray(x, float)
    ch = np.r_[np.nan, np.diff(x)]
    up = rma(np.where(np.isfinite(ch), np.maximum(ch, 0), np.nan), n)
    dn = rma(np.where(np.isfinite(ch), np.maximum(-ch, 0), np.nan), n)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.where(dn == 0, 100.0, np.where(up == 0, 0.0, 100 - 100 / (1 + up / dn)))
    return np.where(np.isfinite(up) & np.isfinite(dn), r, np.nan)


def sma(x, n):
    return pd.Series(np.asarray(x, float)).rolling(n).mean().to_numpy()


def ema(x, n):
    return pd.Series(np.asarray(x, float)).ewm(span=n, adjust=False).mean().to_numpy()


def shift1(x):
    x = np.asarray(x, float)
    return np.r_[np.nan, x[:-1]]


# ------------------------------------------------------------------ daily session features
class Daily:
    """Session OHLC of each grid day and features known BEFORE each day opens (suffix _p = from the prior day)."""

    def __init__(self, g, pre=None, k=1.0):
        """pre: Yahoo rows before the first grid day (warm-up), scaled by k (grid / Yahoo price level)."""
        n = len(g.days)
        O, H, L, C = g.o[:, 0], g.h.max(axis=1), g.l.min(axis=1), g.c[:, -1]
        self.O, self.H, self.L, self.C = O, H, L, C
        if pre is not None and len(pre):
            pO, pH, pL, pC = (pre[c].to_numpy(float) * k for c in ("open", "high", "low", "close"))
        else:
            pO = pH = pL = pC = np.zeros(0)
        m = len(pC)
        aO, aH, aL, aC = (np.r_[a, b] for a, b in ((pO, O), (pH, H), (pL, L), (pC, C)))
        prevC = np.r_[np.nan, aC[:-1]]
        rng = aH - aL
        tr = np.fmax(rng, np.fmax(np.abs(aH - prevC), np.abs(aL - prevC)))
        tr[0] = rng[0]
        f = {}
        f["rng"] = rng
        f["tr"] = tr
        f["atr14"] = rma(tr, 14)
        f["atr20"] = rma(tr, 20)
        f["rsi5"] = rsi(aC, 5)
        f["lbr1"] = rsi(aC - prevC, 3)
        f["lbr2"] = rsi(aC - np.r_[np.nan, np.nan, aC[:-2]], 3)
        f["sma5"] = sma(aC, 5)
        f["sma50"] = sma(aC, 50)
        f["sma200"] = sma(aC, 200)
        f["noise10"] = sma(np.fmin(aH - aO, aO - aL), 10)
        r4 = pd.Series(rng).rolling(4).min().to_numpy()
        f["nr4"] = (rng <= r4) & np.isfinite(r4)
        h1, h2, l1, l2 = (np.r_[np.full(s, np.nan), a[:-s]] for s, a in ((1, aH), (2, aH), (1, aL), (2, aL)))
        with np.errstate(invalid="ignore"):
            f["tri"] = (aH < np.fmin(h1, h2)) & (aL > np.fmax(l1, l2))
            f["inside"] = (aH < h1) & (aL > l1)
        self.f = {k: v[m:] for k, v in f.items()}           # value AT each grid day's close
        self.p = {k: (np.r_[False, v[:-1]] if v.dtype == bool else shift1(v)) for k, v in self.f.items()}
        self.n = n


def daily_for(g, mk):
    y = load_yahoo(MARKETS[mk]["yahoo"])
    first = y[y["ord"] >= g.days[0]].iloc[0]
    k = g.c[0, -1] / first["close"] if first["ord"] == g.days[0] else 1.0
    return Daily(g, y[y["ord"] < g.days[0]].tail(400), k)


# ------------------------------------------------------------------ volatility index features
def vol_feats(days, mk):
    """VXN (NQ) / VIX (ES) features for each day, from PRIOR closes; plus the day's opening print (idea 16)."""
    v = load_yahoo(MARKETS[mk]["vol"])
    a = load_yahoo(MARKETS[mk]["alt"])
    vo, vc, vd = v["open"].to_numpy(float), v["close"].to_numpy(float), v["ord"].to_numpy()
    med252 = pd.Series(vc).rolling(252, min_periods=200).median().to_numpy()
    q33 = pd.Series(vc).rolling(252, min_periods=200).quantile(0.33).to_numpy()
    p80 = pd.Series(vc).rolling(20).quantile(0.8).to_numpy()
    s10 = sma(vc, 10)
    j = np.searchsorted(vd, days, "left") - 1            # last VXN day before each grid day
    ok = j >= 0
    jj = np.where(ok, j, 0)
    out = {"prev": np.where(ok, vc[jj], np.nan), "med252": np.where(ok, med252[jj], np.nan),
           "q33": np.where(ok, q33[jj], np.nan), "p80": np.where(ok, p80[jj], np.nan),
           "sma10": np.where(ok, s10[jj], np.nan)}
    # the day's own opening print, with the declared stale-open fallback to the VIX
    t = np.searchsorted(vd, days)
    same = (t < len(vd)) & (vd[np.minimum(t, len(vd) - 1)] == days)
    tt = np.minimum(t, len(vd) - 1)
    vopen = np.where(same, vo[tt], np.nan)
    stale = same & (vopen == out["prev"])
    ao, ac, ad = a["open"].to_numpy(float), a["close"].to_numpy(float), a["ord"].to_numpy()
    ta = np.minimum(np.searchsorted(ad, days), len(ad) - 1)
    asame = ad[ta] == days
    ja = np.searchsorted(ad, days, "left") - 1
    aprev = np.where(ja >= 0, ac[np.maximum(ja, 0)], np.nan)
    aopen = np.where(asame, ao[ta], np.nan)
    astale = asame & (aopen == aprev)
    chg = vopen / out["prev"] - 1.0
    chg_alt = aopen / aprev - 1.0
    use = np.where(stale, np.where(astale | ~asame, np.nan, chg_alt), np.where(same, chg, np.nan))
    out["open_chg"] = use
    out["stale"] = stale
    out["stale_both"] = stale & (astale | ~asame)
    return out


# ------------------------------------------------------------------ intraday helper arrays
def block_range_mean(g, width, n=14):
    """Mean high-low range of the width-minute blocks of each day, averaged over the prior n days."""
    nb = RTH // width
    H = g.h[:, :nb * width].reshape(len(g.days), nb, width).max(axis=2)
    L = g.l[:, :nb * width].reshape(len(g.days), nb, width).min(axis=2)
    daym = (H - L).mean(axis=1)
    return shift1(pd.Series(daym).rolling(n).mean().to_numpy())


def tf_closes(g, width):
    """Closes of width-minute bars aligned to 09:30 (n, RTH // width (+1 if a short last bar))."""
    ends = list(range(width - 1, RTH, width))
    if ends[-1] != RTH - 1:
        ends.append(RTH - 1)
    return g.c[:, ends], np.array(ends)


def tf_ema(g, width, n):
    c, ends = tf_closes(g, width)
    e = ema(c.ravel(), n).reshape(c.shape)
    return c, e, ends


# ------------------------------------------------------------------ pnl and metrics
def trade_pct(tr, cost_pts=0.0, cost_pct=0.0):
    side, en, ex = (tr[c].to_numpy(float) for c in ("side", "entry", "exit"))
    return side * (ex / en - 1.0) * 100.0 - cost_pts / en * 100.0 - cost_pct * 100.0


def xdays(tr):
    return tr["xday"].to_numpy() if "xday" in tr else tr["day"].to_numpy()


def daily_pnl(tr, days, **kw):
    out = np.zeros(len(days))
    if len(tr):
        np.add.at(out, np.searchsorted(days, xdays(tr)), trade_pct(tr, **kw))
    return out


def fast_sharpe(tr, days, cost_pts):
    """Whole-window Sharpe at a fixed point cost (used inside the shuffles)."""
    if len(tr) == 0:
        return 0.0
    return lc.sharpe(daily_pnl(tr, days, cost_pts=cost_pts))


def metrics(tr, days, mk):
    m = MARKETS[mk]
    row = {"trades": int(len(tr))}
    for nm, kw in (("main", {"cost_pts": m["main"]}), ("high", {"cost_pts": m["high"]}), ("x2", {"cost_pts": m["x2"]}),
                   ("lo", {"cost_pct": PCT_LO}), ("hi", {"cost_pct": PCT_HI}), ("gross", {})):
        pnl = daily_pnl(tr, days, **kw)
        for p, a, b in all_bounds():
            msk = (days >= a) & (days < b)
            row[f"{p}_{nm}"] = round(lc.sharpe(pnl[msk]), 3)
    xd = xdays(tr) if len(tr) else np.zeros(0)
    for p, a, b in all_bounds():
        sel = (xd >= a) & (xd < b)
        row[f"{p}_trades"] = int(sel.sum())
        row[f"{p}_usd"] = round(float(usd(tr[sel], m["main"], m["usd_pt"]).sum()), 0) if len(tr) else 0.0
        row[f"{p}_avg_pts"] = round(float((tr.side * (tr.exit - tr.entry))[sel].mean()), 3) if sel.any() else None
    return row


def usd(tr, cost_pts, usd_pt):
    return (tr["side"].to_numpy(float) * (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float)) - cost_pts) * usd_pt


def hold_stats(tr):
    if len(tr) == 0:
        return {}
    nights = (tr["xday"] - tr["day"]).to_numpy() if "xday" in tr else np.zeros(len(tr))
    mins = np.where(nights == 0, tr["xbar"] - tr["ebar"], np.nan)
    return {"avg_minutes_same_day": round(float(np.nanmean(mins)), 1) if np.isfinite(mins).any() else None,
            "share_held_overnight": round(float((nights > 0).mean()), 3),
            "avg_calendar_days_if_overnight": round(float(nights[nights > 0].mean()), 2) if (nights > 0).any() else None}


def dollars(tr, mk, cost="main"):
    m = MARKETS[mk]
    t = tr.copy()
    if "xday" not in t:
        t["xday"] = t["day"]
    return R5.dollar_report(t, m[cost], m["usd_pt"])


# ------------------------------------------------------------------ trials
def log_trials(rows, window):
    buf = io.StringIO()
    w = csv.writer(buf)
    today = dt.date.today().isoformat()
    for idea, v in rows:
        w.writerow([BOT, idea, v, window, today])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1
