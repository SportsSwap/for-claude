"""Rules C, D, E with the gamma split, its four controls, the stand-in re-run and luck tests.
From pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/gamma_vwap/gvB_run.py real | shuffle <n> | rw | report | trials"""
import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvB_core as G  # noqa: E402
import momx_stats as XS  # noqa: E402

K, T2, lc = G.K, G.T2, G.lc
BEST = G.OUT / "best"
N_BONF = 81


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 5)
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    return int(x) if isinstance(x, np.integer) else x


def years(days):
    return np.array([dt.date.fromordinal(int(x)).year for x in days])


def brief(tr, days):
    """The numbers every control is compared on."""
    u = K.usd(tr) if len(tr) else np.zeros(0)
    pnl = K.daily(tr, days)
    td = tr["day"].to_numpy()
    span = (days[-1] - days[0] + 1) / 365.25
    late = days >= K.d(2021, 10, 1)
    dr = K.drop_usd(u)
    out = {"trades": len(tr), "days_traded": int(tr["day"].nunique()), "sharpe": lc.sharpe(pnl), "late_sharpe": lc.sharpe(pnl[late]),
           "usd_yr": u.sum() / span, "usd_trade": u.mean() if len(u) else 0.0, "worst_drop": dr,
           "usd_yr_per_drop": u.sum() / span / dr if dr else 0.0, "gross_sharpe": lc.sharpe(K.daily(tr, days, "gross"))}
    for p, a, b in K.bounds():
        m = (days >= a) & (days < b); t = (td >= a) & (td < b)
        out[f"{p}_sharpe"] = lc.sharpe(pnl[m]); out[f"{p}_n"] = int(t.sum())
        out[f"{p}_usd_trade"] = float(u[t].mean()) if t.any() else 0.0
    return out


def beats(a, b):
    return bool(a["sharpe"] > b["sharpe"] and a["usd_trade"] > b["usd_trade"])


def controls(tr, days, lab, vix, reg, n=1000, seed=7, others=None):
    """The four controls for one rule, one regime. lab / vix: labels (1 gas, -1 opposite). others: all three label sets, for
    the best-of-3 comparison."""
    gas = lab[reg] == 1
    pnl, uu = K.daily(tr, days), np.zeros(len(days))
    u = K.usd(tr)
    row = np.searchsorted(days, tr["day"].to_numpy())
    np.add.at(uu, row, u)
    cnt = np.bincount(row, minlength=len(days))
    me = brief(G.keep_days(tr, days, gas), days)
    c = {"kept": me, "all_days": brief(tr, days), "removed": brief(G.keep_days(tr, days, ~gas), days),
         "opposite": brief(G.keep_days(tr, days, lab[reg] == -1), days),
         "vix_split": brief(G.keep_days(tr, days, vix[reg] == 1), days)}
    rng = np.random.default_rng([seed, 1])
    yr = years(days)
    blk, rnd, fam = [], [], []
    st = lambda f: (lc.sharpe(pnl * f), uu[f].sum(), uu[f].sum() / max(1, cnt[f].sum()), K.drop_usd(uu[f]))  # noqa: E731
    for _ in range(n):
        s = int(rng.integers(2 ** 31))
        f3 = {r: G.block_shuffle(lab[r] == 1, np.random.default_rng(s)) for r in G.REGIMES}
        blk.append(st(f3[reg])); fam.append(max(lc.sharpe(pnl * f) for f in f3.values()))
        rnd.append(st(G.random_days(gas, yr, rng)))
    x = st(gas)
    p = lambda a, v: float((1 + (np.asarray(a) >= v).sum()) / (1 + n))  # noqa: E731
    for nm, a in (("blocks", np.array(blk)), ("random_days", np.array(rnd))):
        c[nm] = {"p_sharpe": p(a[:, 0], x[0]), "p_usd": p(a[:, 1], x[1]), "p_usd_trade": p(a[:, 2], x[2]),
                 "median_sharpe": np.median(a[:, 0]), "p95_sharpe": np.quantile(a[:, 0], 0.95), "median_usd_yr":
                 np.median(a[:, 1]) / ((days[-1] - days[0] + 1) / 365.25), "median_worst_drop": np.median(a[:, 3])}
    best = max(lc.sharpe(pnl * (lab[r] == 1)) for r in G.REGIMES)
    c["blocks_best_of_3"] = {"real_best": best, "p": p(fam, best)}
    c["verdict"] = {"1_all_days": beats(me, c["all_days"]) and me["usd_yr_per_drop"] > c["all_days"]["usd_yr_per_drop"],
                    "2_opposite": beats(me, c["opposite"]), "3_vix": beats(me, c["vix_split"]),
                    "4_blocks": c["blocks"]["p_sharpe"] <= 0.05}
    c["helps"] = all(c["verdict"].values())
    return c


