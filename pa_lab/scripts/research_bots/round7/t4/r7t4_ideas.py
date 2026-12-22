"""R7-T4 idea builders: features of the daily bars and, per version, the simulator inputs
(results/research_bots/round7/t4/<idea>/DECLARATION.md)."""
import itertools

import numpy as np
import pandas as pd

IDEAS = ["washout_thrust", "weekly_flush", "bear_rally_fade", "weekly_or", "ibs_pension"]
POOLED = {"washout_thrust", "weekly_flush", "bear_rally_fade", "ibs_pension"}
GRID = {
    "washout_thrust": {"N": [5, 10], "z": [1.5, 2.0], "H": [5, 10], "stop": ["S1", "S2"], "T": [2, 3, 0]},
    "weekly_flush": {"theta": [0.15, 0.25], "z": [0.0, 1.0], "exit": ["MID", "SMA5"], "stop": ["3ATR", "none"],
                     "T": [2, 0]},
    "bear_rally_fade": {"R": ["R1", "R2"], "q": [0.8, 0.9], "exit": ["SMA5", "2C"], "k": [2, 3], "T": [2, 0]},
    "weekly_or": {"stop": ["M1", "M2"], "m": [1.0, 1.5, 2.0, 0.0], "sides": ["TREND", "BOTH"]},
}
ORDERED = {"washout_thrust": ["N", "z", "H", "T"], "weekly_flush": ["theta", "z", "T"],
           "bear_rally_fade": ["q", "k", "T"], "weekly_or": ["m"], "ibs_pension": ["s", "k"]}
CATEGORICAL = {"washout_thrust": ["stop"], "weekly_flush": ["exit", "stop"], "bear_rally_fade": ["R", "exit"],
               "weekly_or": ["stop", "sides"], "ibs_pension": ["mode"]}
MAIN = {"washout_thrust": {"idea": "washout_thrust", "N": 10, "z": 1.5, "H": 10, "stop": "S2", "T": 0},
        "weekly_flush": {"idea": "weekly_flush", "theta": 0.25, "z": 0.0, "exit": "MID", "stop": "3ATR", "T": 0},
        "bear_rally_fade": {"idea": "bear_rally_fade", "R": "R1", "q": 0.8, "exit": "SMA5", "k": 2, "T": 0},
        "weekly_or": {"idea": "weekly_or", "stop": "M1", "m": 1.5, "sides": "TREND"},
        "ibs_pension": {"idea": "ibs_pension", "mode": "FILTER", "s": 0.0, "k": 6}}
GRID_SIZE = {"washout_thrust": 48, "weekly_flush": 32, "bear_rally_fade": 32, "weekly_or": 16, "ibs_pension": 8}


def versions(idea):
    if idea == "ibs_pension":
        vs = [{"idea": idea, "mode": "FILTER", "s": s, "k": k} for s in (0.0, 0.5, 1.0) for k in (3, 6)]
        return vs + [{"idea": idea, "mode": "SIZE2", "s": 0.0, "k": k} for k in (3, 6)]
    g = GRID[idea]
    return [{"idea": idea, **dict(zip(g, combo))} for combo in itertools.product(*g.values())]


def vname(p):
    return "|".join(f"{k}={v}" for k, v in p.items() if k != "idea")


def candidates(idea):
    """Versions the pick may choose (weekly_or: TREND only; BOTH is the control)."""
    vs = versions(idea)
    return [p for p in vs if not (idea == "weekly_or" and p["sides"] == "BOTH")]


def grid_df(idea, vs):
    """Settings table with 'none' targets / Friday exits ranked last on their ordered axis."""
    g = pd.DataFrame([{k: v for k, v in p.items() if k != "idea"} for p in vs])
    for col in ("T", "m"):
        if col in g:
            g[col] = g[col].replace(0, 99).replace(0.0, 99.0)
    return g


# ------------------------------------------------------------------ indicators
def sma(c, n):
    return pd.Series(np.asarray(c, float)).rolling(n, min_periods=n).mean().to_numpy()


def atr(h, l, c, n=14):
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    tr = np.full(len(c), np.nan)
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()


