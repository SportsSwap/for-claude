"""Momentum 4, tester mom4d: grid / gate / report / luck / random walks for M11, M12, M13.
Usage: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/momentum4/mom4d_run.py grid|report|filters|luck|rw|log"""
import datetime as dt
import json
import math
import pickle
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mom4d_core as K  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats as st  # noqa: E402

lc = K.lc
OUT, SCR, RT, USD = K.OUT, K.SCR, K.RT, K.USD
V = K.versions()
PARTS = {"M11": {"no stop": {"stop_mult": 0.0}, "filter off (f = 0)": {"filt": 0.0}},
         "M12": {"no 52-week-high multiplier": {"anchor": False}},
         "M13": {"base only": {"use_id": False, "use_z": False, "use_cvx": False}, "without ID": {"use_id": False},
                 "without z (252 fit)": {"use_z": False}, "without convexity cut": {"use_cvx": False}}}
COSTS = {"real": dict(rt=RT), "2x": dict(rt=2 * RT), "bad fills +2 ticks a side": dict(rt=RT + 1.0),
         "0.005%": dict(pct=0.00005), "0.02%": dict(pct=0.0002), "NNQ view (2.25 pts)": dict(rt=2.25), "zero": dict(rt=0.0)}


def jdump(x, f):
    json.dump(x, open(f, "w"), indent=1, default=lambda a: a.item() if hasattr(a, "item") else str(a))


def bars():
    f = SCR / "bars.pkl"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            return pickle.load(open(f, "rb"))
    B = K.load_bars()
    pickle.dump(B, open(f, "wb"))
    return B


def sh4(pc, days):
    return {p: lc.sharpe(pc[K.mask(days, p)]) for p in ("p1", "p2", "p3", "all")}


def drop(usd):
    eq = np.cumsum(usd)
    return float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())


def nyears(days):
    return (days[-1] - days[0] + 1) / 365.25


def dates(days):
    return pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])


def bench(A):
    """Buy-and-hold 1 MNQ (next-open fill, flat over the hole) and the #54 momentum-cross pick, daily % and points."""
    import momx_engine as E
    days = A["days"]
    B = A["1D"]
    r = K.simulate(B["o"], B["c"], np.ones(len(B["c"]), int), B["gapn"], B["start"])
    x = K.net(r)
    out = {"hold": (K.daily(B, x, days), K.daily(B, x, days, False))}
    T = A["G"][240]
    m = E.run_version(T["o"], T["h"], T["l"], T["c"], 50, 0.5, False, False, T["gapn"])
    pts, pc = E.daily_series(T, m, len(days), cost_pts=RT)
    out["#54"] = (pc, pts)
    return out


def summary(pc, pts, days, usd=USD):
    mo = pd.Series(pts * usd).groupby(np.asarray(dates(days).year * 100 + dates(days).month)).sum()
    return {**{f"sh_{k}": v for k, v in sh4(pc, days).items()}, "usd_year": float(pts.sum() * usd / nyears(days)),
            "worst_drop": drop(pts * usd), "worst_month": float(mo.min())}


# ------------------------------------------------------------------ gate
def gate(v, ndx=None):
    y = K.read_ndx(dt.date(2012, 11, 30)) if ndx is None else ndx
    B = {x: y[x].to_numpy() for x in "ohlc"}
    s = int(np.searchsorted(y.day.to_numpy(), dt.date(1993, 1, 1).toordinal()))
    B.update(gapn=np.zeros(len(y), bool), start=s, bpd=1, day=y.day.to_numpy())
    r = K.run(B, v)
    x = K.net(r, pct=0.0002)
    pc = (x / np.r_[B["c"][0], B["c"][:-1]] * 100)[s:]
    rb = K.simulate(B["o"], B["c"], np.ones(len(y), int), B["gapn"], s)
    ph = (K.net(rb, pct=0.0002) / np.r_[B["c"][0], B["c"][:-1]] * 100)[s:]
    return {"sharpe": lc.sharpe(pc), "sum_pct": float(pc.sum()), "drop_pct": drop(pc), "points": float(x.sum()),
            "hold_sharpe": lc.sharpe(ph), "hold_sum_pct": float(ph.sum()), "hold_drop_pct": drop(ph)}


