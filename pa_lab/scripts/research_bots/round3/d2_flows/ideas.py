"""R3-D2 ideas 9-11: version grids and planners (results/research_bots/round3/d2_flows/<idea>/DECLARATION.md).

A planner turns a Daily (d2lib) plus one version's settings into planned trades (a, b, side): enter at the close of
day index a, exit at the close of day index b, decided from what is known at the close of a.
"""
import itertools

import numpy as np
import pandas as pd

import d2lib as L

DAY = np.timedelta64(1, "D")
EXIT6 = {"stop": [None, 3, 2], "tgt": [None, 2]}
EXIT3 = {"stop": [None, 3, 2]}


# ------------------------------------------------------------------ helpers
def _idx(D, days):
    """Data index of each calendar day (or -1 if that day is not in the data)."""
    days = np.asarray(days, "datetime64[D]")
    i = np.searchsorted(D.dates, days)
    ok = (i < len(D.dates)) & (D.dates[np.minimum(i, len(D.dates) - 1)] == days)
    return np.where(ok, i, -1)


def _offset(days, k):
    return np.busday_offset(np.asarray(days, "datetime64[D]"), k, roll="forward", holidays=L._HOL)


def month_ends(D):
    """Data indices of true month-end days whose previous month-end is also in the data: (L index, prev L index)."""
    m = D.dates.astype("datetime64[M]")
    last = np.flatnonzero(np.r_[m[1:] != m[:-1], True])
    last = np.array([i for i in last if L.is_month_end(D.dates[i])], np.int64)
    out = []
    for k in range(1, len(last)):
        if D.dates[last[k - 1]].astype("datetime64[M]") + np.timedelta64(1, "M") == D.dates[last[k]].astype("datetime64[M]"):
            out.append((last[k], last[k - 1]))
    return out


# ------------------------------------------------------------------ idea 9: pension rebalancing
def calendar_months(D, W):
    """[(entry index, L index, spread Re-Rb at entry)] for every complete month."""
    bond = D.extra["bond"]
    rows = []
    for Li, Pi in month_ends(D):
        e = _idx(D, [_offset(D.dates[Li], -W)])[0]
        if e <= Pi or e < 0:
            continue
        re = D.c[e] / D.c[Pi] - 1.0
        rb = bond[e] / bond[Pi] - 1.0
        if not (np.isfinite(re) and np.isfinite(rb)):
            continue
        rows.append((e, Li, re - rb))
    return rows


def plan_calendar(D, W, last, rev, mag):
    rows = calendar_months(D, W)
    A, B, S = [], [], []
    hist = []
    for e, Li, spr in rows:
        keep = True
        if mag == "on":
            keep = len(hist) >= 12 and abs(spr) > np.median(hist[-12:])
        hist.append(abs(spr))
        side = -int(np.sign(spr))
        if not keep or side == 0:
            continue
        b = Li if last == "hold" else Li - 1
        if b > e:
            A.append(e); B.append(b); S.append(side)
        if rev == "on":
            nxt = _idx(D, [_offset(D.dates[Li], 1)])[0]
            if nxt > Li:
                A.append(Li); B.append(nxt); S.append(-side)
    return np.array(A, np.int64), np.array(B, np.int64), np.array(S, np.int64)


def threshold_signal(eq, bond):
    """Average over bands 0..2.5% of the pre-rebalance equity-weight drift of a 60/40 portfolio (DECLARATION)."""
    eq, bond = np.asarray(eq, float), np.asarray(bond, float)
    deltas = np.arange(11) * 0.0025
    n = len(eq)
    out = np.full(n, np.nan)
    we = np.full(len(deltas), 0.6); wb = np.full(len(deltas), 0.4)
    start = int(np.argmax(np.isfinite(eq) & np.isfinite(bond)))
    for t in range(start, n):
        if t > start:
            if not (np.isfinite(eq[t]) and np.isfinite(bond[t])):
                continue
            we = we * eq[t] / eq[t - 1]; wb = wb * bond[t] / bond[t - 1]
        w = we / (we + wb)
        drift = w - 0.6
        out[t] = drift.mean()
        reb = np.abs(drift) > deltas + 1e-15
        tot = we + wb
        we = np.where(reb, 0.6 * tot, we); wb = np.where(reb, 0.4 * tot, wb)
    return out


