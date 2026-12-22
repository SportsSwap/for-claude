"""Independent re-implementation of R7-T2 idea 11 "opening drive" from its DECLARATION only (r7verify, 2026-12-22).

Not built on t2's code. Reads the lab's cached Dukascopy minutes (to 31 Dec 2025) inside the logged unlock.
Run: LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round7/verify/r7v_i11.py
"""
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(LAB))
from lab.guard import unlock  # noqa: E402

CACHE = Path("/tmp/claude-0/s/721108676186/scratchpad/r5m")
NY = "America/New_York"
CUT = dt.date(2025, 12, 31)
COST = {"NQ": (1.12, 2.0), "ES": (0.75, 5.0)}   # points a round trip, $ per point (MNQ, MES)
SYM = {"NQ": "USATECHIDXUSD", "ES": "USA500IDXUSD"}
PER = [("p1", dt.date(2012, 12, 1), dt.date(2021, 10, 1)), ("p2", dt.date(2021, 10, 1), dt.date(2024, 8, 1)),
       ("p3", dt.date(2024, 8, 1), dt.date(2026, 1, 1)), ("all", dt.date(2012, 12, 1), dt.date(2026, 1, 1))]


def load(mk):
    with unlock("final_test"):
        m = pd.read_parquet(CACHE / f"{SYM[mk]}_1m_to2025.parquet")
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(NY)
    m = m.assign(day=loc.dt.date, mn=loc.dt.hour * 60 + loc.dt.minute)
    m = m[m["day"] <= CUT]
    return m


def grid(m):
    """Days x 390 regular-hours minutes (bar START stamps 09:30..15:59). Missing minutes are flat at the last close.
    A day is kept if 09:30, 09:34, 09:35, 09:36 and 15:59 bars all exist and >= 370 of 390 minutes are present."""
    r = m[(m["mn"] >= 570) & (m["mn"] < 960)].copy()
    r["k"] = r["mn"] - 570
    cnt = r.groupby("day")["k"].agg(lambda s: set(s))
    ok = [d for d, s in cnt.items() if len(s) >= 370 and {0, 4, 5, 6, 389} <= s]
    days = np.array(sorted(ok))
    r = r[r["day"].isin(set(ok))]
    di = {d: i for i, d in enumerate(days)}
    rows = r["day"].map(di).to_numpy(); cols = r["k"].to_numpy()
    A = {}
    for c in ("open", "high", "low", "close"):
        a = np.full((len(days), 390), np.nan)
        a[rows, cols] = r[c].to_numpy(float)
        A[c] = a
    C = pd.DataFrame(A["close"]).ffill(axis=1).to_numpy()
    O, H, L = (np.where(np.isnan(A[c]), C, A[c]) for c in ("open", "high", "low"))
    return days, O, H, L, C


