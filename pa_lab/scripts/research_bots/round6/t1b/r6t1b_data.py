"""R6-T1b data: Nasdaq / S&P 16:00 daily bars + minute path (round-3 D1 build, cut at 31 Dec 2025 on load), Yahoo side
data matched by date (ETF OHLCV, IWM, implied vol as the PRIOR close), the noise-exit check (idea 11), gate data.

Lab-window minutes are only read inside lab.guard.unlock("final_test") (env LAB_UNLOCK=final_test, logged).
"""
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
YAHOO = LAB / "data" / "yahoo"
LAST = pd.Timestamp("2025-12-31")          # the user, 2026-12-16: new strategies stop at 31 Dec 2025
CACHE = Path(os.environ.get("R6T1B_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r6t1b"))
D1 = LAB / "scripts" / "research_bots" / "round3" / "d1_dip"
NY = "America/New_York"
MARKET = {"NQ": {"yahoo": "^NDX", "etf": "QQQ", "iv": ("^VXN", "^VIX"), "pts": 1.12, "usd": 2.0, "other": "ES"},
          "ES": {"yahoo": "^GSPC", "etf": "SPY", "iv": ("^VIX",), "pts": 0.75, "usd": 5.0, "other": "NQ"}}


# ------------------------------------------------------------------ Yahoo
def yahoo(sym, adjusted=False, last=LAST):
    d = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    d = d[d.date <= last].dropna(subset=["open", "high", "low", "close"])
    d = d[(d.open > 0) & (d.close > 0)].reset_index(drop=True)
    f = (d.adjclose / d.close).to_numpy() if adjusted and "adjclose" in d else np.ones(len(d))
    out = pd.DataFrame({"date": d.date, "open": d.open * f, "high": d.high * f, "low": d.low * f, "close": d.close * f,
                        "volume": d.volume.to_numpy(float) if "volume" in d else np.nan})
    out["high"] = out[["open", "high", "close"]].max(axis=1); out["low"] = out[["open", "low", "close"]].min(axis=1)
    return out


def align(dates, df, cols):
    """Columns of df on the exact calendar dates (missing date -> NaN; nothing is carried forward)."""
    x = df.set_index(pd.DatetimeIndex(df.date).normalize())[cols]
    x = x[~x.index.duplicated()]
    return {c: x[c].reindex(pd.DatetimeIndex(dates).normalize()).to_numpy(float) for c in cols}


def prior_close(dates, names, last=LAST):
    """Close of the last date strictly BEFORE each date; the first name wins where it has a value."""
    t = pd.DataFrame({"date": pd.DatetimeIndex(dates).normalize()}).reset_index()
    out = np.full(len(t), np.nan)
    for nm in names:
        v = pd.read_csv(YAHOO / f"{nm}.csv", parse_dates=["date"])
        v = v[v.date <= last].dropna(subset=["close"])[["date", "close"]].sort_values("date")
        m = pd.merge_asof(t.sort_values("date"), v, on="date", allow_exact_matches=False).sort_values("index")
        val = m["close"].to_numpy(float).copy()
        # no value before the series starts
        val[t.date.to_numpy() <= v.date.iloc[0]] = np.nan
        out = np.where(np.isfinite(out), out, val)
    return out


def side_data(dates, mk, other_ibs=None):
    """Everything an idea needs besides the traded bars, on the traded dates."""
    m = MARKET[mk]
    etf = align(dates, yahoo(m["etf"], adjusted=True), ["high", "low", "close", "volume"])
    iwm = align(dates, yahoo("IWM"), ["high", "low", "close"])
    A = {"etf_h": etf["high"], "etf_l": etf["low"], "etf_c": etf["close"], "etf_v": etf["volume"],
         "iwm_h": iwm["high"], "iwm_l": iwm["low"], "iwm_c": iwm["close"],
         "ivp": prior_close(dates, m["iv"]), "vixp": prior_close(dates, ("^VIX",)), "vix3mp": prior_close(dates, ("^VIX3M",)),
         "cal": yahoo("SPY").date.to_numpy()}
    A["other_ibs"] = np.full(len(dates), np.nan) if other_ibs is None else np.asarray(other_ibs, float)
    return A


def ibs_on(dates, d):
    x = align(dates, d, ["high", "low", "close"])
    rng = x["high"] - x["low"]
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(rng > 0, (x["close"] - x["low"]) / np.where(rng > 0, rng, 1.0), np.nan)


# ------------------------------------------------------------------ lab window (Dukascopy minutes)
def _cut(d, P, nw):
    keep = int((d.date <= LAST).sum())
    d = d.iloc[:keep].reset_index(drop=True)
    seg = P["seg"][:keep + 1].copy()
    end = int(seg[-1])
    P = {k: (v[:end].copy() if k != "seg" else seg) for k, v in P.items()}
    return d, P, nw


