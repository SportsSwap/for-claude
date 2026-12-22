"""R7-T4 swing simulator (results/research_bots/round7/t4/COMMON_RULES.md).

Days are positions in the daily series. Segment i of the price path = the bars after day i-1's close up to and
including day i's close bar (1-minute bars day and night in stage 2; 3 straight pieces per day in the gate).

Per-day inputs (the value on the SETUP day is what a trade uses): setup 0 none / 1 long / -1 short / 2 both sides
(stop entries only, one-cancels-other); etype 0 = enter at that close, 1 = stop entry at el (buy) / es (sell), live
for the next `valid` segments; sl/ss protective stops (absolute, NaN = none); tl/ts resting targets; xl/xs "wrong
side" close exits (long out at a close below xl, short at a close above xs); ul/us "profit side" close exits (long
out at a close above ul, short below us); exl/exs per-day close exits for longs/shorts; force = out at that close
(and no new trade there, pending orders cancelled); units = contracts. H = time cap (closes after the fill day).
"""
import numpy as np
import pandas as pd
from numba import njit

HOW = {1: "stop", 2: "target", 3: "time", 4: "exit", 5: "force"}


@njit(cache=True)
def _rdn(x, tick):
    return np.floor(x / tick + 1e-9) * tick if tick > 0 else x


@njit(cache=True)
def _rup(x, tick):
    return np.ceil(x / tick - 1e-9) * tick if tick > 0 else x


@njit(cache=True)
def _sim(c, setup, etype, el, es, valid, sl, ss, tl, ts, xl, xs, ul, us, exl, exs, force, units, H, touch,
         fillbar_check, po, ph, pl, seg, tick):
    n = len(c)
    cap = n + 1
    r_sig = np.zeros(cap, np.int64); r_in = np.zeros(cap, np.int64); r_out = np.zeros(cap, np.int64)
    r_side = np.zeros(cap, np.int64); r_un = np.zeros(cap); r_pin = np.zeros(cap); r_pout = np.zeros(cap)
    r_how = np.zeros(cap, np.int64); r_et = np.zeros(cap, np.int64)
    m = 0
    state = 0  # 0 flat, 1 order pending, 2 in position
    i_sig = 0; fill_day = 0; fill_bar = -1; close_entry = False; side = 0; e0 = 0.0; S = np.nan; T = np.nan
    L = np.nan; Ls = np.nan; left = 0; un = 1.0
    for i in range(n):
        stopped = False
        if state != 0:
            for j in range(seg[i], seg[i + 1]):
                if state == 1:
                    f = np.nan; sd = 0
                    if L == L:
                        if po[j] >= L:
                            f = po[j]; sd = 1
                        elif ph[j] >= L:
                            f = L; sd = 1
                    if sd == 0 and Ls == Ls:
                        if po[j] <= Ls:
                            f = po[j]; sd = -1
                        elif pl[j] <= Ls:
                            f = Ls; sd = -1
                    if sd != 0:
                        state = 2; side = sd; e0 = f; fill_day = i; fill_bar = j; close_entry = False
                        if sd == 1:
                            S = _rdn(sl[i_sig], tick) if sl[i_sig] == sl[i_sig] else np.nan
                            T = _rup(tl[i_sig], tick) if tl[i_sig] == tl[i_sig] else np.nan
                        else:
                            S = _rup(ss[i_sig], tick) if ss[i_sig] == ss[i_sig] else np.nan
                            T = _rdn(ts[i_sig], tick) if ts[i_sig] == ts[i_sig] else np.nan
                        if fillbar_check and S == S and ((side == 1 and pl[j] <= S) or (side == -1 and ph[j] >= S)):
                            r_sig[m] = i_sig; r_in[m] = fill_day; r_out[m] = i; r_side[m] = side; r_un[m] = un
                            r_pin[m] = e0; r_pout[m] = S; r_how[m] = 1; r_et[m] = 1
                            m += 1; state = 0; stopped = True
                            break
                    continue
                if j <= fill_bar:
                    continue
                hit = 0; xf = 0.0
                if side == 1:
                    if S == S and po[j] <= S:
                        hit = 1; xf = po[j]
                    elif T == T and (po[j] > T or (touch and po[j] >= T)):
                        hit = 2; xf = po[j]
                    elif S == S and pl[j] <= S:
                        hit = 1; xf = S
                    elif T == T and (ph[j] > T or (touch and ph[j] >= T)):
                        hit = 2; xf = T
                else:
                    if S == S and po[j] >= S:
                        hit = 1; xf = po[j]
                    elif T == T and (po[j] < T or (touch and po[j] <= T)):
                        hit = 2; xf = po[j]
                    elif S == S and ph[j] >= S:
                        hit = 1; xf = S
                    elif T == T and (pl[j] < T or (touch and pl[j] <= T)):
                        hit = 2; xf = T
                if hit > 0:
                    r_sig[m] = i_sig; r_in[m] = fill_day; r_out[m] = i; r_side[m] = side; r_un[m] = un
                    r_pin[m] = e0; r_pout[m] = xf; r_how[m] = hit; r_et[m] = 0 if close_entry else 1
                    m += 1; state = 0; stopped = True
                    break
            if state == 1:
                left -= 1
                if left <= 0 or force[i]:
                    state = 0
            elif state == 2:
                can = (i > fill_day) or (not close_entry)
                xh = 0
                if force[i]:
                    xh = 5
                elif can:
                    if side == 1:
                        if exl[i] or (ul[i_sig] == ul[i_sig] and c[i] > ul[i_sig]) or (xl[i_sig] == xl[i_sig] and c[i] < xl[i_sig]):
                            xh = 4
                    else:
                        if exs[i] or (us[i_sig] == us[i_sig] and c[i] < us[i_sig]) or (xs[i_sig] == xs[i_sig] and c[i] > xs[i_sig]):
                            xh = 4
                if xh == 0 and i - fill_day >= H:
                    xh = 3
                if xh > 0:
                    r_sig[m] = i_sig; r_in[m] = fill_day; r_out[m] = i; r_side[m] = side; r_un[m] = un
                    r_pin[m] = e0; r_pout[m] = c[i]; r_how[m] = xh; r_et[m] = 0 if close_entry else 1
                    m += 1; state = 0
        if state == 0 and (not stopped) and setup[i] != 0 and (not force[i]) and i < n - 1:
            i_sig = i; un = units[i]
            if etype[i] == 0:
                side = setup[i]; state = 2; e0 = c[i]; fill_day = i; fill_bar = seg[i + 1] - 1; close_entry = True
                if side == 1:
                    S = _rdn(sl[i], tick) if sl[i] == sl[i] else np.nan
                    T = _rup(tl[i], tick) if tl[i] == tl[i] else np.nan
                else:
                    S = _rup(ss[i], tick) if ss[i] == ss[i] else np.nan
                    T = _rdn(ts[i], tick) if ts[i] == ts[i] else np.nan
            else:
                L = _rup(el[i], tick) if (setup[i] == 1 or setup[i] == 2) and el[i] == el[i] else np.nan
                Ls = _rdn(es[i], tick) if (setup[i] == -1 or setup[i] == 2) and es[i] == es[i] else np.nan
                if L == L or Ls == Ls:
                    state = 1; left = valid[i]
    return r_sig[:m], r_in[:m], r_out[:m], r_side[:m], r_un[:m], r_pin[:m], r_pout[:m], r_how[:m], r_et[:m]


