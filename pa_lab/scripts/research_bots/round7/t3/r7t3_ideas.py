"""R7-T3 ideas 15-20: version grids and planners (results/research_bots/round7/t3/<idea>/DECLARATION.md).

Every planner returns a trades DataFrame with: dE, dX (entry / pnl-exit trading-day index), ep, xp, side, etype
(0 = market / at-the-close entry, 1 = stop-order entry), how (0 time, 1 stop, 2 target, 3 data hole), hold (minutes),
and either per-trade day contributions gE/gX (gross %, minute trades of at most two days) or, for the daily ideas,
the gross daily pnl array is returned beside it.
"""
import itertools

import numpy as np
import pandas as pd
from numba import njit

import r7t3_cal as cal
import r7t3_data as data
import r7t3_engine as E

TICK = data.TICK
NAN = np.nan


def grid(spec):
    """[(index tuple, settings dict)] for an ordered dict of axes."""
    names = list(spec)
    return [(ix, {k: spec[k][i] for k, i in zip(names, ix)})
            for ix in itertools.product(*[range(len(v)) for v in spec.values()])]


def vname(fam, prm):
    return fam + ":" + ",".join(f"{k}={v}" for k, v in prm.items())


def empty_trades():
    return pd.DataFrame({c: np.zeros(0) for c in ("dE", "dX", "ep", "xp", "side", "etype", "how", "hold", "gE", "gX")})


def minute_trades(k, dE, ie, ep, side, S, T, ix, etype, same=False, touch=False):
    """Run exits for minute trades and build the trades frame with day contributions (<= 2 days)."""
    ie, ix, side = (np.asarray(a, np.int64) for a in (ie, ix, side))
    ep, S, T = (np.asarray(a, float) for a in (ep, S, T))
    if len(ie) == 0:
        return empty_trades()
    xi, xp, how = E.exit_walk(k.t, k.o, k.h, k.l, k.c, ie, ep, side, S, T, ix, same, touch, TICK)
    dX = k.day_of_index(xi)
    dE = np.asarray(dE, np.int64)
    mark = k.c[k.rth_last[dE]]
    two = dX > dE
    gE = np.where(two, side * (mark / ep - 1) * 100, side * (xp / ep - 1) * 100)
    gX = np.where(two, side * (xp / mark - 1) * 100, 0.0)
    if np.any(dX > dE + 1):
        far = dX > dE + 1                                  # never expected; mark the middle days into the exit day
        gX = np.where(far, side * (xp / mark - 1) * 100, gX)
    return pd.DataFrame({"dE": dE, "dX": dX, "ep": ep, "xp": xp, "side": side, "etype": np.asarray(etype) * np.ones(len(ie)),
                         "how": how, "hold": (k.t[xi] - k.t[ie]).astype(float), "gE": gE, "gX": gX})


def gross_from_contrib(tr, ndays):
    if len(tr) == 0:
        return np.zeros(ndays)
    return (np.bincount(tr.dE.astype(int), tr.gE, ndays) + np.bincount(tr.dX.astype(int), tr.gX, ndays))


# =========================================================================== idea 15: threshold rebalancing
I15 = {"s": [0.0025, 0.005, 0.0075, 0.01], "N": [3, 5, 10], "side": ["both", "long"]}
DELTAS = np.array([0.005, 0.01, 0.015, 0.02])


def th_calendar():
    """Th on the NYSE calendar 1993-2025 (SPY adjusted close, IEF / synthetic bond)."""
    days = cal.nyse_days("1993-01-29", "2025-12-31")
    eq, bd = data.signal_legs(days)
    return days, E.threshold_signal(eq, bd, DELTAS)