def dollars(tr, days):
    r = T2.dollar_report(tr, days)
    span = (days[-1] - days[0] + 1) / 365.25
    r["trades_a_year"] = len(tr) / span
    nano = K.usd(tr, "nano").sum() / span if len(tr) else 0.0
    r["nano_usd_per_year"] = nano
    r.update(K.hold(tr))
    return r


def full_report(tr, days, sd_p1):
    pt = T2.per_trade(tr)
    pnl = K.daily(tr, days)
    q = {"metrics": K.metrics(tr, days), "dollars": dollars(tr, days), "t_pct": lc.ttest_R(pt["pct"], N_BONF),
         "mc_usd": lc.trade_order_mc(pt["usd"].to_numpy(), n=10000),
         "deflated_all_lab": XS.deflated_sharpe(pnl, XS.n_trials() + N_BONF, max(sd_p1, 1e-6)),
         "deflated_81": XS.deflated_sharpe(pnl, N_BONF, max(sd_p1, 1e-6))}
    if tr["risk"].notna().all():
        q["t_R"] = lc.ttest_R((T2.gross_pts(tr) - tr["cpt"]) / tr["risk"], N_BONF)
    return q


def hold_mnq(D, upt):
    pc = np.where(D.gap, D.O, np.r_[D.O[0], D.C[:-1]])
    chg, p = (D.C - pc) * upt, (D.C / pc - 1) * 100
    h = {"worst_drop": K.drop_usd(chg), "usd_yr": chg.sum() / ((D.days[-1] - D.days[0] + 1) / 365.25)}
    return {**h, **{f"{nm}_sharpe": lc.sharpe(p[(D.days >= a) & (D.days < b)]) for nm, a, b in K.bounds()}}


