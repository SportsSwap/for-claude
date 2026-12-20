"""R6-T1a data: Yahoo gate bars, VIX/VIX3M/VXN (cut at 2025-12-31), stage-2 Dukascopy daily bars + minute path
(round-3 cache, read under unlock('final_test'), CUT at 2025-12-31), metrics, dollars, TRIALS logging."""
import csv
import datetime as dt
import io
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
R3 = HERE.parents[1] / "round3" / "d1_dip"
for p in (HERE, R3, LAB / "scripts", LAB):
    sys.path.insert(0, str(p))
import d1lib as r3lib  # noqa: E402
import d1minute as r3min  # noqa: E402
import lab_checks as lc  # noqa: E402
import r6t1a_ideas as ri  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round6" / "t1a"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO = LAB / "data" / "yahoo"
END = pd.Timestamp("2025-12-31")
BOT = "R6-T1a"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r6t1a")
MARKET = {"NQ": {"yahoo": "^NDX", "pts": 1.12, "usd": 2.0, "iv": ("^VXN", "^VIX"), "name": "MNQ"},
          "ES": {"yahoo": "^GSPC", "pts": 0.75, "usd": 5.0, "iv": ("^VIX",), "name": "MES"}}
PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01")]


def load_vol(sym):
    v = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    v = v[v.date <= END].dropna(subset=["close"])
    return v[["date", "open", "high", "low", "close"]].reset_index(drop=True)


def iv_closes(dates, names):
    """Same-day implied-vol closes on the index dates (VXN where it exists, else VIX), only values <= END."""
    out = pd.Series(np.nan, index=pd.DatetimeIndex(dates))
    for nm in names:
        v = load_vol(nm).set_index("date")["close"]
        al = v.reindex(out.index.union(v.index)).ffill().reindex(out.index)
        al[al.index < v.index[0]] = np.nan
        out = out.fillna(al)
    return out.to_numpy()


def vols():
    return {"vix": load_vol("^VIX"), "vix3m": load_vol("^VIX3M")}


def feats(d, mk, V):
    return ri.features(d, vix=V["vix"], vix3m=V["vix3m"], iv=iv_closes(d.date, MARKET[mk]["iv"]))


def flat_vix_years(V):
    v = V["vix"]
    flat = (v.open == v.high) & (v.high == v.low) & (v.low == v.close)
    s = flat.groupby(v.date.dt.year).mean()
    return {int(y): float(x) for y, x in s.items()}


# ------------------------------------------------------------------ stage 2 data
def _oidx(d, P, nw):
    """Path index of each day's 09:30 bar (warm-up days: their own bar)."""
    seg = P["seg"]; n = len(d)
    out = seg[:-1].copy()
    ts = P["ts"][seg[nw]:seg[n]]
    loc = pd.to_datetime(ts).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    day = loc.normalize().to_numpy(); mod = (loc.hour * 60 + loc.minute).to_numpy()
    barday = np.repeat(np.arange(nw, n), np.diff(seg[nw:n + 1]))
    ok = (mod >= 570) & (day == d.date.to_numpy()[barday])
    cand = np.flatnonzero(ok)
    first = pd.Series(cand + seg[nw]).groupby(barday[cand]).min()
    out[first.index.to_numpy()] = first.to_numpy()
    return out


def prep(mk):
    """Round-3 cached regular-hours bars + minute path, cut at END; cached in SCR (read under unlock)."""
    from lab.guard import unlock
    SCR.mkdir(parents=True, exist_ok=True)
    f = SCR / f"prep_{mk}.pkl"
    with unlock("final_test"):
        if f.exists():
            with open(f, "rb") as fh:
                return pickle.load(fh)
        with open(r3min.MY_CACHE / f"prep_{mk}.pkl", "rb") as fh:
            d, P, nw = pickle.load(fh)
    keep = int((d.date <= END).sum())
    d = d.iloc[:keep].reset_index(drop=True)
    last = int(P["seg"][keep])
    P = {k: (v[:keep + 1] if k == "seg" else v[:last]) for k, v in P.items()}
    P["oidx"] = _oidx(d, P, nw)
    out = (d, P, nw)
    with open(f, "wb") as fh:
        pickle.dump(out, fh)
    return out


class Mkt:
    def __init__(self, mk, V):
        self.mk = mk
        self.d, self.P, self.nw = prep(mk)
        assert self.d.date.iloc[-1] <= END and len(self.P["po"]) == self.P["seg"][-1]
        self.F = feats(self.d, mk, V)
        self.path = {k: self.P[k] for k in ("po", "ph", "pl", "seg", "oidx")}
        self.lab = np.arange(len(self.d)) >= self.nw
        dates = self.d.date
        self.pmask = {p: self.lab & (dates >= a).to_numpy() & (dates < b).to_numpy() for p, a, b in PERIODS}
        self.pmask["all"] = self.lab.copy()
        self.pts, self.usd = MARKET[mk]["pts"], MARKET[mk]["usd"]


# ------------------------------------------------------------------ pnl helpers
def net_pct(tr, pts_cost=0.0, pct_cost=0.0):
    if not len(tr):
        return np.zeros(0)
    return ((tr.pts.to_numpy(float) - pct_cost * tr.sum_px_in.to_numpy(float) - pts_cost * tr.units.to_numpy(float))
            / tr.px_in.to_numpy(float) * 100.0)


def book(tr, vals, n):
    out = np.zeros(n)
    if len(tr):
        np.add.at(out, tr.i_out.to_numpy(np.int64), vals)
    return out


def net_points(tr, pts):
    return tr.pts.to_numpy(float) - pts * tr.units.to_numpy(float)


dollar_report = r3lib.dollar_report
md = r3lib.md


def log_trials(rows):
    """rows: [(idea, version, window)] appended in ONE write."""
    buf = io.StringIO(); w = csv.writer(buf); today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())
