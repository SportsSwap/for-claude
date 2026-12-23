"""R8-T4 runner (US parts). From pa_lab:
LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round8/t4/r8t4_run.py <step>
steps: cache | i16 | gate16 | luck16 [n] | i18 | luck18 [n] | us17 | rw
"""
import json
import os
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
import r8t4_rep as R  # noqa: E402
import r7t3_data as data7  # noqa: E402
import r7t3_ideas as I7  # noqa: E402
import lab_checks as lc  # noqa: E402

SCR = Path(os.environ.get("R8T4_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r8t4"))
SCR.mkdir(parents=True, exist_ok=True)
US = ("ES", "NQ")
_CTX = {}
WIN = "p1-p3 Dec2012-Dec2025"


# ------------------------------------------------------------------ markets
def mkt(key):
    if key not in _CTX:
        f = SCR / f"mkt_{key}.pkl"
        if not f.exists():
            k = data7.load_market(key)
            with open(f, "wb") as fh:
                pickle.dump(k, fh)
        with open(f, "rb") as fh:
            _CTX[key] = pickle.load(fh)
    return _CTX[key]


def yahoo_daily(t, start, end):
    d = pd.read_csv(data7.YAHOO / f"{t}.csv")
    d["date"] = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    d = d[(d.date >= np.datetime64(start)) & (d.date <= np.datetime64(end))].dropna(subset=["open", "close"])
    d = d[(d.open > 0) & (d.close > 0)]
    return K.Daily(d.date.values, d.open.values, d.high.values, d.low.values, d.close.values)


# ------------------------------------------------------------------ evaluation helpers
def eval_row(runs, row=None):
    """runs = {key: (dates, tr, gross)} -> row of Sharpes / counts per market and pooled."""
    row = {} if row is None else row
    ser = {}
    for key, (dates, tr, g) in runs.items():
        pn = R.net(g, tr, key, cost="real")
        ser[key] = (dates, pn)
        for n, s in R.sharpes(dates, pn).items():
            row[f"{key}_{n}"] = s
        p02 = R.net(g, tr, key, pct=0.0002)
        for n, s in R.sharpes(dates, p02, ("p1", "p2", "p3")).items():
            row[f"{key}_pct02_{n}"] = s
        for n, c in R.counts(dates, tr).items():
            row[f"{key}_n_{n}"] = c
    if len(runs) > 1:
        d, pp = R.pool(ser)
        for n, s in R.sharpes(d, pp).items():
            row[f"pool_{n}"] = s
        for n in ("p1", "p2", "p3", "all"):
            row[f"pool_n_{n}"] = sum(row[f"{key}_n_{n}"] for key in runs)
    return row


def full_md(runs, title, bh=None):
    """Standard tables for a pick: Sharpe per cost variant and period, trade counts, dollars, per year."""
    out = [f"# {title}", ""]
    rows = []
    for vn, kw in R.VARIANTS.items():
        ser = {}
        for key, (dates, tr, g) in runs.items():
            pn = R.net(g, tr, key, **kw)
            ser[key] = (dates, pn)
            rows.append({"variant": vn, "leg": R.MK[key]["name"], **R.sharpes(dates, pn)})
        if len(runs) > 1:
            d, pp = R.pool(ser)
            rows.append({"variant": vn, "leg": "pooled", **R.sharpes(d, pp)})
    out += ["## Sharpe by cost variant (daily, zeros included)", R.md(pd.DataFrame(rows)), ""]
    if bh:
        out += ["Holding the market (Sharpe): " + "; ".join(f"{k}: " + ", ".join(f"{n} {v:.2f}" for n, v in s.items())
                                                        for k, s in bh.items()), ""]
    out += ["## Trades per period", R.md(pd.DataFrame([{"leg": R.MK[k]["name"], **R.counts(d, tr)}
                                                       for k, (d, tr, g) in runs.items()])), ""]
    out += ["## Dollars per 1 contract (real cost; exit-date calendar)"]
    for key, (dates, tr, g) in runs.items():
        for cv, bad, lab in (("real", 0.0, "real"), ("x2", 0.0, "2x cost"), ("real", 1.0, "bad fills +2 ticks/side"),
                             ("nano", 0.0, "nano view (NNQ/NES; GC for gold)")):
            dd = R.dollars(tr, dates, key, cv, bad)
            by = dd.pop("by_year", {})
            out.append(f"- {R.MK[key]['name']} {lab}: " + json.dumps(dd))
            if lab == "real":
                out.append(f"  - per year: {json.dumps(by)}")
                out.append(f"  - per period: {json.dumps(R.period_usd(tr, dates, key))}")
    out.append("")
    return "\n".join(out)


