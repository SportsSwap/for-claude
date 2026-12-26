"""Verifier's quick luck check of the pick only: 15m close-to-close log moves swapped within the same time-of-day slot
and calendar year, daily filter rebuilt, 1,000 draws; whole-span Sharpe at real cost (single p, not family-wise)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import datetime as dt
import numpy as np
import momiv_data as D, momiv_sim as S
b = D.make_bars(D.load_nq(), 15); c0 = b["c"]; tr = D.day_trend(b)
r = np.diff(np.log(c0), prepend=np.log(c0[0])); gap = np.r_[True, (b["ut"][1:] - b["ue"][:-1]) > S.GAP_MIN]
yr = np.array([dt.date.fromordinal(int(x)).year for x in b["sday"]]); key = yr * 2000 + b["mod"]; key[gap] = -np.arange(1, gap.sum() + 1)
_, inv = np.unique(key, return_inverse=True); base = np.argsort(inv, kind="stable")
f = lambda bb, t: S.summary(bb, *S.simulate(bb, 50, 1.5, "S2", "F1", "L", t)[1:])
real = f(b, tr); out = []
for s in range(1000):
    u = np.random.default_rng(s).random(len(r)); o = np.lexsort((u, inv)); q = r.copy(); q[base] = r[o]
    bb = {**b, "c": c0[0] * np.exp(np.cumsum(q))}; out.append([(w := f(bb, D.day_trend(bb)))["sh_all"], w["sh_p1"]])
o = np.array(out)
for i, p in enumerate(("sh_all", "sh_p1")):
    print(p, "real %.2f  shuffled median %.2f  95th %.2f  single p %.3f" % (real[p], np.median(o[:, i]), np.quantile(o[:, i], .95), (1 + (o[:, i] >= real[p]).sum()) / 1001))
