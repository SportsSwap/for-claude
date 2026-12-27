"""The four rules of tester i11b as signals (known at a closed bar) and their declared grids."""
import itertools

import numpy as np
import pandas as pd

import i11b_core as K

GRIDS = {"I22": {"k": [0.25, 0.5, 0.75], "T": [660, 720, 780]},
         "I09": {"H": [780, 840, 900], "k": [1.0, 1.5, 2.0]},
         "I21": {"mult": [(4.0, 4.0), (6.0, 8.5), (8.0, 8.0)], "tgt": [0.25, 0.35, 0.50]},
         "I24": {"er": [0.3, 0.4, 0.5], "trail": [2.5, 3.5, 5.0]}}
AS_SENT = {"I22": (0.5, 720), "I09": (840, 1.5), "I21": ((6.0, 8.5), 0.35), "I24": (0.4, 3.5)}


def versions(rule):
    ax = list(GRIDS[rule].values())
    for ix in itertools.product(*[range(len(a)) for a in ax]):
        yield ix, tuple(a[i] for a, i in zip(ax, ix))


def hm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def vname(rule, v):
    if rule == "I22":
        return f"k{v[0]:g}_out{hm(v[1])}"
    if rule == "I09":
        return f"at{hm(v[0])}_k{v[1]:g}"
    if rule == "I21":
        return f"L{v[0][0]:g}_S{v[0][1]:g}_tgt{v[1]:g}"
    return f"ER{v[0]:g}_trail{v[1]:g}"


# ------------------------------------------------------------------ I22
def i22_signal(D, k, T=720, stop=True, dec=0, inside=False):
    """Decided at the close of minute `dec` (0 = the 09:30 minute), filled at the next open. inside=True: the days the
    band filter removes, faded the same way."""
    P = D.c[:, dec]; fill = D.o[:, dec + 1]; o8 = D.o8; s = D.sig20
    with np.errstate(invalid="ignore"):
        x = P / o8 - 1
        far = np.abs(x) >= k * s
        side = np.where(np.isfinite(s) & D.has8 & (far != inside), -np.sign(x), 0.0)
        side = np.where((o8 - fill) * side > 0, side, 0.0)                              # target still ahead
        side = np.where(np.abs(fill / o8 - 1) < s, side, 0.0) if stop else side           # stop not already passed
    lvl = np.where(side > 0, o8 * (1 - s), o8 * (1 + s)) if stop else np.full(len(o8), np.nan)
    return {"side": side, "ebar": dec + 1, "xend": T - 571, "stop": lvl, "tgt": o8.copy()}


def i22(D, k, T, way=0, thru=0.0, **kw):
    return K.trades(D, i22_signal(D, k, T, **kw), way, thru)


# ------------------------------------------------------------------ I09
def tod_sd(D, b, n=20):
    m = np.where(D.end > b, D.c[:, b] / D.O - 1, np.nan)
    return K._roll(m, n, "std")


def i09_signal(D, H, k, stop=True, how="day", inside=False):
    b = H - 571
    x = D.c[:, b] / D.O - 1
    if how == "day":
        up, dn = D.oc_m + k * D.oc_sd, D.oc_m - k * D.oc_sd
    else:
        s = tod_sd(D, b); up, dn = k * s, -k * s
    with np.errstate(invalid="ignore"):
        side = np.where(x > up, 1.0, np.where(x < dn, -1.0, 0.0))
        if inside:
            side = np.where((x <= up) & (x >= dn), np.sign(x), 0.0)
        ok = np.isfinite(up) & np.isfinite(D.atr14) & (D.end > b + 5)
    side = np.where(ok, side, 0.0)
    fill = D.o[:, b + 1]
    st = fill - side * 0.5 * D.atr14 if stop else np.full(len(x), np.nan)
    return {"side": side, "ebar": b + 1, "xend": 389, "stop": st}


