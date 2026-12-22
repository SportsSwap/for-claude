"""R7-T2 runner. From pa_lab:  LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round7/t2/r7t2_run.py <step>
steps: real (all versions NQ + ES, picks, reports), shuffle <nsim> <seed0> (slot-shuffle null, every version),
luck (combine the shuffles into p values), trials (log every version once).
"""
import datetime as dt
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t2_core as core  # noqa: E402
import r7t2_sims as S  # noqa: E402

lc = core.lc
OUT = core.OUT
SCR = core.SCR
SCR.mkdir(parents=True, exist_ok=True)

FOLDER = {"i8a": "i8_fh_width", "i8b": "i8_fh_width", "i9": "i9_two_index_noise", "i10": "i10_tod_expansion",
          "i11": "i11_open_drive", "i12": "i12_asia_range", "i13": "i13_em_fade", "i14": "i14_gap_pair"}
IDEA_FAMS = {"i8": ["i8a", "i8b"], "i9": ["i9"], "i10": ["i10"], "i11": ["i11"], "i12": ["i12"], "i13": ["i13"],
             "i14": ["i14"]}
GRIDS = {
    "i8a": {"w_hi": [1.3, 1.6], "exit": ["close", "1FH"], "w_lo": [0.6, 0.75], "arm": ["on", "off"]},
    "i8b": {"c": [0.25, 0.35], "stop": ["opp", "mid"], "target": ["none", "1FH"]},
    "i9": {"vm": [1.0, 1.5], "A": ["A0", "A1", "A2"], "exit": ["r5", "hold"], "entries": ["first", "all"]},
    "i10": {"e": [2.0, 2.5], "exit": ["close", "2R"], "trend": ["none", "SMA50"], "bar": [15, 30]},
    "i11": {"Z": [1.5, 2.0, 2.5], "stop": ["range", "atr"], "target": ["none", "3R"]},
    "i12": {"win": ["tokyo", "asia", "prelondon"], "entry": ["touch", "close5"], "stop": ["far", "a05", "a10"],
            "target": ["none", "2R", "3R"], "exit": ["16:00", "11:30"]},
    "i13": {"k": [0.75, 1.0, 1.25], "target": ["pc", "half"], "gate": ["off", "on"]},
    "i14": {"k": [0.5, 1.0, 1.5], "exit": ["16:00", "12:00"], "legs": ["pair", "nq"]},
}
JOINT = {"i9", "i14", "i9es", "i14es"}
# fixed report-only versions (counted in trials and in the shuffle)
EXTRA_FIXED = [("i8ctl", ("close",)), ("i8ctl", ("1FH",))] + \
    [("i9es", v) for _, v in itertools.product([0], itertools.product(*GRIDS["i9"].values()))] + \
    [("i13mirror", (k,)) for k in GRIDS["i13"]["k"]] + \
    [("i14es", (k, x)) for k in GRIDS["i14"]["k"] for x in GRIDS["i14"]["exit"]]


def vname(fam, v):
    return fam + ":" + ",".join(str(x) for x in v)


def grid_items(G):
    keys = list(G)
    for ix in itertools.product(*[range(len(G[k])) for k in keys]):
        yield ix, tuple(G[k][i] for k, i in zip(keys, ix))


# ------------------------------------------------------------------ contexts
class Ctx:
    """Everything one market needs (features from completed days only)."""

    def __init__(self, e, mk, vol_prev):
        self.e, self.mk = e, mk
        g = core.rth_grid(e)
        g.mkt = mk
        self.g = g
        self.D = core.C6.daily_for(g, mk)
        self.fh = S.fh_feats(g)
        self.vol = vol_prev
        self.exp = {(ee, w): S.expansion_signals(g, w, ee) for ee in GRIDS["i10"]["e"] for w in GRIDS["i10"]["bar"]}
        self.zm = S.open_drive_z(g)
        self.rr = {w: S.asia_range(e, w) for w in S.WINDOWS}


class Joint:
    def __init__(self, eN, eE):
        self.gN = core.rth_grid(eN); self.gN.mkt = "NQ"
        self.gE = core.rth_grid(eE); self.gE.mkt = "ES"
        self.sN = S.noise_sigma(self.gN); self.sE = S.noise_sigma(self.gE)
        self.pf = S.pair_feats(self.gN, self.gE)


