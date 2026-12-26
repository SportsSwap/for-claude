"""Check 4 on one version. Args: tf k z session filter dir. Run: LAB_UNLOCK=final_test .venv/bin/python -I <file> 15 50 1.5 S2 F1 L"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import datetime as dt
import numba as nb
import numpy as np, pandas as pd
import momiv_data as D, momiv_repro as R, momiv_sim as S

P3 = ("p1", "p2", "p3", "all")
fmt = lambda s: "  ".join(f"{p} {s['sh_'+p]:.2f} ({s['n_'+p]}, ${s['usd_'+p]:,.0f})" for p in P3)


@nb.njit
def place(ent_slot, hold, lo, hi, cand, cstart, cend, seed, busy_n, bad):
    """Random non-overlapping placement, longest first. cand[cstart[s]:cend[s]] = bars allowed for slot s in this period."""
    np.random.seed(seed)
    busy = np.zeros(busy_n, np.bool_)
    out = np.full(len(hold), -1, np.int64)
    for j in range(len(hold)):
        s = ent_slot[j]; a = cstart[s]; b = cend[s]
        if b <= a: continue
        for _ in range(3000):
            i = cand[np.random.randint(a, b)]; e = i + hold[j]
            if e >= hi or bad[e] != bad[i]: continue
            free = True
            for q in range(i, e):
                if busy[q]: free = False; break
            if free:
                busy[i:e] = True; out[j] = i; break
    return out


def random_entries(b, ei, xi, sd, allowed, draws=1000, cost=1.12):
    n = len(b["c"]); slot = (b["mod"] // b["tf"]).astype(np.int64)
    seg = np.r_[0, np.cumsum((b["ut"][1:] - b["ue"][:-1]) > S.GAP_MIN)]
    real = S.summary(b, ei, xi, sd, cost)
    per = []
    for p in ("p1", "p2", "p3"):
        s, e = S.PER[p]
        ix = np.flatnonzero((b["sday"] >= s) & (b["sday"] < e)); lo, hi = ix[0], ix[-1] + 1
        t = np.flatnonzero((b["sday"][ei] >= s) & (b["sday"][ei] < e))
        t = t[np.argsort(-(xi[t] - ei[t]), kind="stable")]
        c = ix[allowed[ix]]; c = c[np.argsort(slot[c], kind="stable")]
        ns = 1440 // b["tf"]
        per.append((t, lo, hi, c, np.searchsorted(slot[c], np.arange(ns)), np.searchsorted(slot[c], np.arange(ns), side="right")))
    sims, lost, usd = [], 0, []
    for d in range(draws):
        E, X, Q = [], [], []
        for t, lo, hi, c, a, z in per:
            h = xi[t] - ei[t]
            o = place(slot[ei[t]], h, lo, hi, c, a, z, d * 7 + 1, n, seg)
            g = o >= 0; lost += int((~g).sum())
            E.append(o[g]); X.append(o[g] + h[g]); Q.append(sd[t][g])
        s = S.summary(b, np.concatenate(E), np.concatenate(X), np.concatenate(Q), cost)
        sims.append([s["sh_" + p] for p in P3]); usd.append(s["usd_all"])
    sims = np.array(sims)
    print(f"  placed all but {lost/draws:.2f} trades a draw")
    for i, p in enumerate(P3):
        print(f"  {p}: real {real['sh_'+p]:.2f}, random median {np.median(sims[:, i]):.2f}, 95th {np.quantile(sims[:, i], .95):.2f}, "
              f"share of random >= real {np.mean(sims[:, i] >= real['sh_'+p]):.3f}")
    print(f"  $ whole: real {real['usd_all']:,.0f}, random median {np.median(usd):,.0f}, share >= real {np.mean(np.array(usd) >= real['usd_all']):.3f}")


if __name__ == "__main__":
    tf, k, z, sess, filt, dr = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), *sys.argv[4:7]
    b = D.make_bars(D.load_nq(), tf); tr = D.day_trend(b)
    pos, ei, xi, sd = S.simulate(b, k, z, sess, filt, dr, tr)
    c = b["c"]
    print("PICK", sys.argv[1:], fmt(S.summary(b, ei, xi, sd)))
    days, dp, dpc, held = S.book(b, ei, xi, sd)
    yr = pd.Series(dp * 2).groupby([dt.date.fromordinal(int(x)).year for x in days]).sum().round(0)
    print("$ per year", yr.astype(int).to_dict())
    usd = (sd * (c[xi] - c[ei]) - 1.12) * 2; so = np.sort(usd)
    print(f"total {usd.sum():,.0f}, per trade {usd.mean():.1f}, win {np.mean(usd>0):.3f}, best {so[-1]:,.0f}, t {usd.mean()/usd.std(ddof=1)*len(usd)**.5:.2f}")
    for q in (.01, .05):
        m = math.ceil(q * len(usd)); print(f"without best {q:.0%} ({m}): {so[:-m].sum():,.0f}")
    eq = np.cumsum(dp * 2); print(f"worst drop (daily) {np.max(np.maximum.accumulate(np.r_[0, eq])[1:]-eq):,.0f}")
    hm = (b['ue'][xi] - b['ut'][ei] - tf) / 60; print(f"hold hours median {np.median(hm):.1f}, mean {hm.mean():.1f}; bars held {np.mean(held != 0):.3f}")
    for nm, cost in (("gross", 0), ("+1 tick a side", 1.62), ("+2 ticks a side", 2.12), ("2x cost", 2.24)):
        print(nm, fmt(S.summary(b, ei, xi, sd, cost)))
    for nm, bp in (("0.005%", 5e-5), ("0.02%", 2e-4)):
        f = c.copy()   # percent cost through the fill price
        fill = np.zeros(len(c)) ; d1, p1, pc, _ = S.book(b, ei, xi, sd, 0.0)
        ch = np.r_[0, np.cumsum(np.diff(b["sday"]) != 0)]
        cp = np.zeros(len(d1)); np.add.at(cp, ch[ei], bp * 50); np.add.at(cp, ch[xi], bp * 50); q = pc - cp
        print(nm, {p: round(S.sharpe(q[(d1 >= a) & (d1 < e)]), 2) for p, (a, e) in S.PER.items()})
    # later entries: next bar's open; next bar's close (entry only); both sides next bar's close
    nx = ei + 1; g = nx < xi
    fo = c.copy(); o = b["o"]
    e2, x2, s2 = nx[g], xi[g], sd[g]
    print("entry next bar close", fmt(S.summary(b, e2, x2, s2)), "dropped", int((~g).sum()))
    x3 = np.minimum(xi + 1, len(c) - 1); en, fl = S.windows(b, sess); x3 = np.where(fl[xi], xi, x3); g3 = ei + 1 < x3
    print("entry and exit next bar close", fmt(S.summary(b, (ei + 1)[g3], x3[g3], sd[g3])))
    m = ~fl[ei]; adj = o[np.minimum(ei + 1, len(c) - 1)] - c[ei]; xa = np.where(fl[xi], 0, o[np.minimum(xi + 1, len(c) - 1)] - c[xi])
    print(f"next-bar-open fills: change in total ${2*np.sum(sd*(xa-adj)):,.0f}")
    # is it timing or just being long?
    prev = np.r_[c[0], c[:-1]]; r = (c / prev - 1) * 100; seg_ok = np.r_[False, (b['ut'][1:] - b['ue'][:-1]) <= S.GAP_MIN]
    ch = np.r_[0, np.cumsum(np.diff(b["sday"]) != 0)]
    for nm, w in (("buy and hold", seg_ok), ("always long on F1 up days", seg_ok & (tr > 0))):
        x = np.bincount(ch, r * w); print(nm, {p: round(S.sharpe(x[(days >= a) & (days < e)]), 2) for p, (a, e) in S.PER.items()})
    for p, (a, e) in S.PER.items():
        w = (b["sday"] >= a) & (b["sday"] < e) & seg_ok
        H, F, U = r[w & (held != 0)], r[w & (held == 0)], r[w & (held == 0) & (tr > 0)]
        se = (H.var() / len(H) + U.var() / max(len(U), 1)) ** .5
        print(f"  % per bar {p}: held {H.mean():.5f}  not held {F.mean():.5f}  not held but up-day {U.mean():.5f}  t(held-upday not held) {(H.mean()-U.mean())/se:.2f}")
    en_ok = en & ~fl
    print("random entries, any day"); random_entries(b, ei, xi, sd, en_ok)
    if filt == "F1" and dr == "L":
        print("random entries, only on F1 up days"); random_entries(b, ei, xi, sd, en_ok & (tr > 0))
