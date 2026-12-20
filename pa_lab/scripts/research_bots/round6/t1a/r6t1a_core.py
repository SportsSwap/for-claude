"""R6-T1a order simulator for the daily dip family (results/research_bots/round6/t1a/COMMON_RULES.md).

Days are positions in the daily series. Segment i of the price path = the bars after day i-1's 16:00 close up to and
including day i's close bar (the daily bar itself on daily data; 1-minute bars day and night in stage 2).

Entry types (otype): 0 buy at the signal close; 1 next-day LIMIT at oprice (traded through, or at a lower open);
2 next-day BUY STOP at oprice (touch, or at a higher open); 3 buy at the close AND a one-session add LIMIT at oprice
(second unit). Orders are valid for segment i+1 only (to the next 16:00 close); a new setup re-places them.
Stops (stopmode): 0 first fill - k x ATR(signal day); 1 min(signal low, lows of completed bars after the signal
close and before the fill bar) - 0.25 ATR, never below fill - 3 ATR. Targets (tgtmode): 1 fill + R x (fill - stop),
live after the fill bar; 2 resting sell limit at the previous day's high, live from the session after the fill day.
Close exits (exitc, bail_c = first close above the fill) from the fill day's close for intraday fills, from the next
close for close entries; bail_o = first session open (09:30 bar, oidx) above the fill; time cap H closes after the
fill day. Prices on the tick grid: buy limits and protective stops round down, buy stops and
targets round up. Fill bar: only the stop is checked (conservative). Same bar stop and target = stop first.
"""
import numpy as np
import pandas as pd
from numba import njit

HOW = {1: "stop", 2: "target", 3: "time", 4: "exit"}


@njit(cache=True)


@njit(cache=True)
def _rdn(x, tick):
    return np.floor(x / tick + 1e-9) * tick if tick > 0 else x


@njit(cache=True)
def _rup(x, tick):
    return np.ceil(x / tick - 1e-9) * tick if tick > 0 else x


