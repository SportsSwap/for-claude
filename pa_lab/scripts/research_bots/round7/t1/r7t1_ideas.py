"""R7-T1 ideas 1-7 (results/research_bots/round7/t1/<idea>/DECLARATION.md): declared grids and, per version, a
per-session order table + a signal series (side +1 / -1 / 0). The engine (r7t1_engine) turns them into trades.
A table row t is the order that WOULD be placed if session t signalled; the day-shift placebo moves only the signal.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402

IDEAS = ["weak_close_night", "dip_limit_day", "close_pressure_fade", "last_hour_fade", "weak_mornings",
         "pre_holiday", "fear_night"]
NAN = np.nan
UNPLANNED = {"1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11", "2007-01-02",
             "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"}


# ------------------------------------------------------------------ grids
def _grid(idea, dims, ordered, group=()):
    """dims: [(name, values)]; ordered: names with neighbours; group: dims whose value splits neighbour groups."""
    out = []
    names = [d for d, _ in dims]
    for ix in itertools.product(*[range(len(v)) for _, v in dims]):
        p = {"idea": idea}
        for (nm, vals), i in zip(dims, ix):
            p[nm] = vals[i]
        p["ix"] = ix
        p["ordered"] = tuple(nm in ordered for nm in names)
        p["name"] = "|".join(f"{nm}={p[nm]}" for nm in names)
        out.append(p)
    return out


def versions(idea):
    if idea == "weak_close_night":
        return _grid(idea, [("T", ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]), ("E", ["E1", "E2"]),
                            ("X", ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8"]), ("S", ["S0", "S1"]),
                            ("G", ["G0", "G1"])], ordered={"E", "X", "S", "G"})
    if idea == "dip_limit_day":
        lo = _grid(idea, [("side", ["long"]), ("T", ["L1", "L2", "L3"]), ("G", ["G0", "G1"]),
                          ("k", [0.0, 0.25, 0.5, 0.75]), ("W", ["W1", "W2"]), ("X", ["X1", "X2", "X3", "X4"]),
                          ("S", ["S0", "S1", "S2"])], ordered={"G", "k", "W", "X", "S"})
        sh = _grid(idea, [("side", ["short"]), ("T", ["H1", "H2"]), ("G", ["G0"]), ("k", [0.0, 0.25, 0.5]),
                          ("W", ["W1"]), ("X", ["X1", "X2"]), ("S", ["S0", "S1"])], ordered={"k", "X", "S"})
        return lo + sh
    if idea == "close_pressure_fade":
        return _grid(idea, [("z", [1.0, 1.5, 2.0]), ("F", ["off", "on"]), ("X", ["X1", "X2", "X3"]),
                            ("sides", ["both", "long"])], ordered={"z", "F", "X"})
    if idea == "last_hour_fade":
        return _grid(idea, [("k", [1.5, 2.0]), ("X", ["X1", "X2", "X3"]), ("sides", ["both", "long"])],
                     ordered={"k", "X"})
    if idea == "weak_mornings":
        return _grid(idea, [("n", [1, 2, 3]), ("C", ["off", "on"]), ("X", ["X1", "X2", "X3"])],
                     ordered={"n", "C", "X"})
    if idea == "pre_holiday":
        return _grid(idea, [("X", ["X1", "X2", "X3"]), ("C", ["C1", "C2"])], ordered={"X", "C"})
    if idea == "fear_night":
        return _grid(idea, [("p", [70, 85]), ("D", ["off", "on"]), ("W", ["W1", "W2"])], ordered={"p", "D"})
    raise KeyError(idea)


MAIN = {"weak_close_night": "T=T2|E=E1|X=X3|S=S0|G=G0",
        "dip_limit_day": "side=long|T=L1|G=G0|k=0.25|W=W1|X=X1|S=S0",
        "close_pressure_fade": "z=1.5|F=off|X=X1|sides=both",
        "last_hour_fade": "k=1.5|X=X3|sides=both",
        "weak_mornings": "n=2|C=off|X=X3",
        "pre_holiday": "X=X2|C=C1",
        "fear_night": "p=70|D=off|W=W1"}


def neighbours_ok(p, q):
    """q is a +/-1 neighbour of p: same categorical settings, one ordered setting one step away (X groups kept)."""
    diff = [i for i, (a, b) in enumerate(zip(p["ix"], q["ix"])) if a != b]
    if len(diff) != 1 or p["idea"] != q["idea"]:
        return False
    if p["idea"] == "dip_limit_day" and p["side"] != q["side"]:
        return False
    i = diff[0]
    if not p["ordered"][i] or abs(p["ix"][i] - q["ix"][i]) != 1:
        return False
    keys = list(k for k in p if k not in ("idea", "ix", "ordered", "name"))
    nm = keys[i]
    if nm == "X":
        grp = {"weak_close_night": {"X1": 0, "X2": 0, "X3": 0, "X4": 0, "X5": 1, "X6": 1, "X7": 1, "X8": 2},
               "dip_limit_day": {"X1": 0, "X2": 1, "X3": 2, "X4": 2}}.get(p["idea"])
        if grp and grp[p["X"]] != grp[q["X"]]:
            return False
    return True


def robust_scores(vs, vals):
    """Own value averaged with its neighbours' values (vals aligned with vs)."""
    by = {}
    for j, p in enumerate(vs):
        by.setdefault((p["idea"], p.get("side")), []).append(j)
    out = np.full(len(vs), np.nan)
    for js in by.values():
        for j in js:
            nb = [vals[j]] + [vals[q] for q in js if q != j and neighbours_ok(vs[j], vs[q])]
            out[j] = float(np.nanmean(nb))
    return out