def ibs(h, l, c):
    rng = np.asarray(h, float) - np.asarray(l, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(rng > 0, (np.asarray(c, float) - np.asarray(l, float)) / np.where(rng > 0, rng, 1), np.nan)


def returns(c):
    c = np.asarray(c, float)
    return np.r_[np.nan, c[1:] / c[:-1] - 1]


def sigma_prior(c, n=20):
    """St. dev. of the n daily returns BEFORE today."""
    return pd.Series(returns(c)).rolling(n, min_periods=n).std().shift(1).to_numpy()


def washout_recent(c, n_low, N):
    """A close at the lowest close of its own n_low sessions happened in the N sessions before today."""
    s = pd.Series(np.asarray(c, float))
    low = (s <= s.rolling(n_low, min_periods=n_low).min()).astype(float)
    return (low.shift(1).rolling(N, min_periods=1).max() > 0).to_numpy()


def week_fields(d):
    dates = pd.to_datetime(d.date)
    iso = dates.dt.isocalendar()
    key = (iso.year.astype(int) * 100 + iso.week.astype(int)).to_numpy()
    n = len(key)
    first = np.r_[True, key[1:] != key[:-1]]
    last = np.r_[key[1:] != key[:-1], True]
    grp = np.cumsum(first) - 1
    h, l, c = (d[x].to_numpy(float) for x in ("high", "low", "close"))
    hs, ls_ = pd.Series(h), pd.Series(l)
    wh = hs.groupby(grp).cummax().to_numpy(); wl = ls_.groupby(grp).cummin().to_numpy()
    pos = pd.Series(np.ones(n)).groupby(grp).cumsum().to_numpy()
    size = np.bincount(grp)[grp]
    left = (size - pos).astype(np.int64)
    wclose = c[last]                                      # close of each week (index = week number)
    prevclose = np.r_[np.nan, wclose[:-1]][grp]
    wret = c / prevclose - 1
    wr = pd.Series(np.r_[np.nan, wclose[1:] / wclose[:-1] - 1])
    wsd = wr.rolling(26, min_periods=26).std().shift(1).to_numpy()[grp]
    with np.errstate(invalid="ignore", divide="ignore"):
        wibs = np.where(wh > wl, (c - wl) / np.where(wh > wl, wh - wl, 1), np.nan)
    return {"first": first, "last": last, "left": left, "wtd_high": wh, "wtd_low": wl, "wibs": wibs,
            "wret": wret, "wsd26": wsd, "week": grp}


def compass(c):
    c = pd.Series(np.asarray(c, float))
    return np.mean([np.sign((c / c.shift(n) - 1).to_numpy()) for n in (21, 63, 252)], axis=0)


def pension_signal(rs, rb, deltas=(0.005, 0.01, 0.015, 0.02)):
    """Mean over threshold copies of (w - 0.60), each copy reset to 0.60 after a day with |w - 0.60| >= delta."""
    rs = np.nan_to_num(np.asarray(rs, float)); rb = np.nan_to_num(np.asarray(rb, float))
    out = np.zeros(len(rs))
    for dl in deltas:
        w = 0.6
        for t in range(len(rs)):
            w = w * (1 + rs[t]) / (w * (1 + rs[t]) + (1 - w) * (1 + rb[t]))
            dev = w - 0.6
            out[t] += dev / len(deltas)
            if abs(dev) >= dl - 1e-12:
                w = 0.6
    return out


def gap_force(dates):
    d = pd.to_datetime(pd.Series(dates)).to_numpy()
    gap = np.r_[(d[1:] - d[:-1]) / np.timedelta64(1, "D") > 5, False]
    return gap


def features(d, iv=None, rs=None, rb=None):
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    n = len(c)
    F = {"n": n, "o": o, "h": h, "l": l, "c": c, "date": pd.to_datetime(d.date).to_numpy(),
         "atr": atr(h, l, c), "ibs": ibs(h, l, c), "sma5": sma(c, 5), "sma200": sma(c, 200), "ret": returns(c),
         "sig20": sigma_prior(c, 20), "gap": gap_force(d.date), "compass": compass(c)}
    F.update({f"wo{N}": washout_recent(c, 20, N) for N in (5, 10)})
    F["W"] = week_fields(d)
    if iv is not None:
        s = pd.Series(np.asarray(iv, float))
        F["iv_prev"] = s.shift(1).to_numpy()
        F["iv_med"] = s.shift(2).rolling(252, min_periods=252).median().to_numpy()
    if rs is not None and rb is not None:
        F["psig"] = pension_signal(rs, rb)
    return F


# ------------------------------------------------------------------ versions -> simulator inputs
def _nan(n):
    return np.full(n, np.nan)


def thrust_flag(F, z):
    with np.errstate(invalid="ignore"):
        return (F["ret"] >= z * F["sig20"]) & (F["ibs"] >= 0.7)


def build(F, p, mask=None):
    n = F["n"]; c, h, l, a = F["c"], F["h"], F["l"], F["atr"]
    ok = np.isfinite(a) & (a > 0)
    if mask is not None:
        ok = ok & np.asarray(mask, bool)
    out = {"force": F["gap"].copy(), "H": 10}
    idea = p["idea"]
    with np.errstate(invalid="ignore"):
        if idea == "washout_thrust":
            s = F[f"wo{p['N']}"] & thrust_flag(F, p["z"]) & ok
            out["setup"] = s.astype(np.int8)
            if p["stop"] == "S1":
                out["xl"] = l.copy()
            else:
                out["sl"] = l - 0.5 * a
            out["tl"] = c + p["T"] * a if p["T"] else _nan(n)
            out["H"] = p["H"]
        elif idea == "weekly_flush":
            W = F["W"]
            s = W["last"] & (W["wibs"] < p["theta"]) & ok
            if p["z"] > 0:
                s = s & (W["wret"] <= -p["z"] * W["wsd26"])
            out["setup"] = s.astype(np.int8)
            if p["exit"] == "MID":
                out["ul"] = (W["wtd_high"] + W["wtd_low"]) / 2
            else:
                out["exl"] = c > F["sma5"]
            out["sl"] = c - 3 * a if p["stop"] == "3ATR" else _nan(n)
            out["tl"] = c + p["T"] * a if p["T"] else _nan(n)
            out["H"] = 10
        elif idea == "bear_rally_fade":
            reg = c < F["sma200"]
            if p["R"] == "R2":
                reg = reg & (F["iv_prev"] > F["iv_med"])
            s = reg & (F["ibs"] >= p["q"]) & (F["ret"] >= 1.0 * F["sig20"]) & ok
            out["setup"] = -s.astype(np.int8)
            if p["exit"] == "SMA5":
                out["exs"] = c < F["sma5"]; out["H"] = 5
            else:
                out["H"] = 2
            out["ss"] = c + p["k"] * a
            out["ts"] = c - p["T"] * a if p["T"] else _nan(n)
        elif idea == "weekly_or":
            W = F["W"]; cp = F["compass"]
            base = W["first"] & (W["left"] >= 1) & np.isfinite(cp) & ok
            if p["sides"] == "TREND":
                st = np.where(base & (cp > 0), 1, np.where(base & (cp < 0), -1, 0))
            else:
                st = np.where(base, 2, 0)
            out["setup"] = st.astype(np.int8)
            out["etype"] = np.ones(n, np.int8)
            rng = h - l
            out["el"] = h + 0.1 * a; out["es"] = l - 0.1 * a
            out["valid"] = W["left"].astype(np.int64)
            if p["stop"] == "M1":
                out["sl"] = (h + l) / 2; out["ss"] = (h + l) / 2
            else:
                out["sl"] = l.copy(); out["ss"] = h.copy()
            if p["m"]:
                out["tl"] = out["el"] + p["m"] * rng; out["ts"] = out["es"] - p["m"] * rng
            out["force"] = out["force"] | W["last"]
            out["H"] = 10
        elif idea == "ibs_pension":
            base = (F["ibs"] < 0.2) & ok
            ps = F["psig"]
            if p["mode"] == "FILTER":
                s = base & (ps <= -p["s"] / 100.0 + 1e-15)
            elif p["mode"] == "SIZE2":
                s = base
                out["units"] = np.where(ps <= 1e-15, 2.0, 1.0)
            else:                                   # PLAIN baseline (round-3 IBS rule)
                s = base
            out["setup"] = s.astype(np.int8)
            out["exl"] = c > F["sma5"]
            out["sl"] = c - p["k"] * a
            out["H"] = 15
        else:
            raise ValueError(idea)
    return out


def plain_ibs():
    return {"idea": "ibs_pension", "mode": "PLAIN", "s": 0.0, "k": 6}
