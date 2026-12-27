"""i11c runner: `main` = versions, picks, reports, placebos, luck; `shuffle SEED N` = slot shuffle draws; `log` = trials.
Run from pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/intraday11/i11c_run.py main
"""
import csv
import datetime as dt
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11c_core as C  # noqa: E402
import lab_checks as lc  # noqa: E402

R7 = C.R7
BAR = 0.3


def versions(G):
    """{rule: [(grid index, name, function(G, tv) -> trades)]} in declared order, as-sent index per rule."""
    o, pres = C.fomc()
    rows = np.searchsorted(G["cal"], o)
    inn = (rows < len(G["cal"])) & (G["cal"][np.minimum(rows, len(G["cal"]) - 1)] == o)
    rows, pres = rows[inn], pres[inn]
    i10 = [((a, b), f"{dn}, sell {xn}", lambda G, tv, r=r, x=x: C.i10_trades(G, r, x=x))
           for a, (dn, r) in enumerate((("all Fed days", rows), ("press conference days", rows[pres])))
           for b, (xn, x) in enumerate((("14:25", 295), ("14:55", 325), ("15:55", 385)))]
    i18 = [((a, b), f"RSI {lo}/{hi}, first {m} min", lambda G, tv, lo=lo, hi=hi, m=m: C.i18_trades(G, lo, hi, m, tv=tv))
           for a, (lo, hi) in enumerate(((20, 80), (30, 70))) for b, m in enumerate((30, 60))]
    i11 = [((a,), f"last {x} + first {y} days", lambda G, tv, x=x, y=y: C.i11_trades(G, C.i11_rows(G, x, y)))
           for a, (x, y) in enumerate(((1, 3), (2, 2), (3, 3)))]
    return {"I10": i10, "I18": i18, "I11": i11}


SENT = {"I10": (0, 1), "I18": (1, 1), "I11": (0,)}


def jr(o, f):
    def dflt(x):
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, (np.floating,)):
            return float(x)
        if isinstance(x, (np.bool_,)):
            return bool(x)
        if isinstance(x, np.ndarray):
            return x.tolist()
        raise TypeError(type(x))
    f.write_text(json.dumps(o, indent=1, default=dflt))


def rets(tr, rule):
    """Net R per trade (I10, I18: profit / stop distance); I11 has no stop: net % of price."""
    if rule == "I11":
        return R7.pct(tr, "main")
    return (R7.gross_pts(tr) - tr["cpt"]).to_numpy() / tr["risk"].to_numpy()


def report(tr, days, rule, sd):
    r = {"row": C.row(tr, days), "dollars": R7.dollar_report(tr, days), "costs": R7.cost_table(tr, days),
         "hold": R7.hold_minutes(tr), "stopped_share": round(float(tr["hit"].mean()), 3) if len(tr) else None}
    u = C.usd(tr)
    r["dollars_by_period"] = {}
    for p, a, b in C.BOUNDS:
        s = ((tr["day"] >= a) & (tr["day"] < b)).to_numpy()
        x = u[s]
        r["dollars_by_period"][p] = {"trades": int(s.sum()), "usd": round(float(x.sum())), "drop": round(C.drop(x)),
                                     "streak": C.longest(x), "win": round(float((x > 0).mean()), 3) if len(x) else None}
    q = rets(tr, rule)
    r["ttest_all"] = lc.ttest_R(q, C.BONF_N)
    s = (tr["day"] < C.d(2019, 5, 1)).to_numpy()
    r["ttest_U"] = lc.ttest_R(q[s], C.BONF_N)
    r["order_mc_usd"] = C.trade_order_usd(u)
    r["deflated"] = C.deflated(C.daily(tr, days), R7.n_trials(), sd)
    return r


