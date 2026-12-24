"""R8-T1 stage 2, SWING family (ideas 3 weekly_flush4, 4 gold_dip, 5 asx_super) on Dukascopy minutes Dec 2012 -
Dec 2025 (gold XAUUSD, ASX AUSIDXAUD via r8_markets; NQ/ES via the R7-T1 cache). Rules: ../../../../results/
research_bots/round8/t1/COMMON_RULES.md (+ addendum 2026-12-24) and each idea's DECLARATION.md.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round8/t1/r8t1_stage2.py markets|grid|luck [step]

Every version is a list of LEGS (group, market, order table, signal mask, size per session). A leg's trades come from
the R7-T1 minute engine (market entry at a session close or a set bar, exit at a later close or a set bar, resting
protective stop, > 5-day gap rule). A version's unit = equal-weight mean of its groups' daily % (one group for ideas 4
and 5; NQ / ES / GOLD / ASX for idea 3, the relay adding into ASX).
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402
import r8t1_grids as gr  # noqa: E402
import r8t1_swing as sw  # noqa: E402

rd, en, lc = co.rd, co.en, co.lc
NAN = np.nan
CK = {"gold24": "GOLD", "asx": "ASX", "asx1625": "ASX", "comex": "GOLD", "NQ": "NQ", "ES": "ES"}
PATHMK = {"gold24": "GOLD", "asx": "ASX", "asx1625": "ASX", "comex": "GOLD"}
IDEAS = ("weekly_flush4", "gold_dip", "asx_super")
KINDS = ("real", "0.02%", "0.005%", "x2", "bad")
_M, _CTX = {}, {}


# ------------------------------------------------------------------ markets
def minutes_path(mk):
    """Minute path for GOLD / ASX (r8_markets, read under the logged unlock), pickled in the scratch folder."""
    f = co.SCR / f"path_{mk}.pkl"
    if f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    import r8_markets as rm
    from lab.guard import unlock
    with unlock("final_test"):
        m = rm.load_minutes(mk)
    assert m.ts_event.max() < pd.Timestamp("2026-01-01", tz="UTC"), "data after 2025"
    P = rm.build_path(m, mk)
    co.SCR.mkdir(parents=True, exist_ok=True)
    with open(f, "wb") as fh:
        pickle.dump(P, fh)
    return P


def market(kind):
    if kind in _M:
        return _M[kind]
    if kind in ("NQ", "ES"):
        M = rd.market(kind)
        M.kind = kind
        M.drop_by_year = pd.Series(dtype=int)
    else:
        M = sw.local_market(kind, P=minutes_path(PATHMK[kind]))
    pts, usd, tick, name = co.COST[CK[kind]]
    M.pts, M.usd, M.tick, M.cname = pts, usd, tick, name
    assert M.dates[M.lab][-1] <= rd.END
    _M[kind] = M
    return M


def all_session_dates(P, kind):
    """Every weekday with at least one minute in the kind's window (the calendar for counting window sessions)."""
    shift, a, b, _, _ = sw.SESS[kind]
    x = P["loc"] + shift
    day = x // 1440
    mod = x - day * 1440
    d = pd.to_datetime(np.unique(day[(mod >= a) & (mod < b)]) * 86400, unit="s")
    return d[d.day_of_week < 5]


# ------------------------------------------------------------------ order tables and the engine
@njit(cache=True)
def exit_index(ok, cap):
    """u[t] = first k in t+1..t+cap with ok[k], else min(t+cap, n-1)."""
    n = len(ok)
    u = np.empty(n, np.int64)
    for t in range(n):
        end = min(t + cap, n - 1)
        r = end
        for k in range(t + 1, end + 1):
            if ok[k]:
                r = k
                break
        u[t] = r
    return u


def close_table(M, ok, cap, sd=None, entry=None):
    """Per-session orders: buy at the close of session t (or bar entry[t]), sell at the close of the first later
    session with ok (capped at cap sessions), resting stop sd[t] below the fill (NaN = none)."""
    u = exit_index(np.asarray(ok, np.bool_), int(cap))
    n = M.n
    lab = M.lab
    a = M.ci.copy() if entry is None else np.asarray(entry, np.int64)
    x = M.ci[u]
    valid = lab & np.r_[lab[1:], False] & lab[u] & (u > np.arange(n)) & (a >= 0) & (x > a)
    return {"a": a, "x": x, "sd": np.full(n, NAN) if sd is None else np.asarray(sd, float), "valid": valid}