def buy_hold(key):
    k = mkt(key)
    r = np.r_[0.0, k.dC[1:] / k.dC[:-1] - 1] * 100
    return {n: round(v, 2) for n, v in R.sharpes(k.dates, r, ("p1", "p2", "p3")).items()}


# ================================================================== idea 16
def i16_versions():
    v = []
    for ix, p in I7.grid({"T": [0.0, 0.5], "H": [5, 10, 15], "short": ["off", "on"], "stop": [None, 3.0]}):
        v.append(("A", ix, p))
    for ix, p in I7.grid({"H": [5, 10, 15], "stop": [None, 3.0]}):
        v.append(("B", ix, p))
    return v


def vname(fam, p):
    return I7.vname(fam, p)


def i16_ctx(key):
    """Daily table + per-day signal arrays (s, z, S&P 13:55->close move) + FOMC day indices on market key."""
    name = f"ctx16_{key}"
    if name in _CTX:
        return _CTX[name]
    k = mkt(key)
    D = K.Daily.from_mkt(k)
    s, z = C.yield_signal(D.dates)
    kes = mkt("ES")
    p55, i55 = kes.price_before(np.arange(len(kes.dn)), 1355)
    esm_es = np.where(i55 >= 0, kes.dC / p55 - 1, np.nan)
    esm = data7.align(pd.Series(esm_es, index=kes.dates), D.dates, limit=0)
    fomc = K.day_index(D.dates, C.fomc_days())
    ctx = {"D": D, "s": s, "z": z, "esm": esm, "fomc": fomc}
    _CTX[name] = ctx
    return ctx


def run16(key, fam, prm, days=None, flip=None, ctx=None, shift_entry=0):
    c = i16_ctx(key) if ctx is None else ctx
    d = c["fomc"] if days is None else np.asarray(days, np.int64)
    side = K.i16_side(fam, prm, c["s"][d], c["z"][d], c["esm"][d])
    if flip is not None:
        side = side * flip
    tr, g = K.hold_trades(c["D"], d + shift_entry, side, prm["H"], prm["stop"])
    return tr, g


def step_i16():
    vers = i16_versions()
    rows, store = [], []
    for j, (fam, ix, p) in enumerate(vers):
        runs = {}
        for key in US:
            tr, g = run16(key, fam, p)
            runs[key] = (i16_ctx(key)["D"].dates, tr, g)
        row = eval_row(runs, {"j": j, "fam": fam, "ix": ix, "name": vname(fam, p), "candidate": True})
        rows.append(row)
        store.append({"fam": fam, "ix": ix, "prm": p, "name": vname(fam, p), "runs": runs})
    df = pd.DataFrame(rows)
    df, pick = R.robust_pick(df, "ES_p1", "ES_n_p1", 20)
    folder = R.OUT / "i16_fomc_2y_drift"
    df.drop(columns=["ix"]).to_csv(folder / "all_versions.csv", index=False)
    R.log_trials("16 post-FOMC 2y drift (MES pick, MNQ)", [f"{key}:{v[0]}:{vname(v[0], v[2])}" for key in US
                                                          for v in vers], WIN)
    with open(SCR / "i16.pkl", "wb") as f:
        pickle.dump({"vers": store, "df": df, "pick": pick}, f)
    pk = df.iloc[pick]
    print("pick", pk["name"], {c: round(pk[c], 2) for c in df.columns if c.startswith(("ES_p", "NQ_p", "ES_n", "pool_p"))})
    cnt = {n: {key: int((df[f"{key}_{n}"] > 0).sum()) for key in US} for n in ("p1", "p2", "p3")}
    cnt["all3_ES"] = int(((df.ES_p1 > 0) & (df.ES_p2 > 0) & (df.ES_p3 > 0)).sum())
    print("positive versions", cnt, "of", len(df))
    v = store[pick]
    md = full_md(v["runs"], f"Idea 16 pick {v['name']} (MES pick, MNQ unchanged)", {k: buy_hold(k) for k in US})
    # report-only: the same pick entered one day later
    late = {}
    for key in US:
        tr, g = run16(key, v["fam"], v["prm"], shift_entry=1)
        late[key] = (i16_ctx(key)["D"].dates, tr, g)
    md += "\n## Report-only: same pick, entered at the NEXT day's close\n"
    md += R.md(pd.DataFrame([{"leg": R.MK[k]["name"], **R.sharpes(d, R.net(g, tr, k, cost="real"))}
                             for k, (d, tr, g) in late.items()]))
    md += "\n\n## Version counts\n" + json.dumps(cnt) + "\n"
    md += extras16(v)
    (folder / "full.md").write_text(md)
    for key in US:
        d, tr, g = v["runs"][key]
        t = tr.copy(); t["entry_date"] = d[t.dE.astype(int)]; t["exit_date"] = d[t.dX.astype(int)]
        t["usd"] = R.usd(tr, key)
        t.to_csv(folder / f"trades_pick_{R.MK[key]['name']}.csv", index=False)
    return df, pick


