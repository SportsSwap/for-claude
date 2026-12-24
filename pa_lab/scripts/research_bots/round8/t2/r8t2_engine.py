"""Round 8 tester t2: generic one-market order engine on a flat minute array (gold grid), numba.

One "spec" row = one day's order plan for one version:
  kind 0 market entry at the close of bar a (side given); 1 stop-entry OCO (long level lu / short level ls, nan =
  none) live on bars a..b; 2 limit entry (long limit lu / short limit ls) live a..b; 3 "close beyond" entry: at the
  close of bars a+step-1, a+2*step-1, ... <= b, long if C > lu, short if C < ls.
  Protective stop: absolute level (sabs_l for a long, sabs_s for a short) or a distance sdist from the fill; scap caps
  the stop distance at scap x entry price. Target: tR x R (R = initial risk) or an absolute level (tabs_l / tabs_s,
  ignored if on the wrong side of the fill). beR: stop to break-even once the best price reaches entry + beR x R.
  trR/trS: trail at entry + floor(gain / (trS R)) trS R - trR R. Time exit at the close of bar x. two: after the
  first trade ends before x, the other side's entry order stays live (one position at a time).
Fill models (COMMON_DECLARATION.md): "strict" (stop on touch / gap open; targets and limits only one tick through;
stop before target inside a bar; on a stop/limit-entry bar only the stop is checked; OCO both touched -> the level
nearer the open first) and "tv" (TradingView way: touch fills and the O-H-L-C / O-L-H-C path, entry bars included).
Exit kinds xk: 0 time, 1 stop, 2 target, 3 closed before a data gap. Entry kinds ek: 0 market, 1 stop, 2 limit.
"""
from __future__ import annotations

import numpy as np
from numba import njit

MGC_RT = 0.324          # points a round trip on MGC ($10/pt): 2 x 0.10 tick + 2 x $0.62 / $10
GC_RT = 0.23            # GC view ($100/pt): 2 x 0.10 + 2 x $1.50 / $100 (assumed)
TICK = 0.10
NAN = np.nan

_FIELDS_I = ("kind", "side", "a", "b", "x", "step")
_FIELDS_F = ("lu", "ls", "sabs_l", "sabs_s", "sdist", "scap", "tR", "tabs_l", "tabs_s", "beR", "trR", "trS")


def spec(n, **kw):
    """n spec rows; keyword values are scalars or arrays of length n (missing floats = nan, ints 0, two False)."""
    out = {}
    for f in _FIELDS_I:
        out[f] = np.broadcast_to(np.asarray(kw.get(f, 1 if f == "step" else 0), np.int64), (n,)).copy()
    for f in _FIELDS_F:
        out[f] = np.broadcast_to(np.asarray(kw.get(f, NAN), float), (n,)).copy()
    out["two"] = np.broadcast_to(np.asarray(kw.get("two", False), bool), (n,)).copy()
    bad = set(kw) - set(_FIELDS_I) - set(_FIELDS_F) - {"two"}
    if bad:
        raise KeyError(f"unknown spec fields {bad}")
    return out


def concat(specs):
    return {k: np.concatenate([s[k] for s in specs]) for k in specs[0]}


@njit(cache=True)
def _levels(sd, ep, sabs_l, sabs_s, sdist, scap, tR, tabs_l, tabs_s):
    st = np.nan
    if sd == 1:
        if not np.isnan(sabs_l):
            st = sabs_l
        elif not np.isnan(sdist):
            st = ep - sdist
        if not np.isnan(scap) and not np.isnan(st):
            st = max(st, ep - scap * ep)
    else:
        if not np.isnan(sabs_s):
            st = sabs_s
        elif not np.isnan(sdist):
            st = ep + sdist
        if not np.isnan(scap) and not np.isnan(st):
            st = min(st, ep + scap * ep)
    R = abs(ep - st) if not np.isnan(st) else np.nan
    tg = np.nan
    if not np.isnan(tR) and not np.isnan(R) and R > 0:
        tg = ep + sd * tR * R
    elif sd == 1 and not np.isnan(tabs_l) and tabs_l > ep:
        tg = tabs_l
    elif sd == -1 and not np.isnan(tabs_s) and tabs_s < ep:
        tg = tabs_s
    return st, tg, R