def bench(G):
    days = G["days"]
    out = {}
    g = np.flatnonzero(G["good"])
    cl = G["c"][g, G["send"][g] - 1]
    gap = np.r_[True, np.diff(days) > 5]
    prev = np.r_[np.nan, cl[:-1]]; prev[gap] = np.nan
    pts = np.nan_to_num(cl - prev); pct = np.nan_to_num(cl / prev - 1) * 100
    ser = {"hold 1 MNQ": (pct, pts * 2)}
    t = C.i11_trades(G, np.arange(len(G["cal"])), e=0)
    a = np.zeros(len(days)); np.add.at(a, np.searchsorted(days, t["day"]), C.usd(t))
    ser["long every 09:30-16:00"] = (C.daily(t, days), a)
    try:
        for q in ("momentum4", "momentum_cross"):
            sys.path.insert(0, str(C.LAB / "scripts" / "research_bots" / q))
        import mom4a_lab as M
        H = M.load_G()                                                 # unlocks by itself (logged)
        p, pc = M.pick54(H)
        hd = np.asarray(H["days"])
        x = pd.Series(pc, hd).groupby(level=0).sum(); y = pd.Series(p * 2, hd).groupby(level=0).sum()
        out["_54days"] = hd
        ser["#54"] = (pc, p * 2)
    except Exception as e:                                             # noqa: BLE001
        out["#54_error"] = repr(e)
    for nm, (pc, us) in ser.items():
        dd = out["_54days"] if nm == "#54" else days
        out[nm] = {"sharpe": {}, "usd_year": {}, "worst_drop": round(C.drop(us))}
        for pn, s, e in C.BOUNDS:
            m = (dd >= s) & (dd < e)
            out[nm]["sharpe"][pn] = round(lc.sharpe(pc[m]), 2)
            out[nm]["usd_year"][pn] = round(float(us[m].sum()) / C.years(s, e, dd))
    out.pop("_54days", None)
    np.savez(C.SCR / "bench.npz", days=days, hold=ser["hold 1 MNQ"][1], hold_pct=ser["hold 1 MNQ"][0])
    return out


def sh_from(sum_, sq, n):
    m = sum_ / n; v = (sq - n * m * m) / (n - 1)
    return m / np.sqrt(v) * np.sqrt(252)


def placebo(G, tr, pool, draws, per):
    """p of the real whole-period Sharpe against sets of pool rows; draws = matrix of indices into pool (frame)."""
    a, b = {n: (s, e) for n, s, e in C.BOUNDS}[per]
    n = int(((G["days"] >= a) & (G["days"] < b)).sum())
    x = R7.pct(pool, "main"); u = C.usd(pool); ok = ((pool["day"] >= a) & (pool["day"] < b)).to_numpy()
    x = np.r_[np.where(ok, x, 0), 0.0]; u = np.r_[np.where(ok, u, 0), 0.0]
    s = sh_from(x[draws].sum(axis=1), (x[draws] ** 2).sum(axis=1), n)
    real = C.sharpe(tr, G["days"], per=per)
    rs = ((tr["day"] >= a) & (tr["day"] < b)).to_numpy()
    return {"real_sharpe": round(real, 3), "placebo_median": round(float(np.median(s)), 3),
            "placebo_p95": round(float(np.percentile(s, 95)), 3), "p": round(float((1 + (s >= real).sum()) / (1 + len(s))), 4),
            "real_usd": round(float(C.usd(tr)[rs].sum())), "placebo_median_usd": round(float(np.median(u[draws].sum(axis=1))))}


def placebo_i10(G, tr, x, n=10000, seed=7):
    allf, _ = C.fomc()
    pool = C.i10_trades(G, np.flatnonzero(~np.isin(G["cal"], allf)), x=x)
    key = lambda q: np.array([dt.date.fromordinal(int(v)).year * 10 + dt.date.fromordinal(int(v)).weekday() for v in q])  # noqa: E731
    kp = key(pool["day"]); kt = pd.Series(key(tr["day"])).value_counts()
    rng = np.random.default_rng(seed)
    cols = []
    for k, m in kt.items():
        ix = np.flatnonzero(kp == k)
        cols.append(ix[np.argsort(rng.random((n, len(ix))), axis=1)[:, :m]])
    dr = np.concatenate(cols, axis=1)
    out = {p: placebo(G, tr, pool, dr, p) for p in ("all", "U", "p1", "p2", "p3")}
    out["other_days_same_trade"] = C.row(pool, G["days"])
    return out