# ------------------------------------------------------------------ grid
def row(A, v, **kw):
    days, B = A["days"], A[v["tf"]]
    r = K.run(B, v, **kw)
    d = {**v}
    pc, pts = K.daily(B, K.net(r), days), K.daily(B, K.net(r), days, False)
    d.update(summary(pc, pts, days))
    for p in ("p1", "p2", "p3"):
        s, e = K.PERIODS[p]
        m = (B["day"] >= s) & (B["day"] < e)
        m[:B["start"]] = False
        d["n_" + p] = int((r["sides"][m] > 0).sum())
    for nm, c in COSTS.items():
        if nm in ("0.02%", "2x"):
            for p, z in sh4(K.daily(B, K.net(r, **c), days), days).items():
                d[f"sh{nm}_{p}"] = z
    h = r["held"][B["start"]:]
    d.update(time_in=float((h != 0).mean()), avg_contracts=float(np.abs(h).mean()),
             first_day=str(dt.date.fromordinal(int(B["day"][B["start"]:][np.argmax(h != 0)]))) if (h != 0).any() else "never")
    r5 = K.run(B, v, size=5, **kw)
    d["b5_sh_all"] = lc.sharpe(K.daily(B, K.net(r5), days))
    d["b5_sh_p1"] = lc.sharpe(K.daily(B, K.net(r5), days)[K.mask(days, "p1")])
    d["b5_usd_year"] = float(K.net(r5).sum() * USD / 5 / nyears(days))
    return d


def grid():
    A = bars()
    rows = [row(A, v) for v in V]
    B_ = {k: summary(*x, A["days"]) for k, x in bench(A).items()}
    out = {"bench": B_, "rules": {}, "days": [str(dt.date.fromordinal(int(A["days"][i]))) for i in (0, -1)], "n_days": len(A["days"])}
    for rule in K.RULES:
        rr = [r for r in rows if r["rule"] == rule]
        pick, sc = K.robust_pick(rr)
        for r in rr:
            r["robust_p1"] = sc[r["name"]]
            r["pick"] = r["name"] == pick["name"]
        (OUT / rule).mkdir(parents=True, exist_ok=True)
        D = pd.DataFrame(rr)
        D.round(4).to_csv(OUT / rule / "versions.csv", index=False)
        pos = lambda c: int((D[c] > 0).sum())
        sent = next(v for v in V if v["name"] == f"{rule}_1D_x1_L")
        out["rules"][rule] = {"pick": pick["name"], "n": len(rr), "pos": {p: pos("sh_" + p) for p in ("p1", "p2", "p3")},
                              "pos_all3": int(((D.sh_p1 > 0) & (D.sh_p2 > 0) & (D.sh_p3 > 0)).sum()),
                              "gate_as_sent": gate(sent)}
        print(D[["name", "robust_p1", "sh_p1", "sh_p2", "sh_p3", "sh_all", "usd_year", "worst_drop", "worst_month", "n_p1", "n_p2", "n_p3",
                 "time_in", "avg_contracts", "first_day", "sh0.02%_p1", "sh0.02%_p2", "sh0.02%_p3", "b5_sh_all"]].round(2).to_string())
    jdump(out, SCR / "grid_mom4d.json")
    print(json.dumps(out, indent=1, default=str))