@njit(cache=True)
def _seg_exit(sd, u, v, st, tg, tick, tv):
    """Position exit on the path segment u -> v (tv mode). Returns (price, kind) or (nan, -1)."""
    if v > u:
        if sd == 1 and not np.isnan(tg) and tg <= v:
            return max(tg, u), 2
        if sd == -1 and not np.isnan(st) and st <= v:
            return max(st, u), 1
    elif v < u:
        if sd == 1 and not np.isnan(st) and st >= v:
            return min(st, u), 1
        if sd == -1 and not np.isnan(tg) and tg >= v:
            return min(tg, u), 2
    return np.nan, -1


@njit(cache=True)
def _bar_path(o, h, l, c):
    p = np.empty(4)
    p[0] = o
    if h - o <= o - l:
        p[1] = h; p[2] = l
    else:
        p[1] = l; p[2] = h
    p[3] = c
    return p


@njit(cache=True)
def _run(O, H, L, C, gap, kind, side, a, b, x, step, lu, ls, sabs_l, sabs_s, sdist, scap, tR, tabs_l, tabs_s,
         beR, trR, trS, two, tv, tick):
    n = len(kind)
    cap = 2 * n
    o_sid = np.empty(cap, np.int64); o_side = np.empty(cap, np.int64)
    o_ei = np.empty(cap, np.int64); o_xi = np.empty(cap, np.int64)
    o_ep = np.empty(cap); o_xp = np.empty(cap)
    o_ek = np.empty(cap, np.int64); o_xk = np.empty(cap, np.int64); o_st = np.empty(cap)
    m = 0
    for s in range(n):
        k = kind[s]
        if x[s] < a[s] or a[s] < 0 or x[s] >= len(C):
            continue
        canL = not np.isnan(lu[s])
        canS = not np.isnan(ls[s])
        start = a[s]
        ntr = 0
        maxtr = 2 if two[s] else 1
        while ntr < maxtr:
            # ---------------- find the entry
            sd = 0; ep = np.nan; ei = -1; ek = 0
            same_bar_rest = False        # tv: entry happened inside bar ei, the rest of the path still to walk
            seg_k = 0; seg_from = np.nan
            if k == 0:
                if ntr > 0:
                    break
                sd = side[s]; ei = a[s]; ep = C[ei]; ek = 0
            else:
                j = start
                last = min(b[s], x[s])
                while j <= last and sd == 0:
                    if gap[j] and j > a[s]:
                        j = last + 1
                        break
                    if k == 3:
                        if (j - a[s]) % step[s] == step[s] - 1:
                            if canL and C[j] > lu[s]:
                                sd = 1; ep = C[j]; ei = j; ek = 0
                            elif canS and C[j] < ls[s]:
                                sd = -1; ep = C[j]; ei = j; ek = 0
                    elif not tv:
                        if k == 1:
                            hl = canL and H[j] >= lu[s]
                            hs = canS and L[j] <= ls[s]
                            if canL and O[j] >= lu[s]:
                                sd = 1; ep = O[j]
                            elif canS and O[j] <= ls[s]:
                                sd = -1; ep = O[j]
                            elif hl and hs:
                                if lu[s] - O[j] <= O[j] - ls[s]:
                                    sd = 1; ep = lu[s]
                                else:
                                    sd = -1; ep = ls[s]
                            elif hl:
                                sd = 1; ep = lu[s]
                            elif hs:
                                sd = -1; ep = ls[s]
                            ek = 1
                        else:
                            if canL and L[j] <= lu[s] - tick:
                                sd = 1; ep = min(O[j], lu[s])
                            elif canS and H[j] >= ls[s] + tick:
                                sd = -1; ep = max(O[j], ls[s])
                            ek = 2
                        if sd != 0:
                            ei = j
                    else:
                        p = _bar_path(O[j], H[j], L[j], C[j])
                        prev = p[0]
                        # the open itself
                        if k == 1 and canL and p[0] >= lu[s]:
                            sd = 1; ep = p[0]; seg_k = 0
                        elif k == 1 and canS and p[0] <= ls[s]:
                            sd = -1; ep = p[0]; seg_k = 0
                        elif k == 2 and canL and p[0] <= lu[s]:
                            sd = 1; ep = p[0]; seg_k = 0
                        elif k == 2 and canS and p[0] >= ls[s]:
                            sd = -1; ep = p[0]; seg_k = 0
                        else:
                            for q in range(1, 4):
                                u = prev; v = p[q]
                                if v > u:
                                    if k == 1 and canL and lu[s] <= v:
                                        sd = 1; ep = max(lu[s], u)
                                    elif k == 2 and canS and ls[s] <= v:
                                        sd = -1; ep = max(ls[s], u)
                                elif v < u:
                                    if k == 1 and canS and ls[s] >= v:
                                        sd = -1; ep = min(ls[s], u)
                                    elif k == 2 and canL and lu[s] >= v:
                                        sd = 1; ep = min(lu[s], u)
                                if sd != 0:
                                    seg_k = q
                                    break
                                prev = v
                        if sd != 0:
                            ei = j; ek = k
                            same_bar_rest = True
                            seg_from = ep
                    j += 1
            if sd == 0:
                break
            st, tg, R = _levels(sd, ep, sabs_l[s], sabs_s[s], sdist[s], scap[s], tR[s], tabs_l[s], tabs_s[s])
            st0 = st
            xp = np.nan; xk = -1; xi = -1
            # ---------------- the entry bar itself
            if k != 0 and k != 3:
                if not tv:
                    if sd == 1 and not np.isnan(st) and L[ei] <= st:
                        xp = st; xk = 1; xi = ei
                    elif sd == -1 and not np.isnan(st) and H[ei] >= st:
                        xp = st; xk = 1; xi = ei
                elif same_bar_rest:
                    p = _bar_path(O[ei], H[ei], L[ei], C[ei])
                    if seg_k == 0:
                        u = ep
                        q0 = 1
                    else:
                        u = seg_from
                        q0 = seg_k
                    for q in range(q0, 4):
                        v = p[q]
                        e, kk = _seg_exit(sd, u, v, st, tg, tick, True)
                        if kk >= 0:
                            xp = e; xk = kk; xi = ei
                            break
                        u = v
            best = ep
            # ---------------- manage
            jj = ei + 1
            if xk < 0 and ei == x[s]:
                xp = C[ei]; xk = 0; xi = ei
            while xk < 0 and jj <= x[s]:
                if gap[jj]:
                    xp = C[jj - 1]; xk = 3; xi = jj - 1
                    break
                if not tv:
                    if sd == 1:
                        if not np.isnan(st) and O[jj] <= st:
                            xp = O[jj]; xk = 1
                        elif not np.isnan(st) and L[jj] <= st:
                            xp = st; xk = 1
                        elif not np.isnan(tg) and H[jj] >= tg + tick:
                            xp = O[jj] if O[jj] > tg else tg; xk = 2
                    else:
                        if not np.isnan(st) and O[jj] >= st:
                            xp = O[jj]; xk = 1
                        elif not np.isnan(st) and H[jj] >= st:
                            xp = st; xk = 1
                        elif not np.isnan(tg) and L[jj] <= tg - tick:
                            xp = O[jj] if O[jj] < tg else tg; xk = 2
                else:
                    p = _bar_path(O[jj], H[jj], L[jj], C[jj])
                    # gap at the open
                    if sd == 1 and not np.isnan(st) and p[0] <= st:
                        xp = p[0]; xk = 1
                    elif sd == 1 and not np.isnan(tg) and p[0] >= tg:
                        xp = p[0]; xk = 2
                    elif sd == -1 and not np.isnan(st) and p[0] >= st:
                        xp = p[0]; xk = 1
                    elif sd == -1 and not np.isnan(tg) and p[0] <= tg:
                        xp = p[0]; xk = 2
                    else:
                        u = p[0]
                        for q in range(1, 4):
                            e, kk = _seg_exit(sd, u, p[q], st, tg, tick, True)
                            if kk >= 0:
                                xp = e; xk = kk
                                break
                            u = p[q]
                if xk >= 0:
                    xi = jj
                    break
                if jj == x[s]:
                    xp = C[jj]; xk = 0; xi = jj
                    break
                # end-of-bar updates (apply from the next bar)
                if sd == 1:
                    best = max(best, H[jj])
                else:
                    best = min(best, L[jj])
                if not np.isnan(R) and R > 0:
                    gain = (best - ep) * sd
                    if not np.isnan(beR[s]) and gain >= beR[s] * R:
                        st = max(st, ep) if sd == 1 else min(st, ep)
                    if not np.isnan(trR[s]) and gain > 0:
                        kq = np.floor(gain / (trS[s] * R) + 1e-9)
                        cand = ep + sd * (kq * trS[s] * R - trR[s] * R)
                        st = max(st, cand) if sd == 1 else min(st, cand)
                jj += 1
            if xk < 0:
                xp = C[x[s]]; xk = 0; xi = x[s]
            o_sid[m] = s; o_side[m] = sd; o_ei[m] = ei; o_ep[m] = ep; o_xi[m] = xi; o_xp[m] = xp
            o_ek[m] = ek; o_xk[m] = xk; o_st[m] = st0
            m += 1
            ntr += 1
            if sd == 1:
                canL = False
            else:
                canS = False
            if xi >= min(b[s], x[s]) or xk == 0 or xk == 3:
                break
            start = xi + 1
    return o_sid[:m], o_side[:m], o_ei[:m], o_ep[:m], o_xi[:m], o_xp[:m], o_ek[:m], o_xk[:m], o_st[:m]


