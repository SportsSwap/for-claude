"""Intraday momentum cross: simulator with separate long / short entry permissions (F1), a forced flat bar (S1 16:00
close), the data-hole close, an optional report-only ATR stop; the 162-version grid; slot-shuffle close rebuild.

Momentum, the lagged stdev (threshold from completed bars only), ATR, daily series and per-trade net points are the
parent study's tested functions (momx_engine). Orders at the signal bar's close, filled at that close.
Exit codes: 0 signal, 2 stop, 3 data hole, 4 end of data, 5 session close (S1 16:00).
"""
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
_P = HERE.parent / "momentum_cross"
for p in (_P, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import momx_engine as XE  # noqa: E402
import momx_stats as XS  # noqa: E402
import momi_data as D  # noqa: E402
import momi_stats as S  # noqa: E402

N_STD = XE.N_STD
momentum, lagged_std, atr, daily_series = XE.momentum, XE.lagged_std, XE.atr, XE.daily_series
f1_from_daily = D.f1_flags


@njit(cache=True)
def _sim(o, h, l, c, M, th, ls, long_ok, short_ok, flat, gapn, stop_mult, a, start):
    n = len(c)
    pos = np.zeros(n, np.int64)
    pnl = np.zeros(n)
    sides = np.zeros(n, np.int64)
    ei = np.zeros(n, np.int64); xi = np.zeros(n, np.int64); sd = np.zeros(n, np.int64)
    ep = np.zeros(n); xp = np.zeros(n); why = np.zeros(n, np.int64)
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
        if p == 1 and dn:
            sides[t] += 1
            ei[nt] = e_i; xi[nt] = t; sd[nt] = 1; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = 0; nt += 1
            p = 0
        elif p == -1 and up:
            sides[t] += 1
            ei[nt] = e_i; xi[nt] = t; sd[nt] = -1; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = 0; nt += 1
            p = 0
        last = t == n - 1
        if p == 0 and not gapn[t] and not last and not flat[t]:
            q = 0
            if up and long_ok[t]:
                q = 1
            elif dn and ls and short_ok[t]:
                q = -1
            if q != 0:
                p = q
                e_i = t
                e_p = c[t]
                sides[t] += 1
                if stop_mult > 0:
                    stp = c[t] - p * stop_mult * a[t]
        if p != 0 and (flat[t] or gapn[t] or last):
            sides[t] += 1
            w = 5 if flat[t] else (3 if gapn[t] else 4)
            ei[nt] = e_i; xi[nt] = t; sd[nt] = p; ep[nt] = e_p; xp[nt] = c[t]; why[nt] = w; nt += 1
            p = 0
        pos[t] = p
    return pos, pnl, sides, ei[:nt], xi[:nt], sd[:nt], ep[:nt], xp[:nt], why[:nt]


def sim(o, h, l, c, M, th, ls, long_ok, short_ok, flat, gapn, stop_mult, atr_arr, start):
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)
    b = lambda x: np.ascontiguousarray(x, dtype=np.bool_)
    pos, pnl, sides, ei, xi, sd, ep, xp, why = _sim(f(o), f(h), f(l), f(c), f(M), f(th), bool(ls), b(long_ok),
                                                    b(short_ok), b(flat), b(gapn), float(stop_mult), f(atr_arr),
                                                    int(start))
    return {"pos": pos, "pnl": pnl, "sides": sides,
            "trades": {"entry_i": ei, "exit_i": xi, "side": sd, "entry": ep, "exit": xp, "why": why}}


def masks(T, v, up=None, dn=None, cutoff=False):
    """(long_ok, short_ok, flat) for version v on timeframe arrays T."""
    n = len(T["c"])
    up = T["up"] if up is None else up
    dn = T["dn"] if dn is None else dn
    if v["sess"] == "S1":
        win = T["entry_cut"] if cutoff else T["entry_s1"]
        flat = T["flat_s1"]
    else:
        win = np.ones(n, bool) if not cutoff else T["entry_cut"]
        flat = np.zeros(n, bool)
    if v["filt"] == "F1":
        return win & up, win & dn, flat
    return win, win, flat