def extras16(v):
    """|z| quintiles, long vs short legs, per-period counts, drawdown inside the hold (MES)."""
    out = ["", "## Extras (MES unless stated)"]
    c = i16_ctx("ES")
    d, tr, g = v["runs"]["ES"]
    if len(tr) == 0:
        return "\n".join(out)
    zz = c["z"][tr.dE.astype(int)]
    pct = R.trade_pct(tr, "ES")
    q = pd.qcut(np.abs(zz), 5, labels=False, duplicates="drop")
    tab = pd.DataFrame({"q": q, "absz": np.abs(zz), "pct": pct}).groupby("q").agg(
        n=("pct", "size"), absz_mean=("absz", "mean"), net_pct_mean=("pct", "mean"))
    out += ["|z| quintiles (net % per trade):", R.md(tab.reset_index()), ""]
    for sd, nm in ((1, "longs"), (-1, "shorts")):
        m = tr.side.to_numpy() == sd
        out.append(f"- {nm}: {int(m.sum())} trades, mean net {pct[m].mean() if m.any() else float('nan'):.3f}% a trade")
    # deepest mark-to-market drop inside a hold
    D = c["D"]
    worst = []
    for _, r in tr.iterrows():
        a, b = int(r.dE), int(r.dX)
        path = r.side * (D.c[a:b + 1] / r.ep - 1) * 100
        lows = r.side * ((D.l if r.side > 0 else D.h)[a + 1:b + 1] / r.ep - 1) * 100 if b > a else np.zeros(1)
        worst.append(min(path.min(), lows.min() if len(lows) else 0))
    out.append(f"- worst open drop inside a hold: {min(worst):.2f}% (median trade's worst {np.median(worst):.2f}%)")
    return "\n".join(out) + "\n"


def step_gate16():
    """Old-years gate: family A versions on ^GSPC daily 1994-2012, cost 0.75 index points."""
    D = yahoo_daily("^GSPC", "1993-01-01", "2012-11-30")
    s, z = C.yield_signal(D.dates)
    fomc = K.day_index(D.dates, C.fomc_old())
    rows = []
    for fam, ix, p in i16_versions():
        if fam == "B":
            # daily stand-in (declared): yield fell and the S&P closed below its open on FOMC day
            esm = D.c / D.o - 1
            side = K.i16_side("B", p, s[fomc], z[fomc], esm[fomc])
        else:
            side = K.i16_side("A", p, s[fomc], z[fomc], np.zeros(len(fomc)))
        tr, g = K.hold_trades(D, fomc, side, p["H"], p["stop"])
        cost = 0.75 / tr.ep.to_numpy() * 100 if len(tr) else np.zeros(0)
        pn = g - np.bincount(tr.dX.astype(int), cost, len(g)) if len(tr) else g
        net_tr = R.trade_pct(tr, "ES") if len(tr) else np.zeros(0)
        rows.append({"fam": fam, "name": vname(fam, p), "trades": len(tr), "sharpe": lc.sharpe(pn),
                     "sum_net_pct": float(net_tr.sum()), "mean_net_pct": float(net_tr.mean()) if len(tr) else np.nan,
                     "win": float((net_tr > 0).mean()) if len(tr) else np.nan})
    df = pd.DataFrame(rows)
    df.to_csv(R.OUT / "i16_fomc_2y_drift" / "gate_all_versions.csv", index=False)
    R.log_trials("16 post-FOMC 2y drift GATE ^GSPC", [r for r in df.name], "gate 1994-2012 Yahoo daily")
    print(df.to_string())
    return df


