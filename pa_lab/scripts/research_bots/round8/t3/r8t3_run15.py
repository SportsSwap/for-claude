"""Run idea 15 (calendar sweep) and write results/research_bots/round8/t3/i15_asx_calendar/RESULTS_tables.md."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_build as B  # noqa: E402
import r8t3_data as D  # noqa: E402
import r8t3_i15 as I  # noqa: E402
import r8t3_report as R  # noqa: E402
import r8t3_stats as S  # noqa: E402
from r8t3_stats import lc  # noqa: E402

OUT = S.LAB / "results" / "research_bots" / "round8" / "t3" / "i15_asx_calendar"
COLS = ["name", "n_p1", "n_p2", "n_p3", "sh_p1", "sh_p2", "sh_p3", "sh_all", "bp_p1", "bp_p2", "bp_p3"]


def summ(t, dates, v):
    r = {**v, **S.period_row(t, dates, "ap")}
    for c in ("mini", "bp20"):
        pr = S.period_row(t, dates, c)
        r.update({f"{c}_bp_{p}": pr[f"bp_{p}"] for p in ("p1", "p2", "p3", "all")})
    r["win"] = float((S.net(t, "ap") > 0).mean()) if len(t) else np.nan
    r["A$_AP_total"] = float(S.dollars(t, "ap").sum()) if len(t) else 0.0
    return r


def main(n_pl=1000):
    g = B.get("grid")
    dates = g.dates
    cal = I.asx_calendar("1992-11-01")
    lab_cal = cal[(cal.date >= "2013-01-07")]
    ev, kd = I.event_days(lab_cal)
    idx = {d: i for i, d in enumerate(dates)}
    ev_rows = [idx[d] for d in ev if d in idx]
    L = ["# Idea 15 - ASX calendar sweep (R8-T3, run 2026-12-24)", "",
         "Cheap check, few trades expected. Main cost SPI AP 2.24 pts. Clock market orders only (strict = TradingView).",
         "", "## 15a - index event day short into the close", "",
         f"Event days 2013-2025: {len(ev)} ({(kd == 'SP').sum()} S&P/ASX quarterly, {(kd == 'MSCI').sum()} MSCI rule-of-"
         f"thumb); in the Dukascopy grid: {len(ev_rows)}.", ""]
    rows = []
    trades = {}
    okw = (g.full("15:10", "16:12") >= 0.8)
    for v in I.event_versions():
        t = I.event_trades(g, ev_rows, v["E"])
        trades[v["name"]] = t
        rows.append(summ(t, dates, v))
        # skipped
    skipped = len(ev_rows) - len(trades[I.event_versions()[0]["name"]])
    L += [f"Event days skipped by the thin-data rule (15:10-16:12 < 80% full) or missing prices: {skipped} "
          f"(+ {len(ev) - len(ev_rows)} not in the grid at all).", ""]
    df = pd.DataFrame(rows)
    df["pickable"] = True
    L += [S.md(df[COLS + ["win", "A$_AP_total", "mini_bp_all", "bp20_bp_all"]]), ""]
    df["family"] = "EV"
    df, best = S.pick(df, {"EV": ["E"]}, min_n=20)
    pk = df.loc[best]; t = trades[pk["name"]]
    # placebos: other Fridays, all other days
    wd = (dates.astype(np.int64) + 3) % 7
    evs = set(ev_rows)
    fri = [i for i in np.flatnonzero(wd == 4) if i not in evs]
    oth = [i for i in range(len(dates)) if i not in evs]
    E = int(pk["E"])
    tf, to = I.event_trades(g, fri, E), I.event_trades(g, oth, E)
    sp = [r for r, k in zip([idx.get(d) for d in ev], kd) if r is not None and k == "SP"]
    ms = [r for r, k in zip([idx.get(d) for d in ev], kd) if r is not None and k == "MSCI"]
    ts, tm = I.event_trades(g, sp, E), I.event_trades(g, ms, E)
    pr = lambda x: (f"{len(x)} trades, gross {S.net(x, 'gross').mean() * 1e4:.1f} bp, net AP "
                    f"{S.net(x, 'ap').mean() * 1e4:.1f} bp a trade, win {np.mean(S.net(x, 'ap') > 0):.0%}")
    L += [f"### Pick (robust p1 score of the 2 = their average, so the better own p1 Sharpe): {pk['name']} - p1 Sharpe {pk['sh_p1']:.2f} "
          f"({'passes' if pk['sh_p1'] >= 0.3 else 'FAILS'} the 0.3 screen)", "",
          f"- Event days: {pr(t)}", f"- of which S&P/ASX quarterly days: {pr(ts)}", f"- of which MSCI days: {pr(tm)}",
          f"- Placebo, all other Fridays: {pr(tf)}", f"- Placebo, all other ASX days: {pr(to)}", ""]
    # random-day placebo p (same count per year, mean net per trade)
    rng = np.random.default_rng(15)
    yr = g.year
    pool_all = np.array(oth)
    vals = I.event_trades(g, list(pool_all), E)
    rv = pd.Series(S.net(vals, "ap"), index=vals.day.to_numpy())
    real = S.net(t, "ap").mean()
    ty = yr[t.day.to_numpy()]
    sims = np.zeros(n_pl)
    for b in range(n_pl):
        acc = []
        for y in np.unique(ty):
            pool = rv.index.to_numpy()[yr[rv.index.to_numpy()] == y]
            acc.append(rv.loc[rng.choice(pool, (ty == y).sum(), replace=False)].to_numpy())
        sims[b] = np.concatenate(acc).mean()
    pval = (1 + (sims >= real).sum()) / (1 + n_pl)
    tt = lc.ttest_R(S.net(t, "ap"), 2)
    L += [f"- Random-day placebo (same count per year, {n_pl} draws, mean net a trade): p {pval:.3f}. t-test t "
          f"{tt['t']:.2f}, Bonferroni x2 p {tt['p_bonf']:.3f}.", "", "Per year (AP):", "", S.md(S.per_year(t, dates)), "",
          "Dollars on 1 contract:", "", R.dollar_md(t, dates), ""]
    ct = R.cost_table({"AP": (t, "ap"), "mini": (t, "mini"), "0.005%": (t, "bp05"), "0.02%": (t, "bp20"),
                       "2x": (t, "2x"), "bad fills": (t, "bad"), "gross": (t, "gross")}, dates)
    L += [S.md(ct), ""]
    vd_a, why_a = R.verdict(ct.iloc[0], ct.iloc[3], pval if pk["sh_p1"] >= 0.3 else None)
    L += [f"**15a verdict: {vd_a}**" + (": " + "; ".join(why_a) if why_a else ""), ""]
    # ---------------- 15b
    L += ["## 15b - end of financial year (buy late June, sell in July)", "", "### Old-years gate: ^AXJO 1993-2012", ""]
    gate = []
    for v in I.eofy_versions():
        gd = I.eofy_gate(cal, v["En"], v["Ex"])
        gate.append({"name": v["name"], "years": len(gd), "mean net %": gd.net_pct.mean(), "sum net %": gd.net_pct.sum(),
                     "win": (gd.net_pct > 0).mean()})
    gate = pd.DataFrame(gate)
    L += [S.md(gate), ""]
    rows_b, tb = [], {}
    for v in I.eofy_versions():
        t2, sk = I.eofy_trades(g, lab_cal, v["En"], v["Ex"])
        tb[v["name"]] = t2
        r = summ(t2, dates, v); r["skipped_years"] = ",".join(map(str, sk))
        rows_b.append(r)
    db = pd.DataFrame(rows_b)
    db["family"] = "EOFY"; db["pickable"] = True
    db["Ei"] = (db.En == 1).astype(int); db["Xi"] = (db.Ex == 10).astype(int)
    db, b2 = S.pick(db, {"EOFY": ["Ei", "Xi"]}, min_n=5)
    L += ["### Lab window (Dukascopy, 2013-2025)", "", S.md(db[COLS + ["robust", "win", "A$_AP_total", "skipped_years"]]), ""]
    pk2 = db.loc[b2]; t2 = tb[pk2["name"]]
    gate_ok = gate.loc[b2, "sum net %"] > 0
    L += [f"Pick (best robust p1 score): {pk2['name']}; p1 Sharpe {pk2['sh_p1']:.2f}; old-years gate "
          f"{'PASSED' if gate_ok else 'FAILED (lost money 1993-2012) -> dead'}.", "",
          "Per trade:", ""]
    tt2 = t2.copy(); tt2["entry"] = dates[tt2.day]; tt2["exit"] = dates[tt2.xday]
    tt2["net_%"] = S.net(t2, "ap") * 100; tt2["A$_AP"] = S.dollars(t2, "ap")
    L += [S.md(tt2[["entry", "exit", "ep", "xp", "net_%", "A$_AP"]]), ""]
    # placebo: random 2-week holds in other months, same row offsets
    off = (t2.xday - t2.day).to_numpy()
    mo = dates.astype("datetime64[M]").astype(int) % 12 + 1
    cand = np.flatnonzero(~np.isin(mo, [6, 7]))
    sims2 = np.zeros(n_pl)
    for b in range(n_pl):
        st = rng.choice(cand[cand < len(dates) - 15], len(off))
        en = np.minimum(st + off, len(dates) - 1)
        sims2[b] = np.mean(g.dC[en] / g.dC[st] - 1 - S.AP_RT / g.dC[st])
    real2 = S.net(t2, "ap").mean()
    p2 = (1 + (sims2 >= real2).sum()) / (1 + n_pl)
    L += [f"- Placebo (random holds of the same length in other months, {n_pl} draws): real {real2 * 100:.2f}% a trade, "
          f"placebo mean {np.nanmean(sims2) * 100:.2f}%, p {p2:.3f}. {len(t2)} trades: no luck test can pass.", ""]
    ct2 = R.cost_table({"AP": (t2, "ap"), "0.02%": (t2, "bp20"), "mini": (t2, "mini")}, dates)
    L += [S.md(ct2), ""]
    if not gate_ok:
        vd_b, why_b = "DEAD at the old-years gate", ["lost money on ^AXJO 1993-2012"]
    else:
        vd_b, why_b = R.verdict(ct2.iloc[0], ct2.iloc[1], p2 if pk2["sh_p1"] >= 0.3 else None)
    L += [f"**15b verdict: {vd_b}**" + (": " + "; ".join(why_b) if why_b else ""), ""]
    rw = OUT / "random_walk.csv"
    if rw.exists():
        d = pd.read_csv(rw)
        L += [f"Random walk: mean gross Sharpe {d.sh_gross.mean():.2f} over {len(d)} version-seeds.", ""]
    (OUT / "RESULTS_tables.md").write_text("\n".join(L))
    with open(D.SCR / "i15_final.pkl", "wb") as fh:
        pickle.dump({"a": (pk["name"], vd_a, why_a, ct), "b": (pk2["name"], vd_b, why_b, ct2), "gate": gate}, fh)
    print("\n".join(L))


if __name__ == "__main__":
    main()