# ------------------------------------------------------------------ time look-ups per session
class Times:
    def __init__(self, M):
        self.M = M; self._c = {}
        n = M.n
        self.nxt = np.r_[np.arange(1, n), -1]
        self.has_next = (self.nxt >= 0) & M.lab & np.r_[M.lab[1:], False]

    def before(self, hh, mm, when):
        """Bar index of "price at hh:mm" for each session: when = today / next (next session date) / eve (calendar
        day before the next session). -1 if missing."""
        key = ("b", hh, mm, when)
        if key not in self._c:
            self._c[key] = self._look(rd.at_before, hh, mm, when)
        return self._c[key]

    def open(self, hh, mm, when):
        key = ("o", hh, mm, when)
        if key not in self._c:
            self._c[key] = self._look(rd.at_open, hh, mm, when)
        return self._c[key]

    def _look(self, fn, hh, mm, when):
        M = self.M
        out = np.full(M.n, -1, np.int64)
        if when == "today":
            ok = M.lab
            d = M.dates[ok]; off = 0
        else:
            ok = self.has_next
            d = M.next_date[ok]; off = -1 if when == "eve" else 0
        out[ok] = fn(M.P, rd.wall(d, hh, mm, off))
        return out


def base_table(n):
    return {"kind": np.zeros(n, np.int64), "a": np.full(n, -1, np.int64), "b": np.full(n, -1, np.int64),
            "L": np.full(n, NAN), "sd": np.full(n, NAN), "tabs": np.full(n, NAN), "toff": np.full(n, NAN),
            "x": np.full(n, -1, np.int64), "xo": np.zeros(n, bool), "valid": np.zeros(n, bool)}


def to_requests(tab, sig, lab=None):
    """Requests for the sessions where sig != 0 and the table row is valid."""
    ok = (np.asarray(sig) != 0) & tab["valid"]
    if lab is not None:
        ok &= lab
    idx = np.flatnonzero(ok)
    R = {"sig": idx, "side": np.asarray(sig)[idx]}
    for f in ("kind", "a", "b", "L", "sd", "tabs", "toff", "x", "xo"):
        R[f] = tab[f][idx]
    R["b"] = np.where(R["kind"] == 0, R["a"], R["b"])
    import r7t1_engine as en
    return en.requests(R)