def placebo_i11(G, tr, a, b, n=10000, seed=8):
    pool = C.i11_trades(G, np.arange(len(G["cal"])))
    at = np.full(len(G["cal"]), len(pool)); at[np.searchsorted(G["cal"], pool["day"])] = np.arange(len(pool))
    fe, fs = C.month_pos(G["cal"])
    ym = np.cumsum(fs == 1)
    rng = np.random.default_rng(seed)
    cols = []
    for m in np.unique(ym):
        r = np.flatnonzero(ym == m)
        L = a + b
        starts = r[(fs[r] > b) & (fe[r] - (L - 1) > a)]
        if len(starts) == 0:
            continue
        s = rng.choice(starts, n)
        cols += [at[s + j] for j in range(L)]
    dr = np.stack(cols, axis=1)
    out = {p: placebo(G, tr, pool, dr, p) for p in ("all", "U", "p1", "p2", "p3")}
    out["shifts"] = {}
    for k in range(-10, 11):
        t = C.i11_trades(G, C.i11_rows(G, a, b, k))
        out["shifts"][k] = {p: round(C.sharpe(t, G["days"], per=p), 2) for p in ("U", "p1", "p2", "p3", "all")}
    return out


def day_table(G):
    fe, fs = C.month_pos(G["cal"])
    out = {}
    for k in list(range(-8, 0)) + list(range(1, 9)):
        t = C.i11_trades(G, np.flatnonzero(fe == -k if k < 0 else fs == k))
        u = C.usd(t); o = {}
        for p in ("U", "seen", "all"):
            s, e = {n: (x, y) for n, x, y in C.BOUNDS}[p]
            m = ((t["day"] >= s) & (t["day"] < e)).to_numpy()
            pc = R7.pct(t)[m]
            o[p] = {"n": int(m.sum()), "usd_trade": round(float(u[m].mean()), 1), "pct": round(float(pc.mean()), 3),
                    "t": round(float(pc.mean() / pc.std(ddof=1) * len(pc) ** .5), 2)}
        out[k] = o
    return out


def save_trades(tr, f):
    t = tr[["day", "side", "entry", "exit", "ebar", "xbar", "risk", "hit"]].copy()
    hm = lambda b: f"{(570 + int(b)) // 60:02d}:{(570 + int(b)) % 60:02d}"  # noqa: E731
    t["date"] = [dt.date.fromordinal(int(x)).isoformat() for x in t["day"]]
    t["entry_minute_ny"] = [hm(x) for x in t["ebar"]]; t["exit_minute_ny"] = [hm(x) for x in t["xbar"]]
    t["usd_net"] = C.usd(tr).round(2); t["pct_net"] = R7.pct(tr).round(5)
    t[["date", "side", "entry", "exit", "entry_minute_ny", "exit_minute_ny", "risk", "hit", "usd_net", "pct_net"]].round(
        5).to_csv(f, index=False)


