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
    """Turtle system on daily OHLC. Each day is walked along the path open -> low -> high -> close (up day) or
    open -> high -> low -> close (down day). Returns (unit trades: ei, xi, side, entry, exit, n_entry; exposure in
    contracts at each close; daily point pnl, marked to market, summed over contracts)."""
    n = len(C)
    Nn = wilder_n(H, L, C)
    Np = np.r_[np.nan, Nn[:-1]]
    hi_e, lo_e = _prior_max(H, entry_n), _prior_min(L, entry_n)
    hi_x, lo_x = _prior_max(H, exit_n), _prior_min(L, exit_n)
    hi_f, lo_f = _prior_max(H, fs_n), _prior_min(L, fs_n)
    trades = []
    expo = np.zeros(n)
    mtm = np.zeros(n)
    st = {"pos": 0, "units": [], "stop": 0.0, "n0": 0.0}
    hpos = 0; hentry = 0.0; hstop = 0.0; last_win = False

    def exit_level(t):
        return max(st["stop"], lo_x[t]) if st["pos"] == 1 else min(st["stop"], hi_x[t])

    def close_all(t, px):
        pos = st["pos"]
        for (ei, ep, nn) in st["units"]:
            trades.append((ei, t, pos, ep, px, nn))
            mtm[t] += pos * (px - (C[t - 1] if ei < t else ep))
        st["units"] = []; st["pos"] = 0

    def add_until(t, b, fill_at_open):
        """Add units while the next add level is reached by price b (moving in the trade's favour)."""
        pos = st["pos"]
        while len(st["units"]) < max_units:
            lvl = st["units"][-1][1] + pos * 0.5 * st["n0"]
            if pos * (b - lvl) >= 0:
                st["units"].append((t, b if fill_at_open else lvl, st["n0"]))
                if fill_at_open:
                    fill_at_open = False
            else:
                break
        st["stop"] = st["units"][-1][1] - pos * stop_mult * st["n0"]

    for t in range(1, n):
        if not (np.isfinite(Np[t]) and np.isfinite(hi_e[t]) and np.isfinite(hi_f[t])):
            continue
        # ---------- hypothetical 1-unit S1 tracker for the skip rule
        if skip and hpos != 0:
            lvl = max(hstop, lo_x[t]) if hpos == 1 else min(hstop, hi_x[t])
            if hpos == 1:
                hx = O[t] if O[t] <= lvl else (lvl if L[t] <= lvl else np.nan)
            else:
                hx = O[t] if O[t] >= lvl else (lvl if H[t] >= lvl else np.nan)
            if np.isfinite(hx):
                last_win = hpos * (hx - hentry) > 0
                hpos = 0
        prev_last_win = last_win
        up = H[t] > hi_e[t]; dn = L[t] < lo_e[t]   # the source: price EXCEEDS the channel
        if skip and hpos == 0 and (up ^ dn):
            hpos = 1 if up else -1
            hentry = max(O[t], hi_e[t]) if up else min(O[t], lo_e[t])
            hstop = hentry - hpos * stop_mult * Np[t]
        # ---------- which entry is allowed today (if flat)
        want, lvl_in = 0, np.nan
        if up ^ dn:
            if (not skip) or (not prev_last_win):
                want, lvl_in = (1, hi_e[t]) if up else (-1, lo_e[t])
            else:
                fu, fd = H[t] > hi_f[t], L[t] < lo_f[t]
                if fu ^ fd:
                    want, lvl_in = (1, hi_f[t]) if fu else (-1, lo_f[t])
        path = [O[t], L[t], H[t], C[t]] if C[t] >= O[t] else [O[t], H[t], L[t], C[t]]
        exited = False
        held_from_yday = st["pos"] != 0
        # open
        if st["pos"] != 0:
            if st["pos"] * (O[t] - exit_level(t)) <= 0:
                close_all(t, O[t]); exited = True
            else:
                add_until(t, O[t], True)
        elif want != 0 and want * (O[t] - lvl_in) > 0:
            st["pos"], st["n0"], st["units"] = want, Np[t], [(t, O[t], Np[t])]
            add_until(t, O[t], True)
        # legs
        for a, b in zip(path[:-1], path[1:]):
            if b == a:
                continue
            mv = 1 if b > a else -1
            if st["pos"] != 0:
                if mv == st["pos"]:
                    add_until(t, b, False)
                else:
                    xl = exit_level(t)
                    if st["pos"] * (b - xl) <= 0:
                        close_all(t, xl); exited = True
            elif not exited and want == mv and mv * (b - lvl_in) > 0 and mv * (a - lvl_in) <= 0:
                st["pos"], st["n0"], st["units"] = want, Np[t], [(t, lvl_in, Np[t])]
                add_until(t, b, False)
        if st["pos"] != 0:
            for (ei, ep, nn) in st["units"]:
                mtm[t] += st["pos"] * (C[t] - (C[t - 1] if ei < t else ep))
        expo[t] = st["pos"] * len(st["units"])
    tr = pd.DataFrame(trades, columns=["ei", "xi", "side", "entry", "exit", "n_entry"])
    return tr, expo, mtm
