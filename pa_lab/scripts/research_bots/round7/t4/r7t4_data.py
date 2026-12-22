"""R7-T4 data: Yahoo gate bars, VXN/VIX, SPY/IEF returns (all cut at 2025-12-31), stage-2 Dukascopy regular-hours
daily bars + minute path (round-3 cache, read under unlock('final_test'), CUT at 2025-12-31), TRIALS logging."""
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
import r7t4_ideas as ri  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round7" / "t4"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO = LAB / "data" / "yahoo"
END = pd.Timestamp("2025-12-31")
BOT = "R7-T4"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r7t4")
MARKET = {"NQ": {"yahoo": "^NDX", "pts": 1.12, "usd": 2.0, "iv": ("^VXN", "^VIX"), "name": "MNQ"},
          "ES": {"yahoo": "^GSPC", "pts": 0.75, "usd": 5.0, "iv": ("^VIX",), "name": "MES"}}
PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01")]
GATE_START = {"ibs_pension": pd.Timestamp("2002-08-01")}
GATE_FIRST, GATE_END = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")


def _yahoo(sym, col="close"):
    v = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    v = v[v.date <= END].dropna(subset=[col])
    return v.set_index("date")[col]


def aligned(dates, s):
    """Series s (by date) as of each of `dates` (last value on or before; NaN before s starts)."""
    idx = pd.DatetimeIndex(dates)
    al = s.reindex(idx.union(s.index)).ffill().reindex(idx)
    al[al.index < s.index[0]] = np.nan
    return al.to_numpy(float)


def iv_closes(dates, names):
    out = np.full(len(dates), np.nan)
    for nm in names:
        a = aligned(dates, _yahoo(nm))
        out = np.where(np.isnan(out), a, out)
    return out


def flow_returns(dates):
    """SPY and IEF adjusted-close returns compounded onto `dates` (0 where a leg has no history)."""
    out = []
    for sym in ("SPY", "IEF"):
        a = aligned(dates, _yahoo(sym, "adjclose"))
        r = np.r_[np.nan, a[1:] / a[:-1] - 1]
        out.append(np.nan_to_num(r))
    return out


def features(d, mk):
    rs, rb = flow_returns(d.date)
    return ri.features(d, iv=iv_closes(d.date, MARKET[mk]["iv"]), rs=rs, rb=rb)


def gate_bars(mk):
    d = r3lib.load_yahoo(MARKET[mk]["yahoo"], end=GATE_END)
    return d.reset_index(drop=True)


def prep(mk):
    """Round-3 cached regular-hours bars + minute path, cut at END (cached in SCR, read under unlock)."""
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
    out = (d, P, nw)
    with open(f, "wb") as fh:
        pickle.dump(out, fh)
    return out


class Mkt:
    def __init__(self, mk):
        self.mk = mk
        self.d, self.P, self.nw = prep(mk)
        assert self.d.date.iloc[-1] <= END and len(self.P["po"]) == self.P["seg"][-1]
        self.F = features(self.d, mk)
        self.path = {k: self.P[k] for k in ("po", "ph", "pl", "seg")}
        self.lab = np.arange(len(self.d)) >= self.nw
        dates = self.d.date
        self.pmask = {p: self.lab & (dates >= a).to_numpy() & (dates < b).to_numpy() for p, a, b in PERIODS}
        self.pmask["all"] = self.lab.copy()
        self.pts, self.usd = MARKET[mk]["pts"], MARKET[mk]["usd"]


def log_trials(rows):
    """rows: [(idea, version, window)] appended in ONE write."""
    buf = io.StringIO(); w = csv.writer(buf); today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())


md = r3lib.md
dollar_report = r3lib.dollar_report