def real():
    t0 = time.time()
    res, rows, pick = {}, [], {}
    for mk in ("NQ", "ES"):
        e, half = G.load_mk(mk)
        D, tr = G.unsplit(e, half, mk)
        days = D.days
        gm = G.gamma_labels(days); vx = G.vix_labels(days, gm["sign"]); st = G.standin_labels(days)
        if mk == "NQ":
            d2 = T2.C6.load_grid("NQ")                            # #7 exactly as published: the round-5 grid
            z = G.NI.noise_trades(d2, G.NI.noise_sigma(d2, 20), 1.5, "check")
            a = tr["D"]
            same = len(z) == len(a) and np.allclose(z[["day", "side", "entry", "exit"]], a[["day", "side", "entry", "exit"]])
            print("D equals the lab's #7 trades:", same, len(z))
            assert same
        m = {"days": len(days), "half_days": int(half.sum()), "no_regime_days": int(np.isnan(gm["half"]).sum()),
             "p1_share": {s: {r: float(np.mean(l[r][G.p1_mask(days)] == 1)) for r in G.REGIMES} for s, l in
                          (("gamma", gm), ("vix", vx), ("standin", st))},
             "hold_1_contract": hold_mnq(D, T2.MK[mk]["upt"])}
        for rule in G.RULES:
            t = tr[rule]
            rr = {"unsplit": {**K.metrics(t, days), **dollars(t, days)}}
            cell = {}
            for src, lab in (("gamma", gm), ("standin", st), ("vix", vx)):
                for i, r in enumerate(G.REGIMES):
                    k = G.keep_days(t, days, lab[r] == 1)
                    x = K.metrics(k, days); b = brief(k, days)
                    cell[(src, r)] = x
                    rows.append({"market": mk, "rule": rule, "regime_from": src, "regime": r, **{k2: x[k2] for k2 in
                                 ("trades", "U_main", "p1_main", "p2_main", "p3_main", "all_main", "all_gross", "all_x2", "all_lo",
                                  "all_hi", "all_bad", "p1_n", "p2_n", "p3_n", "p1_usd_yr", "p2_usd_yr", "p3_usd_yr", "all_usd_yr",
                                  "all_usd_trade")}, "worst_drop": b["worst_drop"], "usd_yr_per_drop": b["usd_yr_per_drop"]})
            if mk == "NQ":
                sh = {(i,): cell[("gamma", r)]["p1_main"] for i, r in enumerate(G.REGIMES)}
                rob = lc.robust(sh)
                rob2 = lc.robust({(j,): cell[("gamma", r)]["p1_main"] for j, r in enumerate(("half", "quarter", "sign"))})
                ok = {r: rob[(i,)] for i, r in enumerate(G.REGIMES) if cell[("gamma", r)]["p1_n"] >= 30}
                pick[rule] = max(ok, key=ok.get)
                rr["robust_p1"] = {r: rob[(i,)] for i, r in enumerate(G.REGIMES)}
                rr["robust_p1_if_ordered_half_quarter_sign"] = dict(zip(("half", "quarter", "sign"), rob2.values()))
                sd = float(np.std(list(sh.values()), ddof=1))
                rr["full_gamma"] = full_report(G.keep_days(t, days, gm[pick[rule]] == 1), days, sd)
                rr["full_standin"] = full_report(G.keep_days(t, days, st[pick[rule]] == 1), days, sd)
                rr["full_unsplit"] = full_report(t, days, sd)
                rr["controls_standin_other_versions"] = {r: controls(t, days, st, vx, r) for r in G.REGIMES if r != pick[rule]}
                rr["controls_gamma_other_versions"] = {r: controls(t, days, gm, vx, r) for r in G.REGIMES if r != pick[rule]}
            p = pick[rule]
            rr["pick"] = p
            rr["controls_gamma"] = controls(t, days, gm, vx, p)
            rr["controls_standin"] = controls(t, days, st, vx, p)
            rr["versions_positive"] = {q: int(sum(cell[("gamma", r)][f"{q}_main"] > 0 for r in G.REGIMES)) for q in ("p1", "p2", "p3", "all")}
            if mk == "NQ":                                        # $ per year, kept / removed
                yr = years(t["day"]); u = K.usd(t)
                kp = (gm[p] == 1)[np.searchsorted(days, t["day"])]; ks = (st[p] == 1)[np.searchsorted(days, t["day"])]
                rr["per_year"] = {int(y): {"all": u[yr == y].sum(), "kept": u[(yr == y) & kp].sum(), "removed": u[(yr == y) & ~kp].sum(),
                                           "kept_standin": u[(yr == y) & ks].sum(), "n_kept": int((kp & (yr == y)).sum())} for y in np.unique(yr)}
            m[rule] = rr
            show(mk, rule, rr)
        if mk == "NQ":
            tv = T2.frame(**{c: G.rule_d(e, half, next_open=True)[c] for c in ("day", "side", "entry", "exit", "ebar", "xbar")})
            m["D"]["fills_one_minute_later"] = {"unsplit": brief(tv, days), "kept": brief(G.keep_days(tv, days, gm[pick["D"]] == 1), days)}
        res[mk] = m
        print(mk, f"{time.time() - t0:.0f}s", flush=True)
    G.SCR.mkdir(parents=True, exist_ok=True)
    json.dump(clean(res), open(G.SCR / "real.json", "w"), indent=1)
    pd.DataFrame(rows).round(3).to_csv(BEST / "versions.csv", index=False)


