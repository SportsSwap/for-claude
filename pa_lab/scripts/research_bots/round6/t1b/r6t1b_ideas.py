"""R6-T1b ideas 6-12 (SHORTLIST): features, entry/exit rules and the declared version grids.

Declaration: results/research_bots/round6/t1b/DECLARATION.md. A version is a dict (idea + settings); build() turns it
into simulator inputs (entry, exitc, units, fb, k, H, intraday).
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6t1b_core as rc  # noqa: E402

IDEAS = ["vol_dip", "band_ibs", "mfi_guard", "vix_fix", "vote3", "noise_wash", "month_flow"]
SHORT = {"vol_dip": "6 Volume-confirmed dip", "band_ibs": "7 Lower band + IBS", "mfi_guard": "8 MFI-2 guarded",
         "vix_fix": "9 Williams VIX Fix dip", "vote3": "10 Three-index washout vote", "noise_wash": "11 Noise-band washout",
         "month_flow": "12 Month-end flow dip"}
ORDER = {"vol_dip": (["r", "H"], ["sig", "gate", "kind", "ctrl"]),
         "band_ibs": (["n_h", "n_r", "m", "theta", "H"], ["gate", "kind"]),
         "mfi_guard": (["x", "H"], ["R", "F"]),
         "vix_fix": (["H", "k"], ["ent", "ibsf", "kind"]),
         "vote3": (["V", "k"], ["size", "kind"]),
         "noise_wash": (["N", "z", "k"], ["vix", "kind"]),
         "month_flow": (["a_in", "k"], ["win", "kind"])}


def _lt(a, b):
    with np.errstate(invalid="ignore"):
        return np.nan_to_num(np.asarray(a, float) < b, nan=0).astype(bool) & np.isfinite(a)


def _gt(a, b):
    with np.errstate(invalid="ignore"):
        return np.nan_to_num(np.asarray(a, float) > b, nan=0).astype(bool) & np.isfinite(a) & np.isfinite(b)


# ------------------------------------------------------------------ features (completed bars only)
def features(d, A):
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    n = len(c)
    F = {"o": o, "h": h, "l": l, "c": c, "n": n, "date": pd.to_datetime(d["date"]).to_numpy(), "cal": A["cal"]}
    F["atr"], F["ibs"] = rc.atr(h, l, c, 14), rc.ibs(h, l, c)
    F["sma5"], F["sma200"] = rc.sma(c, 5), rc.sma(c, 200)
    F["rsi3"] = rc.rsi(c, 3)
    F["pc"], F["ph"] = np.r_[np.nan, c[:-1]], np.r_[np.nan, h[:-1]]
    F["rv20"] = rc.rv(c, 20)
    F["rv_q80"] = rc.prior_quantile(F["rv20"], 252, 0.8)
    ivp = np.asarray(A["ivp"], float)
    F["ivp"] = ivp
    s10 = pd.Series(ivp).rolling(10, min_periods=10).mean().to_numpy()
    F["f2"] = _gt(ivp, 1.05 * s10) | (np.isfinite(ivp) & np.isfinite(s10) & (ivp == 1.05 * s10))
    with np.errstate(invalid="ignore", divide="ignore"):
        F["vix_ratio"] = np.asarray(A["vixp"], float) / np.asarray(A["vix3mp"], float)
    F["mfi2"] = rc.mfi(A["etf_h"], A["etf_l"], A["etf_c"], A["etf_v"], 2)
    F["relvol"] = rc.rel_volume(A["etf_v"], 20)
    F["iwm_ibs"] = rc.ibs(A["iwm_h"], A["iwm_l"], A["iwm_c"])
    F["other_ibs"] = np.asarray(A["other_ibs"], float)
    F["votes"] = (_lt(F["ibs"], 0.25).astype(int) + _lt(F["other_ibs"], 0.25) + _lt(F["iwm_ibs"], 0.25)
                  + _lt(F["mfi2"], 20) + _lt(F["rsi3"], 20) + F["f2"].astype(int))
    w = rc.wvf(c, l, 22)
    F["spike"] = rc.wvf_spike(w)
    F["_cache"] = {}
    return F


def band(F, N):
    key = ("band", N)
    if key not in F["_cache"]:
        F["_cache"][key] = rc.cash_move_band(F["o"], F["c"], N)[1]
    return F["_cache"][key]


def window(F, win):
    key = ("win", win)
    if key not in F["_cache"]:
        w1, w2 = (int(x) for x in win.split("-"))
        F["_cache"][key] = rc.month_window(F["date"], F["cal"], w1, w2)
    return F["_cache"][key]


def lband(F, n_h, n_r, m):
    key = ("lb", n_h, n_r, m)
    if key not in F["_cache"]:
        F["_cache"][key] = rc.lower_band(F["h"], F["l"], n_h, n_r, m)
    return F["_cache"][key]


# ------------------------------------------------------------------ exits
def exit_cond(F, kind):
    if kind == "pdh":
        return _gt(F["c"], F["ph"])
    if kind == "ma5":
        return _gt(F["c"], F["sma5"])
    if kind == "ibs":
        return _gt(F["ibs"], 0.8)
    if kind in ("noise", "none"):
        return np.zeros(F["n"], bool)
    raise ValueError(kind)


# ------------------------------------------------------------------ grids
def _prod(idea, **axes):
    keys = list(axes)
    return [{"idea": idea, **dict(zip(keys, vals))} for vals in itertools.product(*axes.values())]


def versions(idea):
    if idea == "vol_dip":
        loud = _prod(idea, sig=["ibs0.2", "ibs0.3", "mfi"], r=[1.2, 1.5, 2.0], gate=["off", "F2"], ctrl=[0],
                     kind=["pdh", "ibs", "ma5"], H=[3, 5, 10], k=[6.0])
        quiet = _prod(idea, sig=["ibs0.2", "ibs0.3", "mfi"], r=[0.8], gate=["off", "F2"], ctrl=[1],
                      kind=["pdh", "ibs", "ma5"], H=[3, 5, 10], k=[6.0])
        return loud + quiet
    if idea == "band_ibs":
        return _prod(idea, n_h=[5, 10], n_r=[20, 25], m=[2.0, 2.5, 3.0], theta=[0.25, 0.3], gate=["off", "F2"],
                     kind=["pdh", "ibs"], H=[5, 10], k=[6.0])
    if idea == "mfi_guard":
        return _prod(idea, x=[5, 10, 15], R=["R0", "R1", "R2"], H=[5, 10], F=["F0", "F1", "F2k2.5", "F2k4"])
    if idea == "vix_fix":
        return _prod(idea, ent=["signal", "fade"], ibsf=["off", "ibs0.3"], kind=["ma5", "pdh", "ibs"], H=[5, 10],
                     k=[6.0, 3.0])
    if idea == "vote3":
        return _prod(idea, V=[3, 4, 5], size=["flat", "votes"], kind=["ma5", "pdh"], H=[7], k=[6.0, 3.0])
    if idea == "noise_wash":
        return _prod(idea, N=[14, 20], z=[1.0, 1.5, 2.0], vix=["off", "F2"], kind=["ma5", "noise"], H=[5],
                     k=[6.0, 3.0])
    if idea == "month_flow":
        return _prod(idea, win=["4-3", "3-2"], a_in=[0.3, 0.4, 0.5], kind=["ma5", "pdh"], H=[5], k=[6.0, 3.0])
    raise ValueError(idea)


def all_versions():
    return [p for i in IDEAS for p in versions(i)]


def main(idea):
    return {"vol_dip": {"idea": idea, "sig": "ibs0.3", "r": 1.5, "gate": "off", "ctrl": 0, "kind": "pdh", "H": 5, "k": 6.0},
            "band_ibs": {"idea": idea, "n_h": 10, "n_r": 25, "m": 2.5, "theta": 0.3, "gate": "off", "kind": "pdh",
                         "H": 10, "k": 6.0},
            "mfi_guard": {"idea": idea, "x": 10, "R": "R1", "H": 5, "F": "F1"},
            "vix_fix": {"idea": idea, "ent": "signal", "ibsf": "off", "kind": "ma5", "H": 5, "k": 6.0},
            "vote3": {"idea": idea, "V": 4, "size": "flat", "kind": "ma5", "H": 7, "k": 6.0},
            "noise_wash": {"idea": idea, "N": 20, "z": 1.5, "vix": "off", "kind": "ma5", "H": 5, "k": 6.0},
            "month_flow": {"idea": idea, "win": "4-3", "a_in": 0.4, "kind": "ma5", "H": 5, "k": 6.0}}[idea]


def vname(p):
    return ",".join(f"{k}={v}" for k, v in p.items() if k != "idea")


ROUND4_MFI = {"idea": "mfi_guard", "x": 10, "R": "R0", "H": 10, "F": "F0"}


# ------------------------------------------------------------------ simulator inputs
def entry_signal(F, p):
    i = p["idea"]
    if i == "vol_dip":
        if p["sig"] == "mfi":
            base = _lt(F["mfi2"], 10)
        else:
            base = (F["c"] < F["pc"]) & _lt(F["ibs"], float(p["sig"][3:]))
        vol = _lt(F["relvol"], 0.8) if p["ctrl"] else (np.isfinite(F["relvol"]) & ~_lt(F["relvol"], p["r"]))
        g = F["f2"] if p["gate"] == "F2" else True
        return base & vol & g
    if i == "band_ibs":
        lb = lband(F, p["n_h"], p["n_r"], p["m"])
        g = F["f2"] if p["gate"] == "F2" else True
        return _lt(F["c"] - lb, 0) & _lt(F["ibs"], p["theta"]) & g
    if i == "mfi_guard":
        e = _lt(F["mfi2"], p["x"])
        below = _lt(F["c"] - F["sma200"], 0)
        if p["R"] == "R1":
            e = e & ~(below & ~_lt(F["vix_ratio"], 1.0) & np.isfinite(F["vix_ratio"]))
        elif p["R"] == "R2":
            e = e & ~(below & _gt(F["rv20"], F["rv_q80"]))
        return e
    if i == "vix_fix":
        e = F["spike"] if p["ent"] == "signal" else rc.fade(F["spike"])
        return e & (_lt(F["ibs"], 0.3) if p["ibsf"] == "ibs0.3" else True)
    if i == "vote3":
        return F["votes"] >= p["V"]
    if i == "noise_wash":
        m = F["c"] / F["o"] - 1.0
        e = _lt(m + p["z"] * band(F, p["N"]), 1e-15) & _lt(F["ibs"], 0.35)
        e = e & np.isfinite(band(F, p["N"]))
        return e & (F["f2"] if p["vix"] == "F2" else True)
    if i == "month_flow":
        w = window(F, p["win"])
        return (w & _lt(F["ibs"], p["a_in"])) | (~w & _lt(F["ibs"], 0.2) & F["f2"])
    raise ValueError(i)


def build(F, p):
    n = F["n"]
    e = np.asarray(entry_signal(F, p), bool)
    if e.shape != (n,):
        e = np.broadcast_to(e, (n,)).copy()
    units = np.ones(n)
    fb, k = 0, float(p.get("k", 6.0))
    if p["idea"] == "mfi_guard":
        kind = "pdh"
        f = p["F"]
        k = 1000.0 if f in ("F0", "F1") else float(f[3:])
        fb = 2 if f == "F1" else 0
    else:
        kind = p["kind"]
    if p["idea"] == "vote3" and p["size"] == "votes":
        units = np.where(F["votes"] >= p["V"] + 2, 2.0, 1.0)
    return {"entry": e, "exitc": exit_cond(F, kind), "units": units, "fb": fb, "k": k, "H": int(p["H"]),
            "intraday": kind == "noise"}


def run(F, p, path=None, ix=None, mask=None, built=None, raw=False):
    """Trades of version p on features F; path = minute path dict; ix = (ix_at, ix_px) for noise exits;
    mask = days on which entries are allowed (the lab window)."""
    b = build(F, p) if built is None else built
    e = b["entry"] if mask is None else (b["entry"] & mask)
    kw = dict(path) if path is not None else {}
    if b["intraday"] and ix is not None and path is not None:
        kw.update(ix_at=ix[0], ix_px=ix[1])
    return rc.simulate(F["o"], F["h"], F["l"], F["c"], F["atr"], e, b["exitc"], H=b["H"], k=b["k"], fb=b["fb"],
                       units=b["units"], raw=raw, **kw)


# ------------------------------------------------------------------ baselines (round 3 D1 picks)
def baseline_entry(F, which):
    """B1 = round-3 'Dip buy + VIX stretch' pick entry (dip ensemble >= 1 AND F2); B2 = plain IBS < 0.2."""
    if which == "B2":
        return _lt(F["ibs"], 0.2)
    c = F["c"]
    s = pd.Series(c)
    low7 = (s <= s.rolling(7, min_periods=7).min()).to_numpy()
    h, l = F["h"], F["l"]
    p3 = np.zeros(F["n"], bool)
    p3[3:] = ((h[3:] < h[2:-1]) & (h[2:-1] < h[1:-2]) & (h[1:-2] < h[:-3])
              & (l[3:] < l[2:-1]) & (l[2:-1] < l[1:-2]) & (l[1:-2] < l[:-3]))
    p3 &= _lt(c - F["sma5"], 0)
    down = np.r_[False, c[1:] < c[:-1]].astype(int)
    cnt = pd.Series(down).rolling(5, min_periods=5).sum().to_numpy().copy(); cnt[:5] = np.nan
    mdd = _gt(cnt, 3.5) & _lt(c - F["sma5"], 0)
    r4 = rc.rsi(c, 4)
    ens = _lt(F["ibs"], 0.2) | low7 | p3 | mdd | _lt(r4, 25)
    return ens & F["f2"]


def baseline_build(F, which):
    return {"entry": baseline_entry(F, which), "exitc": exit_cond(F, "ma5"), "units": np.ones(F["n"]), "fb": 0,
            "k": 6.0, "H": 15, "intraday": False}