def run_version(G, v, cutoff=False, stop_mult=0.0, close=None, up=None, dn=None):
    T = G[v["tf"]]
    c = T["c"] if close is None else close
    o, h, l = (T["o"], T["h"], T["l"]) if close is None else (c, c, c)
    M = momentum(np.ascontiguousarray(c, float), int(v["k"]))
    th = v["z"] * lagged_std(M, N_STD)
    lo, so, fl = masks(T, v, up, dn, cutoff)
    a = atr(np.asarray(h, float), np.asarray(l, float), np.asarray(c, float), 14) if stop_mult > 0 else np.zeros(len(c))
    return sim(o, h, l, c, M, th, v["dir"] == "LS", lo, so, fl, T["gapn"], stop_mult, a, int(v["k"]) + N_STD + 1)


def trade_net(r, c, cost_pts=None, pct=None, extra_side_pts=0.0):
    return XE.trade_net_pts(r, c, cost_pts=cost_pts, pct=pct, extra_side_pts=extra_side_pts)


def run_grid(G, versions=None, cost_pts=1.12, pct=None, close_only=None, f1=None, costs=None):
    """All versions on G. Returns {name: {sharpe_all, sh_p1/2/3, n, n_p1/2/3, pts, t_pts}}.
    close_only: {tf: closes} (slot shuffle; no stop, so only closes matter); f1: {tf: (up, dn)} recomputed flags.
    costs: optional {label: {"cost_pts"|"pct": ...}} -> {label: {name: result}} from the same simulations."""
    V = versions or S.versions()
    days = G["days"]
    nd = len(days)
    pm = S.period_masks(days)
    bnd = {nm: S.bound(nm) for nm in ("p1", "p2", "p3")}
    cmap = costs or {"_": {"cost_pts": cost_pts, "pct": pct}}
    cache = {}
    out = {lab: {} for lab in cmap}
    for v in V:
        T = G[v["tf"]]
        c = T["c"] if close_only is None else close_only[v["tf"]]
        key = (v["tf"], v["k"])
        if key not in cache:
            M = momentum(np.ascontiguousarray(c, float), int(v["k"]))
            cache[key] = (M, lagged_std(M, N_STD))
        M, sd = cache[key]
        up, dn = (None, None) if f1 is None else f1[v["tf"]]
        lo, so, fl = masks(T, v, up, dn)
        r = sim(c, c, c, c, M, v["z"] * sd, v["dir"] == "LS", lo, so, fl, T["gapn"], 0.0, np.zeros(len(c)),
                v["k"] + N_STD + 1)
        Tc = T if close_only is None else {**T, "c": c}
        tday = T["day"][r["trades"]["exit_i"]]
        for lab, kw in cmap.items():
            cp, pc_ = kw.get("cost_pts"), kw.get("pct")
            pts, pc = daily_series(Tc, r, nd, cost_pts=cp, pct=pc_)
            net = trade_net(r, c, cost_pts=cp, pct=pc_)
            res = {"sharpe_all": XE._sharpe(pc), "n": int(len(net)), "pts": float(net.sum())}
            for nm, msk in pm.items():
                res["sh_" + nm] = XE._sharpe(pc[msk])
                s, e = bnd[nm]
                tm = (tday >= s) & (tday < e)
                res["n_" + nm] = int(tm.sum())
                res["pts_" + nm] = float(net[tm].sum())
            if len(net) > 2 and net.std(ddof=1) > 0:
                res["t_pts"] = float(net.mean() / net.std(ddof=1) * math.sqrt(len(net)))
            else:
                res["t_pts"] = float("nan")
            out[lab][S.vname(v)] = res
    return out["_"] if costs is None else out


