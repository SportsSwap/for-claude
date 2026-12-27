"""checks 1 and 3: the 9 versions, periods, dollars, robust score."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from i11w_core import *
f = flat(D.load()); p = prep(f); days = f["days"]; R = {}
for e, t in GRID9:
    ix, s = signals(p, e); T = trades(p, ix, s, t); x = daily(T, days); R[e, t] = (T, x); q = psh(x, days); u = usd(T)
    n = {k: int(((T.day >= a) & (T.day < b)).sum()) for k, (a, b) in D.PER.items()}
    print(e, t, "n", n, {k: round(v, 2) for k, v in q.items()}, "tot$ %.0f /tr %.2f dd %.0f" % (u.sum(), u.mean(), dd(u)), "0.02%%: %.2f" % sh(daily(T, days, pct=.0002)))
for nm in ("p1", "U", "all"):
    v = np.array([[psh(R[e, t][1], days)[nm] for t in TRS] for e in ERS]); print(nm, "robust\n", robust(v).round(3))
for key in ((0.4, 3.5), (0.5, 5.0)):
    T = R[key][0]; T.to_csv(D.SCR / f"tr_{key[0]}_{key[1]}.csv", index=False); u = usd(T); print(key)
    for nm, (a, b) in D.PER.items():
        m = ((T.day >= a) & (T.day < b)).to_numpy(); mm = (days >= a) & (days < b); yr = mm.sum() / 252
        print(" ", nm, "n", m.sum(), "$/yr %.0f $/tr %.2f dd %.0f win %.2f" % (u[m].sum() / yr, u[m].mean(), dd(u[m]), (u[m] > 0).mean()))
