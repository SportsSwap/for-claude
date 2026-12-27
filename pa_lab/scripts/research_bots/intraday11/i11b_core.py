"""Intraday 11, tester i11b: days (full + 13:00 half days), features from completed bars, the trade engine in the two
declared fill counts, metrics with the unseen years U, and the slot shuffle by calendar year.
Declaration: results/research_bots/intraday11/DECLARATION.md (with its 2026-12-28 addenda)."""
import datetime as dt
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round7" / "t2",
          LAB / "scripts" / "research_bots" / "momentum_cross"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import r7t2_core as T2  # noqa: E402

lc = T2.lc
OUT = LAB / "results" / "research_bots" / "intraday11"
SCR = Path(os.environ.get("I11B_SCR", "/tmp/claude-0/s/721108676186/scratchpad/i11b"))
EXT, RTH0, RTH = T2.EXT, T2.RTH0, T2.RTH
COL8 = 840                    # 08:00 in the extended grid
NB = 78
UPT = 2.0
MAIN = 1.12
SENDER = 2.0


def d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


def bounds():
    return [("U", d(2012, 12, 1), d(2019, 5, 1)), ("p1", d(2012, 12, 1), d(2021, 10, 1)),
            ("p2", d(2021, 10, 1), d(2024, 8, 1)), ("p3", d(2024, 8, 1), d(2026, 1, 1)),
            ("all", d(2012, 12, 1), d(2026, 1, 1))]


# ------------------------------------------------------------------ days and grid
def half_days():
    """The exchange's 13:00 closes, 2012-2025 (3 Jul, day after Thanksgiving, 24 Dec when they are sessions)."""
    out = []
    for y in range(2012, 2026):
        nov1 = dt.date(y, 11, 1)
        thanks = nov1 + dt.timedelta(days=(3 - nov1.weekday()) % 7 + 21)
        out.append(thanks + dt.timedelta(days=1))
        if dt.date(y, 7, 4).weekday() in (1, 2, 3, 4):           # 3 Jul is a half day if 4 Jul is Tue-Fri
            out.append(dt.date(y, 7, 3))
        if dt.date(y, 12, 24).weekday() < 4:                       # 24 Dec Mon-Thu
            out.append(dt.date(y, 12, 24))
    return np.array(sorted(x.toordinal() for x in out), np.int64)