# ------------------------------------------------------------------ the picks in detail
def report():
    A = bars()
    days = A["days"]
    g = json.load(open(SCR / "grid_mom4d.json"))
    bn = bench(A)
    yrs = np.asarray(dates(days).year)
    for rule in K.RULES:
        v = next(x for x in V if x["name"] == g["rules"][rule]["pick"])
        B = A[v["tf"]]
        r = K.run(B, v)
        x = K.net(r)
        pc, pts = K.daily(B, x, days), K.daily(B, x, days, False)
        o = {"version": v["name"], "main": summary(pc, pts, days), "bench": g["bench"], "gate": g["rules"][rule]["gate_as_sent"]}
        o["costs"] = {}
        for nm, c in COSTS.items():
            y = K.net(r, **c)
            o["costs"][nm] = summary(K.daily(B, y, days), K.daily(B, y, days, False), days, 0.2 if "NNQ" in nm else USD)
        ep = K.episodes(r, x)
        ep["usd"] = ep.net * USD
        t_in, t_out = B["day"][ep.start], B["day"][ep.end]
        ep["from"], ep["to"] = [[str(dt.date.fromordinal(int(q))) for q in a] for a in (t_in, t_out)]
        hold = t_out - t_in
        srt = np.sort(ep.usd)
        k1 = math.ceil(0.01 * len(ep))
        kd = math.ceil(0.01 * len(pts))
        order = np.argsort(pts)
        o["episodes"] = {"n": len(ep), "win": float((ep.usd > 0).mean()), "avg_usd": float(ep.usd.mean()),
                         "losing_streak": int(lc_streak(ep.usd)), "hold_days_q": np.percentile(hold, [10, 25, 50, 75, 90, 100]).tolist(),
                         "usd_wo_best1pct_trades": float(srt[:len(srt) - k1].sum()), "k1": k1,
                         "usd_total": float(ep.usd.sum()),
                         "usd_year_wo_best1pct_days": float(pts[order[:-kd]].sum() * USD / nyears(days)),
                         "sharpe_wo_best1pct_days": lc.sharpe(np.sort(pc)[:-math.ceil(0.01 * len(pc))]),
                         "longs": [int((ep.side > 0).sum()), float(ep.usd[ep.side > 0].sum())],
                         "shorts": [int((ep.side < 0).sum()), float(ep.usd[ep.side < 0].sum())]}
        s0 = B["start"]
        h = r["held"][s0:]
        o["held"] = {"time_in": float((h != 0).mean()), "avg": float(np.abs(h).mean()),
                     "share_0_1_2": [float((np.abs(h) == i).mean()) for i in (0, 1, 2)],
                     "orders": int((r["sides"] > 0).sum()), "orders_a_year": float((r["sides"] > 0).sum() / nyears(days))}
        per = pd.DataFrame({"y": yrs, "u": pts * USD, "pc": pc, "h": bn["hold"][1] * USD})
        o["per_year"] = {int(y): {"sharpe": lc.sharpe(q.pc), "usd": float(q.u.sum()), "hold_usd": float(q.h.sum())} for y, q in per.groupby("y")}
        r5 = K.run(B, v, size=5)
        y5 = K.net(r5)
        o["size5_per_contract"] = {k: (z / 5 if k in ("usd_year", "worst_drop", "worst_month") else z) for k, z in
                                   summary(K.daily(B, y5, days), K.daily(B, y5, days, False), days).items()}
        # what the days in / out of the position earned for a holder (no look-ahead: position set at the open)
        hp = bn["hold"][0]
        hd = np.bincount(np.searchsorted(days, B["day"][s0:]), weights=np.abs(h), minlength=len(days)) > 0
        hs = {p: K.mask(days, p) for p in ("p1", "p2", "p3", "all")}
        o["timing"] = {p: {"hold_day_pct_when_in": float(hp[m & hd].mean()), "when_out": float(hp[m & ~hd].mean()) if (m & ~hd).any() else None}
                       for p, m in hs.items()}
        o["parts"] = {}
        for nm, kw in PARTS[rule].items():
            q = row(A, v, **kw)
            o["parts"][nm] = {k: q[k] for k in ("sh_p1", "sh_p2", "sh_p3", "sh_all", "usd_year", "worst_drop", "n_p1", "time_in")}
        for nm in ("1D_x1_L", "1D_x1_LS"):
            if rule == "M12" and nm.endswith("LS"):
                continue
            q = row(A, next(z for z in V if z["name"] == f"{rule}_{nm}"))
            o["parts"]["as sent " + nm] = {k: q[k] for k in ("sh_p1", "sh_p2", "sh_p3", "sh_all", "usd_year", "worst_drop", "n_p1", "time_in")}
        o["corr_hold"], o["corr_54"] = (float(np.corrcoef(pc, bn[k][0])[0, 1]) for k in ("hold", "#54"))
        if rule == "M11":
            import mom4d_rules as R
            w = R.weight("M11", B["h"], B["l"], B["c"], v["scale"], v["ls"])
            w0 = R.weight("M11", B["h"], B["l"], B["c"], v["scale"], v["ls"], stop_mult=0.0)
            o["stop_bars_differ"] = int((w[s0:] != w0[s0:]).sum())
        # Sydney clock of the fills
        ix = np.flatnonzero(r["sides"] > 0)
        tt = pd.to_datetime(B["t"][ix - 1], unit="ns", utc=True).tz_convert("Australia/Sydney")
        o["decision_hours_sydney"] = {int(a): int(b) for a, b in pd.Series(tt.hour).value_counts().sort_index().items()}
        o["held_over_hole"] = bool(np.any(r["held"][:-1][B["gapn"][:-1]] != 0))
        ep.round(2).to_csv(OUT / rule / "pick_episodes.csv", index=False)
        old = OUT / rule / "report.json"
        prev = json.load(open(old)) if old.exists() else {}
        jdump({**prev, **o}, old)
        print(rule, json.dumps(o, indent=1, default=str))