@njit(cache=True)
def plan15(th, s, N, both):
    n = len(th)
    A = np.zeros(n, np.int64); B = np.zeros(n, np.int64); S = np.zeros(n, np.int64)
    k = 0; armed = True; pos = 0; a = 0
    for t in range(n):
        x = th[t]
        if x != x:
            continue
        if pos != 0:
            flip_long = pos == -1 and x <= -s
            flip_short = pos == 1 and x >= s
            if abs(x) < s / 2 or t - a >= N or flip_long or flip_short:
                A[k] = a; B[k] = t; S[k] = pos; k += 1
                pos = 0
                armed = abs(x) < s / 2
                if flip_long:
                    pos = 1; a = t
                elif flip_short and both:
                    pos = -1; a = t
            continue
        if not armed:
            if abs(x) < s / 2:
                armed = True
            continue
        if x <= -s:
            pos = 1; a = t
        elif x >= s and both:
            pos = -1; a = t
    if pos != 0 and a < n - 1:
        A[k] = a; B[k] = n - 1; S[k] = pos; k += 1
    return A[:k], B[:k], S[:k]


def run15_bars(o, h, l, c, dates_int, atr, th, prm):
    """Idea 15 on daily bars (16:00-to-16:00): (a, b, side, xi, xp, how, gross pnl)."""
    a, b, side = plan15(th, prm["s"], prm["N"], prm["side"] == "both")
    ok = np.isfinite(atr[a]) if len(a) else np.zeros(0, bool)
    a, b, side = a[ok], b[ok], side[ok]
    S = c[a] - side * 3.0 * atr[a]
    nanv = np.full(len(a), np.nan)
    xi, xp, how, pnl = E.daily_walk(o, h, l, c, dates_int, a, b, side, S, c[a].copy(), nanv, nanv)
    return a, b, side, xi, xp, how, pnl


def run15(k, th_on_days, prm):
    a, b, side, xi, xp, how, pnl = run15_bars(k.xO, k.xH, k.xL, k.dC, k.dn, k.atr, th_on_days, prm)
    tr = pd.DataFrame({"dE": a, "dX": xi, "ep": k.dC[a], "xp": xp, "side": side, "etype": 0, "how": how,
                       "hold": (k.dn[xi] - k.dn[a]) * 1440.0})
    return tr, pnl


# =========================================================================== idea 16: dash for cash
I16 = {"theta": ["0", "-0.5sd"], "entry": ["close_D-1", "noon_D"], "exit": ["T-1", "T+3"], "cal": ["adjusted", "fixed_T-3"]}


def month_table(dates):
    """For data dates: indices of month-end days T (true NYSE month-ends present in the data)."""
    me = cal.is_month_end(dates)
    return np.flatnonzero(me)


def _locate(dates, day):
    i = np.searchsorted(dates, day)
    return int(i) if i < len(dates) and dates[i] == day else -1


def plan16(dates, C, T_idx, prm, shift=0):
    """Planned trades (a, b, entry kind) for idea 16; shift moves every month's T by `shift` data days (placebo)."""
    out = []
    r5 = np.r_[np.full(5, np.nan), C[5:] / C[:-5] - 1]
    n = len(dates)
    for T0 in T_idx:
        T = T0 + shift
        if T < 8 or T + 3 >= n or (prm["theta"] != "0" and T < 260):
            continue
        s = 3 if prm["cal"] == "fixed_T-3" else cal.settlement_lag(dates[T])
        Dd = T - s
        w0, w1 = Dd - 6, Dd - 1
        if w0 < 0:
            continue
        rw = C[w1] / C[w0] - 1
        if prm["theta"] == "0":
            thr = 0.0
        elif prm["theta"] == "none":
            thr = np.inf
        else:
            win = r5[max(0, w1 - 252):w1 + 1]
            win = win[np.isfinite(win)]
            if len(win) < 100:
                continue
            thr = -0.5 * win.std(ddof=1)
        if not rw <= thr:
            continue
        x = T - 1 if prm["exit"] == "T-1" else T + 3
        if prm["entry"] == "close_D-1":
            a = Dd - 1
            if x <= a:
                continue
            out.append((a, x, 0))
        else:
            a = Dd
            if x < a:
                continue
            out.append((a, x, 1))
    return out


