"""Small hand checks of momxv_sim (run: python -I momxv_test.py)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import momxv_sim as S

# 1. threshold uses bars ending at t-1 only: changing bar t's close must not change th[t]
rng = np.random.default_rng(1)
c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 600)))
_, _, M, th = S.signals(c, 10, 1.0)
c2 = c.copy(); c2[400] *= 1.2
_, _, M2, th2 = S.signals(c2, 10, 1.0)
assert th[400] == th2[400] and M[400] != M2[400]
assert np.isclose(th[400], np.std(M[200:400]))
# 2. cross definition by hand
up, dn, M, th = S.signals(c, 10, 1.0)
i = np.flatnonzero(up)[0]
assert M[i - 1] <= th[i - 1] and M[i] > th[i]
# 3. long-only opp: fills at the signal bar's close, flat after a cross down
t = pd.date_range("2020-01-01", periods=600, freq="4h", tz="UTC").asi8
b = pd.DataFrame({"c": c, "t_open": t, "t_close": t + 4 * 3600 * 10 ** 9, "sday": t // (86400 * 10 ** 9) + 719163})
pos, T = S.simulate(b, 10, 1.0, "L", "opp")
assert (T.side == 1).all()
for _, r in T.iterrows():
    assert up[r.i_in] and (dn[r.i_out] or r.i_out == len(c) - 1)
    assert r.entry == c[r.i_in]
# 4. daily MTM sums to trade gross minus cost
days, dp, dpc, _ = S.daily(b, pos, cost_pts=1.0)
assert np.isclose(dp.sum(), T.gross_pts.sum() - 1.0 * len(T))
# 5. gap > 5 days forces a close
t2 = t.copy(); t2[300:] += 7 * 86400 * 10 ** 9
b2 = b.assign(t_open=t2, t_close=t2 + 4 * 3600 * 10 ** 9)
pos2, T2 = S.simulate(b2, 10, 1.0, "L", "opp")
assert pos2[299] == 0 and not ((T2.i_in <= 299) & (T2.i_out >= 300)).any()
print("all momxv tests pass")