def lc_streak(x):
    b = c = 0
    for z in x:
        c = c + 1 if z < 0 else 0
        b = max(b, c)
    return b


# ------------------------------------------------------------------ luck
def all_sharpes(A, B2):
    days = A["days"]
    out = np.empty(len(V))
    for i, v in enumerate(V):
        B = B2[v["tf"]]
        out[i] = lc.sharpe(K.daily(B, K.net(K.run(B, v)), days))
    return out


def shuffled(A, rng):
    B2 = {}
    for tf in K.TFS:
        B = A[tf]
        o, h, l, c = K.shuffle(B["o"], B["h"], B["l"], B["c"], B["key"], B["gapn"], B["start"], rng)
        B2[tf] = {**{k: B[k] for k in ("day", "gapn", "start", "bpd")}, "o": o, "h": h, "l": l, "c": c}
    return B2


def luck(n=1400, chunk=100):
    A = bars()
    days = A["days"]
    g = json.load(open(SCR / "grid_mom4d.json"))
    real = all_sharpes(A, A)
    f = SCR / "shuffle.npy"
    sims = np.load(f) if f.exists() else np.empty((0, len(V)))
    t0 = time.time()
    while len(sims) < n:
        k = len(sims) // chunk
        new = [all_sharpes(A, shuffled(A, np.random.default_rng([1, k, j]))) for j in range(chunk)]
        sims = np.vstack([sims, new])
        np.save(f, sims)
        print(len(sims), round(time.time() - t0), flush=True)
    # day-shift placebo: the held-contracts targets shifted in a circle by the same share of the series
    f2 = SCR / "shift.npy"
    if f2.exists():
        plc = np.load(f2)
    else:
        tg = []
        for v in V:
            B = A[v["tf"]]
            tg.append(K.contracts(K.target_exposure(B, v))[B["start"]:])
        rng = np.random.default_rng(2)
        plc = np.empty((n, len(V)))
        for j in range(n):
            u = rng.uniform(0.02, 0.98)
            for i, v in enumerate(V):
                B = A[v["tf"]]
                q = np.zeros(len(B["c"]), np.int64)
                q[B["start"]:] = np.roll(tg[i], int(u * len(tg[i])))
                plc[j, i] = lc.sharpe(K.daily(B, K.net(K.simulate(B["o"], B["c"], q, B["gapn"], B["start"])), days))
        np.save(f2, plc)
    n_all = sum(1 for _ in open(K.LAB / "results" / "research_bots" / "TRIALS.csv")) - 1
    from momx_stats import deflated_sharpe
    for rule in K.RULES:
        ii = [i for i, v in enumerate(V) if v["rule"] == rule]
        pick = g["rules"][rule]["pick"]
        i = [v["name"] for v in V].index(pick)
        v = V[i]
        o = {}
        for nm, M in (("slot_shuffle", sims), ("day_shift", plc)):
            pf = lambda cols: float((1 + (M[:, cols].max(axis=1) >= real[i]).sum()) / (1 + len(M)))
            o[nm] = {"n": len(M), "real": float(real[i]), "null_median": float(np.median(M[:, i])), "null_p95": float(np.percentile(M[:, i], 95)),
                     "p_single": pf([i]), "p_family_rule": pf(ii), "p_family_30": pf(list(range(len(V))))}
        B = A[v["tf"]]
        r = K.run(B, v)
        x = K.net(r)
        pc = K.daily(B, x, days)
        ep = K.episodes(r, x)
        for nm, z in (("daily_pct", pc), ("episode_pts", ep.net.to_numpy())):
            q = lc.ttest_R(z, 186)
            o["t_" + nm] = {**q, "p_bonf30": min(1.0, q["p"] * 30)}
        pts = K.daily(B, x, days, False) * USD
        mo = pd.Series(pts).groupby(np.asarray(dates(days).year * 100 + dates(days).month)).sum().to_numpy()
        o["reshuffle_episodes"] = lc.trade_order_mc(ep.net.to_numpy() * USD, 10000)
        o["reshuffle_months"] = lc.trade_order_mc(mo, 10000)
        sd = float(np.std(real, ddof=1))
        o["deflated"] = {"all_trials": deflated_sharpe(pc, n_all + len(V), sd), "n186": deflated_sharpe(pc, 186, sd)}
        f3 = OUT / rule / "report.json"
        prev = json.load(open(f3)) if f3.exists() else {}
        jdump({**prev, "luck": o}, f3)
        print(rule, pick, json.dumps(o, indent=1, default=str), flush=True)


