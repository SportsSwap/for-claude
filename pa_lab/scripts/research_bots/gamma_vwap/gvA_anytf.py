"""The joined reel script (A + B) on any chart timeframe, report only (DECLARATION.md, addendum gvA-5). Tester gvA.
gvA_anytf.py table   -> scratchpad anytf.csv"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvA_core as G  # noqa: E402
import gvA_proxy as X  # noqa: E402

T2, K, SCR = G.T2, G.K, G.SCR
TFS = (1, 3, 5, 15, 30, 45, 60, 120, 180, 240, 360, 480, 720, 1440, 2880, 4320)
NAMES = {**{m: f"{m} min" for m in (1, 3, 5, 15, 30, 45, 60)}, **{h * 60: f"{h} h" for h in (2, 3, 4, 6, 8, 12)}, 1440: "1 day", 2880: "2 days", 4320: "3 days", 10080: "1 week"}
OPEN, CLOSE = 570, 960                          # the day session, New York minutes
# settings: absorption, A's timed exit (candles, 0 = range high), B's stop (ATR), B's timed exit, B's gas cut
SETS = {"as sent": (True, 0, 0.5, 0, "sign"), "lab pick": (True, 24, 1.0, 24, "half"), "as sent, absorption off": (False, 0, 0.5, 0, "sign")}
MAXHOLD = 24
HOLE = 5                                        # a gap longer than this many days ends every open trade


def groups(x):
    """First index of every run of equal values."""
    return np.flatnonzero(np.r_[True, x[1:] != x[:-1]])


def agg(mi, cid):
    """Candles from minutes: mi = dict of flat arrays (day, off, t, o, h, l, c, v); cid = candle id per minute, rising."""
    s = groups(cid); e = np.r_[s[1:], len(cid)]
    return {"s": s, "e": e, "o": mi["o"][s], "h": np.maximum.reduceat(mi["h"], s), "l": np.minimum.reduceat(mi["l"], s), "c": mi["c"][e - 1],
            "v": np.add.reduceat(mi["v"], s), "day": mi["day"][e - 1], "day0": mi["day"][s]}


# ------------------------------------------------------------------ candles
def session_minutes(mk="NQ"):
    """Regular-hours minutes of the lab's days, one row after another (half days stop at 13:00)."""
    g = G.load(mk); n = len(g["days"])
    ok = (np.arange(390)[None, :] < np.where(g["half"], 210, 390)[:, None]).ravel()
    mi = {k: g[k].ravel()[ok].astype(float) for k in "ohlcv"}
    mi["day"] = np.repeat(g["days"], 390)[ok]; mi["off"] = np.tile(np.arange(390), n)[ok]
    mi["t"] = mi["day"] * 1440 + OPEN + mi["off"]
    return mi, g["days"], g["half"]