def i09(D, H, k, way=0, **kw):
    return K.trades(D, i09_signal(D, H, k, **kw), way)


# ------------------------------------------------------------------ I21
def _first(hitL, hitS):
    """First bar of each day with a signal: (side, bar)."""
    hit = hitL | hitS
    j = np.argmax(hit, axis=1)
    r = np.arange(len(j))
    side = np.where(hit[r, j], np.where(hitL[r, j], 1.0, -1.0), 0.0)
    return side, j


def i21_signal(D, mult, tgt):
    A = D.atr5_prev; O = D.O[:, None]
    ok = np.arange(K.NB)[None, :] < D.nb[:, None] - 1               # last signal bar ends 5 minutes before the close
    with np.errstate(invalid="ignore"):
        ok = ok & np.isfinite(A) & np.isfinite(D.atr14)[:, None]
        side, j = _first(ok & (D.c5 > O + mult[0] * A), ok & (D.c5 < O - mult[1] * A))
    r = np.arange(len(j)); eb = np.minimum(5 * (j + 1), 389)
    fill = D.o[r, eb]
    return {"side": side, "ebar": eb, "xend": 389, "stop": fill - side * 3 * A[r, j], "tgt": fill + side * tgt * D.atr14}


def i21(D, mult, tgt, way=0, thru=0.0):
    return K.trades(D, i21_signal(D, mult, tgt), way, thru)


# ------------------------------------------------------------------ I24
BARS24 = (2, 3, 4, 5)                                              # bars that close 09:45, 09:50, 09:55, 10:00


def feats24(D):
    f = D.f
    c = f["c"]
    lag = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]  # noqa: E731
    s = pd.Series(c)
    sm = s.rolling(16).mean().to_numpy()
    dn = pd.Series(np.abs(np.r_[np.nan, np.diff(c)])).rolling(10).sum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        er = np.abs(c - lag(c, 10)) / dn
    hh = lag(pd.Series(f["h"]).rolling(8).max().to_numpy(), 1)
    ll = lag(pd.Series(f["l"]).rolling(8).min().to_numpy(), 1)
    out = {"slope": D.grid5(sm - lag(sm, 1)), "er": D.grid5(er), "hh": D.grid5(hh), "ll": D.grid5(ll)}
    dist = np.abs(D.c5[:, :6] / D.O[:, None] - 1)
    out["noise"] = pd.DataFrame(dist).rolling(14).mean().shift(1).to_numpy()
    return out


def i24_signal(D, er, trail, f=None, use_noise=True, use_er=True, use_slope=True):
    f = feats24(D) if f is None else f
    b = np.array(BARS24)
    C = D.c5[:, b]; O = D.O[:, None]
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(D.atr5[:, b]) & np.isfinite(f["noise"][:, b]) & np.isfinite(f["slope"][:, b])
        ok &= ~D.gap[:, None]
        L = ok & (C > f["hh"][:, b]); S = ok & (C < f["ll"][:, b])
        if use_slope:
            L = L & (f["slope"][:, b] > 0); S = S & (f["slope"][:, b] < 0)
        if use_er:
            e = f["er"][:, b] > er; L = L & e; S = S & e
        if use_noise:
            L = L & (C > O * (1 + f["noise"][:, b])); S = S & (C < O * (1 - f["noise"][:, b]))
    side, q = _first(L, S)
    j = b[q]; r = np.arange(len(j)); eb = 5 * (j + 1)
    return {"side": side, "ebar": eb, "xend": 389, "stop": D.o[r, eb] - side * 2 * D.atr5[r, j], "trail": trail}


def i24(D, er, trail, way=0, **kw):
    return K.trades(D, i24_signal(D, er, trail, **kw), way)


FN = {"I22": i22, "I09": i09, "I21": i21, "I24": i24}


def run(D, rule, v, way=0, **kw):
    return FN[rule](D, *v, way=way, **kw)