def run16(k, T_idx, prm, shift=0, noon=None):
    """Idea 16 on 16:00-to-16:00 bars of market k; noon = (price at 12:00, high/low after 12:00) per day."""
    plan = plan16(k.dates, k.dC, T_idx, prm, shift)
    if not plan:
        return empty_trades(), np.zeros(len(k.dn))
    a = np.array([p[0] for p in plan], np.int64); b = np.array([p[1] for p in plan], np.int64)
    kind = np.array([p[2] for p in plan])
    if noon is None:
        noon = noon_arrays(k)
    p12, h12, l12 = noon
    ep = np.where(kind == 1, p12[a], k.dC[a])
    ph = np.where(kind == 1, h12[a], np.nan); pl = np.where(kind == 1, l12[a], np.nan)
    at = np.where(kind == 1, k.atr_prev[a], k.atr[a])
    ok = np.isfinite(ep) & np.isfinite(at)
    a, b, ep, ph, pl, at, kind = a[ok], b[ok], ep[ok], ph[ok], pl[ok], at[ok], kind[ok]
    side = np.ones(len(a), np.int64)
    S = ep - 3.0 * at
    xi, xp, how, pnl = E.daily_walk(k.xO, k.xH, k.xL, k.dC, k.dn, a, b, side, S, ep, ph, pl)
    hold = (k.dn[xi] - k.dn[a]) * 1440.0 - np.where(kind == 1, 240.0, 0.0)
    tr = pd.DataFrame({"dE": a, "dX": xi, "ep": ep, "xp": xp, "side": side, "etype": 0, "how": how, "hold": hold})
    return tr, pnl


def noon_arrays(k):
    p12, i12 = k.price_before(np.arange(len(k.dn)), 1200)
    h12 = np.full(len(k.dn), np.nan); l12 = np.full(len(k.dn), np.nan)
    for d in range(len(k.dn)):
        if i12[d] >= 0 and i12[d] < k.rth_last[d]:
            h12[d] = k.h[i12[d] + 1:k.rth_last[d] + 1].max(); l12[d] = k.l[i12[d] + 1:k.rth_last[d] + 1].min()
        elif i12[d] >= 0:
            h12[d] = l12[d] = k.c[i12[d]]
    p12 = np.where(k.half, np.nan, p12)
    return p12, h12, l12


# =========================================================================== idea 17: FOMC afternoon
def i17_versions():
    v = []
    for ix, p in grid({"E": [30, 50, 60], "X": ["16:00", "next10:00", "next16:00"], "T": ["none", "retrace"]}):
        v.append(("R", ix, p))
    for ix, p in grid({"exit": ["15:30", "16:00"]}):
        v.append(("C", ix, p))
    for ix, p in grid({"m": [0.25, 0.5], "exit": ["16:00", "next10:00"]}):
        v.append(("F", ix, p))
    for ix, p in grid({"m": [0.25, 0.5], "exit": ["16:00", "next10:00"]}):
        v.append(("M", ix, p))
    return v


def _span(k, i0, i1):
    hi = np.full(len(i0), np.nan); lo = np.full(len(i0), np.nan)
    for j in range(len(i0)):
        if i0[j] >= 0 and i1[j] >= i0[j]:
            hi[j] = k.h[i0[j]:i1[j] + 1].max(); lo[j] = k.l[i0[j]:i1[j] + 1].min()
    return hi, lo


