"""R8-T1 core: paths to the round-7 R7-T1 engine/data modules, the OCO entry engine (idea 2), the daily-close swing
exit helpers (ideas 3-5 and the Yahoo gates), robust picks, period stats and TRIALS logging.
Rules: results/research_bots/round8/t1/COMMON_RULES.md."""
import csv
import datetime as dt
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
R7 = LAB / "scripts" / "research_bots" / "round7" / "t1"
for p in (HERE, R7, LAB / "scripts" / "research_bots" / "round8", LAB / "scripts", LAB):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round8" / "t1"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r8t1")
BOT = "R8-T1"
NAN = np.nan
PERIODS = rd.PERIODS
# market costs (COMMON_RULES): round trip points, $ per point, tick
COST = {"NQ": (1.12, 2.0, 0.25, "MNQ"), "ES": (0.75, 5.0, 0.25, "MES"), "GOLD": (0.324, 10.0, 0.10, "MGC"),
        "ASX": (2.24, 25.0, 1.0, "SPI AP (A$)"), "ASXmini": (3.2, 5.0, 1.0, "mini SPI (A$)")}
AUD_USD = 0.70

LEG = {1: "limit", 2: "stop"}
HOWS = {1: "stop", 2: "target", 3: "time", 4: "gap"}


# ------------------------------------------------------------------ OCO engine (idea 2)
@njit(cache=True)
def _oco(po, ph, pl, pc, gap, a, b, L, U, x, tL, tU, sU, touch, tick):
    nr = len(a)
    o_leg = np.zeros(nr, np.int64); o_in = np.zeros(nr, np.int64); o_pin = np.zeros(nr)
    o_out = np.zeros(nr, np.int64); o_pout = np.zeros(nr); o_how = np.zeros(nr, np.int64)
    o_req = np.zeros(nr, np.int64); o_amb = np.zeros(nr, np.bool_)
    m = 0
    last = -1
    for r in range(nr):
        if a[r] <= last or x[r] <= a[r]:
            continue
        Lr = np.floor(L[r] / tick + 1e-9) * tick
        Ur = np.ceil(U[r] / tick - 1e-9) * tick
        j0 = -1; e = 0.0; leg = 0; amb = False
        for j in range(a[r], min(b[r], x[r]) + 1):
            if gap[j] and j > a[r]:
                break
            if po[j] >= Ur:
                j0 = j; e = po[j]; leg = 2; break
            if po[j] < Lr or (touch and po[j] <= Lr):
                j0 = j; e = po[j]; leg = 1; break
            hitL = pl[j] < Lr or (touch and pl[j] <= Lr)
            hitU = ph[j] >= Ur
            if hitU:
                j0 = j; e = Ur; leg = 2; amb = hitL; break
            if hitL:
                j0 = j; e = Lr; leg = 1; break
        if j0 < 0:
            continue
        T = np.nan; S = np.nan
        if leg == 1:
            if tL[r] == tL[r]:
                T = np.ceil(tL[r] / tick - 1e-9) * tick
        else:
            if tU[r] == tU[r]:
                T = np.ceil((e + tU[r]) / tick - 1e-9) * tick
            if sU[r] == sU[r]:
                S = np.floor(sU[r] / tick + 1e-9) * tick
        if T == T and T <= e:
            T = e + tick
        how = 0; jx = -1; px = 0.0
        if S == S and pl[j0] <= S:                    # stop leg: its stop checked in the fill bar (conservative)
            how = 1; jx = j0; px = S
        if how == 0:
            for j in range(j0 + 1, x[r] + 1):
                if gap[j]:
                    how = 4; jx = j - 1; px = pc[j - 1]; break
                if S == S and po[j] <= S:
                    how = 1; jx = j; px = po[j]; break
                if T == T and (po[j] > T or (touch and po[j] >= T)):
                    how = 2; jx = j; px = po[j]; break
                if S == S and pl[j] <= S:
                    how = 1; jx = j; px = S; break
                if T == T and (ph[j] > T or (touch and ph[j] >= T)):
                    how = 2; jx = j; px = T; break
            if how == 0:
                how = 3; jx = x[r]; px = pc[jx]
        o_leg[m] = leg; o_in[m] = j0; o_pin[m] = e; o_out[m] = jx; o_pout[m] = px; o_how[m] = how; o_req[m] = r
        o_amb[m] = amb
        m += 1
        last = jx
    return o_leg[:m], o_in[:m], o_pin[:m], o_out[:m], o_pout[:m], o_how[:m], o_req[:m], o_amb[:m]


def oco_raw(P, R, touch=False, tick=0.25):
    f = lambda k, t=float: np.asarray(R[k], t)  # noqa: E731
    return _oco(P["po"], P["ph"], P["pl"], P["pc"], P["gap"], f("a", np.int64), f("b", np.int64), f("L"), f("U"),
                f("x", np.int64), f("tL"), f("tU"), f("sU"), bool(touch), float(tick))