def load():
    """(extended grid, half-day flags), cached in the scratchpad; read inside the logged unlock."""
    from lab.guard import unlock
    f = SCR / "ext_NQ.npz"
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            e = {k: z[k] for k in z.files}
    else:
        import r5m_data
        m = r5m_data.load_minutes("USATECHIDXUSD")
        full = T2.r5_days("NQ")
        hd = np.setdiff1d(half_days(), full)
        loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(T2.NY).dt.tz_localize(None).to_numpy()
        dy = loc.astype("datetime64[D]")
        k = ((loc - dy) // np.timedelta64(1, "m")).astype(np.int64) - 570
        o = dy.astype(np.int64) + 719163
        sel = (k >= 0) & (k < 210) & np.isin(o, hd)
        cnt = pd.Series(k[sel]).groupby(o[sel]).agg(["size", "min", "max"])
        good = cnt.index[(cnt["size"] >= 195) & (cnt["min"] == 0) & (cnt["max"] >= 205)].to_numpy(np.int64)
        days = np.sort(np.r_[full, good])
        e = T2.build_ext(m, days)
        e["half"] = np.isin(days, good)
        SCR.mkdir(parents=True, exist_ok=True)
        np.savez(f, **e)
    keep = e["days"] <= T2.LAST_DAY
    e = {k: v[keep] for k, v in e.items()}
    return e, e.pop("half")


@njit(cache=True)
def rma(x, n):
    """Wilder average (ta.rma): seeded with the mean of the first n values. x has no gaps."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    a = 0.0
    for i in range(n):
        a += x[i]
    a /= n
    out[n - 1] = a
    for i in range(n, len(x)):
        a = (a * (n - 1) + x[i]) / n
        out[i] = a
    return out


def _roll(x, n, how, minp=None):
    """Rolling mean / sample stdev of the last n VALID values before each row (today not included)."""
    x = pd.Series(np.asarray(x, float))
    v = x.dropna()
    r = getattr(v.rolling(n, min_periods=minp or n), how)()
    return r.reindex(x.index).ffill().shift(1).to_numpy()


class Data:
    """Regular-hours minutes, 5-minute bars and daily values of one (real, shuffled or made-up) extended grid."""

    def __init__(self, e, half):
        s = slice(RTH0, EXT)
        self.days = e["days"]
        self.o, self.h, self.l, self.c = (np.ascontiguousarray(e[k][:, s]) for k in "ohlc")
        n = len(self.days)
        self.half = np.asarray(half, bool)
        self.end = np.where(self.half, 209, 389)
        self.nb = np.where(self.half, 42, 78)
        self.gap = np.r_[False, np.diff(self.days) > 5]
        self.o8 = e["o"][:, COL8].copy()
        self.has8 = e["present"][:, COL8]
        r = np.arange(n)
        inside = np.arange(RTH)[None, :] <= self.end[:, None]
        self.O = self.o[:, 0].copy()
        self.C = self.c[r, self.end]
        self.H = np.where(inside, self.h, -np.inf).max(axis=1)
        self.L = np.where(inside, self.l, np.inf).min(axis=1)
        pc = np.r_[np.nan, self.C[:-1]]
        pc[self.gap] = np.nan
        lr = np.log(self.C / pc)
        self.sig20 = _roll(lr, 20, "std")
        self.oc = self.C / self.O - 1
        self.oc_m = _roll(self.oc, 250, "mean", 120)
        self.oc_sd = _roll(self.oc, 250, "std", 120)
        tr = np.fmax(self.H, pc) - np.fmin(self.L, pc)
        self.atr14 = np.r_[np.nan, rma(tr, 14)[:-1]]               # the prior day's value
        self._five()

    def _five(self):
        n = len(self.days)
        self.o5 = self.o[:, ::5]
        self.c5 = self.c[:, 4::5]
        self.h5 = self.h.reshape(n, NB, 5).max(axis=2)
        self.l5 = self.l.reshape(n, NB, 5).min(axis=2)
        self.v5 = np.arange(NB)[None, :] < self.nb[:, None]
        self.ix = np.flatnonzero(self.v5.ravel())                  # the continuous series of regular-hours bars
        self.f = {k: getattr(self, k + "5").ravel()[self.ix] for k in "hlc"}
        pc = np.r_[np.nan, self.f["c"][:-1]]
        first = self.ix % NB == 0
        pc[first & np.repeat(self.gap, NB)[self.ix]] = np.nan
        a = rma(np.fmax(self.f["h"], pc) - np.fmin(self.f["l"], pc), 14)
        self.atr5 = self.grid5(a)
        self.atr5_prev = self.grid5(np.r_[np.nan, a[:-1]])

    def grid5(self, x):
        out = np.full(len(self.days) * NB, np.nan)
        out[self.ix] = x
        return out.reshape(-1, NB)


# ------------------------------------------------------------------ engine
@njit(cache=True)
def _sim(O, H, L, C, side, ebar, stop, tgt, xend, way, thru, trail, atr5):
    n = len(side)
    ex = np.zeros(n); xb = np.zeros(n, np.int64); xt = np.ones(n, np.int64)
    for i in range(n):
        s = side[i]
        if s == 0:
            continue
        st = stop[i]; tg = tgt[i]; best = -np.inf
        done = False
        for b in range(ebar[i], xend[i] + 1):
            # work in the trade's own direction: up = good
            o = s * O[i, b]
            hi = H[i, b] if s > 0 else -L[i, b]
            lo = L[i, b] if s > 0 else -H[i, b]
            S = s * st; T = s * tg
            hs = not np.isnan(st); ht = not np.isnan(tg)
            px = np.nan; lim = 0
            if hs and o <= S:
                px = o
            elif ht and (o > T + thru if way == 0 else o >= T) and not (way == 0 and hs and lo <= S):
                px = o; lim = 1
            else:
                hitS = hs and lo <= S
                hitT = ht and (hi > T + thru if way == 0 else hi >= T)
                if hitS and hitT:
                    # strict: stop first. TradingView: open nearer the high -> high first, else low first
                    highfirst = (H[i, b] - O[i, b]) < (O[i, b] - L[i, b])
                    goodfirst = highfirst if s > 0 else not highfirst
                    if way == 1 and goodfirst:
                        px = T; lim = 1
                    else:
                        px = S
                elif hitS:
                    px = S
                elif hitT:
                    px = T; lim = 1
            if not np.isnan(px):
                ex[i] = s * px; xb[i] = b; xt[i] = 1 - lim
                done = True
                break
            if hi > best:
                best = hi
            if trail > 0 and (b + 1) % 5 == 0:
                a = atr5[i, (b + 1) // 5 - 1]
                if not np.isnan(a):
                    lv = best - trail * a
                    if not hs or lv > S:
                        st = s * lv
        if not done:
            ex[i] = C[i, xend[i]]; xb[i] = xend[i]
    return ex, xb, xt


def simulate(O, H, L, C, side, ebar, stop, tgt, xend, way=0, thru=0.0, trail=0.0, atr5=None):
    """One trade per row: market fill at the OPEN of minute `ebar`, stop / target live from that minute, out at the
    close of minute `xend`. way 0 = strict (target only if traded through by more than `thru`, stop first),
    way 1 = TradingView way. trail: at each 5-minute close the stop follows best price - trail x that bar's ATR."""
    ex, xb, xt = _sim(O, H, L, C, np.asarray(side, np.int64), np.asarray(ebar, np.int64), np.asarray(stop, float),
                      np.asarray(tgt, float), np.asarray(xend, np.int64), int(way), float(thru), float(trail),
                      np.zeros((len(side), NB)) if atr5 is None else atr5)
    return {"exit": ex, "xbar": xb, "xt": xt}


def trades(D, sig, way=0, thru=0.0):
    """Trade frame of a signal dict (side, ebar, xend, stop, tgt, trail; prices as levels)."""
    side = np.asarray(sig["side"], np.int64)
    ix = np.flatnonzero(side)
    if len(ix) == 0:
        return T2.empty_frame()
    n = len(side)
    nan = np.full(n, np.nan)
    eb, xe = (np.broadcast_to(np.asarray(sig[k], np.int64), (n,)) for k in ("ebar", "xend"))
    xe = np.minimum(xe, D.end)
    st, tg = sig.get("stop", nan), sig.get("tgt", nan)
    t = simulate(D.o[ix], D.h[ix], D.l[ix], D.c[ix], side[ix], eb[ix], st[ix], tg[ix], xe[ix], way, thru,
                 sig.get("trail", 0.0), D.atr5[ix])
    en = D.o[ix, eb[ix]]
    return T2.frame(day=D.days[ix], side=side[ix], entry=en, exit=t["exit"], ebar=eb[ix], xbar=t["xbar"],
                    risk=np.abs(en - st[ix]), et=1, xt=t["xt"], qty=1.0)


# ------------------------------------------------------------------ reports
COSTS = ("main", "x2", "bad", "lo", "hi", "gross", "sender")


def _c(tr, cost):
    return (tr.assign(cpt=SENDER), "main") if cost == "sender" else (tr, cost)


def daily(tr, days, cost="main"):
    t, c = _c(tr, cost)
    return T2.daily(t, days, c)


def usd(tr, cost="main"):
    return T2.usd(*_c(tr, cost))


def metrics(tr, days):
    """Sharpe per period and cost, trades, dollars, $ a year and $ a trade per period (1 MNQ)."""
    row = {"trades": len(tr)}
    pnl = {c: daily(tr, days, c) for c in COSTS}
    u = usd(tr) if len(tr) else np.zeros(0)
    td = tr["day"].to_numpy()
    for p, a, b in bounds():
        m = (days >= a) & (days < b); t = (td >= a) & (td < b)
        for c in COSTS:
            row[f"{p}_{c}"] = round(lc.sharpe(pnl[c][m]), 3)
        yrs = max(1e-9, (days[m][-1] - days[m][0] + 1) / 365.25) if m.any() else 1.0
        row[f"{p}_n"] = int(t.sum())
        row[f"{p}_usd"] = round(float(u[t].sum()), 0)
        row[f"{p}_usd_yr"] = round(float(u[t].sum()) / yrs, 0)
        row[f"{p}_usd_trade"] = round(float(u[t].mean()), 2) if t.any() else None
    return row


def hold(tr):
    m = (tr["xbar"] - tr["ebar"] + 1).to_numpy(float)
    return {"median_min": float(np.median(m)), "mean_min": round(float(m.mean()), 1)} if len(m) else {}


def drop_usd(u):
    eq = np.cumsum(u)
    return float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0


# ------------------------------------------------------------------ slot shuffle within the calendar year
class Shuffler:
    """Each minute's move is swapped with one from the same minute of the day in the same calendar year (drawn with
    replacement). The first minute of a day and any minute after 30+ missing minutes keep their own gap."""

    def __init__(self, e):
        self.e = e
        n, K = e["c"].shape
        self.shape = (n, K)
        yr = np.array([dt.date.fromordinal(int(x)).year for x in e["days"]])
        key = (yr - yr.min())[:, None] * K + np.arange(K)[None, :]
        order = np.argsort(key.ravel(), kind="stable")
        ks = key.ravel()[order]
        st = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
        sz = np.diff(np.r_[st, len(ks)])
        grp = np.repeat(np.arange(len(st)), sz)
        self.order, self.base, self.size = order, st[grp], sz[grp]
        o, h, l, c = (e[k].ravel() for k in "ohlc")
        self.g = np.r_[0.0, np.log(o[1:] / c[:-1])]
        self.hh, self.ll, self.cc = np.log(h / o), np.log(l / o), np.log(c / o)
        fixed = np.zeros(self.shape, bool)
        fixed[:, 0] = True
        miss = (~e["present"]).astype(np.int64)
        cs = np.cumsum(np.c_[np.zeros(n, np.int64), miss], axis=1)
        fixed[:, 30:] |= e["present"][:, 30:] & (cs[:, 30:-1] - cs[:, :-31] == 30)
        self.fixed = fixed.ravel()
        self.give = np.where(self.fixed, 0.0, self.g)
        self.c0 = float(c[0] / np.exp(self.cc[0]))

    def draw(self, rng):
        idx = np.empty(len(self.order), np.int64)
        idx[self.order] = self.order[self.base + (rng.random(len(self.order)) * self.size).astype(np.int64)]
        g = np.where(self.fixed, self.g, self.give[idx])
        cc = self.cc[idx]
        logc = np.log(self.c0) + np.cumsum(g + cc)
        logo = logc - cc
        out = {"o": np.exp(logo), "h": np.exp(logo + self.hh[idx]), "l": np.exp(logo + self.ll[idx]), "c": np.exp(logc)}
        out["h"] = np.maximum(out["h"], np.maximum(out["o"], out["c"]))
        out["l"] = np.minimum(out["l"], np.minimum(out["o"], out["c"]))
        out = {k: v.reshape(self.shape) for k, v in out.items()}
        return {**out, "days": self.e["days"], "present": self.e["present"]}