def _req(tab, idx):
    k = len(idx)
    return {"sig": idx, "side": np.ones(k, np.int64), "kind": np.zeros(k, np.int64), "a": tab["a"][idx],
            "b": tab["a"][idx], "L": np.full(k, NAN), "sd": tab["sd"][idx], "tabs": np.full(k, NAN),
            "toff": np.full(k, NAN), "x": tab["x"][idx], "xo": np.zeros(k, np.bool_)}


def sim(M, tab, sig, size, touch=False):
    """Trades table (R7-T1 engine + trade_table) with size and days held."""
    idx = np.flatnonzero(np.asarray(sig, bool) & tab["valid"])
    t = en.simulate(M.P, en.requests(_req(tab, idx)), touch=touch, tick=M.tick)
    t = rd.trade_table(M, t, M.pts)
    size = np.asarray(size, float)
    t["size"] = size[t.sig.to_numpy(np.int64)] if len(t) else np.zeros(0)
    t["days"] = (t.s_out - t.s_in) if len(t) else np.zeros(0)
    return t


def daily_fast(M, tab, sig, size):
    """Daily % (real cost, contracts included) over all M sessions, straight from the engine (luck test)."""
    idx = np.flatnonzero(sig & tab["valid"])
    out = np.zeros(M.n)
    if not len(idx):
        return out
    r = en.sim_raw(M.P, en.requests(_req(tab, idx)), False, M.tick)
    if not len(r[0]):
        return out
    so = M.sess_of_bar(r[4])
    sz = size[r[0]]
    np.add.at(out, so, sz * ((r[5] - r[3]) - M.pts) / r[3] * 100.0)
    return out


def costs(M, t):
    if not len(t):
        z = np.zeros(0)
        return {k: z for k in KINDS + ("gross", "nnq", "mini")}
    p = M.pts
    d = {"real": co.net_pts(t, p), "x2": co.net_pts(t, 2 * p), "bad": co.net_pts(t, p, bad_ticks=2, tick=M.tick),
         "0.005%": co.net_pts(t, 0, pct=5e-5), "0.02%": co.net_pts(t, 0, pct=2e-4), "gross": co.net_pts(t, 0)}
    if M.kind == "NQ":
        d["nnq"] = co.net_pts(t, rd.NNQ_PTS)
    if M.kind in ("asx", "asx1625"):
        d["mini"] = co.net_pts(t, co.COST["ASXmini"][0])
    return d


def leg_daily(M, t, net):
    return pd.Series(rd.daily_pct(M, t, net)[M.lab], index=M.dates[M.lab])


def pool(groups):
    """groups: name -> list of daily Series; each group's legs summed, then the equal-weight mean of the groups on
    the union of dates (a group with no session that day counts 0)."""
    cols = [pd.concat(v, axis=1, sort=True).fillna(0).sum(axis=1) for v in groups.values()]
    return pd.concat(cols, axis=1, sort=True).fillna(0).mean(axis=1)


def breadth(flags):
    """flags: market -> bool Series indexed by week key (Monday). B = markets flushing in that week."""
    df = pd.concat([s.groupby(level=0).max() for s in flags.values()], axis=1, sort=True)
    return df.fillna(False).astype(int).sum(axis=1)