def oco_simulate(P, R, touch=False, tick=0.25):
    """Trades DataFrame: sig, leg (limit/stop), i_in, px_in, i_out, px_out, how, ambiguous, kin, kout, pts."""
    r = oco_raw(P, R, touch, tick)
    sig = np.asarray(R["sig"], np.int64)[r[6]]
    how = [HOWS[v] for v in r[5]]
    oco_simulate.last_ambiguous = int(r[7].sum())
    t = pd.DataFrame({"sig": sig, "side": 1, "leg": [LEG[v] for v in r[0]], "i_in": r[1], "px_in": r[2],
                      "i_out": r[3], "px_out": r[4], "how": how, "ambiguous": r[7], "req": r[6]})
    t["kin"] = np.where(t.leg == "stop", "stop", "limit")
    t["kout"] = np.where(t.how == "target", "limit", np.where(t.how == "stop", "stop", "market"))
    t["pts"] = t.px_out - t.px_in
    return t


oco_simulate.last_ambiguous = 0


def oco_slip_sides(t):
    """Market or stop order sides per trade ('bad fills' extra ticks): stop entries, time/gap/stop exits."""
    return (np.asarray(t["kin"]) == "stop").astype(float) + np.isin(np.asarray(t["kout"]), ["market", "stop"])


def net_pts(t, pts_cost, pct=0.0, bad_ticks=0, tick=0.25, slip=None):
    size = np.asarray(t["size"], float) if "size" in t else np.ones(len(t))
    g = np.asarray(t["pts"], float) * size - size * (pts_cost + pct * np.asarray(t["px_in"], float))
    if bad_ticks:
        s = slip(t) if slip is not None else en.n_slip_sides(t)
        g = g - size * bad_ticks * tick * s
    return g


# ------------------------------------------------------------------ swing helpers
def swing_exit(ok, t, cap):
    """First u in t+1..t+cap with ok[u] (exit at that close), else t+cap (or the last index)."""
    n = len(ok)
    end = min(t + cap, n - 1)
    for u in range(t + 1, end + 1):
        if ok[u]:
            return u
    return end


def daily_swing(o, h, l, c, sig, ok, cap, stop, brk=None):
    """Daily-bar swing sim (gates): buy at the close of a signal day when flat; resting stop (distance stop[t], NaN =
    none) checked first each later day (open through it = the open); exit at the first close with ok, or the cap.
    brk[u] = the next bar is > 5 days later -> exit at that close. Returns [(t_in, t_out, px_in, px_out, how)]."""
    n = len(c)
    out = []
    t = 0
    free = 0
    while t < n:
        if t < free or not sig[t] or t >= n - 1 or (brk is not None and brk[t]):
            t += 1
            continue
        e = c[t]
        S = e - stop[t] if np.isfinite(stop[t]) else NAN
        end = min(t + cap, n - 1)
        res = None
        for u in range(t + 1, end + 1):
            if np.isfinite(S) and o[u] <= S:
                res = (u, o[u], "stop"); break
            if np.isfinite(S) and l[u] <= S:
                res = (u, S, "stop"); break
            if ok[u]:
                res = (u, c[u], "rule"); break
            if brk is not None and brk[u]:
                res = (u, c[u], "gap"); break
        if res is None:
            res = (end, c[end], "cap")
        out.append((t, int(res[0]), float(e), float(res[1]), res[2]))
        free = res[0]
        t = res[0]
    return out


# ------------------------------------------------------------------ picks and stats
def robust(vals, nbrs):
    """nbrs[j] = list of neighbour indices; own value averaged with neighbours'."""
    vals = np.asarray(vals, float)
    return np.array([np.nanmean([vals[j]] + [vals[q] for q in nbrs[j]]) for j in range(len(vals))])


def pick(vals, nbrs, ntr, min_tr=30):
    rob = robust(vals, nbrs)
    ok = np.asarray(ntr) >= min_tr
    if not ok.any():
        return None, NAN, rob
    j = int(np.nanargmax(np.where(ok & np.isfinite(rob), rob, -np.inf)))
    return j, float(rob[j]), rob


def period_sharpes(dates, daily, extra=("all",)):
    d = pd.DatetimeIndex(dates)
    out = {}
    for nm, a, b in PERIODS + [("all", "2012-12-01", "2026-01-01")]:
        m = (d >= a) & (d < b)
        out[nm] = lc.sharpe(np.asarray(daily)[m])
    return out


def period_of(dates):
    d = pd.DatetimeIndex(dates)
    p = np.full(len(d), "", object)
    for nm, a, b in PERIODS:
        p[(d >= a) & (d < b)] = nm
    return p


def log_trials(rows):
    """rows: [(idea, version, window)] appended in ONE write."""
    buf = io.StringIO(); w = csv.writer(buf); today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


md = rd.md