def main():
    G = C.load(); days = G["days"]
    V = versions(G)
    tabs, trs = {}, {}
    for rule, vs in V.items():
        rows = []
        for ix, nm, fn in vs:
            for way in ("strict", "tradingview"):
                t = fn(G, way == "tradingview")
                trs[(rule, ix, way)] = t
                rows.append({"rule": rule, "version": nm, "as_sent": ix == SENT[rule], "fills": way, "ix": ix, **C.row(t, days)})
        tab = pd.DataFrame(rows)
        rb = lc.robust({ix: C.sharpe(trs[(rule, ix, "strict")], days, per="p1") for ix, _, _ in vs})
        tab.insert(4, "p1_robust", [round(rb[i], 4) for i in tab.ix])
        s = tab[tab.fills == "strict"].sort_values("p1_robust", ascending=False, kind="stable")
        pick = s.iloc[0]["ix"]
        tab.insert(5, "pick", [i == pick for i in tab.ix])
        tabs[rule] = tab
    sd = float(np.std([r for t in tabs.values() for r in t[t.fills == "strict"].all_sharpe], ddof=1))
    B = bench(G)
    for rule, tab in tabs.items():
        o = C.OUT / rule; o.mkdir(parents=True, exist_ok=True)
        tab.drop(columns="ix").to_csv(o / "versions.csv", index=False)
        st = tab[tab.fills == "strict"]
        pick = st[st.pick].iloc[0]["ix"]
        rep = {"rule": rule, "calendar_days": len(G["cal"]), "days_counted": len(days), "benchmarks": B,
               "versions": len(st), "positive": {p: int((st[f"{p}_sharpe"] > 0).sum()) for p, _, _ in C.BOUNDS},
               "positive_in_p1_p2_p3": int(((st.p1_sharpe > 0) & (st.p2_sharpe > 0) & (st.p3_sharpe > 0)).sum()),
               "sd_versions": sd, "pick": st[st.pick].iloc[0]["version"], "as_sent": st[st.as_sent].iloc[0]["version"],
               "pick_p1_robust": float(st[st.pick].iloc[0]["p1_robust"])}
        for tag, ix in (("as_sent", SENT[rule]), ("pick", pick)):
            t = trs[(rule, ix, "strict")]
            rep[f"{tag}_strict"] = report(t, days, rule, sd)
            rep[f"{tag}_tradingview"] = report(trs[(rule, ix, "tradingview")], days, rule, sd)
            save_trades(t, o / f"trades_{tag}.csv")
            ex = {}
            if rule == "I10":
                rws = np.searchsorted(G["cal"], C.fomc()[0]); rws = rws[G["cal"][np.minimum(rws, len(G["cal"]) - 1)] == C.fomc()[0]]
                pres = C.fomc()[1][np.isin(C.fomc()[0], G["cal"])]
                use, non = (rws, rws[~pres]) if ix[0] == 0 else (rws[pres], rws[~pres])
                x = (295, 325, 385)[ix[1]]
                ex["skipped_dates"] = [dt.date.fromordinal(int(q)).isoformat() for q in G["cal"][use] if q not in set(t["day"])]
                for tk in (5, 10):
                    ex[f"exit_{tk}_extra_ticks"] = {p: round(C.sharpe(t, days, per=p, extra=tk * .25), 3) for p in ("U", "p1", "p2", "p3", "all")}
                    ex[f"exit_{tk}_extra_ticks"]["usd_trade"] = round(float((C.usd(t) - tk * .5).mean()), 2)
                ex["no_stop"] = C.row(C.i10_trades(G, use, x=x, stop=0), days)
                ex["days_without_press_conference"] = C.row(C.i10_trades(G, non, x=x), days)
                ex["press_conference_days"] = C.row(C.i10_trades(G, rws[pres], x=x), days)
                ex["13:55_to_14:00_only"] = C.row(C.i10_trades(G, use, x=270), days)
                ex["14:00_to_exit_only"] = C.row(C.i10_trades(G, use, e=270, x=x), days)
                ex["chart_15m_13:45_15:00"] = C.row(C.i10_trades(G, use, e=255, x=330), days)
                ex["chart_30m_13:30_15:00"] = C.row(C.i10_trades(G, use, e=240, x=330), days)
                ex["placebo"] = placebo_i10(G, t, x)
            elif rule == "I11":
                a, b = ((1, 3), (2, 2), (3, 3))[ix[0]]
                ex["entry_09:35"] = C.row(C.i11_trades(G, C.i11_rows(G, a, b), e=5), days)
                ex["entry_10:00"] = C.row(C.i11_trades(G, C.i11_rows(G, a, b), e=30), days)
                rw = C.i11_rows(G, a, b)
                ex["window_days"] = len(rw); ex["skipped_days"] = len(rw) - len(t)
                ex["all_other_days"] = C.row(C.i11_trades(G, np.setdiff1d(np.arange(len(G["cal"])), rw)), days)
                ex["placebo"] = placebo_i11(G, t, a, b)
                ex["each_day_of_month"] = day_table(G)
            else:
                lo, hi = ((20, 80), (30, 70))[ix[0]]; m = (30, 60)[ix[1]]
                z = G["lbr_p"]
                ex["no_stop"] = C.row(C.i18_trades(G, lo, hi, m, stop=False), days)
                with np.errstate(invalid="ignore"):
                    for nm, sg in (("buy_break_when_RSI_not_low", np.where(z >= lo, 1, 0)), ("buy_break_when_RSI_low", np.where(z < lo, 1, 0)),
                                   ("sell_break_when_RSI_not_high", np.where(z <= hi, -1, 0)), ("sell_break_when_RSI_high", np.where(z > hi, -1, 0))):
                        ex[nm] = C.row(C.i18_trades(G, rng=m, side=sg), days)
                    ex["signal_days"] = int(((z < lo) | (z > hi)).sum())
                    ex["signal_days_with_missing_minutes"] = int((((z < lo) | (z > hi)) & ~(G["full"] & G["good"])).sum())
            rep[f"{tag}_extra"] = ex
        jr(rep, o / "report.json")
        c = ["version", "fills", "as_sent", "pick", "p1_robust"] + [f"{p}_{q}" for p in ("U", "p1", "p2", "p3", "all") for q in ("sharpe",)] + ["p1_trades", "p2_trades", "p3_trades", "all_usd_year", "U_usd_year", "all_usd_trade", "all_hi"]
        print(tab[c].to_string())
    print(json.dumps(B, indent=0))


