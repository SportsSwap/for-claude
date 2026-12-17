"""R5-M daily systems: idea 3 multi-horizon trend (vol-targeted) and idea 6 Turtle System 1 / 2.
Declarations: results/research_bots/round5/mnq/i3_multi_trend/ and i6_turtle/DECLARATION.md.
"""
import math

import numpy as np
import pandas as pd

GATE_END = pd.Timestamp("2012-12-01")
OLD_COST_PCT = 0.00074


def cost_pts_series(dates, close, pts):
    """Round-trip cost in points per day: `pts` from Dec 2012, 0.074% of price before (x pts/2 for the stress)."""
    old = np.asarray(dates) < np.datetime64(GATE_END)
    return np.where(old, OLD_COST_PCT * close * (pts / 2.0), pts)


# ================================================================== idea 3
def rebalance_mask(dates, kind):
    d = pd.DatetimeIndex(dates)
    if kind == "daily":
        return np.ones(len(d), bool)
    key = d.to_period("M") if kind == "monthly" else d.to_period("W-FRI")
    k = np.asarray(key.astype(str))
    return np.r_[k[1:] != k[:-1], True]


def trend_signal(close):
    s = np.zeros(len(close))
    c = pd.Series(close)
    for h in (21, 63, 252):
        s += np.sign((c / c.shift(h) - 1.0).to_numpy())
    s = s / 3.0
    s[:252] = np.nan
    return s


def trend_positions(dates, close, kind, vol_n, long_only, target=0.15, cap=2.0):
    """Weights (vol-targeted) and fixed directions held from each close to the next."""
    r = np.r_[np.nan, close[1:] / close[:-1] - 1.0]
    vol = pd.Series(r).rolling(vol_n).std(ddof=1).to_numpy() * math.sqrt(252)
    s = trend_signal(close)
    if long_only:
        s = np.where(s > 0, s, np.where(np.isnan(s), np.nan, 0.0))
    raw = s * np.minimum(cap, target / vol)
    dirn = np.sign(s)
    mask = rebalance_mask(dates, kind)
    w = np.full(len(close), np.nan); f = np.full(len(close), np.nan)
    cw = cf = np.nan
    for t in range(len(close)):
        if mask[t] and np.isfinite(raw[t]):
            cw, cf = raw[t], dirn[t]
        w[t], f[t] = cw, cf
    return np.nan_to_num(w), np.nan_to_num(f)


def exposure_pnl(expo, close, cost_pts):
    """Daily % pnl: exposure held from close t-1 earns return t; turnover cost (half a round trip per side) at t."""
    r = np.r_[0.0, close[1:] / close[:-1] - 1.0]
    held = np.r_[0.0, expo[:-1]]
    turn = np.abs(np.diff(np.r_[0.0, expo]))
    return (held * r - turn * (cost_pts / close) / 2.0) * 100.0


def direction_trades(dates, close, dirn):
    """1-contract trades from a fixed direction series (enter/exit at closes)."""
    rows = []
    cur, start = 0.0, 0
    for t in range(len(dirn) + 1):
        dnow = dirn[t] if t < len(dirn) else 0.0
        if dnow != cur:
            if cur != 0:
                rows.append((start, t - 1, cur))
            cur, start = dnow, t
    ords = np.array([pd.Timestamp(x).toordinal() for x in dates])
    return pd.DataFrame({"day": [ords[a] for a, b, s in rows], "xday": [ords[b] for a, b, s in rows],
                         "side": [s for a, b, s in rows], "entry": [close[a] for a, b, s in rows],
                         "exit": [close[b] for a, b, s in rows]})


# ================================================================== idea 6
def wilder_n(H, L, C, n=20):
    pc = np.r_[np.nan, C[:-1]]
    tr = np.fmax(H, pc) - np.fmin(L, pc)
    tr[0] = H[0] - L[0]
    N = np.full(len(C), np.nan)
    N[n - 1] = tr[:n].mean()
    for t in range(n, len(C)):
        N[t] = (19 * N[t - 1] + tr[t]) / 20
    return N


def _prior_max(x, n):
    return pd.Series(x).rolling(n).max().shift(1).to_numpy()


def _prior_min(x, n):
    return pd.Series(x).rolling(n).min().shift(1).to_numpy()


