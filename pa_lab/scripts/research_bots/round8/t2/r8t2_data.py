"""Round 8 tester t2: the gold-day minute grid (18:00 NY previous evening -> 17:59 NY, 1440 slots a day).

Gold day d is labelled by the New York date it ends (CME / OANDA daily candle). Slot 0 = 18:00 NY the evening
before, slot 1439 = 17:59 NY. Missing minutes are filled flat at the last close (valid = False). The flat arrays
(index = day * 1440 + slot) are in time order, so a trade can run across days (night holds).
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NY = "America/New_York"
LDN = "Europe/London"
W = 1440
HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
SCRATCH = Path("/tmp/claude-0/s/721108676186/scratchpad/r8t2")
GAP_MIN = 5 * 1440


def build_grid(m: pd.DataFrame, tick: float | None = None) -> dict:
    """tick=None keeps the feed's precision (addendum 2026-12-24: rounding to 0.10 made fake stop touches)."""
    ts = pd.DatetimeIndex(m.ts_event)
    if ts.tz is None:
        ts = ts.tz_localize("UTC")
    loc = ts.tz_convert(NY).tz_localize(None)
    sh = loc + pd.Timedelta(hours=6)
    lab = sh.normalize()
    keep = np.asarray(lab.day_of_week < 5)
    off = np.asarray(sh.hour * 60 + sh.minute)[keep]
    labk = lab[keep]
    days = np.unique(labk.values.astype("datetime64[D]"))
    di = np.searchsorted(days, labk.values.astype("datetime64[D]"))
    idx = di * W + off
    n = len(days) * W
    out = {}
    for c in ("open", "high", "low", "close"):
        a = np.full(n, np.nan)
        x = m[c].to_numpy(float)[keep]
        a[idx] = np.round(x / tick) * tick if tick else x
        out[c] = a
    valid = np.zeros(n, bool)
    valid[idx] = True
    cf = pd.Series(out["close"]).ffill().bfill().to_numpy().copy()
    if np.isnan(cf).all():
        raise ValueError("no bars")
    first_open = out["open"][idx.min()]
    cf[: idx.min()] = first_open
    O = np.where(valid, out["open"], cf)
    H = np.where(valid, out["high"], cf)
    L = np.where(valid, out["low"], cf)
    C = np.where(valid, out["close"], cf)
    # gap flag: first real bar after a gap in real time longer than 5 days
    utc_min = (ts.asi8 // 60_000_000_000)[keep]
    order = np.argsort(utc_min)
    um, ix = utc_min[order], idx[order]
    gap = np.zeros(n, bool)
    big = np.flatnonzero(np.diff(um) > GAP_MIN) + 1
    gap[ix[big]] = True
    G = {"days": days, "nd": len(days), "O": O, "H": H, "L": L, "C": C, "valid": valid, "gap": gap,
         "cum": np.r_[0, np.cumsum(valid)]}
    _day_stats(G)
    return G


def _day_stats(G):
    nd = G["nd"]
    v = G["valid"].reshape(nd, W)
    H = np.where(v, G["H"].reshape(nd, W), -np.inf).max(axis=1)
    L = np.where(v, G["L"].reshape(nd, W), np.inf).min(axis=1)
    has = v.any(axis=1)
    lastpos = np.where(has, W - 1 - np.argmax(v[:, ::-1], axis=1), 0)
    C = G["C"].reshape(nd, W)[np.arange(nd), lastpos]
    H[~has] = np.nan; L[~has] = np.nan; C = np.where(has, C, np.nan)
    pc = np.r_[np.nan, C[:-1]]
    tr = np.fmax(H, pc) - np.fmin(L, pc)
    tr[~has] = np.nan
    G["dH"], G["dL"], G["dC"], G["dn"] = H, L, C, v.sum(axis=1)
    G["atr_prev"] = pd.Series(tr).rolling(14, min_periods=14).mean().shift(1).to_numpy()


def ny_slot(hhmm: str) -> int:
    h, mi = (int(x) for x in hhmm.split(":"))
    t = h * 60 + mi
    return t - 1080 if t >= 1080 else t + 360


def clock_idx(G, hhmm: str, tz: str = NY) -> np.ndarray:
    """Flat index of the bar labelled hh:mm (local time in tz) on each gold day; -1 if it falls outside that day.
    For New York times >= 18:00 the bar is on the evening before the label date."""
    nd = G["nd"]
    if tz == NY:
        return np.arange(nd) * W + ny_slot(hhmm)
    h, mi = (int(x) for x in hhmm.split(":"))
    d = pd.DatetimeIndex(G["days"].astype("datetime64[ns]"))
    st = (d + pd.Timedelta(hours=h, minutes=mi)).tz_localize(tz, nonexistent="shift_forward", ambiguous=False)
    sh = st.tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=6)
    ok = sh.normalize().values.astype("datetime64[D]") == G["days"]
    slot = np.asarray(sh.hour * 60 + sh.minute)
    return np.where(ok, np.arange(nd) * W + slot, -1)


def frac_real(G, i0, i1):
    """Share of real minutes in bars i0..i1 inclusive (arrays)."""
    i0 = np.asarray(i0); i1 = np.asarray(i1)
    c = G["cum"]
    n = np.maximum(i1 - i0 + 1, 1)
    return (c[np.clip(i1 + 1, 0, len(c) - 1)] - c[np.clip(i0, 0, len(c) - 1)]) / n


def real_at(G, idx, ahead: int = 5):
    """idx itself if that bar is real, else the first real bar within the next `ahead` bars, else -1."""
    idx = np.asarray(idx, np.int64)
    v = G["valid"]
    out = np.full(len(idx), -1, np.int64)
    for k in range(ahead + 1):
        j = idx + k
        okj = (idx >= 0) & (j < len(v))
        jj = np.where(okj, j, 0)
        hit = okj & v[jj] & (out < 0)
        out[hit] = j[hit]
    return out


def comex(G):
    """Per gold day: O (08:20 open), settle (13:29 close), session high/low 08:20-13:29, indices, coverage."""
    i0 = clock_idx(G, "08:20"); i1 = clock_idx(G, "13:29")
    nd = G["nd"]
    blk = np.arange(ny_slot("08:20"), ny_slot("13:29") + 1)
    rows = np.arange(nd)[:, None] * W + blk[None, :]
    hi = G["H"][rows].max(axis=1); lo = G["L"][rows].min(axis=1)
    return {"i0": i0, "i1": i1, "O": G["O"][i0], "S": G["C"][i1], "H": hi, "L": lo,
            "cov": frac_real(G, i0, i1), "real_open": G["valid"][i0]}


def day_ord(G):
    """Date ordinals of the gold days (for lab_checks periods)."""
    return np.array([pd.Timestamp(d).toordinal() for d in G["days"]])


def load_gold_grid(cache: Path | None = None) -> dict:
    """The real gold grid (pickled in the scratch folder after the first build)."""
    cache = Path(cache or SCRATCH / "gold_grid.pkl")
    if cache.exists():
        with open(cache, "rb") as f:
            return pickle.load(f)
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8"))
    import r8_markets as rm
    m = rm.load_minutes("GOLD")
    G = build_grid(m)
    cache.parent.mkdir(parents=True, exist_ok=True)
    with open(cache, "wb") as f:
        pickle.dump(G, f)
    return G
