"""Checks 3-5: buy-and-hold / random entries, robustness (years, top trades, neighbours, anchors), random walk."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import momxv_data as D, momxv_sim as S

COST, USD = 1.12, 2.0
out = {}
m = D.load_nq()
B = {}
def bars(tf, a=18):
    if (tf, a) not in B:
        B[(tf, a)] = D.make_bars(m, tf, a)
    return B[(tf, a)]

def run(tf=240, k=50, z=0.5, a=18, d="L", e="opp", b=None):
    b = bars(tf, a) if b is None else b
    pos, T = S.simulate(b, k, z, d, e)
    days, dp, dpc, inm = S.daily(b, pos, COST)
    yrs = (days[-1] - days[0] + 1) / 365.25
    r = {"sh": {kk: round(v, 3) for kk, v in S.per_period(days, dpc).items()},
         "n": {n: int(S.trade_period(T, n).sum()) for n in ("p1", "p2", "p3")},
         "usd_year": round(float(dp.sum() * USD / yrs), 0), "days_in_mkt": round(float(inm.mean()), 3)}
    return r, (b, pos, T, days, dp, dpc, inm)

pick, (b, pos, T, days, dp, dpc, inm) = run()
out["pick"] = pick
# ---------------- 3. buy and hold, exposure, random entries
c = b.c.to_numpy(); tcl = b.t_close.to_numpy(np.int64); top = b.t_open.to_numpy(np.int64)
gap_after = np.r_[(top[1:] - tcl[:-1]) > S.GAP_NS, False]
bh_pos = np.ones(len(b), np.int8); bh_pos[gap_after] = 0; bh_pos[-1] = 0
bd, bdp, bdpc, _ = S.daily(b, bh_pos, 0.0)
out["buy_hold_sharpe"] = {k: round(v, 3) for k, v in S.per_period(bd, bdpc).items()}
held = np.r_[0, pos[:-1]] != 0
out["time_in_market"] = {"share_days_any_position": round(float(inm.mean()), 3),
                         "share_bars_held": round(float(held.mean()), 3)}
cmp = {}
for nm, (s, e) in S.PORD.items():
    msk = (days >= s) & (days < e)
    cmp[nm] = {"pick_mean_pct_per_day_in_mkt": round(float(dpc[msk & inm].mean()), 4),
               "bh_mean_pct_per_day_all": round(float(bdpc[msk].mean()), 4),
               "bh_mean_pct_on_pick_days": round(float(bdpc[msk & inm].mean()), 4),
               "bh_mean_pct_on_flat_days": round(float(bdpc[msk & ~inm].mean()), 4),
               "pick_total_pct": round(float(dpc[msk].sum()), 1), "bh_total_pct": round(float(bdpc[msk].sum()), 1),
               "days_in_mkt": round(float(inm[msk].mean()), 3)}
out["per_day_compare"] = cmp

rng = np.random.default_rng(12345)
sday = b.sday.to_numpy()
rand = {}
for nm in ("p1", "p2", "p3"):
    s, e = S.PORD[nm]
    bi = np.flatnonzero((sday >= s) & (sday < e)); a0, a1 = bi[0], bi[-1]
    tp = T[S.trade_period(T, nm)]
    holds = (tp.i_out - tp.i_in).to_numpy()
    n, N = len(holds), a1 - a0
    free = N - holds.sum() - n - 1
    pick_sh = S.per_period(days, dpc)[nm]
    dmask = (days >= s) & (days < e)
    shs = []
    for _ in range(1000):
        h = rng.permutation(holds)
        cuts = np.sort(rng.integers(0, free + 1, n)); gaps = np.diff(np.r_[0, cuts]) + 1
        p = np.zeros(len(b), np.int8)
        st = a0 + np.cumsum(gaps + np.r_[0, h[:-1]])
        for s0, hh in zip(st, h):
            p[s0:s0 + hh] = 1
        p[gap_after] = 0
        _, _, rp, _ = S.daily(b, p, COST)
        shs.append(S.sharpe(rp[dmask]))
    shs = np.array(shs)
    rand[nm] = {"pick": round(pick_sh, 3), "random_median": round(float(np.median(shs)), 3),
                "random_p95": round(float(np.percentile(shs, 95)), 3),
                "share_random_beats_pick": round(float((shs >= pick_sh).mean()), 3),
                "trades": int(n), "bars_held_share": round(float(holds.sum() / N), 3)}
out["random_entry_1000"] = rand

# ---------------- 4. robustness
yr = pd.Series(dp * USD).groupby([pd.Timestamp.fromordinal(int(x)).year for x in days]).sum().round(0)
out["usd_per_year_mtm"] = {int(k): float(v) for k, v in yr.items()}
net = ((T.gross_pts - COST) * USD).to_numpy(); srt = np.sort(net)
out["trades_usd"] = {"total": round(float(net.sum()), 0), "per_trade": round(float(net.mean()), 1),
                     "without_best_1pct": round(float(srt[:-math.ceil(0.01 * len(net))].sum()), 0),
                     "without_best_5pct": round(float(srt[:-math.ceil(0.05 * len(net))].sum()), 0),
                     "best_trade": round(float(srt[-1]), 0), "worst_trade": round(float(srt[0]), 0)}
nb = {}
for k in (30, 40, 50, 60, 70):
    nb[f"4h k{k} z0.5"] = run(240, k, 0.5)[0]
for z in (0.25, 0.75):
    nb[f"4h k50 z{z}"] = run(240, 50, z)[0]
for tf in (120, 180, 360):
    nb[f"{tf // 60}h k50 z0.5"] = run(tf, 50, 0.5)[0]
for a in (17, 19, 20):
    nb[f"4h anchor {a}:00 k50 z0.5"] = run(240, 50, 0.5, a)[0]
out["neighbours"] = nb

# ---------------- 5. random walks on the real bar clock
lr = np.diff(np.log(c)); lr = np.r_[0.0, lr]; lr[np.r_[False, gap_after[:-1]]] = 0.0
sig = lr[1:].std()
def rw_run(rets):
    bb = b.copy(); bb["c"] = c[0] * np.exp(np.cumsum(rets))
    pp, TT = S.simulate(bb, 50, 0.5, "L", "opp")
    dd, dpp, dpcc, _ = S.daily(bb, pp, COST)
    dd0, _, dpc0, _ = S.daily(bb, pp, 0.0)
    return S.sharpe(dpcc), S.sharpe(dpc0), len(TT)
rw = {}
for name, gen in (("iid_normal_same_sigma_no_drift", lambda g: g.normal(0, sig, len(lr))),
                  ("real_bar_sizes_random_signs", lambda g: np.abs(lr) * g.choice([-1, 1], len(lr))),
                  ("iid_normal_with_NQ_drift", lambda g: g.normal(lr.mean(), sig, len(lr)))):
    g = np.random.default_rng(7)
    res = np.array([rw_run(gen(g)) for _ in range(200)])
    rw[name] = {"mean_sharpe_real_cost": round(float(res[:, 0].mean()), 3),
                "mean_sharpe_no_cost": round(float(res[:, 1].mean()), 3),
                "share_positive_after_cost": round(float((res[:, 0] > 0).mean()), 3),
                "p95_after_cost": round(float(np.percentile(res[:, 0], 95)), 3),
                "share_ge_pick_all_span": round(float((res[:, 0] >= pick["sh"]["all"]).mean()), 3),
                "mean_trades": round(float(res[:, 2].mean()), 0)}
# buy and hold on the drift walk for reference
out["random_walk_200"] = rw
print(json.dumps(out, indent=1))
json.dump(out, open(D.SCR / "checks.json", "w"), indent=1)
