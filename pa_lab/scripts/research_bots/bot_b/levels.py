"""Bot B: one simulator for every level idea (results/research_bots/bot_b/COMMON_RULES.md).

An ORDER is worked out from completed days only:
    {"t": day it lives on, "legs": [(side, kind, E, S, T), ...] (2 legs = one cancels the other),
     "last_fill": last day it may fill, "end": day whose close is the time exit}
side +1 buy / -1 sell; kind "stop" (stop entry) or "limit"; E entry level, S protective stop, T target (nan = none).
`at` arrays have length n + 1: at[t] = ATR(14) known before day t (through day t-1).

Daily bars: sim_leg_daily / sim_order_daily / run_daily (the worse order of events whenever a bar cannot tell).
Minute bars: sim_minutes (numba).
"""
import math

import numpy as np
import pandas as pd
from numba import njit

NAN = float("nan")


# ------------------------------------------------------------------ indicators
def atr(h, l, c, n=14):
    """Wilder ATR (as Pine's ta.atr): first value = mean of the first n true ranges, at index n - 1."""
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    tr = h - l
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    out = np.full(len(h), np.nan)
    if len(h) < n:
        return out
    out[n - 1] = tr[:n].mean()
    for i in range(n, len(h)):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


def atr_before(h, l, c, n=14):
    """Length n + 1: value [t] = ATR through day t - 1 (known before day t)."""
    return np.r_[np.nan, atr(h, l, c, n)]


# ------------------------------------------------------------------ order rules (one function per idea)
def orders_turtle_soup(o, h, l, c, at, N=20, R=2.0, H=5, buf=0.05, gap_days=3):
    n = len(c)
    out = []
    for s in range(N, n):
        a = at[s + 1]
        if not np.isfinite(a):
            continue
        legs = []
        win_l, win_h = l[s - N:s], h[s - N:s]
        L = win_l.min(); jl = s - N + int(np.flatnonzero(win_l == L)[-1])
        if l[s] < L and s - jl >= gap_days and c[s] <= L:
            stop = l[s] - buf * a
            legs.append((1, "stop", float(L), float(stop), float(L + R * (L - stop))))
        Hh = win_h.max(); jh = s - N + int(np.flatnonzero(win_h == Hh)[-1])
        if h[s] > Hh and s - jh >= gap_days and c[s] >= Hh:
            stop = h[s] + buf * a
            legs.append((-1, "stop", float(Hh), float(stop), float(Hh - R * (stop - Hh))))
        if len(legs) == 1:
            t = s + 1
            out.append({"t": t, "legs": legs, "last_fill": t, "end": t + H - 1})
    return out


def orders_nr(o, h, l, c, at, setup="NR7", stop="opp", exit="c1"):
    n = len(c)
    rng = h - l
    H = 1 if exit == "c1" else 3
    out = []
    for s in range(6 if setup == "NR7" else 3, n):
        if rng[s] <= 0:
            continue
        if setup == "NR7":
            ok = rng[s] <= rng[s - 6:s].min()
        else:
            ok = h[s] <= h[s - 1] and l[s] >= l[s - 1] and rng[s] <= rng[s - 3:s].min()
        if not ok:
            continue
        hi, lo = float(h[s]), float(l[s])
        sl_long, sl_short = (lo, hi) if stop == "opp" else ((hi + lo) / 2, (hi + lo) / 2)
        tl = hi + 2 * (hi - sl_long) if exit == "t2" else NAN
        ts = lo - 2 * (sl_short - lo) if exit == "t2" else NAN
        t = s + 1
        out.append({"t": t, "legs": [(1, "stop", hi, sl_long, tl), (-1, "stop", lo, sl_short, ts)],
                    "last_fill": t, "end": t + H - 1})
    return out


def orders_oops(o, h, l, c, at, pre, g=0.0, k=1.0, exit="close"):
    n = len(c)
    out = []
    for t in range(1, n):
        a, p = at[t], pre[t]
        if not (np.isfinite(a) and np.isfinite(p)):
            continue
        leg = None
        if p < l[t - 1] - g * a:
            E = float(l[t - 1]); T = float(c[t - 1]) if exit == "fill" and c[t - 1] > E else NAN
            leg = (1, "stop", E, E - k * a, T)
        elif p > h[t - 1] + g * a:
            E = float(h[t - 1]); T = float(c[t - 1]) if exit == "fill" and c[t - 1] < E else NAN
            leg = (-1, "stop", E, E + k * a, T)
        if leg is not None:
            out.append({"t": t, "legs": [leg], "last_fill": t, "end": t})
    return out


