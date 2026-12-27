"""check 5 (fair random times), 6 (noise area #7), 7 (I09), 1b (with 3 Jul 2025)."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from i11w_core import *
import datetime as dt
g = D.load(); f = flat(g); p = prep(f); days = f["days"]; rng = np.random.default_rng(11); rd = lambda q: {k: round(float(v), 2) for k, v in q.items()}
for v in ((.4, 3.5), (.5, 5.)):
    ix, sd = signals(p, v[0]); real = sh(daily(trades(p, ix, sd, v[1]), days)); s = []
    for q in range(500):
        s.append(sh(daily(trades(p, ix + 0, sd, v[1], delay=0) if q < 0 else trades(p, np.minimum(ix + rng.integers(0, 6 - p["S"][ix]), len(p["C"]) - 2), sd, v[1]), days)))
    print(v, "random bar from the signal's own bar to 10:00 (no hindsight): median %.2f 5-95%% %.2f..%.2f, share >= real %.2f" % (np.median(s), *np.quantile(s, [.05, .95]), np.mean(np.array(s) >= real)))
    # simple early-breakout baselines, same exits: which condition carries it?
    for nm, kw in (("noise only (no ER, no slope)", dict(use_er=False, use_sma=False)), ("no ER", dict(use_er=False)), ("no noise", dict(use_noise=False)), ("no slope", dict(use_sma=False))):
        t = trades(p, *signals(p, v[0], **kw), v[1]); print("   ", nm, len(t), rd(psh(daily(t, days), days)), "$/tr %.1f" % usd(t).mean())
    pp = dict(p); d0 = np.r_[True, p["R"][1:] != p["R"][:-1]]; fi = np.flatnonzero(d0); gap = np.full(len(days), np.nan); gap[p["R"][fi[1:]]] = np.log(p["O"][fi[1:]] / p["C"][fi[1:] - 1])
    # what the efficiency ratio really measures at this hour: share of the 10-bar path that is the overnight gap
    sh_gap = []
    for i in ix:
        q = i - p["S"][i]; path = np.abs(np.diff(p["C"][i-10:i+1])).sum(); sh_gap.append(abs(p["C"][q] - p["C"][q-1]) / path)
    print("    overnight change's share of the ER path: median %.2f; corr(ER,|gap|)" % np.median(sh_gap))
# noise area #7, own code: 30-minute checks 10:00..15:30, band = open/prev close x (1 +- 1.5 sigma(20 days, same minute)); side flips / out at checks
M = {c: g[c] for c in "ohlc"}; cc = pd.DataFrame(M["c"]).ffill(axis=1).to_numpy(); O = M["o"][:, 0]; full = g["L"] == 390; n = len(days)
pc = np.r_[np.nan, [cc[i][g["L"][i] - 1] for i in range(n - 1)]]
def noise7(mult=1.5, nd=20, checks=range(30, 390, 30)):
    mv = np.abs(cc / O[:, None] - 1); mv[~full, 210:] = np.nan; sig = pd.DataFrame(mv).rolling(nd, min_periods=nd - 4).mean().shift(1).to_numpy(); rows = []
    vw = None
    for i in np.flatnonzero(full):
        if np.isnan(sig[i, 29]) or np.isnan(pc[i]): continue
        pos = 0; e = 0; eb = 0; U0, L0 = max(O[i], pc[i]), min(O[i], pc[i])
        for k in checks:
            j = k - 1; x = cc[i, j]; up, lo = U0 * (1 + mult * sig[i, j]), L0 * (1 - mult * sig[i, j]); fill = M["o"][i, k] if not np.isnan(M["o"][i, k]) else x
            if pos == 1 and x < up or pos == -1 and x > lo: rows.append((i, days[i], pos, eb, k, e, fill)); pos = 0
            if pos == 0 and k < 390:
                s = 1 if x > up else -1 if x < lo else 0
                if s: pos, e, eb = s, fill, k
        if pos: rows.append((i, days[i], pos, eb, 389, e, cc[i, 389]))
    return pd.DataFrame(rows, columns=["r", "day", "side", "ek", "xk", "entry", "exit"])
z = noise7(); pz = daily(z, days); print("#7 own rebuild:", len(z), rd(psh(pz, days)), "$/yr %.0f" % (usd(z).sum() / 13.08))
keys = z.groupby(["day", "side"]).ek.min()
for v in ((.4, 3.5), (.5, 5.)):
    T = trades(p, *signals(p, v[0]), v[1]); x = daily(T, days); u = usd(T); km = [keys.get((a, b), np.nan) for a, b in zip(T.day, T.side)]; same = ~np.isnan(km); opp = np.array([(a, -b) in keys.index for a, b in zip(T.day, T.side)]) & ~same
    print(v, "same day+side %.2f, opp %.2f, none %.2f | first %.2f | $/tr %.0f %.0f %.0f" % (same.mean(), opp.mean(), (~same & ~opp).mean(), (T.ek.to_numpy()[same] < np.array(km)[same]).mean(), u[same].mean(), u[opp].mean(), u[~same & ~opp].mean()), "corr %.2f" % np.corrcoef(x, pz)[0, 1])
    for nm, (a, b) in D.PER.items():
        m = (days >= a) & (days < b); X = np.c_[np.ones(m.sum()), pz[m]]; be, *_ = np.linalg.lstsq(X, x[m], rcond=None); rs = x[m] - X @ be; se = (rs @ rs / (m.sum() - 2) * np.linalg.inv(X.T @ X)[0, 0]) ** .5
        print("    ", nm, "extra over #7: t %.2f beta %.2f | I24 %.2f #7 %.2f both %.2f" % (be[0] / se, be[1], sh(x[m]), sh(pz[m]), sh(x[m] + pz[m])))
    # what a coin flip on "will #7 agree later" does: share of ALL #7 days whose side equals the move at 10:00
r = np.arange(n); x10 = np.sign(cc[:, 29] - O); print("a #7 day's side equals the plain 10:00 move: %.2f" % np.mean([x10[i] == s for i, s in zip(z.r, z.side)]))
# I09, own rebuild
dH = np.array([np.nanmax(M["h"][i]) for i in range(n)]); dL = np.array([np.nanmin(M["l"][i]) for i in range(n)]); dC = np.array([cc[i][g["L"][i] - 1] for i in range(n)])
gapd = np.r_[False, np.diff(days) > 5]; pcc = np.r_[np.nan, dC[:-1]]; tr = np.where(gapd | np.isnan(pcc), dH - dL, np.fmax(dH, pcc) - np.fmin(dL, pcc)); from i11w_core import _wilder
atr = np.r_[np.nan, _wilder(tr, 14)[:-1]]; oc = pd.Series(dC / O - 1); mu = oc.rolling(250, min_periods=120).mean().shift(1).to_numpy(); sdv = oc.rolling(250, min_periods=120).std().shift(1).to_numpy(); RR = {}
for H0 in (780, 840, 900):
    for k in (1., 1.5, 2.):
        b = H0 - 570; rows = []
        for i in np.flatnonzero(full & ~np.isnan(mu) & ~np.isnan(atr)):
            x = cc[i, b-1] / O[i] - 1; s = 1 if x > mu[i] + k * sdv[i] else -1 if x < mu[i] - k * sdv[i] else 0
            if not s: continue
            o, h, l = M["o"][i], M["h"][i], M["l"][i]; js = [j for j in range(b, 390) if not np.isnan(o[j])]; e = o[js[0]]; st = e - s * .5 * atr[i]; ex = cc[i, 389]
            for j in js:
                if s * (o[j] - st) <= 0: ex = o[j]; break
                if s * ((l[j] if s > 0 else h[j]) - st) <= 0: ex = st; break
            rows.append((days[i], s, e, ex))
        t = pd.DataFrame(rows, columns=["day", "side", "entry", "exit"]); RR[H0, k] = t; u = usd(t); np_ = {nm: int(((t.day >= a) & (t.day < b2)).sum()) for nm, (a, b2) in D.PER.items()}
        print("I09", H0 // 60, k, rd(psh(daily(t, days), days)), np_, "$/yr %.0f dd %.0f" % (u.sum() / 13.08, dd(u)))
