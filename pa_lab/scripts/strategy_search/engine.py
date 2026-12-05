"""Engine and strategy families for the strategy search (see DECLARATION.md)."""
import math, datetime as dt, itertools
import numpy as np, pandas as pd
from numba import njit

P2 = (dt.date(2021, 10, 1).toordinal(), dt.date(2024, 8, 1).toordinal())
COSTS = (0.00005, 0.0002)


# ------------------------------------------------------------------ engine
@njit(cache=True)
def run(c, pos, xpx, dayidx, ndays, cost):
    """pos[t]: position from close t to close t+1. xpx[t] (not nan): the position held into bar t was closed at
    that price inside bar t (then pos[t] is the new position from the close). Returns daily % P&L and trades."""
    pnl = np.zeros(ndays)
    trades = 0
    prev = 0.0
    for t in range(1, len(c)):
        p = pos[t - 1]
        if p != 0.0:
            fill = c[t] if np.isnan(xpx[t]) else xpx[t]
            pnl[dayidx[t]] += p * (fill / c[t - 1] - 1.0) * 100.0
        q = pos[t]
        if np.isnan(xpx[t]):
            ch = abs(q - p)
        else:
            ch = abs(p) + abs(q)
        if ch != 0.0:
            pnl[dayidx[t]] -= ch * cost / 2.0 * 100.0
            if q != 0.0 and q != p or (not np.isnan(xpx[t]) and q != 0.0):
                trades += 1
    return pnl, trades


def sharpe(x):
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def pstats(pnl, dper, p):
    x = pnl[dper == p]
    eq = np.cumsum(x)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(x) else 0.0
    return round(float(x.sum()), 2), round(sharpe(x), 3), round(dd, 2)


class Data:
    """One market/kind/chart: bar arrays plus the day calendar."""
    def __init__(self, b, kind, tf):
        self.kind, self.tf = kind, tf
        self.o, self.h, self.l, self.c = (b[x].to_numpy(float) for x in "ohlc")
        self.k = b["k"].to_numpy(np.int64)
        self.day = b["day"].to_numpy(np.int64)
        self.udays, self.dayidx = np.unique(self.day, return_inverse=True)
        self.dayidx = self.dayidx.astype(np.int64)
        self.dper = np.where(self.udays < P2[0], 0, np.where(self.udays < P2[1], 1, 2))
        self.newday = np.r_[True, self.day[1:] != self.day[:-1]]
        self.lastofday = np.r_[self.day[1:] != self.day[:-1], True]

    def slice_p1(self):
        n = int(np.searchsorted(self.day, P2[0]))
        d = object.__new__(Data)
        d.kind, d.tf = self.kind, self.tf
        for a in ("o", "h", "l", "c", "k", "day", "newday", "lastofday"):
            setattr(d, a, getattr(self, a)[:n].copy())
        d.udays, d.dayidx = np.unique(d.day, return_inverse=True)
        d.dayidx = d.dayidx.astype(np.int64)
        d.dper = np.zeros(len(d.udays), dtype=np.int64)
        d.lastofday[-1] = True
        return d


# ------------------------------------------------------------------ helpers
def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def sma(x, n):
    return pd.Series(x).rolling(n).mean().to_numpy()


def rsi(c, p):
    d = np.diff(c, prepend=c[0])
    up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100 - 100 / (1 + up / dn)
    r[dn == 0] = 100.0
    r[:p] = 50.0
    return r


def nanx(n):
    return np.full(n, np.nan)


@njit(cache=True)
def state_enter_exit(n, le, lx, se, sx):
    """Generic state machine: long entry/exit and short entry/exit booleans (at bar close)."""
    pos = np.zeros(n)
    p = 0.0
    for t in range(n):
        if p == 1.0 and lx[t]:
            p = 0.0
        elif p == -1.0 and sx[t]:
            p = 0.0
        if p == 0.0:
            if le[t]:
                p = 1.0
            elif se[t]:
                p = -1.0
        pos[t] = p
    return pos


# ------------------------------------------------------------------ families
# each returns (pos, xpx); grids are dicts name -> list (order matters for neighbours)
MODES = ["long", "ls"]


