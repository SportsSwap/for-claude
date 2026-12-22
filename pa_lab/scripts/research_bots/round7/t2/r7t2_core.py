"""R7-T2 shared code: extended (18:00-16:00) and regular-hours grids, joint NQ+ES slot shuffle, trade frames with
per-side order types (for the bad-fills cost), costs, daily pnl, metrics, dollar reports, trials log.

Declarations: results/research_bots/round7/t2/COMMON_DECLARATION.md and */DECLARATION.md.
Trade frame columns: day (ordinal), side (+1/-1), entry, exit, ebar, xbar (minute index in the grid used), risk
(points), et / xt (1 = stop or market order side, 0 = limit), qty (contracts), upt ($ per point), cpt (MAIN cost,
points a round trip per contract), ref ($ base for % pnl), tid (trade id; legs of a pair share it), mkt.
"""
import csv
import datetime as dt
import io
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round5" / "mnq",
          LAB / "scripts" / "research_bots" / "round6" / "t2"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import r5m_core as R5  # noqa: E402
import r6t2_core as C6  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round7" / "t2"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
SCR = Path(os.environ.get("R7T2_SCR", "/tmp/claude-0/s/721108676186/scratchpad/r7t2"))
R5CACHE = Path(os.environ.get("R5M_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r5m"))
BOT = "R7-T2"
NY = "America/New_York"
EXT = 1320            # 18:00 the evening before -> 15:59
RTH0 = 930            # column of 09:30 in the extended grid
RTH = 390
TICK = 0.25
BAD_EXTRA = 0.5       # 2 ticks per stop / market side
LAST_DAY = dt.date(2025, 12, 31).toordinal()
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")
MK = {"NQ": {"sym": "USATECHIDXUSD", "upt": 2.0, "main": 1.12, "vol": "^VXN", "yahoo": "^NDX", "name": "MNQ",
             "nano_upt": 0.2, "nano": 2.25},
      "ES": {"sym": "USA500IDXUSD", "upt": 5.0, "main": 0.75, "vol": "^VIX", "yahoo": "^GSPC", "name": "MES",
             "nano_upt": 0.5, "nano": 1.5}}
PCT = {"lo": 0.00005, "hi": 0.0002}


def d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


def all_bounds():
    return [("p1", d(2012, 12, 1), d(2021, 10, 1)), ("p2", d(2021, 10, 1), d(2024, 8, 1)),
            ("p3", d(2024, 8, 1), d(2026, 1, 1)), ("all", d(2012, 12, 1), d(2026, 1, 1))]


