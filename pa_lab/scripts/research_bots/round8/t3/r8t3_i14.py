"""Idea 14 - ASX day-session noise area (D7, 16 versions) + early-bird baseline (G5, 6 versions)
(results/research_bots/round8/t3/i14_asx_noise_area/DECLARATION.md). Vectorised over days: the rules only use
prices at clock times (anchor 10:10, checks 10:30 .. 15:30 every 30 minutes, the exit time)."""
from __future__ import annotations

import itertools as it

import numpy as np
import pandas as pd

import r8t3_data as D
import r8t3_stats as S

AXES = {"D7": ["m", "N", "T", "side"], "G5": ["E", "X"]}
CHECKS = [f"{h:02d}:{mi:02d}" for h in range(10, 16) for mi in (0, 30) if (h, mi) >= (10, 30) and (h, mi) <= (15, 30)]
TS = ["16:05", "16:25"]


class Px:
    """Clock prices from a grid (real or slot-shuffled): close arrays only."""

    def __init__(self, C, prevC, valid_by_T, dates):
        self.C, self.prevC, self.valid, self.dates = C, prevC, valid_by_T, dates

    def P(self, s):
        return self.C[:, D.slot(s) - 1]


def make_px(g: D.AsxGrid, C=None):
    C = g.C if C is None else C
    dC = C[:, D.NS - 1]
    prev = np.r_[np.nan, dC[:-1]]
    prev[g.hole_before] = np.nan
    base = np.isfinite(g.P("10:10")) & np.isfinite(g.prevC)
    valid = {T: base & (g.full("10:10", T) >= 0.8) for T in TS + ["16:30"]}
    return Px(C, prev, valid, g.dates)


def noise_trades(px: Px, m, N, T, side_mode):
    O = px.P("10:10")
    P = np.stack([px.P(c) for c in CHECKS], 1)                 # days x 11
    PT = px.P(T)
    val = px.valid[T]
    dev = np.abs(P / O[:, None] - 1)
    dev[~val] = np.nan
    # mean over the prior N valid days, per check
    nd = len(O)
    vidx = np.flatnonzero(val)
    mv = np.full((nd, len(CHECKS)), np.nan)
    dv = dev[vidx]
    cs = np.vstack([np.zeros((1, len(CHECKS))), np.cumsum(dv, 0)])
    k = np.arange(len(vidx))
    okk = k >= N
    mv[vidx[okk]] = (cs[k[okk]] - cs[k[okk] - N]) / N
    U = O[:, None] * (1 + m * mv); L = O[:, None] * (1 - m * mv)
    use = val & np.all(np.isfinite(mv), 1) & np.isfinite(PT)
    gs = np.sign(O - px.prevC)
    days, sides, eps, xps, ek, xk = [], [], [], [], [], []
    pos = np.zeros(nd, int); ep = np.zeros(nd); ei = np.zeros(nd, int)

    def close(mask, price, j):
        for d in np.flatnonzero(mask):
            days.append(d); sides.append(pos[d]); eps.append(ep[d]); xps.append(price[d]); ek.append(ei[d]); xk.append(j)

    for j in range(len(CHECKS)):
        p = P[:, j]
        up, dn = use & (p > U[:, j]), use & (p < L[:, j])
        # exits: long back inside (<= U), short back inside (>= L)
        ex_l = (pos == 1) & ~up
        ex_s = (pos == -1) & ~dn
        close(ex_l | ex_s, p, j)
        pos[ex_l | ex_s] = 0
        # entries (also the reversal after an exit at the same check)
        want = np.where(up, 1, np.where(dn, -1, 0))
        if side_mode == 1:
            want = np.where(want == gs, want, 0)
        new = (pos == 0) & (want != 0)
        pos[new] = want[new]; ep[new] = p[new]; ei[new] = j
    close(pos != 0, PT, len(CHECKS))
    days = np.asarray(days, np.int64)
    hold = (np.asarray(xk) - np.asarray(ek)) * 30.0 + np.where(np.asarray(xk) == len(CHECKS),
                                                              D.hm(T) - D.hm("15:30"), 0)
    t = S.make_trades(days, days, sides, eps, xps, hold=hold)
    t["entry_check"] = np.asarray(ek)[np.isfinite(np.asarray(eps, float)) & np.isfinite(np.asarray(xps, float))] \
        if len(ek) else np.array([], int)
    return t