def run_version(c, j, fam, v, touch=False):
    """c = single-market Ctx (the traded market), j = Joint (NQ+ES on common days)."""
    if fam == "i8a":
        return S.i8a_trades(c.g, *v, f=c.fh, touch=touch)
    if fam == "i8b":
        return S.i8b_trades(c.g, c.D, *v, f=c.fh, touch=touch)
    if fam == "i8ctl":
        return S.i8_control(c.g, v[0], f=c.fh)
    if fam == "i9":
        return S.i9_trades(j.gN, j.gE, *v, sA=j.sN, sB=j.sE, mkt="NQ")
    if fam == "i9es":
        return S.i9_trades(j.gE, j.gN, *v, sA=j.sE, sB=j.sN, mkt="ES")
    if fam == "i10":
        e, ex, tr, w = v
        return S.i10_trades(c.g, c.D, e, ex, tr, w, sig=c.exp[(e, w)], touch=touch)
    if fam == "i10open":
        e, ex, tr, w = v
        return S.i10_trades(c.g, c.D, e, ex, tr, w, include_open=True)
    if fam == "i11":
        return S.i11_trades(c.g, c.D, *v, zm=c.zm, touch=touch)
    if fam == "i11atr05":
        Z, tg = v
        return S.i11_trades(c.g, c.D, Z, "atr", tg, atr_mult=0.05, zm=c.zm)
    if fam == "i12":
        return S.i12_trades(c.e, c.D, *v, rr=c.rr[v[0]], touch=touch, mkt=c.mk)
    if fam == "i13":
        return S.i13_trades(c.g, c.vol, *v, touch=touch)
    if fam == "i13mirror":
        return S.i13_mirror(c.g, c.vol, v[0])
    if fam == "i14":
        return S.i14_trades(j.gN, j.gE, *v, f=j.pf)
    if fam == "i14es":
        return S.i14_trades(j.gN, j.gE, v[0], v[1], "es", f=j.pf)
    raise KeyError(fam)


def grid_versions():
    for fam, G in GRIDS.items():
        for ix, v in grid_items(G):
            yield fam, ix, v


def extra_dynamic():
    """Pick-dependent report-only versions (after the real step)."""
    f = OUT / "summary_all.json"
    if not f.exists():
        return []
    s = json.load(open(f))
    out = []
    if "i10" in s:
        out.append(("i10open", tuple(s["i10"]["pick_v"])))
    if "i11" in s:
        pv = s["i11"]["pick_v"]
        out.append(("i11atr05", (pv[0], pv[2])))
    return [(f_, tuple(v)) for f_, v in out]


def all_versions():
    for fam, ix, v in grid_versions():
        yield fam, v
    for fam, v in EXTRA_FIXED + extra_dynamic():
        yield fam, v


# ------------------------------------------------------------------ loading
def vol_prev(days, mk):
    return core.C6.vol_feats(days, mk)["prev"]


def load_all():
    eN, eE = core.load_ext("NQ"), core.load_ext("ES")
    common = np.intersect1d(eN["days"], eE["days"])
    cN = Ctx(eN, "NQ", vol_prev(eN["days"], "NQ"))
    cE = Ctx(eE, "ES", vol_prev(eE["days"], "ES"))
    j = Joint(core.subset(eN, common), core.subset(eE, common))
    return cN, cE, j


# ------------------------------------------------------------------ reports
def pick(rows):
    rob = lc.robust({r["ix"]: r["p1_main"] for r in rows})
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    return max(rows, key=lambda r: r["robust_p1"])


def luck_basic(tr, days, n_fam, n_all):
    pt = core.per_trade(tr, "main")
    r = pt["pct"].to_numpy()
    out = {"ttest_net_pct": {**lc.ttest_R(r, n_fam), "p_bonf_all_r7t2": min(1.0, lc.ttest_R(r)["p"] * n_all)}}
    single = tr.groupby("tid")["mkt"].count().max() == 1 if len(tr) else True
    if single and len(tr) > 2 and np.isfinite(tr["risk"]).all() and (tr["risk"] > 0).all():
        R = ((core.gross_pts(tr) - tr["cpt"].to_numpy()) / tr["risk"].to_numpy())
        out["ttest_R"] = {**lc.ttest_R(R, n_fam), "p_bonf_all_r7t2": min(1.0, lc.ttest_R(R)["p"] * n_all)}
        out["mc_R"] = lc.trade_order_mc(R, n=10000)
        out["avg_R"] = round(float(R.mean()), 4)
    out["mc_usd"] = lc.trade_order_mc(pt["usd"].to_numpy(), n=10000)
    return out


