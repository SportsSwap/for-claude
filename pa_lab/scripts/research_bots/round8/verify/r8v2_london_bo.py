"""Verifier r8v2: independent re-implementation of round 8 t2 idea 8 pick (gold Asian range -> London breakout).

Written from DECLARATION.md / COMMON_DECLARATION.md only (not from the tester's engine):
  range = high/low of the real minute bars starting 01:05 .. 04:04 London (bars are start-stamped, so the last one
  closes at 04:05); skip the day if (hi-lo)/close(04:04 bar) > 1% or if fewer than 80% of the range minutes or of
  the 04:05-18:59 minutes are real. From the 04:05 bar a buy stop at hi and a sell stop at lo are live (entries on bars
  starting <= 18:58). Stop entry: fill at the open if the bar opens beyond the level, else at the level on a touch.
  Both levels touched inside one bar: the level nearer the open fills first ('near', declared) - 'far' variant too.
  Protective stop 1% of the entry price; on the entry bar only the stop is checked (fills at the stop if the bar's
  low/high reaches it); later bars: open beyond stop -> open, touch -> stop. Time exit at the close of the last real
  bar starting before 19:00 London. One position at a time; after a stop-out the other side's order is live from the
  next bar (one buy and one sell a day at most). Net % booked on the gold day (= London date) of the exit.
Sharpe = mean/sd of daily net % over all gold days (NY 18:00-17:00 labels, weekdays with bars) x sqrt(252).
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8"))
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r8v2")
RT = 0.324            # MGC round trip, points
USD = 10.0            # MGC $/pt
PERIODS = {"p1": ("2012-12-01", "2021-09-30"), "p2": ("2021-10-01", "2024-07-31"), "p3": ("2024-08-01", "2025-12-31")}


def load():
    f = SCR / "gold_min.pkl"
    if f.exists():
        return pd.read_pickle(f)
    import r8_markets as rm
    m = rm.load_minutes("GOLD")
    assert m.ts_event.max() < pd.Timestamp("2026-01-01 05:00", tz="UTC")
    SCR.mkdir(parents=True, exist_ok=True)
    m.to_pickle(f)
    return m


def prep(m):
    """Arrays: o,h,l,c, ldate (London date as int days), lmin (London minute of day), gold-day list."""
    ts = pd.DatetimeIndex(m.ts_event)
    ldn = ts.tz_convert("Europe/London").tz_localize(None)
    ny = ts.tz_convert("America/New_York").tz_localize(None)
    gd = (ny + pd.Timedelta(hours=6)).normalize()
    gdays = np.unique(gd[gd.day_of_week < 5].values.astype("datetime64[D]"))
    return {"o": m.open.to_numpy(float), "h": m.high.to_numpy(float), "l": m.low.to_numpy(float),
            "c": m.close.to_numpy(float), "ld": ldn.normalize().values.astype("datetime64[D]").astype(np.int64),
            "lm": np.asarray(ldn.hour * 60 + ldn.minute), "gdays": gdays,
            "ldow": np.asarray(ldn.day_of_week)}


def _hm(s):
    h, mi = s.split(":")
    return int(h) * 60 + int(mi)


def trades(A, r0="01:05", r1="04:05", xt="19:00", stop_pct=0.01, max_rng=0.01, both="near", two=True):
    o, h, l, c, ld, lm = A["o"], A["h"], A["l"], A["c"], A["ld"], A["lm"]
    r0, r1, xt = _hm(r0), _hm(r1), _hm(xt)
    bounds = np.flatnonzero(np.diff(ld)) + 1
    starts = np.r_[0, bounds]
    ends = np.r_[bounds, len(ld)]
    out = []
    nboth = 0
    for s, e in zip(starts, ends):
        if A["ldow"][s] >= 5:
            continue
        mm = lm[s:e]
        ri = np.flatnonzero((mm >= r0) & (mm < r1)) + s
        ti = np.flatnonzero((mm >= r1) & (mm < xt)) + s
        if len(ri) < 0.8 * (r1 - r0) or len(ti) < 0.8 * (xt - r1):
            continue
        hi, lo = h[ri].max(), l[ri].min()
        if not hi > lo or (hi - lo) / c[ri[-1]] > max_rng:
            continue
        canL = canS = True
        pos = 0
        k = 0
        n = len(ti)
        while k < n:
            j = ti[k]
            if pos == 0:
                if lm[j] > xt - 2 or not (canL or canS):
                    break
                sd = 0
                if canL and o[j] >= hi:
                    sd, ep = 1, o[j]
                elif canS and o[j] <= lo:
                    sd, ep = -1, o[j]
                else:
                    hl = canL and h[j] >= hi
                    hs = canS and l[j] <= lo
                    if hl and hs:
                        nboth += 1
                        nearL = (hi - o[j]) <= (o[j] - lo)
                        sd = 1 if (nearL if both == "near" else not nearL) else -1
                        ep = hi if sd == 1 else lo
                    elif hl:
                        sd, ep = 1, hi
                    elif hs:
                        sd, ep = -1, lo
                if sd == 0:
                    k += 1
                    continue
                st = ep * (1 - sd * stop_pct)
                ei = j
                pos = sd
                if sd == 1:
                    canL = False
                else:
                    canS = False
                # entry bar: stop only
                if (sd == 1 and l[j] <= st) or (sd == -1 and h[j] >= st):
                    out.append((ld[j], sd, ep, st, ei, j, 1))
                    pos = 0
                    if not two:
                        break
                k += 1
                continue
            # in a position
            sd = pos
            xp = None
            if sd == 1:
                if o[j] <= st:
                    xp = o[j]
                elif l[j] <= st:
                    xp = st
            else:
                if o[j] >= st:
                    xp = o[j]
                elif h[j] >= st:
                    xp = st
            if xp is not None:
                out.append((ld[j], sd, ep, xp, ei, j, 1))
                pos = 0
                if not two:
                    break
            k += 1
        if pos != 0:
            j = ti[-1]
            out.append((ld[j], pos, ep, c[j], ei, j, 0))
    T = pd.DataFrame(out, columns=["ld", "side", "ep", "xp", "ei", "xi", "stopx"])
    T["day"] = T.ld.astype("datetime64[D]")
    T["gross"] = T.side * (T.xp - T.ep)
    T.attrs["nboth"] = nboth
    return T


def daily(T, gdays, cost):
    net = (T.gross - cost) / T.ep
    s = pd.Series(0.0, index=pd.DatetimeIndex(gdays))
    g = net.groupby(pd.DatetimeIndex(T.day)).sum()
    missing = g.index.difference(s.index)
    assert len(missing) == 0, missing[:5]
    s.loc[g.index] += g.values
    return s


def sharpe(s):
    return float(s.mean() / s.std(ddof=1) * np.sqrt(252)) if s.std() > 0 else 0.0


def report(T, gdays, cost=RT):
    s = daily(T, gdays, cost)
    r = {}
    for p, (a, b) in PERIODS.items():
        k = (s.index >= a) & (s.index <= b)
        kt = (T.day >= a) & (T.day <= b)
        r[p] = {"sharpe": round(sharpe(s[k]), 2), "n": int(kt.sum()),
                "usd": round(float(((T.gross[kt] - cost) * USD).sum()), 0)}
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    r["all"] = {"sharpe": round(sharpe(s), 2), "n": len(T), "usd_year": round(float(((T.gross - cost) * USD).sum()) / yrs, 0),
                "usd_trade": round(float((T.gross - cost).mean() * USD), 2), "years": round(yrs, 2)}
    return r


def main():
    m = load()
    A = prep(m)
    with open(SCR / "prep.pkl", "wb") as f:
        pickle.dump(A, f)
    T = trades(A)
    T.to_pickle(SCR / "pick_trades.pkl")
    print("both-touch bars:", T.attrs["nboth"])
    print(report(T, A["gdays"]))


if __name__ == "__main__":
    main()