# ------------------------------------------------------------------ grids
def build_ext(m, days):
    """Extended grid for the given session days: column j = minute 18:00 + j (New York) of the evening before.
    Missing minutes are flat at the last close (leading gaps at the prior row's last close)."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    m = m[ts < CUT]
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
    sh = loc + np.timedelta64(6, "h")
    sday = sh.astype("datetime64[D]")
    off = ((sh - sday) // np.timedelta64(1, "m")).astype(np.int64)
    dord = sday.astype(np.int64) + 719163
    days = np.asarray(days, np.int64)
    keep = (off < EXT) & np.isin(dord, days)
    row = np.searchsorted(days, dord[keep]); col = off[keep]
    n = len(days)
    out = {}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((n, EXT), np.nan)
        a[row, col] = m[c].to_numpy(float)[keep] if c in m else 1.0
        out[c] = a
    present = np.isfinite(out["close"])
    cl = pd.Series(out["close"].ravel()).ffill().bfill().to_numpy().reshape(n, EXT)
    o, h, l = (np.where(np.isnan(out[c]), cl, out[c]) for c in ("open", "high", "low"))
    h = np.maximum(h, np.maximum(o, cl)); l = np.minimum(l, np.minimum(o, cl))
    return {"days": days, "o": o, "h": h, "l": l, "c": cl, "v": np.nan_to_num(out["volume"]), "present": present}


def rth_grid(e):
    s = slice(RTH0, EXT)
    return C6.grid_from_arrays(e["days"], e["o"][:, s].copy(), e["h"][:, s].copy(), e["l"][:, s].copy(),
                               e["c"][:, s].copy(), e["v"][:, s].copy())


def session_grid(m, tz, open_min, length, min_share=0.8):
    """Days x `length` minute grid of one cash session (local time `tz`, starting `open_min` minutes after midnight),
    kept if >= min_share of the minutes and the first and last minute are present; gaps flat at the last close."""
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(tz).dt.tz_localize(None).to_numpy()
    dayn = loc.astype("datetime64[D]")
    k = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64) - open_min
    keep = (k >= 0) & (k < length)
    day = dayn.astype(np.int64)[keep] + 719163
    k = k[keep]
    df = pd.DataFrame({"day": day, "k": k})
    gg = df.groupby("day")["k"].agg(["size", "min", "max"])
    good = gg.index[(gg["size"] >= min_share * length) & (gg["min"] == 0) & (gg["max"] == length - 1)].to_numpy()
    sel = np.isin(day, good)
    days = np.sort(good).astype(np.int64)
    row = np.searchsorted(days, day[sel]); col = k[sel]
    arr = {}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((len(days), length), np.nan)
        a[row, col] = m[c].to_numpy(float)[keep][sel] if c in m else 1.0
        arr[c] = a
    cl = pd.DataFrame(arr["close"]).ffill(axis=1).to_numpy() if len(days) else arr["close"]
    o, h, l = (np.where(np.isnan(arr[c]), cl, arr[c]) for c in ("open", "high", "low"))
    return C6.grid_from_arrays(days, o, h, l, cl, np.nan_to_num(arr["volume"]))


def r5_days(mk):
    """Days of the round-5 regular-hours grid (>= 370 minutes, 09:30 and 15:59 present), to 31 Dec 2025."""
    from lab.guard import unlock
    with unlock("final_test"):
        z = np.load(R5CACHE / f"grid_{mk}.npz")
        days = z["days"]
    return days[days <= LAST_DAY]


def load_ext(mk, days=None):
    """Extended grid of NQ or ES, cached in the scratchpad (built inside the logged unlock)."""
    f = SCR / f"ext_{mk}.npz"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            e = {k: z[k] for k in ("days", "o", "h", "l", "c", "v", "present")}
    else:
        import r5m_data
        days = r5_days(mk) if days is None else days
        e = build_ext(r5m_data.load_minutes(MK[mk]["sym"]), days)      # load_minutes unlocks (logged)
        SCR.mkdir(parents=True, exist_ok=True)
        np.savez(f, **e)
    keep = e["days"] <= LAST_DAY
    return {k: v[keep] for k, v in e.items()}


def subset(e, days):
    ix = np.searchsorted(e["days"], days)
    assert (e["days"][ix] == days).all()
    return {k: v[ix] for k, v in e.items()}


# ------------------------------------------------------------------ joint slot shuffle
def joint_index(day, k, start, rng):
    """Source bar for every bar (lab_checks.slot_shuffle's draw): bars from `start` on take a random bar of the same
    slot k from `start` on. One index serves several markets on the same bar layout."""
    day, k = np.asarray(day), np.asarray(k)
    n, n1 = len(k), int(start)
    order = n1 + np.argsort(k[n1:], kind="stable")
    ks = k[order]
    starts = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    sizes = np.diff(np.r_[starts, len(ks)])
    grp = np.repeat(np.arange(len(starts)), sizes)
    pick = starts[grp] + (rng.random(len(ks)) * sizes[grp]).astype(np.int64)
    idx = np.arange(n)
    idx[order] = order[pick]
    return idx


def apply_index(o, h, l, c, idx, day, start):
    """Rebuild prices from the moves of the source bars (gap from the last close, high/low/close vs open); the first
    bar of each day keeps its real gap. Same arithmetic as lab_checks.slot_shuffle."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    day = np.asarray(day)
    n, n1 = len(c), int(start)
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    newday = np.r_[True, day[1:] != day[:-1]]
    gg = g[idx].copy()
    first = np.flatnonzero(newday[n1:]) + n1
    gg[first] = g[first]
    seg = np.arange(n1, n)
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[n1 - 1]) + np.cumsum(gg[seg] + cc[idx[seg]])
    logo = logc - cc[idx[seg]]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc)
    h2[seg] = np.exp(logo + hh[idx[seg]]); l2[seg] = np.exp(logo + ll[idx[seg]])
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    return o2, h2, l2, c2