def close_utc(P, idx, tz):
    """UTC ns of bars idx (from P['ts'] if there, else from local wall minutes in tz)."""
    idx = np.asarray(idx, np.int64)
    if "ts" in P:
        return np.asarray(P["ts"], np.int64)[idx]
    loc = pd.to_datetime(np.asarray(P["loc"], np.int64)[idx] * 60, unit="s")
    return loc.tz_localize(tz, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").as_unit("ns").asi8


def breadth_at_entry(weeks, t_entry, tabs):
    """B per session of a leg: markets whose week (same Monday key) flushed AND whose week's last close (tabs[m].t)
    is at or before the leg's entry time t_entry (addendum 2026-12-24: no look-ahead)."""
    weeks = pd.DatetimeIndex(weeks)
    t_entry = np.asarray(t_entry)
    B = np.zeros(len(weeks), int)
    for tb in tabs.values():
        f = tb["flush"].reindex(weeks).fillna(False).to_numpy(bool)
        tm = tb["t"].reindex(weeks).to_numpy(float)
        with np.errstate(invalid="ignore"):
            B += (f & (tm <= t_entry)).astype(int)
    return B


def breadth_size(B, Z):
    thr = {"Z0": 10 ** 6, "Z3": 3, "Z2": 2}[Z]
    return np.where(np.asarray(B) >= thr, 2.0, 1.0)


def bar_on_next_session(P, dates, ci, hh, mm):
    """For each session t: the bar ending at hh:mm (last bar starting before it) on the date of session t+1,
    if it lies after session t's close and before session t+1's close; else -1."""
    dates = pd.DatetimeIndex(dates)
    ci = np.asarray(ci, np.int64)
    n = len(dates)
    out = np.full(n, -1, np.int64)
    if n < 2:
        return out
    j = rd.at_before(P, rd.wall(dates[1:], hh, mm))
    ok = (j > ci[:-1]) & (j < ci[1:])
    out[:-1] = np.where(ok, j, -1)
    return out


def relay_bars(P, S, fridays):
    """First session dated after each US Friday, and its 10:09 Sydney bar (last bar starting before 10:10)."""
    dates = pd.DatetimeIndex(S.date)
    i = np.searchsorted(dates, pd.DatetimeIndex(fridays), "right")
    i = i[i < len(dates)]
    oi, ci = S.oi.to_numpy(np.int64), S.ci.to_numpy(np.int64)
    j = rd.at_before(P, rd.wall(dates[i], 10, 10))
    ok = (j >= oi[i]) & (j < ci[i]) & (oi[i] >= 0)
    return i[ok], j[ok]


# ------------------------------------------------------------------ idea 4: gold_dip
class Ctx:
    pass


def es_align(dates):
    ME = market("ES")
    FE = rd.daily_features(ME.S, "ES", iv=np.full(ME.n, NAN), vix=np.full(ME.n, NAN))
    al = pd.DataFrame({"r": FE["r"], "s": FE["sig20"]}, index=ME.dates).reindex(pd.DatetimeIndex(dates))
    return al.r.to_numpy(), al.s.to_numpy()


def gold_ctx(kind="gold24"):
    key = ("gold", kind)
    if key in _CTX:
        return _CTX[key]
    C = Ctx()
    C.M = M = market(kind)
    C.F = F = sw.features(M, ("^GVZ",) if kind == "gold24" else None)
    C.er, C.es = es_align(M.dates)
    with np.errstate(invalid="ignore"):
        C.mc = (C.er <= -1.5 * C.es) & (F["r"] < 0)
        C.sg = {"T0": np.ones(M.n, bool), "T1": F["c"] > F["sma100"], "T2": F["ret63"] > 0,
                "D1": F["ibs"] < 0.2, "D2": F["rsi2"] < 10}
        C.ok = {"X1": F["c"] > F["pdh"], "X2": F["c"] > F["sma5"]}
    C.fin = np.isfinite(F["atr14"])
    C.x_h1 = bar_on_next_session(M.P, M.dates, M.ci, 3, 0)
    C.tabs = {}
    _CTX[key] = C
    return C


def gold_leg(C, v):
    M, F = C.M, C.F
    sd = 2.5 * F["atr14"] if v["S"] == "S1" else None
    if v["src"] == "S1":
        key = (v["X"], v["S"])
        if key not in C.tabs:
            C.tabs[key] = close_table(M, C.ok[v["X"]], 10, sd)
        sig = C.sg[v["T"]] & C.sg[v["D"]] & C.fin
        size = np.where((v["Q"] == "Q2") & C.mc, 2.0, 1.0)
        return [("GOLD", M, C.tabs[key], sig & M.lab, size)]
    key = (v["H"], v["S"])
    if key not in C.tabs:
        if v["H"] == "H1":
            tab = close_table(M, np.zeros(M.n, bool), 1, sd)
            tab["x"] = C.x_h1.copy()
            tab["valid"] = M.lab & np.r_[M.lab[1:], False] & (C.x_h1 > tab["a"])
        else:
            tab = close_table(M, np.zeros(M.n, bool), int(v["H"][1:]), sd)
        C.tabs[key] = tab
    with np.errstate(invalid="ignore"):
        sig = C.er <= -v["k"] * C.es
        if v["C"] == "C1":
            sig = sig & (F["r"] > 0)
        elif v["C"] == "C2":
            sig = sig & (F["r"] < 0)
    return [("GOLD", M, C.tabs[key], sig & C.fin & M.lab, np.ones(M.n))]


# ------------------------------------------------------------------ idea 5: asx_super
def asx_ctx(kind="asx1625"):
    key = ("asx", kind)
    if key in _CTX:
        return _CTX[key]
    import r8t1_gate as gt
    C = Ctx()
    C.M = M = market(kind)
    C.F = F = sw.features(M)
    if kind in ("asx", "asx1625"):
        cal = all_session_dates(M.P, kind)
        W = gt.asx_windows(cal)
        C.W = {k: M.dates.isin(cal[w]) & M.lab for k, w in W.items()}
    else:                                               # unchanged run on another market: windows on its own days
        W = gt.asx_windows(M.dates)
        C.W = {k: w & M.lab for k, w in W.items()}
    with np.errstate(invalid="ignore"):
        C.sig = (F["ibs"] < 0.2) & np.isfinite(F["atr14"]) & M.lab
        C.ok = {"Epdh": F["c"] > F["pdh"], "Esma": F["c"] > F["sma5"]}
    C.tabs = {}
    _CTX[key] = C
    return C


def asx_leg(C, v):
    M, F = C.M, C.F
    key = (v["E"], v["S"])
    if key not in C.tabs:
        C.tabs[key] = close_table(M, C.ok[v["E"]], 10, 2.5 * F["atr14"] if v["S"] == "S1" else None)
    size = np.where((v["Q"] == "Q2") & C.W[v["W"]], 2.0, 1.0)
    return [("ASX", M, C.tabs[key], C.sig, size)]


# ------------------------------------------------------------------ idea 3: weekly_flush4
FL_MK = {"NQ": "NQ", "ES": "ES", "GOLD": "gold24", "ASX": "asx"}


def flush_ctx():
    if "flush" in _CTX:
        return _CTX["flush"]
    C = Ctx()
    C.M, C.F, C.tab, C.sig = {}, {}, {}, {}
    flags = {}
    for g, kind in FL_MK.items():
        M = market(kind)
        F = sw.features(M)
        C.M[g], C.F[g] = M, F
        with np.errstate(invalid="ignore"):
            C.tab[g] = close_table(M, F["c"] > F["sma5"], 10)
        C.sig[g] = np.asarray(F["wflush"], bool) & M.lab
        flags[g] = pd.Series(C.sig[g], index=pd.DatetimeIndex(F["week"]))
    C.B = breadth(flags)                                    # all four, for the report only (has look-ahead)
    tz = {"NQ": "America/New_York", "ES": "America/New_York", "GOLD": "America/New_York", "ASX": "Australia/Sydney"}
    tabs, C.tclose = {}, {}
    for g in FL_MK:
        M = C.M[g]
        tc = np.full(M.n, np.nan)
        tc[M.lab] = close_utc(M.P, M.ci[M.lab], tz[g]).astype(float)
        C.tclose[g] = tc
        lab = M.lab
        tabs[g] = pd.DataFrame({"week": pd.DatetimeIndex(C.F[g]["week"])[lab], "flush": C.sig[g][lab],
                                "t": tc[lab]}).groupby("week").agg(flush=("flush", "max"), t=("t", "max"))
    C.wtabs = tabs
    # addendum 2026-12-24: a leg's breadth counts only weeks already closed at its entry (its own close)
    C.Bday = {g: breadth_at_entry(C.F[g]["week"], C.tclose[g], tabs) for g in FL_MK}
    # relay: ES flush Fridays -> first kept ASX session after, its 10:09 Sydney bar; exit = same rule, the entry
    # session's own close counts as close no. 1 (as the gate ran it); 1 contract in every Z version (as the gate)
    MA, FA = C.M["ASX"], C.F["ASX"]
    fr = C.M["ES"].dates[C.sig["ES"]]
    i, j = relay_bars(MA.P, MA.S, fr)
    keep = MA.lab[i]
    i, j = i[keep], j[keep]
    # order table for EVERY ASX session (entry at its 10:09 bar), so the day-shift placebo can move the signal
    ia = np.arange(MA.n)
    ja = rd.at_before(MA.P, rd.wall(MA.dates, 10, 10))
    has = MA.lab & (ja >= MA.oi) & (ja < MA.ci) & (MA.oi >= 0)
    with np.errstate(invalid="ignore"):
        okA = np.asarray(FA["c"] > FA["sma5"], np.bool_)
    u = np.where(okA, ia, exit_index(okA, 9))
    a = np.where(has, ja, -1).astype(np.int64)
    x = MA.ci[u]
    valid = has & MA.lab[u] & (x > a)
    C.relay_tab = {"a": a, "x": x, "sd": np.full(MA.n, NAN), "valid": valid}
    C.relay_sig = np.zeros(MA.n, bool)
    C.relay_sig[i] = True
    assert (a[i] == j).all()
    C.relay_fridays = len(fr)
    _CTX["flush"] = C
    return C


def flush_legs(C, v):
    legs = []
    for g in ("NQ", "ES", "GOLD", "ASX"):
        if g == "GOLD" and v["gold"] == "out":
            continue
        legs.append((g, C.M[g], C.tab[g], C.sig[g], breadth_size(C.Bday[g], v["Z"])))
    if v["relay"] == "on":
        legs.append(("ASX", C.M["ASX"], C.relay_tab, C.relay_sig, np.ones(C.M["ASX"].n)))
    return legs


# ------------------------------------------------------------------ versions and runs
def versions(idea):
    if idea == "weekly_flush4":
        return gr.weekly_flush4_versions()
    if idea == "gold_dip":
        return gr.gold_dip_versions(report=True)
    return gr.asx_super_versions()


def legs_of(idea, v):
    if idea == "weekly_flush4":
        return flush_legs(flush_ctx(), v)
    if idea == "gold_dip":
        return gold_leg(gold_ctx(), v)
    return asx_leg(asx_ctx(), v)


def run_legs(legs, touch=False):
    """-> (trades per leg, unit daily Series per cost kind)."""
    out, daily = [], {k: {} for k in KINDS}
    for g, M, tab, sig, size in legs:
        t = sim(M, tab, sig, size, touch=touch)
        cs = costs(M, t)
        for k in KINDS:
            daily[k].setdefault(g, []).append(leg_daily(M, t, cs[k]))
        out.append((g, M, t, cs))
    return out, {k: pool(daily[k]) for k in KINDS}


def version_row(idea, v):
    legs = legs_of(idea, v)
    tr, dl = run_legs(legs)
    _, dt_ = run_legs(legs, touch=True)
    row = {"version": v["name"], "kind": "report" if v.get("C") == "C2" else "grid"}
    for k in KINDS:
        sh = co.period_sharpes(dl[k].index, dl[k].to_numpy())
        for nm, x in sh.items():
            row[f"{nm}_sh" + ("" if k == "real" else f"_{k}")] = x
    sht = co.period_sharpes(dt_["real"].index, dt_["real"].to_numpy())
    for nm, x in sht.items():
        row[f"{nm}_sh_tv"] = x
    allt = pd.concat([t.assign(net=cs["real"], g=g) for g, M, t, cs in tr if len(t)], ignore_index=True) \
        if any(len(t) for _, _, t, _ in tr) else pd.DataFrame({"d_in": pd.to_datetime([]), "net": [], "g": []})
    per = co.period_of(allt.d_in) if len(allt) else np.zeros(0, object)
    for nm in ("p1", "p2", "p3"):
        row[f"{nm}_tr"] = int((per == nm).sum())
    row["all_tr"] = int(len(allt))
    row["avg_net_pts"] = float(allt.net.mean()) if len(allt) else NAN
    for g in sorted(set(allt.g)) if len(allt) else []:
        row[f"{g}_tr"] = int((allt.g == g).sum())
    return row


def neighbours(idea, vs):
    if idea == "weekly_flush4":
        return gr.neighbours(vs, {"Z": ["Z0", "Z3", "Z2"]})
    if idea == "asx_super":
        return gr.neighbours(vs, {}, flips=("S", "Q"))
    s1 = [v for v in vs if v["src"] == "S1"]
    h2 = [v for v in vs if v["src"] == "H2" and v["C"] != "C2"]
    n1 = gr.neighbours(s1, {}, flips=("S", "Q"))
    n2 = gr.neighbours(h2, {"k": [2.0, 2.5], "H": ["H1", "H5", "H10"]}, flips=("S",))
    return n1 + [[q + len(s1) for q in nb] for nb in n2], s1 + h2


def do_pick(idea, df=None):
    df = pd.read_csv(co.OUT / idea / "stage2_versions.csv") if df is None else df
    vs = versions(idea)
    if idea == "gold_dip":
        nb, vs = neighbours(idea, vs)
    else:
        nb = neighbours(idea, vs)
    g = df.set_index("version").loc[[v["name"] for v in vs]].reset_index()
    j, rob, robs = co.pick(g.p1_sh.to_numpy(), nb, g.p1_tr.to_numpy())
    g["robust_p1"] = robs
    return (vs[j] if j is not None else None), rob, (g.iloc[j] if j is not None else None), g


def grid(ideas=IDEAS):
    res = {}
    for idea in ideas:
        t0 = time.time()
        rows = [version_row(idea, v) for v in versions(idea)]
        df = pd.DataFrame(rows)
        df.to_csv(co.OUT / idea / "stage2_versions.csv", index=False)
        v, rob, row, g = do_pick(idea, df)
        res[idea] = {"pick": v["name"] if v else None, "robust_p1": rob,
                     "screen": "pass" if (v is not None and rob >= 0.3) else "DEAD at the first screen",
                     "positive": {nm: int((g[f"{nm}_sh"] > 0).sum()) for nm in ("p1", "p2", "p3")},
                     "versions": int(len(g)), "secs": round(time.time() - t0)}
        print(idea, json.dumps(res[idea], default=float), flush=True)
    (co.OUT / "stage2_screen.json").write_text(json.dumps(res, indent=1, default=float))
    return res


def markets_info():
    info = {}
    for kind in ("gold24", "asx", "asx1625"):
        M = market(kind)
        lab = M.lab
        info[kind] = {"lab_sessions": int(lab.sum()), "first": str(M.dates[lab][0].date()),
                      "last": str(M.dates[lab][-1].date()), "dropped": int(M.dropped),
                      "dropped_by_year": {int(k): int(v) for k, v in M.drop_by_year.items()},
                      "kept_by_year": {int(k): int(v) for k, v in
                                       pd.Series(1, index=M.dates[lab]).groupby(M.dates[lab].year).sum().items()},
                      "gaps_over_5_days": int(M.P["gap"].sum())}
    # ^AXVI coverage of the lab's ASX sessions (COMMON_RULES: use it only if >= 90%)
    M = market("asx")
    v = pd.read_csv(rd.YAHOO / "^AXVI.csv", parse_dates=["date"])
    v = v[v.date <= rd.END].dropna(subset=["close"])
    d = M.dates[M.lab]
    info["AXVI_coverage_of_ASX_sessions"] = float(d.isin(pd.DatetimeIndex(v.date)).mean())
    (co.OUT / "markets_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))
    return info


# ------------------------------------------------------------------ luck (c): day-shift, family-wise over SWING
def shifted(x, lab, s):
    out = x.copy()
    idx = np.flatnonzero(lab)
    out[idx] = np.roll(x[idx], s)
    return out


def luck(step=5):
    fam = [(idea, v) for idea in IDEAS for v in versions(idea)]
    built = [(idea, v, legs_of(idea, v)) for idea, v in fam]
    # union calendar for pooling, index maps per market
    mk = {}
    for _, _, legs in built:
        for g, M, *_ in legs:
            mk[M.kind] = M
    uni = pd.DatetimeIndex(sorted(set().union(*[set(M.dates[M.lab]) for M in mk.values()])))
    pos = {k: uni.get_indexer(M.dates[M.lab]) for k, M in mk.items()}
    nmin = min(int(M.lab.sum()) for M in mk.values())
    shifts = np.r_[0, np.arange(63, nmin - 63, step)]
    mat = np.empty((len(shifts), len(fam)))
    t0 = time.time()
    for si, s in enumerate(shifts):
        for j, (idea, v, legs) in enumerate(built):
            groups = {}
            for g, M, tab, sig, size in legs:
                ss = shifted(np.asarray(sig, bool), M.lab, s) if s else np.asarray(sig, bool)
                sz = shifted(np.asarray(size, float), M.lab, s) if s else np.asarray(size, float)
                d = daily_fast(M, tab, ss & M.lab, sz)
                x = np.zeros(len(uni)); x[pos[M.kind]] = d[M.lab]
                groups[g] = groups.get(g, 0) + x
            used = np.zeros(len(uni), bool)
            for g, M, *_ in legs:
                used[pos[M.kind]] = True
            y = sum(groups.values()) / len(groups)
            mat[si, j] = lc.sharpe(y[used])
        if si % 25 == 0:
            print(f"shift {si}/{len(shifts)} {time.time() - t0:.0f}s", flush=True)
            np.save(co.SCR / "swing_dayshift_partial.npy", mat[:si + 1])
    np.save(co.SCR / "swing_dayshift.npy", mat)
    pd.DataFrame({"idea": [i for i, _ in fam], "version": [v["name"] for _, v in fam]}).to_csv(
        co.SCR / "swing_dayshift_names.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    co.SCR.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "markets":
        markets_info()
    elif cmd == "grid":
        grid(tuple(sys.argv[2:]) or IDEAS)
    elif cmd == "luck":
        luck(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
