"""check 4: single / 9 / 82-version family p. Testers' draws are independent between files (different seeds and grids), so the
82-version maximum is formed as a product of the three groups' distributions (independent groups), and bounded by the sum of p."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from i11w_core import *
S = Path("/tmp/claude-0/s/721108676186/scratchpad"); W = pd.read_csv(D.SCR / "shuf_1.csv")
f = flat(D.load()); p = prep(f); days = f["days"]
real = {v: psh(daily(trades(p, *signals(p, v[0]), v[1]), days), days) for v in GRID9}
P = lambda s, v: (1 + (np.asarray(s) >= v).sum()) / (1 + len(s))
z = np.load(S / "i11a/shuffles_i11a.npz", allow_pickle=True); X = z["X"]; per = list(z["periods"])
A = {n: X[:, :, 0, per.index(n)].max(1) for n in ("all", "U", "seen")}
b = pd.read_csv(S / "i11b/shuf_1.csv").drop(columns="draw"); c = pd.read_csv(S / "i11c/shuf_1.csv")
i24 = [x for x in b if x.startswith("I24")]; oth = [x for x in b if not x.startswith("I24")]
print("null median Sharpe, mine vs tester:", {v: (round(W[f"all|{v[0]}|{v[1]}"].median(), 2), round(b[f"I24|ER{v[0]:g}_trail{v[1]:g}"].median(), 2)) for v in GRID9})
print("95% of null:", {v: (round(W[f"all|{v[0]}|{v[1]}"].quantile(.95), 2), round(b[f"I24|ER{v[0]:g}_trail{v[1]:g}"].quantile(.95), 2)) for v in GRID9})
fam = {n: W[[k for k in W if k.startswith(n + "|")]].max(axis=1) for n in ("all", "U", "seen")}
for v in GRID9:
    print(v, {n: (round(real[v][n], 2), "single %.4f fam9 %.4f" % (P(W[f"{n}|{v[0]}|{v[1]}"], real[v][n]), P(fam[n], real[v][n]))) for n in ("all", "U", "seen")})
for nm, v in (("pick", (.5, 5.)), ("sent", (.4, 3.5))):
    for lab, r in (("my Sharpe", real[v]["all"]), ("tester's", {"pick": 1.017, "sent": .732}[nm])):
        ga, gb, gc = P(A["all"], r), P(b.max(axis=1), r), P(c.max(axis=1), r); mine = P(fam["all"], r); go = P(b[oth].max(axis=1), r)
        n = 500; row = P(np.max([A["all"][:n], b.max(axis=1)[:n], c.max(axis=1)[:n]], axis=0), r)
        print(nm, lab, round(r, 3), "| groups 33/36/13: %.4f %.4f %.4f | product %.4f | sum bound %.4f | row-wise max of 500 %.4f | with MY nine draws: product %.4f sum %.4f" %
              (ga, gb, gc, 1 - (1-ga)*(1-gb)*(1-gc), ga+gb+gc, row, 1 - (1-ga)*(1-go)*(1-gc)*(1-mine), ga+go+gc+mine))
    rr = [P(np.max([rng.permutation(A["all"])[:500], rng.permutation(b.max(axis=1).to_numpy())[:500], c.max(axis=1)], axis=0), real[v]["all"]) for rng in map(np.random.default_rng, range(200))]
    print("   re-pairing the draws 200 ways: %.4f .. %.4f median %.4f" % (min(rr), max(rr), np.median(rr)))
from scipy import stats
for col, n in ((X[:, j, 0, per.index("all")], z["versions"][j]) for j in range(33)):
    q = (col >= 1.0).mean()
    if q > .003: print("who reaches 1.0 in the null:", n, q)
for d in (b, c):
    for k in d:
        q = (d[k] >= 1.0).mean()
        if q > .003: print("who reaches 1.0 in the null:", k, q)
for v in ((.5, 5.), (.4, 3.5)):
    T = trades(p, *signals(p, v[0]), v[1]); ret = (T.side * (T.exit / T.entry - 1) * 100 - 1.12 / T.entry * 100); R = (T.side * (T.exit - T.entry) - 1.12) / (2 * T.atr)
    for nm, (a, bb) in D.PER.items():
        m = (T.day >= a) & (T.day < bb); t1, p1 = stats.ttest_1samp(ret[m], 0); t2, p2 = stats.ttest_1samp(R[m], 0); print(v, nm, "t%% %.2f p %.5f x177 %.3f | tR %.2f p %.5f x177 %.3f avgR %.3f" % (t1, p1, min(1, p1*177), t2, p2, min(1, p2*177), R[m].mean()))
