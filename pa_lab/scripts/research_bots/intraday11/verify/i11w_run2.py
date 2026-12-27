"""check 2 (cuts), check 3 (wide map), check 5 (robustness)."""
import sys, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from i11w_core import *
import datetime as dt
g = D.load(); f = flat(g); p = prep(f); days = f["days"]; rng = np.random.default_rng(5)
fo = lambda x: str(dt.date.fromordinal(int(x)))
def cut(f, n): return {k: (v[:n] if k in "rkohlc" else v) for k, v in f.items()}
which = sys.argv[1]
if which == "cut":
    # A: features + signals at the signal bar's close from data that END there; B: same with garbage after the cut; C: exits
    base = {v: trades(p, *signals(p, v[0]), v[1]) for v in ((0.4, 3.5), (0.5, 5.0))}
    for v, T in base.items():
        bi, sd = signals(p, v[0]); S = dict(zip(bi, sd)); bad = [0, 0, 0, 0, 0]; pickq = rng.choice(len(T), 60, replace=False)
        for q in pickq:
            t = T.iloc[q]; ei = int(t.ei); b = p["B"][ei - 1]; c = prep(cut(f, ei))
            assert c["B"][-1] == b
            for nm in ("atr", "dma", "hh", "ll", "er", "noise"): bad[0] += not np.isclose(c[nm][b], p[nm][b], rtol=1e-12)
            i2, s2 = signals(c, v[0]); bad[1] += not (i2[-1] == b and s2[-1] == t.side and len(i2) == int((bi <= b).sum()))
            # garbage future: everything from the fill minute on is multiplied by a wild path; entry signal and fill bar unchanged
            f2 = {k: (x.copy() if k in "ohlc" else x) for k, x in f.items()}; w = np.exp(np.cumsum(rng.normal(0, .002, len(f["o"]) - ei - 1)))
            for k in "ohlc": f2[k][ei+1:] *= w
            p2 = prep(f2); i3, s3 = signals(p2, v[0]); m = i3 <= b; bad[2] += not (np.array_equal(i3[m], bi[bi <= b]) and np.array_equal(s3[m], sd[bi <= b]))
            # cut in the middle of the trade: exits before the cut identical, else still open at the cut
            for j in rng.integers(ei, int(t.xi) + 40, 2):
                j = min(j, len(f["o"]) - 1)
                if f["r"][j] != t.r: j = int(np.searchsorted(f["r"], t.r, "right") - 1)
                T3 = trades(prep(cut(f, j + 1)), *signals(prep(cut(f, j + 1)), v[0]), v[1]); z = T3.iloc[-1]
                ok = z.day == t.day and z.entry == t.entry and ((z.exit == t.exit and z.xi == t.xi) if t.xi <= j else (z.xi == j and z.exit == f["c"][j] and not z.stopped)); bad[3] += not ok
        # plain loop with explicit "stop known at the close of the previous 5-minute bar"
        for q in range(len(T)):
            t = T.iloc[q]; s = t.side; i = int(t.ei); r = t.r; e = f["o"][i]; st = e - s * 2 * t.atr; bb = i // 1; best = e; x = None; j = i
            bars = {}
            while j < len(f["r"]) and f["r"][j] == r: bars.setdefault(p["B"][j], []).append(j); j += 1
            for b, js in bars.items():
                for j in js:
                    if s * f["o"][j] <= s * st: x = f["o"][j]; break
                    if s * (f["l"][j] if s > 0 else f["h"][j]) <= s * st: x = st; break
                if x is not None: break
                best = max(best, max(f["h"][js])) if s > 0 else min(best, min(f["l"][js])); z = best - s * v[1] * p["atr"][b]; st = max(st, z) if s > 0 else min(st, z)
            if x is None: x = f["c"][max(js)]
            bad[4] += abs(x - t.exit) > 1e-9
        print(v, "features changed", bad[0], "| signal differs after cut", bad[1], "| garbage future", bad[2], "| exits after cut", bad[3], "| plain loop exits", bad[4], "of", len(T))