# ------------------------------------------------------------------ what the filters remove, split at the entry signal
def split_entries(A, B, w, keep):
    """Trades of weight w (sized and filled as always), split by keep[] at the signal bar (the close before the fill)."""
    r = K.simulate(B["o"], B["c"], K.contracts(K.exposure(w, B["vol"], False)), B["gapn"], B["start"])
    ep = K.episodes(r, K.net(r))
    k = np.asarray(keep)[ep.start.to_numpy() - 1]
    u = ep.net.to_numpy() * USD
    f = lambda m: {"trades": int(m.sum()), "avg_usd": float(u[m].mean()) if m.any() else None, "total_usd": float(u[m].sum()),
                   "win": float((u[m] > 0).mean()) if m.any() else None}
    return {"kept": f(k), "skipped": f(~k)}


def filters():
    import mom4d_rules as R
    A = bars()
    g = json.load(open(SCR / "grid_mom4d.json"))
    for rule in K.RULES:
        v = next(x for x in V if x["name"] == g["rules"][rule]["pick"])
        B = A[v["tf"]]
        K.target_exposure(B, v)                      # fills B["vol"]
        W = lambda **kw: R.weight(rule, B["h"], B["l"], B["c"], v["scale"], v["ls"], **kw)
        full = W()
        if rule == "M11":
            o = split_entries(A, B, W(filt=0.0), full > 0)
        elif rule == "M12":
            o = split_entries(A, B, full, full >= 1.0)
        else:
            base = W(**PARTS["M13"]["base only"])
            o = split_entries(A, B, base, full >= base)
        f3 = OUT / rule / "report.json"
        jdump({**json.load(open(f3)), "filter_split": o}, f3)
        print(rule, json.dumps(o))