def full_report(tr, days, last, mk, n_fam, n_all, sd_ann):
    pnl = core.daily(tr, days, "main")
    pt = core.per_trade(tr, "main")
    rep = {"periods": lc.per_period(days, pnl, pt["day"].to_numpy(), pt["pct"].to_numpy(),
                                    core.all_bounds()).round(3).to_dict("records"),
           "per_year": lc.per_year(days, pnl, pt["day"].to_numpy(), pt["pct"].to_numpy()).round(3).to_dict("records"),
           "usd_main": core.dollar_report(tr, days, "main"), "usd_x2": core.dollar_report(tr, days, "x2"),
           "usd_bad_fills": core.dollar_report(tr, days, "bad"), "usd_nano": core.dollar_report(tr, days, "nano"),
           "cost_table": core.cost_table(tr, days),
           "buy_hold_1_contract": core.R5.buy_hold_usd(days, last, core.MK[mk]["upt"]),
           "hold": core.hold_minutes(tr),
           "deflated": core.R5.deflated_sharpe(pnl, core.n_trials(), max(sd_ann, 1e-6))}
    rep.update(luck_basic(tr, days, n_fam, n_all))
    return rep


def removed(base, kept, days):
    """Trades of `base` whose day has no trade in `kept` (the filter's removed trades)."""
    keep = set(kept["day"].tolist())
    rem = base[~base["day"].isin(keep)]
    return {"removed": core.metrics(rem, days), "removed_usd": core.dollar_report(rem, days) if len(rem) else {},
            "kept": core.metrics(kept, days)}


def real():
    t0 = time.time()
    cN, cE, j = load_all()
    print("loaded", len(cN.g.days), len(cE.g.days), len(j.gN.days), f"{time.time() - t0:.0f}s", flush=True)
    res = {}
    for fam, ix, v in grid_versions():
        res[("NQ", fam, v)] = run_version(cN, j, fam, v)
        if fam not in JOINT:
            res[("ES", fam, v)] = run_version(cE, j, fam, v)
    for fam, v in EXTRA_FIXED:
        res[("NQ", fam, v)] = run_version(cN, j, fam, v)
    print("versions done", f"{time.time() - t0:.0f}s", flush=True)
    n_all = sum(1 for _ in grid_versions()) + len(EXTRA_FIXED) + 2
    # hole / same-day check
    for k, tr in res.items():
        assert (tr["xbar"] >= tr["ebar"]).all(), k
    summary = {}
    for fam, G in GRIDS.items():
        c = cE if False else cN
        days = j.gN.days if fam in JOINT else cN.g.days
        rows, es_rows = [], {}
        for ix, v in grid_items(G):
            rows.append({"ix": ix, "version": vname(fam, v), **core.metrics(res[("NQ", fam, v)], days)})
            if ("ES", fam, v) in res:
                es_rows[vname(fam, v)] = core.metrics(res[("ES", fam, v)], cE.g.days)
        pk = pick(rows)
        pd.DataFrame(rows).drop(columns="ix").to_csv(OUT / FOLDER[fam] / f"grid_NQ_{fam}.csv", index=False)
        if es_rows:
            pd.DataFrame([{"version": k, **x} for k, x in es_rows.items()]).to_csv(
                OUT / FOLDER[fam] / f"grid_ES_{fam}.csv", index=False)
        v = tuple(G[k][i] for k, i in zip(G, pk["ix"]))
        tr = res[("NQ", fam, v)]
        sd_ann = float(np.std([r["p1_main"] for r in rows], ddof=1))
        last = j.gN.last if fam in JOINT else cN.g.last
        rep = {"family": fam, "pick": pk["version"], "pick_v": list(v), "pick_row": {k: x for k, x in pk.items() if k != "ix"},
               "n_versions": len(rows),
               "versions_positive_p1_main": int(sum(r["p1_main"] > 0 for r in rows)),
               "versions_p1_ge_0.3": int(sum(r["p1_main"] >= 0.3 for r in rows)),
               "versions_positive_all_main": int(sum(r["all_main"] > 0 for r in rows)),
               "versions_positive_p1_p2_p3": int(sum(r["p1_main"] > 0 and r["p2_main"] > 0 and r["p3_main"] > 0
                                                     for r in rows)),
               "best_raw_p1": max(rows, key=lambda r: r["p1_main"])["version"],
               "screen": "DEAD (p1 < 0.3)" if pk["p1_main"] < 0.3 else "survives screen"}
        rep.update(full_report(tr, days, last, "NQ", len(rows), n_all, sd_ann))
        if es_rows:
            rep["es_same_version"] = es_rows[pk["version"]]
            rep["es_usd_main"] = core.dollar_report(res[("ES", fam, v)], cE.g.days, "main")
            rep["es_cost_table"] = core.cost_table(res[("ES", fam, v)], cE.g.days)
            rep["es_versions_positive_all_main"] = int(sum(x["all_main"] > 0 for x in es_rows.values()))
        extra(fam, v, tr, cN, cE, j, rep, res)
        summary[fam] = rep
        with open(OUT / FOLDER[fam] / f"summary_{fam}.json", "w") as f:
            json.dump(rep, f, indent=1, default=str)
        print(fam, "PICK", pk["version"], "p1/p2/p3", pk["p1_main"], pk["p2_main"], pk["p3_main"], rep["screen"],
              "| $/yr", rep["usd_main"].get("usd_per_year"), "| avg $", rep["usd_main"].get("avg_usd_per_trade"),
              "| ES all", rep.get("es_same_version", {}).get("all_main"), f"{time.time() - t0:.0f}s", flush=True)
    # idea-level pick for idea 8 (two sub-grids)
    a, b = summary["i8a"], summary["i8b"]
    summary["i8"] = {"pick_family": "i8a" if a["pick_row"]["robust_p1"] >= b["pick_row"]["robust_p1"] else "i8b"}
    with open(OUT / "summary_all.json", "w") as f:
        json.dump({k: ({x: y for x, y in r.items() if x in ("pick", "pick_v", "pick_row", "screen", "n_versions")}
                       if k != "i8" else r) for k, r in summary.items()}, f, indent=1, default=str)