def _f(x, n):
    return np.full(n, np.nan) if x is None else np.asarray(x, float)


def _b(x, n):
    return np.zeros(n, np.bool_) if x is None else np.asarray(x, np.bool_)


def simulate(c, path, setup, etype=None, el=None, es=None, valid=None, sl=None, ss=None, tl=None, ts=None, xl=None,
             xs=None, ul=None, us=None, exl=None, exs=None, force=None, units=None, H=10, touch=False,
             fillbar_check=True, tick=0.0):
    """Trades of one version (see the module doc)."""
    c = np.asarray(c, float); n = len(c)
    r = _sim(c, np.asarray(setup, np.int64), np.zeros(n, np.int64) if etype is None else np.asarray(etype, np.int64),
             _f(el, n), _f(es, n), np.ones(n, np.int64) if valid is None else np.asarray(valid, np.int64),
             _f(sl, n), _f(ss, n), _f(tl, n), _f(ts, n), _f(xl, n), _f(xs, n), _f(ul, n), _f(us, n),
             _b(exl, n), _b(exs, n), _b(force, n), np.ones(n) if units is None else np.asarray(units, float),
             int(H), bool(touch), bool(fillbar_check), np.asarray(path["po"], float), np.asarray(path["ph"], float),
             np.asarray(path["pl"], float), np.asarray(path["seg"], np.int64), float(tick))
    side = r[3]
    return pd.DataFrame({"i_sig": r[0], "i_in": r[1], "i_out": r[2], "side": side, "units": r[4], "px_in": r[5],
                         "px_out": r[6], "pts": side * (r[6] - r[5]) * r[4], "how": [HOW[x] for x in r[7]],
                         "etype": r[8], "nmkt": 1 + (r[7] != 2).astype(np.int64)})


def gate_path(o, h, l, c):
    """3 straight pieces per day: open -> extreme nearer the open -> the other extreme -> close."""
    o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c))
    lowfirst = (o - l) <= (h - o)
    x1 = np.where(lowfirst, l, h); x2 = np.where(lowfirst, h, l)
    po = np.stack([o, x1, x2], 1).ravel()
    pe = np.stack([x1, x2, c], 1).ravel()
    n = len(c)
    return {"po": po, "ph": np.maximum(po, pe), "pl": np.minimum(po, pe), "seg": np.arange(0, 3 * n + 1, 3),
            "oidx": np.arange(0, 3 * n, 3)}


def random_walk_path(n_days, seed=0, per_day=400, tick=0.25, start=10000.0):
    """Driftless tick-lattice random walk (each bar moves one tick from the last close; high/low = its ends), so a
    level a bar reaches really traded. Returns daily bars and the path dict."""
    rng = np.random.default_rng(seed)
    nb = n_days * per_day
    pc = start + np.cumsum(rng.choice(np.array([-tick, tick]), nb))
    po = np.r_[start, pc[:-1]]
    ph, pl = np.maximum(po, pc), np.minimum(po, pc)
    seg = np.arange(0, nb + 1, per_day)
    d = pd.DataFrame({"date": pd.bdate_range("2000-01-03", periods=n_days), "open": po[seg[:-1]],
                      "high": ph.reshape(n_days, per_day).max(1), "low": pl.reshape(n_days, per_day).min(1),
                      "close": pc[seg[1:] - 1]})
    return d, {"po": po, "ph": ph, "pl": pl, "seg": seg, "oidx": seg[:-1]}
