"""Idea 12 - ASX after the US night (results/research_bots/round8/t3/i12_asx_after_us_night/DECLARATION.md).

Families D3 (Sydney relay, 72), G3 (bad-US-night rebound, 36), S4 (fade the Wall St gap, 24) + report-only mirrors
D3m (12), D3u (12), G3m (18) and the night-hold leg (1) = 175 versions.
"""
from __future__ import annotations

import itertools as it

import numpy as np
import pandas as pd

import r8t3_data as D
import r8t3_engine as E
import r8t3_stats as S

TICK = 1.0
AXES = {"D3": ["U", "G", "E", "X", "S"], "G3": ["sig", "Z", "X", "S"], "S4": ["k", "side", "exit", "stop"]}


def features(g: D.AsxGrid, es: D.UsMinutes, nq: D.UsMinutes) -> dict:
    F = {}
    F["P10"] = p10 = g.P("10:10")
    F["atr14"], F["atr20"] = g.atr(14), g.atr(20)
    F["valid"] = ((g.full("10:10", "16:25") >= 0.8) & np.isfinite(p10) & np.isfinite(g.prevC)
                  & np.isfinite(F["atr14"]) & np.isfinite(F["atr20"]))
    F["g14"] = (p10 - g.prevC) / F["atr14"]
    F["g20"] = (p10 - g.prevC) / F["atr20"]
    kes, knq = D.us_day_before(g.dates, es.dates), D.us_day_before(g.dates, nq.dates)
    F["kES"], F["kNQ"] = kes, knq
    F["usok"] = (kes >= 0) & (knq >= 0)
    ke, kn = np.maximum(kes, 0), np.maximum(knq, 0)
    F["U1"] = F["usok"] & (es.ibs[ke] < 0.25) & es.down[ke]
    F["U2"] = F["usok"] & (nq.ibs[kn] < 0.25) & nq.down[kn]
    F["U1up"] = F["usok"] & (es.ibs[ke] > 0.75) & es.up[ke]
    # N_US: ES log return 16:30 Sydney (previous ASX day) -> 10:00 Sydney (today), / sd of the prior 20 such windows
    t_prev = np.r_[0, g.utc_min("16:30")[:-1]]
    a = es.price_at(t_prev); b = es.price_at(g.utc_min("10:00"))
    raw = np.log(b / a)
    raw[0] = np.nan
    raw[np.isnan(g.prevC)] = np.nan
    s20 = pd.Series(raw).rolling(20, min_periods=15).std().shift(1).to_numpy()
    F["NUS"] = raw / s20
    F["es_win"] = raw
    # ES next US session (NY date = ASX date) RTH return, for the "front-running the US bounce" report
    k_same = np.searchsorted(es.dates, g.dates)
    kc = np.minimum(k_same, len(es.dates) - 1)
    okk = (k_same < len(es.dates)) & (es.dates[kc] == g.dates)
    F["es_next"] = np.where(okk, es.C[kc] / es.prevC[kc] - 1, np.nan)
    return F