def i17_alldays(k, fam, prm, touch=False):
    """The version's trade on EVERY eligible day (non-half day with a next trading day)."""
    n = len(k.dn)
    d = np.arange(n - 1)
    d = d[~k.half[d]]
    nxt_ok = (k.dn[d + 1] - k.dn[d]) <= 4
    if fam == "R":
        E_ = prm["E"]
        p10, _ = k.price_before(d, 1410)
        pE, iE = k.price_before(d, 1400 + E_)
        m = pE / p10 - 1
        ok = (iE >= 0) & np.isfinite(m) & (np.abs(m) >= 0.001)
        i0 = k.at(d, 1400)
        hi, lo = _span(k, i0, iE)
        rng = hi - lo
        side = -np.sign(m)
        S = np.where(side < 0, hi + 0.5 * rng, lo - 0.5 * rng)
        T = p10 if prm["T"] == "retrace" else np.full(len(d), np.nan)
        if prm["X"] == "16:00":
            ix = k.rth_last[d]
        elif prm["X"] == "next10:00":
            ix = k.before(np.minimum(d + 1, n - 1), 1000); ok &= nxt_ok & (ix >= 0)
        else:
            ix = k.rth_last[np.minimum(d + 1, n - 1)]; ok &= nxt_ok
        ok &= np.isfinite(S) & (i0 >= 0)
        sel = np.flatnonzero(ok)
        return minute_trades(k, d[sel], iE[sel], pE[sel], side[sel], S[sel], T[sel], ix[sel], 0, touch=touch)
    if fam == "C":
        p50, _ = k.price_before(d, 1350); p20, _ = k.price_before(d, 1420)
        pE, iE = k.price_before(d, 1430)
        mv = p20 / p50 - 1
        ok = (iE >= 0) & np.isfinite(mv) & (np.abs(mv) >= 0.001)
        ix = k.before(d, 1530) if prm["exit"] == "15:30" else k.rth_last[d]
        ok &= ix > iE
        sel = np.flatnonzero(ok)
        nanv = np.full(len(sel), np.nan)
        return minute_trades(k, d[sel], iE[sel], pE[sel], np.sign(mv[sel]), nanv, nanv, ix[sel], 0)
    # F and M
    p55, _ = k.price_before(d, 1355)
    pE, iE = k.price_before(d, 1500)
    Dm = pE - p55
    at = k.atr_prev[d]
    ok = (iE >= 0) & np.isfinite(Dm) & np.isfinite(at) & (np.abs(Dm) >= prm["m"] * at) & (Dm != 0)
    i0 = k.at(d, 1400)
    hi, lo = _span(k, i0, iE)
    rng = hi - lo
    if fam == "F":
        side = np.sign(Dm); S = np.where(side > 0, lo, hi)
    else:
        side = -np.sign(Dm); S = np.where(side < 0, hi + 0.5 * rng, lo - 0.5 * rng)
    if prm["exit"] == "16:00":
        ix = k.rth_last[d]
    else:
        ix = k.before(np.minimum(d + 1, n - 1), 1000); ok &= nxt_ok & (ix >= 0)
    ok &= np.isfinite(S) & (i0 >= 0)
    sel = np.flatnonzero(ok)
    nanv = np.full(len(sel), np.nan)
    return minute_trades(k, d[sel], iE[sel], pE[sel], side[sel], S[sel], nanv, ix[sel], 0)


# =========================================================================== idea 18: news morning
def i18_versions():
    v = []
    for ix, p in grid({"k": [1.0, 1.5], "exit": ["11:00", "16:00"]}):
        v.append(("A", ix, p))
    for ix, p in grid({"g": [0.25, 0.5], "exit": ["16:00", "2R"]}):
        v.append(("B", ix, p))
    for ix, p in grid({"set": ["CPI+NFP", "FOMC", "all"], "first": ["10:00", "10:30"]}):
        v.append(("N", ix, p))
    for ix, p in grid({"range": ["pre", "candle"], "tgt": ["2R", "3R", "none"]}):
        v.append(("S", ix, p))
    return v