def extra(fam, v, tr, cN, cE, j, rep, res):
    g = cN.g
    days = g.days
    if fam == "i8a":
        w_hi, ex, w_lo, arm = v
        rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        rep["wide_half"] = core.metrics(S.i8a_trades(g, *v, f=cN.fh, part="wide"), days)
        rep["narrow_half"] = core.metrics(S.i8a_trades(g, *v, f=cN.fh, part="narrow"), days) if arm == "on" else None
        ctl = S.i8_control(g, ex, f=cN.fh)
        rep["control_all_days_break"] = core.metrics(ctl, days)
        wide_days = set(S.i8a_trades(g, *v, f=cN.fh, part="wide")["day"].tolist())
        with np.errstate(invalid="ignore"):
            wmask = np.isfinite(cN.fh["W"]) & (cN.fh["W"] >= w_hi)
        rem = S.i8_control(g, ex, f=cN.fh, valid=(cN.fh["w"] > 0) & ~wmask & np.isfinite(cN.fh["W"]))
        rep["removed_break_on_medium_narrow_days"] = core.metrics(rem, days)
        rep["removed_break_usd"] = core.dollar_report(rem, days) if len(rem) else {}
        rep["wide_days_traded"] = len(wide_days)
    elif fam == "i8b":
        c, st, tg = v
        if tg != "none":
            rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        rem = S.i8b_trades(g, cN.D, c, st, tg, f=cN.fh, invert=True)
        rep["removed_wide_fh_days"] = core.metrics(rem, days)
        rep["removed_usd"] = core.dollar_report(rem, days) if len(rem) else {}
    elif fam == "i9":
        vm, A, ex, en = v
        base = res[("NQ", "i9", (vm, "A0", ex, en))]
        a1 = res[("NQ", "i9", (vm, "A1", ex, en))]
        jd = j.gN.days
        key = lambda t: set(zip(t["day"].tolist(), t["ebar"].tolist()))  # noqa: E731
        k1 = key(a1)
        rem = base[[(dd, eb) not in k1 for dd, eb in zip(base["day"], base["ebar"])]]
        rep["a1_removed_trades"] = core.metrics(rem, jd)
        mir = rem.copy(); mir["side"] = -mir["side"]
        rep["a1_removed_mirror_fade"] = core.metrics(mir, jd)
        rep["a0_control_same_settings"] = core.metrics(base, jd)
        rep["es_traded_same_version"] = core.metrics(res[("NQ", "i9es", v)], jd)
        rep["es_traded_usd"] = core.dollar_report(res[("NQ", "i9es", v)], jd)
        es_rows = [core.metrics(res[("NQ", "i9es", vv)], jd) for _, vv in grid_items(GRIDS["i9"])]
        rep["es_traded_versions_positive_all"] = int(sum(r["all_main"] > 0 for r in es_rows))
    elif fam == "i10":
        e, ex, trd, w = v
        if ex == "2R":
            rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        rep["report_opening_bar_included"] = core.metrics(run_version(cN, j, "i10open", v), days)
        if trd != "none":
            base = res[("NQ", "i10", (e, ex, "none", w))]
            rep["trend_filter_removed"] = removed(base, tr, days)
    elif fam == "i11":
        Z, st, tg = v
        if tg == "3R":
            rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        small = S.i11_trades(g, cN.D, Z, st, tg, zm=cN.zm, below=True)
        rep["removed_small_open_days"] = core.metrics(small, days)
        rep["removed_usd"] = core.dollar_report(small, days) if len(small) else {}
        rep["report_atr005_stop"] = core.metrics(run_version(cN, j, "i11atr05", (Z, tg)), days)
    elif fam == "i12":
        if v[3] != "none":
            rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        rep["window_coverage_share"] = {w: round(float((cN.rr[w][2] >= 0.8).mean()), 3) for w in S.WINDOWS}
    elif fam == "i13":
        rep["touch_variant"] = core.metrics(run_version(cN, j, fam, v, touch=True), days)
        rep["mirror_follow"] = {str(k): core.metrics(res[("NQ", "i13mirror", (k,))], days) for k in GRIDS["i13"]["k"]}
        rep["touch_rates_real"] = S.em_touch_rates(g, cN.vol)
        rep["touch_rates_real_es"] = S.em_touch_rates(cE.g, cE.vol)
    elif fam == "i14":
        rep["es_leg_alone"] = {vname("i14es", (k, x)): core.metrics(res[("NQ", "i14es", (k, x))], j.gN.days)
                               for k in GRIDS["i14"]["k"] for x in GRIDS["i14"]["exit"]}
        rep["mes_per_mnq_share"] = {str(int(k)): round(float((j.pf["nmes"] == k).mean()), 3)
                                    for k in np.unique(j.pf["nmes"][np.isfinite(j.pf["nmes"])])}