def placebo_pool16(D):
    bad = np.zeros(len(D), bool)
    ev = np.union1d(C.fomc_days(), np.union1d(C.release_days("CPI"), C.release_days("NFP")))
    bad |= np.isin(D.dates, ev) | np.isin(D.dates, C.half_days(2012, 2026))
    bad[:260] = True; bad[len(D) - 16:] = True
    return D.dates[~bad]


def step_luck16(n=1000, seed=16):
    z = pickle.load(open(SCR / "i16.pkl", "rb"))
    vers, pick = z["vers"], z["pick"]
    c = i16_ctx("ES")
    D = c["D"]
    fomc = c["fomc"]

    def stat(tr, g):
        pn = R.net(g, tr, "ES", cost="real")
        return lc.sharpe(pn[R.mask(D.dates, "p23")]), lc.sharpe(pn[R.mask(D.dates, "all")])

    real = np.array([stat(*run16("ES", v["fam"], v["prm"])) for v in vers])
    rng = np.random.default_rng(seed)
    res = {}
    # (1) placebo signs on the true dates
    sims = np.zeros((n, len(vers))); sims_a = np.zeros((n, len(vers)))
    t0 = time.time()
    for s_ in range(n):
        flip = np.where(rng.random(len(fomc)) < 0.5, 1, -1)
        nb = None
        for j, v in enumerate(vers):
            if v["fam"] == "A":
                sims[s_, j], sims_a[s_, j] = stat(*run16("ES", "A", v["prm"], flip=flip))
            else:
                if nb is None:
                    sideB = K.i16_side("B", {}, c["s"][fomc], c["z"][fomc], c["esm"][fomc])
                    nb = rng.choice(fomc, size=int((sideB != 0).sum()), replace=False)
                tr, g = K.hold_trades(D, nb, np.ones(len(nb), np.int64), v["prm"]["H"], v["prm"]["stop"])
                sims[s_, j], sims_a[s_, j] = stat(tr, g)
    res["signs"] = finish(vers, pick, real, sims, sims_a, "placebo signs on the true FOMC dates")
    # (2) placebo dates
    pool = placebo_pool16(D)
    cnt = K.year_counts(D.dates[fomc])
    sims = np.zeros((n, len(vers))); sims_a = np.zeros((n, len(vers)))
    for s_ in range(n):
        dd = K.day_index(D.dates, K.draw_dates(rng, pool, cnt))
        for j, v in enumerate(vers):
            sims[s_, j], sims_a[s_, j] = stat(*run16("ES", v["fam"], v["prm"], days=dd))
    res["dates"] = finish(vers, pick, real, sims, sims_a, "placebo dates (random non-event days, same count a year)")
    print(f"luck16 {time.time() - t0:.0f}s", json.dumps(res, indent=1))
    with open(R.OUT / "i16_fomc_2y_drift" / "luck_summary.json", "w") as f:
        json.dump(res, f, indent=1)
    return res


def finish(vers, pick, real, sims, sims_a, kind):
    single, fam = lc.familywise_p(real[:, 0], sims)
    single_a, fam_a = lc.familywise_p(real[:, 1], sims_a)
    return {"kind": kind, "draws": int(sims.shape[0]), "pick": vers[pick]["name"],
            "pick_real_p23": round(float(real[pick, 0]), 3), "p_single_p23": float(single[pick]),
            "p_family_p23": float(fam[pick]), "pick_real_all": round(float(real[pick, 1]), 3),
            "p_single_all": float(single_a[pick]), "p_family_all": float(fam_a[pick]),
            "null_max_median_p23": round(float(np.median(sims.max(axis=1))), 3)}


# ================================================================== idea 18
def i18_versions():
    return [("Q", ix, p) for ix, p in I7.grid({"days": ["quarterly", "monthly"], "sig": ["open5", "overnight"],
                                               "entry": [935, 1000], "stop": ["none", "atr1"]})]


