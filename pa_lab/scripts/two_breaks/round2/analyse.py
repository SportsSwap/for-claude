from pathlib import Path
import sys, math, json, numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tb2, two_breaks as tb
from scipy.stats import skew, kurtosis
from lab import guard
pd.set_option("display.width", 250)
df = pd.read_csv(tb2.OUT / "versions_real.csv.gz")
print("versions:", len(df))
for (mk, tf), d in df.groupby(["market", "tf"]):
    print(mk, tf, "share + in p2&p3", round(((d.p2_usd > 0) & (d.p3_usd > 0)).mean(), 3),
          "share holds (sh>=0.5 both)", round(((d.p2_sh >= 0.5) & (d.p3_sh >= 0.5)).mean(), 3))
pk = tb2.robust_pick(df)
with guard.unlock("final_test"):
    mm = tb2.cached_market_minutes()
N_TRIALS = 207360 + 6912
rows = []
for _, r in pk.iterrows():
    ch = tb.Chart(mm[r.market], r.market, r.tf)
    prm = {k: r[k] for k in tb2.NAMES}
    prm["N"] = int(prm["N"]); prm["wait"] = int(prm["wait"]); prm["R"] = float(prm["R"]); prm["buf"] = float(prm["buf"])
    tr = tb2.run_one(ch, prm, r.market)
    cost, usd = tb2.COST_PTS[r.market], tb2.USD_PT[r.market]
    pts = tr[:, 0] * (tr[:, 2] - tr[:, 1]) - cost; dol = pts * usd; rn = pts / tr[:, 4]
    di = ch.di[tr[:, 3].astype(np.int64)]
    daily = np.bincount(di, weights=dol, minlength=len(ch.udays))
    oos = ch.dper >= 1
    x = daily[oos]; sh = x.mean() / x.std(ddof=1) * math.sqrt(252)
    # spread of annual Sharpe across all versions on this chart (p2+p3 approximated by the mean of p2 and p3)
    d = df[(df.market == r.market) & (df.tf == r.tf)]
    sd_trials = ((d.p2_sh + d.p3_sh) / 2).std()
    dsr, sr0 = tb2.deflated_sharpe(sh, len(x), N_TRIALS, sd_trials, skew(x), kurtosis(x, fisher=False))
    sel = ch.dper[di] >= 1
    r_oos = np.sort(rn[sel])
    k = max(1, int(len(r_oos) * 0.01))
    yrs = pd.Series(dol, index=[pd.Timestamp.fromordinal(int(ch.udays[i])).year for i in di]).groupby(level=0).sum().round(0)
    rows.append({"market": r.market, "tf": r.tf, "settings": f"N{prm['N']} {prm['zone']} tap:{prm['tap']} cancel:{prm['cancel']} stop:{prm['stop']}+{prm['buf']}ATR R{prm['R']} wait{prm['wait']} {prm['bias']} {prm['hours']} be:{prm['be']}",
                 "p1_sh": r.p1_sh, "p2_sh": r.p2_sh, "p3_sh": r.p3_sh, "oos_trades": int(sel.sum()), "oos_sh": round(sh, 3),
                 "oos_usd": round(x.sum()), "holds": bool(r.p2_sh >= 0.5 and r.p3_sh >= 0.5 and r.p2_usd > 0 and r.p3_usd > 0 and sel.sum() >= 60),
                 "deflated_sharpe_prob": round(dsr, 3), "sharpe_needed": round(sr0, 2),
                 "oos_avgR_no_top1pct": round(float(r_oos[:-k].mean()), 3) if len(r_oos) > k else None,
                 "buys_usd": round(dol[(tr[:, 0] > 0) & sel].sum()), "sells_usd": round(dol[(tr[:, 0] < 0) & sel].sum()),
                 "years_usd": yrs.to_dict()})
out = pd.DataFrame(rows)
out.to_csv(tb2.OUT / "picks_judged.csv", index=False)
print(out.drop(columns=["years_usd"]).to_string(index=False))
for _, r in out.iterrows():
    print(r.market, r.tf, r.years_usd)
