"""Momentum threshold cross: momentum, vol-scaled threshold, the bar simulator and the 144-version grid.

M_t = c_t / c_(t-k) - 1;  theta_t = z x stdev(M over the 200 bars ending at t-1, Pine's biased stdev).
Cross above: M_(t-1) <= theta_(t-1) and M_t > theta_t; cross below: M_(t-1) >= -theta_(t-1) and M_t < -theta_t.
Orders at the close of the signal bar, filled at that close. LS reverses, L goes flat on the cross below.
Exit opp: only the opposite cross; fade: also M back through 0. Optional (report-only) stop m x ATR(14) set at entry:
fills on a touch, or at the open if price gaps through. Any position is closed at the last close before a data
hole longer than 5 days (no entry on that bar) and at the last bar of the data.
Per bar: pnl (points, 1 contract, gross) and sides (order sides traded at that bar; each side pays half a round trip).
"""
import math

import numpy as np
from numba import njit

N_STD = 200


@njit(cache=True)
def momentum(c, k):
    n = len(c)
    M = np.full(n, np.nan)
    for t in range(k, n):
        M[t] = c[t] / c[t - k] - 1.0
    return M


@njit(cache=True)
def lagged_std(M, w=N_STD):
    """Population stdev of M[t-w .. t-1] (nan until w finite values are available)."""
    n = len(M)
    out = np.full(n, np.nan)
    first = -1
    for t in range(n):
        if not np.isnan(M[t]):
            first = t
            break
    if first < 0:
        return out
    s = 0.0
    s2 = 0.0
    for t in range(first + w, n):
        if (t - first - w) % 1000 == 0:          # exact recompute now and then (no drift)
            s = 0.0
            s2 = 0.0
            for j in range(t - w, t):
                s += M[j]
                s2 += M[j] * M[j]
        else:
            a = M[t - 1]
            b = M[t - 1 - w]
            s += a - b
            s2 += a * a - b * b
        mu = s / w
        v = s2 / w - mu * mu
        out[t] = math.sqrt(v) if v > 0 else 0.0
    return out


@njit(cache=True)
def atr(h, l, c, n=14):
    """Wilder ATR (Pine ta.atr): first value at bar n-1 = mean of the first n true ranges."""
    m = len(c)
    out = np.full(m, np.nan)
    tr = np.empty(m)
    for i in range(m):
        if i == 0:
            tr[i] = h[i] - l[i]
        else:
            tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    if m < n:
        return out
    s = 0.0
    for i in range(n):
        s += tr[i]
    out[n - 1] = s / n
    for i in range(n, m):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


@njit(cache=True)
def _sim(o, h, l, c, M, th, ls, fade, gapn, entry_ok, stop_mult, a, start):
    n = len(c)
    pos = np.zeros(n, np.int64)
    pnl = np.zeros(n)
    sides = np.zeros(n, np.int64)
    ei = np.zeros(n, np.int64); xi = np.zeros(n, np.int64); sd = np.zeros(n, np.int64)
    ep = np.zeros(n); xp = np.zeros(n); why = np.zeros(n, np.int64)   # 0 signal, 1 fade, 2 stop, 3 gap, 4 end
    nt = 0
    p = 0
    e_i = 0
    e_p = 0.0
    stp = 0.0
    for t in range(1, n):
        moved = False
        if p != 0 and stop_mult > 0:
            hit = (p == 1 and l[t] <= stp) or (p == -1 and h[t] >= stp)
            if hit:
                px = min(o[t], stp) if p == 1 else max(o[t], stp)
                pnl[t] += p * (px - c[t - 1])
                sides[t] += 1
                ei[nt] = e_i; xi[nt] = t; sd[nt] = p; ep[nt] = e_p; xp[nt] = px; why[nt] = 2; nt += 1
                p = 0
                moved = True
        if not moved:
            pnl[t] += p * (c[t] - c[t - 1])
        ok = t >= start and not (np.isnan(M[t]) or np.isnan(M[t - 1]) or np.isnan(th[t]) or np.isnan(th[t - 1]))
        up = ok and M[t - 1] <= th[t - 1] and M[t] > th[t]
        dn = ok and M[t - 1] >= -th[t - 1] and M[t] < -th[t]
        # exits at the close
        if p == 1 and (dn or (fade and ok and M[t] < 0)):
            sides[t] += 1
            ei[nt] = e_i; xi[nt] = t; sd[nt] = 1; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = 0 if dn else 1; nt += 1
            p = 0
        elif p == -1 and (up or (fade and ok and M[t] > 0)):
            sides[t] += 1
            ei[nt] = e_i; xi[nt] = t; sd[nt] = -1; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = 0 if up else 1; nt += 1
            p = 0
        # entries at the close
        last = t == n - 1
        if p == 0 and entry_ok[t] and not gapn[t] and not last:
            q = 0
            if up:
                q = 1
            elif dn and ls:
                q = -1
            if q != 0:
                p = q
                e_i = t
                e_p = c[t]
                sides[t] += 1
                if stop_mult > 0:
                    stp = c[t] - p * stop_mult * a[t]
        # forced closes: data hole ahead, end of data
        if p != 0 and (gapn[t] or last):
            sides[t] += 1
            ei[nt] = e_i; xi[nt] = t; sd[nt] = p; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = 3 if gapn[t] else 4; nt += 1
            p = 0
        pos[t] = p
    return pos, pnl, sides, ei[:nt], xi[:nt], sd[:nt], ep[:nt], xp[:nt], why[:nt]


