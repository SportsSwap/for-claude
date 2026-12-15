"""R3-D1 ideas 1-8: entry rules, exit conditions and the declared version grids.

Declarations: results/research_bots/round3/d1_dip/<idea>/DECLARATION.md and ../COMMON_RULES.md.
A version is a dict (idea, sub, side, entry settings, kind, H, k, R); build() turns it into simulator inputs.
"""
import itertools

import numpy as np
import pandas as pd

import dipcore as dc

IDEAS = ["ibs", "double7", "three_day_hl", "rsi25_tps", "turnaround_tue", "nr7", "dip_ensemble", "vol_filter"]
ORDERED = ["theta", "trend", "N", "x", "units", "ladder", "d", "filt_on", "m", "H", "k", "R"]
CATEGORICAL = ["sub", "side", "kind", "filt"]


# ------------------------------------------------------------------ features (completed bars only)
def features(d, iv=None):
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    F = {"o": o, "h": h, "l": l, "c": c, "n": len(c), "date": pd.to_datetime(d["date"]).to_numpy()}
    F["wd"] = pd.to_datetime(d["date"]).dt.day_of_week.to_numpy()
    F["sma5"], F["sma200"] = dc.sma(c, 5), dc.sma(c, 200)
    F["rsi2"], F["rsi4"] = dc.rsi(c, 2), dc.rsi(c, 4)
    F["atr"], F["ibs"] = dc.atr(h, l, c, 14), dc.ibs(h, l, c)
    F["rv20"] = dc.rv(c, 20)
    F["rvmed"] = dc.prior_median(F["rv20"], 252)
    F["ph"], F["pl"], F["pc"] = np.r_[np.nan, h[:-1]], np.r_[np.nan, l[:-1]], np.r_[np.nan, c[:-1]]
    iv = np.full(len(c), np.nan) if iv is None else np.asarray(iv, float)
    ivp = np.r_[np.nan, iv[:-1]]                                  # the PRIOR day's implied-vol close
    F["ivp"] = ivp
    F["ivmed"] = dc.prior_median(ivp, 252)
    F["ivsma10"] = pd.Series(ivp).rolling(10, min_periods=10).mean().to_numpy()
    return F


def _gt(a, b):
    with np.errstate(invalid="ignore"):
        return np.asarray(a > b, bool) & np.isfinite(a) & np.isfinite(b)


def _lt(a, b):
    return _gt(b, a)


def trend(F, on, side=1):
    if not on:
        return np.ones(F["n"], bool)
    return _gt(F["c"], F["sma200"]) if side == 1 else _lt(F["c"], F["sma200"])


# ------------------------------------------------------------------ patterns
def pattern_3dhl(F):
    h, l = F["h"], F["l"]
    s = np.zeros(F["n"], bool)
    s[3:] = ((h[3:] < h[2:-1]) & (h[2:-1] < h[1:-2]) & (h[1:-2] < h[:-3])
             & (l[3:] < l[2:-1]) & (l[2:-1] < l[1:-2]) & (l[1:-2] < l[:-3]))
    return s & _lt(F["c"], F["sma5"])


def pattern_mdd(F):
    c = F["c"]
    down = np.r_[False, c[1:] < c[:-1]].astype(int)
    cnt = pd.Series(down).rolling(5, min_periods=5).sum().to_numpy().copy()
    cnt[:5] = np.nan                                     # needs 5 real changes
    return _gt(cnt, 3.5) & _lt(c, F["sma5"])


def nr(F, N):
    rng = pd.Series(F["h"] - F["l"])
    return (rng <= rng.rolling(N, min_periods=N).min()).to_numpy()


def monday_drop(F, d, ibs_filter):
    s = (F["wd"] == 0) & _lt(F["c"], F["pc"] * (1 - d))
    if ibs_filter:
        s &= (F["c"] < F["o"]) & _lt(F["ibs"], 0.2)
    return s


def ensemble_count(F):
    return (_lt(F["ibs"], 0.2).astype(int) + dc.lowest_close(F["c"], 7).astype(int)
            + (pattern_3dhl(F) | pattern_mdd(F)).astype(int) + _lt(F["rsi4"], 25).astype(int))


def vol_filter(F, f):
    if f == "F1":
        return _gt(F["ivp"], F["ivmed"])
    if f == "F2":
        return _gt(F["ivp"], 1.05 * F["ivsma10"]) | (np.isfinite(F["ivp"]) & np.isfinite(F["ivsma10"])
                                                   & (F["ivp"] == 1.05 * F["ivsma10"]))
    if f == "F3":
        return _gt(F["rv20"], F["rvmed"])
    if f == "F4":
        return _lt(F["rv20"], F["rvmed"])
    raise ValueError(f)


