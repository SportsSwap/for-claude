"""i11a runner. From pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/intraday11/i11a_run.py <step>
steps: real | shuffle <draws> <seed> | rw | luck (after the others: p values, labels, report.json) | trials (once)."""
import csv
import datetime as dt
import io
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11a_core as K  # noqa: E402
import i11a_rules as R  # noqa: E402

core, lc, SCR, OUT = K.core, K.lc, K.SCR, K.OUT
d = core.d
PER = {"U": (d(2012, 12, 1), d(2019, 5, 1)), "seen": (d(2019, 5, 1), d(2026, 1, 1)), "p1": (d(2012, 12, 1), d(2021, 10, 1)),
       "p2": (d(2021, 10, 1), d(2024, 8, 1)), "p3": (d(2024, 8, 1), d(2026, 1, 1)), "all": (d(2012, 12, 1), d(2026, 1, 1))}
RULES = {"I16": {"bar": [5, 15], "tgt": [2, 3, 5]}, "M01": {"bar": [5, 15], "tgt": [2, 3, 5]},
         "I17": {"sma": [True, False], "bar": [5, 15], "tgt": [5, 10, None]},
         "I01": {"rng": [15, 30, 60], "stop": [0.5, 1.0, 1.5]}}
SENT = {"I16": (0, 1), "M01": (0, 1), "I17": (0, 0, 1), "I01": (1, 1)}
N_BONF = 177


def grid_items(rule):
    G = list(RULES[rule].values())
    return [ix for ix in np.ndindex(*[len(x) for x in G])]


def vals(rule, ix):
    return {k: v[i] for (k, v), i in zip(RULES[rule].items(), ix)}


def name(rule, ix):
    v = vals(rule, ix)
    if rule in ("I16", "M01"):
        return f"{rule} {v['bar']}m {v['tgt']}R"
    if rule == "I17":
        return f"I17 {'SMA200' if v['sma'] else 'noSMA'} {v['bar']}m {str(v['tgt']) + 'R' if v['tgt'] else 'notarget'}"
    return f"I01 {v['rng']}m stop{v['stop']:g}x"


VERS = [(r, ix) for r in RULES for ix in grid_items(r)]


def run(g, sma, rule, ix, tv=False, **kw):
    v = vals(rule, ix)
    if rule in ("I16", "M01"):
        return R.i16(g, v["bar"], v["tgt"], agree=kw.pop("agree", rule == "M01"), tv=tv, **kw)
    if rule == "I17":
        return R.i17(g, v["bar"], v["tgt"], sma if kw.pop("use_sma", v["sma"]) else None, tv=tv, **kw)
    return R.i01(g, kw.pop("rng", v["rng"]), v["stop"], tv=tv, **kw)


_NDX = None


def sma_of(g):
    global _NDX
    if _NDX is None:
        y = core.C6.load_yahoo("^NDX")                    # cut at 31 Dec 2025
        _NDX = (y["ord"].to_numpy(np.int64), y["close"].to_numpy(float))
    return R.sma_side(g.days, g.closes(), *_NDX)


# ------------------------------------------------------------------ numbers
def cut(tr, p):
    a, b = PER[p]
    return tr[(tr["day"] >= a) & (tr["day"] < b)]


def dmask(days, p):
    return (days >= PER[p][0]) & (days < PER[p][1])


def years(p):
    return (PER[p][1] - PER[p][0]) / 365.25


def table(tr, days, cost="main"):
    pn = core.daily(tr, days, cost)
    u = core.usd(tr, cost) if len(tr) else np.zeros(0)
    du = np.zeros(len(days)); np.add.at(du, np.searchsorted(days, tr["day"].to_numpy()), u)
    out = {}
    for p in PER:
        m = dmask(days, p); s = ((tr["day"] >= PER[p][0]) & (tr["day"] < PER[p][1])).to_numpy()
        out[p] = {"sharpe": round(lc.sharpe(pn[m]), 2), "sharpe_dollars": round(lc.sharpe(du[m]), 2), "trades": int(s.sum()),
                  "usd": round(float(u[s].sum()), 0), "usd_year": round(float(u[s].sum()) / years(p), 0),
                  "usd_trade": round(float(u[s].mean()), 2) if s.any() else None,
                  "win": round(float((u[s] > 0).mean()), 3) if s.any() else None,
                  "trades_year": round(float(s.sum()) / years(p), 1)}
    return out