def plan_threshold(D, x):
    th = D.extra.get("th")
    if th is None:
        th = threshold_signal(D.c, D.extra["bond"])
    t = np.flatnonzero(np.abs(np.nan_to_num(th)) > x)
    t = t[t + 1 < len(D)]
    return t, t + 1, -np.sign(th[t]).astype(np.int64)


def settlement_lag(day):
    day = np.datetime64(day, "D")
    if day < np.datetime64("1995-06-07"):
        return 5
    if day < np.datetime64("2017-09-05"):
        return 3
    if day < np.datetime64("2024-05-28"):
        return 2
    return 1


def plan_dash(D, entry, exit):
    A, B = [], []
    for Li, Pi in month_ends(D):
        s = settlement_lag(D.dates[Li])
        k = s + 1 if entry == "s+1" else s
        e = _idx(D, [_offset(D.dates[Li], -k)])[0]
        x = _idx(D, [_offset(D.dates[Li], 1 if exit == "first" else 3)])[0]
        if e > Pi and x > Li:
            A.append(e); B.append(x)
    return np.array(A, np.int64), np.array(B, np.int64), np.ones(len(A), np.int64)


# ------------------------------------------------------------------ idea 10: FOMC cycle
def fomc_weeks(dates, fomc):
    """Cycle week of each day's return (DECLARATION idea 10); -99 = unknown (before the first meeting), 7 = 34+."""
    dates = np.asarray(dates, "datetime64[D]")
    fomc = np.sort(np.asarray(fomc, "datetime64[D]"))
    wk = np.full(len(dates), -99, np.int64)
    ip = np.searchsorted(fomc, dates, side="right") - 1       # last meeting <= day
    inx = np.searchsorted(fomc, dates, side="right")          # next meeting > day
    for j, d in enumerate(dates):
        m = int(L.busdays_between(d, fomc[inx[j]])) if inx[j] < len(fomc) else 999
        k = int(L.busdays_between(fomc[ip[j]], d)) if ip[j] >= 0 else -1
        if m == 1:
            wk[j] = 0
        elif 2 <= m <= 6:
            wk[j] = -1
        elif k < 0:
            wk[j] = -99
        elif k <= 3:
            wk[j] = 0
        else:
            wk[j] = min((k - 4) // 5 + 1, 7)
    return wk


WEEKS = {"246": ({2, 4, 6}, set()), "0246": ({0, 2, 4, 6}, set()), "0246+odd": ({0, 2, 4, 6}, {1, 3, 5}),
         "246+odd": ({2, 4, 6}, {1, 3, 5})}


def sma(c, n=200):
    return pd.Series(c).rolling(n, min_periods=n).mean().to_numpy()


def plan_fomc(D, weeks, trend):
    wk = D.extra.get("wk")
    if wk is None:
        wk = fomc_weeks(D.dates, D.extra["fomc"])
    lo, sh = WEEKS[weeks]
    tgt = np.where(np.isin(wk, list(lo)), 1, np.where(np.isin(wk, list(sh)), -1, 0))
    tgt[0] = 0
    A, B, S = [], [], []
    j = 1
    n = len(tgt)
    ma = sma(D.c) if trend == "sma200" else None
    while j < n:
        if tgt[j] == 0:
            j += 1
            continue
        k = j
        while k + 1 < n and tgt[k + 1] == tgt[j]:
            k += 1
        a, s = j - 1, int(tgt[j])
        ok = True
        if ma is not None:
            ok = np.isfinite(ma[a]) and ((s > 0 and D.c[a] > ma[a]) or (s < 0 and D.c[a] < ma[a]))
        if ok:
            A.append(a); B.append(k); S.append(s)
        j = k + 1
    return np.array(A, np.int64), np.array(B, np.int64), np.array(S, np.int64)


# ------------------------------------------------------------------ idea 11: MAC(5) reversal
def _rets(c):
    return np.r_[np.nan, c[1:] / c[:-1] - 1.0]


def mac_z(c):
    r = _rets(np.asarray(c, float))
    S = -(4 * r + 3 * np.r_[np.nan, r[:-1]] + 2 * np.r_[np.nan, np.nan, r[:-2]] + np.r_[np.full(3, np.nan), r[:-3]])
    sd = pd.Series(r).rolling(20, min_periods=20).std(ddof=1).to_numpy()
    return S / (sd * np.sqrt(30))


def trailing_mac(c, n=252):
    r = pd.Series(_rets(np.asarray(c, float)))
    out = np.zeros(len(r))
    for j in range(1, 5):
        rho = r.rolling(n, min_periods=n).corr(r.shift(j)).to_numpy()
        out = out + (5 - j) / 5 * rho
    return out


def _above_trailing_median(x, n=252):
    med = pd.Series(x).rolling(n, min_periods=n).median().shift(1).to_numpy()
    return np.nan_to_num(x) > np.where(np.isfinite(med), med, np.inf)


def mac_regime(D, regime):
    key = "reg_" + regime
    if key in D.extra:
        return D.extra[key]
    if regime == "none":
        ok = np.ones(len(D), bool)
    elif regime == "rv_high":
        sd = pd.Series(_rets(D.c)).rolling(20, min_periods=20).std(ddof=1).to_numpy()
        ok = _above_trailing_median(sd)
    elif regime == "vix_high":
        ok = _above_trailing_median(D.extra["vix"])
    else:
        m = trailing_mac(D.c)
        ok = np.isfinite(m) & (m < 0)
    return ok


def plan_mac(D, k, dir, regime, H):
    z = D.extra.get("z")
    if z is None:
        z = mac_z(D.c)
    zz = np.nan_to_num(z)
    side = np.where(zz > k, 1, np.where(zz < -k, -1, 0))
    if k == 0:
        side = np.where(np.isfinite(z), np.sign(zz), 0).astype(int)
    if dir == "long":
        side = np.where(side > 0, 1, 0)
    side = np.where(mac_regime(D, regime), side, 0)
    n = len(D)
    if H == 1:
        t = np.flatnonzero(side != 0)
        t = t[t + 1 < n]
        return t, t + 1, side[t].astype(np.int64)
    A, B, S = [], [], []
    t = 0
    while t + H < n:
        if side[t] != 0:
            A.append(t); B.append(t + H); S.append(int(side[t]))
            t += H
        else:
            t += 1
    return np.array(A, np.int64), np.array(B, np.int64), np.array(S, np.int64)


# ------------------------------------------------------------------ grids
FAMILIES = {
    "pension_rebalance": {
        "A": ({"W": [3, 4, 5], "last": ["hold", "skip"], "rev": ["off", "on"], "mag": ["off", "on"], **EXIT6},
              plan_calendar),
        "B": ({"x": [0.005, 0.010, 0.015], **EXIT6}, plan_threshold),
        "C": ({"entry": ["s+1", "s"], "exit": ["first", "third"], **EXIT6}, plan_dash)},
    "fomc_cycle": {"F": ({"weeks": ["246", "0246", "0246+odd", "246+odd"], "trend": ["none", "sma200"], **EXIT6},
                         plan_fomc)},
    "mac_reversal": {"M": ({"k": [0.0, 0.5, 1.0], "dir": ["both", "long"],
                            "regime": ["none", "rv_high", "vix_high", "mac_neg"], "H": [1, 3], **EXIT3}, plan_mac)},
}
MAIN = {"pension_rebalance": ("A", {"W": 5, "last": "hold", "rev": "off", "mag": "off", "stop": None, "tgt": None}),
        "fomc_cycle": ("F", {"weeks": "246", "trend": "none", "stop": None, "tgt": None}),
        "mac_reversal": ("M", {"k": 0.0, "dir": "both", "regime": "none", "H": 1, "stop": None})}
EXIT_KEYS = ("stop", "tgt")


def versions(idea):
    """[(family, grid index tuple, settings dict)] in grid order."""
    out = []
    for fam, (grid, _) in FAMILIES[idea].items():
        names = list(grid)
        for ix in itertools.product(*[range(len(v)) for v in grid.values()]):
            out.append((fam, ix, {k: grid[k][i] for k, i in zip(names, ix)}))
    return out


def vname(fam, prm):
    return fam + ":" + ",".join(f"{k}={v}" for k, v in prm.items())


def plan(idea, fam, D, prm):
    fn = FAMILIES[idea][fam][1]
    return fn(D, **{k: v for k, v in prm.items() if k not in EXIT_KEYS})


def prepare(idea, D):
    """Cache version-independent signals on D.extra (speeds up the grid)."""
    if idea == "pension_rebalance":
        D.extra["th"] = threshold_signal(D.c, D.extra["bond"])
    elif idea == "fomc_cycle":
        D.extra["wk"] = fomc_weeks(D.dates, D.extra["fomc"])
    else:
        D.extra["z"] = mac_z(D.c)
        for r in ("none", "rv_high", "vix_high", "mac_neg"):
            if r != "vix_high" or "vix" in D.extra:
                D.extra["reg_" + r] = mac_regime(D, r)
    return D