def shuffled_pair(eN, eE, rng):
    """One joint slot shuffle of the NQ and ES extended grids (same days): same source minute for both."""
    n, K = eN["c"].shape
    day = np.repeat(np.arange(n), K); k = np.tile(np.arange(K), n)
    idx = joint_index(day, k, 1, rng)
    out = []
    for e in (eN, eE):
        o, h, l, c = (x.reshape(n, K) for x in apply_index(e["o"].ravel(), e["h"].ravel(), e["l"].ravel(),
                                                             e["c"].ravel(), idx, day, 1))
        out.append({"days": e["days"], "o": o, "h": h, "l": l, "c": c, "v": e["v"], "present": e["present"]})
    return out


# ------------------------------------------------------------------ trade frames and costs
FRAME_COLS = ("day", "side", "entry", "exit", "ebar", "xbar", "risk", "et", "xt", "qty", "upt", "cpt", "ref", "tid",
              "mkt")


def frame(day, side, entry, exit, ebar=0, xbar=0, risk=np.nan, et=1, xt=1, qty=1, upt=None, cpt=None, ref=None,
          tid=None, mkt="NQ"):
    n = len(np.atleast_1d(day))
    b = lambda x: np.broadcast_to(np.asarray(x), (n,)).copy()  # noqa: E731
    mk = b(mkt).astype(object)
    df = pd.DataFrame({"day": b(day).astype(np.int64), "side": b(side).astype(float), "entry": b(entry).astype(float),
                       "exit": b(exit).astype(float), "ebar": b(ebar).astype(np.int64), "xbar": b(xbar).astype(np.int64),
                       "risk": b(risk).astype(float), "et": b(et).astype(np.int64), "xt": b(xt).astype(np.int64),
                       "qty": b(qty).astype(float), "mkt": mk})
    df["upt"] = b(upt).astype(float) if upt is not None else np.array([MK[x]["upt"] for x in mk])
    df["cpt"] = b(cpt).astype(float) if cpt is not None else np.array([MK[x]["main"] for x in mk])
    df["ref"] = b(ref).astype(float) if ref is not None else df["entry"] * df["upt"] * df["qty"]
    df["tid"] = b(tid).astype(np.int64) if tid is not None else np.arange(n)
    return df[list(FRAME_COLS)]


def empty_frame():
    return frame(np.zeros(0, np.int64), np.zeros(0), np.zeros(0), np.zeros(0))


def _cost_pts(tr, cost):
    c = tr["cpt"].to_numpy(float)
    if cost == "main":
        return c
    if cost == "x2":
        return 2 * c
    if cost == "bad":
        return c + BAD_EXTRA * (tr["et"].to_numpy(float) + tr["xt"].to_numpy(float))
    if cost == "gross":
        return 0 * c
    if cost in PCT:
        return tr["entry"].to_numpy(float) * PCT[cost]
    raise KeyError(cost)


def gross_pts(tr):
    return tr["side"].to_numpy(float) * (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float))


def usd(tr, cost="main"):
    if cost == "nano":
        u = np.array([MK[x]["nano_upt"] for x in tr["mkt"]]); c = np.array([MK[x]["nano"] for x in tr["mkt"]])
        return tr["qty"].to_numpy(float) * u * (gross_pts(tr) - c)
    return tr["qty"].to_numpy(float) * tr["upt"].to_numpy(float) * (gross_pts(tr) - _cost_pts(tr, cost))


def pct(tr, cost="main"):
    return usd(tr, cost) / tr["ref"].to_numpy(float) * 100.0


def daily(tr, days, cost="main"):
    out = np.zeros(len(days))
    if len(tr):
        np.add.at(out, np.searchsorted(days, tr["day"].to_numpy()), pct(tr, cost))
    return out


def per_trade(tr, cost="main"):
    """One row per trade id: day, side (first leg), usd, pct, pts (first leg gross), risk, minutes held."""
    if len(tr) == 0:
        return pd.DataFrame(columns=["day", "side", "usd", "pct", "pts", "risk", "mins"])
    t = tr.assign(usd=usd(tr, cost), pct=pct(tr, cost), pts=gross_pts(tr), mins=tr["xbar"] - tr["ebar"])
    gb = t.groupby("tid", sort=True)
    return pd.DataFrame({"day": gb["day"].first(), "side": gb["side"].first(), "usd": gb["usd"].sum(),
                         "pct": gb["pct"].sum(), "pts": gb["pts"].first(), "risk": gb["risk"].first(),
                         "mins": gb["mins"].first()}).reset_index(drop=True)