def show(mk, rule, rr):
    f = lambda b: (f"n {b['trades']:5d} Sh U {b['U_sharpe']:5.2f} p1 {b['p1_sharpe']:5.2f} p2 {b['p2_sharpe']:5.2f} p3 {b['p3_sharpe']:5.2f} all "  # noqa: E731
                   f"{b['sharpe']:5.2f} late {b['late_sharpe']:5.2f} $yr {b['usd_yr']:6.0f} $tr {b['usd_trade']:6.2f} drop {b['worst_drop']:6.0f} $/drop {b['usd_yr_per_drop']:.2f}")
    print(f"\n== {mk} {rule} pick {rr['pick']} robust {clean(rr.get('robust_p1'))} alt {clean(rr.get('robust_p1_if_ordered_half_quarter_sign'))}")
    todo = [("gamma", rr["pick"], rr["controls_gamma"]), ("standin", rr["pick"], rr["controls_standin"])]
    for s in ("gamma", "standin"):
        todo += [(s, r, c) for r, c in rr.get(f"controls_{s}_other_versions", {}).items()]
    for s, r, c in todo:
        print(f"-- {s} {r}: helps {c['helps']} {c['verdict']}")
        for k in ("kept", "all_days", "removed", "opposite", "vix_split"):
            print(f"   {k:10s}", f(c[k]))
        print("   blocks", clean(c["blocks"]), "\n   random", clean(c["random_days"]), "\n   best of 3", clean(c["blocks_best_of_3"]))


def shuffle(n):
    e, half = K.load()
    S = K.Shuffler(e)
    days = e["days"]
    gm = G.gamma_labels(days); st = G.standin_labels(days); ok = G.prev_session(days)
    f = BEST / "shuffle_draws.csv"
    done = sum(1 for _ in open(f)) - 1 if f.exists() else 0
    t0 = time.time()
    for q in range(done, n):
        x = S.draw(np.random.default_rng([1, q])); x["v"] = e["v"]
        D, tr = G.unsplit(x, half, prev_ok=ok)
        row = {"draw": q}
        for rule in G.RULES:
            p = K.daily(tr[rule], days)
            row[f"{rule}|unsplit"] = lc.sharpe(p)
            for r in G.REGIMES:
                row[f"{rule}|{r}"] = lc.sharpe(p * (gm[r] == 1)); row[f"{rule}|standin_{r}"] = lc.sharpe(p * (st[r] == 1))
        pd.DataFrame([row]).round(5).to_csv(f, mode="a", header=not f.exists(), index=False)
        if q % 50 == 0:
            print(q, f"{time.time() - t0:.0f}s", flush=True)


def rw(n_days=2600, seeds=(1, 2, 3, 4)):
    real_days = K.load()[0]["days"]
    lab = G.gamma_labels(real_days)
    out = []
    for s in seeds:
        m = lc.random_walk_bars(n_days, seed=s, start="2013-01-01", price0=10000.0)
        loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(T2.NY)
        days = np.array(sorted({x.toordinal() for x in loc.dt.date.unique() if x.weekday() < 5}))
        e = T2.build_ext(m, days)
        n = len(days)
        _, tr = G.unsplit(e, np.zeros(n, bool), prev_ok=np.ones(n, bool))
        for rule in G.RULES:
            g, c = K.daily(tr[rule], days, "gross"), K.daily(tr[rule], days)
            for r in G.REGIMES:
                k = (lab[r] == 1)[:n]
                out.append({"rule": rule, "gross": lc.sharpe(g * k), "net": lc.sharpe(c * k)})
    t = pd.DataFrame(out).groupby("rule").mean().round(3)
    print(t); json.dump(t.to_dict("index"), open(G.SCR / "rw.json", "w"))


def diff_range(tr, days, lab, reg, n=5000, seed=3):
    """Kept minus opposite-regime result per trade in basis points of price (and the two means), 95% range by drawing days."""
    x = np.zeros(len(days)); c = np.zeros(len(days))
    i = np.searchsorted(days, tr["day"].to_numpy())
    np.add.at(x, i, T2.pct(tr) * 100); np.add.at(c, i, 1)
    a, b = np.flatnonzero((lab[reg] == 1) & (c > 0)), np.flatnonzero((lab[reg] == -1) & (c > 0))
    f = lambda k: x[k].sum() / c[k].sum()  # noqa: E731
    rng = np.random.default_rng(seed)
    z = np.array([f(rng.choice(a, len(a))) - f(rng.choice(b, len(b))) for _ in range(n)])
    return {"kept_bp": f(a), "opposite_bp": f(b), "diff_bp": f(a) - f(b), "lo": np.quantile(z, 0.025), "hi": np.quantile(z, 0.975)}