class News:
    """Per-day arrays for idea 18 (computed once per market)."""

    def __init__(self, k):
        n = len(k.dn)
        d = np.arange(n)
        self.p825, self.i825 = k.price_before(d, 825)
        self.p845, _ = k.price_before(d, 845)
        self.a825 = k.at(d, 825)
        self.b1100 = k.before(d, 1100)
        self.a830 = k.at(d, 830); self.a831 = k.at(d, 831)
        self.b1000 = k.before(d, 1000)
        self.a800 = k.at(d, 800); self.b830 = k.before(d, 830)
        self.pre_hi, self.pre_lo = _span(k, self.a800, self.b830)
        self.c_hi = np.where(self.a830 >= 0, k.h[np.maximum(self.a830, 0)], np.nan)
        self.c_lo = np.where(self.a830 >= 0, k.l[np.maximum(self.a830, 0)], np.nan)
        # ATR14 of 5-minute bars 07:20-08:29 (14 completed bars before 08:30, plus 07:15 for the first prev close)
        self.atr5 = np.full(n, np.nan)
        a715 = k.at(d, 715, within=5)
        for j in range(n):
            if a715[j] < 0 or self.b830[j] < 0:
                continue
            seg = slice(a715[j], self.b830[j] + 1)
            tt = k.t[seg] % 1440
            blk = (tt - (7 * 60 + 15)) // 5
            hh, ll, cc = k.h[seg], k.l[seg], k.c[seg]
            trs = []
            prevc = np.nan
            for bk in range(15):
                m = blk == bk
                if not m.any():
                    continue
                hb, lb, cb = hh[m].max(), ll[m].min(), cc[m][-1]
                if bk >= 1 and np.isfinite(prevc):
                    trs.append(max(hb - lb, abs(hb - prevc), abs(lb - prevc)))
                prevc = cb
            if len(trs) >= 10:
                self.atr5[j] = float(np.mean(trs))
        self.p945, self.i945 = k.price_before(d, 945)


@njit(cache=True)
def _plan_a(days, p825, p845, a825, b1100, o, h, l, kk):
    n = len(days)
    side = np.zeros(n, np.int64); fi = np.full(n, -1, np.int64); fp = np.zeros(n); stop = np.zeros(n)
    hist = np.full(n, np.nan)
    for j in range(n):
        d = days[j]
        hist[j] = abs(p845[d] - p825[d])
        if j < 12:
            continue
        w = hist[j - 12:j]
        w = w[~np.isnan(w)]
        if len(w) < 8 or a825[d] < 0 or b1100[d] < 0 or p825[d] != p825[d]:
            continue
        M = np.median(w)
        if M <= 0:
            continue
        P0 = p825[d]
        s, i, px = E.bracket_fill(o, h, l, a825[d], b1100[d], P0 + kk * M, P0 - kk * M)
        if s != 0:
            side[j] = s; fi[j] = i; fp[j] = px; stop[j] = P0
    return side, fi, fp, stop


def i18_trades(k, nw, fam, prm, days, grid_trades=None, touch=False):
    """Idea 18 version on the sorted day-index set `days` (real events or a placebo set)."""
    days = np.asarray(days, np.int64)
    if fam == "A":
        side, fi, fp, stop = _plan_a(days, nw.p825, nw.p845, nw.a825, nw.b1100, k.o, k.h, k.l, float(prm["k"]))
        sel = np.flatnonzero(side != 0)
        d = days[sel]
        ix = nw.b1100[d] if prm["exit"] == "11:00" else k.rth_last[d]
        ix = np.maximum(ix, fi[sel])
        nanv = np.full(len(sel), np.nan)
        return minute_trades(k, d, fi[sel], fp[sel], side[sel], stop[sel], nanv, ix, 1, same=True)
    if fam == "B":
        p = nw.p945[days]; pc = k.prev_close[days]; at = k.atr_prev[days]; op = k.dO[days]
        up = (p >= pc + prm["g"] * at) & (p > op)
        dn = (p <= pc - prm["g"] * at) & (p < op)
        side = np.where(up, 1, np.where(dn, -1, 0))
        ok = (side != 0) & (nw.i945[days] >= 0)
        d = days[ok]; side = side[ok]
        hi, lo = _span(k, k.rth_first[d], nw.i945[d])
        S = np.where(side > 0, lo, hi)
        ep = nw.p945[d]
        R = np.abs(ep - S)
        T = ep + side * 2 * R if prm["exit"] == "2R" else np.full(len(d), np.nan)
        good = R > 0
        return minute_trades(k, d[good], nw.i945[d][good], ep[good], side[good], S[good], T[good],
                             k.rth_last[d][good], 0, touch=touch)
    if fam == "S":
        if prm["range"] == "pre":
            hi, lo, i0 = nw.pre_hi[days], nw.pre_lo[days], nw.a830[days]
        else:
            hi, lo, i0 = nw.c_hi[days], nw.c_lo[days], nw.a831[days]
        b = 0.1 * nw.atr5[days]
        up = np.round((hi + b) / TICK) * TICK; dn = np.round((lo - b) / TICK) * TICK
        i1 = nw.b1000[days]
        rows = []
        for j in range(len(days)):
            if i0[j] < 0 or i1[j] < i0[j] or not (np.isfinite(up[j]) and np.isfinite(dn[j])) or up[j] <= dn[j]:
                continue
            s, i, px = E.bracket_fill(k.o, k.h, k.l, i0[j], i1[j], up[j], dn[j])
            if s == 0:
                continue
            stop = dn[j] if s > 0 else up[j]
            R = abs(px - stop)
            if R <= 0:
                continue
            tg = np.nan if prm["tgt"] == "none" else px + s * {"2R": 2, "3R": 3}[prm["tgt"]] * R
            rows.append((days[j], i, px, s, stop, tg, max(i1[j], i)))
        if not rows:
            return empty_trades()
        r = np.array(rows, float)
        return minute_trades(k, r[:, 0].astype(int), r[:, 1].astype(int), r[:, 2], r[:, 3].astype(int), r[:, 4],
                             r[:, 5], r[:, 6].astype(int), 1, same=True, touch=touch)
    # N: noise area trades precomputed on the RTH grid for every day (grid_trades: {first check: frame})
    g = grid_trades[prm["first"]]
    return g[np.isin(g.dE.to_numpy(), days)].reset_index(drop=True)