def f_ema(d, fast, slow, mode):
    if fast >= slow:
        return None
    ef, es = ema(d.c, fast), ema(d.c, slow)
    pos = np.where(ef > es, 1.0, -1.0 if mode == "ls" else 0.0)
    pos[:slow] = 0.0
    return pos, nanx(len(pos))


def f_donchian(d, N, M, mode):
    if M >= N:
        return None
    hiN = pd.Series(d.h).rolling(N).max().shift(1).to_numpy()
    loN = pd.Series(d.l).rolling(N).min().shift(1).to_numpy()
    hiM = pd.Series(d.h).rolling(M).max().shift(1).to_numpy()
    loM = pd.Series(d.l).rolling(M).min().shift(1).to_numpy()
    with np.errstate(invalid="ignore"):
        le, lx = d.c > hiN, d.c < loM
        se = (d.c < loN) & (mode == "ls")
        sx = d.c > hiM
    return state_enter_exit(len(d.c), le, lx, se, sx), nanx(len(d.c))


def f_tsmom(d, L, mode):
    r = np.r_[np.zeros(L), d.c[L:] / d.c[:-L] - 1]
    pos = np.where(r > 0, 1.0, -1.0 if mode == "ls" else 0.0)
    pos[:L] = 0.0
    return pos, nanx(len(pos))


def f_rsi(d, p, x, y, trend, mode):
    r = rsi(d.c, p)
    s200 = sma(d.c, 200)
    with np.errstate(invalid="ignore"):
        upok = (d.c > s200) if trend == "on" else np.ones(len(d.c), bool)
        dnok = (d.c < s200) if trend == "on" else np.ones(len(d.c), bool)
    le = (r < x) & upok
    lx = r > y
    se = (r > 100 - x) & dnok & (mode == "ls")
    sx = r < 100 - y
    if trend == "on":
        le[np.isnan(s200)] = False
        se[np.isnan(s200)] = False
    return state_enter_exit(len(d.c), le, lx, se, sx), nanx(len(d.c))


def _z(d, n):
    s = pd.Series(d.c)
    return ((s - s.rolling(n).mean()) / s.rolling(n).std()).to_numpy()


def f_bbfade(d, n, k, mode):
    z = _z(d, n)
    with np.errstate(invalid="ignore"):
        le, lx = z < -k, z >= 0
        se, sx = (z > k) & (mode == "ls"), z <= 0
    return state_enter_exit(len(d.c), le, lx, se, sx), nanx(len(d.c))


def f_bbbreak(d, n, k, mode):
    z = _z(d, n)
    with np.errstate(invalid="ignore"):
        le, lx = z > k, z <= 0
        se, sx = (z < -k) & (mode == "ls"), z >= 0
    return state_enter_exit(len(d.c), le, lx, se, sx), nanx(len(d.c))


@njit(cache=True)
def _orb(o, h, l, c, k, newday, nb_range, last_entry_k, exit_k, stop_on, ls):
    n = len(c)
    pos = np.zeros(n); xpx = np.full(n, np.nan)
    p = 0.0; hi = 0.0; lo = 0.0; done = False; cnt = 0; ok = False
    for t in range(n):
        if newday[t]:
            p = 0.0; done = False; cnt = 0; hi = -1e18; lo = 1e18; ok = k[t] == 0
        if not ok:
            pos[t] = 0.0
            continue
        if cnt < nb_range:
            hi = max(hi, h[t]); lo = min(lo, l[t]); cnt += 1
            pos[t] = 0.0
            continue
        if p != 0.0:
            if stop_on:
                if p == 1.0 and l[t] <= lo:
                    xpx[t] = min(lo, o[t]); p = 0.0
                elif p == -1.0 and h[t] >= hi:
                    xpx[t] = max(hi, o[t]); p = 0.0
            if p != 0.0 and k[t] >= exit_k:
                p = 0.0
        elif not done and k[t] < last_entry_k:
            if c[t] > hi:
                p = 1.0; done = True
            elif ls and c[t] < lo:
                p = -1.0; done = True
        if k[t] >= exit_k:
            p = 0.0
        pos[t] = p
    return pos, xpx