def early_trades(px: Px, E, X):
    e = ["10:10", "10:30"][E]; x = ["15:30", "16:05", "16:30"][X]
    val = px.valid["16:30"]
    a, b = px.P(e), px.P(x)
    d = np.flatnonzero(val & np.isfinite(a) & np.isfinite(b))
    return S.make_trades(d, d, np.ones(len(d)), a[d], b[d], hold=np.full(len(d), D.hm(x) - D.hm(e)))


def versions():
    V = []
    for im, iN, iT, isd in it.product(range(2), range(2), range(2), range(2)):
        V.append(dict(family="D7", m=im, N=iN, T=iT, side=isd, pickable=True,
                      name=f"D7 m{[1.0, 1.5][im]}|N{[14, 20][iN]}|T{TS[iT]}|{['both', 'with gap'][isd]}"))
    for ie, ix in it.product(range(2), range(3)):
        V.append(dict(family="G5", E=ie, X=ix, pickable=True,
                      name=f"G5 buy {['10:10', '10:30'][ie]} sell {['15:30', '16:05', '16:30'][ix]}"))
    return V


def run_version(v, px):
    if v["family"] == "D7":
        return noise_trades(px, [1.0, 1.5][v["m"]], [14, 20][v["N"]], TS[v["T"]], v["side"])
    return early_trades(px, v["E"], v["X"])


def run_all(g, px=None):
    px = make_px(g) if px is None else px
    V = versions()
    rows, trades = [], {}
    for i, v in enumerate(V):
        t = run_version(v, px)
        trades[i] = t
        r = {**v, "vid": i, **S.period_row(t, g.dates, "ap")}
        for c in ("mini", "bp20", "2x", "bad"):
            pr = S.period_row(t, g.dates, c)
            r.update({f"{c}_sh_{p}": pr[f"sh_{p}"] for p in ("p1", "p2", "p3", "all")})
        rows.append(r)
    return pd.DataFrame(rows), trades


def shuffled_C(g: D.AsxGrid, rng):
    """lab_checks.slot_shuffle on the forward-filled grid (slot = minute of the session); pre-session slots are
    filled flat with the day's first price so the log moves exist (those days stay invalid for the rules)."""
    import lab_checks as lc
    C = g.C.copy(); O = g.O.copy(); H = g.H.copy(); L = g.L.copy()
    first = np.argmax(g.real, 1)
    for arr, src in ((C, g.O), (O, g.O), (H, g.O), (L, g.O)):
        fill = src[np.arange(len(g)), first]
        m = np.isnan(arr)
        arr[m] = np.broadcast_to(fill[:, None], arr.shape)[m]
    nd = len(g)
    day = np.repeat(np.arange(nd), D.NS); k = np.tile(np.arange(D.NS), nd)
    o2, h2, l2, c2 = lc.slot_shuffle(O.ravel(), H.ravel(), L.ravel(), C.ravel(), day, k, 1, rng)
    return c2.reshape(nd, D.NS)


def slot_null(g, n=200, seed=14, cost="ap"):
    import lab_checks as lc
    V = versions()
    px = make_px(g)
    real = np.array([S.period_row(run_version(v, px), g.dates, cost)["sh_all"] for v in V])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(V)))
    for b in range(n):
        pxs = make_px(g, shuffled_C(g, rng))
        pxs.valid = px.valid
        for j, v in enumerate(V):
            sims[b, j] = S.period_row(run_version(v, pxs), g.dates, cost)["sh_all"]
    single, fam = lc.familywise_p(real, sims)
    return pd.DataFrame({"vid": range(len(V)), "name": [v["name"] for v in V], "real_sh_all": real,
                         "p_single": single, "p_family": fam})


def rw_runs(g, es):
    px = make_px(g)
    return [(v["name"], run_version(v, px)) for v in versions()]