def shuffle(seed, n):
    G = C.load(); V = versions(G)
    names = [(r, ix) for r, vs in V.items() for ix, _, _ in vs]
    f = C.SCR / f"shuf_{seed}.csv"
    rng = np.random.default_rng(1000 + seed)
    out = []
    for i in range(n):
        S = C.shuffled(G, rng)
        out.append([C.sharpe(fn(S, False), S["days"]) for vs in V.values() for _, _, fn in vs])
        if i % 10 == 9 or i == n - 1:
            pd.DataFrame(out, columns=[f"{r}|{ix}" for r, ix in names]).to_csv(f, index=False)
    print(seed, n, "done")


def luck():
    """Fold the slot shuffles into the three report.json files."""
    S = pd.concat([pd.read_csv(f) for f in sorted(C.SCR.glob("shuf_*.csv"))], ignore_index=True)
    G = C.load(); V = versions(G)
    real = {f"{r}|{ix}": C.sharpe(fn(G, False), G["days"]) for r, vs in V.items() for ix, _, fn in vs}
    for rule in V:
        f = C.OUT / rule / "report.json"; rep = json.loads(f.read_text())
        cols = [c for c in S if c.startswith(rule)]
        o = {"draws": len(S)}
        tab = pd.read_csv(C.OUT / rule / "versions.csv"); st = tab[tab.fills == "strict"].reset_index(drop=True)
        for tag in ("as_sent", "pick"):
            c = cols[int(st.index[st[tag]][0])]
            o[tag] = {"real": round(real[c], 3), "shuffle_median": round(float(S[c].median()), 3),
                      "single_p": round(float((1 + (S[c] >= real[c]).sum()) / (1 + len(S))), 4),
                      "family_p_rule": round(float((1 + (S[cols].max(axis=1) >= real[c]).sum()) / (1 + len(S))), 4),
                      "family_p_my_13": round(float((1 + (S.max(axis=1) >= real[c]).sum()) / (1 + len(S))), 4)}
        rep["slot_shuffle"] = o
        jr(rep, f)
        S[cols].round(4).to_csv(C.OUT / rule / "slot_shuffle.csv", index=False)
        print(rule, json.dumps(o))


def random_walk():
    out = {}
    for seed in range(5):
        m = lc.random_walk_bars(3290, seed=seed, start="2013-01-02", session="rth")
        cal = np.array([x.toordinal() for x in pd.bdate_range("2013-01-02", periods=3290).date])
        G = C.build(m, cal, half=set())
        for nm, t in (("I10 trade on every day", C.i10_trades(G, np.arange(3290))), ("I11 (1,3)", C.i11_trades(G, C.i11_rows(G, 1, 3))),
                      ("I11 trade on every day", C.i11_trades(G, np.arange(3290))), ("I18 as sent strict", C.i18_trades(G)),
                      ("I18 as sent tradingview", C.i18_trades(G, tv=True))):
            out.setdefault(nm, []).append((R7.gross_pts(t), C.usd(t)))
    res = {}
    for nm, v in out.items():
        g = np.concatenate([a for a, _ in v]); u = np.concatenate([b for _, b in v])
        res[nm] = {"trades": len(g), "gross_pts": round(float(g.mean()), 3), "gross_t": round(float(g.mean() / g.std(ddof=1) * len(g) ** .5), 2),
                   "net_usd_trade": round(float(u.mean()), 2)}
    for rule in ("I10", "I18", "I11"):
        f = C.OUT / rule / "report.json"; rep = json.loads(f.read_text())
        rep["random_walk"] = {k: v for k, v in res.items() if k.startswith(rule)}; jr(rep, f)
    print(json.dumps(res, indent=0))


def log():
    G = C.load(); buf = io.StringIO(); w = csv.writer(buf)
    for rule, vs in versions(G).items():
        for _, nm, _ in vs:
            w.writerow(["i11c", f"intraday11_{rule}", nm, "NQ 2012-12..2025-12", dt.date.today().isoformat()])
    with open(R7.TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())
    print(buf.getvalue())


if __name__ == "__main__":
    a = sys.argv[1]
    {"main": main, "luck": luck, "rw": random_walk, "log": log}[a]() if a != "shuffle" else shuffle(int(sys.argv[2]), int(sys.argv[3]))
