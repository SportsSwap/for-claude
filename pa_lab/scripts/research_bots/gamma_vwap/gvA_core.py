"""Tester gvA (VWAP vs gamma flip, rules A and B): day regimes from values dated BEFORE the day, regular-hours 5-minute
features, the trade engine (strict / TradingView way), reports. Rules: results/research_bots/gamma_vwap/DECLARATION.md
with addendum gvA-1. Grids, costs and periods are reused read-only from intraday11 (i11b_core) and round 7 T2."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "intraday11"))
import i11b_core as K  # noqa: E402

T2, lc = K.T2, K.lc
OUT = LAB / "results" / "research_bots" / "gamma_vwap"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/gvA")
SCR.mkdir(parents=True, exist_ok=True)
NB, RTH = 78, 390
CUT = pd.Timestamp("2026-01-01")
GEXF = LAB / "data" / "gamma" / "sqzme_dix_gex.csv"


# ------------------------------------------------------------------ daily values, always the last one dated before the day
def series(path, col):
    g = pd.read_csv(path, parse_dates=["date"])
    g = g[g["date"] < CUT].dropna(subset=[col]).sort_values("date")
    return np.array([x.toordinal() for x in g["date"].dt.date], np.int64), g[col].to_numpy(float)


def rank252(v, n=251):
    """Share of the n values BEFORE this one at or below it (TradingView's ta.percentrank(v, 251) / 100)."""
    v = np.asarray(v, float)
    out = np.full(len(v), np.nan)
    if len(v) > n:
        w = np.lib.stride_tricks.sliding_window_view(v, n + 1)
        out[n:] = (w[:, :-1] <= v[n:, None]).mean(axis=1)
    return out


def before(days, dates, vals):
    """For each day the last value dated strictly before it (nan if none, or older than 5 days)."""
    i = np.searchsorted(dates, days, side="left") - 1
    ok = (i >= 0) & (np.asarray(days) - dates[np.maximum(i, 0)] <= 5)
    return np.where(ok, np.asarray(vals, float)[np.maximum(i, 0)], np.nan)


def gex(days):
    d, v = series(GEXF, "gex")
    return before(days, d, v), before(days, d, rank252(v))


def vix_rank(days):
    d, v = series(LAB / "data" / "yahoo" / "^VIX.csv", "close")
    return before(days, d, rank252(v))


REG = ("sign", "half", "quarter")


def regimes(days):
    """{(name, kind): bool per day}; kind = brake / gas."""
    g, r = gex(days)
    with np.errstate(invalid="ignore"):
        return {("sign", "brake"): g > 0, ("sign", "gas"): g < 0, ("half", "brake"): r >= 0.5, ("half", "gas"): r < 0.5,
                ("quarter", "brake"): r >= 0.75, ("quarter", "gas"): r < 0.25}


def regimes_vix(days):
    """The same split by VIX's rank (low = brake); the 'sign' cut gives the same p1 share of days as GEX > 0."""
    r = vix_rank(days); g, _ = gex(days)
    p1 = (days < K.d(2021, 10, 1)) & np.isfinite(r) & np.isfinite(g)
    cut = float(np.quantile(r[p1], (g[p1] > 0).mean()))
    with np.errstate(invalid="ignore"):
        return {("sign", "brake"): r <= cut, ("sign", "gas"): r > cut, ("half", "brake"): r < 0.5, ("half", "gas"): r >= 0.5,
                ("quarter", "brake"): r < 0.25, ("quarter", "gas"): r >= 0.75, "cut": cut}


# ------------------------------------------------------------------ grids
def load(mk="NQ"):
    """Regular-hours minute grid {days,o,h,l,c,v,present,half}, full days and 13:00 half days, cut at 2025."""
    f = SCR / f"rth_{mk}.npz"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            return {k: z[k] for k in z.files}
    if mk == "NQ":
        e, half = K.load()
    else:
        import r5m_data
        m = r5m_data.load_minutes(T2.MK[mk]["sym"])
        full = T2.r5_days(mk)
        hd = np.setdiff1d(K.half_days(), full)
        loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(T2.NY).dt.tz_localize(None).to_numpy()
        dy = loc.astype("datetime64[D]")
        k = ((loc - dy) // np.timedelta64(1, "m")).astype(np.int64) - 570
        o = dy.astype(np.int64) + 719163
        sel = (k >= 0) & (k < 210) & np.isin(o, hd)
        cnt = pd.Series(k[sel]).groupby(o[sel]).agg(["size", "min", "max"])
        good = cnt.index[(cnt["size"] >= 195) & (cnt["min"] == 0) & (cnt["max"] >= 205)].to_numpy(np.int64)
        days = np.sort(np.r_[full, good])
        e = T2.build_ext(m, days)
        half = np.isin(days, good)
        keep = days <= T2.LAST_DAY
        e = {a: b[keep] for a, b in e.items()}; half = half[keep]
    g = {k: (v if k == "days" else v[:, K.RTH0:K.EXT].copy()) for k, v in e.items()}
    g["half"] = half
    np.savez(f, **g)
    return g


def rth(e, half):
    return {**{k: (v if k == "days" else v[:, K.RTH0:K.EXT].copy()) for k, v in e.items()}, "half": np.asarray(half, bool)}


class Day5:
    """5-minute features of a regular-hours grid. Every value at bar j uses bars up to and including j only."""

    def __init__(self, g, mk="NQ"):
        self.mk = mk
        self.days = g["days"]; n = len(self.days)
        self.o, self.h, self.l, self.c = (np.ascontiguousarray(g[k]) for k in "ohlc")
        self.half = np.asarray(g["half"], bool)
        self.end = np.where(self.half, 209, 389)
        self.nb = np.where(self.half, 42, 78)
        gap = np.r_[False, np.diff(self.days) > 5]
        self.o5 = self.o[:, ::5]; self.c5 = self.c[:, 4::5]
        self.h5 = self.h.reshape(n, NB, 5).max(axis=2); self.l5 = self.l.reshape(n, NB, 5).min(axis=2)
        self.v5 = g["v"].reshape(n, NB, 5).sum(axis=2)
        ok = np.arange(NB)[None, :] < self.nb[:, None]
        ix = np.flatnonzero(ok.ravel())
        H, L, C, V = (getattr(self, k + "5").ravel()[ix] for k in "hlcv")
        pc = np.r_[np.nan, C[:-1]]
        pc[(ix % NB == 0) & np.repeat(gap, NB)[ix]] = np.nan
        self.atr = self._grid(K.rma(np.fmax(H, pc) - np.fmin(L, pc), 14), ix)
        cs = np.r_[0.0, np.cumsum(V)]
        a20 = np.full(len(V), np.nan)
        a20[20:] = (cs[20:-1] - cs[:-21]) / 20
        self.act = self._grid(np.where(a20 > 0, V / np.where(a20 > 0, a20, 1), np.nan), ix)
        tp = (self.h5 + self.l5 + self.c5) / 3
        cv = np.cumsum(self.v5, axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.vwap = np.cumsum(tp * self.v5, axis=1) / np.where(cv > 0, cv, np.nan)
        self.twap = np.cumsum(tp, axis=1) / np.arange(1, NB + 1)[None, :]
        self.dayl = np.minimum.accumulate(self.l5, axis=1)

    def _grid(self, x, ix):
        out = np.full(len(self.days) * NB, np.nan); out[ix] = x
        return out.reshape(-1, NB)

    def window(self, first):
        """Signal bars: index >= first, closing at least an hour before the session's end."""
        j = np.arange(NB)[None, :]
        return (j >= first) & (j <= self.nb[:, None] - 13)


def prior(x, n, how):
    """Highest / lowest of the n bars before bar j of the same day; nan if the day does not have n earlier bars."""
    out = np.full(x.shape, np.nan)
    w = np.lib.stride_tricks.sliding_window_view(x, n, axis=1)
    out[:, n:] = (w.max(axis=2) if how == "max" else w.min(axis=2))[:, :-1]
    return out


# ------------------------------------------------------------------ signals
RANGES = ("first hour", "roll 60", "roll 120")
EXITS = ("range high", "60 min", "120 min")
EXITS_B = ("day low", "60 min", "120 min")


def levels(D, rng):
    if rng == "first hour":
        j = np.arange(NB)[None, :] >= 12
        hi = np.where(j, D.h5[:, :12].max(axis=1)[:, None], np.nan)
        lo = np.where(j, D.l5[:, :12].min(axis=1)[:, None], np.nan)
        return hi, lo
    n = 12 if rng == "roll 60" else 24
    return prior(D.h5, n, "max"), prior(D.l5, n, "min")


def sig_a(D, rng, side=1, line="vwap", absorb=False, need=1):
    """Rule A. side -1 = the mirror short at the range high. line = vwap / twap / None (no line condition)."""
    hi, lo = levels(D, rng)
    R = hi - lo
    if side > 0:
        edge, far, tip, c, ln = lo, hi, D.l5, D.c5, None if line is None else getattr(D, line)
    else:                                                       # the same rule on prices turned upside down
        edge, far, tip, c, ln = -hi, -lo, -D.h5, -D.c5, None if line is None else -getattr(D, line)
    lim = edge + 0.1 * R
    with np.errstate(invalid="ignore"):
        cnt = np.zeros(R.shape)
        for k in range(1, 13):
            cnt[:, k:] += tip[:, :-k] <= lim[:, k:]
        ok = D.window(12) & (R > 0) & (tip <= lim) & (c > edge) & (cnt >= need) & (c < far)
        if ln is not None:
            ok &= c > ln
        ab = (D.act >= 1.5) & ((D.c5 >= (D.h5 + D.l5) / 2) if side > 0 else (D.c5 <= (D.h5 + D.l5) / 2))
        above = c > (D.vwap if side > 0 else -D.vwap)
    if absorb:
        ok &= ab
    return {"ok": ok, "side": side, "stop": side * (np.minimum(edge, tip) - 0.1 * R), "tgt": side * far,
            "absorb": ab, "above": above}


def sig_b(D, k=0.5, line="vwap"):
    ln = getattr(D, line)
    with np.errstate(invalid="ignore"):
        bel = D.c5 < ln
        run = np.zeros(bel.shape, bool)
        w = np.lib.stride_tricks.sliding_window_view(bel, 6, axis=1).all(axis=2)
        run[:, 6:] = w[:, :-1]
        ok = D.window(5) & run & (D.h5 >= ln - 0.1 * D.atr) & bel & (D.c5 < D.o5) & (D.c5 > D.dayl)
    st = np.maximum(ln, D.h5) + k * D.atr
    return {"ok": ok & np.isfinite(st), "side": -1, "stop": st, "tgt": D.dayl, "absorb": np.zeros_like(ok), "above": ~bel}


# ------------------------------------------------------------------ engine
@njit(cache=True)
def _run(O, H, L, C, ok, side, stop, tgt, usetgt, hold, end, tv, maxday):
    n, nb = ok.shape
    out = np.zeros((n * maxday, 9)); k = 0
    for i in range(n):
        free = 0                                     # first signal bar allowed
        cnt = 0
        for j in range(nb):
            if cnt >= maxday:
                break
            if j < free or not ok[i, j]:
                continue
            b0 = 5 * (j + 1)
            if b0 > end[i]:
                break
            fp = O[i, b0]; st = stop[i, j]; tg = tgt[i, j] if usetgt else np.nan
            xend = min(end[i], b0 + hold - 1) if hold > 0 else end[i]
            px = C[i, xend]; xb = xend; xt = 1; timed = True
            S = side * st; T = side * tg if usetgt else np.inf
            for b in range(b0, xend + 1):
                o = side * O[i, b]
                up = side * H[i, b] if side > 0 else side * L[i, b]
                dn = side * L[i, b] if side > 0 else side * H[i, b]
                r = 0
                if o <= S:
                    r = 1; p = o
                elif tv:
                    if o >= T:
                        r = 2; p = o
                    else:
                        hs = dn <= S; ht = up >= T
                        if hs and ht:
                            r = 2 if (up - o) < (o - dn) else 1
                        elif hs:
                            r = 1
                        elif ht:
                            r = 2
                        p = S if r == 1 else T
                else:
                    if dn <= S:
                        r = 1; p = S
                    elif o > T:
                        r = 2; p = o
                    elif up > T:
                        r = 2; p = T
                if r:
                    px = side * p; xb = b; xt = 1 if r == 1 else 0; timed = False
                    break
            out[k, 0] = i; out[k, 1] = j; out[k, 2] = fp; out[k, 3] = px; out[k, 4] = b0; out[k, 5] = xb
            out[k, 6] = abs(fp - st); out[k, 7] = xt; out[k, 8] = timed
            k += 1; cnt += 1
            free = (xb // 5) + (1 if timed else 0)
    return out[:k]


def trades(D, sig, ex, way=0, maxday=2):
    """All trades of one version on ALL days (the regime is one label a day, so it is a filter on this frame)."""
    usetgt = ex in ("range high", "day low")
    hold = 0 if usetgt else int(ex.split()[0])
    r = _run(D.o, D.h, D.l, D.c, sig["ok"], float(sig["side"]), sig["stop"], sig["tgt"], usetgt, hold, D.end, bool(way), maxday)
    i, j = r[:, 0].astype(np.int64), r[:, 1].astype(np.int64)
    t = T2.frame(day=D.days[i], side=sig["side"], entry=r[:, 2], exit=r[:, 3], ebar=r[:, 4].astype(np.int64),
                 xbar=r[:, 5].astype(np.int64), risk=r[:, 6], et=1, xt=r[:, 7].astype(np.int64), mkt=D.mk) if len(r) else T2.empty_frame()
    return t.assign(timed=r[:, 8].astype(bool), absorb=sig["absorb"][i, j], above=sig["above"][i, j], row=i)


def keep(t, mask):
    return t[mask[t["row"].to_numpy(np.int64)]].reset_index(drop=True)


# ------------------------------------------------------------------ versions
def sets():
    """{key: (rule, signal kwargs, exit)}: the 18 + 6 trade sets; a version = a set and a regime."""
    out = {}
    for r in RANGES:
        for a in (True, False):
            for x in EXITS:
                out["A", r, a, x] = ({"rng": r, "absorb": a}, x)
    for k in (0.5, 1.0):
        for x in EXITS_B:
            out["B", k, x] = ({"k": k}, x)
    return out


def versions():
    """[(name, rule, regime name, set key, grid index)]"""
    out = []
    for key in sets():
        for ig, g in enumerate(REG):
            if key[0] == "A":
                ix = (ig, RANGES.index(key[1]), 0 if key[2] else 1, EXITS.index(key[3]))
                nm = f"{g} | {key[1]} | absorption {'on' if key[2] else 'off'} | {key[3]}"
            else:
                ix = (ig, 0 if key[1] == 0.5 else 1, EXITS_B.index(key[2]))
                nm = f"{g} | stop {key[1]:g} ATR | {key[2]}"
            out.append((nm, key[0], g, key, ix))
    return out


SENT = {"A": "sign | roll 60 | absorption on | range high", "B": "sign | stop 0.5 ATR | day low"}
KIND = {"A": "brake", "B": "gas"}
OPP = {"brake": "gas", "gas": "brake"}


def all_sets(D, way=0, line="vwap"):
    out = {}
    cache = {}
    for key, (kw, x) in sets().items():
        h = (key[0],) + tuple(kw.values())
        if h not in cache:
            cache[h] = (sig_a if key[0] == "A" else sig_b)(D, line=line, **kw)
        out[key] = trades(D, cache[h], x, way)
    return out


# ------------------------------------------------------------------ both parts in one script (addendum gvA-4)
@njit(cache=True)
def _joint(O, H, L, C, ok, stop, tgt, usetgt, hold, end, tv, maxday):
    """ok / stop / tgt: [2, day, bar]; part 0 buys (A), part 1 sells (B). First signal in time wins; none while in a trade."""
    n, nb = ok.shape[1:]
    out = np.zeros((n * maxday * 2, 10)); k = 0
    one = np.zeros((1, nb), np.bool_)
    for i in range(n):
        cnt = np.zeros(2, np.int64); free = 0
        for j in range(nb):
            if j < free:
                continue
            p = 0 if ok[0, i, j] and cnt[0] < maxday else 1
            if not ok[p, i, j] or cnt[p] >= maxday:
                continue
            one[:] = False; one[0, j] = True
            r = _run(O[i:i + 1], H[i:i + 1], L[i:i + 1], C[i:i + 1], one, 1.0 if p == 0 else -1.0, stop[p, i:i + 1], tgt[p, i:i + 1],
                     usetgt[p], hold[p], end[i:i + 1], tv, 1)
            if len(r) == 0:
                continue
            out[k, :9] = r[0]; out[k, 0] = i; out[k, 9] = p; k += 1; cnt[p] += 1
            free = int(r[0, 5]) // 5 + (1 if r[0, 8] else 0)
    return out[:k]


def joint(D, key_a, key_b, mask_a, mask_b, way=0, maxday=2):
    (ka, xa), (kb, xb) = sets()[key_a], sets()[key_b]
    a, b = sig_a(D, **ka), sig_b(D, **kb)
    tg = [x in ("range high", "day low") for x in (xa, xb)]
    r = _joint(D.o, D.h, D.l, D.c, np.stack([a["ok"] & mask_a[:, None], b["ok"] & mask_b[:, None]]), np.stack([a["stop"], b["stop"]]),
               np.stack([a["tgt"], b["tgt"]]), np.array(tg), np.array([0 if t else int(x.split()[0]) for t, x in zip(tg, (xa, xb))]),
               D.end, bool(way), maxday)
    i = r[:, 0].astype(np.int64); p = r[:, 9].astype(np.int64)
    t = T2.frame(day=D.days[i], side=np.where(p == 0, 1, -1), entry=r[:, 2], exit=r[:, 3], ebar=r[:, 4].astype(np.int64),
                 xbar=r[:, 5].astype(np.int64), risk=r[:, 6], et=1, xt=r[:, 7].astype(np.int64), mkt=D.mk)
    return t.assign(timed=r[:, 8].astype(bool), part=np.where(p == 0, "A", "B"), row=i)
