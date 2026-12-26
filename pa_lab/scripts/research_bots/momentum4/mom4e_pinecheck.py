"""Pine replicas on the real daily bars for the three script defaults: same contracts as the lab? And how much does a
shorter chart history (MNQ1! starts 6 May 2019; NQ1! from about 1999) change the contracts? Report only."""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mom4_core as K
import mom4e_pine as P
import mom4e_run as E

bars, ndx, mks = E.load()
W = mks["1D"]["W"]; nw = mks["1D"]["n_warm"]; day = W["day"].to_numpy()
D = {"M03": lambda w: P.m03_exposure(w, 0.5, 1),
     "M02": lambda w: P.m02_m06_exposure("M02", w["Close"].to_numpy(), (80, 160, 320), 1),
     "M06": lambda w: P.m02_m06_exposure("M06", w["Close"].to_numpy(), (32, 64, 128, 256, 512), 1)}
lab = {"M03": E.expo_ls("M03", W, 0.5, 1),
       "M02": E.R.forecast_to_exposure(W, E.R.breakout_forecast(W, (80, 160, 320)), E.R.ewvol(W)).to_numpy(),
       "M06": E.expo_ls("M06", W, 2.0, 1)}
out = {}
for r, f in D.items():
    q = K.to_contracts(lab[r][nw:], 1, True)
    qp = K.to_contracts(f(W)[nw:], 1, True)
    o = {"same_contracts_as_lab": float((q == qp).mean())}
    for nm, d0 in (("from_1999_like_NQ1!", dt.date(1999, 7, 1)), ("from_2019_like_MNQ1!", dt.date(2019, 5, 6))):
        i0 = int(np.searchsorted(day, d0.toordinal()))
        e = f(W.iloc[i0:].reset_index(drop=True))
        q2 = K.to_contracts(e, 1, True); q1 = K.to_contracts(lab[r][i0:], 1, True)
        dd = day[i0:]
        nz = dd[np.flatnonzero(e != 0)[0]]
        m = dd >= dt.date(2021, 10, 1).toordinal()
        m0 = dd >= max(dt.date(2012, 12, 3).toordinal(), d0.toordinal())
        o[nm] = {"first_exposure": str(dt.date.fromordinal(int(nz))), "same_all_nq_days": float((q1 == q2)[m0].mean()),
                 "same_from_Oct_2021": float((q1 == q2)[m].mean()), "same_from_2024": float((q1 == q2)[dd >= 738886].mean())}
    out[r] = o
json.dump(out, open(E.WORK / "pinecheck.json", "w"), indent=1)
print(json.dumps(out, indent=1))
