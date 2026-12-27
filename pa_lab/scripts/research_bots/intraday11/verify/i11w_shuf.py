"""check 4: my own slot shuffle (same minute of day, same calendar year, first minute of a day keeps its gap). usage: N SEED"""
import sys, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from i11w_core import *
import datetime as dt
N, seed = int(sys.argv[1]), int(sys.argv[2]); g = D.load(); f = flat(g); days = f["days"]
yr = np.array([dt.date.fromordinal(int(x)).year for x in days])[f["r"]]; lc = np.log(f["c"]); lo = np.log(f["o"])
gap = np.r_[0, lo[1:] - lc[:-1]]; first = np.r_[True, f["r"][1:] != f["r"][:-1]]
b, up, dn = lc - lo, np.log(f["h"]) - lo, np.log(f["l"]) - lo
order = np.lexsort((f["k"], yr)); key = yr[order] * 1000 + f["k"][order]; st = np.r_[0, np.flatnonzero(np.diff(key)) + 1]; sz = np.diff(np.r_[st, len(key)]); st0, sz0 = np.repeat(st, sz), np.repeat(sz, sz)
rows = []; t0 = time.time()
for q in range(N):
    rng = np.random.default_rng([777, seed, q]); src = np.empty(len(lo), np.int64); src[order] = order[st0 + (rng.random(len(lo)) * sz0).astype(np.int64)]
    gg = np.where(first, gap, gap[src]); c = lo[0] + np.cumsum(gg + b[src]); o = c - b[src]
    s = dict(days=days, L=f["L"], r=f["r"], k=f["k"], o=np.exp(o), h=np.exp(o + up[src]), l=np.exp(o + dn[src]), c=np.exp(c)); p = prep(s); row = {}
    for e in ERS:
        ix, sd = signals(p, e)
        for t in TRS:
            x = psh(daily(trades(p, ix, sd, t), days), days); row.update({f"{n}|{e}|{t}": x[n] for n in ("all", "U", "seen")})
    rows.append(row)
    if q == 2: print("sec per draw", (time.time() - t0) / 3, flush=True)
pd.DataFrame(rows).to_csv(D.SCR / f"shuf_{seed}.csv", index=False)