# ------------------------------------------------------------------ exits
def exit_cond(F, kind, side, p):
    n = F["n"]
    if kind in ("time", "rt"):
        return np.zeros(n, bool)
    if kind == "src":
        if p["idea"] == "double7":
            return dc.highest_close(F["c"], p["N"])
        if p["idea"] == "rsi25_tps":
            return _gt(F["rsi4"], 55)
        raise ValueError(p)
    if side == 1:
        return {"pdh": lambda: _gt(F["c"], F["ph"]), "ma5": lambda: _gt(F["c"], F["sma5"]),
                "ibs": lambda: _gt(F["ibs"], 0.8), "rsi": lambda: _gt(F["rsi2"], 70)}[kind]()
    return {"pdl": lambda: _lt(F["c"], F["pl"]), "ma5": lambda: _lt(F["c"], F["sma5"]),
            "ibs": lambda: _lt(F["ibs"], 0.2), "rsi": lambda: _lt(F["rsi2"], 30)}[kind]()


def exits(src=False, rt=True, ks=(6.0, 3.0, 2.0), kinds=("pdh", "ma5", "ibs", "rsi"), caps=(3, 5, 7, 15),
          times=(1, 2, 3, 5, 7)):
    out = [{"kind": "time", "H": H, "k": k, "R": 0.0} for H in times for k in ks]
    for kd in list(kinds) + (["src"] if src else []):
        out += [{"kind": kd, "H": H, "k": k, "R": 0.0} for H in caps for k in ks]
    if rt:
        out += [{"kind": "rt", "H": 10, "k": k, "R": R} for k in (1.0, 2.0) for R in (1.0, 1.5, 2.0, 3.0)]
    return out


E71 = exits()
E83 = exits(src=True)
E8_SHORT = ([{"kind": "time", "H": H, "k": 6.0, "R": 0.0} for H in (1, 2, 3, 5)]
            + [{"kind": kd, "H": H, "k": 6.0, "R": 0.0} for kd in ("pdl", "ibs") for H in (3, 5)])
E22_VOL = exits(rt=False, ks=(6.0, 3.0), kinds=("ma5", "pdh"), caps=(3, 5, 15))


def _grid(base, entries, ex):
    return [{**base, **e, **x} for e in entries for x in ex]


def versions(idea):
    b = {"idea": idea, "side": 1}
    if idea == "ibs":
        lo = _grid({**b, "sub": "long"}, [{"theta": t, "trend": f} for t in (0.10, 0.15, 0.20, 0.25) for f in (0, 1)], E71)
        sh = _grid({**b, "sub": "short", "side": -1},
                   [{"theta": t, "trend": f} for t in (0.75, 0.80, 0.85, 0.90) for f in (0, 1)], E8_SHORT)
        return lo + sh
    if idea == "double7":
        return _grid({**b, "sub": "-"}, [{"N": N, "trend": f} for N in (5, 7, 10) for f in (1, 0)], E83)
    if idea == "three_day_hl":
        return _grid(b, [{"sub": s, "trend": f} for s in ("3DHL", "MDD") for f in (1, 0)], E71)
    if idea == "rsi25_tps":
        ex4a = exits(src=True, rt=False)
        a = _grid({**b, "sub": "4a"}, [{"x": x, "units": u} for x in (20, 25, 30) for u in (1, 2)], ex4a)
        a += _grid({**b, "sub": "4a"}, [{"x": x, "units": 1} for x in (20, 25, 30)], [x for x in E71 if x["kind"] == "rt"])
        t = _grid({**b, "sub": "4b"}, [{"ladder": lad} for lad in ("1-1", "1-1-2")], exits(rt=False))
        return a + t
    if idea == "turnaround_tue":
        return _grid({**b, "sub": "-"}, [{"d": d, "filt_on": f} for d in (0.0, 0.005, 0.01) for f in (0, 1)], E71)
    if idea == "nr7":
        return _grid({**b, "sub": "-"}, [{"N": N, "trend": f} for N in (5, 7, 10) for f in (0, 1)], E71)
    if idea == "dip_ensemble":
        return _grid({**b, "sub": "-"}, [{"m": m, "trend": f} for m in (1, 2, 3) for f in (1, 0)], E71)
    if idea == "vol_filter":
        return _grid({**b, "sub": "-"}, [{"filt": fl, "m": m, "trend": f} for fl in ("F1", "F2", "F3", "F4")
                                         for m in (1, 2, 3) for f in (1, 0)], E22_VOL)
    raise ValueError(idea)