def day_candles(mi, days, half, tf):
    c = agg(mi, mi["day"] * 1000 + mi["off"] // tf)
    c["row"] = np.searchsorted(days, c["day"])
    c["smin"] = OPEN + mi["off"][c["s"]]; c["emin"] = OPEN + mi["off"][c["e"] - 1] + 1
    c["last"] = np.where(half[c["row"]], 780, CLOSE)
    c["gapbefore"] = np.r_[False, np.diff(c["day"]) > HOLE]
    return c


def all_minutes(mk="NQ"):
    """Every minute of the futures day 18:00 - 17:00 New York; day = the trading day it belongs to (Monday - Friday)."""
    import r5m_data
    f = SCR / f"all_{mk}.npz"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            z = np.load(f); return {k: z[k] for k in z.files}
    m = r5m_data.load_minutes(T2.MK[mk]["sym"])
    m = m[pd.to_datetime(m["ts_event"], utc=True) < T2.CUT]
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(T2.NY).dt.tz_localize(None).to_numpy()
    sh = loc + np.timedelta64(6, "h"); sd = sh.astype("datetime64[D]")
    off = ((sh - sd) // np.timedelta64(1, "m")).astype(np.int64); day = sd.astype(np.int64) + 719163
    ok = (off < 1380) & ((day - 1) % 7 < 5) & (day <= T2.LAST_DAY)
    u, cnt = np.unique(day[ok], return_counts=True)
    ok &= np.isin(day, u[cnt >= 60])
    mi = {a: m[b].to_numpy(float)[ok] for a, b in zip("ohlcv", ("open", "high", "low", "close", "volume"))}
    mi["day"], mi["off"] = day[ok], off[ok]; mi["t"] = mi["day"] * 1440 + mi["off"] - 360
    i = np.argsort(mi["t"], kind="stable"); mi = {k: v[i] for k, v in mi.items()}
    np.savez(f, **mi)
    return mi


def swing_ids(day, off, tf):
    """TradingView's candles: under a day counted from 18:00, cut at 17:00; 1-4 days counted from the year's first trading day."""
    if tf < 1440:
        return day * 2000 + off // tf
    u = np.unique(day); yr = np.array([dt.date.fromordinal(int(x)).year for x in u])
    if tf == 10080:
        k = (u - 1) // 7
    else:
        pos = np.arange(len(u)) - np.searchsorted(yr, yr); k = yr * 1000 + pos // (tf // 1440)
    return k[np.searchsorted(u, day)]


def swing_candles(mi, tf):
    hole = np.cumsum(np.r_[False, np.diff(mi["t"]) > HOLE * 1440])                  # a candle never spans the data hole
    c = agg(mi, swing_ids(mi["day"], mi["off"], tf) * 10 + hole)
    s, e = c["s"], c["e"] - 1
    if tf < 1440:                               # New York calendar day on which the candle closes (its planned end)
        end = np.minimum((mi["off"][e] // tf + 1) * tf, 1380)
        c["closeday"] = (mi["day"][e] * 1440 - 360 + end - 1) // 1440
    else:
        c["closeday"] = c["day"]
    c["gapbefore"] = np.r_[False, np.diff(mi["t"])[s[1:] - 1] > HOLE * 1440]
    return c


# ------------------------------------------------------------------ features and signals (candle arrays)
def period(day, kind):
    if kind == "day":
        return day
    if kind == "week":
        return (day - 1) // 7
    x = [dt.date.fromordinal(int(i)) for i in day]
    return np.array([q.year * 100 + q.month if kind == "month" else q.year for q in x])


def features(c, per, n=12, need=6, nv=20):
    """Values at candle j use candles up to and including j. Look-backs here ignore day borders (signals() applies them)."""
    S = pd.Series
    tp = (c["h"] + c["l"] + c["c"]) / 3; p = S(per)
    st = groups(per); first = np.repeat(st, np.diff(np.r_[st, len(per)]))
    sv = S(c["v"]).groupby(p).cumsum().to_numpy(); spv = S(tp * c["v"]).groupby(p).cumsum().to_numpy()
    sp = S(tp).groupby(p).cumsum().to_numpy() / (np.arange(len(tp)) - first + 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        line = np.where(sv > 0, spv / sv, sp)
    f = {"line": line, "low": S(c["l"]).groupby(p).cummin().to_numpy(), "hi": S(c["h"]).rolling(n).max().shift(1).to_numpy(), "lo": S(c["l"]).rolling(n).min().shift(1).to_numpy(),
         "tip": S(c["l"]).rolling(12).min().shift(1).to_numpy(), "bel": S((c["c"] < line).astype(float)).rolling(need).sum().shift(1).to_numpy() == need}
    pc = np.r_[np.nan, c["c"][:-1]]
    pc[c["gapbefore"]] = np.nan
    f["atr"] = K.rma(np.fmax(c["h"], pc) - np.fmin(c["l"], pc), 14)
    av = S(c["v"]).rolling(nv).mean().shift(1).to_numpy()
    f["absorb"] = (av > 0) & (c["v"] >= 1.5 * av) & (c["c"] >= (c["h"] + c["l"]) / 2)
    return f


def signals(c, f, okA, okB, absorb, k):
    with np.errstate(invalid="ignore"):
        R = f["hi"] - f["lo"]; lim = f["lo"] + 0.1 * R
        a = okA & (R > 0) & (c["l"] <= lim) & (c["c"] > f["lo"]) & (c["c"] > f["line"]) & (c["c"] < f["hi"]) & (f["tip"] <= lim)
        if absorb:
            a &= f["absorb"]
        b = okB & f["bel"] & (c["h"] >= f["line"] - 0.1 * f["atr"]) & (c["c"] < f["line"]) & (c["c"] < c["o"]) & (c["c"] > f["low"])
        sa = np.minimum(f["lo"], c["l"]) - 0.1 * R
        sb = np.maximum(f["line"], c["h"]) + k * f["atr"]
    return {"a": a, "b": b & np.isfinite(sb), "sa": sa, "sb": sb, "ta": f["hi"], "tb": f["low"]}


@njit(cache=True)
def _walk(O, H, L, C, s, e, strict, mo, mh, ml, mc, a, b, sa, sb, ta, tb, ha, hb, key, flat, maxday):
    """One position at a time. Entry at the next candle's open. flat[j]: an open trade is closed at candle j's close.
    strict: minute by minute, stop first, target only if traded through. Otherwise the candle's own open-high-low-close path."""
    n = len(O); out = np.zeros((n, 9)); k = 0; j = 0; cur = -1; ca = 0; cb = 0
    while j < n - 1:
        if key[j] != cur:
            cur = key[j]; ca = 0; cb = 0
        isa = a[j] and ca < maxday
        if (not isa and not (b[j] and cb < maxday)) or flat[j]:
            j += 1; continue
        if isa:
            sd = 1.0; st = sa[j]; tg = ta[j] if ha <= 0 else np.nan; hold = abs(ha); ca += 1
        else:
            sd = -1.0; st = sb[j]; tg = tb[j] if hb <= 0 else np.nan; hold = abs(hb); cb += 1
        S = sd * st; T = sd * tg if tg == tg else np.inf
        fp = O[j + 1]; i = j + 1; px = 0.0; r = 0; xm = 0
        while True:
            m0, m1 = (s[i], e[i]) if strict else (i, i + 1)
            for m in range(m0, m1):
                o = sd * (mo[m] if strict else O[i])
                hh = mh[m] if strict else H[i]; ll = ml[m] if strict else L[i]
                up = hh if sd > 0 else -ll; dn = ll if sd > 0 else -hh
                p = 0.0
                if o <= S:
                    r = 1; p = o
                elif strict:
                    if dn <= S:
                        r = 1; p = S
                    elif o > T:
                        r = 2; p = o
                    elif up > T:
                        r = 2; p = T
                else:
                    if o >= T:
                        r = 2; p = o
                    else:
                        hs = dn <= S; ht = up >= T
                        if hs and ht:
                            r = 2 if (up - o) < (o - dn) else 1
                        elif hs:
                            r = 1
                        elif ht:
                            r = 2
                        p = S if r == 1 else T
                if r:
                    px = sd * p; xm = m
                    break
            if r:
                break
            if flat[i] or (hold > 0 and i - j >= hold) or i == n - 1:
                px = C[i]; r = 3; xm = e[i] - 1
                break
            i += 1
        if r < 3 and not strict:
            xm = e[i] - 1
        for q, x in enumerate((float(j), sd, fp, px, float(i), float(xm), abs(fp - st), float(r), 0.0 if isa else 1.0)):
            out[k, q] = x
        k += 1
        if r == 3:
            i += 1
        while j < i and j < n - 1:              # count the day's trades on the way to the next free candle
            j += 1
            if key[j] != cur:
                cur = key[j]; ca = 0; cb = 0
    return out[:k]


class Chart:
    """One timeframe: candles, features, regimes, day keys."""

    def __init__(self, tf, mk="NQ", src=None):
        self.tf, self.mk = tf, mk; self.swing = tf > 30
        if not self.swing:
            self.mi, self.days, half = src or session_minutes(mk)
            c = day_candles(self.mi, self.days, half, tf)
            self.f = features(c, c["day"])
            pos = np.arange(len(c["o"])) - np.searchsorted(c["day"], c["day"])
            over = lambda m: (m + 1) * tf > CLOSE - OPEN - 60  # noqa: E731
            w = c["emin"] <= c["last"] - 60
            self.okA = w & (c["emin"] >= OPEN + 60) & (over(12) | (pos >= 12)); self.okB = w & (c["emin"] >= OPEN + 30) & (over(6) | (pos >= 6))
            self.flat = c["emin"] >= c["last"]
            R = X.regimes(self.days); self.brake = R["sign", "brake"][c["row"]]
            self.gas = {g: R[g, "gas"][c["row"]] for g in ("sign", "half")}
        else:
            self.mi = src or all_minutes(mk); self.days = np.unique(self.mi["day"])
            c = swing_candles(self.mi, tf)
            self.f = features(c, period(c["day"], "week" if tf < 1440 else "month" if tf <= 5760 else "year"))
            n = len(c["o"]); g = np.flatnonzero(c["gapbefore"])
            ok = np.ones(n, bool)
            for i in g:
                ok[i:i + 24] = False
            self.okA = self.okB = ok
            self.flat = np.r_[c["gapbefore"][1:], False]
            s = X.score(c["day0"] if tf > 1440 else c["closeday"])
            with np.errstate(invalid="ignore"):
                self.brake = s < 0.910; self.gas = {"sign": s >= 0.910, "half": s >= 0.456}
        self.c = c

    def trades(self, name, strict=False, maxday=2):
        ab, xa, k, xb, g = SETS[name]; c, mi = self.c, self.mi
        z = signals(c, self.f, self.okA & self.brake, self.okB & self.gas[g], ab, k)
        if self.swing:                          # sign: minus = the target stays on, with the longest hold
            xa, xb = (min(x, MAXHOLD) if x else -MAXHOLD for x in (xa, xb))
        r = _walk(c["o"], c["h"], c["l"], c["c"], c["s"], c["e"], strict, mi["o"], mi["h"], mi["l"], mi["c"], z["a"], z["b"], z["sa"], z["sb"], z["ta"], z["tb"],
                  xa, xb, c["day"], self.flat, maxday)
        j, i, xm = (r[:, q].astype(np.int64) for q in (0, 4, 5))
        if not len(r):
            return T2.empty_frame().assign(part=[], sig=[], xi=[], why=[], t0=[], t1=[])
        t = T2.frame(day=mi["day"][xm], side=r[:, 1], entry=r[:, 2], exit=r[:, 3], ebar=c["s"][j + 1], xbar=xm, risk=r[:, 6], et=1, xt=np.where(r[:, 7] == 2, 0, 1), mkt=self.mk)
        t1 = mi["t"][xm] + 1 if strict else np.where(r[:, 7] == 3, mi["t"][c["e"][i] - 1] + 1, (mi["t"][c["s"][i]] + mi["t"][c["e"][i] - 1] + 1) // 2)
        return t.assign(part=np.where(r[:, 8] == 0, "A", "B"), sig=j, xi=i, why=r[:, 7].astype(int), t0=mi["t"][c["s"][j + 1]], t1=t1)


def row(tf, name, t, q, days):
    m, s = K.metrics(t, days), K.metrics(q, days)
    u = T2.usd(t) if len(t) else np.zeros(0)
    yrs = (days[-1] - days[0] + 1) / 365.25
    return {"timeframe": NAMES[tf], "minutes": tf, "style": "swing" if tf > 30 else "day trade", "setting": name, "trades": len(t), "trades_year": round(len(t) / yrs, 1),
            "part_A": int((t["part"] == "A").sum()), "part_B": int((t["part"] == "B").sum()), **{f"sharpe_{p}": m[f"{p}_main"] for p in ("p1", "p2", "p3", "all")},
            **{f"n_{p}": m[f"{p}_n"] for p in ("p1", "p2", "p3")}, "usd_year": m["all_usd_yr"], "usd_trade": m["all_usd_trade"], "worst_drop_usd": round(K.drop_usd(u)),
            "median_hold_hours": round(float(np.median(t["t1"] - t["t0"])) / 60, 2) if len(t) else None, "sharpe_all_0.02pct": m["all_hi"],
            **{f"strict_sharpe_{p}": s[f"{p}_main"] for p in ("p1", "p2", "p3", "all")}, "strict_usd_year": s["all_usd_yr"], "strict_usd_trade": s["all_usd_trade"]}


def table(tfs=TFS, mk="NQ"):
    out = []
    for tf in tfs:
        ch = Chart(tf, mk)
        for name in SETS:
            out.append(row(tf, name, ch.trades(name), ch.trades(name, strict=True), ch.days))
    return pd.DataFrame(out)


if __name__ == "__main__":
    d = table(); d.to_csv(SCR / "anytf.csv", index=False)
    print(d.drop(columns=[c for c in d if c.startswith(("n_p",)) or c in ("minutes", "style")]).to_string())
