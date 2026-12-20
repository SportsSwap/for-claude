"""R6-T2 runner. From pa_lab:  LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round6/t2/r6t2_run.py <step>
steps: real (all versions NQ + ES, picks, reports), shuffle <nsim> <seed> (slot-shuffle null, every version),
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
import r6t2_core as core  # noqa: E402
import r6t2_sims as S  # noqa: E402

lc = core.lc
OUT = core.OUT
SCR = core.SCR
SCR.mkdir(parents=True, exist_ok=True)

FOLDER = {"i13": "i13_stretched_noise", "i14": "i14_noise_pullback", "i15": "i15_noise_fade",
          "i16fade": "i16_gap_vxn", "i16go": "i16_gap_vxn", "i17": "i17_pinball", "i18orb": "i18_orb15_crabel",
          "i18crabel": "i18_orb15_crabel", "i19": "i19_dip_addon"}

GRIDS = {
    "i13": {"D": ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"], "VM": [1.0, 1.5], "L": [14, 20],
            "entries": ["all", "first"], "exit": ["check", "check+2R"]},
    "i14": {"entry": ["S1", "S2", "S3", "K05", "K10"], "W": [30, 60], "nofill": ["skip", "market"],
            "O": ["none", "O1"]},
    "i15": {"R": [60, 70], "Q": [0.5, 0.33], "T": ["T1", "T2"], "S": ["S1", "S2"], "W": ["12:00", "14:30"]},
    "i16fade": {"g": [0.25, 0.5, 0.75], "X": ["X1", "X2"], "E": ["09:35", "10:00"], "T": ["full", "half"],
                "S": ["OR", "GAP"], "time": ["10:30", "12:00", "16:00"]},
    "i16go": {"g": [0.25, 0.5, 0.75], "X": ["X1", "X2"], "R": [1.5, 2, 3], "time": ["12:00", "16:00"]},
    "i17": {"O": ["LBR1", "LBR2"], "Th": ["30/70", "20/80"], "F": ["none", "SMA200"], "RW": ["60", "30"],
            "AF": [False, True], "E": [1, 2, 3, 4, 5]},
    "i18orb": {"T": [1, 1.5, 2, None], "C": ["11:30", "15:00"], "RA": ["first", "rearm"], "F": ["none", "H1", "VW"],
               "DF": ["none", "WR", "NR4"]},
    "i18crabel": {"m": [1.0, 1.5, 2.0], "X": ["close", "next_open"], "DF": ["none", "NR4", "IDNR4"]},
    "i19": {"A": [1, 2], "L": ["L1", "L2"], "TR": ["NB1.0", "NB1.5", "CH"]},
}


def vname(fam, v):
    return fam + ":" + ",".join(str(x) for x in v)


def grid_items(G):
    keys = list(G)
    for ix in itertools.product(*[range(len(G[k])) for k in keys]):
        yield ix, tuple(G[k][i] for k, i in zip(keys, ix))


# ------------------------------------------------------------------ context (everything known before each day)
class Ctx:
    def __init__(self, g, mk, vf):
        self.g, self.mk, self.vf = g, mk, vf
        D = core.daily_for(g, mk)
        self.D = D
        self.sig = {14: S.noise_sigma(g, 14), 20: S.noise_sigma(g, 20)}
        self.a5 = core.block_range_mean(g, 5)
        self.a30 = core.block_range_mean(g, 30)
        self.hc, self.he, self.hends = core.tf_ema(g, 60, 50)
        self.c15, self.e15, _ = core.tf_ema(g, 15, 50)
        p = D.p
        with np.errstate(invalid="ignore"):
            wr = p["tr"] >= 1.2 * p["atr20"]
            rsi_lo = p["rsi5"] < 50
            self.dmask = {"D0": np.ones(len(g.days), bool), "D1": p["nr4"], "D2": p["tri"], "D3": rsi_lo,
                          "D4": vf["prev"] > vf["med252"], "D5": vf["prev"] >= 1.05 * vf["sma10"], "D6": wr,
                          "D7": (p["nr4"] | p["tri"]) & rsi_lo}
            self.regime = {(R, Q): (p["rsi5"] > R) & (vf["prev"] < (vf["med252"] if Q == 0.5 else vf["q33"]))
                           for R in (60, 70) for Q in (0.5, 0.33)}
            self.stress = {"X1": np.nan_to_num(vf["open_chg"], nan=-1.0) >= 0.05, "X2": vf["prev"] > vf["p80"]}
            up = g.o[:, 0] > g.prev
            self.trend_ok = (up & (g.prev > p["sma50"])) | (~up & (g.prev < p["sma50"]))
            self.orbdf = {"none": np.ones(len(g.days), bool), "WR": wr, "NR4": p["nr4"]}
            self.crdf = {"none": np.ones(len(g.days), bool), "NR4": p["nr4"], "IDNR4": p["inside"] & p["nr4"]}
        self.leg1, self.legs = S.leg1_trades(g, D)


def make_ctx(g, mk):
    return Ctx(g, mk, core.vol_feats(g.days, mk))


def run_version(ctx, fam, v, touch=False):
    g, D = ctx.g, ctx.D
    if fam == "i13":
        Dn, vm, L, ent, ex = v
        return S.noise_trades(g, ctx.sig[L], vm, ex, day_mask=ctx.dmask[Dn], first_only=ent == "first", touch=touch)
    if fam == "i14":
        et, W, nf, O = v
        return S.pullback_trades(g, ctx.sig[20], ctx.a5, et, W, nf == "market", O == "O1", touch=touch)
    if fam == "i15":
        R, Q, T, Sx, W = v
        mask = ctx.regime[(R, Q)] if R is not None else np.ones(len(g.days), bool)
        return S.fade_trades(g, ctx.sig[14], ctx.a30, D.p["atr14"], mask, T, Sx, W, touch=touch)
    if fam == "i16fade":
        gm, X, E, T, Sx, tm = v
        mask = ctx.stress[X] if X is not None else np.ones(len(g.days), bool)
        return S.gap_fade_trades(g, D.p["atr14"], gm, mask, E, T, Sx, tm, touch=touch)
    if fam == "i16go":
        gm, X, R, tm = v
        calm = ~ctx.stress[X] if X is not None else np.ones(len(g.days), bool)
        return S.gap_go_trades(g, D.p["atr14"], gm, calm & ctx.trend_ok, R, tm, touch=touch)
    if fam == "i17":
        O, Th, F, RW, AF, E = v
        return S.pinball_trades(g, D, O, Th, F, RW, AF, E, touch=touch)
    if fam == "i18orb":
        T, C, RA, F, DF = v
        return S.orb15_trades(g, ctx.orbdf[DF], ctx.hc, ctx.he, ctx.hends, T, C, RA, F, touch=touch)
    if fam == "i18crabel":
        m, X, DF = v
        return S.crabel_trades(g, D, ctx.crdf[DF], m, X)
    if fam == "i19":
        A, Lm, TR = v
        return S.addon_trades(g, ctx.legs, ctx.sig[20], ctx.c15, ctx.e15, A, Lm, TR)
    raise KeyError(fam)


def all_versions():
    for fam, G in GRIDS.items():
        for ix, v in grid_items(G):
            yield fam, ix, v


# ------------------------------------------------------------------ picking and reports
def pick(rows):
    rob = lc.robust({r["ix"]: r["p1_main"] for r in rows})
    for r in rows:
        r["robust_p1"] = round(rob[r["ix"]], 3)
    return max(rows, key=lambda r: r["robust_p1"])


def mc_and_t(tr, mk, n_fam, n_all):
    m = core.MARKETS[mk]
    r = core.trade_pct(tr, cost_pts=m["main"])
    out = {"ttest_net_pct": {**lc.ttest_R(r, n_fam), "p_bonf_all_r6t2": min(1.0, lc.ttest_R(r)["p"] * n_all)}}
    if (tr["risk"] > 0).all() and len(tr) > 2:
        R = ((tr.side * (tr.exit - tr.entry) - m["main"]) / tr.risk).to_numpy()
        out["ttest_R"] = {**lc.ttest_R(R, n_fam), "p_bonf_all_r6t2": min(1.0, lc.ttest_R(R)["p"] * n_all)}
        out["mc_R"] = lc.trade_order_mc(R, n=10000)
    out["mc_usd"] = lc.trade_order_mc(core.usd(tr, m["main"], m["usd_pt"]), n=10000)
    return out


def full_report(tr, ctx, n_fam, n_all, sd_ann):
    g, mk = ctx.g, ctx.mk
    m = core.MARKETS[mk]
    days = g.days
    pnl = core.daily_pnl(tr, days, cost_pts=m["main"])
    r = core.trade_pct(tr, cost_pts=m["main"])
    xd = core.xdays(tr)
    rep = {"periods": lc.per_period(days, pnl, xd, r, core.all_bounds()).round(3).to_dict("records"),
           "per_year": lc.per_year(days, pnl, xd, r).round(3).to_dict("records"),
           "usd_main": core.dollars(tr, mk, "main"), "usd_high": core.dollars(tr, mk, "high"),
           "usd_x2": core.dollars(tr, mk, "x2"),
           "buy_hold_1_contract": core.R5.buy_hold_usd(days, g.last, m["usd_pt"]),
           "hold": core.hold_stats(tr),
           "deflated": core.R5.deflated_sharpe(pnl, core.n_trials(), sd_ann)}
    rep.update(mc_and_t(tr, mk, n_fam, n_all))
    return rep


def placebo(base, ctx, masks, real_key, ndraw=2000, seed=1, by_trades=False):
    """Random-day filter with the same days kept per calendar year (family-wise over `masks`); circular shift too.
    base = trades of the UNFILTERED rule; masks = {name: bool per grid day}; statistic = whole-window Sharpe (main)."""
    g, mk = ctx.g, ctx.mk
    days = g.days
    n = len(days)
    cost = core.MARKETS[mk]["main"]
    ei = np.searchsorted(days, base["day"].to_numpy())
    xi = np.searchsorted(days, core.xdays(base))
    r = core.trade_pct(base, cost_pts=cost)
    yrs = np.array([dt.date.fromordinal(int(x)).year for x in days])
    uy = np.unique(yrs)
    rng = np.random.default_rng(seed)

    def shp(mask):
        w = r * mask[ei]
        return lc.sharpe(np.bincount(xi, weights=w, minlength=n))

    real = {k: shp(np.asarray(v, bool)) for k, v in masks.items()}
    sims = np.zeros((ndraw, len(masks)))
    shifts = np.zeros((ndraw, len(masks)))
    for t in range(ndraw):
        for j, (k, v) in enumerate(masks.items()):
            v = np.asarray(v, bool)
            mk_ = np.zeros(n, bool)
            for y in uy:
                idx = np.flatnonzero(yrs == y)
                c = int(v[idx].sum())
                if c:
                    mk_[rng.choice(idx, c, replace=False)] = True
            sims[t, j] = shp(mk_)
            shifts[t, j] = shp(np.roll(v, int(rng.integers(21, n - 21))))
    names = list(masks)
    jr = names.index(real_key)
    single = float((1 + (sims[:, jr] >= real[real_key]).sum()) / (1 + ndraw))
    fam = float((1 + (sims.max(axis=1) >= real[real_key]).sum()) / (1 + ndraw))
    sh_single = float((1 + (shifts[:, jr] >= real[real_key]).sum()) / (1 + ndraw))
    sh_fam = float((1 + (shifts.max(axis=1) >= real[real_key]).sum()) / (1 + ndraw))
    return {"filter": real_key, "real_sharpe": round(real[real_key], 3),
            "real_by_filter": {k: round(v, 3) for k, v in real.items()},
            "days_kept_share": round(float(np.asarray(masks[real_key], bool).mean()), 3),
            "unfiltered_sharpe": round(shp(np.ones(n, bool)), 3),
            "random_same_hitrate": {"median": round(float(np.median(sims[:, jr])), 3),
                                    "p95": round(float(np.percentile(sims[:, jr], 95)), 3),
                                    "p_single": round(single, 4), "p_familywise": round(fam, 4)},
            "circular_shift": {"median": round(float(np.median(shifts[:, jr])), 3), "p_single": round(sh_single, 4),
                               "p_familywise": round(sh_fam, 4)},
            "draws": ndraw}


def removed_report(base, filt, ctx):
    """Trades of the unfiltered rule that the filter removed (by entry day), at MAIN cost."""
    keep = set(filt["day"].tolist())
    rem = base[~base["day"].isin(keep)]
    return {"removed": core.metrics(rem, ctx.g.days, ctx.mk), "kept": core.metrics(filt, ctx.g.days, ctx.mk)}


def real():
    t0 = time.time()
    res, ctxs = {}, {}
    for mk in ("NQ", "ES"):
        g = core.load_grid(mk)
        ctx = make_ctx(g, mk)
        ctxs[mk] = ctx
        print(mk, g.c.shape, dt.date.fromordinal(int(g.days[0])), dt.date.fromordinal(int(g.days[-1])),
              f"{time.time() - t0:.0f}s", flush=True)
        for fam, ix, v in all_versions():
            tr = run_version(ctx, fam, v)
            res[(mk, fam, v)] = (ix, tr)
        print(mk, "versions done", f"{time.time() - t0:.0f}s", flush=True)
    n_all = sum(1 for _ in all_versions())
    summary = {}
    for fam, G in GRIDS.items():
        rows, es_rows = [], {}
        for ix, v in grid_items(G):
            rows.append({"ix": ix, "version": vname(fam, v), **core.metrics(res[("NQ", fam, v)][1], ctxs["NQ"].g.days, "NQ")})
            es_rows[vname(fam, v)] = core.metrics(res[("ES", fam, v)][1], ctxs["ES"].g.days, "ES")
        pk = pick(rows)
        pd.DataFrame(rows).drop(columns="ix").to_csv(OUT / FOLDER[fam] / f"grid_NQ_{fam}.csv", index=False)
        pd.DataFrame([{"version": k, **x} for k, x in es_rows.items()]).to_csv(OUT / FOLDER[fam] / f"grid_ES_{fam}.csv",
                                                                             index=False)
        v = tuple(G[k][i] for k, i in zip(G, pk["ix"]))
        tr = res[("NQ", fam, v)][1]
        sd_ann = float(np.std([r["p1_main"] for r in rows], ddof=1))
        rep = {"family": fam, "pick": pk["version"], "pick_row": {k: x for k, x in pk.items() if k != "ix"},
               "n_versions": len(rows),
               "versions_positive_p1_main": int(sum(r["p1_main"] > 0 for r in rows)),
               "versions_p1_ge_0.3": int(sum(r["p1_main"] >= 0.3 for r in rows)),
               "versions_positive_all_main": int(sum(r["all_main"] > 0 for r in rows)),
               "versions_positive_p1_p2_p3": int(sum(r["p1_main"] > 0 and r["p2_main"] > 0 and r["p3_main"] > 0
                                                     for r in rows)),
               "best_raw_p1": max(rows, key=lambda r: r["p1_main"])["version"],
               "screen": "DEAD (p1 < 0.3)" if pk["p1_main"] < 0.3 else "survives screen"}
        rep.update(full_report(tr, ctxs["NQ"], len(rows), n_all, sd_ann))
        rep["es_same_version"] = es_rows[pk["version"]]
        rep["es_usd_main"] = core.dollars(res[("ES", fam, v)][1], "ES", "main")
        rep["es_versions_positive_all_main"] = int(sum(x["all_main"] > 0 for x in es_rows.values()))
        extra(fam, v, tr, ctxs["NQ"], rep, res)
        summary[fam] = rep
        with open(OUT / FOLDER[fam] / f"summary_{fam}.json", "w") as f:
            json.dump(rep, f, indent=1, default=str)
        print(fam, "PICK", pk["version"], "p1/p2/p3", pk["p1_main"], pk["p2_main"], pk["p3_main"], rep["screen"],
              "| $/yr", rep["usd_main"]["usd_per_year"], "| ES all", rep["es_same_version"]["all_main"],
              f"{time.time() - t0:.0f}s", flush=True)
    with open(OUT / "summary_all.json", "w") as f:
        json.dump({k: {x: y for x, y in r.items() if x in ("pick", "pick_row", "screen", "n_versions")}
                   for k, r in summary.items()}, f, indent=1, default=str)


def extra(fam, v, tr, ctx, rep, res):
    """Idea-specific checks: touch variants, filter removals, placebo day filters, controls."""
    g, D = ctx.g, ctx.D
    mk = "NQ"
    if fam == "i13":
        Dn, vm, L, ent, ex = v
        base = res[(mk, fam, ("D0", vm, L, ent, ex))][1]
        if Dn != "D0":
            rep["filter_removed"] = removed_report(base, tr, ctx)
        masks = {k: ctx.dmask[k] for k in ("D1", "D2", "D3", "D4", "D5", "D6", "D7")}
        rep["placebo_day_filter"] = placebo(base, ctx, masks, Dn if Dn != "D0" else
                                            max(masks, key=lambda k: core.fast_sharpe(
                                                res[(mk, fam, (k, vm, L, ent, ex))][1], g.days, 1.12)))
        if ex == "check+2R":
            rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
    elif fam == "i14":
        et, W, nf, O = v
        base = S.noise_trades(g, ctx.sig[20], 1.5, "check")
        rep["control_immediate_entry"] = core.metrics(base, g.days, mk)
        got = tr.groupby("day")["ebar"].apply(list).to_dict()
        skipped = base[[not any(b0 <= e <= b0 + W for e in got.get(dd, [])) for dd, b0 in zip(base.day, base.ebar)]]
        rep["signals_not_taken_immediate_result"] = core.metrics(skipped, g.days, mk)
        if et.startswith("K"):
            rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
    elif fam == "i15":
        R, Q, T, Sx, W = v
        base = run_version(ctx, fam, (None, None, T, Sx, W))
        rep["control_no_regime"] = core.metrics(base, g.days, mk)
        rep["filter_removed"] = removed_report(base, tr, ctx)
        masks = {f"R{a}Q{b}": ctx.regime[(a, b)] for a in (60, 70) for b in (0.5, 0.33)}
        rep["placebo_day_filter"] = placebo(base, ctx, masks, f"R{R}Q{Q}")
        rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
    elif fam == "i16fade":
        gm, X, E, T, Sx, tm = v
        base = run_version(ctx, fam, (gm, None, E, T, Sx, tm))
        rep["control_all_gap_days"] = core.metrics(base, g.days, mk)
        rep["filter_removed"] = removed_report(base, tr, ctx)
        rep["placebo_day_filter"] = placebo(base, ctx, {k: ctx.stress[k] for k in ("X1", "X2")}, X)
        rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
        rep["stale_vxn_open_share_by_year"] = stale_share(ctx)
    elif fam == "i16go":
        gm, X, R, tm = v
        base = run_version(ctx, fam, (gm, None, R, tm))
        rep["control_all_trend_gap_days"] = core.metrics(base, g.days, mk)
        rep["filter_removed"] = removed_report(base, tr, ctx)
        rep["placebo_day_filter"] = placebo(base, ctx, {k: ~ctx.stress[k] for k in ("X1", "X2")}, X)
        rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
    elif fam == "i17":
        O, Th, F, RW, AF, E = v
        if E in (4, 5):
            rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
        if F != "none":
            base = res[(mk, fam, (O, Th, "none", RW, AF, E))][1]
            rep["filter_removed"] = removed_report(base, tr, ctx)
    elif fam == "i18orb":
        T, C, RA, F, DF = v
        if T is not None:
            rep["touch_variant"] = core.metrics(run_version(ctx, fam, v, touch=True), g.days, mk)
        base = res[(mk, fam, (T, C, RA, F, "none"))][1]
        if DF != "none":
            rep["filter_removed"] = removed_report(base, tr, ctx)
        if F != "none":
            rep["trend_filter_removed"] = removed_report(res[(mk, fam, (T, C, RA, "none", DF))][1], tr, ctx)
        rep["placebo_day_filter"] = placebo(base, ctx, {"WR": ctx.orbdf["WR"], "NR4": ctx.orbdf["NR4"]},
                                            DF if DF != "none" else "WR")
    elif fam == "i18crabel":
        m, X, DF = v
        base = res[(mk, fam, (m, X, "none"))][1]
        if DF != "none":
            rep["filter_removed"] = removed_report(base, tr, ctx)
        rep["placebo_day_filter"] = placebo(base, ctx, {"NR4": ctx.crdf["NR4"], "IDNR4": ctx.crdf["IDNR4"]},
                                            DF if DF != "none" else "NR4")
    elif fam == "i19":
        A, Lm, TR = v
        rep["leg1_alone"] = core.metrics(ctx.leg1, g.days, mk)
        rep["leg1_usd_main"] = core.dollars(ctx.leg1, mk)
        both = pd.concat([ctx.leg1, tr], ignore_index=True)
        rep["leg1_plus_leg2"] = core.metrics(both, g.days, mk)
        rep["leg1_plus_leg2_usd_main"] = core.dollars(both, mk)
        ctl = S.addon_trades(g, ctx.legs, ctx.sig[20], ctx.c15, ctx.e15, A, Lm, TR, control=True)
        rep["control_no_dip_days"] = core.metrics(ctl, g.days, mk)
        rep["placebo_random_nodip_trades"] = trade_placebo(tr, ctl, ctx)


def trade_placebo(tr, ctl, ctx, ndraw=2000, seed=3):
    """Same number of trades per year drawn at random from the no-dip control trades: is the dip context better?"""
    g = ctx.g
    days = g.days
    cost = core.MARKETS[ctx.mk]["main"]
    yrs_c = np.array([dt.date.fromordinal(int(x)).year for x in ctl.day])
    yrs_t = np.array([dt.date.fromordinal(int(x)).year for x in tr.day])
    rc = core.trade_pct(ctl, cost_pts=cost)
    xi = np.searchsorted(days, core.xdays(ctl))
    real = core.fast_sharpe(tr, days, cost)
    rng = np.random.default_rng(seed)
    sims = []
    for _ in range(ndraw):
        w = np.zeros(len(ctl))
        for y in np.unique(yrs_t):
            idx = np.flatnonzero(yrs_c == y)
            c = min(int((yrs_t == y).sum()), len(idx))
            if c:
                w[rng.choice(idx, c, replace=False)] = 1.0
        sims.append(lc.sharpe(np.bincount(xi, weights=rc * w, minlength=len(days))))
    sims = np.array(sims)
    return {"real_sharpe": round(real, 3), "random_median": round(float(np.median(sims)), 3),
            "p95": round(float(np.percentile(sims, 95)), 3),
            "p": round(float((1 + (sims >= real).sum()) / (1 + ndraw)), 4), "draws": ndraw}


def stale_share(ctx):
    vf = ctx.vf
    yrs = np.array([dt.date.fromordinal(int(x)).year for x in ctx.g.days])
    return {int(y): {"vxn_stale": round(float(vf["stale"][yrs == y].mean()), 3),
                     "both_stale": round(float(vf["stale_both"][yrs == y].mean()), 3)} for y in np.unique(yrs)}


# ------------------------------------------------------------------ slot shuffle
def shuffle(nsim, seed):
    g = core.load_grid("NQ")
    vf = core.vol_feats(g.days, "NQ")
    n, K = g.c.shape
    day = np.repeat(np.arange(n), K); k = np.tile(np.arange(K), n)
    flat = [a.ravel() for a in (g.o, g.h, g.l, g.c)]
    rng = np.random.default_rng(seed)
    names = [vname(f, v) for f, _, v in all_versions()]
    f = SCR / f"shuffle_{seed}.csv"
    out = []
    t0 = time.time()
    for s in range(nsim):
        o, h, l, c = (x.reshape(n, K) for x in lc.slot_shuffle(*flat, day, k, 1, rng))
        gs = g.replaced(o, h, l, c)
        ctx = Ctx(gs, "NQ", vf)
        row = [core.fast_sharpe(run_version(ctx, fam, v), gs.days, 1.12) for fam, _, v in all_versions()]
        out.append(row)
        if s % 5 == 4 or s == nsim - 1:
            pd.DataFrame(out, columns=names).to_csv(f, index=False)
            print(seed, s + 1, f"{time.time() - t0:.0f}s", flush=True)


def luck():
    files = sorted(SCR.glob("shuffle_*.csv"))
    sims = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    summ = json.load(open(OUT / "summary_all.json"))
    g = core.load_grid("NQ")
    ctx = make_ctx(g, "NQ")
    real_all = {vname(f, v): core.fast_sharpe(run_version(ctx, f, v), g.days, 1.12) for f, _, v in all_versions()}
    cols = list(sims.columns)
    mx_all = sims.max(axis=1).to_numpy()
    out = {"n_shuffles": int(len(sims)), "n_versions": len(cols),
           "null_max_over_all_versions": {"median": round(float(np.median(mx_all)), 3),
                                          "p95": round(float(np.percentile(mx_all, 95)), 3)}}
    for fam, r in summ.items():
        pkn = r["pick"]
        real = real_all[pkn]
        famcols = [c for c in cols if c.startswith(fam + ":")]
        mx_f = sims[famcols].max(axis=1).to_numpy()
        out[fam] = {"pick": pkn, "real_all_sharpe": round(real, 3),
                    "p_single": round(float((1 + (sims[pkn] >= real).sum()) / (1 + len(sims))), 4),
                    "p_familywise_idea": round(float((1 + (mx_f >= real).sum()) / (1 + len(sims))), 4),
                    "p_familywise_all_r6t2": round(float((1 + (mx_all >= real).sum()) / (1 + len(sims))), 4),
                    "null_median_pick": round(float(sims[pkn].median()), 3)}
        sf = OUT / FOLDER[fam] / f"summary_{fam}.json"
        rep = json.load(open(sf))
        rep["slot_shuffle"] = out[fam] | {"n_shuffles": int(len(sims)), "n_versions_all": len(cols)}
        json.dump(rep, open(sf, "w"), indent=1, default=str)
    json.dump(out, open(OUT / "slot_shuffle.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def trials():
    rows = [(f, vname(f, v) + " [NQ+ES]") for f, _, v in all_versions()]
    rows += [("i15", "i15:control no regime (filter report) [NQ]"), ("i16", "i16:controls without stress split [NQ]")]
    core.log_trials(rows, "Dec2012-Dec2025; pick p1")
    print(len(rows), "rows logged; TRIALS rows now", core.n_trials())


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "real":
        real()
    elif step == "shuffle":
        shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif step == "luck":
        luck()
    elif step == "trials":
        trials()
    elif step == "time":
        g = core.load_grid("NQ")
        t0 = time.time()
        ctx = make_ctx(g, "NQ")
        print("ctx", round(time.time() - t0, 1), flush=True)
        for fam in GRIDS:
            t1 = time.time()
            nv = 0
            for f2, _, v in all_versions():
                if f2 == fam:
                    core.fast_sharpe(run_version(ctx, fam, v), g.days, 1.12)
                    nv += 1
            print(fam, nv, round(time.time() - t1, 1), flush=True)
