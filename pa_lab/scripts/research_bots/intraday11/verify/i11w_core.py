"""Independent checker (i11w): I24 engine, written from DECLARATION.md only (before opening i11b files)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math, numpy as np, pandas as pd
from numba import njit
import i11w_data as D
COST = 1.12
ERS, TRS = (0.3, 0.4, 0.5), (2.5, 3.5, 5.0)
GRID9 = [(e, t) for e in ERS for t in TRS]

def flat(g):
    """present minutes as flat arrays: day index, minute of session, o h l c"""
    ok = ~np.isnan(g["c"]); r, k = np.nonzero(ok)
    return dict(days=g["days"], L=g["L"], r=r, k=k, **{c: g[c][ok] for c in "ohlc"})

@njit(cache=True)
def _bars(r, k, o, h, l, c):
    n = len(r); B = np.empty(n, np.int64); j = -1; pr = pk = -1
    O = np.empty(n); H = np.empty(n); Lw = np.empty(n); C = np.empty(n); R = np.empty(n, np.int64); S = np.empty(n, np.int64); F = np.empty(n, np.int64)
    for i in range(n):
        s = k[i] // 5
        if r[i] != pr or s != pk:
            j += 1; O[j] = o[i]; H[j] = h[i]; Lw[j] = l[i]; R[j] = r[i]; S[j] = s; F[j] = i; pr = r[i]; pk = s
        if h[i] > H[j]: H[j] = h[i]
        if l[i] < Lw[j]: Lw[j] = l[i]
        C[j] = c[i]; B[i] = j
    j += 1
    return O[:j], H[:j], Lw[:j], C[:j], R[:j], S[:j], F[:j], B

@njit(cache=True)
def _wilder(tr, n):
    a = np.full(len(tr), np.nan); s = 0.0
    for i in range(len(tr)):
        if i < n:
            s += tr[i]
            if i == n - 1: a[i] = s / n
        else: a[i] = (a[i-1] * (n-1) + tr[i]) / n
    return a

def prep(f, sma=16, brk=8, ern=10, nd=14, gap5=None):
    O, H, L, C, R, S, F, B = _bars(f["r"], f["k"], f["o"], f["h"], f["l"], f["c"])
    n = len(C); pc = np.r_[np.nan, C[:-1]]
    tr = np.fmax(H - L, np.fmax(np.abs(H - pc), np.abs(L - pc)))
    dd = np.r_[0, np.diff(f["days"])]; first = np.r_[True, R[1:] != R[:-1]]
    hole = first & (dd[R] > 5); tr[hole] = (H - L)[hole]
    atr = _wilder(tr, 14)
    cs = np.r_[0.0, np.cumsum(C)]; ma = np.full(n, np.nan); ma[sma-1:] = (cs[sma:] - cs[:-sma]) / sma
    dma = np.r_[np.nan, np.diff(ma)]
    hh = pd.Series(H).rolling(brk).max().shift(1).to_numpy(); ll = pd.Series(L).rolling(brk).min().shift(1).to_numpy()
    ch = np.abs(np.r_[np.nan, np.diff(C)]); ch[hole] = np.nan if False else ch[hole]
    path = pd.Series(ch).rolling(ern).sum().to_numpy(); net = np.full(n, np.nan); net[ern:] = np.abs(C[ern:] - C[:-ern])
    er = np.where(path > 0, net / np.where(path > 0, path, 1), 0.0)
    nD = len(f["days"]); dop = np.full(nD, np.nan); ff = first; dop[R[ff]] = O[ff]
    mv = np.full((nD, 78), np.nan); mv[R, S] = np.abs(C / dop[R] - 1)
    nm = pd.DataFrame(mv).rolling(nd, min_periods=nd).mean().shift(1).to_numpy()
    noise = nm[R, S]
    return dict(O=O, H=H, L=L, C=C, R=R, S=S, F=F, B=B, atr=atr, dma=dma, hh=hh, ll=ll, er=er, noise=noise, op=dop[R], f=f)

def signals(p, er=0.4, lo=2, hi=5, use_noise=True, use_er=True, use_sma=True):
    """first qualifying 5-minute bar of the day; slot 2 = the bar 09:40-09:45. returns bar index, side"""
    C = p["C"]; w = (p["S"] >= lo) & (p["S"] <= hi)
    nz = p["noise"] if use_noise else np.where(np.isnan(p["noise"]), np.nan, -9.0)
    ok = w & ~np.isnan(p["atr"]) & ~np.isnan(p["noise"])
    if use_er: ok &= p["er"] > er
    b = ok & (C > p["hh"]) & (C > p["op"] * (1 + nz)); s = ok & (C < p["ll"]) & (C < p["op"] * (1 - nz))
    if use_sma: b &= p["dma"] > 0; s &= p["dma"] < 0
    ix = np.flatnonzero(b | s); r = p["R"][ix]; keep = np.r_[True, r[1:] != r[:-1]] if len(ix) else np.zeros(0, bool)
    ix = ix[keep]; return ix, np.where(b[ix], 1, -1)

@njit(cache=True)
def _exit(ei, side, a0, r, k, o, h, l, c, B, atr, init, trail, slip):
    """ei = minute index of the fill (at its open). stop from the fill; trail moved at each 5-minute close, live from next bar"""
    m = len(ei); X = np.empty(m); XI = np.empty(m, np.int64); E = np.empty(m); W = np.zeros(m, np.int64); n = len(r)
    for q in range(m):
        i = ei[q]; s = side[q]; e = o[i]; E[q] = e; st = e - s * init * a0[q]; best = e; j = i
        while True:
            if s * (o[j] - st) <= 0: X[q] = o[j]; W[q] = 1; break
            lowp = l[j] if s > 0 else h[j]; hip = h[j] if s > 0 else l[j]
            if s * (lowp - st) <= 0: X[q] = st; W[q] = 1; break
            if s * (hip - best) > 0: best = hip
            if j + 1 >= n or r[j+1] != r[i]: X[q] = c[j]; break
            if B[j+1] != B[j]:
                t = best - s * trail * atr[B[j]]
                if s * (t - st) > 0: st = t
            j += 1
        XI[q] = j
    return E, X, XI, W

def trades(p, ix, side, trail, init=2.0, delay=0):
    """fill = open of the first minute of the next 5-minute bar (delay = extra minutes)."""
    f = p["f"]; F = p["F"]; nb = ix + 1; good = (nb < len(F)); ix, side, nb = ix[good], side[good], nb[good]
    good = p["R"][nb] == p["R"][ix]; ix, side, nb = ix[good], side[good], nb[good]
    ei = F[nb] + delay; good = f["r"][np.minimum(ei, len(f["r"]) - 1)] == p["R"][ix]; ix, side, ei = ix[good], side[good], ei[good]
    E, X, XI, W = _exit(ei, side.astype(np.int64), p["atr"][ix], f["r"], f["k"], f["o"], f["h"], f["l"], f["c"], p["B"], p["atr"], init, trail, 0.0)
    return pd.DataFrame(dict(r=p["R"][ix], day=f["days"][p["R"][ix]], side=side, slot=p["S"][ix], ei=ei, xi=XI, ek=f["k"][ei], xk=f["k"][XI], entry=E, exit=X, stopped=W, atr=p["atr"][ix]))

def daily(t, days, cost=COST, pct=None):
    c = pct * 100 if pct is not None else cost / t.entry.to_numpy() * 100
    x = np.zeros(len(days)); np.add.at(x, np.searchsorted(days, t.day.to_numpy()), t.side.to_numpy() * (t.exit.to_numpy() / t.entry.to_numpy() - 1) * 100 - c); return x
def sh(x):
    s = x.std(ddof=1); return x.mean() / s * math.sqrt(252) if s > 0 else 0.0
def usd(t, cost=COST): return (t.side * (t.exit - t.entry) - cost).to_numpy() * 2
def dd(u):
    e = np.cumsum(u); return float((np.maximum.accumulate(np.maximum(e, 0)) - e).max()) if len(e) else 0.
def psh(x, days): return {n: sh(x[(days >= a) & (days < b)]) for n, (a, b) in D.PER.items()}
def robust(v):
    """v: 3x3 array; own value averaged with one-step neighbours"""
    out = np.zeros_like(v)
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            z = [v[i, j]] + [v[a, b] for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)) if 0 <= a < v.shape[0] and 0 <= b < v.shape[1]]
            out[i, j] = np.mean(z)
    return out
