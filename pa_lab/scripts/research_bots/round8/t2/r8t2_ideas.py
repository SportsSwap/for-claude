"""Round 8 tester t2: version grids and order specs for ideas 6-11 (gold sessions). Rules: each DECLARATION.md.

Every builder takes a grid G (real, shuffled or random-walk) and returns [(version, spec)], version = dict with
idea, family, name, gi (grid index tuple inside the family), pickable. Placebo hooks: `shift` (day-shift of the
signal), `cshift` (clock shift in minutes of entry and exit), `events` (idea 11 dates).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from numba import njit

import r8t2_data as D
import r8t2_engine as E

W = D.W
NAN = np.nan


# ------------------------------------------------------------------ helpers
def cov(G, i0, i1):
    """Share of real minutes in bars i0..i1, not counting the 17:00-17:59 break slots."""
    if "cumb" not in G:
        brk = np.tile(np.arange(W) >= 1380, G["nd"])
        G["cumb"] = np.r_[0, np.cumsum(brk)]
    i0 = np.clip(np.asarray(i0, np.int64), 0, len(G["C"]) - 1)
    i1 = np.clip(np.asarray(i1, np.int64), 0, len(G["C"]) - 1)
    c, cb = G["cum"], G["cumb"]
    real = c[i1 + 1] - c[i0]
    slots = (i1 - i0 + 1) - (cb[i1 + 1] - cb[i0])
    return np.where(slots > 0, real / np.maximum(slots, 1), 0.0)


def weekday(G):
    return pd.DatetimeIndex(G["days"].astype("datetime64[ns]")).day_of_week.to_numpy()


def gapdays(G):
    """Calendar days from the previous grid day (nan for the first)."""
    d = G["days"].astype("datetime64[D]").astype(np.int64)
    return np.r_[np.nan, np.diff(d).astype(float)]


def window_hilo(G, i0, i1):
    """High / low over bars i0..i1 (same length for every row)."""
    n = int(np.max(i1 - i0)) + 1
    rows = i0[:, None] + np.arange(n)[None, :]
    rows = np.minimum(rows, i1[:, None])
    return G["H"][rows].max(axis=1), G["L"][rows].min(axis=1)


def _ver(idea, fam, name, gi, pickable=True, **p):
    return {"idea": idea, "family": fam, "name": name, "gi": tuple(gi), "pickable": pickable, **p}


def _shift(a, k):
    if k == 0:
        return a
    out = np.full_like(a, np.nan, dtype=float)
    if k > 0:
        out[k:] = a[:-k]
    else:
        out[:k] = a[-k:]
    return out


# ------------------------------------------------------------------ idea 6: night hold
I6_E = [("E0", "13:29"), ("E1", "18:00"), ("E2", "18:05")]
I6_X = [("02:00", "01:59"), ("03:00", "02:59"), ("05:30", "05:29"), ("08:00", "07:59"), ("08:20", "08:19")]


def i6_comex_signal(G):
    cx = D.comex(G)
    r = (cx["S"] - cx["O"]) / cx["O"]
    ok = (cx["cov"] >= 0.8) & cx["real_open"]
    r = np.where(ok, r, np.nan)
    s = pd.Series(r)
    sig = s.rolling(20, min_periods=20).std().shift(1)
    # the 20 previous COMEX days with a valid session
    rv = s.dropna()
    sig_v = rv.rolling(20, min_periods=20).std().shift(1)
    sig = pd.Series(np.nan, index=s.index)
    sig[rv.index] = sig_v.to_numpy()
    z = r / sig.to_numpy()
    ibs = (cx["S"] - cx["L"]) / np.where(cx["H"] > cx["L"], cx["H"] - cx["L"], np.nan)
    return z, ibs, cx


def i6_versions(G, cshift=0, shift=0, families=("B", "C", "Cm", "R")):
    nd = G["nd"]
    wd = weekday(G)
    gd = gapdays(G)
    atr = G["atr_prev"]
    out = []
    dd = np.arange(nd)
    if "B" in families or "R" in families:
        for (ei_, en), (xi_, xn) in itertools.product(enumerate(I6_E), enumerate(I6_X)):
            xb = D.clock_idx(G, xn[1]) + cshift                 # exit bar on the exit (label) day
            if en[0] == "E0":
                ib = np.r_[-1, D.clock_idx(G, "13:29")[:-1]] + cshift   # previous grid day's settle
                prev_ok = (gd == 1) & (wd >= 1)                # Mon-Thu settles -> Tue-Fri mornings
                all_ok = prev_ok | ((gd == 3) & (wd == 0))     # + Friday settle -> Monday morning
            else:
                ib = D.clock_idx(G, en[1]) + cshift
                prev_ok = wd >= 1                              # Mon-Thu evenings -> Tue-Fri labels
                all_ok = wd >= 0                               # + Sunday evening -> Monday label
            ie = D.real_at(G, ib, 60 if cshift else 5)
            good = (ie >= 0) & (cov(G, np.maximum(ie, 0), xb) >= 0.8) & (ie < xb)
            for ni, (nn, nok) in enumerate((("MonThu", prev_ok), ("all", all_ok))):
                for si, (sn, sm) in enumerate((("none", NAN), ("1.5ATR", 1.5))):
                    m = good & nok & (~np.isnan(atr) if not np.isnan(sm) else True)
                    k = np.flatnonzero(m)
                    sp = E.spec(len(k), kind=0, side=1, a=ie[k], b=ie[k], x=xb[k],
                                sdist=(sm * atr[ie[k] // W]) if not np.isnan(sm) else NAN)
                    v = _ver(6, "B", f"B|{en[0]}|X{xi_}={xn[0]}|{nn}|S={sn}", (ei_, xi_, ni, si), entry=en[0],
                             exit=xn[0], nights=nn, stop=sn)
                    if "B" in families:
                        out.append((v, sp))
                    if "R" in families and si == 0:
                        # reported-only: the same with a 1.0 ATR disaster stop
                        m2 = good & nok & ~np.isnan(atr)
                        k2 = np.flatnonzero(m2)
                        sp2 = E.spec(len(k2), kind=0, side=1, a=ie[k2], b=ie[k2], x=xb[k2], sdist=1.0 * atr[ie[k2] // W])
                        out.append((_ver(6, "R", f"R|{en[0]}|X{xi_}={xn[0]}|{nn}|S=1.0ATR", (ei_, xi_, ni, 0),
                                         pickable=False), sp2))
    if "C" in families or "Cm" in families:
        z, ibs, cx = i6_comex_signal(G)
        z = _shift(z, shift); ibs = _shift(ibs, shift)
        # trade on the evening after signal day s: label s+1 (next grid day; Friday -> Monday via Sunday evening)
        nxt_ok = np.r_[(gd[1:] == 1) | ((gd[1:] == 3) & (wd[1:] == 0)), False]
        s_idx = dd
        lab = np.minimum(dd + 1, nd - 1)
        e18 = D.clock_idx(G, "18:00")[lab]; e1805 = D.clock_idx(G, "18:05")[lab]
        e1805r = D.real_at(G, e1805)
        x3 = D.clock_idx(G, "02:59")[lab]; x8 = D.clock_idx(G, "07:59")[lab]
        lim_end = D.clock_idx(G, "02:54")[lab]
        atr_e = atr[lab]
        morn = cov(G, D.clock_idx(G, "02:00")[lab], D.clock_idx(G, "08:19")[lab]) >= 0.8
        base = nxt_ok & morn & (cx["cov"] >= 0.8) & ~np.isnan(atr_e) & (cov(G, e18, x8) >= 0.8)
        mid = (cx["H"] + cx["L"]) / 2
        ex = (("X1", x3, NAN), ("X2", x8, NAN), ("X3", x3, 1))
        stops = (("none", NAN), ("1ATR", 1.0))
        if "C" in families:
            for (zi, Z), (ii, ib_), (ci, cn), (xi_, (xn, xb, xt)), (si, (sn, sm)) in itertools.product(
                    enumerate((1.0, 1.5)), enumerate((False, True)), enumerate(("C1", "C2")), enumerate(ex),
                    enumerate(stops)):
                sigm = (z <= -Z) & ((ibs < 0.25) if ib_ else True)
                m = base & sigm & (e1805r >= 0 if cn == "C1" else True)
                k = s_idx[m]
                kw = dict(x=xb[k], sdist=(sm * atr_e[k]) if not np.isnan(sm) else NAN,
                          tabs_l=mid[k] if xt == 1 else NAN)
                if cn == "C1":
                    sp = E.spec(len(k), kind=0, side=1, a=e1805r[k], b=e1805r[k], **kw)
                else:
                    sp = E.spec(len(k), kind=2, a=e18[k], b=lim_end[k], lu=cx["S"][k] - 0.25 * atr_e[k], **kw)
                out.append((_ver(6, "C", f"C|Z{Z}|IBS{int(ib_)}|{cn}|{xn}|S={sn}", (zi, ii, ci, xi_, si),
                                 Z=Z, ibs=ib_, entry=cn, exit=xn, stop=sn), sp))
        if "Cm" in families:
            for (ci, cn), (xi_, (xn, xb, xt)), (si, (sn, sm)) in itertools.product(
                    enumerate(("C1", "C2")), enumerate(ex), enumerate(stops)):
                m = base & (z >= 1.0) & (e1805r >= 0 if cn == "C1" else True)
                k = s_idx[m]
                kw = dict(x=xb[k], sdist=(sm * atr_e[k]) if not np.isnan(sm) else NAN,
                          tabs_s=mid[k] if xt == 1 else NAN)
                if cn == "C1":
                    sp = E.spec(len(k), kind=0, side=-1, a=e1805r[k], b=e1805r[k], **kw)
                else:
                    sp = E.spec(len(k), kind=2, a=e18[k], b=lim_end[k], ls=cx["S"][k] + 0.25 * atr_e[k], **kw)
                out.append((_ver(6, "Cm", f"Cmirror|Z1.0|{cn}|{xn}|S={sn}", (ci, xi_, si), pickable=False), sp))
    return out


# ------------------------------------------------------------------ idea 7: short the Western session
def i7_versions(G, cshift=0, shift=0, families=("G", "M")):
    nd = G["nd"]
    atr = G["atr_prev"]
    S_prev = np.r_[np.nan, G["C"][D.clock_idx(G, "13:29")][:-1]]
    i_sp = np.r_[-1, D.clock_idx(G, "13:29")[:-1]]
    ent = {"E1": D.clock_idx(G, "08:20"), "E2": D.clock_idx(G, "03:00")}
    xs = {"X1": D.clock_idx(G, "13:29"), "X2": D.clock_idx(G, "16:59")}
    out = []
    for (ei_, en), (ri, r) in itertools.product(enumerate(("E1", "E2")), enumerate((0.0, 0.5, 1.0))):
        ib = ent[en] + cshift
        ie = D.real_at(G, ib, 60 if cshift else 5)
        R = (G["C"][np.maximum(ie - 1, 0)] - S_prev) / atr
        R = _shift(R, shift) if r > 0 else R
        okb = (ie >= 0) & ~np.isnan(S_prev) & ~np.isnan(atr) & (i_sp >= 0)
        for xi_, xn in enumerate(("X1", "X2", "X3")):
            xb = (xs["X1"] if xn != "X2" else xs["X2"]) + cshift
            good = okb & (cov(G, np.maximum(i_sp, 0) + cshift, xb) >= 0.8) & (ie < xb)
            for si, (sn, sm) in enumerate((("none", NAN), ("1ATR", 1.0))):
                if "G" in families:
                    m = good & ((R >= r) if r > 0 else True)
                    k = np.flatnonzero(m)
                    sp = E.spec(len(k), kind=0, side=-1, a=ie[k], b=ie[k], x=xb[k],
                                sdist=(sm * atr[k]) if not np.isnan(sm) else NAN,
                                tabs_s=S_prev[k] if xn == "X3" else NAN)
                    out.append((_ver(7, "G", f"r{r}|{en}|{xn}|S={sn}", (ri, ei_, xi_, si), r=r, entry=en, exit=xn,
                                     stop=sn), sp))
            if "M" in families and xn == "X1":
                m = good & ((R <= -r) if r > 0 else True)
                k = np.flatnonzero(m)
                sp = E.spec(len(k), kind=0, side=1, a=ie[k], b=ie[k], x=xb[k])
                out.append((_ver(7, "M", f"mirror_long|r{r}|{en}|X1", (ri, ei_), pickable=False, r=r), sp))
    return out


# ------------------------------------------------------------------ idea 8: London breakouts
def i8_versions(G, families=("S1", "S5")):
    nd = G["nd"]
    atr = G["atr_prev"]
    out = []
    L = lambda h: D.clock_idx(G, h, D.LDN)
    if "S1" in families:
        rng = {"A": (L("01:05"), L("04:05") - 1), "B": (L("01:00"), L("06:00") - 1)}
        exits = {"16:55": L("16:54"), "19:00": L("18:59")}
        for (ri, rn), (ei_, en), (si, sn), (ti, tn), (xi_, xn) in itertools.product(
                enumerate("AB"), enumerate(("touch", "close5")), enumerate(("stopA", "stopB")),
                enumerate(("none", "2.5R+BE")), enumerate(("16:55", "19:00"))):
            a0, a1 = rng[rn]
            xb = exits[xn]
            ok = (a0 >= 0) & (a1 > a0) & (xb > a1)
            a0s, a1s, xbs = np.where(ok, a0, 0), np.where(ok, a1, 1), np.where(ok, xb, 2)
            hi, lo = window_hilo(G, a0s, a1s)
            pr = G["C"][a1s]
            fr = (hi - lo) / pr
            good = ok & (cov(G, a0s, a1s) >= 0.8) & (cov(G, a1s + 1, xbs) >= 0.8) & (hi > lo)
            good &= (fr <= 0.01) if sn == "stopA" else ((fr >= 0.003) & (fr <= 0.016))
            k = np.flatnonzero(good)
            buf = 0.1 if rn == "B" else 0.0
            kw = dict(a=a1s[k] + 1, b=xbs[k] - 1, x=xbs[k], lu=hi[k] + buf, ls=lo[k] - buf, two=(rn == "A"))
            if sn == "stopA":
                kw.update(sdist=1e9, scap=0.01)
            else:
                kw.update(sabs_l=lo[k], sabs_s=hi[k], scap=0.006)
            if tn != "none":
                kw.update(tR=2.5, beR=1.5)
            if en == "close5":
                kw.update(step=5)
            sp = E.spec(len(k), kind=1 if en == "touch" else 3, **kw)
            out.append((_ver(8, "S1", f"S1|{rn}|{en}|{sn}|{tn}|{xn}", (ri, ei_, si, ti, xi_), range=rn, entry=en,
                             stop=sn, target=tn, exit=xn), sp))
    if "S5" in families:
        a0, a1 = L("08:00"), L("08:30") - 1
        exits = {"12:55": L("12:54"), "16:00": L("15:59")}
        for (si, sn), (ti, tn), (xi_, xn) in itertools.product(enumerate(("other", "0.5ATR")),
                                                               enumerate(("none", "2R")), enumerate(("12:55", "16:00"))):
            xb = exits[xn]
            ok = (a0 >= 0) & (xb > a1)
            a0s, a1s, xbs = np.where(ok, a0, 0), np.where(ok, a1, 1), np.where(ok, xb, 2)
            hi, lo = window_hilo(G, a0s, a1s)
            good = ok & (cov(G, a0s, a1s) >= 0.8) & (cov(G, a1s + 1, xbs) >= 0.8) & (hi > lo) & ~np.isnan(atr)
            good &= (hi - lo) <= 0.5 * atr
            k = np.flatnonzero(good)
            kw = dict(a=a1s[k] + 1, b=xbs[k] - 1, x=xbs[k], lu=hi[k], ls=lo[k])
            if sn == "other":
                kw.update(sabs_l=lo[k], sabs_s=hi[k])
            else:
                kw.update(sdist=0.5 * atr[k])
            if tn == "2R":
                kw.update(tR=2.0)
            sp = E.spec(len(k), kind=1, **kw)
            out.append((_ver(8, "S5", f"S5|{sn}|{tn}|{xn}", (si, ti, xi_), stop=sn, target=tn, exit=xn), sp))
    return out


# ------------------------------------------------------------------ idea 10: late-London 15-minute candle
def i10_versions(G):
    nd = G["nd"]
    gd = gapdays(G)
    out = []
    nxt1 = np.r_[gd[1:] == 1, False]
    mid_next = np.r_[D.clock_idx(G, "23:59")[1:], 0]
    x_mid = np.where(nxt1, mid_next, D.clock_idx(G, "16:59"))
    x16 = D.clock_idx(G, "15:59")
    for (ci, cn), (xi_, xn) in itertools.product(enumerate(("05:00", "05:45", "06:30")),
                                                 enumerate(("T1trail", "T2_16:00", "T3_2R"))):
        c0 = D.clock_idx(G, cn)
        c1 = c0 + 14
        hi, lo = window_hilo(G, c0, c1)
        xb = x_mid if xn == "T1trail" else x16
        good = (cov(G, c0, c1) >= 0.8) & (cov(G, c1 + 1, x16) >= 0.8) & (hi > lo)
        k = np.flatnonzero(good)
        kw = dict(a=c1[k] + 1, b=c1[k] + 180, x=xb[k], lu=hi[k], ls=lo[k], sabs_l=lo[k], sabs_s=hi[k])
        if xn == "T1trail":
            kw.update(beR=0.5, trR=1.0, trS=0.5)
        elif xn == "T3_2R":
            kw.update(tR=2.0)
        out.append((_ver(10, "K", f"K|{cn}|{xn}", (ci, xi_), candle=cn, exit=xn), E.spec(len(k), kind=1, **kw)))
    return out


# ------------------------------------------------------------------ idea 11: NFP / CPI follow
def event_days(G, kinds=("NFP", "CPI")):
    cal = pd.read_csv(D.LAB / "data" / "news" / "news_calendar.csv")
    cal = cal[cal.event.isin(kinds)]
    dates = pd.to_datetime(cal.date).values.astype("datetime64[D]")
    days = G["days"]
    pos = np.searchsorted(days, dates)
    ok = (pos < len(days)) & (days[np.minimum(pos, len(days) - 1)] == dates)
    ev = pd.DataFrame({"d": pos[ok], "event": cal.event.to_numpy()[ok]}).drop_duplicates("d").sort_values("d")
    return ev.d.to_numpy(), ev.event.to_numpy()


def fomc_days(G):
    a = pd.read_csv(D.LAB / "data" / "news" / "fomc_history.csv")
    col = [c for c in a.columns if "date" in c.lower()][0]
    cal = pd.read_csv(D.LAB / "data" / "news" / "news_calendar.csv")
    dates = np.r_[pd.to_datetime(a[col]).values.astype("datetime64[D]"),
                  pd.to_datetime(cal[cal.event == "FOMC"].date).values.astype("datetime64[D]")]
    pos = np.searchsorted(G["days"], dates)
    ok = (pos < G["nd"]) & (G["days"][np.minimum(pos, G["nd"] - 1)] == dates)
    return np.unique(pos[ok])


def i11_versions(G, events=None, families=("F", "M")):
    if events is None:
        events, _ = event_days(G)
    d = np.asarray(events, np.int64)
    p0i = D.clock_idx(G, "08:29")[d]
    out = []
    xs = {"X1": D.clock_idx(G, "11:29")[d], "X2": D.clock_idx(G, "13:29")[d]}
    w0 = D.clock_idx(G, "08:00")[d]
    for (ei_, Em), (ci, c) in itertools.product(enumerate((5, 15)), enumerate((0.0, 1.0))):
        ie = p0i + Em                                       # 08:34 / 08:44 bar close
        ok = G["valid"][p0i] & G["valid"][ie]
        mv = np.where(ok, G["C"][ie] / G["C"][p0i] - 1, np.nan)
        s = pd.Series(mv)
        sd_prev = s.dropna().rolling(12, min_periods=12).std().shift(1).reindex(s.index).to_numpy()
        gate = (np.abs(mv) >= c * sd_prev) if c > 0 else np.ones(len(d), bool)
        gate &= ok & (mv != 0) & ~np.isnan(mv)
        sgn = np.sign(np.nan_to_num(mv)).astype(np.int64)
        for xi_, xn in enumerate(("X1", "X2")):
            xb = xs[xn]
            good = gate & (cov(G, w0, xb) >= 0.8)
            k = np.flatnonzero(good)
            if "F" in families:
                for si, sn in enumerate(("none", "P0")):
                    kw = dict(kind=0, side=sgn[k], a=ie[k], b=ie[k], x=xb[k])
                    if sn == "P0":
                        kw.update(sabs_l=G["C"][p0i[k]], sabs_s=G["C"][p0i[k]])
                    out.append((_ver(11, "F", f"E{Em}|c{c}|{xn}|S={sn}", (ei_, ci, xi_, si), E=Em, c=c, exit=xn,
                                     stop=sn), E.spec(len(k), **kw)))
            if "M" in families:
                out.append((_ver(11, "M", f"fade|E{Em}|c{c}|{xn}", (ei_, ci, xi_), pickable=False),
                            E.spec(len(k), kind=0, side=-sgn[k], a=ie[k], b=ie[k], x=xb[k])))
    return out


# ------------------------------------------------------------------ idea 9: London-morning noise area
TAUS = np.arange(30, 481, 30)


@njit(cache=True)
def _noise(C, ia, P, U, Lo, tauT, ok, long_only, e1):
    """Noise-area checks every 30 minutes after the 08:00 London anchor; entries only at checks <= 270 minutes
    (12:30 London); fills at the check price; everything flat at tauT."""
    nd, K = P.shape
    cap = nd * 20
    ei = np.empty(cap, np.int64); xi = np.empty(cap, np.int64); sd = np.empty(cap, np.int64)
    ep = np.empty(cap); xp = np.empty(cap)
    m = 0
    for d in range(nd):
        if not ok[d]:
            continue
        pos = 0; e_i = 0; e_p = 0.0
        for k in range(K):
            tau = 30 * (k + 1)
            if tau >= tauT[d]:
                break
            p = P[d, k]
            j = ia[d] + tau
            entry_ok = tau <= 270
            close_it = False; open_side = 0
            if pos == 1:
                if entry_ok and p < Lo[d, k]:
                    close_it = True
                    open_side = 0 if long_only else -1
                elif e1 and p <= U[d, k]:
                    close_it = True
            elif pos == -1:
                if entry_ok and p > U[d, k]:
                    close_it = True; open_side = 1
                elif e1 and p >= Lo[d, k]:
                    close_it = True
            elif entry_ok:
                if p > U[d, k]:
                    open_side = 1
                elif p < Lo[d, k] and not long_only:
                    open_side = -1
            if close_it:
                ei[m] = e_i; ep[m] = e_p; xi[m] = j; xp[m] = p; sd[m] = pos
                m += 1
                pos = 0
            if open_side != 0:
                pos = open_side; e_i = j; e_p = p
        if pos != 0:
            j = ia[d] + tauT[d]
            ei[m] = e_i; ep[m] = e_p; xi[m] = j; xp[m] = C[j]; sd[m] = pos
            m += 1
    return sd[:m], ei[:m], ep[:m], xi[:m], xp[:m]


def i9_inputs(G):
    ia = D.clock_idx(G, "07:59", D.LDN)
    ok0 = ia >= 0
    ia = np.where(ok0, ia, 0)
    O = G["C"][ia]
    idx = ia[:, None] + TAUS[None, :]
    idx = np.minimum(idx, len(G["C"]) - 1)
    P = G["C"][idx]
    tT = {"13:00L": np.full(G["nd"], 300), "11:00NY": D.clock_idx(G, "10:59") - ia}
    okw = {k: ok0 & (cov(G, ia - 59, ia + v) >= 0.8) & (v > 270) & (v <= 480) for k, v in tT.items()}
    return {"ia": ia, "O": O, "P": P, "absr": np.abs(P / O[:, None] - 1), "tT": tT, "okw": okw}


def i9_versions(G, inp=None):
    """Noise area runs need their own simulator: returns [(version, trades dict)] directly."""
    inp = inp or i9_inputs(G)
    out = []
    for (mi, mm), (ni, N), (xi_, ex), (ti, tn), (si, sn) in itertools.product(
            enumerate((1.0, 1.5)), enumerate((14, 20)), enumerate(("E1", "E2")), enumerate(("13:00L", "11:00NY")),
            enumerate(("both", "long"))):
        okw = inp["okw"][tn]
        # band = mean |P(tau)/O - 1| over the prior N days whose own window was complete (no look-ahead)
        v = np.flatnonzero(okw)
        mvv = pd.DataFrame(inp["absr"][v]).rolling(N, min_periods=N).mean().shift(1).to_numpy()
        band = np.full(inp["absr"].shape, np.nan)
        band[v] = mvv
        U = inp["O"][:, None] * (1 + mm * band)
        Lo = inp["O"][:, None] * (1 - mm * band)
        ok = okw & ~np.isnan(band).any(axis=1)
        sd, ei, ep, xi, xp = _noise(G["C"], inp["ia"], inp["P"], U, Lo, inp["tT"][tn].astype(np.int64), ok,
                                    sn == "long", ex == "E1")
        t = {"sid": np.zeros(len(sd), np.int64), "side": sd, "ei": ei, "ep": ep, "xi": xi, "xp": xp,
             "ek": np.zeros(len(sd), np.int64), "xk": np.zeros(len(sd), np.int64), "st0": np.full(len(sd), np.nan)}
        out.append((_ver(9, "N", f"N|m{mm}|N{N}|{ex}|T{tn}|{sn}", (mi, ni, xi_, ti, si), m=mm, N=N, exit=ex, T=tn,
                         side=sn), t))
    return out