def fridays(k):
    wd = (k.dates.astype(int) + 3) % 7
    return np.flatnonzero((wd == 4) & ~k.half)


def opex_idx(k, kind):
    return K.day_index(k.dates, C.opex_days(kind, 2012, 2025))


def step_i18():
    vers = i18_versions()
    rows, store = [], []
    for j, (fam, ix, p) in enumerate(vers):
        runs = {}
        for key in US:
            k = mkt(key)
            tr = K.i18_trades(k, opex_idx(k, p["days"]), p)
            runs[key] = (k.dates, tr, I7.gross_from_contrib(tr, len(k.dn)))
        rows.append(eval_row(runs, {"j": j, "fam": fam, "ix": ix, "name": vname("Q", p), "candidate": True}))
        store.append({"fam": fam, "ix": ix, "prm": p, "name": vname("Q", p), "runs": runs})
    df = pd.DataFrame(rows)
    df, pick = R.robust_pick(df, "pool_p1", "pool_n_p1", 20)
    folder = R.OUT / "i18_quad_witching"
    df.drop(columns=["ix"]).to_csv(folder / "all_versions.csv", index=False)
    R.log_trials("18 quad-witching settlement-open fade", [f"{key}:{v['name']}" for key in US for v in store], WIN)
    with open(SCR / "i18.pkl", "wb") as f:
        pickle.dump({"vers": store, "df": df, "pick": pick}, f)
    pk = df.iloc[pick]
    print("pick", pk["name"], {c: round(pk[c], 2) for c in df.columns if c.startswith(("pool_", "ES_p", "NQ_p"))})
    cnt = {n: int((df[f"pool_{n}"] > 0).sum()) for n in ("p1", "p2", "p3")}
    cnt["all3"] = int(((df.pool_p1 > 0) & (df.pool_p2 > 0) & (df.pool_p3 > 0)).sum())
    print("positive pooled versions", cnt, "of", len(df))
    v = store[pick]
    md = full_md(v["runs"], f"Idea 18 pick {v['name']} (pooled MES + MNQ)", {k: buy_hold(k) for k in US})
    md += "\n## Version counts (pooled)\n" + json.dumps(cnt) + "\n"
    # baselines: same rule on ordinary Fridays; quarterly vs other monthly days
    base = {}
    for key in US:
        k = mkt(key)
        fr = np.setdiff1d(fridays(k), opex_idx(k, "monthly"))
        tr = K.i18_trades(k, fr, v["prm"])
        base[key] = (k.dates, tr, I7.gross_from_contrib(tr, len(k.dn)))
    md += "\n## Baseline: the pick's rule on ordinary (non-OPEX) Fridays\n"
    md += R.md(pd.DataFrame([{"leg": R.MK[k]["name"], "trades": len(tr),
                              "mean_net_pct": R.trade_pct(tr, k).mean(), **R.sharpes(d, R.net(g, tr, k, cost="real"))}
                             for k, (d, tr, g) in base.items()]))
    (folder / "full.md").write_text(md)
    for key in US:
        d, tr, g = v["runs"][key]
        t = tr.copy(); t["entry_date"] = d[t.dE.astype(int)]; t["usd"] = R.usd(tr, key)
        t.to_csv(folder / f"trades_pick_{R.MK[key]['name']}.csv", index=False)
    return df, pick