def orders_pdhl(o, h, l, c, at, b=0.0, s=0.5, target="pc"):
    n = len(c)
    out = []
    for t in range(1, n + 1):
        a = at[t]
        if not np.isfinite(a):
            continue
        legs = []
        Es = float(h[t - 1] + b * a); Ss = Es + s * a
        El = float(l[t - 1] - b * a); Sl = El - s * a
        if target == "pc":
            pc = float(c[t - 1])
            if pc < Es:
                legs.append((-1, "limit", Es, Ss, pc))
            if pc > El:
                legs.append((1, "limit", El, Sl, pc))
        else:
            legs.append((-1, "limit", Es, Ss, Es - (Ss - Es)))
            legs.append((1, "limit", El, Sl, El + (El - Sl)))
        if legs:
            out.append({"t": t, "legs": legs, "last_fill": t, "end": t})
    return out


def orders_fvg(o, h, l, c, at, min_gap=0.1, buf=0.1, R=3.0, days=4):
    n = len(c)
    out = []
    for t in range(3, n + 1):
        a = at[t - 1]
        if not np.isfinite(a):
            continue
        ha, la = h[t - 3], l[t - 3]
        hc, lc_, cc = h[t - 1], l[t - 1], c[t - 1]
        leg = None
        if lc_ > ha and lc_ - ha >= min_gap * a and cc > lc_:
            E = float(lc_); S = float(ha - buf * a)
            leg = (1, "limit", E, S, E + R * (E - S))
        elif hc < la and la - hc >= min_gap * a and cc < hc:
            E = float(hc); S = float(la + buf * a)
            leg = (-1, "limit", E, S, E - R * (S - E))
        if leg is not None:
            out.append({"t": t, "legs": [leg], "last_fill": t + days - 1, "end": t + days - 1})
    return out


def orders_pdhl_break(o, h, l, c, at, b=0.0, s=0.5, exit="close"):
    n = len(c)
    out = []
    for t in range(1, n + 1):
        a = at[t]
        if not np.isfinite(a):
            continue
        El = float(h[t - 1] + b * a); Sl = El - s * a
        Es = float(l[t - 1] - b * a); Ss = Es + s * a
        Tl = El + 2 * (El - Sl) if exit == "t2" else NAN
        Ts = Es - 2 * (Ss - Es) if exit == "t2" else NAN
        out.append({"t": t, "legs": [(1, "stop", El, Sl, Tl), (-1, "stop", Es, Ss, Ts)], "last_fill": t, "end": t})
    return out


def orders_week_nr(o, h, l, c, week, setup="NR4w", stop="opp", exit="fri"):
    """week: an id per day (equal ids = same week, in order). Orders live over the whole next week."""
    week = np.asarray(week)
    starts = np.r_[0, np.flatnonzero(week[1:] != week[:-1]) + 1]
    ends = np.r_[starts[1:] - 1, len(week) - 1]
    wh = np.array([h[a:b + 1].max() for a, b in zip(starts, ends)])
    wl = np.array([l[a:b + 1].min() for a, b in zip(starts, ends)])
    rng = wh - wl
    out = []
    for w in range(len(starts) - 1):
        if rng[w] <= 0:
            continue
        if setup == "NR4w":
            ok = w >= 3 and rng[w] <= rng[w - 3:w].min()
        else:
            ok = w >= 1 and wh[w] <= wh[w - 1] and wl[w] >= wl[w - 1]
        if not ok:
            continue
        hi, lo = float(wh[w]), float(wl[w])
        sl_long, sl_short = (lo, hi) if stop == "opp" else ((hi + lo) / 2, (hi + lo) / 2)
        tl = hi + 2 * (hi - sl_long) if exit == "t2" else NAN
        ts = lo - 2 * (sl_short - lo) if exit == "t2" else NAN
        t, e = int(starts[w + 1]), int(ends[w + 1])
        out.append({"t": t, "legs": [(1, "stop", hi, sl_long, tl), (-1, "stop", lo, sl_short, ts)],
                    "last_fill": e, "end": e})
    return out


