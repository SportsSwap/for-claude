"""mom4a extra random-walk check: 60 plain daily and 60 plain 4h zero-drift lognormal walks (13 years), every
rule at scales 0.5 / 1 / 2, long/short, B = 5, no cost. Mean daily Sharpe over paths must be about 0."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, mom4a_core as K
res={}
for tfm in (1,6):
    for seed in range(60):
        rng=np.random.default_rng(1000+seed)
        n=3300*tfm; sig=0.013/math.sqrt(tfm)
        lr=rng.standard_normal(n)*sig - sig*sig/2      # zero arithmetic drift
        c=2700*np.exp(np.cumsum(lr))
        o=np.r_[c[0],c[:-1]]
        for s in (0.5,1.0,2.0):
            E=K.exposure_all(pd.DataFrame({'Close':c}),s,252.0*tfm,tfm)
            for r in K.RULES:
                q=K.contracts(E[r].to_numpy(),5)
                R=K.simulate(o,c,q,np.zeros(n,bool))
                p=R['pnl'][1:]/c[:-1]
                p=p.reshape(-1,tfm).sum(1) if len(p)%tfm==0 else p[:len(p)//tfm*tfm].reshape(-1,tfm).sum(1)
                res.setdefault((tfm,r),[]).append(p.mean()/p.std()*math.sqrt(252) if p.std()>0 else 0)
for k,v in res.items():
    v=np.array(v); print(k, round(v.mean(),3), '+-', round(v.std(ddof=1)/math.sqrt(len(v)/3),3))
import json
json.dump({f"{'1D' if k[0] == 1 else '4h'}_{k[1]}": {"mean_sharpe": float(np.mean(v)), "se": float(np.std(v, ddof=1) / math.sqrt(len(v) / 3)), "n_runs": len(v)} for k, v in res.items()},
          open(Path(__file__).resolve().parents[3] / "results/research_bots/momentum4/mom4a_random_walk_plain.json", "w"), indent=1)
