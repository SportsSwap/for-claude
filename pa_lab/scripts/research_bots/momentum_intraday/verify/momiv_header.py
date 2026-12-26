"""Checks of the facts quoted in candidate_intraday.pine and the tester's pick_trades.csv, with the verifier's engine."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import datetime as dt
import numpy as np, pandas as pd
import momiv_data as D, momiv_repro as R, momiv_sim as S

m = D.load_nq(); b = D.make_bars(m, 15); tr = D.day_trend(b); c = b["c"]; n = len(c)
pos, ei, xi, sd = S.simulate(b, 50, 1.5, "S2", "F1", "L", tr)
t = pd.read_csv(R.OUT / "pick_trades.csv")
u = lambda x: (pd.to_datetime(x, utc=True).astype("int64") // 10 ** 9 // 60).to_numpy() if str(pd.to_datetime(x, utc=True).dtype).find("ns") < 0 and "[s" in str(pd.to_datetime(x, utc=True).dtype) else (pd.DatetimeIndex(pd.to_datetime(x, utc=True)).as_unit("ns").asi8 // (60 * 10 ** 9))
print("trades", len(t), len(ei), "same entry times", np.mean(u(t.entry_utc) == b["ue"][ei]), "same exit times", np.mean(u(t.exit_utc) == b["ue"][xi]),
      "max price diff", np.abs(t.entry - c[ei]).max().round(4), np.abs(t.exit - c[xi]).max().round(4))
hh = (b["ue"][xi] - b["ue"][ei]) / 60; print("hold h quartiles", np.quantile(hh, [.25, .5, .75]).round(1))
syd = pd.to_datetime(np.r_[b["ue"][ei], b["ue"][xi]] * 60, unit="s", utc=True).tz_convert("Australia/Sydney").hour
print("orders 00-07 Sydney", np.mean(syd < 7).round(3), "22-09", np.mean((syd >= 22) | (syd < 9)).round(3))
fmt = lambda s: " / ".join(f"{s['sh_' + p]:.2f}" for p in ("p1", "p2", "p3", "all")) + f"  n {s['n_all']} ${s['usd_all'] / 13.08:,.0f} a year"
for a in (("S1", "F1", "L"), ("S2", "F0", "L"), ("S2", "F1", "LS")):
    q = S.simulate(b, 50, 1.5, *a, tr); print(a, fmt(S.summary(b, *q[1:])))
    if a[2] == "LS": print("  sells $", round(float(((c[q[1]] - c[q[2]] - 1.12) * 2)[q[3] < 0].sum())))
# no new entries on bars that end after 15:00 up to 17:00 New York
sig, _, _ = S.crosses(c, 50, 1.5); en, fl = S.windows(b, "S2"); e_ = b["mod"] + 15
print("cut-off", fmt(S.summary(b, *S._run(sig, en & ~((e_ > 900) & (e_ <= 1020)), fl, tr > 0, np.zeros(n, bool))[1:])))
# 1.5 x ATR(14) stop: touch, or open if gapped through; a new cross is needed to get back in
pc = np.r_[c[0], c[:-1]]; T = np.maximum(b["h"], pc) - np.minimum(b["l"], pc); atr = np.full(n, np.nan); atr[13] = T[:14].mean()
for i in range(14, n): atr[i] = (atr[i - 1] * 13 + T[i]) / 14
E, X, F = [], [], c.copy(); px = []; p = 0; lev = 0.0
for i in range(n):
    if p and b["l"][i] <= lev:
        E.append(cur); X.append(i); px.append(min(lev, b["o"][i])); p = 0
    if p and (sig[i] < 0 or fl[i]): E.append(cur); X.append(i); px.append(c[i]); p = 0
    if not p and sig[i] > 0 and tr[i] > 0 and not fl[i]: p = 1; cur = i; lev = c[i] - 1.5 * atr[i]
E, X, px = np.array(E), np.array(X), np.array(px)
days, dp, dpc, _ = S.book(b, E, X, np.ones(len(E), np.int8)); ch = np.r_[0, np.cumsum(np.diff(b["sday"]) != 0)]
np.add.at(dp, ch[X], px - c[X]); np.add.at(dpc, ch[X], (px - c[X]) / pc[X] * 100)
eq = np.cumsum(dp * 2)
print("ATR stop", {q: round(S.sharpe(dpc[(days >= a) & (days < z)]), 2) for q, (a, z) in S.PER.items()}, "n", len(E), f"${eq[-1] / 13.08:,.0f} a year, drop {np.max(np.maximum.accumulate(eq) - eq):,.0f}, win {np.mean((px - c[E] - 1.12) > 0):.2f}")
# half days: when does the lab's data stop?
b1 = D.make_bars(m, 1); w = (b1["mod"] >= 570) & (b1["mod"] < 960)
last = pd.Series(b1["mod"][w] + 1).groupby(b1["cal"][w]).max(); early = last[last < 955]
print("days whose last minute before 16:00 is early:", len(early), {k: int(v) for k, v in early.value_counts().head(8).items()})
print([(dt.date.fromordinal(int(k)).isoformat(), int(v)) for k, v in early.items()][-12:])