def turtle(O, H, L, C, entry_n, exit_n, stop_mult, max_units, skip, fs_n=55):
    """Returns (unit trades DataFrame cols ei, xi, side, entry, exit, n_entry; daily exposure in contracts at each
    close; daily point pnl per contract-sum (mark to market))."""
    n = len(C)
    Nn = wilder_n(H, L, C)
    Np = np.r_[np.nan, Nn[:-1]]
    hi_e, lo_e = _prior_max(H, entry_n), _prior_min(L, entry_n)
    hi_x, lo_x = _prior_max(H, exit_n), _prior_min(L, exit_n)
    hi_f, lo_f = _prior_max(H, fs_n), _prior_min(L, fs_n)
    trades = []
    expo = np.zeros(n)
    mtm = np.zeros(n)
    pos = 0; units = []; stop = 0.0; n0 = 0.0
    hpos = 0; hentry = 0.0; hstop = 0.0; last_win = False
    for t in range(1, n):
        if not (np.isfinite(Np[t]) and np.isfinite(hi_e[t]) and np.isfinite(hi_f[t])):
            continue
        # ---------- hypothetical S1 tracker (skip rule): 1 unit, same stops
        if skip:
            if hpos != 0:
                lvl = max(hstop, lo_x[t]) if hpos == 1 else min(hstop, hi_x[t])
                hx = np.nan
                if hpos == 1:
                    hx = O[t] if O[t] <= lvl else (lvl if L[t] <= lvl else np.nan)
                else:
                    hx = O[t] if O[t] >= lvl else (lvl if H[t] >= lvl else np.nan)
                if np.isfinite(hx):
                    last_win = hpos * (hx - hentry) > 0
                    hpos = 0
        prev_last_win = last_win
        up = H[t] >= hi_e[t]; dn = L[t] <= lo_e[t]
        if skip and hpos == 0 and (up ^ dn):
            hpos = 1 if up else -1
            hentry = max(O[t], hi_e[t]) if up else min(O[t], lo_e[t])
            hstop = hentry - hpos * stop_mult * Np[t]
        # ---------- real position
        exited = False
        if pos != 0:
            lvl = max(stop, lo_x[t]) if pos == 1 else min(stop, hi_x[t])
            xp = np.nan
            if pos == 1:
                xp = O[t] if O[t] <= lvl else (lvl if L[t] <= lvl else np.nan)
            else:
                xp = O[t] if O[t] >= lvl else (lvl if H[t] >= lvl else np.nan)
            if np.isfinite(xp):
                for (ei, ep, nn) in units:
                    trades.append((ei, t, pos, ep, xp, nn))
                    mtm[t] += pos * (xp - (C[t - 1] if ei < t else ep))
                units = []; pos = 0; exited = True
            else:
                _adds(units, pos, O[t], H[t], L[t], t, n0, max_units)
                stop = units[-1][1] - pos * stop_mult * n0
                if (pos == 1 and L[t] <= stop) or (pos == -1 and H[t] >= stop):
                    for (ei, ep, nn) in units:
                        trades.append((ei, t, pos, ep, stop, nn))
                        mtm[t] += pos * (stop - (C[t - 1] if ei < t else ep))
                    units = []; pos = 0; exited = True
                else:
                    for (ei, ep, nn) in units:
                        mtm[t] += pos * (C[t] - (C[t - 1] if ei < t else ep))
        if pos == 0 and not exited:
            side = 0
            if up ^ dn:
                allowed = (not skip) or (not prev_last_win)
                if allowed:
                    side = 1 if up else -1
                    lvl = hi_e[t] if up else lo_e[t]
                elif skip:
                    fu, fd = H[t] >= hi_f[t], L[t] <= lo_f[t]
                    if fu ^ fd:
                        side = 1 if fu else -1
                        lvl = hi_f[t] if fu else lo_f[t]
            if side != 0:
                ep = max(O[t], lvl) if side == 1 else min(O[t], lvl)
                n0 = Np[t]; pos = side; units = [(t, ep, n0)]
                _adds(units, pos, O[t], H[t], L[t], t, n0, max_units, first_day=True)
                stop = units[-1][1] - pos * stop_mult * n0
                xl = max(stop, lo_x[t]) if pos == 1 else min(stop, hi_x[t])
                if (pos == 1 and L[t] <= xl) or (pos == -1 and H[t] >= xl):
                    for (ei, ep2, nn) in units:
                        trades.append((ei, t, pos, ep2, xl, nn))
                        mtm[t] += pos * (xl - ep2)
                    units = []; pos = 0
                else:
                    for (ei, ep2, nn) in units:
                        mtm[t] += pos * (C[t] - ep2)
        expo[t] = pos * len(units)
    tr = pd.DataFrame(trades, columns=["ei", "xi", "side", "entry", "exit", "n_entry"])
    return tr, expo, mtm


def _adds(units, pos, o, h, l, t, n0, max_units, first_day=False):
    while len(units) < max_units:
        lvl = units[-1][1] + pos * 0.5 * n0
        if pos == 1:
            if not first_day and o >= lvl and units[-1][0] < t:
                units.append((t, o, n0))
            elif h >= lvl:
                units.append((t, lvl, n0))
            else:
                break
        else:
            if not first_day and o <= lvl and units[-1][0] < t:
                units.append((t, o, n0))
            elif l <= lvl:
                units.append((t, lvl, n0))
            else:
                break