def simulate(G, sp, mode="strict", tick=TICK):
    """Run spec rows sp (dict from spec/concat) on the grid G (O, H, L, C, gap). Returns a dict of trade arrays."""
    r = _run(np.asarray(G["O"], float), np.asarray(G["H"], float), np.asarray(G["L"], float),
             np.asarray(G["C"], float), np.asarray(G["gap"], np.bool_),
             sp["kind"], sp["side"], sp["a"], sp["b"], sp["x"], sp["step"], sp["lu"], sp["ls"], sp["sabs_l"],
             sp["sabs_s"], sp["sdist"], sp["scap"], sp["tR"], sp["tabs_l"], sp["tabs_s"], sp["beR"], sp["trR"],
             sp["trS"], sp["two"], mode == "tv", float(tick))
    keys = ("sid", "side", "ei", "ep", "xi", "xp", "ek", "xk", "st0")
    return dict(zip(keys, r))


# ------------------------------------------------------------------ costs
def gross(t):
    return np.asarray(t["side"], float) * (np.asarray(t["xp"], float) - np.asarray(t["ep"], float))


def net(t, cost="real"):
    """Net points per trade: real (MGC 0.324), x2, bad (+2 ticks on every stop/market fill), pct005, pct02, gc, gross."""
    g = gross(t)
    ep = np.asarray(t["ep"], float)
    if cost == "gross":
        return g
    if cost == "real":
        return g - MGC_RT
    if cost == "x2":
        return g - 2 * MGC_RT
    if cost == "gc":
        return g - GC_RT
    if cost == "pct005":
        return g - 0.00005 * ep
    if cost == "pct02":
        return g - 0.0002 * ep
    if cost == "bad":
        sides = (np.asarray(t["ek"]) != 2).astype(float) + (np.asarray(t["xk"]) != 2).astype(float)
        return g - MGC_RT - 2 * TICK * sides
    raise KeyError(cost)