@njit(cache=True)
def _sim2(c, lsig_d, atr, setup, otype, oprice, k, stopmode, tgtmode, R, exitc, bail_c, bail_o, H, hprev, touch,
          po, ph, pl, seg, oidx, tick):
    n = len(c)
    cap = n + 1
    t_sig = np.zeros(cap, np.int64); t_in = np.zeros(cap, np.int64); t_out = np.zeros(cap, np.int64)
    t_un = np.zeros(cap); t_p0 = np.zeros(cap); t_sw = np.zeros(cap); t_px = np.zeros(cap); t_pts = np.zeros(cap)
    t_at = np.zeros(cap); t_how = np.zeros(cap, np.int64)
    o_day = np.zeros(cap, np.int64); o_fill = np.zeros(cap, np.bool_)
    m = 0; mo = 0
    state = 0                      # 0 flat, 1 entry order pending, 2 in position
    i_sig = 0; fill_day = 0; fill_bar = -1; close_entry = False
    e0 = 0.0; S = 0.0; T = 0.0; units = 0.0; sw = 0.0; a0 = 0.0; L = 0.0; lowsince = 0.0
    add_pend = False; add_L = 0.0; add_seg = -1; add_ord = -1; cur_ord = -1
    for i in range(n):
        stopped = False
        if state != 0:
            for j in range(seg[i], seg[i + 1]):
                if state == 1:
                    fill = np.nan
                    if otype == 1:
                        if po[j] < L or (touch and po[j] <= L):
                            fill = po[j]
                        elif pl[j] < L or (touch and pl[j] <= L):
                            fill = L
                    else:
                        if po[j] >= L:
                            fill = po[j]
                        elif ph[j] >= L:
                            fill = L
                    if fill == fill:
                        state = 2; e0 = fill; units = 1.0; sw = fill; fill_day = i; fill_bar = j; close_entry = False
                        o_fill[cur_ord] = True
                        if stopmode == 1:
                            S = min(lsig_d[i_sig], lowsince) - 0.25 * a0
                            S = max(S, fill - 3.0 * a0)
                        else:
                            S = fill - k * a0
                        S = _rdn(S, tick)
                        T = _rup(fill + R * (fill - S), tick) if tgtmode == 1 else 0.0
                        if pl[j] <= S:        # the fill bar also reached the stop: stopped in that bar
                            t_sig[m] = i_sig; t_in[m] = fill_day; t_out[m] = i; t_un[m] = units; t_p0[m] = e0
                            t_sw[m] = sw; t_px[m] = S; t_pts[m] = units * S - sw; t_at[m] = a0; t_how[m] = 1
                            m += 1; state = 0; stopped = True
                            break
                    else:
                        lowsince = min(lowsince, pl[j])
                    continue
                # ---- in position: first-profitable-open exit at the 09:30 bar
                if bail_o and j == oidx[i] and j > fill_bar and po[j] > e0:
                    t_sig[m] = i_sig; t_in[m] = fill_day; t_out[m] = i; t_un[m] = units; t_p0[m] = e0
                    t_sw[m] = sw; t_px[m] = po[j]; t_pts[m] = units * po[j] - sw; t_at[m] = a0; t_how[m] = 4
                    m += 1; state = 0
                    break
                tg = 0.0
                if tgtmode == 1:
                    tg = T
                elif tgtmode == 2 and i > fill_day:
                    tg = _rup(hprev[i], tick)
                hit = 0; xf = 0.0
                if po[j] <= S:
                    hit = 1; xf = po[j]
                elif tg > 0 and (po[j] > tg or (touch and po[j] >= tg)):
                    hit = 2; xf = po[j]
                else:
                    added = False
                    if add_pend and add_seg == i:
                        af = np.nan
                        if po[j] < add_L:
                            af = po[j]
                        elif pl[j] < add_L:
                            af = add_L
                        if af == af:
                            units += 1.0; sw += af; add_pend = False; added = True; o_fill[add_ord] = True
                    if pl[j] <= S:
                        hit = 1; xf = S
                    elif (not added) and tg > 0 and (ph[j] > tg or (touch and ph[j] >= tg)):
                        hit = 2; xf = tg
                if hit > 0:
                    t_sig[m] = i_sig; t_in[m] = fill_day; t_out[m] = i; t_un[m] = units; t_p0[m] = e0
                    t_sw[m] = sw; t_px[m] = xf; t_pts[m] = units * xf - sw; t_at[m] = a0; t_how[m] = hit
                    m += 1; state = 0; stopped = True
                    break
            if state == 1:                    # unfilled by this close: cancelled
                state = 0
            add_pend = add_pend and add_seg > i
            if state == 2:
                can = (i > fill_day) or (not close_entry)
                xh = 0
                if can and (exitc[i] or (bail_c and c[i] > e0)):
                    xh = 4
                elif i - fill_day >= H:
                    xh = 3
                if xh > 0:
                    t_sig[m] = i_sig; t_in[m] = fill_day; t_out[m] = i; t_un[m] = units; t_p0[m] = e0
                    t_sw[m] = sw; t_px[m] = c[i]; t_pts[m] = units * c[i] - sw; t_at[m] = a0; t_how[m] = xh
                    m += 1; state = 0; add_pend = False
        if state == 0 and (not stopped) and setup[i] and atr[i] > 0 and i < n - 1:
            i_sig = i; a0 = atr[i]
            if otype == 0 or otype == 3:
                state = 2; e0 = c[i]; units = 1.0; sw = c[i]; fill_day = i; fill_bar = seg[i + 1] - 1
                close_entry = True
                S = _rdn(e0 - k * a0, tick)
                T = _rup(e0 + R * (e0 - S), tick) if tgtmode == 1 else 0.0
                if otype == 3 and oprice[i] == oprice[i]:
                    add_pend = True; add_L = _rdn(oprice[i], tick); add_seg = i + 1
                    o_day[mo] = i; o_fill[mo] = False; add_ord = mo; mo += 1
            elif oprice[i] == oprice[i]:
                state = 1; L = _rdn(oprice[i], tick) if otype == 1 else _rup(oprice[i], tick); lowsince = np.inf
                o_day[mo] = i; o_fill[mo] = False; cur_ord = mo; mo += 1
    return (t_sig[:m], t_in[:m], t_out[:m], t_un[:m], t_p0[:m], t_sw[:m], t_px[:m], t_pts[:m], t_at[:m], t_how[:m],
            o_day[:mo], o_fill[:mo])