def mains(idea):
    """The declared main (source) version(s) used at the gate, one per sub-rule judged separately."""
    e15 = {"H": 15, "k": 6.0, "R": 0.0}
    b = {"idea": idea, "side": 1}
    return {
        "ibs": [{**b, "sub": "long", "theta": 0.20, "trend": 0, "kind": "ibs", **e15}],
        "double7": [{**b, "sub": "-", "N": 7, "trend": 1, "kind": "src", **e15}],
        "three_day_hl": [{**b, "sub": s, "trend": 1, "kind": "ma5", **e15} for s in ("3DHL", "MDD")],
        "rsi25_tps": [{**b, "sub": "4a", "x": 25, "units": 2, "kind": "src", **e15},
                      {**b, "sub": "4b", "ladder": "1-1-2", "kind": "rsi", **e15}],
        "turnaround_tue": [{**b, "sub": "-", "d": 0.0, "filt_on": 0, "kind": "time", "H": 1, "k": 6.0, "R": 0.0}],
        "nr7": [{**b, "sub": "-", "N": 7, "trend": 0, "kind": "pdh", **e15}],
        "dip_ensemble": [{**b, "sub": "-", "m": 1, "trend": 1, "kind": "ma5", "H": 5, "k": 6.0, "R": 0.0}],
        "vol_filter": [{**b, "sub": "-", "filt": "F2", "m": 1, "trend": 1, "kind": "ma5", "H": 5, "k": 6.0, "R": 0.0}],
    }[idea]


def sub_key(p):
    """Gate unit: ideas 3 and 4 are judged per sub-rule; the IBS short family belongs to idea 1 as a whole."""
    return p["sub"] if p["idea"] in ("three_day_hl", "rsi25_tps") else "-"


def vname(p):
    return ",".join(f"{k}={v}" for k, v in p.items() if k != "idea")


# ------------------------------------------------------------------ simulator inputs
def entry_signal(F, p):
    i = p["idea"]
    if i == "ibs":
        th = _lt(F["ibs"], p["theta"]) if p["side"] == 1 else _gt(F["ibs"], p["theta"])
        return th & trend(F, p["trend"], p["side"])
    if i == "double7":
        return dc.lowest_close(F["c"], p["N"]) & trend(F, p["trend"])
    if i == "three_day_hl":
        return (pattern_3dhl(F) if p["sub"] == "3DHL" else pattern_mdd(F)) & trend(F, p["trend"])
    if i == "rsi25_tps":
        if p["sub"] == "4a":
            return _lt(F["rsi4"], p["x"]) & trend(F, 1)
        r = _lt(F["rsi2"], 25)
        return r & np.r_[False, r[:-1]] & trend(F, 1)
    if i == "turnaround_tue":
        return monday_drop(F, p["d"], p["filt_on"])
    if i == "nr7":
        return nr(F, p["N"]) & trend(F, p["trend"])
    if i == "dip_ensemble":
        return (ensemble_count(F) >= p["m"]) & trend(F, p["trend"])
    if i == "vol_filter":
        return (ensemble_count(F) >= p["m"]) & trend(F, p["trend"]) & vol_filter(F, p["filt"])
    raise ValueError(i)


def build(F, p):
    out = {"entry": entry_signal(F, p), "exitc": exit_cond(F, p["kind"], p["side"], p), "add_mode": 0,
           "add_sig": None, "ladder": None}
    if p["idea"] == "rsi25_tps":
        if p["sub"] == "4a" and p["units"] == 2:
            out.update(add_mode=1, add_sig=_lt(F["rsi4"], p["x"] - 5), ladder=[1.0])
        elif p["sub"] == "4b":
            out.update(add_mode=2, ladder=[1.0] if p["ladder"] == "1-1" else [1.0, 2.0])
    return out


def run_version(F, p, path=None, touch=False, built=None):
    b = build(F, p) if built is None else built
    kw = path or {}
    return dc.simulate(F["o"], F["h"], F["l"], F["c"], F["atr"], b["entry"], b["exitc"], H=p["H"], k=p["k"], R=p["R"],
                       side=p["side"], touch=touch, add_mode=b["add_mode"], add_sig=b["add_sig"], ladder=b["ladder"], **kw)


def grid_df(vs):
    """Versions as a table with every ordered/categorical column present (missing = NaN / '-')."""
    df = pd.DataFrame(vs)
    for col in ORDERED:
        if col not in df:
            df[col] = np.nan
    for col in CATEGORICAL:
        if col not in df:
            df[col] = "-"
    df["ladder"] = df["ladder"].map({"1-1": 0, "1-1-2": 1}) if df["ladder"].dtype == object else df["ladder"]
    df["filt_on"] = df["filt_on"].astype(float)
    return df