# ------------------------------------------------------------------ slot shuffle
def shuffle(nsim, seed0):
    eN, eE = core.load_ext("NQ"), core.load_ext("ES")
    common = np.intersect1d(eN["days"], eE["days"])
    jN, jE = core.subset(eN, common), core.subset(eE, common)
    volN = vol_prev(eN["days"], "NQ")
    versions = list(all_versions())
    names = [vname(f, v) for f, v in versions]
    f = SCR / f"shuffle_{seed0}.csv"
    rows = []
    t0 = time.time()
    for s in range(nsim):
        rng = np.random.default_rng([seed0, s])
        n, K = eN["c"].shape
        day = np.repeat(np.arange(n), K); kk = np.tile(np.arange(K), n)
        idx = core.joint_index(day, kk, 1, rng)
        o, h, l, c = (x.reshape(n, K) for x in core.apply_index(eN["o"].ravel(), eN["h"].ravel(), eN["l"].ravel(),
                                                                  eN["c"].ravel(), idx, day, 1))
        sN = {"days": eN["days"], "o": o, "h": h, "l": l, "c": c, "v": eN["v"], "present": eN["present"]}
        cN = Ctx(sN, "NQ", volN)
        pN, pE = core.shuffled_pair(jN, jE, rng)
        jj = Joint(pN, pE)
        row = []
        for fam, v in versions:
            tr = run_version(cN, jj, fam, v)
            days = jj.gN.days if fam in JOINT else cN.g.days
            row.append(core.sharpe_all(tr, days, "main"))
        rows.append(row)
        if s % 5 == 4 or s == nsim - 1:
            pd.DataFrame(rows, columns=names).to_csv(f, index=False)
            print(seed0, s + 1, f"{time.time() - t0:.0f}s", flush=True)
    if nsim and False:
        pass