def lab_market(mk):
    """(d, P, nw): 16:00 daily bars (Yahoo warm-up rows first, nw of them), minute path, cut at 31 Dec 2025."""
    f = CACHE / f"lab_{mk}.pkl"
    if f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    sys.path.insert(0, str(LAB)); sys.path.insert(0, str(D1))
    from lab.guard import unlock
    with unlock("final_test"):
        import stage2 as s2                     # round-3 D1 builder (its own cache, cut at 6 Nov 2026)
        d, P, nw = s2.prep(mk)
        d, P, nw = _cut(d, P, nw)               # nothing after 31 Dec 2025 is kept
    assert d.date.iloc[-1] <= LAST
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(f, "wb") as fh:
        pickle.dump((d, P, nw), fh)
    return d, P, nw


def noise_exit(d, P, nw):
    """Idea 11's intraday exit per day: first :00/:30 check 10:00-15:30 NY where the minute close is above the prior
    day's close AND above the running mean of that session's minute closes since 09:30. Returns (ix_at, ix_px)."""
    n = len(d)
    ix_at = np.full(n, -1, np.int64); ix_px = np.full(n, np.nan)
    ts = P["ts"]
    lab0 = int(P["seg"][nw])
    loc = pd.to_datetime(ts[lab0:], unit="ns").tz_localize("UTC").tz_convert(NY).tz_localize(None)
    day = loc.normalize()
    mod = (loc.hour * 60 + loc.minute).to_numpy()
    pc = P["pc"][lab0:]
    rth = (mod >= 570) & (mod < 960)
    df = pd.DataFrame({"g": lab0 + np.arange(len(pc)), "day": day, "mod": mod, "c": pc})[rth]
    df["twap"] = df.groupby("day")["c"].cumsum() / (df.groupby("day").cumcount() + 1)
    chk = df[np.isin(df["mod"].to_numpy(), np.arange(599, 930, 30))]
    pos = pd.Series(np.arange(n), index=pd.DatetimeIndex(d.date).normalize())
    i = pos.reindex(chk["day"]).to_numpy()
    ok = np.isfinite(i)
    chk = chk[ok]; i = i[ok].astype(np.int64)
    prev = np.r_[np.nan, d.close.to_numpy(float)][i]           # close of day i-1
    good = (chk["c"].to_numpy() > prev) & (chk["c"].to_numpy() > chk["twap"].to_numpy()) & (i >= nw)
    chk = chk[good]; i = i[good]
    # the check minute must lie inside day i's path segment (after day i-1's close)
    inseg = (chk["g"].to_numpy() >= P["seg"][i]) & (chk["g"].to_numpy() < P["seg"][i + 1])
    chk = chk[inseg]; i = i[inseg]
    first = ~pd.Series(i).duplicated().to_numpy()
    ix_at[i[first]] = chk["g"].to_numpy()[first]; ix_px[i[first]] = chk["c"].to_numpy()[first]
    return ix_at, ix_px


class Lab:
    """Both lab markets with side data; Nasdaq is the main market."""
    def __init__(self):
        self.M = {}
        raw = {mk: lab_market(mk) for mk in ("NQ", "ES")}
        for mk, (d, P, nw) in raw.items():
            od, _, _ = raw[MARKET[mk]["other"]]
            A = side_data(d.date, mk, other_ibs=ibs_on(d.date, od))
            ix_at, ix_px = noise_exit(d, P, nw)
            path = {"po": P["po"], "ph": P["ph"], "pl": P["pl"], "seg": P["seg"]}
            self.M[mk] = {"d": d, "A": A, "path": path, "nw": nw, "lab": np.arange(len(d)) >= nw,
                          "ix_at": ix_at, "ix_px": ix_px, **MARKET[mk]}


# ------------------------------------------------------------------ gate (Yahoo 1993-2012)
GATE_START, GATE_END = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")


def gate_market(mk, bars="index"):
    """Yahoo index daily bars to 30 Nov 2012 (earlier days only warm up), side data, trade mask from 4 Jan 1993.
    bars="etf": QQQ / SPY bars instead (real opens; information only, addendum 2026-12-20)."""
    d = yahoo(MARKET[mk]["yahoo"] if bars == "index" else MARKET[mk]["etf"], last=GATE_END)
    d = d[d.date >= GATE_START - pd.Timedelta(days=600)].reset_index(drop=True)
    od = yahoo(MARKET[MARKET[mk]["other"]]["yahoo"], last=GATE_END)
    A = side_data(d.date, mk, other_ibs=ibs_on(d.date, od))
    return {"d": d, "A": A, "path": None, "lab": (d.date >= GATE_START).to_numpy(), "ix_at": None, "ix_px": None,
            **MARKET[mk]}