# ------------------------------------------------------------------ random walk
def rw(n=100):
    """The real daily and 4h bar clocks with normal moves of the real size (4h moves; daily bars rebuilt from them),
    random ^NDX warm-up too; no drift (fair in simple returns) and with the Nasdaq's own drift. Real cost."""
    A = bars()
    days = A["days"]
    Q, T = A["4h"], A["1D"]
    s0 = T["start"]
    r4 = np.diff(np.log(Q["c"]))
    sd4 = float(r4.std())
    mu4 = float(np.log(Q["c"][-1] / Q["c"][0]) / (len(Q["c"]) - 1))
    sdw = float(np.diff(np.log(T["c"][:s0])).std())
    f, inv = np.unique(Q["day"], return_index=True)[1], None
    ends = np.r_[f[1:], len(Q["c"])]
    out = {}
    for lab, mu in (("no drift", -sd4 ** 2 / 2), ("with drift", mu4)):
        S = np.empty((n, len(V))); G0 = np.empty((n, len(V))); H = np.empty(n)
        for j in range(n):
            rng = np.random.default_rng([3, j])
            z = rng.standard_normal(len(Q["c"])) * sd4 + mu
            w = np.exp(np.cumsum(rng.standard_normal(s0) * sdw - sdw ** 2 / 2))
            w = w / w[-1] * 2700.0
            c = 2700.0 * np.exp(np.cumsum(z)); o = np.r_[2700.0, c[:-1]]
            e = np.abs(rng.standard_normal((2, len(c)))) * sd4 * 0.5
            h, l = np.maximum(o, c) * np.exp(e[0]), np.minimum(o, c) * np.exp(-e[1])
            B2 = {"4h": {**{k: Q[k] for k in ("day", "gapn", "start", "bpd")}, "o": o, "h": h, "l": l, "c": c}}
            wo = np.r_[w[0], w[:-1]]
            dn = np.exp(np.abs(rng.standard_normal(s0)) * sdw * .3)
            B2["1D"] = {**{k: T[k] for k in ("day", "gapn", "start", "bpd")}, "o": np.r_[wo, o[f]],
                        "h": np.r_[np.maximum(w, wo) * dn, np.maximum.reduceat(h, f)],
                        "l": np.r_[np.minimum(w, wo) / dn, np.minimum.reduceat(l, f)], "c": np.r_[w, c[ends - 1]]}
            for i, v in enumerate(V):
                B = B2[v["tf"]]
                r = K.run(B, v)
                S[j, i] = lc.sharpe(K.daily(B, K.net(r), days))
                G0[j, i] = lc.sharpe(K.daily(B, K.net(r, 0.0), days))
            B = B2["1D"]
            H[j] = lc.sharpe(K.daily(B, K.net(K.simulate(B["o"], B["c"], np.ones(len(B["c"]), int), B["gapn"], s0)), days))
        out[lab] = {"n": n, "buy_hold_mean": float(H.mean()),
                    "versions": {v["name"]: {"mean_zero_cost": float(G0[:, i].mean()), "se": float(G0[:, i].std() / math.sqrt(n)),
                                             "mean_real_cost": float(S[:, i].mean()), "p95_real_cost": float(np.percentile(S[:, i], 95))}
                                 for i, v in enumerate(V)}}
        print(lab, out[lab]["buy_hold_mean"], pd.DataFrame(out[lab]["versions"]).T.round(3).to_string(), flush=True)
    for rule in K.RULES:
        jdump({k: {**x, "versions": {a: b for a, b in x["versions"].items() if a.startswith(rule)}} for k, x in out.items()},
              OUT / rule / "random_walk.json")


def log():
    rows = [["mom4d", f"momentum4_{v['rule']}", v["name"], "NQ 2012-12..2025-12", dt.date.today().isoformat()] for v in V]
    g = json.load(open(SCR / "grid_mom4d.json"))
    for rule in K.RULES:
        rows += [["mom4d", f"momentum4_{rule}_parts", f"{g['rules'][rule]['pick']} {nm}", "NQ 2012-12..2025-12", dt.date.today().isoformat()]
                 for nm in PARTS[rule]]
        rows.append(["mom4d", f"momentum4_{rule}_gate", f"{rule}_1D_x1_L", "NDX 1993..2012-11", dt.date.today().isoformat()])
    f = K.LAB / "results" / "research_bots" / "TRIALS.csv"
    if '\nmom4d,' in open(f).read():
        raise SystemExit("already logged")
    txt = "".join(",".join(r) + "\n" for r in rows)
    with open(f, "a") as h:
        h.write(txt)
    print(len(rows), "rows")


if __name__ == "__main__":
    {"grid": grid, "report": report, "luck": luck, "rw": rw, "filters": filters, "log": log}[sys.argv[1]]()