def simulate2(o, h, l, c, atr, setup, otype, oprice, k=6.0, stopmode=0, tgtmode=0, R=0.0, exitc=None, bail_c=False,
              bail_o=False, H=10, path=None, touch=False, tick=0.25):
    """Trades and orders of one version (see module doc). Returns (trades DataFrame, orders DataFrame)."""
    c = np.asarray(c, float); n = len(c)
    h = np.asarray(h, float)
    if path is None:
        path = {"po": np.asarray(o, float), "ph": h, "pl": np.asarray(l, float), "seg": np.arange(n + 1),
                "oidx": np.arange(n)}
    ex = np.zeros(n, np.bool_) if exitc is None else np.asarray(exitc, np.bool_)
    hprev = np.r_[np.nan, h[:-1]]
    a = np.nan_to_num(np.asarray(atr, float), nan=0.0)
    r = _sim2(c, np.asarray(l, float), a, np.asarray(setup, np.bool_), int(otype), np.asarray(oprice, float), float(k),
              int(stopmode), int(tgtmode), float(R), ex, bool(bail_c), bool(bail_o), int(H), hprev, bool(touch),
              np.asarray(path["po"], float), np.asarray(path["ph"], float), np.asarray(path["pl"], float),
              np.asarray(path["seg"], np.int64), np.asarray(path["oidx"], np.int64), float(tick))
    tr = pd.DataFrame({"i_sig": r[0], "i_in": r[1], "i_out": r[2], "units": r[3], "px_in": r[4], "sum_px_in": r[5],
                       "px_out": r[6], "pts": r[7], "atr": r[8], "how": [HOW[x] for x in r[9]]})
    orders = pd.DataFrame({"i_sig": r[10], "filled": r[11]})
    return tr, orders


def daily_pnl_pct(tr, n, pts_cost=0.0, pct_cost=0.0):
    """Daily % pnl of the first entry price, net, booked on the exit day."""
    out = np.zeros(n)
    if len(tr):
        net = (tr["pts"].to_numpy(float) - pct_cost * tr["sum_px_in"].to_numpy(float)
               - pts_cost * tr["units"].to_numpy(float)) / tr["px_in"].to_numpy(float) * 100.0
        np.add.at(out, tr["i_out"].to_numpy(np.int64), net)
    return out


def random_walk_path(n_days, seed=0, per_day=400, tick=0.25, start=10000.0, open_at=50):
    """Driftless tick-lattice random walk: each path bar moves one tick up or down from the last close (high/low =
    its ends), so every level on the tick grid that a bar reaches really traded (a walk with normal-size jumps would
    bias level fills by the overshoot inside a jump - a test artifact). Days = per_day bars; oidx = bar open_at of
    each day (the "09:30" bar). Returns daily bars and the path dict."""
    rng = np.random.default_rng(seed)
    nb = n_days * per_day
    pc = start + np.cumsum(rng.choice(np.array([-tick, tick]), nb))
    po = np.r_[start, pc[:-1]]
    ph, pl = np.maximum(po, pc), np.minimum(po, pc)
    seg = np.arange(0, nb + 1, per_day)
    oidx = seg[:-1] + open_at
    d = pd.DataFrame({"date": pd.bdate_range("2000-01-03", periods=n_days),
                      "open": po[seg[:-1]], "high": ph.reshape(n_days, per_day).max(1),
                      "low": pl.reshape(n_days, per_day).min(1), "close": pc[seg[1:] - 1]})
    return d, {"po": po, "ph": ph, "pl": pl, "seg": seg, "oidx": oidx}
