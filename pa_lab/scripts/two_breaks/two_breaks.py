"""'2 breaks, 1 tap' backtest (see results/two_breaks/DECLARATION.md).

    LAB_UNLOCK=final_test python scripts/two_breaks/two_breaks.py run
"""
import sys, json, math, time, itertools, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts" / "strategy_search"))
OUT = ROOT / "results" / "two_breaks"
P2 = (dt.date(2021, 10, 1).toordinal(), dt.date(2024, 8, 1).toordinal())
COSTS = (0.00005, 0.0002)
TFS = {"1m": 1, "3m": 3, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "2h": 120, "4h": 240}
GRID = {"N": [2, 3, 5], "R": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0], "bias": ["none", "fvg4h", "ema4h"], "hours": ["all", "03-12"],
        "stop": ["zone", "tap"], "be": ["off", "1R"]}   # stop and break-even: Addendum 2


# ------------------------------------------------------------------ data
def minutes(market):
    if market == "GOLD":
        m = pd.read_parquet(ROOT / "vendor_input" / "dukascopy_gold" / "GOLD_1m_backadjusted.parquet")
        m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
        tick = 0.01
    else:
        import noise_band_qqq as nb
        m = nb.load_minutes(market)
        tick = 0.25
    for c in ("open", "high", "low", "close"):
        m[c] = (m[c] / tick).round() * tick
    m["et"] = m["ts_event"].dt.tz_convert("America/New_York")
    start = "2013-01-01"
    m = m[(m["et"] >= pd.Timestamp(start, tz="America/New_York")) & (m["et"] < pd.Timestamp("2026-11-07", tz="America/New_York"))]
    return m.reset_index(drop=True)