# =========================================================================== noise area on the RTH grid
CHECKS = {"10:00": np.arange(29, 360, 30), "10:30": np.arange(59, 360, 30)}


def noise_inputs(g):
    """sigma (14 prior days), first-bar bands, validity on an r5m Grid."""
    dist = np.abs(g.c / g.o[:, :1] - 1.0)
    cs = np.vstack([np.zeros(g.c.shape[1]), np.cumsum(dist, axis=0)])
    sig = np.full(dist.shape, np.nan)
    idx = np.arange(14, len(dist))
    sig[idx] = (cs[idx] - cs[idx - 14]) / 14
    ub0 = np.fmax(g.o[:, 0], g.prev); lb0 = np.fmin(g.o[:, 0], g.prev)
    valid = np.isfinite(sig[:, 0]) & np.isfinite(g.prev)
    return np.nan_to_num(sig), np.nan_to_num(ub0), np.nan_to_num(lb0), valid


def noise_run(g, allow, first="10:00", inputs=None):
    """Noise-area trades on grid g with a per-day allowed direction -> frame with grid-day index gd."""
    sig, ub0, lb0, valid = inputs if inputs is not None else noise_inputs(g)
    di, sd, en, ex, eb, xb, k = E.noise_day_trades(g.o, g.h, g.l, g.c, g.vwap, sig, ub0, lb0, valid,
                                                   np.asarray(allow, np.int64), CHECKS[first], 1.0)
    return pd.DataFrame({"gd": di, "side": sd, "ep": en, "xp": ex, "eb": eb, "xb": xb})


def grid_to_market(k, g):
    """Map grid days (ordinals) to market day indices (-1 if absent)."""
    pos = np.searchsorted(k.ord, g.days)
    pos = np.minimum(pos, len(k.ord) - 1)
    return np.where(k.ord[pos] == g.days, pos, -1)


def noise_frame(k, g, tr, gmap):
    d = gmap[tr.gd.to_numpy()]
    ok = d >= 0
    tr = tr[ok]
    d = d[ok]
    g_ = tr.side.to_numpy() * (tr.xp.to_numpy() / tr.ep.to_numpy() - 1) * 100
    return pd.DataFrame({"dE": d, "dX": d, "ep": tr.ep.to_numpy(), "xp": tr.xp.to_numpy(), "side": tr.side.to_numpy(),
                         "etype": 0, "how": 0, "hold": (tr.xb.to_numpy() - tr.eb.to_numpy()).astype(float),
                         "gE": g_, "gX": 0.0})


