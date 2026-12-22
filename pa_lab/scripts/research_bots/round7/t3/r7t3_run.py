"""R7-T3 runner. From pa_lab: LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I
scripts/research_bots/round7/t3/r7t3_run.py <step> [idea ...]
steps: grid (all versions of ideas, pick, trials log), luck (placebo / shuffle tests), report.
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
import r7t3_cal as cal  # noqa: E402
import r7t3_data as data  # noqa: E402
import r7t3_engine as E  # noqa: E402
import r7t3_ideas as I  # noqa: E402
import r7t3_report as R  # noqa: E402

SCR = data.SCR
OUT = R.OUT
KEYS = ("ES", "NQ")
FOLDER = {15: "i15_threshold_rebal", 16: "i16_dash_for_cash", 17: "i17_fomc_afternoon", 18: "i18_news_morning",
          19: "i19_monthend_lasthour", 20: "i20_noise_flows"}
WINDOW = {16: "p1-p3 to 2025-12-31 rerun after warm-up fix"}
PICK_ON = {15: "ES", 16: "pool", 17: "pool", 18: "pool", 19: "pool", 20: "ES"}


# ------------------------------------------------------------------ context
_CTX = {}


def mkt(key):
    if key not in _CTX:
        with open(SCR / f"mkt_{key}.pkl", "rb") as f:
            _CTX[key] = pickle.load(f)
    return _CTX[key]


def rth_grid(key):
    name = f"grid_{key}"
    if name not in _CTX:
        sys.path.insert(0, str(data.LAB / "scripts" / "research_bots" / "round5" / "mnq"))
        import r5m_core as core
        z = np.load(Path("/tmp/claude-0/s/721108676186/scratchpad/r5m") / f"grid_{key}.npz")
        g = object.__new__(core.Grid)
        g.days, g.o, g.h, g.l, g.c, g.v = (z[k] for k in ("days", "o", "h", "l", "c", "v"))
        keep = g.days < 739252          # 1 Jan 2026 ordinal: belt and braces (the grid was built from cut data)
        g.days, g.o, g.h, g.l, g.c, g.v = g.days[keep], g.o[keep], g.h[keep], g.l[keep], g.c[keep], g.v[keep]
        g.finish()
        _CTX[name] = g
    return _CTX[name]


def day_index(k, days):
    days = np.asarray(days, "datetime64[D]")
    i = np.searchsorted(k.dates, days)
    i = np.minimum(i, len(k.dates) - 1)
    return np.unique(i[k.dates[i] == days])


def event_sets(k):
    """Real day-index sets on market k."""
    fomc = cal.fomc_days()
    pc = cal.press_conference(fomc)
    core_d = np.union1d(cal.release_days("CPI"), cal.release_days("NFP"))
    me = k.dates[cal.is_month_end(k.dates)]
    s = {"fomc_pc": day_index(k, fomc[pc]), "fomc_all": day_index(k, fomc), "fomc_nopc": day_index(k, fomc[~pc]),
         "core": day_index(k, core_d), "month_end": day_index(k, me),
         "quarter_end": day_index(k, me[np.isin(me.astype("datetime64[M]").astype(int) % 12 + 1, [3, 6, 9, 12])])}
    for nm in list(s):
        s[nm] = s[nm][~k.half[s[nm]]]
    s["all_ev"] = np.union1d(s["core"], s["fomc_all"])
    return s


def placebo_pool(k, idea):
    s = event_sets(k)
    n = len(k.dn)
    bad = k.half.copy()
    bad |= cal.pre_holiday(k.dates)
    if idea == 19:
        bad[s["month_end"]] = True
    else:
        bad[s["all_ev"]] = True
        allev = np.union1d(cal.fomc_days(), np.union1d(cal.release_days("CPI"), cal.release_days("NFP")))
        bad |= np.isin(k.dates, allev)
    bad[:30] = True
    bad[n - 2:] = True
    return k.dates[~bad]


# ------------------------------------------------------------------ building versions
def build(idea):
    """[{fam, ix, prm, name, candidate, sel (set name or None), runs {key: (trades, gross daily pnl)}}]"""
    vers = []
    if idea == 15:
        days, th = I.th_calendar()
        for ix, p in I.grid(I.I15):
            v = {"fam": "T", "ix": ix, "prm": p, "name": I.vname("T", p), "candidate": True, "runs": {}}
            for key in KEYS:
                k = mkt(key)
                thd = data.align(pd.Series(th, index=days), k.dates, limit=0)
                v["runs"][key] = I.run15(k, thd, p)
            vers.append(v)
    elif idea == 16:
        for ix, p in I.grid(I.I16):
            fam = "A" if p["cal"] == "adjusted" else "P"
            v = {"fam": fam, "ix": ix[:3], "prm": p, "name": I.vname("D", p), "candidate": fam == "A", "runs": {}}
            for key in KEYS:
                k = mkt(key)
                if "noon" not in _CTX.get(f"n_{key}", {}):
                    _CTX[f"n_{key}"] = {"noon": I.noon_arrays(k), "T": I.month_table(k.dates)}
                c = _CTX[f"n_{key}"]
                v["runs"][key] = I.run16(k, c["T"], p, 0, c["noon"])
            vers.append(v)
    elif idea == 17:
        for fam, ix, p in I.i17_versions():
            v = {"fam": fam, "ix": ix, "prm": p, "name": I.vname(fam, p), "candidate": fam != "M",
                 "sel": "fomc_pc" if fam in ("R", "C") else "fomc_all", "all": {}}
            for key in KEYS:
                v["all"][key] = I.i17_alldays(mkt(key), fam, p)
            vers.append(v)
    elif idea == 18:
        for fam, ix, p in I.i18_versions():
            sel = {"CPI+NFP": "core", "FOMC": "fomc_all", "all": "all_ev"}[p["set"]] if fam == "N" else "core"
            v = {"fam": fam, "ix": ix, "prm": p, "name": I.vname(fam, p), "candidate": True, "sel": sel, "all": {},
                 "basis": "bad" if fam in ("A", "S") else "real"}
            vers.append(v)
        for key in KEYS:
            k = mkt(key)
            nw = news(key)
            allidx = np.arange(len(k.dn))
            allidx = allidx[~k.half]
            gt = noise_alldays(key)
            for v in vers:
                if v["fam"] == "A":
                    v["all"][key] = None            # set-dependent: computed per set
                else:
                    v["all"][key] = I.i18_trades(k, nw, v["fam"], v["prm"], allidx, gt)
    elif idea == 19:
        for ix, p in I.grid(I.I19):
            v = {"fam": "M", "ix": ix, "prm": p, "name": I.vname("M", p), "candidate": True,
                 "sel": "month_end" if p["scope"] == "all" else "quarter_end", "all": {}}
            for key in KEYS:
                k = mkt(key)
                if f"sp_{key}" not in _CTX:
                    _CTX[f"sp_{key}"] = I.mtd_spread(k)
                v["all"][key] = I.i19_alldays(k, _CTX[f"sp_{key}"], p)
            vers.append(v)
    elif idea == 20:
        for fam, ix, p in I.i20_versions():
            v = {"fam": fam, "ix": ix, "prm": p, "name": I.vname(fam, p), "candidate": True, "runs": {}}
            for key in KEYS:
                v["runs"][key] = run20(key, p)
            vers.append(v)
    return vers


def news(key):
    nm = f"news_{key}"
    if nm not in _CTX:
        f = SCR / f"news_{key}.pkl"
        if _CTX.get("rw"):
            _CTX[nm] = I.News(mkt(key))
        elif f.exists():
            with open(f, "rb") as fh:
                _CTX[nm] = pickle.load(fh)
        else:
            _CTX[nm] = I.News(mkt(key))
            with open(f, "wb") as fh:
                pickle.dump(_CTX[nm], fh)
    return _CTX[nm]


def noise_alldays(key, g=None):
    """Noise-area trades (both sides) on every grid day for both first-check times, as market-day frames."""
    nm = f"noise_{key}"
    if g is None and nm in _CTX:
        return _CTX[nm]
    k = mkt(key)
    gg = rth_grid(key) if g is None else g
    gmap = I.grid_to_market(k, gg)
    inp = I.noise_inputs(gg)
    allow = np.full(len(gg.days), 2)
    out = {f: I.noise_frame(k, gg, I.noise_run(gg, allow, f, inp), gmap) for f in ("10:00", "10:30")}
    if g is None:
        _CTX[nm] = out
    return out


def noise_sides(key, g=None):
    """Idea 20: noise trades on every grid day for allow = both / long only / short only (first check 10:00)."""
    nm = f"nside_{key}"
    if g is None and nm in _CTX:
        return _CTX[nm]
    k = mkt(key)
    gg = rth_grid(key) if g is None else g
    gmap = I.grid_to_market(k, gg)
    inp = I.noise_inputs(gg)
    out = {}
    for a in (2, 1, -1):
        out[a] = I.noise_frame(k, gg, I.noise_run(gg, np.full(len(gg.days), a), "10:00", inp), gmap)
    if g is None:
        _CTX[nm] = out
    return out


def flows(key):
    nm = f"flow_{key}"
    if nm not in _CTX:
        _CTX[nm] = I.flow_signals(mkt(key))
    return _CTX[nm]


def select20(key, p, sides, shift=0):
    k = mkt(key)
    th_d, caldr, last5 = flows(key)
    allow, dirn = I.flow_direction(th_d, caldr, last5, p, shift)
    parts = []
    for a in (2, 1, -1):
        tr = sides[a]
        parts.append(tr[allow[tr.dE.to_numpy().astype(int)] == a])
    tr = pd.concat(parts, ignore_index=True).sort_values(["dE"]).reset_index(drop=True)
    return tr, I.gross_from_contrib(tr, len(k.dn))


def run20(key, p):
    return select20(key, p, noise_sides(key))


def realize(v, key, sets, days=None):
    """(trades, gross) of an event version on market `key` for the set name (or explicit day indices)."""
    k = mkt(key)
    d = sets[v["sel"]] if days is None else days
    if v.get("all", {}).get(key) is None and "all" in v:
        tr = I.i18_trades(k, news(key), v["fam"], v["prm"], np.sort(d))
    else:
        a = v["all"][key]
        tr = a[np.isin(a.dE.to_numpy().astype(int), d)].reset_index(drop=True)
    return tr, I.gross_from_contrib(tr, len(k.dn))


def runs_of(v, sets_by_key):
    if "runs" in v:
        return v["runs"]
    return {key: realize(v, key, sets_by_key[key]) for key in KEYS}


# ------------------------------------------------------------------ evaluation
def evaluate(idea, vers):
    sets = {key: event_sets(mkt(key)) for key in KEYS}
    rows = []
    for j, v in enumerate(vers):
        runs = runs_of(v, sets)
        v["real"] = runs
        basis = v.get("basis", "real")
        row = {"j": j, "fam": v["fam"], "ix": v["ix"], "name": v["name"], "candidate": v["candidate"], "basis": basis}
        ser = {}
        for key in KEYS:
            k = mkt(key)
            tr, g = runs[key]
            pn = R.net(g, tr, key, **({"cost": "real", "bad": 1.0} if basis == "bad" else {"cost": "real"}))
            ser[key] = (k.dates, pn)
            for n, s in R.sharpes(k.dates, pn).items():
                row[f"{key}_{n}"] = s
            row[f"{key}_p1_pct02"] = R.sharpes(k.dates, R.net(g, tr, key, pct=0.0002), ("p1",))["p1"]
            for n, c in R.counts(k.dates, tr).items():
                row[f"{key}_n_{n}"] = c
        d, pp = R.pool(ser)
        for n, s in R.sharpes(d, pp).items():
            row[f"pool_{n}"] = s
        for n in ("p1", "p2", "p3", "all"):
            row[f"pool_n_{n}"] = row[f"ES_n_{n}"] + row[f"NQ_n_{n}"]
        rows.append(row)
    df = pd.DataFrame(rows)
    on = PICK_ON[idea]
    df, pick = R.robust_pick(df, f"{on}_p1", f"{on}_n_p1", 20)
    return df, pick


def grid_step(ideas):
    for idea in ideas:
        t0 = time.time()
        vers = build(idea)
        df, pick = evaluate(idea, vers)
        folder = OUT / FOLDER[idea]
        df.drop(columns=["ix"]).assign(ix=[str(x) for x in df.ix]).to_csv(folder / "all_versions.csv", index=False)
        with open(SCR / f"vers_{idea}.pkl", "wb") as f:
            pickle.dump({"vers": vers, "df": df, "pick": pick}, f)
        R.log_trials(FOLDER[idea], [f"{key}|{v['name']}" for v in vers for key in KEYS],
                     WINDOW.get(idea, "p1-p3 to 2025-12-31 (pick on p1)"))
        on = PICK_ON[idea]
        cols = ["name", "robust", f"{on}_p1", f"{on}_p2", f"{on}_p3", "ES_p1", "ES_p2", "ES_p3", "NQ_p1", "NQ_p2",
                "NQ_p3", f"{on}_n_p1", f"{on}_n_p3"]
        print(f"== idea {idea}: {len(vers)} versions x 2 markets, {time.time() - t0:.0f}s; pick:",
              None if pick is None else df.loc[pick, "name"], flush=True)
        with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60):
            print(df[cols].round(2).to_string(), flush=True)


if __name__ == "__main__":
    step = sys.argv[1]
    ideas = [int(x) for x in sys.argv[2:]] or [15, 16, 17, 18, 19, 20]
    if step == "grid":
        grid_step(ideas)


# ------------------------------------------------------------------ Yahoo 1993-2012 gate (ideas 15, 16)
def yahoo_bars(t, start, end="2012-11-30"):
    d = pd.read_csv(data.YAHOO / f"{t}.csv")
    d["date"] = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    d = d[(d.date >= np.datetime64(start)) & (d.date <= np.datetime64(end))].dropna(subset=["open", "high", "low", "close"])
    d = d[np.isin(d.date.values, cal.nyse_days(start, end)) & (d.open > 0)].reset_index(drop=True)
    o, c = d.open.to_numpy(float), d.close.to_numpy(float)
    h = np.maximum.reduce([d.high.to_numpy(float), o, c]); l = np.minimum.reduce([d.low.to_numpy(float), o, c])
    dates = d.date.values.astype("datetime64[D]")
    return dates, o, h, l, c, I.data.d2lib.atr(h, l, c, 14)


def gate_step():
    days, th = I.th_calendar()
    rows = []
    for t, start in (("SPY", "1993-01-29"), ("QQQ", "1999-03-10")):
        dates, o, h, l, c, atr = yahoo_bars(t, start)
        dint = dates.astype(np.int64)
        thd = data.align(pd.Series(th, index=days), dates, limit=0)
        for ix, p in I.grid(I.I15):
            a, b, side, xi, xp, how, pnl = I.run15_bars(o, h, l, c, dint, atr, thd, p)
            net = pnl.copy(); np.add.at(net, xi, -0.02)
            rows.append({"idea": 15, "mkt": t, "name": I.vname("T", p), "trades": len(a), "sum_pct": net.sum(),
                         "sharpe": R.lc.sharpe(net), "main": p == {"s": 0.005, "N": 5, "side": "both"}})
        T_idx = I.month_table(dates)
        for ix, p in I.grid(I.I16):
            if p["entry"] != "close_D-1":
                continue
            plan = I.plan16(dates, c, T_idx, p)
            a = np.array([x[0] for x in plan], np.int64); b = np.array([x[1] for x in plan], np.int64)
            ok = np.isfinite(atr[a])
            a, b = a[ok], b[ok]
            side = np.ones(len(a), np.int64)
            nanv = np.full(len(a), np.nan)
            xi, xp, how, pnl = E.daily_walk(o, h, l, c, dint, a, b, side, c[a] - 3 * atr[a], c[a].copy(), nanv, nanv)
            net = pnl.copy(); np.add.at(net, xi, -0.02)
            rows.append({"idea": 16, "mkt": t, "name": I.vname("D", p), "trades": len(a), "sum_pct": net.sum(),
                         "sharpe": R.lc.sharpe(net),
                         "main": p == {"theta": "0", "entry": "close_D-1", "exit": "T+3", "cal": "adjusted"}})
    df = pd.DataFrame(rows)
    for idea in (15, 16):
        x = df[df.idea == idea]
        x.to_csv(OUT / FOLDER[idea] / "gate_all_versions.csv", index=False)
        R.log_trials(FOLDER[idea], [f"{r.mkt}|{r.name}" for r in x.itertuples()], "Yahoo gate 1993-2012 (0.02%)")
        with pd.option_context("display.width", 200, "display.max_rows", 200):
            print(x.round(3).to_string())


if __name__ == "__main__" and sys.argv[1] == "gate":
    gate_step()


# ------------------------------------------------------------------ random-walk check (CLAUDE.md 7d)
def rw_step(seeds=(1, 2, 3)):
    sys.path.insert(0, str(data.LAB / "scripts" / "research_bots" / "round5" / "mnq"))
    import r5m_core as core
    import lab_checks as lc
    rows = []
    for seed in seeds:
        _CTX.clear()
        _CTX["rw"] = True
        for j, key in enumerate(KEYS):
            px0 = 1500.0 if key == "ES" else 3000.0
            m = lc.random_walk_bars(3400, seed=seed * 10 + j, start="2012-12-03", session="24h", price0=px0)
            m = m[m.ts_event < data.CUT].reset_index(drop=True)
            _CTX[key] = data.Mkt(m, key)
            _CTX[f"grid_{key}"] = core.Grid(m)
        for idea in (15, 16, 17, 18, 19, 20):
            vers = build(idea)
            sets = {key: event_sets(mkt(key)) for key in KEYS}
            for v in vers:
                runs = runs_of(v, sets)
                for key in KEYS:
                    k = mkt(key)
                    tr, g = runs[key]
                    rows.append({"seed": seed, "idea": idea, "mkt": key, "name": v["name"], "trades": len(tr),
                                 "gross_sharpe": R.lc.sharpe(g),
                                 "gross_mean_pct": float(R.trade_pct(tr, key, None).mean()) if len(tr) else np.nan,
                                 "real_sharpe": R.lc.sharpe(R.net(g, tr, key, cost="real"))})
        print("seed", seed, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "random_walk_all_versions.csv", index=False)
    s = df.groupby("idea").agg(versions=("name", "size"), mean_gross_sharpe=("gross_sharpe", "mean"),
                               share_gross_positive=("gross_sharpe", lambda x: (x > 0).mean()),
                               max_gross_sharpe=("gross_sharpe", "max"), mean_gross_trade_pct=("gross_mean_pct", "mean"),
                               mean_real_sharpe=("real_sharpe", "mean"))
    s.to_csv(OUT / "random_walk_summary.csv")
    print(s.round(3).to_string())


if __name__ == "__main__" and sys.argv[1] == "rw":
    rw_step()