# ------------------------------------------------------------------ daily simulator
def _post_entry(o, h, l, c, kind, E):
    """'path' mode: the day runs open -> nearer extreme -> farther extreme -> close. Lowest and highest price
    AFTER a long entry at E (stop entry: first rise through E; limit entry: first fall below E)."""
    pts = [o, l, h, c] if (o - l) < (h - o) else [o, h, l, c]
    for k in range(3):
        a, b = pts[k], pts[k + 1]
        if (kind == "stop" and a < E <= b) or (kind == "limit" and a >= E > b):
            post = [E] + pts[k + 1:]
            return min(post), max(post)
    return l, h          # not reached on the path (cannot happen when the order filled): be cautious


def _long_daily(o, h, l, c, t, kind, E, S, T, last_fill, end, mode="conservative"):
    """Long leg on prices (possibly mirrored). Returns (fill_day, fill, exit_day, exit, how) or None."""
    hasT = not math.isnan(T)
    for d in range(t, min(last_fill, len(c) - 1) + 1):
        at_open = False
        if kind == "stop":
            if o[d] >= E:
                fill, at_open = o[d], True
            elif h[d] >= E:
                fill = E
            else:
                continue
        else:
            if o[d] < E:
                fill, at_open = o[d], True
            elif l[d] < E:
                fill = E
            else:
                continue
        if fill <= S:
            return d, fill, d, fill, "stop"
        if mode == "path" and not at_open:
            post_min, post_max = _post_entry(o[d], h[d], l[d], c[d], kind, E)
        else:
            post_min = l[d]
            post_max = h[d] if (kind == "stop" or at_open) else c[d]
        if post_min <= S:
            return d, fill, d, S, "stop"
        if hasT:
            if fill > T:
                return d, fill, d, fill, "target"
            if post_max > T:
                return d, fill, d, T, "target"
        if d >= end:
            return d, fill, d, c[d], "time"
        for u in range(d + 1, min(end, len(c) - 1) + 1):
            if o[u] <= S:
                return d, fill, u, o[u], "stop"
            if hasT and o[u] > T:
                return d, fill, u, o[u], "target"
            if l[u] <= S:
                return d, fill, u, S, "stop"
            if hasT and h[u] > T:
                return d, fill, u, T, "target"
            if u == end:
                return d, fill, u, c[u], "time"
        u = len(c) - 1                       # data ends before the time exit: last close
        return d, fill, u, c[u], "data_end"
    return None


def sim_leg_daily(o, h, l, c, t, leg, last_fill, end, mode="conservative"):
    side, kind, E, S, T = leg
    if side == 1:
        r = _long_daily(o, h, l, c, t, kind, E, S, T, last_fill, end, mode)
    else:
        r = _long_daily(-o, -l, -h, -c, t, kind, -E, -S, -T, last_fill, end, mode)
    if r is None:
        return None
    fd, fill, xd, ex, how = r
    if side == -1:
        fill, ex = -fill, -ex
    return {"side": side, "fill_day": fd, "fill": float(fill), "exit_day": xd, "exit": float(ex), "how": how,
            "E": E, "S": S, "T": T}


def _net(tr, cost):
    risk = abs(tr["E"] - tr["S"])
    g = tr["side"] * (tr["exit"] - tr["fill"])
    tr["R"] = g / risk
    tr["R_net"] = (g - cost * tr["fill"]) / risk
    tr["pnl_pct"] = tr["side"] * (tr["exit"] / tr["fill"] - 1) * 100 - cost * 100
    return tr


def sim_order_daily(o, h, l, c, t, legs, last_fill, end, cost=0.0002, mode="conservative"):
    res = [r for r in (sim_leg_daily(o, h, l, c, t, lg, last_fill, end, mode) for lg in legs) if r is not None]
    if not res:
        return None
    first = min(r["fill_day"] for r in res)
    res = [_net(r, cost) for r in res if r["fill_day"] == first]
    if len(res) > 1:
        gapped = [r for r in res if r["fill"] == o[first] and o[first] != (r["E"])]
        if len(gapped) == 1:
            return gapped[0]
        return min(res, key=lambda r: r["R_net"])
    return res[0]