def f_orb(d, R, stop, mode):
    # 5m bars: k is the bar's first minute after 09:30; last entry bar ends by 12:00 (k < 150); exit at 15:55 (k=385 bar start 380)
    return _orb(d.o, d.h, d.l, d.c, d.k, d.newday, R // 5, 150, 380, stop == "on", mode == "ls")


@njit(cache=True)
def _imom(c, k, newday, lastofday, first_k, enter_k, ls):
    n = len(c)
    pos = np.zeros(n); xpx = np.full(n, np.nan)
    prevclose = np.nan; sig = 0.0; dayclose = np.nan
    for t in range(n):
        if newday[t]:
            prevclose = dayclose; sig = 0.0
        if k[t] == first_k and not np.isnan(prevclose):
            r = c[t] / prevclose - 1.0
            sig = 1.0 if r > 0 else (-1.0 if ls and r < 0 else 0.0)
        p = sig if (k[t] >= enter_k and not lastofday[t]) else 0.0
        pos[t] = p
        if lastofday[t]:
            dayclose = c[t]
    return pos, xpx


def f_imom(d, first, last, mode):
    first_k = {"10:00": 25, "10:30": 55}[first]          # 5m bar starting 09:55 closes at 10:00
    enter_k = 390 - last - 5                              # bar closing at 15:30 starts at 15:25 (k=355)
    return _imom(d.c, d.k, d.newday, d.lastofday, first_k, enter_k, mode == "ls")


@njit(cache=True)
def _gap(o, h, l, c, k, newday, lastofday, atrpct, g, fade, exit_k):
    n = len(c)
    pos = np.zeros(n); xpx = np.full(n, np.nan)
    prevclose = np.nan; dayclose = np.nan; p = 0.0; tgt = np.nan; di = -1
    for t in range(n):
        if newday[t]:
            prevclose = dayclose; p = 0.0; di += 1
        if p != 0.0:
            if fade and ((p == 1.0 and h[t] >= tgt) or (p == -1.0 and l[t] <= tgt)):
                xpx[t] = max(tgt, o[t]) if p == 1.0 else min(tgt, o[t])
                p = 0.0
            elif k[t] >= exit_k or lastofday[t]:
                p = 0.0
        if k[t] == 0 and not np.isnan(prevclose) and not np.isnan(atrpct[di]):
            gp = o[t] / prevclose - 1.0
            if abs(gp) > g * atrpct[di]:
                s = 1.0 if gp > 0 else -1.0
                p = -s if fade else s
                tgt = prevclose
                if fade and ((p == 1.0 and c[t] >= tgt) or (p == -1.0 and c[t] <= tgt)):
                    p = 0.0
        pos[t] = p
        if lastofday[t]:
            dayclose = c[t]
    return pos, xpx


def daily_atr_pct(d):
    df = pd.DataFrame({"day": d.day, "h": d.h, "l": d.l, "c": d.c})
    g = df.groupby("day").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    pc = g["c"].shift(1)
    tr = np.maximum(g["h"] - g["l"], np.maximum((g["h"] - pc).abs(), (g["l"] - pc).abs())) / pc
    return tr.rolling(14).mean().shift(1).to_numpy()      # known before the day starts


def f_gap(d, g, how, T):
    exit_k = min(T, 385)          # bar starting at 09:30+T closes 5 minutes later; entry at the 09:35 close (k=0 bar)
    return _gap(d.o, d.h, d.l, d.c, d.k, d.newday, d.lastofday, d.atrp, g, how == "fade", exit_k)


def f_overnight(d, when):
    n = len(d.c)
    pos = np.zeros(n); xpx = nanx(n)
    up = np.r_[False, d.c[1:] > d.c[:-1]]
    dn = np.r_[False, d.c[1:] < d.c[:-1]]
    take = {"always": np.ones(n, bool), "after_down": dn, "after_up": up}[when]
    pos[take] = 1.0
    xpx[1:] = d.o[1:]              # every held position is closed at the next open
    pos[-1] = 0.0
    return pos, xpx


def f_tom(d, N, M):
    days = pd.to_datetime([dt.date.fromordinal(int(x)) for x in d.day])
    ym = days.year * 12 + days.month
    s = pd.Series(ym)
    rank_fwd = s.groupby(s).cumcount().to_numpy()                    # 0 = first trading day of month
    rank_back = s[::-1].groupby(s[::-1]).cumcount()[::-1].to_numpy()  # 0 = last trading day
    inwin = (rank_back < N) | (rank_fwd < M)
    pos = np.zeros(len(d.c))
    pos[:-1] = inwin[1:].astype(float)          # hold into day t+1 if it is in the window
    return pos, nanx(len(d.c))


FAMILIES = {
    "F1_ema": (f_ema, {"fast": [5, 10, 20, 30, 50], "slow": [50, 100, 150, 200, 300], "mode": MODES}),
    "F2_donchian": (f_donchian, {"N": [10, 20, 40, 60, 100], "M": [5, 10, 20, 40], "mode": MODES}),
    "F3_tsmom": (f_tsmom, {"L": [10, 20, 50, 100, 200], "mode": MODES}),
    "F4_rsi": (f_rsi, {"p": [2, 3, 5, 14], "x": [5, 10, 20, 30], "y": [50, 70], "trend": ["off", "on"], "mode": MODES}),
    "F5_bbfade": (f_bbfade, {"n": [10, 20, 50], "k": [1.0, 1.5, 2.0, 2.5], "mode": MODES}),
    "F6_bbbreak": (f_bbbreak, {"n": [10, 20, 50], "k": [1.0, 1.5, 2.0, 2.5], "mode": MODES}),
    "F7_orb": (f_orb, {"R": [5, 15, 30, 60], "stop": ["on", "off"], "mode": MODES}),
    "F8_imom": (f_imom, {"first": ["10:00", "10:30"], "last": [30, 60], "mode": MODES}),
    "F9a_overnight": (f_overnight, {"when": ["always", "after_down", "after_up"]}),
    "F9b_tom": (f_tom, {"N": [1, 2, 3], "M": [1, 3, 5]}),
    "F10_gap": (f_gap, {"g": [0.25, 0.5, 1.0], "how": ["fade", "follow"], "T": [60, 180, 385]}),
}
SWING = ["F1_ema", "F2_donchian", "F3_tsmom", "F4_rsi", "F5_bbfade", "F6_bbbreak"]
WHERE = {f: [("fut", t) for t in ("15m", "1h", "4h", "1D")] + [("stock", t) for t in ("15m", "1h", "1D")] for f in SWING}
WHERE.update({"F7_orb": [("stock", "5m")], "F8_imom": [("stock", "5m")], "F10_gap": [("stock", "5m")],
              "F9a_overnight": [("stock", "1D")], "F9b_tom": [("stock", "1D")]})
INTRADAY = {"F7_orb", "F8_imom", "F10_gap"}


def grid(fam):
    g = FAMILIES[fam][1]
    names = list(g)
    return names, [dict(zip(names, v)) for v in itertools.product(*g.values())], list(itertools.product(*[range(len(v)) for v in g.values()]))


def search(d, fam, cost=COSTS[0], keep_pnl=False):
    """Every grid version on d: returns list of (params, idx, pnl, trades, exposure)."""
    fn = FAMILIES[fam][0]
    names, combos, idxs = grid(fam)
    out = []
    for prm, ix in zip(combos, idxs):
        r = fn(d, **prm)
        if r is None:
            continue
        pos, xpx = r
        pos = np.asarray(pos, float); xpx = np.asarray(xpx, float)
        pnl, tr = run(d.c, pos, xpx, d.dayidx, len(d.udays), cost)
        out.append((prm, ix, pnl, tr, float((pos != 0).mean())))
    return out


def robust_scores(results, dper, p=0):
    """Mean of own period-p Sharpe and its grid neighbours' (one step in one setting)."""
    sh = {ix: sharpe(pnl[dper == p]) for prm, ix, pnl, tr, ex in results}
    sc = {}
    for ix in sh:
        vals = [sh[ix]]
        for dim in range(len(ix)):
            for step in (-1, 1):
                j = list(ix); j[dim] += step; j = tuple(j)
                if j in sh:
                    vals.append(sh[j])
        sc[ix] = float(np.mean(vals))
    return sc, sh
