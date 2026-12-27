"""compare my trades with the tester's (their code imported read-only, after mine was written and run)."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from i11w_core import *
import datetime as dt, i11b_core as K, i11b_rules as RR
e, half = K.load(); T0 = K.Data(e, half); g = D.load(); f = flat(g); p = prep(f)
fo = lambda x: str(dt.date.fromordinal(int(x)))
a, b = set(g["days"]), set(T0.days); print("days only mine", [fo(x) for x in sorted(a-b)], "only theirs", [fo(x) for x in sorted(b-a)])
for er, tr in ((0.4, 3.5), (0.5, 5.0)):
    t = RR.i24(T0, er, tr); m = trades(p, *signals(p, er), tr)
    if tr == 5.0: t.to_csv(D.SCR / "their_pick.csv", index=False)
    j = m.merge(t, on="day", how="outer", suffixes=("", "_t")); bad = j[(j.side != j.side_t) | ((j.entry - j.entry_t).abs() > 1e-6) | ((j.exit - j.exit_t).abs() > .01)]
    print(er, tr, len(m), len(t), "differ", len(bad)); bad = bad.assign(d=bad.day.map(fo)); print(bad[["d","side","side_t","ek","ebar","entry","entry_t","exit","exit_t","xk","xbar"]].to_string())