def shuffled_closes(G, rng):
    """Slot-shuffle null: 1-minute log moves swapped within (calendar year, minute of the 18:00 day) by the parent's
    shuffle_closes (move across a data hole kept); 5m / 15m / daily closes rebuilt from the shuffled minutes."""
    T1 = G[1]
    c1 = XS.shuffle_closes(T1["c"], T1["day"], T1["slot"], T1["gapn"], rng)
    co = {1: c1}
    for tf in (5, 15):
        co[tf] = c1[G[tf]["last1"]]
    co["D"] = c1[G["dlast"]]
    return co


def f1_all(G, dc):
    return {tf: f1_from_daily(dc, G[tf]["di"]) for tf in D.TFS}


# ------------------------------------------------------------------ fast path for the slot shuffle (same rules)
@njit(cache=True)
def _sim_daily(c, M, th, ls, long_ok, short_ok, flat, gapn, start, di, nd, cps):
    """Same logic as _sim without a stop, returning only the daily net % P&L (as momx_engine.daily_series)."""
    n = len(c)
    out = np.zeros(nd)
    p = 0
    for t in range(1, n):
        s = 0
        pnl = p * (c[t] - c[t - 1])
        ok = t >= start and not (np.isnan(M[t]) or np.isnan(M[t - 1]) or np.isnan(th[t]) or np.isnan(th[t - 1]))
        up = ok and M[t - 1] <= th[t - 1] and M[t] > th[t]
        dn = ok and M[t - 1] >= -th[t - 1] and M[t] < -th[t]
        if p == 1 and dn:
            s += 1
            p = 0
        elif p == -1 and up:
            s += 1
            p = 0
        last = t == n - 1
        if p == 0 and not gapn[t] and not last and not flat[t]:
            if up and long_ok[t]:
                p = 1
                s += 1
            elif dn and ls and short_ok[t]:
                p = -1
                s += 1
        if p != 0 and (flat[t] or gapn[t] or last):
            s += 1
            p = 0
        out[di[t]] += (pnl - s * cps) / c[t - 1] * 100.0
    return out


def grid_sharpe_all(G, versions=None, cost_pts=1.12, close_only=None, f1=None):
    """{name: whole-span daily Sharpe} at a fixed cost in points (the slot-shuffle statistic)."""
    V = versions or S.versions()
    nd = len(G["days"])
    cache = {}
    out = {}
    for v in V:
        T = G[v["tf"]]
        c = np.ascontiguousarray(T["c"] if close_only is None else close_only[v["tf"]], float)
        key = (v["tf"], v["k"])
        if key not in cache:
            M = momentum(c, int(v["k"]))
            cache[key] = (M, lagged_std(M, N_STD))
        M, sd = cache[key]
        up, dn = (None, None) if f1 is None else f1[v["tf"]]
        lo, so, fl = masks(T, v, up, dn)
        b = lambda x: np.ascontiguousarray(x, dtype=np.bool_)
        pc = _sim_daily(c, M, np.ascontiguousarray(v["z"] * sd), v["dir"] == "LS", b(lo), b(so), b(fl), b(T["gapn"]),
                        int(v["k"]) + N_STD + 1, np.ascontiguousarray(T["di"], np.int64), nd, cost_pts / 2.0)
        out[S.vname(v)] = XE._sharpe(pc)
    return out


def split_at_entry(allowed, tr, net, usd=2.0):
    """Base-version trades split by whether a filter allowed the ENTRY bar (kept) or blocked it (removed)."""
    kept = np.asarray(allowed, bool)[np.asarray(tr["entry_i"], np.int64)]
    net = np.asarray(net, float)
    g = lambda m: {"trades": int(m.sum()), "avg_pts": float(net[m].mean()) if m.any() else None,
                   "usd_total": float(net[m].sum() * usd), "win": float((net[m] > 0).mean()) if m.any() else None}
    return {"kept": g(kept), "removed": g(~kept)}