# ------------------------------------------------------------------ shared daily pieces
class Ctx:
    """Per-market cached features, times and partial-session (09:30-15:00) bars."""

    def __init__(self, M, F=None):
        self.M = M
        self.F = rd.daily_features(M.S, M.mk) if F is None else F
        self.T = Times(M)
        self._part = None
        self._lh = None

    def part15(self):
        """E2 partial session (09:30 - price at 15:00): close, high, low; NaN where unavailable."""
        if self._part is None:
            M = self.M; P = M.P
            j15 = self.T.before(15, 0, "today")
            ok = M.lab & (j15 > M.oi) & (j15 <= M.ci) & ~M.half
            n = M.n
            c = np.full(n, NAN); h = np.full(n, NAN); l = np.full(n, NAN)
            idx = np.flatnonzero(ok)
            if len(idx):
                st, en_ = M.oi[idx], j15[idx] + 1
                cuts = np.r_[np.vstack([st, en_]).T.ravel()]
                hh = np.maximum.reduceat(P["ph"], cuts)[::2]
                ll = np.minimum.reduceat(P["pl"], cuts)[::2]
                h[idx], l[idx], c[idx] = hh, ll, P["pc"][j15[idx]]
            self._part = (c, h, l, j15)
        return self._part


def _prevmin(x, k):
    """min of x over the k sessions before t."""
    return pd.Series(x).shift(1).rolling(k, min_periods=k).min().to_numpy()


# ------------------------------------------------------------------ idea builders
def build(ctx, p):
    """-> (table, sig) for version p."""
    return BUILD[p["idea"]](ctx, p)


