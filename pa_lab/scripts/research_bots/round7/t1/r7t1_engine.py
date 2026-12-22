"""R7-T1 close-to-next-day order engine (results/research_bots/round7/t1/COMMON_RULES.md, "Orders and fills").

Works on ONE global 1-minute path (po, ph, pl, pc; gap[j] = bar j starts > 5 days after bar j-1). Each request is
one possible trade, decided outside:
  kind 0 = market entry at the CLOSE of bar a;  kind 1 = resting limit at L, live on bars a..b (traded through,
  or the bar open when it opens beyond L; touch variant with touch=True);
  sd   = protective stop distance from the fill (NaN = none), resting, touch / gap-open fill;
  tabs = absolute target level, toff = target offset from the fill (NaN = none), traded through (touch variant);
  x    = exit bar: market exit at the close of bar x (xo=False) or at the open of bar x (xo=True).
Rules: stop before target in the same bar; in a limit fill bar only the stop is checked; a gap > 5 days closes at
the last close before it (and cancels a pending limit); one position at a time (requests in start order; a market
entry may happen at the close where the last trade exited, a limit only from the next bar).
Ticks: buy limits / long stops round down, long targets round up (mirror for shorts).
"""
import numpy as np
import pandas as pd
from numba import njit

HOW = {1: "stop", 2: "target", 3: "time", 4: "gap"}
KIN = {0: "market", 1: "limit"}
KOUT = {0: "market", 1: "stop", 2: "limit"}
LAST_FILLED = np.zeros(0, bool)
FIELDS = ("sig", "side", "kind", "a", "b", "L", "sd", "tabs", "toff", "x", "xo")


@njit(cache=True)
def _dn(x, tick):
    return np.floor(x / tick + 1e-9) * tick


@njit(cache=True)
def _up(x, tick):
    return np.ceil(x / tick - 1e-9) * tick


@njit(cache=True)
def _away(x, side, tick):
    """Stop level rounded away from the trade (down for a long)."""
    return _dn(x, tick) if side > 0 else _up(x, tick)


@njit(cache=True)
def _toward(x, side, tick):
    """Target level rounded beyond (up for a long)."""
    return _up(x, tick) if side > 0 else _dn(x, tick)


@njit(cache=True)
def _sim(po, ph, pl, pc, gap, sig, side, kind, a, b, L, sd, tabs, toff, x, xo, touch, tick):
    nr = len(sig)
    o_sig = np.zeros(nr, np.int64); o_side = np.zeros(nr, np.int64); o_in = np.zeros(nr, np.int64)
    o_pin = np.zeros(nr); o_out = np.zeros(nr, np.int64); o_pout = np.zeros(nr); o_how = np.zeros(nr, np.int64)
    o_kin = np.zeros(nr, np.int64); o_kout = np.zeros(nr, np.int64); o_req = np.zeros(nr, np.int64)
    filled = np.zeros(nr, np.bool_)
    m = 0
    last = -1          # bar of the last exit
    for r in range(nr):
        s = side[r]
        if x[r] <= a[r] and kind[r] == 0:
            continue
        if kind[r] == 0:
            if a[r] < last:
                continue
        else:
            if a[r] <= last:
                continue
        # ---------------- entry
        j0 = -1; e = 0.0
        if kind[r] == 0:
            j0 = a[r]; e = pc[j0]
        else:
            Lr = _dn(L[r], tick) if s > 0 else _up(L[r], tick)
            for j in range(a[r], min(b[r], x[r]) + 1):
                if gap[j] and j > a[r]:
                    break
                if s > 0:
                    if po[j] < Lr or (touch and po[j] <= Lr):
                        j0 = j; e = po[j]; break
                    if pl[j] < Lr or (touch and pl[j] <= Lr):
                        j0 = j; e = Lr; break
                else:
                    if po[j] > Lr or (touch and po[j] >= Lr):
                        j0 = j; e = po[j]; break
                    if ph[j] > Lr or (touch and ph[j] >= Lr):
                        j0 = j; e = Lr; break
            if j0 < 0:
                continue
        filled[r] = True
        S = np.nan
        if sd[r] == sd[r]:
            S = _away(e - s * sd[r], s, tick)
        T = np.nan
        if tabs[r] == tabs[r]:
            T = _toward(tabs[r], s, tick)
        elif toff[r] == toff[r]:
            T = _toward(e + s * toff[r], s, tick)
        if T == T:
            if s > 0 and T <= e:
                T = e + tick
            if s < 0 and T >= e:
                T = e - tick
        how = 0; jx = -1; px = 0.0; kout = 0
        # stop inside a limit fill bar
        if kind[r] == 1 and S == S:
            if (s > 0 and pl[j0] <= S) or (s < 0 and ph[j0] >= S):
                how = 1; jx = j0; px = S; kout = 1
        if how == 0:
            jend = x[r] - 1 if xo[r] else x[r]
            for j in range(j0 + 1, jend + 1):
                if gap[j]:
                    how = 4; jx = j - 1; px = pc[j - 1]; kout = 0; break
                if s > 0:
                    if S == S and po[j] <= S:
                        how = 1; jx = j; px = po[j]; kout = 1; break
                    if T == T and (po[j] > T or (touch and po[j] >= T)):
                        how = 2; jx = j; px = po[j]; kout = 2; break
                    if S == S and pl[j] <= S:
                        how = 1; jx = j; px = S; kout = 1; break
                    if T == T and (ph[j] > T or (touch and ph[j] >= T)):
                        how = 2; jx = j; px = T; kout = 2; break
                else:
                    if S == S and po[j] >= S:
                        how = 1; jx = j; px = po[j]; kout = 1; break
                    if T == T and (po[j] < T or (touch and po[j] <= T)):
                        how = 2; jx = j; px = po[j]; kout = 2; break
                    if S == S and ph[j] >= S:
                        how = 1; jx = j; px = S; kout = 1; break
                    if T == T and (pl[j] < T or (touch and pl[j] <= T)):
                        how = 2; jx = j; px = T; kout = 2; break
            if how == 0:
                if xo[r]:
                    xx = x[r]
                    if xx > j0 and gap[xx]:
                        how = 4; jx = xx - 1; px = pc[xx - 1]
                    elif xx > j0:
                        how = 3; jx = xx; px = po[xx]
                    else:
                        how = 3; jx = j0; px = pc[j0]
                else:
                    how = 3; jx = max(x[r], j0); px = pc[jx]
                kout = 0
        o_sig[m] = sig[r]; o_side[m] = s; o_in[m] = j0; o_pin[m] = e; o_out[m] = jx; o_pout[m] = px
        o_how[m] = how; o_kin[m] = kind[r]; o_kout[m] = kout; o_req[m] = r
        m += 1
        last = jx
    return (o_sig[:m], o_side[:m], o_in[:m], o_pin[:m], o_out[:m], o_pout[:m], o_how[:m], o_kin[:m], o_kout[:m],
            o_req[:m], filled)