def luck():
    files = sorted(SCR.glob("shuffle_*.csv"))
    sims = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    summ = json.load(open(OUT / "summary_all.json"))
    cN, cE, j = load_all()
    versions = list(all_versions())
    real_all = {}
    for fam, v in versions:
        days = j.gN.days if fam in JOINT else cN.g.days
        real_all[vname(fam, v)] = core.sharpe_all(run_version(cN, j, fam, v), days, "main")
    cols = [c for c in sims.columns if c in real_all]
    sims = sims[cols].dropna()
    mx_all = sims.max(axis=1).to_numpy()
    out = {"n_shuffles": int(len(sims)), "n_versions": len(cols),
           "null_max_over_all_versions": {"median": round(float(np.median(mx_all)), 3),
                                          "p95": round(float(np.percentile(mx_all, 95)), 3)}}
    for fam in GRIDS:
        pkn = summ[fam]["pick"]
        real = real_all[pkn]
        idea = [k for k, fs in IDEA_FAMS.items() if fam in fs][0]
        pref = {"i8": ("i8a:", "i8b:", "i8ctl:"), "i9": ("i9:", "i9es:"), "i10": ("i10:", "i10open:"),
                "i11": ("i11:", "i11atr05:"), "i12": ("i12:",), "i13": ("i13:", "i13mirror:"),
                "i14": ("i14:", "i14es:")}[idea]
        famcols = [c for c in cols if c.startswith(pref)]
        mx_f = sims[famcols].max(axis=1).to_numpy()
        out[fam] = {"pick": pkn, "real_all_sharpe": round(real, 3),
                    "p_single": round(float((1 + (sims[pkn] >= real).sum()) / (1 + len(sims))), 4),
                    "p_familywise_idea": round(float((1 + (mx_f >= real).sum()) / (1 + len(sims))), 4),
                    "p_familywise_all_r7t2": round(float((1 + (mx_all >= real).sum()) / (1 + len(sims))), 4),
                    "null_median_pick": round(float(sims[pkn].median()), 3),
                    "null_p95_pick": round(float(sims[pkn].quantile(0.95)), 3)}
        sf = OUT / FOLDER[fam] / f"summary_{fam}.json"
        rep = json.load(open(sf))
        rep["slot_shuffle"] = out[fam] | {"n_shuffles": int(len(sims)), "n_versions_all": len(cols)}
        json.dump(rep, open(sf, "w"), indent=1, default=str)
    json.dump(out, open(OUT / "slot_shuffle.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def touch_baseline(nsim=50, seed=99):
    """Idea 13 random baseline: EM touch rates on slot-shuffled NQ markets (real VXN)."""
    eN = core.load_ext("NQ")
    volN = vol_prev(eN["days"], "NQ")
    n, K = eN["c"].shape
    day = np.repeat(np.arange(n), K); kk = np.tile(np.arange(K), n)
    rates = []
    for s in range(nsim):
        rng = np.random.default_rng([seed, s])
        idx = core.joint_index(day, kk, 1, rng)
        o, h, l, c = (x.reshape(n, K) for x in core.apply_index(eN["o"].ravel(), eN["h"].ravel(), eN["l"].ravel(),
                                                                  eN["c"].ravel(), idx, day, 1))
        g = core.rth_grid({"days": eN["days"], "o": o, "h": h, "l": l, "c": c, "v": eN["v"]})
        rates.append(S.em_touch_rates(g, volN))
    df = pd.DataFrame(rates)
    sf = OUT / FOLDER["i13"] / "summary_i13.json"
    rep = json.load(open(sf))
    rep["touch_rates_shuffled_baseline"] = {"median": df.median().round(4).to_dict(),
                                            "p5": df.quantile(0.05).round(4).to_dict(),
                                            "p95": df.quantile(0.95).round(4).to_dict(), "n": nsim}
    json.dump(rep, open(sf, "w"), indent=1, default=str)
    print(rep["touch_rates_real"], rep["touch_rates_shuffled_baseline"])


def trials():
    rows = [(f, vname(f, v) + (" [NQ+ES]" if f not in JOINT else " [NQ with ES]")) for f, v in all_versions()]
    core.log_trials(rows, "Dec2012-Dec2025 (no 2026); pick p1")
    print(len(rows), "rows logged; TRIALS rows now", core.n_trials())


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "real":
        real()
    elif step == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif step == "luck":
        luck()
    elif step == "touch":
        touch_baseline()
    elif step == "trials":
        trials()
    elif step == "time":
        t0 = time.time()
        cN, cE, j = load_all()
        print("load", round(time.time() - t0, 1), flush=True)
        for fam in list(GRIDS) + ["i8ctl", "i9es", "i13mirror", "i14es"]:
            t1 = time.time(); nv = 0
            for f2, v in all_versions():
                if f2 == fam:
                    run_version(cN, j, fam, v); nv += 1
            print(fam, nv, round(time.time() - t1, 2), flush=True)
