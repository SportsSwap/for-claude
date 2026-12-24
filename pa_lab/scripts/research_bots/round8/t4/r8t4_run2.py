"""R8-T4 runner, gold and ASX parts (ideas 16 legs, 17 legs + book, 19, 20, 21). From pa_lab:
LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round8/t4/r8t4_run2.py <step> [n]
steps: build | i16gx | i17 | luck17 [n] | i19 | luck19 [n] | i20 | luck20 [n] | i21 | luck21 | rw2 | extras <idea>
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r8t4_cal as C  # noqa: E402
import r8t4_core as K  # noqa: E402
import r8t4_gx as G  # noqa: E402
import r8t4_mk as M  # noqa: E402
import r8t4_rep as R  # noqa: E402
import r8t4_run as RUN  # noqa: E402
import r7t3_ideas as I7  # noqa: E402
import lab_checks as lc  # noqa: E402

SCR = RUN.SCR
WIN_G = "GOLD XAUUSD Dec2012-Dec2025"
WIN_A = "ASX AUSIDXAUD Jan2013-Dec2025"
_LM = {}
if __import__("os").environ.get("R8T4_NOLOG"):          # re-runs of an already logged step (no double counting)
    R.log_trials = lambda *a, **kw: print("(TRIALS not logged again)")


def lm(key):
    if key not in _LM:
        f = SCR / f"lm_{key}.pkl"
        if not f.exists():
            m = pd.read_pickle(SCR / f"min_{key}.pkl")
            with open(f, "wb") as fh:
                pickle.dump(M.LMkt(m, key), fh)
        with open(f, "rb") as fh:
            _LM[key] = pickle.load(fh)
    return _LM[key]


def bh(key):
    k = lm(key)
    r = np.r_[0.0, k.dC[1:] / k.dC[:-1] - 1] * 100
    return {n: round(v, 2) for n, v in R.sharpes(k.dates, r, ("p1", "p2", "p3")).items()}


def net_pnl(tr, key, n, cost="real"):
    g = I7.gross_from_contrib(tr, n)
    return R.net(g, tr, key, cost=cost)


def years_of(dates):
    return np.asarray(dates, "datetime64[D]").astype("datetime64[Y]").astype(int) + 1970


def tv_note():
    return ("TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as "
            "the strict result (same numbers).")


def pos_counts(df, col):
    out = {n: int((df[f"{col}_{n}"] > 0).sum()) for n in ("p1", "p2", "p3")}
    out["all3"] = int(((df[f"{col}_p1"] > 0) & (df[f"{col}_p2"] > 0) & (df[f"{col}_p3"] > 0)).sum())
    out["of"] = int(len(df))
    return out


def per_year_sharpe(dates, pnl):
    y = years_of(dates)
    return {int(v): round(lc.sharpe(pnl[y == v]), 2) for v in np.unique(y)}


def extras(runs, nver, key_mc=None, df_col=None, df=None):
    """Bonferroni t on net % per trade (all legs), second figure over all R8-T4 rows, 10,000 reshuffles per leg,
    deflated Sharpe of the first leg (or pooled) counting every TRIALS row."""
    r8 = int((pd.read_csv(R.TRIALS, usecols=[0]).iloc[:, 0] == R.BOT).sum())
    pct = np.concatenate([R.trade_pct(tr, k) for k, (d, tr, g) in runs.items() if len(tr)])
    out = {"t_test": lc.ttest_R(pct, nver), "t_test_all_r8t4": lc.ttest_R(pct, r8)}
    for k, (d, tr, g) in runs.items():
        out[f"mc_{R.MK[k]['name']}"] = lc.trade_order_mc(R.usd(tr, k), 10000, seed=7)
    ser = {k: (d, R.net(g, tr, k, cost="real")) for k, (d, tr, g) in runs.items()}
    dd, pp = R.pool(ser) if len(ser) > 1 else list(ser.values())[0]
    sd_ann = float(df[df_col].std()) if df is not None else 1.0
    out["deflated"] = R.deflated(pp, R.n_trials(), max(sd_ann, 1e-6))
    return out


# ================================================================== idea 16 gold + SPI legs (report only)
PICK16 = {"T": 0.0, "H": 15, "short": "off", "stop": None}


def ctx16(key):
    k = lm(key)
    fomc = C.fomc_days()
    fomc = fomc[(fomc >= k.dates[0]) & (fomc <= k.dates[-1])]
    s, z = C.yield_signal(fomc)
    ces = RUN.i16_ctx("ES")
    ie = np.searchsorted(ces["D"].dates, fomc)
    esm = np.where(ces["D"].dates[np.minimum(ie, len(ces["D"].dates) - 1)] == fomc,
                   ces["esm"][np.minimum(ie, len(ces["esm"]) - 1)], np.nan)
    if key == "GOLD":
        D = k.daily("day")
        a = np.searchsorted(D.dates, fomc)
        ok = (a < len(D)) & (D.dates[np.minimum(a, len(D) - 1)] == fomc)
        ep = D.c[np.minimum(a, len(D) - 1)]
        ph = pl = np.full(len(a), np.nan)
        shift = 0
    else:
        D = k.daily("sess")
        D.atr = np.r_[np.nan, D.atr[:-1]]                     # entry at 10:10: only completed sessions' ATR
        a = np.searchsorted(D.dates, fomc, side="right")
        a2 = np.minimum(a, len(D) - 1)
        pE, iE = k.price_before(a2, 1010)
        ok = (a < len(D)) & k.full[a2] & (iE >= 0) & (iE >= k.sess_first[a2]) & \
            ((D.dates[a2] - fomc).astype(int) == 1)            # the very next Sydney day (Thursday)
        ep = pE
        ph = np.array([k.h[i + 1:k.rth_last[j] + 1].max() if i >= 0 and i < k.rth_last[j] else np.nan
                       for i, j in zip(iE, a2)])
        pl = np.array([k.l[i + 1:k.rth_last[j] + 1].min() if i >= 0 and i < k.rth_last[j] else np.nan
                       for i, j in zip(iE, a2)])
        shift = -1                                            # the entry day is day 1
    skipped = pd.Series(years_of(fomc[~ok])).value_counts().sort_index().to_dict()
    return dict(k=k, D=D, fomc=fomc, s=s, z=z, esm=esm, a=a, ok=ok, ep=ep, ph=ph, pl=pl, shift=shift,
                skipped={int(x): int(y) for x, y in skipped.items()})


def run16gx(c, fam, prm):
    side = K.i16_side(fam, prm, c["s"], c["z"], c["esm"])
    side = np.where(c["ok"], side, 0)
    sel = np.flatnonzero(side != 0)
    return K.hold_trades(c["D"], c["a"][sel], side[sel], prm["H"] + c["shift"], prm["stop"], ep=c["ep"][sel],
                         ph=c["ph"][sel], pl=c["pl"][sel])


def step_i16gx():
    folder = R.OUT / "i16_fomc_2y_drift"
    vers = RUN.i16_versions()
    out = ["# Idea 16 gold and SPI legs (report only; MES pick unchanged: A:T=0.0,H=15,short=off,stop=None)", "",
           tv_note(), ""]
    for key in ("GOLD", "ASX"):
        c = ctx16(key)
        rows = []
        pick_runs = None
        for j, (fam, ix, p) in enumerate(vers):
            tr, g = run16gx(c, fam, p)
            runs = {key: (c["D"].dates, tr, g)}
            rows.append(RUN.eval_row(runs, {"fam": fam, "name": RUN.vname(fam, p)}))
            if fam == "A" and p == PICK16:
                pick_runs = runs
        df = pd.DataFrame(rows)
        df.to_csv(folder / f"all_versions_{key}.csv", index=False)
        R.log_trials(f"16 post-FOMC 2y drift {key} leg (report only)", [f"{key}:{r}" for r in df.name],
                     WIN_G if key == "GOLD" else WIN_A)
        out += [f"## {R.MK[key]['name']} ({'gold' if key == 'GOLD' else 'ASX 200'})",
                f"- FOMC events in range {len(c['fomc'])}; skipped (no full entry session / no bar) per year: "
                f"{json.dumps(c['skipped'])}",
                f"- positive versions (real cost): {json.dumps(pos_counts(df, key))}", ""]
        d, tr, g = pick_runs[key]
        pn = R.net(g, tr, key, cost="real")
        out += [RUN.full_md(pick_runs, f"Pick on {R.MK[key]['name']}", {key: bh(key)}).replace("# Pick", "### Pick"),
                f"- per-year Sharpe (real): {json.dumps(per_year_sharpe(d, pn))}", ""]
        t = tr.copy(); t["entry_date"] = d[t.dE.astype(int)]; t["exit_date"] = d[t.dX.astype(int)]
        t["usd"] = R.usd(tr, key)
        t.to_csv(folder / f"trades_pick_{R.MK[key]['name'].replace(' ', '_')}.csv", index=False)
        print(key, df.loc[df.name == RUN.vname("A", PICK16), [f"{key}_p1", f"{key}_p2", f"{key}_p3",
                                                             f"{key}_n_all"]].to_dict("records"))
    (folder / "gold_spi_legs.md").write_text("\n".join(out))


# ================================================================== idea 17 legs + book
def events17():
    kg, ka = lm("GOLD"), lm("ASX")
    f = C.fomc_days()
    pc = f[C.press_conference(f)]
    ev_g = np.union1d(f, np.union1d(C.release_days("CPI"), C.release_days("NFP")))
    gold_ev = K.day_index(kg.dates, pc)
    gold_elig = ~np.isin(kg.dates, ev_g)
    rba = C.rba_days()
    rba = rba[rba >= np.datetime64("2013-01-01")]
    asx_ev = K.day_index(ka.dates, rba)
    asx_elig = ~np.isin(ka.dates, rba)
    return dict(pc=pc, gold_ev=gold_ev, gold_elig=gold_elig, rba=rba, asx_ev=asx_ev, asx_elig=asx_elig)


def legs17():
    f = SCR / "i17_legs.pkl"
    if f.exists():
        return pickle.load(open(f, "rb"))
    ev = events17()
    kg, ka = lm("GOLD"), lm("ASX")
    gold = []
    for fam, ix, p in G.gold17_versions():
        tr, m, base = G.gold17_alldays(kg, p, ev["gold_elig"])
        gold.append(dict(fam=fam, ix=ix, prm=p, name=RUN.vname(fam, p), all=tr, base=base))
    rba = []
    for fam, ix, p in G.rba17_versions():
        tr, m, base = G.rba17_alldays(ka, fam, p, ev["asx_elig"])
        rba.append(dict(fam=fam, ix=ix, prm=p, name=RUN.vname(fam, p), all=tr, base=base))
    us = {}
    prm = {"E": 30, "X": "next10:00", "T": "none"}
    for key in RUN.US:
        k = RUN.mkt(key)
        us[key] = I7.i17_alldays(k, "R", prm)
    z = dict(ev=ev, gold=gold, rba=rba, us=us)
    pickle.dump(z, open(f, "wb"))
    return z


def ev_days17(v, ev, leg):
    if leg == "gold":
        return ev["gold_ev"]
    d = ev["asx_ev"]
    if v["fam"] == "P":
        d = d[lm("ASX").dates[d] >= np.datetime64("2024-02-01")]
    return d


def sub(tr, days):
    return tr[np.isin(tr.dE.to_numpy().astype(int), days)].reset_index(drop=True)


def step_i17():
    z = legs17()
    ev = z["ev"]
    folder = R.OUT / "i17_cb_overshoot"
    out = ["# Idea 17 gold FOMC leg, RBA leg and the pooled book", "", tv_note(), ""]
    picks = {}
    for leg, key, vs in (("gold", "GOLD", z["gold"]), ("rba", "ASX", z["rba"])):
        k = lm(key)
        rows = []
        for j, v in enumerate(vs):
            tr = sub(v["all"], ev_days17(v, ev, leg))
            v["tr"] = tr
            runs = {key: (k.dates, tr, I7.gross_from_contrib(tr, len(k.dn)))}
            v["runs"] = runs
            rows.append(RUN.eval_row(runs, {"j": j, "fam": v["fam"] if v["fam"] != "P" else "P", "ix": v["ix"],
                                            "name": v["name"], "candidate": v["fam"] != "P"}))
        df = pd.DataFrame(rows)
        df, pick = R.robust_pick(df, f"{key}_p1", f"{key}_n_p1", 10)
        picks[leg] = pick
        df.drop(columns=["ix"]).to_csv(folder / f"all_versions_{leg}.csv", index=False)
        R.log_trials(f"17 CB overshoot - {leg} leg", [v["name"] for v in vs], WIN_G if key == "GOLD" else WIN_A)
        evd = ev["gold_ev"] if leg == "gold" else ev["asx_ev"]
        base = vs[0]["base"]
        skipped_days = np.r_[evd[~base[evd]]]
        allev = ev["pc"] if leg == "gold" else ev["rba"]
        missing = allev[~np.isin(allev, k.dates)]
        sk = pd.Series(np.r_[years_of(k.dates[skipped_days]), years_of(missing)]).value_counts().sort_index()
        pk = df.iloc[pick]
        out += [f"## {leg} leg ({R.MK[key]['name']})",
                f"- events: {len(allev)}; not in the day table {len(missing)}; window too thin / bars missing "
                f"{len(skipped_days)}; skipped per year {json.dumps({int(a): int(b) for a, b in sk.items()})}",
                f"- positive versions (real cost): {json.dumps(pos_counts(df, key))}",
                f"- p1 pick: {pk['name']} (robust {pk['robust']:.2f}; p1 trades {int(pk[key + '_n_p1'])})", "",
                R.md(df[["name", "robust", f"{key}_p1", f"{key}_p2", f"{key}_p3", f"{key}_all", f"{key}_n_p1",
                         f"{key}_n_p2", f"{key}_n_p3"]]), ""]
        v = vs[pick]
        d, tr, g = v["runs"][key]
        pn = R.net(g, tr, key, cost="real")
        out += [RUN.full_md(v["runs"], f"{leg} pick {v['name']}", {key: bh(key)}).replace("# ", "### ", 1),
                f"- per-year Sharpe (real): {json.dumps(per_year_sharpe(d, pn))}",
                f"- per-year trades: {json.dumps(pd.Series(years_of(d[tr.dE.astype(int)])).value_counts().sort_index().to_dict())}", ""]
        t = tr.copy(); t["entry_date"] = d[t.dE.astype(int)]; t["usd"] = R.usd(tr, key)
        t.to_csv(folder / f"trades_pick_{leg}.csv", index=False)
        print(leg, pk["name"], {c: round(pk[c], 2) for c in (f"{key}_p1", f"{key}_p2", f"{key}_p3", "robust")})
    # book
    us = pickle.load(open(SCR / "us17.pkl", "rb"))
    runs = dict(us)
    runs["GOLD"] = z["gold"][picks["gold"]]["runs"]["GOLD"]
    runs["ASX"] = z["rba"][picks["rba"]]["runs"]["ASX"]
    md = RUN.full_md(runs, "Book: US leg (MES + MNQ, round-7 rule) + gold pick + RBA pick",
                     {"ES": RUN.buy_hold("ES"), "NQ": RUN.buy_hold("NQ"), "GOLD": bh("GOLD"), "ASX": bh("ASX")})
    ser = {k: (d, R.net(g, tr, k, cost="real")) for k, (d, tr, g) in runs.items()}
    bd, bp = R.pool(ser)
    md += f"\n- book per-year Sharpe (real): {json.dumps(per_year_sharpe(bd, bp))}\n"
    md += f"- book trades per period: {json.dumps({n: sum(R.counts(d, tr)[n] for d, tr, g in runs.values()) for n in ('p1', 'p2', 'p3', 'all')})}\n"
    out += [md.replace("# Book", "## Book"), ""]
    R.log_trials("17 CB overshoot - pooled book", ["book US+gold pick+RBA pick"], "NQ/ES+GOLD+ASX Dec2012-Dec2025")
    (folder / "full.md").write_text("\n".join(out))
    pickle.dump({"picks": picks}, open(SCR / "i17_picks.pkl", "wb"))
    print("book", {n: round(v, 2) for n, v in R.sharpes(bd, bp).items()})


def _leg_pnl(tr, sel_days, key, n):
    t = tr[np.isin(tr.dE.to_numpy().astype(int), sel_days)]
    return net_pnl(t, key, n)


def step_luck17(nd=1000, seed=17):
    z = legs17()
    ev = z["ev"]
    picks = pickle.load(open(SCR / "i17_picks.pkl", "rb"))["picks"]
    kg, ka = lm("GOLD"), lm("ASX")
    kes, knq = RUN.mkt("ES"), RUN.mkt("NQ")
    rng = np.random.default_rng(seed)
    # pools and counts
    g_base = z["gold"][0]["base"]
    g_ev = ev["gold_ev"][g_base[ev["gold_ev"]]]
    g_pool = np.flatnonzero(ev["gold_elig"] & g_base)
    a_base = z["rba"][0]["base"]
    a_ev = ev["asx_ev"][a_base[ev["asx_ev"]]]
    a_pool = np.flatnonzero(ev["asx_elig"] & a_base)
    p_base = z["rba"][-1]["base"]
    p_ev = ev_days17(z["rba"][-1], ev, "rba")
    p_ev = p_ev[p_base[p_ev]]
    p_pool = np.flatnonzero(ev["asx_elig"] & p_base & (ka.dates >= np.datetime64("2024-02-01")))
    evny = np.union1d(C.fomc_days(), np.union1d(C.release_days("CPI"), C.release_days("NFP")))
    us_ev = {}; us_pool = {}
    for key, k in (("ES", kes), ("NQ", knq)):
        pcd = K.day_index(k.dates, ev["pc"]); pcd = pcd[~k.half[pcd]]
        us_ev[key] = pcd
        us_pool[key] = np.flatnonzero(~np.isin(k.dates, evny) & ~k.half)
    # common NY pool for both US markets (the same dates for MES and MNQ)
    ny_pool = np.intersect1d(kes.dates[us_pool["ES"]], knq.dates[us_pool["NQ"]])
    ny_cnt = K.year_counts(kes.dates[us_ev["ES"]])

    def cnt(k, d):
        return K.year_counts(k.dates[d])
    cg, ca, cp = cnt(kg, g_ev), cnt(ka, a_ev), cnt(ka, p_ev)
    alld = np.unique(np.concatenate([kes.dates, knq.dates, kg.dates, ka.dates]))
    pos = {"ES": np.searchsorted(alld, kes.dates), "NQ": np.searchsorted(alld, knq.dates),
           "GOLD": np.searchsorted(alld, kg.dates), "ASX": np.searchsorted(alld, ka.dates)}
    m23 = R.mask(alld, "p23"); mall = R.mask(alld, "all")
    md23 = {"GOLD": R.mask(kg.dates, "p23"), "ASX": R.mask(ka.dates, "p23")}
    mdal = {"GOLD": R.mask(kg.dates, "all"), "ASX": R.mask(ka.dates, "all")}

    def sh(x, msk):
        return lc.sharpe(x[msk])

    def leg_all(vs, key, k, days_main, days_p=None):
        out = []
        for v in vs:
            d = days_p if v["fam"] == "P" else days_main
            out.append(_leg_pnl(v["all"], d, key, len(k.dn)))
        return out

    def book_stats(us_days, gd, ad, pd_):
        U = np.zeros(len(alld))
        for key, k in (("ES", kes), ("NQ", knq)):
            dd = K.day_index(k.dates, us_days)
            U[pos[key]] += _leg_pnl(z["us"][key], dd, key, len(k.dn))
        gl = leg_all(z["gold"], "GOLD", kg, gd)
        al = leg_all(z["rba"], "ASX", ka, ad, pd_)
        Gm = np.zeros((len(gl), len(alld))); Am = np.zeros((len(al), len(alld)))
        for i, x in enumerate(gl):
            Gm[i, pos["GOLD"]] = x
        for i, x in enumerate(al):
            Am[i, pos["ASX"]] = x
        B = (U[None, None, :] + Gm[:, None, :] + Am[None, :, :]) / 4.0
        def shm(X, msk):
            Y = X[..., msk]
            s = Y.std(axis=-1, ddof=1)
            return np.where(s > 0, Y.mean(axis=-1) / np.where(s > 0, s, 1) * np.sqrt(252), 0.0)
        gs = np.array([[sh(x, md23["GOLD"]), sh(x, mdal["GOLD"])] for x in gl])
        as_ = np.array([[sh(x, md23["ASX"]), sh(x, mdal["ASX"])] for x in al])
        return gs, as_, shm(B, m23), shm(B, mall)

    real = book_stats(ev["pc"], g_ev, a_ev, p_ev)
    t0 = time.time()
    sims = {"g23": [], "gal": [], "a23": [], "aal": [], "b23": [], "bal": []}
    for s_ in range(nd):
        usd_ = K.draw_dates(rng, ny_pool, ny_cnt)
        gd = K.day_index(kg.dates, K.draw_dates(rng, kg.dates[g_pool], cg))
        ad = K.day_index(ka.dates, K.draw_dates(rng, ka.dates[a_pool], ca))
        pd_ = K.day_index(ka.dates, K.draw_dates(rng, ka.dates[p_pool], cp))
        gs, as_, b23, bal = book_stats(usd_, gd, ad, pd_)
        sims["g23"].append(gs[:, 0]); sims["gal"].append(gs[:, 1])
        sims["a23"].append(as_[:, 0]); sims["aal"].append(as_[:, 1])
        sims["b23"].append(b23.ravel()); sims["bal"].append(bal.ravel())
        if s_ % 100 == 99:
            print(s_ + 1, f"{time.time() - t0:.0f}s", flush=True)
    S = {k: np.array(v) for k, v in sims.items()}
    gp, ap = picks["gold"], picks["rba"]
    res = {}
    for nm, (rr, s23, sal, pk, vs) in {"gold": (real[0], S["g23"], S["gal"], gp, z["gold"]),
                                       "rba": (real[1], S["a23"], S["aal"], ap, z["rba"])}.items():
        res[nm] = RUN.finish([{"name": v["name"]} for v in vs], pk, rr, s23, sal,
                             "placebo dates (random non-event days, same count a year)")
    nb = len(z["rba"])
    bi = gp * nb + ap
    rb = np.c_[real[2].ravel(), real[3].ravel()]
    res["book"] = RUN.finish([{"name": f"{z['gold'][i // nb]['name']} + {z['rba'][i % nb]['name']}"}
                              for i in range(len(rb))], bi, rb, S["b23"], S["bal"],
                             "placebo dates, all legs re-drawn together; family-wise over 8 x 10 books")
    res["draws_note"] = {"gold_events": int(len(g_ev)), "rba_events": int(len(a_ev)), "press_conf_rba": int(len(p_ev)),
                         "us_events": int(len(us_ev["ES"]))}
    print(json.dumps(res, indent=1))
    json.dump(res, open(R.OUT / "i17_cb_overshoot" / "luck_summary.json", "w"), indent=1)


# ================================================================== idea 19 gold calendar
def festivals(old=False):
    if not old:
        return {"all": C.festival_dates("all"), "asian": C.festival_dates("asian")}
    o = {"lunar": ["2004-01-22", "2005-02-09", "2006-01-29", "2007-02-18", "2008-02-07", "2009-01-26", "2010-02-14",
                   "2011-02-03", "2012-01-23"],
         "diwali": ["2004-11-12", "2005-11-01", "2006-10-21", "2007-11-09", "2008-10-28", "2009-10-17", "2010-11-05",
                    "2011-10-26", "2012-11-13"],
         "eid": ["2004-11-14", "2005-11-03", "2006-10-23", "2007-10-13", "2008-10-01", "2009-09-20", "2010-09-10",
                 "2011-08-30", "2012-08-19"],
         "christmas": [f"{y}-12-25" for y in range(2004, 2013)]}
    asian = np.sort(np.array(o["lunar"] + o["diwali"] + o["eid"], "datetime64[D]"))
    alls = np.sort(np.r_[asian, np.array(o["christmas"], "datetime64[D]")])
    return {"all": alls, "asian": asian}


def tables19():
    k = lm("GOLD")
    Dc = k.daily("day")
    ps, iS = k.price_before(np.arange(len(k.dn)), 1330)
    ok = iS >= 0
    Ds = K.Daily(k.dates[ok], ps[ok], ps[ok], ps[ok], ps[ok], atr=np.full(ok.sum(), np.nan), dn=k.dn[ok])
    return Dc, Ds


def run19v(Dc, Ds, fam, prm, a=None, old=False):
    D = Ds if (fam == "a" and prm["clock"] == "settle") else Dc
    og = C.comex_og_expiry(2003 if old else 2012, 2026)
    tr, g = G.run19(D, fam, prm, festivals(old), og, a=a)
    return D, tr, g


def step_i19():
    Dc, Ds = tables19()
    vers = G.i19_versions()
    rows, store = [], []
    for j, (fam, ix, p) in enumerate(vers):
        D, tr, g = run19v(Dc, Ds, fam, p)
        runs = {"GOLD": (D.dates, tr, g)}
        rows.append(RUN.eval_row(runs, {"j": j, "fam": fam, "ix": ix, "name": RUN.vname("19" + fam, p),
                                        "candidate": True}))
        store.append(dict(fam=fam, ix=ix, prm=p, name=RUN.vname("19" + fam, p), runs=runs))
    df = pd.DataFrame(rows)
    picks = {}
    for fam in ("a", "b", "c"):
        sub_ = df[df.fam == fam]
        s2, pk = R.robust_pick(sub_, "GOLD_p1", "GOLD_n_p1", 20)
        if pk is None:                                        # 19b: fewer than 20 p1 trades -> >= 10 (stated)
            s2, pk = R.robust_pick(sub_, "GOLD_p1", "GOLD_n_p1", 10)
        df.loc[sub_.index, "robust"] = s2.robust.to_numpy()
        picks[fam] = int(sub_.index[pk])
    folder = R.OUT / "i19_gold_calendar"
    df.drop(columns=["ix"]).to_csv(folder / "all_versions.csv", index=False)
    R.log_trials("19 gold calendar sweep", [v["name"] for v in store], WIN_G)
    pickle.dump({"vers": store, "df": df, "picks": picks}, open(SCR / "i19.pkl", "wb"))
    out = ["# Idea 19 gold calendar sweep", "", tv_note(), "",
           f"positive versions (real cost): {json.dumps(pos_counts(df, 'GOLD'))}", "",
           R.md(df[["name", "robust", "GOLD_p1", "GOLD_p2", "GOLD_p3", "GOLD_all", "GOLD_pct02_p2", "GOLD_pct02_p3",
                    "GOLD_n_p1", "GOLD_n_p2", "GOLD_n_p3"]]), ""]
    for fam, pk in picks.items():
        v = store[pk]
        d, tr, g = v["runs"]["GOLD"]
        pn = R.net(g, tr, "GOLD", cost="real")
        out += [RUN.full_md(v["runs"], f"19{fam} pick {v['name']}", {"GOLD": bh("GOLD")}).replace("# ", "## ", 1),
                f"- per-year Sharpe (real): {json.dumps(per_year_sharpe(d, pn))}",
                f"- mean net % a trade: {R.trade_pct(tr, 'GOLD').mean():.3f}", ""]
        t = tr.copy(); t["entry_date"] = d[t.dE.astype(int)]; t["exit_date"] = d[t.dX.astype(int)]
        t["usd"] = R.usd(tr, "GOLD")
        t.to_csv(folder / f"trades_pick_19{fam}.csv", index=False)
        print(fam, v["name"], {c: round(df.loc[pk, c], 2) for c in ("GOLD_p1", "GOLD_p2", "GOLD_p3", "robust")})
    # overlap 19a pick vs 19c pick (shared held days)
    def held(v):
        d, tr, g = v["runs"]["GOLD"]
        return set(np.concatenate([d[int(a) + 1:int(b) + 1] for a, b in zip(tr.dE, tr.dX)]).tolist()) if len(tr) else set()
    ha, hc = held(store[picks["a"]]), held(store[picks["c"]])
    out.append(f"Overlap: 19a pick and 19c pick share {len(ha & hc)} held days (19a {len(ha)}, 19c {len(hc)}).")
    (folder / "full.md").write_text("\n".join(out))


def step_gate19():
    d = pd.read_csv(RUN.data7.YAHOO / "GLD.csv")
    d["date"] = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    d = d[(d.date <= np.datetime64("2012-11-30"))].dropna(subset=["close"])
    D = K.Daily(d.date.values, d.open.values, d.high.values, d.low.values, d.close.values)
    z = pickle.load(open(SCR / "i19.pkl", "rb"))
    rows = []
    for v in z["vers"]:
        _, tr, g = run19v(D, D, v["fam"], v["prm"], old=True)
        cost = 0.324 / (10 * tr.ep.to_numpy()) * 100 if len(tr) else np.zeros(0)
        pn = g - np.bincount(tr.dX.astype(int), cost, len(g)) if len(tr) else g
        gross = tr.side * (tr.xp / tr.ep - 1) * 100
        nt = (gross - cost).to_numpy() if len(tr) else np.zeros(0)
        rows.append({"name": v["name"], "pick": v["name"] in [z["vers"][p]["name"] for p in z["picks"].values()],
                     "trades": len(tr), "sharpe": lc.sharpe(pn), "sum_net_pct": float(nt.sum()),
                     "mean_net_pct": float(nt.mean()) if len(nt) else np.nan,
                     "win": float((nt > 0).mean()) if len(nt) else np.nan})
    df = pd.DataFrame(rows)
    df.to_csv(R.OUT / "i19_gold_calendar" / "gate_all_versions.csv", index=False)
    R.log_trials("19 gold calendar GATE GLD", list(df.name), "gate GLD daily Nov2004-Nov2012")
    print(df.to_string())


def step_luck19(nd=1000, seed=19):
    z = pickle.load(open(SCR / "i19.pkl", "rb"))
    Dc, Ds = tables19()
    vers = z["vers"]
    real = []
    info = []
    for v in vers:
        D, tr, g = run19v(Dc, Ds, v["fam"], v["prm"])
        pn = R.net(g, tr, "GOLD", cost="real")
        real.append((lc.sharpe(pn[R.mask(D.dates, "p23")]), lc.sharpe(pn[R.mask(D.dates, "all")])))
        a0, side, H = G.i19_plan(v["fam"], v["prm"], D.dates, festivals(), C.comex_og_expiry(2012, 2026))
        a_real = tr.dE.to_numpy().astype(int)
        pool = np.setdiff1d(np.arange(1, len(D) - H - 1), a_real)
        info.append(dict(D=D, H=H, cnt=K.year_counts(D.dates[a_real]), pool=D.dates[pool], ntr=len(tr)))
    real = np.array(real)
    rng = np.random.default_rng(seed)
    sims = np.zeros((nd, len(vers))); sims_a = np.zeros((nd, len(vers)))
    base_mean = np.zeros((nd, len(vers)))
    for s_ in range(nd):
        for j, v in enumerate(vers):
            D = info[j]["D"]
            a = K.day_index(D.dates, K.draw_dates(rng, info[j]["pool"], info[j]["cnt"]))
            _, tr, g = run19v(Dc, Ds, v["fam"], v["prm"], a=a)
            pn = R.net(g, tr, "GOLD", cost="real")
            sims[s_, j] = lc.sharpe(pn[R.mask(D.dates, "p23")]); sims_a[s_, j] = lc.sharpe(pn[R.mask(D.dates, "all")])
            base_mean[s_, j] = R.trade_pct(tr, "GOLD").mean() if len(tr) else np.nan
    res = {}
    for fam, pk in z["picks"].items():
        res[fam] = RUN.finish([{"name": v["name"]} for v in vers], pk, real, sims, sims_a,
                              "placebo dates (random start days, same count a year, same hold), family-wise over 12")
    res["random_baseline"] = [{"name": v["name"], "real_all": round(float(real[j, 1]), 3),
                               "random_all_mean": round(float(sims_a[:, j].mean()), 3),
                               "random_mean_net_pct_trade": round(float(np.nanmean(base_mean[:, j])), 4),
                               "real_mean_net_pct_trade": round(float(R.trade_pct(*_tr19(Dc, Ds, v)).mean()), 4)}
                              for j, v in enumerate(vers)]
    print(json.dumps(res, indent=1))
    json.dump(res, open(R.OUT / "i19_gold_calendar" / "luck_summary.json", "w"), indent=1)


def _tr19(Dc, Ds, v):
    _, tr, g = run19v(Dc, Ds, v["fam"], v["prm"])
    return tr, "GOLD"


# ================================================================== idea 20 settle momentum
C20 = [0.0, 1.0, 1.5]


def i20_fast(c, i13, iS, sprev_i, cthr, ndays, cost_pts):
    """Daily net % pnl of idea 20 from closes c and fixed bar indices (same-day trades)."""
    ok = (i13 >= 0) & (iS > i13) & (sprev_i >= 0)
    s = np.full(ndays, np.nan)
    s[ok] = c[i13[ok]] / c[sprev_i[ok]] - 1
    sd = G.sigma_prior(s, np.isfinite(s))
    tr_ok = np.isfinite(s) & (s != 0)
    if cthr > 0:
        tr_ok &= np.isfinite(sd) & (np.abs(s) >= cthr * np.where(np.isfinite(sd), sd, 0))
    pn = np.zeros(ndays)
    j = np.flatnonzero(tr_ok)
    ep = c[i13[j]]
    pn[j] = np.sign(s[j]) * (c[iS[j]] / ep - 1) * 100 - cost_pts / ep * 100
    return pn, len(j)


def idx20(k):
    d = np.arange(len(k.dn))
    i13 = k.before(d, 1300)
    iS = k.before(d, 1330)
    sprev = np.r_[-1, iS[:-1]]
    return i13, iS, sprev


def step_i20():
    k = lm("GOLD")
    sig = G.i20_signal(k)
    rows, store = [], []
    for j, c in enumerate(C20):
        tr = G.i20_trades(k, c, sig)
        runs = {"GOLD": (k.dates, tr, I7.gross_from_contrib(tr, len(k.dn)))}
        rows.append(RUN.eval_row(runs, {"j": j, "fam": "S", "ix": (j,), "name": f"20:c={c}", "candidate": c > 0}))
        store.append(dict(name=f"20:c={c}", c=c, runs=runs))
    df = pd.DataFrame(rows)
    df, pick = R.robust_pick(df, "GOLD_p1", "GOLD_n_p1", 20)
    cand = df[df.candidate.astype(bool)]
    top = cand[np.isclose(cand.robust, cand.robust.max())]
    pick = int(top.GOLD_p1.idxmax())                              # tie-break by own p1 Sharpe (addendum)
    i13, iS, sprev = idx20(k)
    pn, _ = i20_fast(k.c, i13, iS, sprev, store[pick]["c"], len(k.dn), R.MK["GOLD"]["cost"])
    d, tr, g = store[pick]["runs"]["GOLD"]
    assert np.allclose(pn, R.net(g, tr, "GOLD", cost="real")), "fast path != trades path"
    folder = R.OUT / "i20_gold_settle_momentum"
    df.drop(columns=["ix"]).to_csv(folder / "all_versions.csv", index=False)
    R.log_trials("20 gold settle momentum", list(df.name), WIN_G)
    pickle.dump({"df": df, "pick": pick, "store": store}, open(SCR / "i20.pkl", "wb"))
    pkr = df.iloc[pick]
    out = ["# Idea 20 gold settlement-window momentum", "", tv_note(), "",
           f"positive versions (real cost): {json.dumps(pos_counts(df, 'GOLD'))}", "",
           R.md(df[["name", "robust", "GOLD_p1", "GOLD_p2", "GOLD_p3", "GOLD_all", "GOLD_n_p1", "GOLD_n_p2",
                    "GOLD_n_p3"]]), "", f"p1 pick: {pkr['name']}", ""]
    for v in store:
        d, tr, g = v["runs"]["GOLD"]
        gross = (tr.side * (tr.xp / tr.ep - 1) * 100)
        out.append(f"- {v['name']}: {len(tr)} trades, mean gross {gross.mean():.4f}% vs cost "
                   f"{(R.MK['GOLD']['cost'] / tr.ep * 100).mean():.4f}% a trade; gross Sharpe all "
                   f"{lc.sharpe(g):.2f}")
    out.append("")
    v = store[pick]
    d, tr, g = v["runs"]["GOLD"]
    out += [RUN.full_md(v["runs"], f"pick {v['name']}", {"GOLD": bh("GOLD")}).replace("# ", "## ", 1),
            f"- per-year Sharpe (real): {json.dumps(per_year_sharpe(d, R.net(g, tr, 'GOLD', cost='real')))}"]
    (folder / "full.md").write_text("\n".join(out))
    print(df[["name", "robust", "GOLD_p1", "GOLD_p2", "GOLD_p3", "GOLD_n_all"]].to_string())


def step_luck20(nd=200, seed=20):
    z = pickle.load(open(SCR / "i20.pkl", "rb"))
    k = lm("GOLD")
    i13, iS, sprev = idx20(k)
    m23 = R.mask(k.dates, "p23"); mall = R.mask(k.dates, "all")
    cost = R.MK["GOLD"]["cost"]

    def stats(c):
        out = []
        for cc in C20:
            pn, _ = i20_fast(c, i13, iS, sprev, cc, len(k.dn), cost)
            out.append((lc.sharpe(pn[m23]), lc.sharpe(pn[mall])))
        return np.array(out)

    real = stats(k.c)
    loc = pd.DatetimeIndex(k.t.astype("int64") * 60_000_000_000).tz_localize("UTC").tz_convert(k.tz)
    slot = (loc.hour * 60 + loc.minute).to_numpy()
    rng = np.random.default_rng(seed)
    sims = np.zeros((nd, len(C20))); sims_a = np.zeros((nd, len(C20)))
    t0 = time.time()
    for s_ in range(nd):
        o2, h2, l2, c2 = lc.slot_shuffle(k.o, k.h, k.l, k.c, k.bar_day, slot, 1, rng)
        c2 = np.round(c2 / 0.1) * 0.1
        st = stats(c2)
        sims[s_], sims_a[s_] = st[:, 0], st[:, 1]
        if s_ % 50 == 49:
            print(s_ + 1, f"{time.time() - t0:.0f}s", flush=True)
    res = RUN.finish([{"name": f"20:c={c}"} for c in C20], z["pick"], real, sims, sims_a,
                     "slot shuffle of gold minutes (New York minute of day), family-wise over 3")
    print(json.dumps(res, indent=1))
    json.dump(res, open(R.OUT / "i20_gold_settle_momentum" / "luck_summary.json", "w"), indent=1)


# ================================================================== idea 21 London fix short
def step_i21():
    k = lm("GOLD")
    vers = G.i21_versions()
    rows, store = [], []
    cut = np.datetime64("2015-03-20")
    split = []
    for j, (fam, ix, p) in enumerate(vers):
        tr = G.i21_trades(k, p)
        g = I7.gross_from_contrib(tr, len(k.dn))
        runs = {"GOLD": (k.dates, tr, g)}
        rows.append(RUN.eval_row(runs, {"j": j, "fam": fam, "ix": ix, "name": RUN.vname("21", p), "candidate": True}))
        store.append(dict(prm=p, name=RUN.vname("21", p), runs=runs))
        pn = R.net(g, tr, "GOLD", cost="real")
        gp = tr.side * (tr.xp / tr.ep - 1) * 100
        td = k.dates[tr.dE.astype(int)]
        split.append({"name": RUN.vname("21", p),
                      "pre_sharpe_real": lc.sharpe(pn[k.dates < cut]), "post_sharpe_real": lc.sharpe(pn[k.dates >= cut]),
                      "pre_gross_bp": gp[td < cut].mean() * 100, "post_gross_bp": gp[td >= cut].mean() * 100,
                      "pre_trades": int((td < cut).sum()), "post_trades": int((td >= cut).sum()),
                      "pre_win": float((gp[td < cut] > 0).mean()), "post_win": float((gp[td >= cut] > 0).mean())})
    df = pd.DataFrame(rows)
    df, pick = R.robust_pick(df, "GOLD_p1", "GOLD_n_p1", 20)
    folder = R.OUT / "i21_gold_fix_short"
    df.drop(columns=["ix"]).to_csv(folder / "all_versions.csv", index=False)
    R.log_trials("21 gold London-fix short", list(df.name), WIN_G)
    pickle.dump({"df": df, "pick": pick, "store": store}, open(SCR / "i21.pkl", "wb"))
    sp = pd.DataFrame(split)
    out = ["# Idea 21 short gold before the London fixes", "", tv_note(), "",
           f"positive versions (real cost): {json.dumps(pos_counts(df, 'GOLD'))}", "",
           R.md(df[["name", "robust", "GOLD_p1", "GOLD_p2", "GOLD_p3", "GOLD_all", "GOLD_n_p1", "GOLD_n_p2",
                    "GOLD_n_p3"]]), "", "## Before / after the 20 Mar 2015 ICE auction (gross basis points a trade)",
           R.md(sp, 3), "", f"p1 pick: {df.iloc[pick]['name']}", ""]
    v = store[pick]
    d, tr, g = v["runs"]["GOLD"]
    out += [RUN.full_md(v["runs"], f"pick {v['name']}", {"GOLD": bh("GOLD")}).replace("# ", "## ", 1),
            f"- per-year Sharpe (real): {json.dumps(per_year_sharpe(d, R.net(g, tr, 'GOLD', cost='real')))}"]
    (folder / "full.md").write_text("\n".join(out))
    print(df[["name", "robust", "GOLD_p1", "GOLD_p2", "GOLD_p3", "GOLD_n_all"]].to_string())
    print(sp.to_string())


def step_luck21():
    z = pickle.load(open(SCR / "i21.pkl", "rb"))
    k = lm("GOLD")
    vers = G.i21_versions()
    m23 = R.mask(k.dates, "p23"); mall = R.mask(k.dates, "all")

    def st(tr):
        pn = net_pnl(tr, "GOLD", len(k.dn))
        return lc.sharpe(pn[m23]), lc.sharpe(pn[mall])

    real = np.array([st(G.i21_trades(k, p)) for _, _, p in vers])
    pairs = G.placebo_pairs()
    sims = np.zeros((len(pairs), len(vers))); sims_a = np.zeros((len(pairs), len(vers)))
    for i, (a, b) in enumerate(pairs):
        for j, (_, _, p) in enumerate(vers):
            sims[i, j], sims_a[i, j] = st(G.i21_trades(k, p, starts={"AM": a, "PM": b}))
    res = RUN.finish([{"name": RUN.vname("21", p)} for _, _, p in vers], z["pick"], real, sims, sims_a,
                     "placebo clock windows (136 ordered pairs of other half-hour starts), family-wise over 6")
    print(json.dumps(res, indent=1))
    json.dump(res, open(R.OUT / "i21_gold_fix_short" / "luck_summary.json", "w"), indent=1)


# ================================================================== random walk (gold / ASX simulators)
def step_rw2(seeds=range(1, 6)):
    import d2lib
    rows = []
    for seed in seeds:
        m = lc.random_walk_bars(700, seed=seed, start="2013-01-07", session="24h", price0=1500.0)
        kg = M.LMkt(m, "GOLD")
        el = np.ones(len(kg), bool)
        for fam, ix, p in G.gold17_versions():
            tr, _, _ = G.gold17_alldays(kg, p, el)
            rows.append(_rw_row(17, seed, "gold:" + RUN.vname(fam, p), tr, kg))
        for c in C20:
            rows.append(_rw_row(20, seed, f"20:c={c}", G.i20_trades(kg, c), kg))
        for fam, ix, p in G.i21_versions():
            rows.append(_rw_row(21, seed, RUN.vname("21", p), G.i21_trades(kg, p), kg))
        ma = lc.random_walk_bars(700, seed=100 + seed, start="2013-01-07", session="24h", price0=5000.0)
        ka = M.LMkt(ma, "ASX")
        ela = np.ones(len(ka), bool)
        for fam, ix, p in G.rba17_versions():
            tr, _, _ = G.rba17_alldays(ka, fam, p, ela)
            rows.append(_rw_row(17, seed, "rba:" + RUN.vname(fam, p), tr, ka))
        # daily rules (16 gold / SPI style holds and 19) on a random daily walk
        w = d2lib.random_walk_daily(3300, seed, start="2012-12-03")
        D = K.Daily(w.dates, w.o, w.h, w.l, w.c)
        for fam, ix, p in G.i19_versions():
            tr, g = G.run19(D, fam, p, festivals(), C.comex_og_expiry(2012, 2026))
            rows.append({"idea": 19, "seed": seed, "name": RUN.vname("19" + fam, p), "trades": len(tr),
                         "mean_gross_pct": float((tr.side * (tr.xp / tr.ep - 1) * 100).mean()),
                         "sharpe_gross": lc.sharpe(g)})
        s, z = C.yield_signal(D.dates)
        fomc = K.day_index(D.dates, C.fomc_days())
        for fam, ix, p in RUN.i16_versions():
            if fam == "B":
                continue
            side = K.i16_side("A", p, s[fomc], z[fomc], np.zeros(len(fomc)))
            tr, g = K.hold_trades(D, fomc, side, p["H"] - 1, p["stop"], ep=D.o[fomc], ph=D.h[fomc], pl=D.l[fomc])
            rows.append({"idea": 16, "seed": seed, "name": "SPI-style:" + RUN.vname(fam, p), "trades": len(tr),
                         "mean_gross_pct": float((tr.side * (tr.xp / tr.ep - 1) * 100).mean()) if len(tr) else np.nan,
                         "sharpe_gross": lc.sharpe(g)})
    df = pd.DataFrame(rows)
    df.to_csv(R.OUT / "random_walk_gold_asx.csv", index=False)
    summ = df.groupby("idea").agg(versions=("name", "nunique"), mean_trade_pct=("mean_gross_pct", "mean"),
                                  mean_sharpe=("sharpe_gross", "mean"), sd_sharpe=("sharpe_gross", "std"))
    summ.to_csv(R.OUT / "random_walk_gold_asx_summary.csv")
    print(summ)


def _rw_row(idea, seed, name, tr, k):
    g = I7.gross_from_contrib(tr, len(k.dn))
    return {"idea": idea, "seed": seed, "name": name, "trades": len(tr),
            "mean_gross_pct": float((tr.side * (tr.xp / tr.ep - 1) * 100).mean()) if len(tr) else np.nan,
            "sharpe_gross": lc.sharpe(g)}


def step_extras(idea):
    if idea == 17:
        z = legs17()
        picks = pickle.load(open(SCR / "i17_picks.pkl", "rb"))["picks"]
        us = pickle.load(open(SCR / "us17.pkl", "rb"))
        runs = dict(us)
        runs["GOLD"] = (lm("GOLD").dates, sub(z["gold"][picks["gold"]]["all"], z["ev"]["gold_ev"]), None)
        runs["ASX"] = (lm("ASX").dates, sub(z["rba"][picks["rba"]]["all"], z["ev"]["asx_ev"]), None)
        runs = {k: (d, tr, I7.gross_from_contrib(tr, len(d)) if g is None else g) for k, (d, tr, g) in runs.items()}
        f = R.OUT / "i17_cb_overshoot"
        sd = pd.DataFrame({"all": np.r_[pd.read_csv(f / "all_versions_gold.csv").GOLD_all,
                                        pd.read_csv(f / "all_versions_rba.csv").ASX_all]})
        out = extras(runs, 1 + len(z["gold"]) + len(z["rba"]), df_col="all", df=sd)
        folder = "i17_cb_overshoot"
    elif idea == 19:
        z = pickle.load(open(SCR / "i19.pkl", "rb"))
        out = {}
        for fam, pk in z["picks"].items():
            out[fam] = extras(z["vers"][pk]["runs"], len(z["vers"]), df_col="GOLD_all", df=z["df"])
        folder = "i19_gold_calendar"
    else:
        z = pickle.load(open(SCR / f"i{idea}.pkl", "rb"))
        out = extras(z["store"][z["pick"]]["runs"], len(z["df"]), df_col="GOLD_all", df=z["df"])
        folder = {20: "i20_gold_settle_momentum", 21: "i21_gold_fix_short"}[idea]
    print(json.dumps(out, indent=1, default=float))
    json.dump(out, open(R.OUT / folder / "luck_extras.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    step = sys.argv[1]
    arg = int(sys.argv[2]) if len(sys.argv) > 2 else None
    fn = {"build": lambda: [print(k, len(lm(k))) for k in ("GOLD", "ASX")], "i16gx": step_i16gx, "i17": step_i17,
          "luck17": lambda: step_luck17(arg or 1000), "i19": step_i19, "gate19": step_gate19,
          "luck19": lambda: step_luck19(arg or 1000), "i20": step_i20, "luck20": lambda: step_luck20(arg or 200),
          "i21": step_i21, "luck21": step_luck21, "rw2": step_rw2, "extras": lambda: step_extras(arg)}[step]
    fn()