def report():
    """Everything in one report.json: real results, market shuffle, random walk, kept-minus-opposite ranges, labels."""
    j = json.load(open(G.SCR / "real.json"))
    sh = pd.read_csv(BEST / "shuffle_draws.csv")
    mine = [f"{r}|{g}" for r in G.RULES for g in G.REGIMES]
    st = [f"{r}|standin_{g}" for r in G.RULES for g in G.REGIMES]
    n = len(sh)
    p = lambda a, x: float((1 + (a >= x).sum()) / (1 + n))  # noqa: E731
    v = pd.read_csv(BEST / "versions.csv")
    for mk in ("NQ", "ES"):
        e, half = G.load_mk(mk)
        D, tr = G.unsplit(e, half, mk)
        gm = G.gamma_labels(D.days)
        for r in G.RULES:
            j[mk][r]["kept_minus_opposite"] = {q: clean(diff_range(tr[r], D.days, gm, q)) for q in G.REGIMES}
    for r in G.RULES:
        q = j["NQ"][r]; g = q["pick"]
        x = {s: float(v[(v.market == "NQ") & (v.rule == r) & (v.regime_from == s) & (v.regime == g)]["all_main"].iloc[0]) for s in ("gamma", "standin")}
        q["luck_shuffle"] = {"draws": n, "p_pick_alone": p(sh[f"{r}|{g}"], x["gamma"]),
                             "p_rule_3_versions": p(sh[[c for c in mine if c[0] == r]].max(axis=1), x["gamma"]),
                             "p_my_9_versions": p(sh[mine].max(axis=1), x["gamma"]),
                             "p_standin_alone": p(sh[f"{r}|standin_{g}"], x["standin"]),
                             "p_standin_9_versions": p(sh[st].max(axis=1), x["standin"]),
                             "p_unsplit_alone": p(sh[f"{r}|unsplit"], q["unsplit"]["all_main"]),
                             "null_mean_sharpe": float(sh[f"{r}|{g}"].mean())}
        m = q["full_gamma"]["metrics"]
        q["bar"] = {"p1_robust_0.3": q["robust_p1"][g] >= 0.3, "p2_0.5": m["p2_main"] >= 0.5, "p3_0.5": m["p3_main"] >= 0.5,
                    "positive_at_0.02%": m["all_hi"] > 0, "30_trades_each_period": min(m["p1_n"], m["p2_n"], m["p3_n"]) >= 30,
                    "family_luck": q["luck_shuffle"]["p_my_9_versions"] <= 0.05, "gamma_helps": q["controls_gamma"]["helps"],
                    "standin_helps": q["controls_standin"]["helps"]}
        print(r, g, clean(q["luck_shuffle"]), q["bar"]); print("   NQ", q["kept_minus_opposite"]); print("   ES", j["ES"][r]["kept_minus_opposite"])
    j["random_walk_mean_sharpe"] = json.load(open(G.SCR / "rw.json"))
    json.dump(clean(j), open(BEST / "report.json", "w"), indent=1)


def trials():
    """One append: 9 gamma versions and the 9 stand-in re-runs."""
    t = dt.date.today().isoformat()
    rows = [f"gvB,gamma_vwap_{r},{g} ({s}),NQ+ES 2012-12..2025-12,{t}\n" for s in ("gamma", "standin") for r in G.RULES for g in G.REGIMES]
    rows += [f"gvB,gamma_vwap_standin,{c},p1 pick 2012-12..2021-09,{t}\n" for c in pd.read_csv(G.OUT / "proxy_candidates.csv")["candidate"]]
    with open(T2.TRIALS, "a", newline="") as f:
        f.write("".join(rows))
    print("logged", len(rows))


if __name__ == "__main__":
    a = sys.argv[1:]
    G.SCR.mkdir(parents=True, exist_ok=True)
    {"real": real, "rw": rw, "report": report, "trials": trials}[a[0]]() if a[0] != "shuffle" else shuffle(int(a[1]))