# =========================================================================== idea 19: month-end last hour
I19 = {"c": [0.01, 0.02], "E": [1430, 1500], "scope": ["all", "quarter"]}


def mtd_spread(k):
    """Per day d: month-to-date SPY - IEF return from the last month-end close before d-1 to the close of d-1."""
    eq, bd = data.signal_legs(k.dates)
    me = cal.is_month_end(k.dates)
    n = len(k.dn)
    last_me = np.maximum.accumulate(np.where(me, np.arange(n), -1))
    out = np.full(n, np.nan)
    p = np.arange(n) - 1
    ok = p >= 0
    base = np.where(ok, last_me[np.maximum(p, 0)], -1)
    ok &= base >= 0
    pp, bb = p[ok], base[ok]
    out[ok] = (eq[pp] / eq[bb] - 1) - (bd[pp] / bd[bb] - 1)
    return out


def i19_alldays(k, spread, prm):
    """Version trades on every non-half day with |spread| >= c."""
    n = len(k.dn)
    d = np.arange(1, n)
    d = d[~k.half[d]]
    sp = spread[d]
    ok = np.isfinite(sp) & (np.abs(sp) >= prm["c"])
    pE, iE = k.price_before(d, prm["E"])
    at = k.atr_prev[d]
    ok &= (iE >= 0) & np.isfinite(at) & (iE < k.rth_last[d])
    sel = np.flatnonzero(ok)
    d = d[sel]
    side = -np.sign(sp[sel]).astype(np.int64)
    S = pE[sel] - side * 0.5 * at[sel]
    nanv = np.full(len(d), np.nan)
    return minute_trades(k, d, iE[sel], pE[sel], side, S, nanv, k.rth_last[d], 0)


# =========================================================================== idea 20: noise area with flows
def i20_versions():
    v = []
    for ix, p in grid({"s": [0.005, 0.01], "signal": ["threshold", "both", "calendar"]}):
        v.append(("F", ix, {**p, "nonflow": "none"}))
    for ix, p in grid({"s": [0.005, 0.01]}):
        v.append(("G", ix, {"s": p["s"], "signal": "both", "nonflow": "normal"}))
    return v


def flow_signals(k):
    """Th(t) and Cal(t) on the market's days (value at the close of day index t)."""
    days, th = th_calendar()
    th_d = data.align(pd.Series(th, index=days), k.dates, limit=0)
    eq, bd = data.signal_legs(k.dates)
    caldr = E.calendar_drift(eq, bd, cal.is_month_end(k.dates))
    # last 5 trading days of each month (NYSE calendar)
    nxt_month = (k.dates.astype("datetime64[M]") + 1).astype("datetime64[D]")
    left = np.busday_count(k.dates, nxt_month, holidays=cal.HOL)
    return th_d, caldr, left <= 5


def flow_direction(th_d, caldr, last5, prm, shift=0):
    """Allowed direction on each market day d from the signals at d-1 (shift = placebo day shift)."""
    n = len(th_d)
    th_p = np.r_[np.nan, th_d[:-1]]; cal_p = np.r_[np.nan, caldr[:-1]]
    if shift:
        th_p = np.roll(th_p, shift); cal_p = np.roll(cal_p, shift)
        if shift > 0:
            th_p[:shift] = np.nan; cal_p[:shift] = np.nan
        else:
            th_p[shift:] = np.nan; cal_p[shift:] = np.nan
    s = prm["s"]
    dth = np.where(np.abs(np.nan_to_num(th_p)) >= s, -np.sign(np.nan_to_num(th_p)), 0)
    dca = np.where(last5 & (np.abs(np.nan_to_num(cal_p)) >= s), -np.sign(np.nan_to_num(cal_p)), 0)
    if prm["signal"] == "threshold":
        dirn = dth
    elif prm["signal"] == "calendar":
        dirn = dca
    else:
        dirn = np.where(dth != 0, dth, dca)
    allow = np.where(dirn > 0, 1, np.where(dirn < 0, -1, 2 if prm["nonflow"] == "normal" else 0))
    return allow.astype(np.int64), dirn.astype(np.int64)
