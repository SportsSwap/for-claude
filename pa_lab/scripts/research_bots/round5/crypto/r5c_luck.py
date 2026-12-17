"""R5-C luck tests (DECLARATION.md): day-shift placebo (family-wise per idea), stationary block bootstrap, t-tests with
Bonferroni, trade/day-order Monte Carlo, deflated Sharpe over ALL TRIALS.csv rows, random-walk run, filter checks.

    .venv/bin/python -I scripts/research_bots/round5/crypto/r5c_luck.py all
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r5c_lib as L  # noqa: E402
import r5c_run as R  # noqa: E402

lc = R.lc
OUT = R.OUT
TRIALS = R.LAB / "results" / "research_bots" / "TRIALS.csv"
N_SHIFT = 1000


def weights_all(ctx):
    rows, rets, weights = [], {}, {}
    R.idea4(ctx, rows, rets, weights)
    R.idea5(ctx, rows, rets, weights)
    R.idea6(ctx, rows, rets, weights)
    for v in [k for k in list(weights) if k.startswith("BTC+ETH ")]:
        w = weights[v]
        for coin, j in (("BTC", ctx.i_btc), ("ETH", ctx.i_eth)):
            x = np.zeros_like(w); x[:, j] = 2 * w[:, j]
            weights[f"{coin} {v[8:]}"] = x
    return pd.DataFrame(rows), weights


FAMILIES = {"idea4": ["4port", "4BTC", "4ETH"], "idea5": ["5btc", "5alt"], "idea6": ["6both", "6BTC", "6ETH"]}


def placebo(ctx, df, weights, seed=11):
    m = np.asarray(ctx.days >= R.START)
    Rw = np.nan_to_num(ctx.R[m])
    rng = np.random.default_rng(seed)
    n = int(m.sum())
    ks = rng.integers(60, n - 60, N_SHIFT)
    out = {}
    for idea, fams in FAMILIES.items():
        vs = list(df[df.family.isin(fams)].version)
        real, sims = [], np.zeros((N_SHIFT, len(vs)))
        for j, v in enumerate(vs):
            w = weights[v][m]
            cols = np.flatnonzero(np.abs(w).sum(0) > 0)
            w, r = w[:, cols], Rw[:, cols]
            real.append(L.sharpe(L.shifted_returns(w, r, 0, R.COST)))
            for i, k in enumerate(ks):
                sims[i, j] = L.sharpe(L.shifted_returns(w, r, int(k), R.COST))
        single, fam = lc.familywise_p(real, sims)
        out[idea] = {v: {"approx_real_sharpe_full": real[j], "placebo_median": float(np.median(sims[:, j])),
                         "placebo_p95": float(np.percentile(sims[:, j], 95)), "p_single": float(single[j]),
                         "p_familywise": float(fam[j]), "n_versions_in_family": len(vs)} for j, v in enumerate(vs)}
        print(idea, "placebo done", flush=True)
    return out


def bootstrap(r, other, days, n=5000, block=20, seed=3):
    te = np.asarray(days > L.TRAIN_END)
    a, b = r[te], other[te]
    s = L.block_bootstrap_sharpe(a, n, block, seed)
    dlt = L.block_bootstrap_sharpe(a, n, block, seed, other=b)
    return {"test_sharpe_95": [float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))],
            "p_test_sharpe_le_0": float((s <= 0).mean()),
            "diff_vs_btc_hold_95": [float(np.percentile(dlt, 2.5)), float(np.percentile(dlt, 97.5))],
            "p_not_better_than_btc_hold": float((dlt <= 0).mean())}


def deflated(sr_ann, n_days, n_trials, sd_ann):
    sr = sr_ann / math.sqrt(365); sd = sd_ann / math.sqrt(365)
    e = 0.5772156649
    sr0 = sd * ((1 - e) * norm.ppf(1 - 1 / n_trials) + e * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1)
    return float(norm.cdf(z)), float(sr0 * math.sqrt(365))


def append_trials(df):
    import csv, io, datetime as dt
    if "R5-C," in TRIALS.read_text():
        print("TRIALS.csv already has R5-C rows; not appending again")
        return
    buf = io.StringIO(); w = csv.writer(buf)
    win = "Binance spot daily 2017-08..2025-12-31 (stats from 2018-09; train<=2022, test 2023-2025); 0.1%/side, 2x, perp 0.05%+funding"
    for v in df[df.family != "base"].version:
        idea = {4: "r5_4_donchian_ensemble", 5: "r5_5_btc_sma_filter", 6: "r5_6_turtles_btc_eth"}[int(df[df.version == v].idea.iloc[0])]
        w.writerow(["R5-C", idea, v, win, dt.date.today().isoformat()])
    w.writerow(["R5-C", "r5_luck", f"day-shift placebo {N_SHIFT} shifts x all versions per idea; block bootstrap 5000; random walk 40 paths", "2018-09..2025-12 shifted", dt.date.today().isoformat()])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def n_trials():
    import csv
    with open(TRIALS) as f:
        return sum(1 for _ in csv.reader(f)) - 1


def random_walk():
    """40 random-walk coins x 3000 days through each simulator, no costs: pooled t of daily returns."""
    sys.path.insert(0, str(R.LAB / "tests"))
    from test_r5_c_rw import rw_ohlc
    T, K = 3000, 40
    paths = [rw_ohlc(T, 1000 + s) for s in range(K)]
    out = {}
    C = np.column_stack([p[3] for p in paths])
    for sn in R.SET_ORDER:
        W = np.zeros_like(C); G = np.zeros(C.shape, bool)
        for j in range(K):
            W[:, j], G[:, j] = L.combo_weights(C[:, j], R.SETS[sn])
        res = L.portfolio(C, W, np.ones_like(C, bool), np.zeros(T, bool), K, 0.0, 0.2, G)
        r = res["ret"][400:]
        out[f"ensemble {sn}"] = {"t": float(r.mean() / r.std(ddof=1) * math.sqrt(len(r))), "sharpe": L.sharpe(r)}
    for nm, f in (("sma50", lambda o, h, l, c: L.sma_stop_sim(o, h, l, c, 50, None)[0]),
                  ("turtle S1", lambda o, h, l, c: L.turtle_sim(o, h, l, c, 20, 10, 2.0, 4, True, 0.0, 1.0)["ret"]),
                  ("turtle S2", lambda o, h, l, c: L.turtle_sim(o, h, l, c, 55, 20, 2.0, 4, False, 0.0, 1.0)["ret"])):
        r = np.concatenate([f(*p)[200:] for p in paths])
        out[nm] = {"t": float(r.mean() / r.std(ddof=1) * math.sqrt(len(r))), "sharpe": L.sharpe(r)}
    return out


def filter_checks(ctx, df, weights):
    """CLAUDE.md item 6: what the filters remove."""
    out = {}
    tr = json.loads((OUT / "trades.json").read_text())
    # Turtle S1 skip rule: trades taken without the rule that the rule removes
    for st in ("2.0", "noneN".replace("N", "")):
        key = "stop2.0N" if st == "2.0" else "stopnoneN"
        on = tr[f"BTC+ETH S1 {key} units4 skipon"]; off = tr[f"BTC+ETH S1 {key} units4 skipoff"]
        s_on = {(t["eday"], round(t["entry"], 6)) for t in on}
        removed = [t["ret"] for t in off if (t["eday"], round(t["entry"], 6)) not in s_on]
        kept = [t["ret"] for t in off if (t["eday"], round(t["entry"], 6)) in s_on]
        out[f"S1 skip rule ({key})"] = {"removed_trades": len(removed), "removed_avg_pct": float(np.mean(removed) * 100),
                                         "kept_trades": len(kept), "kept_avg_pct": float(np.mean(kept) * 100)}
    # alt own-SMA filter: exposure removed by "both" vs "btc"
    m = np.asarray(ctx.days >= R.START)
    Rn = np.nan_to_num(ctx.R)
    for Ln in (50, 100):
        wb, wo = weights[f"ALT20 SMA{Ln} btc"], weights[f"ALT20 SMA{Ln} both"]
        rem = np.clip(wb - wo, 0, None)
        g_rem = (rem[:-1] * Rn[1:]).sum(1)[m[1:]]; e_rem = rem[:-1].sum(1)[m[1:]]
        g_kept = (wo[:-1] * Rn[1:]).sum(1)[m[1:]]; e_kept = wo[:-1].sum(1)[m[1:]]
        out[f"alt own-SMA{Ln} filter"] = {"removed_return_per_exposure_day_pct": float(g_rem.sum() / e_rem.sum() * 100),
                                          "kept_return_per_exposure_day_pct": float(g_kept.sum() / e_kept.sum() * 100)}
    # SMA stop: trades of the stop version that ended at the stop
    for Ln, sp in ((50, 20), (100, 20)):
        t_s = tr[f"BTC SMA{Ln} stop{sp}"]
        stopped = [t["ret"] for t in t_s if abs(t["exit"] - t["entry"] * (1 - sp / 100)) < 1e-6 * t["entry"]
                   or t["exit"] < t["entry"] * (1 - sp / 100)]
        out[f"BTC SMA{Ln} stop{sp}"] = {"stopped_trades": len(stopped), "avg_stopped_pct": float(np.mean(stopped) * 100) if stopped else None}
    return out


def cmd_all():
    ctx = R.Ctx()
    df, weights = weights_all(ctx)
    picks = json.loads((OUT / "picks.json").read_text())
    rz = np.load(OUT / "returns.npz")
    ret = lambda v, k="main": rz[f"{v}||{k}"]
    days = ctx.days
    out = {"placebo": placebo(ctx, df, weights)}
    append_trials(pd.read_csv(OUT / "grid.csv"))
    ntot = n_trials()
    judged = []
    for fam, p in picks.items():
        mains = p["main"] if isinstance(p["main"], list) else [p["main"]]
        judged += [(fam, "main", v) for v in mains] + [(fam, "pick", p["pick"])]
    for fam, coin in (("6BTC", "BTC"), ("6ETH", "ETH")):
        for v in picks["6both"]["main"] + [picks["6both"]["pick"]]:
            judged.append((fam, "same as 6both", coin + v[7:]))
    tr = json.loads((OUT / "trades.json").read_text())
    m = np.asarray(days >= R.START)
    btc = ret("buy-and-hold BTC")
    res = {}
    for fam, kind, v in judged:
        if v in res:
            continue
        d = df[df.version == v].iloc[0]
        famv = df[df.family == fam]
        r = ret(v)
        k_idea = len(df[df.family.isin(next(f for f in FAMILIES.values() if fam in f))])
        if v in tr:
            x = np.array([t["ret"] for t in tr[v] if days[int(t["xday"])] >= R.START])
            tt = lc.ttest_R(x, k_idea); mc = lc.trade_order_mc(x * 100, 10000, seed=1); unit = "trade %"
        else:
            x = r[m]; tt = lc.ttest_R(x, k_idea); mc = lc.trade_order_mc(x * 100, 10000, seed=1); unit = "day %"
        dsr, sr0 = deflated(L.sharpe(r[m]), int(m.sum()), ntot, max(float(famv.sh_full.std(ddof=1)), 0.1))
        idea = next(k for k, f in FAMILIES.items() if fam in f)
        res[v] = {"family": fam, "kind": kind, "ttest": tt, "ttest_unit": unit, "mc_drawdown": mc,
                  "bootstrap": bootstrap(r[m], btc[m], days[m]), "deflated_sharpe_prob": dsr,
                  "deflated_sr0_ann": sr0, "n_trials_counted": ntot, "placebo": out["placebo"][idea].get(v)}
    out["judged"] = res
    out["random_walk"] = random_walk()
    out["filters"] = filter_checks(ctx, df, weights)
    (OUT / "luck.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: {kk: (vv["placebo"], vv["deflated_sharpe_prob"], vv["bootstrap"]) for kk, vv in out["judged"].items()}
                      for k in ["x"]}, indent=1, default=float)[:6000])
    print(json.dumps(out["random_walk"], indent=1)); print(json.dumps(out["filters"], indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "all":
    cmd_all()