def recost(tr, cpt=None, ticks=0):
    t = tr.copy()
    t["cpt"] = (t["cpt"] if cpt is None else cpt) + ticks * K.TICK * (t["et"] + t["xt"])
    return t


def brief(tr, days):
    t = table(tr, days)
    return {p: {"sharpe": t[p]["sharpe"], "usd_year": t[p]["usd_year"], "usd_trade": t[p]["usd_trade"], "trades": t[p]["trades"]}
            for p in PER}


def sydney(tr, days):
    """Entry times in Sydney: share by part of the day."""
    if not len(tr):
        return {}
    ny = pd.DatetimeIndex([pd.Timestamp(dt.date.fromordinal(int(x))) + pd.Timedelta(minutes=int(b) + K.T0)
                           for x, b in zip(tr["day"], tr["ebar"])]).tz_localize(K.NY)
    s = ny.tz_convert("Australia/Sydney"); mins = s.hour * 60 + s.minute
    sh = lambda a, b: round(float(((mins >= a) & (mins < b)).mean()), 3)  # noqa: E731
    med = np.median((tr["ebar"] + K.T0).to_numpy())
    return {"entries_before_midnight": sh(22 * 60, 1440), "entries_00_to_03": sh(0, 180), "entries_03_to_08": sh(180, 480),
            "median_entry_new_york": f"{int(med) // 60:02d}:{int(med) % 60:02d}"}


def full(tr_s, tr_t, days):
    rep = {}
    for nm, tr in (("strict", tr_s), ("tradingview", tr_t)):
        hold = (tr["xbar"] - tr["ebar"] + 1)
        rep[nm] = {"periods": table(tr, days), "dollars": core.dollar_report(tr, days),
                   "dollars_U": core.dollar_report(cut(tr, "U"), days[dmask(days, "U")]),
                   "dollars_seen": core.dollar_report(cut(tr, "seen"), days[dmask(days, "seen")]),
                   "hold": {"avg_minutes": round(float(hold.mean()), 1), "median_minutes": round(float(hold.median()), 1)} if len(tr) else {},
                   "exits": {"target": int((tr["xt"] == 0).sum()), "stop_or_close": int((tr["xt"] == 1).sum())},
                   "costs": {**{c: {p: table(tr, days, c)[p]["sharpe"] for p in PER} for c in ("gross", "main", "x2", "lo", "hi", "bad")},
                             "sender_2pts": {p: v["sharpe"] for p, v in table(recost(tr, 2.0), days).items()},
                             "plus1tick": {p: v["sharpe"] for p, v in table(recost(tr, ticks=1), days).items()},
                             "usd_year": {**{k: v["usd_per_year"] for k, v in core.cost_table(tr, days).items() if "usd_per_year" in v},
                                          "sender_2pts": table(recost(tr, 2.0), days)["all"]["usd_year"],
                                          "plus1tick": table(recost(tr, ticks=1), days)["all"]["usd_year"]}},
                   "sydney": sydney(tr, days)}
    return rep


def split(tr, lab, days, names):
    """Trades of the rule without the filter, by the filter's answer at the signal, with a label-permutation p."""
    out = {}
    rr = (core.gross_pts(tr) - tr["cpt"]) / tr["risk"]
    u = core.usd(tr)
    rng = np.random.default_rng(0)
    for p in PER:
        m = ((tr["day"] >= PER[p][0]) & (tr["day"] < PER[p][1])).to_numpy()
        row = {}
        for k, nm in names.items():
            s = m & (lab == k)
            row[nm] = {"trades": int(s.sum()), "usd_trade": round(float(u[s].mean()), 2) if s.any() else None,
                       "avg_R": round(float(rr[s].mean()), 3) if s.any() else None, "usd": round(float(u[s].sum()), 0),
                       "sharpe": round(lc.sharpe(core.daily(tr[s], days)[dmask(days, p)]), 2)}
        x = rr[m].to_numpy(); keep = (lab == 1)[m]
        if keep.any() and (~keep).any():
            real = x[keep].mean() - x[~keep].mean()
            sims = np.empty(10000)
            for i in range(10000):
                q = rng.permutation(keep); sims[i] = x[q].mean() - x[~q].mean()
            row["p_random_split_this_good"] = round(float((1 + (sims >= real).sum()) / 10001), 4)
        out[p] = row
    return out