def _weak_close_night(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    n = M.n
    tab = base_table(n)
    o, h, l, c = F["o"], F["h"], F["l"], F["c"]
    cprev = np.r_[NAN, c[:-1]]
    if p["E"] == "E1":
        C, H, L_ = c, h, l
        a = M.ci.copy()
        okE = M.lab
    else:
        C, H, L_, j15 = ctx.part15()
        a = j15
        okE = np.isfinite(C)
    with np.errstate(invalid="ignore", divide="ignore"):
        ib = np.where(H > L_, (C - L_) / np.where(H > L_, H - L_, 1), 0.5)
        r = C / cprev - 1
    c2, c3 = np.r_[NAN, NAN, c[:-2]], np.r_[NAN, NAN, NAN, c[:-3]]
    big = r <= -1.0 * F["sig20"]
    tr = p["T"]
    with np.errstate(invalid="ignore"):
        if tr == "T1":
            s = ib < 0.1
        elif tr == "T2":
            s = ib < 0.2
        elif tr == "T3":
            s = (ib < 0.1) & big
        elif tr == "T4":
            s = (ib < 0.2) & big
        elif tr == "T5":
            s = (C < cprev) & (cprev < c2) & (c2 < c3)
        elif tr == "T6":
            s = (o < _prevmin(l, 4)) & (C > o)
        else:
            s = (((C < cprev) & (cprev < c2) & (c2 < c3)) | (ib < 0.2)) & F["tom"]
    if p["G"] == "G1":
        s = s & F["stretch"]
    s = s & okE
    X = p["X"]
    nx = T.nxt
    xo = False
    if X == "X1":
        x = T.before(3, 0, "next")
    elif X == "X2":
        x = T.before(8, 25, "next")
    elif X == "X3":
        x = np.where(T.has_next, M.oi[np.maximum(nx, 0)], -1); xo = True
    elif X == "X4":
        x = T.before(10, 30, "next")
    else:
        x = np.where(T.has_next, M.ci[np.maximum(nx, 0)], -1)
        if X == "X5":
            tab["toff"] = 0.2 * F["atr10"]
        elif X == "X6":
            tab["toff"] = 0.4 * F["atr10"]
        elif X == "X7":
            tab["toff"] = 0.5 * F["atr14"]
        else:
            tab["tabs"] = (H + L_) / 2
    tab["a"] = a; tab["x"] = x; tab["xo"][:] = xo
    if p["S"] == "S1":
        tab["sd"] = 2.5 * F["atr14"]
    tab["valid"] = T.has_next & (a >= 0) & (x > a) & np.isfinite(F["atr14"]) & np.isfinite(F["atr10"])
    return tab, np.where(s & tab["valid"], 1, 0)


def _dip_limit_day(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    n = M.n
    tab = base_table(n)
    c, ib, at = F["c"], F["ibs"], F["atr14"]
    long = p["side"] == "long"
    tr = p["T"]
    with np.errstate(invalid="ignore"):
        if tr == "L1":
            s = ib < 0.15
        elif tr == "L2":
            s = ib < 0.25
        elif tr == "L3":
            s = F["rsi2"] < 10
        elif tr == "H1":
            s = (ib > 0.85) & (c < F["sma200"])
        else:
            s = (ib > 0.75) & (c < F["sma200"])
    if p["G"] == "G1":
        s = s & F["stretch"]
    nx = np.maximum(T.nxt, 0)
    ci_n = np.where(T.has_next, M.ci[nx], -1)
    oi_n = np.where(T.has_next, M.oi[nx], -1)
    b = T.before(15, 55, "next")
    b = np.where((b < 0) | (b >= ci_n), ci_n - 1, b)
    if p["W"] == "W1":
        a = oi_n
    else:
        t18 = rd.wall(M.next_date[T.has_next], 18, 0, -1)
        a = np.full(n, -1, np.int64)
        a[T.has_next] = np.maximum(np.searchsorted(M.P["loc"], t18, "left"), M.ci[T.has_next] + 1)
    sgn = 1 if long else -1
    tab["kind"][:] = 1
    tab["a"] = a; tab["b"] = b; tab["x"] = ci_n
    tab["L"] = c - sgn * p["k"] * at
    if p["X"] == "X2":
        tab["tabs"] = c.copy()
    elif p["X"] == "X3":
        tab["toff"] = 0.5 * at
    elif p["X"] == "X4":
        tab["toff"] = 1.0 * at
    if p["S"] == "S1":
        tab["sd"] = 1.0 * at
    elif p["S"] == "S2":
        tab["sd"] = 1.5 * at
    tab["valid"] = T.has_next & (a > M.ci) & (b >= a) & (ci_n > b) & np.isfinite(at)
    return tab, np.where(s & tab["valid"], sgn, 0)


def _close_pressure_fade(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    tab = base_table(M.n)
    c, r = F["c"], F["r"]
    j30 = T.before(15, 30, "today")
    with np.errstate(invalid="ignore", divide="ignore"):
        l30 = np.where(j30 >= 0, c / M.P["pc"][np.maximum(j30, 0)] - 1, NAN)
        big = np.abs(r) >= p["z"] * F["sig20"]
        if p["F"] == "on":
            big = big & (np.sign(l30) == np.sign(r)) & (j30 >= 0)
        sig = np.where(big & (r < 0), 1, np.where(big & (r > 0), -1, 0))
    if p["sides"] == "long":
        sig = np.where(sig > 0, 1, 0)
    nx = np.maximum(T.nxt, 0)
    if p["X"] == "X1":
        x = T.before(8, 25, "next")
    elif p["X"] == "X2":
        x = np.where(T.has_next, M.oi[nx], -1); tab["xo"][:] = True
    else:
        x = T.before(10, 0, "next")
    tab["a"] = M.ci.copy(); tab["x"] = x; tab["sd"] = 1.5 * F["atr14"]
    tab["valid"] = T.has_next & (x > M.ci) & np.isfinite(F["atr14"])
    return tab, np.where(tab["valid"], sig, 0)


def last_hour(ctx):
    if ctx._lh is None:
        M, F, T = ctx.M, ctx.F, ctx.T
        j15 = T.before(15, 0, "today")
        ok = M.lab & (j15 >= 0) & (j15 < M.ci) & ~M.half
        lh = np.full(M.n, NAN)
        lh[ok] = F["c"][ok] / M.P["pc"][j15[ok]] - 1
        sd = pd.Series(lh).shift(1).rolling(60, min_periods=60).std().to_numpy()
        ctx._lh = (lh, sd)
    return ctx._lh


def _last_hour_fade(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    tab = base_table(M.n)
    lh, sd = last_hour(ctx)
    with np.errstate(invalid="ignore"):
        sig = np.where(lh <= -p["k"] * sd, 1, np.where(lh >= p["k"] * sd, -1, 0))
    if p["sides"] == "long":
        sig = np.where(sig > 0, 1, 0)
    nx = np.maximum(T.nxt, 0)
    if p["X"] == "X1":
        x = T.before(10, 0, "next")
    elif p["X"] == "X2":
        x = T.before(12, 0, "next")
    else:
        x = np.where(T.has_next, M.ci[nx], -1)
    ci_n = np.where(T.has_next, M.ci[nx], -1)
    x = np.where((x > ci_n), ci_n, x)
    tab["a"] = M.ci.copy(); tab["x"] = x; tab["sd"] = 1.0 * F["atr14"]
    tab["valid"] = T.has_next & (x > M.ci) & np.isfinite(F["atr14"]) & np.isfinite(sd)
    return tab, np.where(tab["valid"], sig, 0)


def morning_ret(ctx):
    M, T = ctx.M, ctx.T
    j10 = T.before(10, 0, "today")
    ok = M.lab & (j10 > M.oi) & (j10 <= M.ci)
    m = np.full(M.n, NAN)
    m[ok] = M.P["pc"][j10[ok]] / M.P["po"][M.oi[ok]] - 1
    return m


def _weak_mornings(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    tab = base_table(M.n)
    m = morning_ret(ctx)
    neg = (m < 0)
    s = neg.copy()
    for k in range(1, p["n"]):
        s &= np.r_[np.zeros(k, bool), neg[:-k]]
    if p["C"] == "on":
        s &= F["ibs"] < 0.5
    nx = np.maximum(T.nxt, 0)
    if p["X"] == "X1":
        x = T.before(8, 25, "next")
    elif p["X"] == "X2":
        x = np.where(T.has_next, M.oi[nx], -1); tab["xo"][:] = True
    else:
        x = np.where(T.has_next, M.ci[nx], -1)
    tab["a"] = M.ci.copy(); tab["x"] = x
    tab["valid"] = T.has_next & (x > M.ci) & np.isfinite(F["atr14"])
    return tab, np.where(s & tab["valid"], 1, 0)


# ---- holidays
def _easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451; mo = (h + l_ - 7 * m + 114) // 31; dd = ((h + l_ - 7 * m + 114) % 31) + 1
    return pd.Timestamp(y, mo, dd)


def _nth_wd(y, m, wd, k):
    d = pd.Timestamp(y, m, 1)
    d += pd.Timedelta(days=(wd - d.weekday()) % 7)
    return d + pd.Timedelta(weeks=k - 1)


def _last_wd(y, m, wd):
    d = pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)
    return d - pd.Timedelta(days=(d.weekday() - wd) % 7)


def _observed(d, sat_to_fri=True):
    if d.weekday() == 5:
        return d - pd.Timedelta(days=1) if sat_to_fri else None
    if d.weekday() == 6:
        return d + pd.Timedelta(days=1)
    return d


def nyse_holidays(y0=1990, y1=2026):
    out = []
    for y in range(y0, y1 + 1):
        nd = _observed(pd.Timestamp(y, 1, 1), sat_to_fri=False)
        if nd is not None:
            out.append(nd)
        if y >= 1998:
            out.append(_nth_wd(y, 1, 0, 3))
        out += [_nth_wd(y, 2, 0, 3), _easter(y) - pd.Timedelta(days=2), _last_wd(y, 5, 0)]
        if y >= 2022:
            out.append(_observed(pd.Timestamp(y, 6, 19)))
        out += [_observed(pd.Timestamp(y, 7, 4)), _nth_wd(y, 9, 0, 1), _nth_wd(y, 11, 3, 4),
                _observed(pd.Timestamp(y, 12, 25))]
    return sorted(set(out))


def rule_half_days(y0=1990, y1=2026):
    hol = set(nyse_holidays(y0, y1))
    out = []
    for y in range(y0, y1 + 1):
        out.append(_nth_wd(y, 11, 3, 4) + pd.Timedelta(days=1))
        for d in (pd.Timestamp(y, 12, 24), pd.Timestamp(y, 7, 3)):
            if d.weekday() <= 3 and d not in hol:
                out.append(d)
    return sorted(out)


def holiday_events(dates, half=None):
    """Boolean per session: the last session before a planned full holiday, or the session before a half-day.
    half = session half-day flags (lab: from minutes); None = the rule list (gate)."""
    dates = pd.DatetimeIndex(dates)
    unpl = {pd.Timestamp(x) for x in UNPLANNED}
    ev = np.zeros(len(dates), bool)
    bd = pd.bdate_range(dates[0] - pd.Timedelta(days=10), dates[-1] + pd.Timedelta(days=10))
    hol = [h for h in nyse_holidays(dates[0].year - 1, dates[-1].year + 1)]
    hols = set(hol)
    pos = {d: i for i, d in enumerate(dates)}
    for h in hol:
        k = bd.get_indexer([h])[0]
        if k < 0:
            continue
        j = k - 1
        while j >= 0 and (bd[j] in hols or bd[j] in unpl):
            j -= 1
        if j >= 0 and bd[j] in pos:
            ev[pos[bd[j]]] = True
    if half is None:
        hd = set(rule_half_days(dates[0].year - 1, dates[-1].year + 1))
        flag = np.array([d in hd for d in dates])
    else:
        flag = np.asarray(half, bool)
    ev[:-1] |= flag[1:]
    return ev


def _pre_holiday(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    tab = base_table(M.n)
    if not hasattr(ctx, "_hev"):
        ctx._hev = holiday_events(M.dates, np.where(M.lab, M.half, False)) & M.lab
    s = ctx._hev.copy()
    if p["C"] == "C2":
        s &= F["ibs"] < 0.5
    n = M.n
    nx = np.maximum(T.nxt, 0)
    nx2 = np.minimum(np.arange(n) + 2, n - 1)
    has2 = T.has_next & (np.arange(n) + 2 < n)
    has2[has2] &= M.lab[nx2[has2]]
    if p["X"] == "X1":
        x = np.where(T.has_next, M.oi[nx], -1); tab["xo"][:] = True; ok = T.has_next
    elif p["X"] == "X2":
        x = np.where(T.has_next, M.ci[nx], -1); ok = T.has_next
    else:
        x = np.where(has2, M.ci[nx2], -1); ok = has2
    tab["a"] = M.ci.copy(); tab["x"] = x; tab["sd"] = 2.0 * F["atr14"]
    tab["valid"] = ok & (x > M.ci) & np.isfinite(F["atr14"])
    return tab, np.where(s & tab["valid"], 1, 0)


def night_window(ctx, W):
    key = "_nw" + W
    if not hasattr(ctx, key):
        T, M = ctx.T, ctx.M
        if W == "W1":
            a, x = T.before(23, 30, "eve"), T.before(3, 30, "next")
        else:
            a, x = T.before(2, 0, "next"), T.before(4, 0, "next")
        ok = (a > M.ci) & (x > a)
        mv = np.full(M.n, NAN)
        mv[ok] = np.abs(M.P["pc"][x[ok]] - M.P["pc"][a[ok]])
        avg = pd.Series(mv).shift(1).rolling(20, min_periods=15).mean().to_numpy()
        setattr(ctx, key, (a, x, ok, avg))
    return getattr(ctx, key)


def _fear_night(ctx, p):
    M, F, T = ctx.M, ctx.F, ctx.T
    tab = base_table(M.n)
    v = F["vix"]
    pct = pd.Series(v).rolling(252, min_periods=200).quantile(p["p"] / 100.0).to_numpy()
    with np.errstate(invalid="ignore"):
        s = v >= pct
    if p["D"] == "on":
        s &= F["c"] < F["o"]
    a, x, ok, avg = night_window(ctx, p["W"])
    tab["a"] = a; tab["x"] = x; tab["sd"] = 1.5 * avg
    tab["valid"] = T.has_next & ok & np.isfinite(avg)
    return tab, np.where(s & tab["valid"], 1, 0)


BUILD = {"weak_close_night": _weak_close_night, "dip_limit_day": _dip_limit_day,
         "close_pressure_fade": _close_pressure_fade, "last_hour_fade": _last_hour_fade,
         "weak_mornings": _weak_mornings, "pre_holiday": _pre_holiday, "fear_night": _fear_night}