def wilder(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.mean(x[:n])
    for i in range(n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def feats(days, O, H, L, C):
    dh, dl, dc = H.max(1), L.min(1), C[:, -1]
    pc = np.r_[np.nan, dc[:-1]]
    tr = np.fmax(dh - dl, np.fmax(np.abs(dh - pc), np.abs(dl - pc)))
    tr[0] = dh[0] - dl[0]
    atr_prior = np.r_[np.nan, wilder(tr, 14)[:-1]]            # completed days only
    m5 = C[:, 4] - O[:, 0]                                     # 09:34 bar close (= price at 09:35:00) - 09:30 open
    am = np.abs(m5)
    mean20 = np.r_[np.nan, pd.Series(am).rolling(20).mean().to_numpy()[:-1]]   # previous 20 days
    with np.errstate(invalid="ignore", divide="ignore"):
        z = am / mean20
    return m5, z, atr_prior


def sim(O, H, L, C, side, atr, ebar=5, at="open", mult=0.10, tgt_r=3.0, touch=False):
    """One trade a day. Entry at the open (or close) of bar `ebar`. Resting stop (touch / gap at open), target only
    if traded through (touch=True: on a touch). Stop checked before target in the same bar. Out at the 15:59 close."""
    n = len(side)
    res = np.full(n, np.nan); entry = np.full(n, np.nan); xbar = np.full(n, -1)
    for i in range(n):
        s = side[i]
        if s == 0 or not np.isfinite(atr[i]):
            continue
        fp = O[i, ebar] if at == "open" else C[i, ebar]
        dist = mult * atr[i]
        st = fp - s * dist
        tg = fp + s * tgt_r * dist if tgt_r > 0 else np.nan
        first = ebar if at == "open" else ebar + 1
        xp = C[i, 389]; xb = 389
        for b in range(first, 390):
            o, h, lo = O[i, b], H[i, b], L[i, b]
            if s > 0:
                if b > first or at != "open":
                    if o <= st: xp, xb = o, b; break
                if lo <= st: xp, xb = st, b; break
                if np.isfinite(tg):
                    if (b > first or at != "open") and o > tg: xp, xb = o, b; break
                    if h > tg or (touch and h >= tg): xp, xb = tg, b; break
            else:
                if b > first or at != "open":
                    if o >= st: xp, xb = o, b; break
                if h >= st: xp, xb = st, b; break
                if np.isfinite(tg):
                    if (b > first or at != "open") and o < tg: xp, xb = o, b; break
                    if lo < tg or (touch and lo <= tg): xp, xb = tg, b; break
        res[i] = s * (xp - fp); entry[i] = fp; xbar[i] = xb
    return res, entry, xbar


def report(days, gross, entry, mk, cost_mult=1.0):
    cpt, upt = COST[mk]
    traded = np.isfinite(gross)
    net = np.where(traded, gross - cost_mult * cpt, 0.0)
    pct = np.where(traded, net / np.where(traded, entry, 1.0), 0.0)
    usd = net * upt
    out = {}
    for p, a, b in PER:
        msk = (days >= a) & (days < b)
        x = pct[msk]
        sh = x.mean() / x.std(ddof=1) * math.sqrt(252) if x.std(ddof=1) > 0 else 0.0
        t = msk & traded
        yrs = (days[msk][-1] - days[msk][0]).days / 365.25
        out[p] = {"sharpe": round(float(sh), 2), "trades": int(t.sum()), "usd_year": round(float(usd[t].sum() / yrs), 0),
                  "avg_pts_gross": round(float(gross[t].mean()), 3), "avg_usd": round(float(usd[t].mean()), 2)}
    return out


def main():
    out = {}
    for mk in ("NQ", "ES"):
        m = load(mk)
        days, O, H, L, C = grid(m)
        m5, z, atr = feats(days, O, H, L, C)
        sig = np.isfinite(z) & (z >= 1.5)
        side = np.where(sig, np.sign(m5), 0.0)
        R = {"days": len(days), "first": str(days[0]), "last": str(days[-1])}
        g, e, xb = sim(O, H, L, C, side, atr)
        R["pick_0935open"] = report(days, g, e, mk)
        R["pick_x2cost"] = report(days, g, e, mk, 2.0)
        R["pick_nocost"] = report(days, g, e, mk, 0.0)
        gt, et_, _ = sim(O, H, L, C, side, atr, touch=True)
        R["pick_touchfill"] = report(days, gt, et_, mk)
        # entry timing variants (stop/target distances unchanged, measured from each entry)
        g2, e2, _ = sim(O, H, L, C, side, atr, ebar=4, at="close")   # 09:34 bar close (price at 09:35:00)
        R["entry_0934close"] = report(days, g2, e2, mk)
        g3, e3, _ = sim(O, H, L, C, side, atr, ebar=5, at="close")   # 09:35 bar close (price at 09:36:00)
        R["entry_0935close"] = report(days, g3, e3, mk)
        g4, e4, _ = sim(O, H, L, C, side, atr, ebar=6, at="open")    # 09:36 bar open
        R["entry_0936open"] = report(days, g4, e4, mk)
        g5, e5, _ = sim(O, H, L, C, side, atr, ebar=7, at="open")
        R["entry_0937open"] = report(days, g5, e5, mk)
        # first-minute split for the pick: move from the 09:35 open to the 09:35 close in the trade direction
        tr = np.isfinite(g)
        fm = side * (C[:, 5] - O[:, 5])
        gap45 = side * (O[:, 5] - C[:, 4])
        p1 = days < dt.date(2021, 10, 1)
        R["first_minute"] = {
            "p1_avg_gross_pts": round(float(g[tr & p1].mean()), 3),
            "p1_first_min_pts_signal_days": round(float(fm[tr & p1].mean()), 3),
            "all_avg_gross_pts": round(float(g[tr].mean()), 3),
            "all_first_min_pts_signal_days": round(float(fm[tr].mean()), 3),
            "first_min_share_of_atr_signal": round(float(np.nanmean((fm / atr)[tr])), 4),
            "open5_minus_close4_signal_pts": round(float(np.nanmean(gap45[tr])), 4),
        }
        # same first-minute continuation on ALL days (no size filter), and by z bucket, scaled by ATR
        alls = np.sign(m5)
        okd = np.isfinite(atr) & np.isfinite(z)
        def cont(k, mask):
            mv = alls * (C[:, k] - O[:, k]) / atr
            return round(float(np.nanmean(mv[mask])), 4), int(mask.sum())
        R["continuation_by_minute_all_days_ATRunits"] = {f"bar{k}": cont(k, okd) for k in range(5, 12)}
        R["continuation_bar5_by_z"] = {f"z{a}-{b}": cont(5, okd & (z >= a) & (z < b))
                                       for a, b in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2.5), (2.5, 99))}
        # continuation of the PREVIOUS minute's direction at other times of day (feed smoothing check)
        r1 = C - O
        prev_dir = np.sign(np.c_[np.full(len(days), np.nan), r1[:, :-1]])
        lag = {}
        for k in (5, 30, 60, 120, 240, 360):
            x, y = r1[:, k - 1], r1[:, k]
            lag[f"bar{k}"] = round(float(np.corrcoef(x[okd], y[okd])[0, 1]), 3)
        full = []
        for i in np.flatnonzero(okd):
            full.append(np.corrcoef(r1[i, 6:389], r1[i, 7:390])[0, 1])
        lag["median_daily_lag1_bars6_389"] = round(float(np.nanmedian(full)), 3)
        R["lag1_corr_of_1min_returns"] = lag
        # 5-minute momentum into the next minute at OTHER times (does any 5-min move predict the next minute?)
        mom = {}
        for k in (35, 65, 125, 245):
            mv5 = C[:, k - 1] - O[:, k - 5]
            nx = np.sign(mv5) * (C[:, k] - O[:, k]) / atr
            mom[f"t{k}"] = round(float(np.nanmean(nx[okd])), 4)
        mom["t5_opening"] = round(float(np.nanmean((np.sign(m5) * (C[:, 5] - O[:, 5]) / atr)[okd])), 4)
        R["next_minute_after_any_5min_move_ATRunits"] = mom
        # random days: enter 09:35 in the m5 direction on random subsets the same size as the signal set
        rng = np.random.default_rng(7)
        cand = np.flatnonzero(okd & (alls != 0))
        nsig = int((side != 0).sum())
        sh = []
        for _ in range(200):
            pick = rng.choice(cand, nsig, replace=False)
            sd = np.zeros(len(days)); sd[pick] = alls[pick]
            gr, en, _ = sim(O, H, L, C, sd, atr)
            sh.append(report(days, gr, en, mk)["p1"]["sharpe"])
        R["random_days_same_count_p1_sharpe"] = {"median": float(np.median(sh)), "p95": float(np.percentile(sh, 95)),
                                                 "share_ge_pick": float(np.mean(np.array(sh) >= R["pick_0935open"]["p1"]["sharpe"]))}
        # DST / time-stamp check on 08:30 news days (first Friday = jobs report): biggest bar should be 08:30
        nf = m[m["mn"].between(507, 513)].copy()
        nf["rng"] = nf["high"] - nf["low"]
        dts = pd.to_datetime(pd.Series(nf["day"].unique()))
        fri = set(d.date() for d in dts if d.weekday() == 4 and d.day <= 7)
        nf = nf[nf["day"].isin(fri)]
        R["jobs_friday_median_range_by_minute"] = {f"08:{mn - 480:02d}": round(float(v), 2)
                                                  for mn, v in nf.groupby("mn")["rng"].median().items()}
        rt = m[m["mn"].between(567, 573)].copy(); rt["rng"] = rt["high"] - rt["low"]
        R["all_days_median_range_0927_0933"] = {f"09:{mn - 540:02d}": round(float(v), 2)
                                               for mn, v in rt.groupby("mn")["rng"].median().items()}
        # half days in the grid? (day after Thanksgiving, 24 Dec, 3 Jul): bars after 13:15 exist?
        hd = [d for d in days if (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29) or
              (d.month == 12 and d.day == 24) or (d.month == 7 and d.day == 3)]
        R["half_days_in_grid"] = [str(d) for d in hd]
        R["half_days_traded"] = [str(d) for d in hd if side[list(days).index(d)] != 0]
        # DST spot check: count of days by UTC hour of the 09:30 bar
        first_bar = m[(m["mn"] == 570)]
        utc_h = pd.to_datetime(first_bar["ts_event"], utc=True).dt.hour.value_counts().to_dict()
        R["utc_hour_of_0930_bar"] = {int(k): int(v) for k, v in utc_h.items()}
        # per-year $ (real cost) for the pick
        cpt, upt = COST[mk]
        yy = {}
        for i in np.flatnonzero(tr):
            yy[days[i].year] = yy.get(days[i].year, 0.0) + (g[i] - cpt) * upt
        R["usd_by_year"] = {int(k): round(v) for k, v in sorted(yy.items())}
        # hold time
        R["hold_median_min"] = float(np.median(xb[tr] - 5))
        out[mk] = R
        print(mk, json.dumps(R, default=str)[:3000], flush=True)
    dst = LAB / "results" / "research_bots" / "round7" / "t2" / "i11_open_drive" / "verify_numbers.json"
    dst.write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