if which == "map":
    def row(er, tr, sma=16, brk=8, hi=5, lo=2):
        k = (sma, brk); 
        if k not in P: P[k] = prep(f, sma, brk)
        t = trades(P[k], *signals(P[k], er, lo, hi), tr); q = psh(daily(t, days), days); return {**q, "n": len(t), "usd": usd(t).mean()}
    P = {(16, 8): p}
    for nm in ("U", "p1", "p2", "p3", "all"):
        print(nm); print(pd.DataFrame({er: {tr: round(row(er, tr)[nm], 2) for tr in (2, 2.5, 3, 3.5, 4, 5, 6, 7, 8)} for er in (.3, .35, .4, .45, .5, .55, .6, .65, .7)}).T.to_string())
    print("n", {er: row(er, 5)["n"] for er in (.3, .35, .4, .45, .5, .55, .6, .65, .7)})
    show = lambda l, q: print(l, {k: round(float(v), 2) for k, v in q.items()})
    for s in (12, 14, 16, 18, 20, 24): show(f"sma {s}", row(.5, 5, sma=s))
    for b in (6, 7, 8, 9, 10, 12): show(f"brk {b}", row(.5, 5, brk=b))
    for h, l in ((3, "09:50"), (4, "09:55"), (5, "10:00"), (6, "10:05"), (7, "10:10"), (8, "10:15")): show(f"last {l}", row(.5, 5, hi=h))
    for x in (2, 3, 4, 5): show(f"only slot {x}", row(.5, 5, lo=x, hi=x))
    A = pd.DataFrame([dict(er=er, tr=tr, sma=s, brk=b, hi=h, **row(er, tr, s, b, h)) for er in (.3, .4, .5, .6, .7) for tr in (2, 3.5, 5, 6.5, 8) for s in (12, 16, 24) for b in (6, 8, 12) for h in (3, 5, 8)])
    A.to_csv(D.SCR / "wide.csv", index=False); print(len(A), "versions; share > 0:", {k: round((A[k] > 0).mean(), 2) for k in ("U", "p1", "p2", "p3")}, "median", A[["U", "p1", "p2", "p3", "all"]].median().round(2).to_dict(), "pick rank on p1", (A.p1 > .82).mean().round(3))
    print("bar p2,p3>=.5 & p1>=.3:", ((A.p1 >= .3) & (A.p2 >= .5) & (A.p3 >= .5)).mean().round(2)); print(A.groupby("er")[["U", "p1", "p2", "p3", "all"]].median().round(2))
