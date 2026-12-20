"""R6-T1a random-walk check with one mean per independent series (results in SYNTHETIC.md)."""
import sys; sys.path.insert(0, "/home/user/for-claude/pa_lab/scripts/research_bots/round6/t1a")
import numpy as np, r6t1a_core as rc, r6t1a_ideas as ri, r6t1a_synth as sy
from scipy import stats
per = {i: [] for i in ri.IDEAS}
for s in range(30):
    d, P = rc.random_walk_path(2500, seed=2000 + s); rng = np.random.default_rng(3000 + s)
    vix = sy.fake_vol(d.date, rng, 18.0); v3 = vix.copy(); v3["close"] = vix.close.rolling(10, min_periods=1).mean() * 1.1
    F = ri.features(d, vix=vix, vix3m=v3, iv=vix.close.to_numpy())
    for idea in ri.IDEAS:
        rs = [ (lambda tr: (tr.pts / tr.atr).to_numpy())(ri.run_version(F, p, path=P)[0]) for p in ri.versions(idea)[::4]]
        r = np.concatenate(rs); per[idea].append(r.mean())
for i, v in per.items():
    v = np.array(v); t, p = stats.ttest_1samp(v, 0)
    print(i, "series", len(v), "mean of series means", round(v.mean(), 4), "t", round(t, 2), "p", round(p, 3))