def versions() -> list:
    V = []
    for iu, ig, ie, ix, is_ in it.product(range(3), range(2), range(2), range(3), range(2)):
        V.append(dict(family="D3", U=iu, G=ig, E=ie, X=ix, S=is_, pickable=True,
                      name=f"D3 U{iu}|G{[0.25, 0.5][ig]}|E{ie + 1}|X{ix + 1}|S{['none', '1ATR'][is_]}"))
    for isg, iz, ix, is_ in it.product(range(2), range(3), range(3), range(2)):
        V.append(dict(family="G3", sig=isg, Z=iz, X=ix, S=is_, pickable=True,
                      name=f"G3 {['N', 'NUS'][isg]}|Z{[1.0, 1.5, 2.0][iz]}|X{['12:00', '14:00', '16:05'][ix]}"
                           f"|S{['none', '1ATR'][is_]}"))
    for ik, isd, iex, ist in it.product(range(3), range(2), range(2), range(2)):
        V.append(dict(family="S4", k=ik, side=isd, exit=iex, stop=ist, pickable=True,
                      name=f"S4 k{[0.25, 0.5, 1.0][ik]}|{['both', 'downs'][isd]}|X{['16:10', '16:30'][iex]}"
                           f"|S{['none', '1ATR20'][ist]}"))
    for ig, ix, is_ in it.product(range(2), range(3), range(2)):
        V.append(dict(family="D3m", G=ig, X=ix, S=is_, pickable=False,
                      name=f"D3m short-continue G{[0.25, 0.5][ig]}|X{ix + 1}|S{['none', '1ATR'][is_]}"))
    for iu, ig, ix in it.product(range(2), range(2), range(3)):
        V.append(dict(family="D3u", U=iu, G=ig, X=ix, pickable=False,
                      name=f"D3u fade-gap-up {['U0', 'U1up'][iu]}|G{[0.25, 0.5][ig]}|X{ix + 1}"))
    for isg, iz, ix in it.product(range(2), range(3), range(3)):
        V.append(dict(family="G3m", sig=isg, Z=iz, X=ix, pickable=False,
                      name=f"G3m short-up-night {['N', 'NUS'][isg]}|Z{[1.0, 1.5, 2.0][iz]}"
                           f"|X{['12:00', '14:00', '16:05'][ix]}"))
    V.append(dict(family="NIGHT", pickable=False, name="night hold 16:30 -> 09:55 every day"))
    return V


def spec(v: dict, F: dict, g: D.AsxGrid):
    """Signal days and order parameters for one version (arrays), or None for the night leg."""
    fam = v["family"]
    p10, prev, a14, a20 = F["P10"], g.prevC, F["atr14"], F["atr20"]
    nd = len(g)
    je = np.full(nd, D.slot("10:10")); jl = np.full(nd, D.slot("15:30"))
    lim = np.full(nd, np.nan); stop_l = np.full(nd, -np.inf); tgt_l = np.full(nd, np.inf)
    side = np.zeros(nd, np.int64)
    if fam in ("D3", "D3m", "D3u"):
        G = [0.25, 0.5][v["G"]]
        if fam == "D3":
            cond = [np.ones(nd, bool), F["U1"], F["U2"]][v["U"]]
            sel = F["valid"] & F["usok"] & cond & (F["g14"] <= -G)
            side[sel] = 1
            if v["E"] == 1:
                lim = p10 - 0.25 * a14
            jx = np.full(nd, D.slot("16:25"))
            gp = np.abs(p10 - prev)
            tgt_l = [np.full(nd, np.inf), prev, p10 + gp / 2][v["X"]]
            ref = np.where(np.isnan(lim), p10, lim)
            stop_l = [np.full(nd, -np.inf), ref - a14][v["S"]]
        elif fam == "D3m":
            sel = F["valid"] & F["usok"] & (F["g14"] <= -G)
            side[sel] = -1
            jx = np.full(nd, D.slot("16:25"))
            gp = np.abs(p10 - prev)
            tgt_l = [np.full(nd, -np.inf), p10 - gp, p10 - gp / 2][v["X"]]
            stop_l = [np.full(nd, np.inf), p10 + a14][v["S"]]
        else:
            cond = [np.ones(nd, bool), F["U1up"]][v["U"]]
            sel = F["valid"] & F["usok"] & cond & (F["g14"] >= G)
            side[sel] = -1
            jx = np.full(nd, D.slot("16:25"))
            gp = np.abs(p10 - prev)
            tgt_l = [np.full(nd, -np.inf), prev, p10 - gp / 2][v["X"]]
            stop_l = np.full(nd, np.inf)
    elif fam in ("G3", "G3m"):
        Z = [1.0, 1.5, 2.0][v["Z"]]
        sig = [F["g14"], F["NUS"]][v["sig"]]
        jx = np.full(nd, D.slot(["12:00", "14:00", "16:05"][v["X"]]))
        if fam == "G3":
            sel = F["valid"] & F["usok"] & (sig <= -Z)
            side[sel] = 1
            stop_l = [np.full(nd, -np.inf), p10 - a14][v["S"]]
        else:
            sel = F["valid"] & F["usok"] & (sig >= Z)
            side[sel] = -1
            stop_l = np.full(nd, np.inf); tgt_l = np.full(nd, -np.inf)
    elif fam == "S4":
        k = [0.25, 0.5, 1.0][v["k"]]
        up = F["valid"] & (F["g20"] >= k)
        dn = F["valid"] & (F["g20"] <= -k)
        side[dn] = 1
        if v["side"] == 0:
            side[up] = -1
        jx = np.full(nd, D.slot(["16:10", "16:30"][v["exit"]])) if v["exit"] == 0 else np.full(nd, D.NS + 1)
        st = [np.inf, 1.0][v["stop"]]
        stop_l = np.where(side > 0, p10 - st * a20, p10 + st * a20)
        tgt_l = np.where(side > 0, np.inf, -np.inf)
    else:
        return None
    d = np.flatnonzero(side != 0)
    return dict(day=d, side=side[d], je=je[d], jl=jl[d], jx=jx[d], lim=lim[d], stop=stop_l[d], tgt=tgt_l[d])