if which == "rob":
    for v in ((0.4, 3.5), (0.5, 5.0)):
        ix, sd = signals(p, v[0]); T = trades(p, ix, sd, v[1]); u = usd(T); print("=====", v)
        for nm, c in (("base", 1.12), ("+1 tick a side", 1.62), ("+2 ticks a side", 2.12), ("+4 ticks", 3.12)): print(nm, {k: round(x, 2) for k, x in psh(daily(T, days, c), days).items()}, "$/yr %.0f" % (usd(T, c).sum() / 13.08))
        for dl in (1, 5, 10):
            t = trades(p, ix, sd, v[1], delay=dl); print("late", dl, "min", {k: round(x, 2) for k, x in psh(daily(t, days), days).items()}, "$/tr %.2f" % usd(t).mean())
        pc = daily(T, days); o = np.argsort(u)[::-1]; ret = (T.side * (T.exit / T.entry - 1) * 100 - 1.12 / T.entry * 100).to_numpy(); op = np.argsort(ret)[::-1]
        for q in (.01, .05): n = math.ceil(q * len(u)); a = T.drop(T.index[op[:n]]); print("without best", q, n, "$", round(u[o[n:]].sum()), "of", round(u.sum()), "Sharpe (drop best %)", {k: round(x, 2) for k, x in psh(daily(a, days), days).items()})
        for s in (1, -1): a = T[T.side == s]; print("buys" if s > 0 else "sells", len(a), "$%.0f $/tr %.2f" % (usd(a).sum(), usd(a).mean()), {k: round(x, 2) for k, x in psh(daily(a, days), days).items()})
        y = np.array([dt.date.fromordinal(int(z)).year for z in T.day]); print("year $", {int(k): round(u[y == k].sum()) for k in np.unique(y)}); yd = np.array([dt.date.fromordinal(int(z)).year for z in days]); print("year Sharpe", {int(k): round(sh(pc[yd == k]), 2) for k in np.unique(yd)})
        sims = []; su = []; su2 = []; sims2 = []
        for q in range(1000):
            t = trades(p, ix, rng.choice([-1, 1], len(ix)), v[1]); x = daily(t, days); sims.append(sh(x)); su.append(psh(x, days)["U"])
        P2 = {}
        for sl in range(2, 6): 
            b = np.flatnonzero(p["S"] == sl); m = {r: i for r, i in zip(p["R"][b], b)}; P2[sl] = m
        rr = p["R"][ix]
        for q in range(1000):
            ss = rng.integers(2, 6, len(ix)); i2 = np.array([P2[a].get(r, -1) for a, r in zip(ss, rr)]); ok = i2 >= 0; dl = 0; t = trades(p, i2[ok], sd[ok], v[1]); x = daily(t, days); sims2.append(sh(x))
        real = sh(pc); rU = psh(pc, days)["U"]; sims, su, sims2 = map(np.array, (sims, su, sims2))
        print("random side: median %.2f 95%% %.2f p %.4f | U real %.2f median %.2f p %.3f" % (np.median(sims), np.quantile(sims, .95), (1 + (sims >= real).sum()) / 1001, rU, np.median(su), (1 + (su >= rU).sum()) / 1001))
        print("random time same days+side: median %.2f 5%% %.2f 95%% %.2f, share >= real %.3f" % (np.median(sims2), *np.quantile(sims2, [.05, .95]), (sims2 >= real).mean()))
        t = trades(p, *signals(p, v[0], use_er=False), v[1]); e = signals(p, v[0], use_er=False); 
        # ALL days, random slot, side = the move since the open (no other condition)
        z = []
        for q in range(200):
            ss = rng.integers(2, 6, len(days)); i2 = np.array([P2[a].get(r, -1) for r, a in enumerate(ss)]); i2 = i2[i2 >= 0]; i2 = i2[~np.isnan(p["noise"][i2])]; s2 = np.sign(p["C"][i2] - p["op"][i2]).astype(int); k = s2 != 0; z.append(sh(daily(trades(p, i2[k], s2[k], v[1]), days)))
        print("every day, random slot, ride the move since the open: median %.2f max %.2f" % (np.median(z), max(z)))
if which == "gap":
    x = np.flatnonzero(g["days"] == dt.date(2025, 7, 3).toordinal()); print("3 Jul 2025 kept", len(x))
    ix, sd = signals(p, .5); T = trades(p, ix, sd, 5.0); r = p["R"][ix]; first = p["F"]; pc = np.r_[np.nan, [f["c"][np.flatnonzero(f["r"] == q)[-1]] for q in range(0)]]
    d0 = {q: i for i, q in reversed(list(enumerate(p["R"])))}; gap = np.array([p["op"][i] / p["C"][d0[q] - 1] - 1 for i, q in zip(ix, r)]); print("gap same way as trade %.2f" % (np.sign(gap) == sd).mean())
    sg = np.sign(gap) == sd; u = usd(T); print("$/tr gap same %.1f n %d, other %.1f n %d" % (u[sg].mean(), sg.sum(), u[~sg].mean(), (~sg).sum())); print("slots", T.groupby("slot").size().to_dict(), {int(k): round(float(np.mean(u[(T.slot == k).to_numpy()])), 1) for k in range(2, 6)})
    for v in ((.4, 3.5), (.5, 5.)):
        T = trades(p, *signals(p, v[0]), v[1]); z = daily(T, days)
        for nm in ("U", "seen", "all"):
            a, b = D.PER[nm]; q = z[(days >= a) & (days < b)]; print(v, nm, "t %.2f" % (q.mean() / q.std(ddof=1) * len(q) ** .5), "years", round(len(q) / 252, 1))