def sim(o, h, l, c, M, th, ls, fade, gapn, entry_ok, stop_mult, atr_arr, start):
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)
    pos, pnl, sides, ei, xi, sd, ep, xp, why = _sim(f(o), f(h), f(l), f(c), f(M), f(th), bool(ls), bool(fade),
                                                    np.ascontiguousarray(gapn, dtype=np.bool_),
                                                    np.ascontiguousarray(entry_ok, dtype=np.bool_),
                                                    float(stop_mult), f(atr_arr), int(start))
    return {"pos": pos, "pnl": pnl, "sides": sides,
            "trades": {"entry_i": ei, "exit_i": xi, "side": sd, "entry": ep, "exit": xp, "why": why}}


def run_version(o, h, l, c, k, z, ls, fade, gapn, entry_ok=None, stop_mult=0.0):
    M = momentum(np.asarray(c, float), int(k))
    th = z * lagged_std(M, N_STD)
    ok = np.ones(len(c), bool) if entry_ok is None else entry_ok
    a = atr(np.asarray(h, float), np.asarray(l, float), np.asarray(c, float), 14) if stop_mult > 0 else np.zeros(len(c))
    return sim(o, h, l, c, M, th, ls, fade, gapn, ok, stop_mult, a, int(k) + N_STD + 1)


# ------------------------------------------------------------------ pnl series
def per_side_cost(c, cost_pts=None, pct=None):
    """Cost of one order side in points at each bar: half the round trip."""
    if pct is not None:
        return np.asarray(c, float) * pct / 2.0
    return np.full(len(c), (cost_pts or 0.0) / 2.0)


def daily_series(T, r, ndays, cost_pts=None, pct=None, extra_side_pts=0.0):
    """Daily net points and daily net % (bar pnl / previous close) for one run on timeframe arrays T."""
    c = T["c"]
    cps = per_side_cost(c, cost_pts, pct) + extra_side_pts
    net = r["pnl"] - r["sides"] * cps
    prev = np.r_[c[0], c[:-1]]
    pts = np.bincount(T["di"], weights=net, minlength=ndays)
    pct_d = np.bincount(T["di"], weights=net / prev * 100.0, minlength=ndays)
    return pts, pct_d


def trade_net_pts(r, c, cost_pts=None, pct=None, extra_side_pts=0.0):
    tr = r["trades"]
    cps = per_side_cost(c, cost_pts, pct) + extra_side_pts
    return tr["side"] * (tr["exit"] - tr["entry"]) - cps[tr["entry_i"]] - cps[tr["exit_i"]]


def _sharpe(x):
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def run_grid(G, cost_pts=1.12, versions=None, pct=None, zlist=None, close_only=None):
    """All versions on G (from momx_data.build_all). Returns {name: {sharpe_all, sh_p1/2/3, n, n_p1, t_pts, ...}}.
    close_only: {tf: close array} to run on substituted closes (slot shuffle) - no stop, so only closes matter."""
    import momx_stats as S
    V = versions or S.versions()
    days = G["days"]
    nd = len(days)
    pm = S.period_masks(days)
    cache = {}
    out = {}
    for v in V:
        T = G[v["tf"]]
        c = T["c"] if close_only is None else close_only[v["tf"]]
        key = (v["tf"], v["k"])
        if key not in cache:
            M = momentum(np.ascontiguousarray(c, float), int(v["k"]))
            cache[key] = (M, lagged_std(M, N_STD))
        M, sd = cache[key]
        r = sim(c, c, c, c, M, v["z"] * sd, v["dir"] == "LS", v["exit"] == "fade", T["gapn"],
                np.ones(len(c), bool), 0.0, np.zeros(len(c)), v["k"] + N_STD + 1)
        Tc = T if close_only is None else {**T, "c": c}
        pts, pc = daily_series(Tc, r, nd, cost_pts=cost_pts, pct=pct)
        net = trade_net_pts(r, c, cost_pts=cost_pts, pct=pct)
        tday = T["day"][r["trades"]["exit_i"]]
        res = {"sharpe_all": _sharpe(pc), "n": int(len(net)), "pts": float(net.sum())}
        for nm, msk in pm.items():
            res["sh_" + nm] = _sharpe(pc[msk])
            s, e = S.bound(nm)
            res["n_" + nm] = int(((tday >= s) & (tday < e)).sum())
        if len(net) > 2 and net.std(ddof=1) > 0:
            res["t_pts"] = float(net.mean() / net.std(ddof=1) * math.sqrt(len(net)))
        else:
            res["t_pts"] = float("nan")
        out[S.vname(v)] = res
    return out