def bars(m, tf):
    """24h bars, trading day from 18:00 ET; k = minutes since 18:00 at the bar's start."""
    et = m["et"]
    k = ((et.dt.hour * 60 + et.dt.minute).to_numpy() - 1080) % 1440
    day = (et + pd.Timedelta(hours=6)).dt.date.map(lambda d: d.toordinal()).to_numpy()
    df = pd.DataFrame({"day": day, "slot": k // tf, "o": m["open"].to_numpy(), "h": m["high"].to_numpy(),
                       "l": m["low"].to_numpy(), "c": m["close"].to_numpy(), "k": k})
    b = df.groupby(["day", "slot"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                                   k=("k", "first")).reset_index()
    return b


def bias_arrays_from(day, k, o, h, l, c):
    """Direction from completed 4-hour bars built from the small bars; known at each small bar's close."""
    key4 = day * 100 + k // 240
    starts = np.r_[0, np.flatnonzero(key4[1:] != key4[:-1]) + 1]
    ends = np.r_[starts[1:] - 1, len(c) - 1]
    H = np.maximum.reduceat(h, starts); L = np.minimum.reduceat(l, starts); C = c[ends]
    fvg = np.zeros(len(C)); d = 0
    for t in range(2, len(C)):
        if L[t] > H[t - 2]: d = 1
        elif H[t] < L[t - 2]: d = -1
        fvg[t] = d
    e = pd.Series(C).ewm(span=50, adjust=False).mean().to_numpy()
    ema = np.where(C > e, 1.0, -1.0)
    grp = np.cumsum(np.r_[0, (key4[1:] != key4[:-1]).astype(int)])   # 4h bar of each small bar
    prev = grp - 1                                                    # the last COMPLETED 4h bar
    last = ends[grp] == np.arange(len(c))                             # at the 4h bar's final small bar it is complete
    use = np.where(last, grp, prev)
    ok = use >= 0
    return np.where(ok, fvg[np.clip(use, 0, None)], 0.0), np.where(ok, ema[np.clip(use, 0, None)], 0.0)


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def sim(o, h, l, c, k, atr, bias, N, R, use_hours, flat_k, maxwait, tf, tapstop, be):
    """Returns trades: side, entry, exit, exit bar, risk, best favourable move (for the video's way of counting)."""
    n = len(c)
    out = np.zeros((n // 4 + 10, 6)); nt = 0
    lastSH = np.nan; lastSHbar = -1; lastSL = np.nan; lastSLbar = -1
    usedSH = np.nan; usedSL = np.nan
    bS = 0; bLo = 0.0; bHi = 0.0; bH1 = 0.0; bTap = 0.0; bStart = 0
    sS = 0; sLo = 0.0; sHi = 0.0; sL1 = 0.0; sTap = 0.0; sStart = 0
    pos = 0; entry = 0.0; stop = 0.0; tgt = 0.0; risk = 0.0; best = 0.0
    for t in range(n):
        # ---- manage an open trade inside this bar (stop first)
        if pos != 0:
            ex = np.nan
            if pos == 1:
                best = max(best, h[t] - entry)
                if o[t] <= stop: ex = o[t]
                elif l[t] <= stop: ex = stop
                elif o[t] >= tgt: ex = o[t]
                elif h[t] >= tgt: ex = tgt
            else:
                best = max(best, entry - l[t])
                if o[t] >= stop: ex = o[t]
                elif h[t] >= stop: ex = stop
                elif o[t] <= tgt: ex = o[t]
                elif l[t] <= tgt: ex = tgt
            if np.isnan(ex) and k[t] + tf > flat_k:          # the bar that reaches 16:55 (last bar of the day)
                ex = c[t]
            if not np.isnan(ex):
                out[nt, 0] = pos; out[nt, 1] = entry; out[nt, 2] = ex; out[nt, 3] = t; out[nt, 4] = risk; out[nt, 5] = best
                nt += 1; pos = 0
            elif be and best >= risk:                          # break-even: stop to entry from the next bar
                stop = entry
        # ---- swings confirmed N bars later
        if t >= 2 * N:
            p = t - N
            isH = True; isL = True
            for j in range(p - N, p + N + 1):
                if j != p:
                    if h[j] >= h[p]: isH = False
                    if l[j] <= l[p]: isL = False
            if isH: lastSH = h[p]; lastSHbar = p
            if isL: lastSL = l[p]; lastSLbar = p
        goL = False; goS = False
        # ---- buy setup
        if bS == 0:
            if not np.isnan(lastSH) and lastSH != usedSH and c[t] > lastSH:
                ext = t
                for j in range(lastSHbar, t + 1):
                    if l[j] < l[ext]: ext = j
                ob = -1
                for j in range(ext, max(ext - 11, lastSHbar - 1), -1):
                    if c[j] < o[j]:
                        ob = j; break
                if ob >= 0:
                    bLo = min(l[ob], l[ext]); bHi = h[ob]
                else:
                    bLo = l[ext]; bHi = l[ext] + 0.25 * (h[t] - l[ext])
                bH1 = h[t]; bStart = t; usedSH = lastSH; bS = 1
        elif bS == 1:
            if c[t] < bLo or t - bStart > maxwait: bS = 0
            elif l[t] <= bHi: bTap = l[t]; bS = 2
            else: bH1 = max(bH1, h[t])
        else:
            bTap = min(bTap, l[t])
            if c[t] < bLo or t - bStart > maxwait: bS = 0
            elif c[t] > bH1:
                goL = True; bS = 0
        # ---- sell setup (mirror)
        if sS == 0:
            if not np.isnan(lastSL) and lastSL != usedSL and c[t] < lastSL:
                ext = t
                for j in range(lastSLbar, t + 1):
                    if h[j] > h[ext]: ext = j
                ob = -1
                for j in range(ext, max(ext - 11, lastSLbar - 1), -1):
                    if c[j] > o[j]:
                        ob = j; break
                if ob >= 0:
                    sHi = max(h[ob], h[ext]); sLo = l[ob]
                else:
                    sHi = h[ext]; sLo = h[ext] - 0.25 * (h[ext] - l[t])
                sL1 = l[t]; sStart = t; usedSL = lastSL; sS = 1
        elif sS == 1:
            if c[t] > sHi or t - sStart > maxwait: sS = 0
            elif h[t] >= sLo: sTap = h[t]; sS = 2
            else: sL1 = min(sL1, l[t])
        else:
            sTap = max(sTap, h[t])
            if c[t] > sHi or t - sStart > maxwait: sS = 0
            elif c[t] < sL1:
                goS = True; sS = 0
        # ---- enter at this bar's close
        if pos == 0 and not np.isnan(atr[t]):
            hok = (not use_hours) or (k[t] >= 540 and k[t] < 1080)
            notend = not (k[t] + tf > flat_k)
            if hok and notend:
                if goL and bias[t] >= 0:
                    st = (bTap if tapstop else min(bLo, bTap)) - 0.1 * atr[t]
                    if c[t] - st > 0:
                        pos = 1; entry = c[t]; stop = st; risk = c[t] - st; tgt = c[t] + R * risk; best = 0.0
                elif goS and bias[t] <= 0:
                    st = (sTap if tapstop else max(sHi, sTap)) + 0.1 * atr[t]
                    if st - c[t] > 0:
                        pos = -1; entry = c[t]; stop = st; risk = st - c[t]; tgt = c[t] - R * risk; best = 0.0
    return out[:nt]


def wilder_atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


class Chart:
    def __init__(self, m, market, tfname):
        b = bars(m, TFS[tfname])
        self.market, self.tf = market, tfname
        self.o, self.h, self.l, self.c = (b[x].to_numpy(float) for x in "ohlc")
        self.k = b["k"].to_numpy(np.int64); self.day = b["day"].to_numpy(np.int64)
        self.atr = wilder_atr(self.h, self.l, self.c)
        self.fvg, self.ema = bias_arrays_from(self.day, self.k, self.o, self.h, self.l, self.c)
        self.udays, self.di = np.unique(self.day, return_inverse=True)
        self.dper = np.where(self.udays < P2[0], 0, np.where(self.udays < P2[1], 1, 2))


def run_one(ch, prm, cost, o=None, h=None, l=None, c=None, fvg=None, ema=None, atr=None):
    o = ch.o if o is None else o; h = ch.h if h is None else h; l = ch.l if l is None else l; c = ch.c if c is None else c
    bias = {"none": np.zeros(len(c)), "fvg4h": ch.fvg if fvg is None else fvg, "ema4h": ch.ema if ema is None else ema}[prm["bias"]]
    tr = sim(o, h, l, c, ch.k, ch.atr if atr is None else atr, bias, prm["N"], prm["R"], prm["hours"] == "03-12", 1375, 200, TFS[ch.tf],
             prm.get("stop", "zone") == "tap", prm.get("be", "off") == "1R")
    pnl = np.zeros(len(ch.udays))
    if len(tr):
        g = (tr[:, 0] * (tr[:, 2] / tr[:, 1] - 1) - cost) * 100
        np.add.at(pnl, ch.di[tr[:, 3].astype(np.int64)], g)
    return tr, pnl


def sharpe(x):
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def combos():
    names = list(GRID)
    for ix in itertools.product(*[range(len(v)) for v in GRID.values()]):
        yield ix, {n: GRID[n][i] for n, i in zip(names, ix)}


def robust(sh):
    sc = {}
    for ix in sh:
        vals = [sh[ix]]
        for dmn in range(len(ix)):
            for st in (-1, 1):
                j = list(ix); j[dmn] += st; j = tuple(j)
                if j in sh: vals.append(sh[j])
        sc[ix] = float(np.mean(vals))
    return sc


def main():
    t0 = time.time(); rows = []
    markets = [m for m in ("NQ", "ES", "GOLD") if m != "GOLD" or (ROOT / "vendor_input" / "dukascopy_gold" / "GOLD_1m_backadjusted.parquet").exists()]
    for mk in markets:
        m = minutes(mk)
        for tfname in TFS:
            ch = Chart(m, mk, tfname)
            sh1 = {}
            res = {}
            for ix, prm in combos():
                for cost in COSTS:
                    tr, pnl = run_one(ch, prm, cost)
                    row = {"market": mk, "tf": tfname, **prm, "cost": cost, "ix": json.dumps(ix)}
                    for p in range(3):
                        x = pnl[ch.dper == p]; eq = np.cumsum(x)
                        sel = np.isin(ch.di[tr[:, 3].astype(np.int64)], np.flatnonzero(ch.dper == p)) if len(tr) else np.zeros(0, bool)
                        r_mult = (tr[sel, 0] * (tr[sel, 2] - tr[sel, 1]) / tr[sel, 4]) if sel.any() else np.zeros(0)
                        best_r = (tr[sel, 5] / tr[sel, 4]) if sel.any() else np.zeros(0)
                        row.update({f"p{p+1}_sum": round(float(x.sum()), 2), f"p{p+1}_sharpe": round(sharpe(x), 3),
                                    f"p{p+1}_dd": round(float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0, 2),
                                    f"p{p+1}_trades": int(sel.sum()), f"p{p+1}_win": round(float((r_mult > 0).mean()), 3) if sel.any() else None,
                                    f"p{p+1}_R_real": round(float(r_mult.sum()), 1), f"p{p+1}_R_video_way": round(float(best_r.sum()), 1)})
                    if cost == COSTS[0]:
                        sh1[ix] = row["p1_sharpe"]
                    rows.append(row)
            sc = robust(sh1)
            for r in rows:
                if r["market"] == mk and r["tf"] == tfname:
                    r["robust_p1"] = round(sc[tuple(json.loads(r["ix"]))], 3)
            print(f"{time.time()-t0:6.0f}s", mk, tfname, flush=True)
    df = pd.DataFrame(rows); df.to_csv(OUT / "all_versions.csv.gz", index=False)
    lo = df[df.cost == COSTS[0]]
    pk = lo.sort_values("robust_p1").groupby(["market", "tf"]).tail(1).copy()
    pk["holds"] = (pk.p2_sum > 0) & (pk.p3_sum > 0) & (pk.p2_sharpe >= 0.5) & (pk.p3_sharpe >= 0.5)
    pk.to_csv(OUT / "picks.csv", index=False)
    print(pk.to_string())


def slot_shuffle(ch, rng):
    """Periods 2+3: each bar's moves replaced by the same time-of-day bar from a random day (round 7's method)."""
    n1 = int(np.searchsorted(ch.day, P2[0]))
    g = np.r_[0.0, np.log(ch.o[1:] / ch.c[:-1])]
    hh, ll, cc = np.log(ch.h / ch.o), np.log(ch.l / ch.o), np.log(ch.c / ch.o)
    idx = np.arange(len(ch.c))
    seg_k = ch.k[n1:]
    for kk in np.unique(seg_k):
        pool = n1 + np.flatnonzero(seg_k == kk)
        idx[pool] = rng.choice(pool, size=len(pool), replace=True)
    newday = np.r_[True, ch.day[1:] != ch.day[:-1]]
    gg = g[idx].copy(); first = np.flatnonzero(newday[n1:]) + n1; gg[first] = g[first]
    o, h, l, c = ch.o.copy(), ch.h.copy(), ch.l.copy(), ch.c.copy()
    seg = np.arange(n1, len(c))
    logc = np.log(ch.c[n1 - 1]) + np.cumsum(gg[seg] + cc[idx[seg]]); logo = logc - cc[idx[seg]]
    o[seg] = np.exp(logo); c[seg] = np.exp(logc); h[seg] = np.exp(logo + hh[idx[seg]]); l[seg] = np.exp(logo + ll[idx[seg]])
    h = np.maximum(h, np.maximum(o, c)); l = np.minimum(l, np.minimum(o, c))
    fvg, ema = bias_arrays_from(ch.day, ch.k, o, h, l, c)
    return o, h, l, c, fvg, ema, wilder_atr(h, l, c)


def familywise(nshuf=300):
    """Max over all picks of the later-period Sharpe on slot-shuffled data vs each pick's real one (round 7)."""
    pk = pd.read_csv(OUT / "picks.csv")
    cache = {}; mins = {}
    real = []
    for _, r in pk.iterrows():
        key = (r.market, r.tf)
        if r.market not in mins:
            mins[r.market] = minutes(r.market)
        if key not in cache:
            cache[key] = Chart(mins[r.market], r.market, r.tf)
        ch = cache[key]
        prm = {"N": int(r.N), "R": float(r.R), "bias": r.bias, "hours": r.hours, "stop": r.stop, "be": r.be}
        _, pnl = run_one(ch, prm, COSTS[0]); real.append(sharpe(pnl[ch.dper >= 1]))
    pk["oos_real"] = np.round(real, 3)
    rng = np.random.default_rng(20220103)
    sims = np.zeros((nshuf, len(pk)))
    for i in range(nshuf):
        for (mk, tf), ch in cache.items():
            o, h, l, c, fvg, ema, atr = slot_shuffle(ch, rng)
            for j, (_, r) in enumerate(pk.iterrows()):
                if r.market == mk and r.tf == tf:
                    prm = {"N": int(r.N), "R": float(r.R), "bias": r.bias, "hours": r.hours, "stop": r.stop, "be": r.be}
                    _, pnl = run_one(ch, prm, COSTS[0], o, h, l, c, fvg, ema, atr)
                    sims[i, j] = sharpe(pnl[ch.dper >= 1])
        if i % 100 == 99:
            print("shuffles", i + 1, flush=True)
    mx = sims.max(axis=1)
    pk["single_p"] = [(1 + (sims[:, j] >= pk.oos_real.iloc[j]).sum()) / (1 + nshuf) for j in range(len(pk))]
    pk["familywise_p"] = [(1 + (mx >= v).sum()) / (1 + nshuf) for v in pk.oos_real]
    pk.to_csv(OUT / "picks_tested.csv", index=False)
    print(pk[["market", "tf", "N", "R", "bias", "hours", "stop", "be", "p1_sharpe", "p2_sharpe", "p3_sharpe", "oos_real", "single_p", "familywise_p"]].to_string())


if __name__ == "__main__" and sys.argv[1:] == ["run"]:
    main()
elif __name__ == "__main__" and sys.argv[1:] == ["test"]:
    familywise()