def pick(rule, T):
    sh = {ix: T[(rule, ix)]["p1"]["sharpe_raw"] for ix in grid_items(rule)}
    rb = lc.robust(sh)
    el = [ix for ix in rb if T[(rule, ix)]["p1"]["trades"] >= 30]
    return max(el, key=lambda ix: rb[ix]), rb


# ------------------------------------------------------------------ benchmarks
def benchmarks(g):
    days = g.days; c = g.closes(); o = g.o[:, K.C0930]
    gap = np.r_[99, np.diff(days)] > 5
    hold = np.where(gap, 0.0, np.r_[0.0, np.diff(c)])
    prev = np.r_[c[0], c[:-1]]
    ses = c - o - 1.12
    out = {}

    def stat(pts, base):
        r = {}
        for p in PER:
            m = dmask(days, p); eq = np.cumsum(2 * pts[m])
            r[p] = {"sharpe": round(lc.sharpe((pts / base * 100)[m]), 2), "usd_year": round(float(2 * pts[m].sum()) / years(p), 0),
                    "worst_drop": round(float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()), 0)}
        return r
    out["holding 1 MNQ"] = stat(hold, prev)
    out["long every 09:30-16:00 session"] = stat(ses, o)
    f = pd.read_csv(K.LAB / "results" / "research_bots" / "momentum_cross" / "pick_trades.csv")
    pts = np.zeros(len(days)); base = c.copy()
    e = pd.to_datetime(f["entry_utc"], utc=True).dt.tz_convert(K.NY); x = pd.to_datetime(f["exit_utc"], utc=True).dt.tz_convert(K.NY)

    def di(t):                                           # first grid day whose 16:00 is at or after t
        q = t.date().toordinal() + (1 if t.hour * 60 + t.minute > 960 else 0)
        return int(np.searchsorted(days, q))
    for a, b, s, pe, px, net in zip(e, x, f["side"], f["entry"], f["exit"], f["net_pts"]):
        i, j = di(a), min(di(b), len(days) - 1)
        marks = np.r_[pe, c[i:j], px]
        inc = s * np.diff(marks); inc[0] -= s * (px - pe) - net
        pts[i:j + 1] += inc
    out["#54 (4-hour momentum, holds for weeks)"] = stat(pts, np.r_[c[0], c[:-1]])
    return out


# ------------------------------------------------------------------ steps
def sensitivities(g, sma, rule, ix, days):
    out = {}
    V = lambda **kw: {f: brief(run(g, sma, rule, ix, tv=f == "tradingview", **kw), days) for f in ("strict", "tradingview")}  # noqa: E731
    base = run(g, sma, rule, ix)
    out["base"] = V()
    if rule in ("I16", "M01"):
        out["fill 1 minute late"] = V(late=1)
        out["box 5 min early (08:55-09:24)"] = V(box_shift=-5)
        out["box 5 min late (09:05-09:34, watch from 09:35)"] = V(box_shift=5, watch=5)
        for k in (1, 2, 3, 4):
            out[f"candles start {k} min later"] = V(phase=k)
        if rule == "M01":
            out["agree bar 5 min early (09:20-09:24)"] = V(agree_shift=-5)
            out["agree bar 5 min late (09:30-09:34, watch from 09:35)"] = V(agree_shift=5, watch=5)
    if rule == "I17":
        out["fill 1 minute late"] = V(late=1)
        for k in (1, 2, 3, 4):
            out[f"first candle starts {k} min later"] = V(phase=k)
        out["agree bar 5 min early (09:20-09:24)"] = V(agree_shift=-5)
    if rule == "I01":
        r0 = vals(rule, ix)["rng"]
        out["range 1 min shorter"] = V(rng=r0 - 1); out["range 1 min longer"] = V(rng=r0 + 1)
        out["orders 1 min late"] = V(late=1)
    tv = run(g, sma, rule, ix, tv=True)
    for k in (1, 2):
        out[f"+{k} tick{'s' if k > 1 else ''} slippage a side"] = {"strict": brief(recost(base, ticks=k), days),
                                                                       "tradingview": brief(recost(tv, ticks=k), days)}
    return out