def step_luck18(n=1000, seed=18):
    z = pickle.load(open(SCR / "i18.pkl", "rb"))
    vers, pick = z["vers"], z["pick"]
    ks = {key: mkt(key) for key in US}
    alld = np.unique(np.concatenate([ks[k].dates for k in US]))
    # every version's trades on every candidate day (OPEX + ordinary Fridays), then select per draw
    allt = {}
    for j, v in enumerate(vers):
        for key in US:
            k = ks[key]
            tr = K.i18_trades(k, fridays(k), v["prm"])
            tr = pd.concat([tr, K.i18_trades(k, np.setdiff1d(opex_idx(k, "monthly"), fridays(k)), v["prm"])])
            c = R.per_trade_cost_pts(tr, key, "real") / tr.ep.to_numpy() * 100
            allt[(j, key)] = (k.dates[tr.dE.astype(int)], tr.dE.to_numpy().astype(int), tr.dX.to_numpy().astype(int),
                              (tr.gE + tr.gX - c).to_numpy(), tr.gE.to_numpy() - c, tr.gX.to_numpy())
    m23 = R.mask(alld, "p23"); mall = R.mask(alld, "all")

    def stat(j, days_by_kind):
        tot = np.zeros(len(alld))
        for key in US:
            k = ks[key]
            dts, dE, dX, tot_net, gEn, gX = allt[(j, key)]
            sel = np.isin(dts, days_by_kind[vers[j]["prm"]["days"]])
            pn = np.bincount(dE[sel], np.where(dX[sel] == dE[sel], tot_net[sel], gEn[sel]), len(k.dn)) + \
                np.bincount(dX[sel], np.where(dX[sel] == dE[sel], 0.0, gX[sel]), len(k.dn))
            tot[np.searchsorted(alld, k.dates)] += pn
        tot /= len(US)
        return lc.sharpe(tot[m23]), lc.sharpe(tot[mall])

    realdays = {kd: C.opex_days(kd, 2012, 2025) for kd in ("quarterly", "monthly")}
    real = np.array([stat(j, realdays) for j in range(len(vers))])
    # check against the grid result
    pr = z["df"].iloc[pick]
    assert abs(real[pick, 1] - pr["pool_all"]) < 1e-6, (real[pick], pr["pool_all"])
    k0 = ks["ES"]
    fr = k0.dates[fridays(k0)]
    ev = np.union1d(C.fomc_days(), np.union1d(C.release_days("CPI"), C.release_days("NFP")))
    pool = fr[~np.isin(fr, realdays["monthly"]) & ~np.isin(fr, ev)]
    pool = pool[np.isin(pool, ks["NQ"].dates)]
    cm = K.year_counts(realdays["monthly"][realdays["monthly"] >= np.datetime64("2012-12-01")])
    cq = K.year_counts(realdays["quarterly"][realdays["quarterly"] >= np.datetime64("2012-12-01")])
    rng = np.random.default_rng(seed)
    sims = np.zeros((n, len(vers))); sims_a = np.zeros((n, len(vers)))
    t0 = time.time()
    for s_ in range(n):
        dm = K.draw_dates(rng, pool, cm)
        ym = dm.astype("datetime64[Y]").astype(int) + 1970
        dq = np.sort(np.concatenate([rng.choice(dm[ym == y], size=min(c, (ym == y).sum()), replace=False)
                                     for y, c in cq.items() if (ym == y).sum()]))
        dd = {"monthly": dm, "quarterly": dq}
        for j in range(len(vers)):
            sims[s_, j], sims_a[s_, j] = stat(j, dd)
    res = finish(vers, pick, real, sims, sims_a, "placebo dates (ordinary non-event Fridays, same count a year)")
    print(f"luck18 {time.time() - t0:.0f}s", json.dumps(res, indent=1))
    with open(R.OUT / "i18_quad_witching" / "luck_summary.json", "w") as f:
        json.dump(res, f, indent=1)
    return res


# ================================================================== idea 17 US leg (fixed round-7 pick)
def step_us17():
    prm = {"E": 30, "X": "next10:00", "T": "none"}
    runs = {}
    for key in US:
        k = mkt(key)
        a = I7.i17_alldays(k, "R", prm)
        pc = K.day_index(k.dates, C.fomc_days()[C.press_conference(C.fomc_days())])
        pc = pc[~k.half[pc]]
        tr = a[np.isin(a.dE.to_numpy().astype(int), pc)].reset_index(drop=True)
        runs[key] = (k.dates, tr, I7.gross_from_contrib(tr, len(k.dn)))
    R.log_trials("17 CB overshoot - US leg (round-7 pick, fixed, re-run)", ["US leg R:E=30,X=next10:00,T=none"], WIN)
    with open(SCR / "us17.pkl", "wb") as f:
        pickle.dump(runs, f)
    md = full_md(runs, "Idea 17 US leg: round-7 FOMC press-conference reversal (fixed, re-run)",
                 {k: buy_hold(k) for k in US})
    (R.OUT / "i17_cb_overshoot" / "us_leg.md").write_text(md)
    print(md[:1500])