def run_version(v, F, g, touch=False, tv=False):
    if v["family"] == "NIGHT":
        p955 = g.P("09:55")
        ok = np.isfinite(g.prevC) & np.isfinite(p955) & (g.full("09:50", "09:55") >= 0.8)
        d = np.flatnonzero(ok)
        return S.make_trades(d, d, np.ones(len(d)), g.prevC[d], p955[d], hold=np.full(len(d), 17 * 60.0))
    sp = spec(v, F, g)
    jx = np.minimum(sp["jx"], D.NS)            # 16:30 = the close of the last slot
    ep, xp, xj, code, fl = E.run_many(g.O, g.H, g.L, g.C, sp["day"].astype(np.int64), sp["je"].astype(np.int64),
                                      sp["jl"].astype(np.int64), jx.astype(np.int64), sp["side"].astype(np.int64),
                                      sp["lim"].astype(float), sp["stop"].astype(float), sp["tgt"].astype(float),
                                      TICK, touch, tv)
    ok = fl == 1
    ekind = np.where(np.isnan(sp["lim"]), 0, 1)
    hold = (xj - (sp["je"] - 1)).astype(float)
    xk = np.where(code == E.STOP, 1, np.where(code == E.TARGET, 2, 0))
    return S.make_trades(sp["day"][ok], sp["day"][ok], sp["side"][ok], ep[ok], xp[ok], ekind[ok], xk[ok], hold[ok])


def run_all(g, F, touch=False, tv=False):
    V = versions()
    rows, trades = [], {}
    for i, v in enumerate(V):
        t = run_version(v, F, g, touch, tv)
        trades[i] = t
        r = {**v, "vid": i, **S.period_row(t, g.dates, "ap")}
        for c in ("mini", "bp20", "2x", "bad"):
            pr = S.period_row(t, g.dates, c)
            r.update({f"{c}_sh_{p}": pr[f"sh_{p}"] for p in ("p1", "p2", "p3", "all")})
        rows.append(r)
    return pd.DataFrame(rows), trades


# ---------------------------------------------------------------- random-day placebo (luck test c)
TB = 0.05                    # target distance bucket, in ATR14
NB = 121                     # 0 .. 6.0 ATR


def _cfg_key(side, e2, stopm, atrk, jx, tb):
    return (int(side), int(e2), int(stopm), int(atrk), int(jx), int(tb))


def trade_configs(v, F, g):
    """(day, config key) for each signal of a version, with the target distance bucketed to 0.05 ATR14."""
    fam = v["family"]
    sp = spec(v, F, g)
    d = sp["day"]
    gp = np.abs(F["g14"][d])
    keys = []
    for k, dd in enumerate(d):
        if fam == "D3":
            frac = [0, 1.0, 0.5][v["X"]]
            tb = 0 if frac == 0 else min(NB - 1, max(1, int(round(gp[k] * frac / TB))))
            keys.append(_cfg_key(1, v["E"], v["S"], 14, D.slot("16:25"), tb))
        elif fam == "D3m":
            frac = [0, 1.0, 0.5][v["X"]]
            tb = 0 if frac == 0 else min(NB - 1, max(1, int(round(gp[k] * frac / TB))))
            keys.append(_cfg_key(-1, 0, v["S"], 14, D.slot("16:25"), tb))
        elif fam == "D3u":
            frac = [0, 1.0, 0.5][v["X"]]
            tb = 0 if frac == 0 else min(NB - 1, max(1, int(round(gp[k] * frac / TB))))
            keys.append(_cfg_key(-1, 0, 0, 14, D.slot("16:25"), tb))
        elif fam == "G3":
            keys.append(_cfg_key(1, 0, v["S"], 14, D.slot(["12:00", "14:00", "16:05"][v["X"]]), 0))
        elif fam == "G3m":
            keys.append(_cfg_key(-1, 0, 0, 14, D.slot(["12:00", "14:00", "16:05"][v["X"]]), 0))
        elif fam == "S4":
            keys.append(_cfg_key(sp["side"][k], 0, v["stop"], 20, [D.slot("16:10"), D.NS][v["exit"]], 0))
    return d, keys