def sharpe_all(tr, days, cost="main"):
    return lc.sharpe(daily(tr, days, cost)) if len(tr) else 0.0


def metrics(tr, days):
    row = {"trades": int(tr["tid"].nunique()) if len(tr) else 0}
    for nm in ("main", "x2", "bad", "lo", "hi", "gross"):
        pnl = daily(tr, days, nm)
        for p, a, b in all_bounds():
            msk = (days >= a) & (days < b)
            row[f"{p}_{nm}"] = round(lc.sharpe(pnl[msk]), 3)
    pt = per_trade(tr)
    for p, a, b in all_bounds():
        sel = ((pt["day"] >= a) & (pt["day"] < b)).to_numpy() if len(pt) else np.zeros(0, bool)
        row[f"{p}_trades"] = int(sel.sum())
        row[f"{p}_usd"] = round(float(pt["usd"][sel].sum()), 0) if sel.any() else 0.0
        row[f"{p}_avg_usd"] = round(float(pt["usd"][sel].mean()), 2) if sel.any() else None
        row[f"{p}_avg_pts"] = round(float(pt["pts"][sel].mean()), 3) if sel.any() else None
    return row


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollar_report(tr, days, cost="main"):
    """1-contract dollars by trade: per year, worst month, worst drop, streak, without the best 1%, buys / sells."""
    pt = per_trade(tr, cost)
    u = pt["usd"].to_numpy(float)
    years = max(1e-9, (days[-1] - days[0] + 1) / 365.25)
    if len(u) == 0:
        return {"trades": 0, "total_usd": 0.0, "usd_per_year": 0.0}
    dates = [dt.date.fromordinal(int(x)) for x in pt["day"]]
    yr = pd.Series(u).groupby([x.year for x in dates]).sum()
    mo = pd.Series(u).groupby([x.year * 100 + x.month for x in dates]).sum()
    eq = np.cumsum(u)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())
    ntop = math.ceil(0.01 * len(u))
    srt = np.sort(u)
    side = pt["side"].to_numpy()
    part = lambda msk: {"trades": int(msk.sum()), "usd": round(float(u[msk].sum()), 0),  # noqa: E731
                        "avg_usd": round(float(u[msk].mean()), 2) if msk.any() else None,
                        "win": round(float((u[msk] > 0).mean()), 3) if msk.any() else None}
    return {"trades": int(len(u)), "total_usd": round(float(u.sum()), 0), "usd_per_year": round(float(u.sum()) / years, 0),
            "avg_usd_per_trade": round(float(u.mean()), 2), "win_rate": round(float((u > 0).mean()), 3),
            "per_year": {int(k): round(float(v), 0) for k, v in yr.items()},
            "worst_month": round(float(mo.min()), 0), "losing_months_share": round(float((mo < 0).mean()), 3),
            "worst_drop": round(dd, 0), "longest_losing_streak": _streak(u),
            "without_top1pct": round(float(srt[:len(srt) - ntop].sum()), 0),
            "buys": part(side > 0), "sells": part(side < 0)}


def cost_table(tr, days):
    """Average $ per trade and $ a year at every cost (MAIN, 2x, bad fills, nano contract, 0.005%, 0.02%)."""
    years = max(1e-9, (days[-1] - days[0] + 1) / 365.25)
    out = {}
    for nm in ("gross", "main", "x2", "bad", "nano"):
        pt = per_trade(tr, nm)
        out[nm] = {"avg_usd": round(float(pt["usd"].mean()), 2) if len(pt) else None,
                   "usd_per_year": round(float(pt["usd"].sum()) / years, 0) if len(pt) else 0.0,
                   "sharpe_all": round(sharpe_all(tr, days, nm), 3) if nm != "nano" else None}
    for nm in ("lo", "hi"):
        out[nm] = {"sharpe_all": round(sharpe_all(tr, days, nm), 3)}
    return out


def hold_minutes(tr):
    if len(tr) == 0:
        return {}
    m = (tr["xbar"] - tr["ebar"]).to_numpy(float)
    return {"avg_minutes": round(float(m.mean()), 1), "median_minutes": round(float(np.median(m)), 1),
            "same_day_share": 1.0}


# ------------------------------------------------------------------ trials
def log_trials(rows, window):
    buf = io.StringIO()
    w = csv.writer(buf)
    today = dt.date.today().isoformat()
    for idea, v in rows:
        w.writerow([BOT, idea, v, window, today])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1