# ================================================================== random walk
def step_rw(seeds=range(1, 6)):
    """Idea 16 and 18 simulators on random-walk data: no edge expected."""
    import d2lib
    rows = []
    for seed in seeds:
        w = d2lib.random_walk_daily(3400, seed, start="2012-12-03")
        D = K.Daily(w.dates, w.o, w.h, w.l, w.c)
        s, z = C.yield_signal(D.dates)                       # real yields on random prices
        fomc = K.day_index(D.dates, C.fomc_days())
        for fam, ix, p in i16_versions():
            if fam == "B":
                continue
            side = K.i16_side("A", p, s[fomc], z[fomc], np.zeros(len(fomc)))
            tr, g = K.hold_trades(D, fomc, side, p["H"], p["stop"])
            rows.append({"idea": 16, "seed": seed, "name": vname(fam, p), "trades": len(tr),
                         "mean_gross_pct": float((tr.side * (tr.xp / tr.ep - 1) * 100).mean()),
                         "sharpe_gross": lc.sharpe(g)})
        m = lc.random_walk_bars(700, seed=seed, start="2013-01-01", session="rth", price0=5000.0)
        k = data7.Mkt(m, "ES", "MES")
        fr = fridays(k)
        for fam, ix, p in i18_versions():
            if p["days"] != "quarterly":
                continue
            tr = K.i18_trades(k, fr, p)
            g = I7.gross_from_contrib(tr, len(k.dn))
            rows.append({"idea": 18, "seed": seed, "name": vname("Q", p), "trades": len(tr),
                         "mean_gross_pct": float((tr.side * (tr.xp / tr.ep - 1) * 100).mean()),
                         "sharpe_gross": lc.sharpe(g)})
    df = pd.DataFrame(rows)
    df.to_csv(R.OUT / "random_walk_us.csv", index=False)
    summ = df.groupby("idea").agg(versions=("name", "nunique"), mean_trade_pct=("mean_gross_pct", "mean"),
                                  mean_sharpe=("sharpe_gross", "mean"), sd_sharpe=("sharpe_gross", "std"))
    print(summ)
    summ.to_csv(R.OUT / "random_walk_us_summary.csv")


def step_extras(idea):
    """Bonferroni t-test on net % per trade (both markets), 10,000 trade-order reshuffles ($ on 1 contract),
    deflated Sharpe counting every row of TRIALS.csv."""
    folder = {16: "i16_fomc_2y_drift", 18: "i18_quad_witching"}[idea]
    z = pickle.load(open(SCR / f"i{idea}.pkl", "rb"))
    v = z["vers"][z["pick"]]
    nver = len(z["vers"]) * len(US)
    r8t4_rows = int((pd.read_csv(R.TRIALS, usecols=[0]).iloc[:, 0] == R.BOT).sum())
    pct = np.concatenate([R.trade_pct(v["runs"][k][1], k) for k in US])
    out = {"t_test": lc.ttest_R(pct, nver), "t_test_all_r8t4": lc.ttest_R(pct, r8t4_rows)}
    for k in US:
        d, tr, g = v["runs"][k]
        out[f"mc_{R.MK[k]['name']}"] = lc.trade_order_mc(R.usd(tr, k), 10000, seed=idea)
    d, tr, g = v["runs"]["ES" if idea == 16 else "NQ"]
    key = "ES" if idea == 16 else "NQ"
    pn = R.net(g, tr, key, cost="real")
    sd_ann = float(z["df"][f"{key}_all"].std())
    out["deflated"] = R.deflated(pn, R.n_trials(), max(sd_ann, 1e-6))
    print(json.dumps(out, indent=1, default=float))
    with open(R.OUT / folder / "luck_extras.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    step = sys.argv[1]
    arg = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if step == "cache":
        for key in US:
            mkt(key); print(key, len(mkt(key).dn), mkt(key).dates[[0, -1]])
    elif step == "i16":
        step_i16()
    elif step == "gate16":
        step_gate16()
    elif step == "luck16":
        step_luck16(arg or 1000)
    elif step == "i18":
        step_i18()
    elif step == "luck18":
        step_luck18(arg or 1000)
    elif step == "us17":
        step_us17()
    elif step == "extras":
        step_extras(arg)
    elif step == "rw":
        step_rw()