def weekday_test(g, rule_ix, days):
    out = {}
    v = vals("I01", rule_ix)
    wk = (days - 1) // 7; wd = R.dow(days)
    uw, wi = np.unique(wk, return_inverse=True)
    for f in ("strict", "tradingview"):
        tv = f == "tradingview"
        tr = R.i01(g, v["rng"], v["stop"], dow=None, tv=tv)
        res = {nm: brief(tr[R.dow(tr["day"]) == k], days) for k, nm in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri"))}
        res["every day"] = brief(tr, days)
        pn = core.daily(tr, days); M = np.zeros((len(uw), 5)); M[wi, wd] = pn
        rng = np.random.default_rng(1)
        for p in PER:
            yes = dmask(days, p); w = np.unique(wi[yes]); n = int(yes.sum())
            P = np.zeros((len(uw), 5)); P[wi[yes], wd[yes]] = pn[yes]; P = P[w]
            def shp(x2, x1):
                mu = x1 / n; return mu / np.sqrt((x2 - n * mu ** 2) / (n - 1)) * math.sqrt(252)
            real = shp((P[:, 4] ** 2).sum(), P[:, 4].sum())
            sims = np.empty(10000)
            for i in range(10000):
                q = P[np.arange(len(P)), rng.integers(0, 5, len(P))]; sims[i] = shp((q ** 2).sum(), q.sum())
            res.setdefault("p_random_weekday_each_week", {})[p] = round(float((1 + (sims >= real).sum()) / 10001), 4)
        out[f] = res
    return out


def real():
    g = K.load_grid(); days = g.days; sma = sma_of(g)
    print(len(days), "days")
    T, TV, rows = {}, {}, []
    for r, ix in VERS:
        for tv, D in ((False, T), (True, TV)):
            tr = run(g, sma, r, ix, tv=tv); t = table(tr, days)
            pn = core.daily(tr, days)
            for p in PER:
                t[p]["sharpe_raw"] = lc.sharpe(pn[dmask(days, p)])
            D[(r, ix)] = t
            row = {"rule": r, "version": name(r, ix), "as_sent": ix == SENT[r], "fills": "tradingview" if tv else "strict"}
            for p in PER:
                for k in ("sharpe", "usd_year", "usd_trade", "trades", "win"):
                    row[f"{p}_{k}"] = t[p][k]
            for c in ("x2", "bad", "lo", "hi", "gross"):
                tc = table(tr, days, c); row.update({f"{p}_sharpe_{c}": tc[p]["sharpe"] for p in ("U", "p1", "p2", "p3", "all")})
            rows.append(row)
    allv = pd.DataFrame(rows)
    bm = benchmarks(g)
    for r in RULES:
        px, rb = pick(r, T)
        sub = allv[allv["rule"] == r].copy()
        nm = {name(r, ix): ix for ix in grid_items(r)}
        sub["p1_robust_strict"] = [round(rb[nm[v]], 3) for v in sub["version"]]
        sub["pick"] = [nm[v] == px for v in sub["version"]]
        (OUT / r).mkdir(parents=True, exist_ok=True)
        sub.to_csv(OUT / r / "versions.csv", index=False)
        rep = {"rule": r, "as_sent": name(r, SENT[r]), "pick": name(r, px), "pick_p1_robust_strict": round(rb[px], 3),
               "pick_p1_robust_tradingview": round(pick(r, TV)[1][px], 3), "pick_if_tradingview_fills": name(r, pick(r, TV)[0]),
               "versions_positive": {f: {p: int((sub[sub.fills == f][f"{p}_sharpe"] > 0).sum()) for p in PER} for f in ("strict", "tradingview")},
               "n_versions": len(nm), "benchmarks": bm}
        for who, ix in (("as_sent", SENT[r]), ("pick", px)):
            a, b = run(g, sma, r, ix), run(g, sma, r, ix, tv=True)
            rep[f"{who}_report"] = full(a, b, days)
            rep[f"{who}_minute_checks"] = sensitivities(g, sma, r, ix, days)
            if r in ("I16", "M01"):
                t = run(g, sma, "I16", ix); s = R.agree_dir(g)[np.searchsorted(days, t["day"])] * t["side"].to_numpy()
                rep[f"{who}_split_0925"] = split(t, s, days, {1: "agrees", -1: "disagrees", 0: "no direction or data"})
            if r == "I17":
                us = vals(r, ix)["sma"]
                t = run(g, sma, r, ix, agree=False); s = R.agree_dir(g)[np.searchsorted(days, t["day"])] * t["side"].to_numpy()
                rep[f"{who}_split_0925"] = split(t, s, days, {1: "agrees", -1: "disagrees", 0: "no direction or data"})
                t = run(g, sma, r, ix, use_sma=False); s = sma[np.searchsorted(days, t["day"])] * t["side"].to_numpy()
                rep[f"{who}_split_sma200"] = split(t, s, days, {1: "with the average", -1: "against it"})
            if r == "I01":
                rep[f"{who}_weekdays"] = weekday_test(g, ix, days)
            a.to_csv(SCR / f"trades_{r}_{who}_strict.csv", index=False); b.to_csv(SCR / f"trades_{r}_{who}_tv.csv", index=False)
        rep["_ix"] = {"pick": [int(x) for x in px], "as_sent": list(SENT[r])}
        json.dump(rep, open(SCR / f"real_{r}.json", "w"), indent=1, default=float)
        print(r, "pick", rep["pick"], rep["pick_p1_robust_strict"])
    allv.to_csv(SCR / "all_versions.csv", index=False)
    json.dump({f"{f}|{r}|{ix}": {p: D[(r, ix)][p]["sharpe_raw"] for p in PER} for f, D in (("strict", T), ("tradingview", TV)) for r, ix in VERS},
              open(SCR / "sharpes.json", "w"))


def shuffle(n, seed):
    g = K.load_grid(); ix = K.shuffle_groups(g); days = g.days
    m = [dmask(days, p) for p in PER]
    X = np.zeros((n, len(VERS), 2, len(PER))); t0 = time.time()
    for k in range(n):
        s = K.shuffled(g, ix, np.random.default_rng([seed, k])); sma = sma_of(s)
        for j, (r, v) in enumerate(VERS):
            for f in (0, 1):
                pn = core.daily(run(s, sma, r, v, tv=bool(f)), days)
                X[k, j, f] = [lc.sharpe(pn[q]) for q in m]
        if k % 50 == 49:
            print(k + 1, round(time.time() - t0), flush=True)
            np.save(SCR / f"shuf_{seed}.npy", X[:k + 1])
    np.save(SCR / f"shuf_{seed}.npy", X)


def rw():
    out = {}
    for s in range(6):
        g = K.grid_from_minutes(lc.random_walk_bars(3300, seed=500 + s, start="2013-01-02", session="rth"))
        sma = np.random.default_rng(s).choice([-1, 1], len(g.days))
        for r in RULES:
            for tv in (False, True):
                a = run(g, sma, r, SENT[r], tv=tv)
                out.setdefault(f"{r} {'tradingview' if tv else 'strict'}", []).append(
                    [lc.sharpe(core.daily(a, g.days, "gross")), lc.sharpe(core.daily(a, g.days))])
    res = {k: {"before_costs": [round(x[0], 2) for x in v], "after_costs": [round(x[1], 2) for x in v],
               "mean_before": round(float(np.mean([x[0] for x in v])), 2), "mean_after": round(float(np.mean([x[1] for x in v])), 2)}
           for k, v in out.items()}
    json.dump(res, open(SCR / "rw.json", "w"), indent=1); print(json.dumps(res, indent=0))


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "real":
        real()
    elif step == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif step == "rw":
        rw()
    else:
        import i11a_luck
        getattr(i11a_luck, step)()