def outcome_table(keys, F, g, cost="ap"):
    """Net return of every config key on every day (nan = no fill / not computable)."""
    keys = sorted(set(keys))
    nd = len(g)
    p10 = F["P10"]
    R = np.full((len(keys), nd), np.nan)
    days = np.arange(nd, dtype=np.int64)
    for i, (side, e2, stopm, atrk, jx, tb) in enumerate(keys):
        a = F["atr14"] if atrk == 14 else F["atr20"]
        lim = p10 - side * 0.25 * a if e2 else np.full(nd, np.nan)
        ref = np.where(np.isnan(lim), p10, lim)
        stop = ref - side * a if stopm else np.full(nd, -np.inf * side)
        tgt = p10 + side * tb * TB * a if tb else np.full(nd, np.inf * side)
        ok = np.isfinite(p10) & np.isfinite(a)
        dd = days[ok]
        ep, xp, xj, code, fl = E.run_many(g.O, g.H, g.L, g.C, dd, np.full(len(dd), D.slot("10:10"), np.int64),
                                          np.full(len(dd), D.slot("15:30"), np.int64), np.full(len(dd), jx, np.int64),
                                          np.full(len(dd), side, np.int64), lim[ok], stop[ok], tgt[ok], TICK, False,
                                          False)
        t = S.make_trades(dd, dd, np.full(len(dd), side), ep, xp,
                          np.full(len(dd), int(e2)), np.where(code == E.STOP, 1, np.where(code == E.TARGET, 2, 0)))
        R[i, t.day.to_numpy()] = S.net(t, cost)
    return {k: i for i, k in enumerate(keys)}, R


def placebo(g, F, rows, n=1000, seed=12, families=("D3", "G3", "S4", "D3m", "D3u", "G3m")):
    """Family-wise random-day placebo: all-period AP Sharpe of every version, real vs n draws."""
    import lab_checks as lc
    V = versions()
    vids = [i for i, v in enumerate(V) if v["family"] in families]
    per = {i: trade_configs(V[i], F, g) for i in vids}
    allkeys = [k for i in vids for k in per[i][1]]
    kid, R = outcome_table(allkeys, F, g)
    nd = len(g)
    yr = g.year
    elig = {}
    for i in vids:
        fam = V[i]["family"]
        e = F["valid"] & (F["usok"] if fam != "S4" else True)
        elig[fam] = {y: np.flatnonzero(e & (yr == y)) for y in np.unique(yr)}

    CI = {i: np.array([kid[k] for k in per[i][1]], np.int64) for i in vids}

    def stat(i, days):
        r = R[CI[i], days]
        pnl = np.zeros(nd)
        okk = np.isfinite(r)
        np.add.at(pnl, days[okk], r[okk])
        return lc.sharpe(pnl)

    real = np.array([stat(i, per[i][0]) for i in vids])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(vids)))
    for b in range(n):
        for j, i in enumerate(vids):
            d0 = per[i][0]
            fam = V[i]["family"]
            nd_ = np.empty(len(d0), np.int64)
            for y in np.unique(yr[d0]):
                m = yr[d0] == y
                pool = elig[fam][y]
                nd_[m] = rng.choice(pool, m.sum(), replace=m.sum() > len(pool))
            sims[b, j] = stat(i, nd_)
    single, fam = lc.familywise_p(real, sims)
    return pd.DataFrame({"vid": vids, "name": [V[i]["name"] for i in vids], "real_sh_all": real,
                         "p_single": single, "p_family": fam}), sims