def run_daily(o, h, l, c, orders, cost=0.0002, mode="conservative"):
    """One trade at a time: an order is skipped while a trade (or a pending multi-day order) is still live."""
    o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c))
    rows, busy = [], -1
    for od in sorted(orders, key=lambda x: x["t"]):
        t = od["t"]
        if t >= len(c) or t <= busy:
            continue
        tr = sim_order_daily(o, h, l, c, t, od["legs"], od["last_fill"], od["end"], cost, mode)
        if tr is None:
            busy = min(od["last_fill"], len(c) - 1) if od["last_fill"] > t else busy
            continue
        busy = tr["exit_day"]
        rows.append({"order_day": t, "entry_day": tr["fill_day"], "exit_day": tr["exit_day"], "side": tr["side"],
                     "E": tr["E"], "S": tr["S"], "T": tr["T"], "fill": tr["fill"], "exit": tr["exit"],
                     "how": tr["how"], "R": tr["R"], "R_net": tr["R_net"], "pnl_pct": tr["pnl_pct"]})
    cols = ["order_day", "entry_day", "exit_day", "side", "E", "S", "T", "fill", "exit", "how", "R", "R_net", "pnl_pct"]
    return pd.DataFrame(rows, columns=cols)


# ------------------------------------------------------------------ minute simulator
@njit(cache=True)
def _after_fill(o, h, l, c, side, fill, i, S, T, end, through):
    """Exit of a filled leg (prices as given, side +1/-1). Returns exit, exit_i, how (1 stop, 2 target, 3 time)."""
    hasT = not np.isnan(T)
    if side == 1:
        if fill <= S:
            return fill, i, 1
        if l[i] <= S:
            return S, i, 1
    else:
        if fill >= S:
            return fill, i, 1
        if h[i] >= S:
            return S, i, 1
    if i >= end:
        return c[i], i, 3
    for m in range(i + 1, end + 1):
        if side == 1:
            if o[m] <= S:
                return o[m], m, 1
            if hasT and o[m] >= T + through:
                return o[m], m, 2
            if l[m] <= S:
                return S, m, 1
            if hasT and h[m] >= T + through:
                return T, m, 2
        else:
            if o[m] >= S:
                return o[m], m, 1
            if hasT and o[m] <= T - through:
                return o[m], m, 2
            if h[m] >= S:
                return S, m, 1
            if hasT and l[m] <= T - through:
                return T, m, 2
    return c[end], end, 3


@njit(cache=True)
def _trigger(o, h, l, side, kind, E, i, through):
    if kind == 2:                       # market: the open of the placement bar
        return o[i]
    if side == 1:
        if kind == 0:
            if o[i] >= E:
                return o[i]
            if h[i] >= E:
                return E
        else:
            if o[i] <= E - through:
                return o[i]
            if l[i] <= E - through:
                return E
    else:
        if kind == 0:
            if o[i] <= E:
                return o[i]
            if l[i] <= E:
                return E
        else:
            if o[i] >= E + through:
                return o[i]
            if h[i] >= E + through:
                return E
    return np.nan


@njit(cache=True)
def sim_minutes(o, h, l, c, L, place, last_fill, end, through):
    """L (orders, 2, 5) = side, kind (0 stop, 1 limit, 2 market), E, S, T per leg (nan side = no leg).
    Out (orders, 7): filled, side, fill, fill_i, exit, exit_i, how (1 stop, 2 target, 3 time)."""
    K = L.shape[0]
    out = np.zeros((K, 7))
    busy = -1
    for k in range(K):
        if place[k] <= busy or place[k] < 0 or end[k] < place[k]:
            continue
        done = False
        for i in range(place[k], last_fill[k] + 1):
            best_side = 0.0
            best = (0.0, 0, 0)
            best_fill = 0.0
            best_r = np.inf
            for j in range(2):
                sd = L[k, j, 0]
                if np.isnan(sd):
                    continue
                side = int(sd)
                E = L[k, j, 2]; S = L[k, j, 3]; T = L[k, j, 4]
                f = _trigger(o, h, l, side, int(L[k, j, 1]), E, i, through)
                if np.isnan(f):
                    continue
                ex, ei, how = _after_fill(o, h, l, c, side, f, i, S, T, end[k], through)
                r = side * (ex - f) / abs(E - S)
                if r < best_r:
                    best_r = r; best = (ex, ei, how); best_side = sd; best_fill = f
            if best_side != 0.0:
                out[k, 0] = 1; out[k, 1] = best_side; out[k, 2] = best_fill; out[k, 3] = i
                out[k, 4] = best[0]; out[k, 5] = best[1]; out[k, 6] = best[2]
                busy = best[1]
                done = True
                break
        if not done:
            busy = last_fill[k]
    return out