def requests(rows):
    """List of dicts (FIELDS) -> dict of arrays (sorted by start bar, stable)."""
    if isinstance(rows, dict):
        R = rows
    else:
        R = {f: np.array([r[f] for r in rows]) for f in FIELDS} if len(rows) else {f: np.zeros(0) for f in FIELDS}
    return {"sig": np.asarray(R["sig"], np.int64), "side": np.asarray(R["side"], np.int64),
            "kind": np.asarray(R["kind"], np.int64), "a": np.asarray(R["a"], np.int64),
            "b": np.asarray(R["b"], np.int64), "L": np.asarray(R["L"], float), "sd": np.asarray(R["sd"], float),
            "tabs": np.asarray(R["tabs"], float), "toff": np.asarray(R["toff"], float),
            "x": np.asarray(R["x"], np.int64), "xo": np.asarray(R["xo"], np.bool_)}


def sim_raw(P, R, touch=False, tick=0.25):
    return _sim(P["po"], P["ph"], P["pl"], P["pc"], P["gap"], R["sig"], R["side"], R["kind"], R["a"], R["b"], R["L"],
                R["sd"], R["tabs"], R["toff"], R["x"], R["xo"], bool(touch), float(tick))


def simulate(P, R, touch=False, tick=0.25):
    """Trades DataFrame: sig, side, i_in, px_in, i_out, px_out, how, kin, kout, req, pts (side x points)."""
    global LAST_FILLED
    r = sim_raw(P, R, touch, tick)
    LAST_FILLED = r[10]
    return pd.DataFrame({"sig": r[0], "side": r[1], "i_in": r[2], "px_in": r[3], "i_out": r[4], "px_out": r[5],
                         "how": [HOW[v] for v in r[6]], "kin": [KIN[v] for v in r[7]],
                         "kout": [KOUT[v] for v in r[8]], "req": r[9], "pts": r[1] * (r[5] - r[3])})


def n_slip_sides(tr):
    """Market or stop order sides per trade (they get the 'bad fills' extra ticks)."""
    return (np.asarray(tr["kin"]) == "market").astype(float) + np.isin(np.asarray(tr["kout"]), ["market", "stop"])


def net_points(tr, pts_cost, pct=0.0, bad_ticks=0, tick=0.25):
    """Net points per trade: gross - fixed round-trip points - pct of entry price - bad-fill ticks on market/stop sides."""
    g = np.asarray(tr["pts"], float) - pts_cost - pct * np.asarray(tr["px_in"], float)
    if bad_ticks:
        g = g - bad_ticks * tick * n_slip_sides(tr)
    return g
