"""R6-T1a ideas 1-5 (daily dip family A): features, setups, declared version grids and simulator inputs.

Declarations: results/research_bots/round6/t1a/<idea>/DECLARATION.md and ../COMMON_RULES.md. A version is a dict;
build() turns it into r6t1a_core.simulate2 inputs. VIX values: PRIOR-day closes/opens and TODAY's open only.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
R3 = HERE.parents[1] / "round3" / "d1_dip"
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(R3))
import dipcore as dc  # noqa: E402  (round-3 indicators)
import d1ideas as r3  # noqa: E402  (round-3 features, ensemble, vol filter)
import r6t1a_core as rc  # noqa: E402

IDEAS = ["fear_curve", "vix_rsi", "stretch_limit", "reclaim_stop", "smash_day"]
POOLED = ("fear_curve", "vix_rsi", "stretch_limit")
ORDERED = {"fear_curve": ["g", "H", "k"], "vix_rsi": ["v", "s", "trend", "H", "k"],
           "stretch_limit": ["s", "f", "k"], "reclaim_stop": ["b", "vix"], "smash_day": ["N", "trend", "k"]}
CATEGORICAL = {"fear_curve": ["T", "exit"], "vix_rsi": ["sub", "idx", "R", "exit"], "stretch_limit": ["E", "exit"],
               "reclaim_stop": ["exit", "setup"], "smash_day": ["type", "exit"]}
TICK = 0.25


# ------------------------------------------------------------------ features
def _align(dates, v):
    """Close (carried forward over missing days), exact-date open and RSI(2) of closes, on the index dates."""
    idx = pd.DatetimeIndex(pd.to_datetime(dates))
    v = v.dropna(subset=["close"]).sort_values("date")
    s = v.set_index(pd.DatetimeIndex(pd.to_datetime(v["date"])))
    uni = idx.union(s.index)
    close = s["close"].reindex(uni).ffill().reindex(idx).to_numpy(float).copy()
    rsi = pd.Series(dc.rsi(s["close"].to_numpy(float), 2), index=s.index).reindex(uni).ffill().reindex(idx).to_numpy(float).copy()
    first = s.index[0]
    close[idx < first] = np.nan; rsi[idx < first] = np.nan
    opn = s["open"].reindex(idx).to_numpy(float) if "open" in s else np.full(len(idx), np.nan)
    return close, opn, rsi


def _prev(x):
    return np.r_[np.nan, np.asarray(x, float)[:-1]]


def features(d, vix=None, vix3m=None, iv=None):
    """Round-3 features (incl. ivp/ivsma10 from iv, the same-day implied-vol closes) plus VIX/VIX3M extras."""
    F = r3.features(d, iv=iv)
    n = F["n"]
    nanv = np.full(n, np.nan)
    if vix is not None:
        vc, vo, vr = _align(d["date"], vix)
        F["vix_c1"], F["vix_o1"], F["vix_o0"], F["vix_rsi1"] = _prev(vc), _prev(vo), vo, _prev(vr)
    else:
        F["vix_c1"] = F["vix_o1"] = F["vix_o0"] = F["vix_rsi1"] = nanv
    F["vix_sma10_1"] = pd.Series(F["vix_c1"]).rolling(10, min_periods=10).mean().to_numpy()
    if vix3m is not None and vix is not None:
        c3, _, _ = _align(d["date"], vix3m)
        with np.errstate(invalid="ignore", divide="ignore"):
            F["ts1"] = F["vix_c1"] / _prev(c3)
    else:
        F["ts1"] = nanv
    F["low7"] = dc.lowest_close(F["c"], 7)
    F["ens"] = r3.ensemble_count(F)
    return F


gt, lt = r3._gt, r3._lt


def smash_setup(F, typ, N):
    c, l = F["c"], F["l"]
    if typ == "hidden":
        return gt(c, F["pc"]) & lt(F["ibs"], 0.25)
    lowN = pd.Series(l).shift(1).rolling(int(N), min_periods=int(N)).min().to_numpy()
    naked = lt(c, lowN)
    if typ == "naked":
        return naked
    return naked | (gt(c, F["pc"]) & lt(F["ibs"], 0.25))


def stretch(F, s, key="ivp"):
    """Implied vol prior close >= (1 + s) x SMA10 of its prior closes (ivp/ivsma10 = round-3 VXN-or-VIX; vix = ^VIX)."""
    a, m = (F["ivp"], F["ivsma10"]) if key == "ivp" else (F["vix_c1"], F["vix_sma10_1"])
    ok = np.isfinite(a) & np.isfinite(m)
    with np.errstate(invalid="ignore"):
        return ok & (a >= (1 + s) * m - 1e-12)


# ------------------------------------------------------------------ versions
def _grid(base, entries, exits):
    return [{**base, **e, **x} for e in entries for x in exits]


def versions(idea):
    b = {"idea": idea}
    if idea == "fear_curve":
        ex = [{"exit": e, "H": H, "k": k} for e in ("ma5", "pdh", "cool") for H in (5, 10) for k in (6.0, 3.0)]
        return _grid(b, [{"g": g, "T": T} for g in (0.90, 0.95, 1.00, 1.05) for T in ("T1", "T2", "T3")], ex)
    if idea == "vix_rsi":
        ex = [{"exit": e, "H": H, "k": k} for e in ("rsi65", "ma5", "pdh") for H in (5, 10) for k in (6.0, 3.0)]
        a = _grid({**b, "sub": "2a"}, [{"v": v, "idx": ix, "trend": t} for v in (85, 90, 95) for ix in ("rsi30", "ibs20")
                                       for t in (0, 1)], ex)
        bb = _grid({**b, "sub": "2b"}, [{"s": s, "R": R} for s in (0.10, 0.15, 0.20) for R in ("R0", "R1", "R2", "R3")], ex)
        return a + bb
    if idea == "stretch_limit":
        ex = [{"exit": e, "k": k} for e in ("ma5", "pdh", "pdhL") for k in (6.0, 3.0)]
        v = _grid(b, [{"E": E, "s": s, "f": f} for E in ("E1", "E2") for s in (0.03, 0.05, 0.08) for f in (0.25, 0.5, 0.75)], ex)
        return v + _grid(b, [{"E": "E0", "s": s} for s in (0.03, 0.05, 0.08)], ex)
    if idea == "reclaim_stop":
        return [{**b, "b": bb, "vix": vx, "exit": e, "setup": st} for bb in (0.0, 0.25, 0.5) for vx in (0, 1)
                for e in ("ma5", "pdh", "1R", "1.5R") for st in ("ibs", "low7", "either")]
    if idea == "smash_day":
        setups = ([{"type": "naked", "N": N} for N in (1, 3, 5, 8)] + [{"type": "both", "N": N} for N in (1, 3, 5, 8)]
                  + [{"type": "hidden"}])
        ex = [{"exit": e, "k": k} for e in ("bailO", "bailC", "ma5", "t3") for k in (6.0, 3.0)]
        return _grid(b, [{**s, "trend": t} for s in setups for t in (0, 1)], ex)
    raise ValueError(idea)


def mains(idea):
    b = {"idea": idea}
    return {"fear_curve": [{**b, "g": 1.00, "T": "T1", "exit": "ma5", "H": 10, "k": 6.0}],
            "vix_rsi": [{**b, "sub": "2a", "v": 90, "idx": "rsi30", "trend": 1, "exit": "rsi65", "H": 10, "k": 6.0},
                        {**b, "sub": "2b", "s": 0.10, "R": "R1", "exit": "ma5", "H": 10, "k": 6.0}],
            "stretch_limit": [{**b, "E": "E1", "s": 0.05, "f": 0.5, "exit": "ma5", "k": 6.0}],
            "reclaim_stop": [{**b, "b": 0.25, "vix": 0, "exit": "ma5", "setup": "either"}],
            "smash_day": [{**b, "type": "naked", "N": 1, "trend": 0, "exit": "bailO", "k": 6.0}]}[idea]


def unit(p):
    """Gate / pick unit: vix_rsi is judged per sub-rule (2a, 2b)."""
    return p["sub"] if p["idea"] == "vix_rsi" else "-"


def vname(p):
    return ",".join(f"{k}={v}" for k, v in p.items() if k != "idea")


def grid_df(idea, vs=None):
    vs = versions(idea) if vs is None else vs
    df = pd.DataFrame(vs)
    for col in ORDERED[idea]:
        if col not in df:
            df[col] = np.nan
    for col in CATEGORICAL[idea]:
        if col not in df:
            df[col] = "-"
        df[col] = df[col].fillna("-")
    return df


# ------------------------------------------------------------------ simulator inputs
def setup_signal(F, p):
    i = p["idea"]
    if i == "fear_curve":
        trig = {"T1": lambda: lt(F["ibs"], 0.25), "T2": lambda: lt(F["ibs"], 0.35) & lt(F["c"], F["pc"]),
                "T3": lambda: lt(F["rsi2"], 15)}[p["T"]]()
        with np.errstate(invalid="ignore"):
            return trig & np.isfinite(F["ts1"]) & (F["ts1"] >= p["g"] - 1e-12)
    if i == "vix_rsi":
        if p["sub"] == "2a":
            ix = lt(F["rsi2"], 30) if p["idx"] == "rsi30" else lt(F["ibs"], 0.2)
            return gt(F["vix_rsi1"], p["v"]) & gt(F["vix_o0"], F["vix_c1"]) & ix & r3.trend(F, p["trend"])
        turn = {"R0": lambda: np.ones(F["n"], bool), "R1": lambda: lt(F["vix_c1"], F["vix_o1"]),
                "R2": lambda: lt(F["vix_o0"], F["vix_c1"]), "R3": lambda: gt(F["ibs"], 0.5)}[p["R"]]()
        return stretch(F, p["s"], "vix") & lt(F["rsi2"], 30) & turn
    if i == "stretch_limit":
        return (F["ens"] >= 1) & stretch(F, p["s"])
    if i == "reclaim_stop":
        s = {"ibs": lambda: lt(F["ibs"], 0.2), "low7": lambda: F["low7"],
             "either": lambda: lt(F["ibs"], 0.2) | F["low7"]}[p["setup"]]()
        return s & (stretch(F, 0.05) if p["vix"] else True)
    if i == "smash_day":
        return smash_setup(F, p["type"], p.get("N")) & r3.trend(F, p["trend"])
    raise ValueError(i)


def build(F, p):
    """Simulator inputs (everything but the price path)."""
    i, n = p["idea"], F["n"]
    c, a = F["c"], F["atr"]
    kw = {"k": p.get("k", 6.0), "stopmode": 0, "tgtmode": 0, "R": 0.0, "bail_c": False, "bail_o": False}
    op = np.full(n, np.nan); ot = 0
    ex = p.get("exit")
    if ex in ("ma5", "pdh", "pdhL"):
        exitc = gt(c, F["sma5"]) if ex == "ma5" else gt(c, F["ph"])
    elif ex == "cool":
        exitc = lt(F["ts1"], 0.92)
    elif ex == "rsi65":
        exitc = gt(F["rsi2"], 65)
    else:
        exitc = np.zeros(n, bool)
    H = p.get("H", 10)
    if i == "stretch_limit":
        H = 7
        ot = {"E0": 0, "E1": 1, "E2": 3}[p["E"]]
        if ot:
            op = c - p["f"] * a
        if ex == "pdhL":
            kw["tgtmode"] = 2
    elif i == "reclaim_stop":
        H = 5; ot = 2; op = c + p["b"] * a; kw["stopmode"] = 1
        if ex in ("1R", "1.5R"):
            kw["tgtmode"] = 1; kw["R"] = 1.0 if ex == "1R" else 1.5
    elif i == "smash_day":
        ot = 2; op = F["h"] + TICK
        H = 3 if ex == "t3" else 10
        kw["bail_o"] = ex == "bailO"; kw["bail_c"] = ex == "bailC"
    return {"setup": setup_signal(F, p), "otype": ot, "oprice": op, "exitc": exitc, "H": H, **kw}


def run_version(F, p, path=None, touch=False, built=None, setup=None):
    b = build(F, p) if built is None else built
    s = b["setup"] if setup is None else setup
    return rc.simulate2(F["o"], F["h"], F["l"], F["c"], F["atr"], s, b["otype"], b["oprice"], k=b["k"],
                        stopmode=b["stopmode"], tgtmode=b["tgtmode"], R=b["R"], exitc=b["exitc"], bail_c=b["bail_c"],
                        bail_o=b["bail_o"], H=b["H"], path=path, touch=touch)
