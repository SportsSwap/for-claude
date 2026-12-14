"""2 Breaks 1 Tap, round 2 (DECLARATION_round2.md): the video's unstated details, 25,920 versions per chart,
real micro-futures costs, results in dollars per contract. Local only.

    LAB_UNLOCK=final_test python -I tb2.py run      # full search (multiprocessing)
    python -I tb2.py synthetic                       # random-walk check: no edge must come out
"""
import sys, os, time, math, itertools, json, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/for-claude/pa_lab")
sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts" / "two_breaks"), str(HERE)]
import two_breaks as tb

OUT = ROOT / "results" / "two_breaks" / "round2"; OUT.mkdir(exist_ok=True)
P2 = (dt.date(2021, 10, 1).toordinal(), dt.date(2024, 8, 1).toordinal())
COST_PTS = {"NQ": 1.12, "ES": 0.75}
USD_PT = {"NQ": 2.0, "ES": 5.0}
TFS = {"5m": 5, "15m": 15, "30m": 30, "1h": 60}
GRID = {"N": [2, 3, 5], "zone": ["candle", "body", "halfleg"], "tap": ["edge", "mid"], "cancel": ["close", "wick"],
        "stop": ["zone", "tap"], "buf": [0.0, 0.1, 0.3], "R": [1.0, 1.5, 2.0, 3.0, 4.0], "wait": [50, 200],
        "bias": ["none", "fvg4h", "ema4h"], "hours": ["all", "03-12"], "be": ["off", "1R"]}
NAMES = list(GRID)


@njit(cache=True)
def sim(o, h, l, c, k, atr, bias, N, R, hours, flat_k, maxwait, tf, zmode, tapmid, wickcancel, tapstop, buf, be):
    n = len(c)
    out = np.zeros((n // 3 + 10, 6)); nt = 0
    lastSH = np.nan; lastSHbar = -1; lastSL = np.nan; lastSLbar = -1
    usedSH = np.nan; usedSL = np.nan
    bS = 0; bLo = 0.0; bHi = 0.0; bH1 = 0.0; bTap = 0.0; bStart = 0
    sS = 0; sLo = 0.0; sHi = 0.0; sL1 = 0.0; sTap = 0.0; sStart = 0
    pos = 0; entry = 0.0; stop = 0.0; tgt = 0.0; risk = 0.0; best = 0.0
    for t in range(n):
        if pos != 0:
            ex = np.nan
            if pos == 1:
                best = max(best, h[t] - entry)
                if o[t] <= stop: ex = o[t]
                elif l[t] <= stop: ex = stop
                elif o[t] >= tgt: ex = o[t]
                elif h[t] > tgt: ex = tgt                       # a target fills only if price trades THROUGH it
            else:
                best = max(best, entry - l[t])
                if o[t] >= stop: ex = o[t]
                elif h[t] >= stop: ex = stop
                elif o[t] <= tgt: ex = o[t]
                elif l[t] < tgt: ex = tgt
            if np.isnan(ex) and k[t] + tf > flat_k:
                ex = c[t]
            if not np.isnan(ex):
                out[nt, 0] = pos; out[nt, 1] = entry; out[nt, 2] = ex; out[nt, 3] = t; out[nt, 4] = risk; out[nt, 5] = best
                nt += 1; pos = 0
            elif be and best >= risk:
                stop = entry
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
        # ---- buys
        if bS == 0:
            if not np.isnan(lastSH) and lastSH != usedSH and c[t] > lastSH:
                ext = t
                for j in range(lastSHbar, t + 1):
                    if l[j] < l[ext]: ext = j
                ob = -1
                for j in range(ext, max(ext - 11, lastSHbar - 1), -1):
                    if c[j] < o[j]:
                        ob = j; break
                if zmode == 2 or ob < 0:
                    bLo = l[ext]; bHi = l[ext] + (0.5 if zmode == 2 else 0.25) * (h[t] - l[ext])
                elif zmode == 0:
                    bLo = min(l[ob], l[ext]); bHi = h[ob]
                else:
                    bLo = min(o[ob], c[ob]); bHi = max(o[ob], c[ob])
                bH1 = h[t]; bStart = t; usedSH = lastSH; bS = 1
        elif bS == 1:
            lvl = (bLo + bHi) / 2 if tapmid else bHi
            if (l[t] < bLo if wickcancel else c[t] < bLo) or t - bStart > maxwait: bS = 0
            elif l[t] <= lvl: bTap = l[t]; bS = 2
            else: bH1 = max(bH1, h[t])
        else:
            bTap = min(bTap, l[t])
            if (l[t] < bLo if wickcancel else c[t] < bLo) or t - bStart > maxwait: bS = 0
            elif c[t] > bH1:
                goL = True; bS = 0
        # ---- sells (mirror)
        if sS == 0:
            if not np.isnan(lastSL) and lastSL != usedSL and c[t] < lastSL:
                ext = t
                for j in range(lastSLbar, t + 1):
                    if h[j] > h[ext]: ext = j
                ob = -1
                for j in range(ext, max(ext - 11, lastSLbar - 1), -1):
                    if c[j] > o[j]:
                        ob = j; break
                if zmode == 2 or ob < 0:
                    sHi = h[ext]; sLo = h[ext] - (0.5 if zmode == 2 else 0.25) * (h[ext] - l[t])
                elif zmode == 0:
                    sHi = max(h[ob], h[ext]); sLo = l[ob]
                else:
                    sHi = max(o[ob], c[ob]); sLo = min(o[ob], c[ob])
                sL1 = l[t]; sStart = t; usedSL = lastSL; sS = 1
        elif sS == 1:
            lvl = (sLo + sHi) / 2 if tapmid else sLo
            if (h[t] > sHi if wickcancel else c[t] > sHi) or t - sStart > maxwait: sS = 0
            elif h[t] >= lvl: sTap = h[t]; sS = 2
            else: sL1 = min(sL1, l[t])
        else:
            sTap = max(sTap, h[t])
            if (h[t] > sHi if wickcancel else c[t] > sHi) or t - sStart > maxwait: sS = 0
            elif c[t] < sL1:
                goS = True; sS = 0
        if pos == 0 and not np.isnan(atr[t]):
            hok = (not hours) or (k[t] >= 540 and k[t] < 1080)
            if hok and not (k[t] + tf > flat_k):
                if goL and bias[t] >= 0:
                    st = (bTap if tapstop else min(bLo, bTap)) - buf * atr[t]
                    if c[t] - st > 0:
                        pos = 1; entry = c[t]; stop = st; risk = c[t] - st; tgt = c[t] + R * risk; best = 0.0
                elif goS and bias[t] <= 0:
                    st = (sTap if tapstop else max(sHi, sTap)) + buf * atr[t]
                    if st - c[t] > 0:
                        pos = -1; entry = c[t]; stop = st; risk = st - c[t]; tgt = c[t] - R * risk; best = 0.0
    return out[:nt]


def combos():
    for ix in itertools.product(*[range(len(v)) for v in GRID.values()]):
        yield ix, {n: GRID[n][i] for n, i in zip(NAMES, ix)}


def run_one(ch, prm, mk, arrs=None):
    o, h, l, c, fvg, ema, atr = arrs if arrs is not None else (ch.o, ch.h, ch.l, ch.c, ch.fvg, ch.ema, ch.atr)
    bias = {"none": np.zeros(len(c)), "fvg4h": fvg, "ema4h": ema}[prm["bias"]]
    tr = sim(o, h, l, c, ch.k, atr, bias, prm["N"], prm["R"], prm["hours"] == "03-12", 1375, prm["wait"],
             tb.TFS[ch.tf], {"candle": 0, "body": 1, "halfleg": 2}[prm["zone"]], prm["tap"] == "mid",
             prm["cancel"] == "wick", prm["stop"] == "tap", prm["buf"], prm["be"] == "1R")
    return tr


def stats(ch, tr, mk):
    """Per period: trades, win, avg R net, $ sum, $ daily Sharpe, $ drawdown; plus buys/sells and top-1% removed."""
    cost = COST_PTS[mk]; usd = USD_PT[mk]
    nd = len(ch.udays)
    res = {}
    if len(tr):
        pts = tr[:, 0] * (tr[:, 2] - tr[:, 1]) - cost
        rnet = pts / tr[:, 4]
        dol = pts * usd
        di = ch.di[tr[:, 3].astype(np.int64)]
        per = ch.dper[di]
    for p in range(3):
        dmask = ch.dper == p
        if len(tr):
            sel = per == p
            daily = np.bincount(di[sel], weights=dol[sel], minlength=nd)[dmask]
            r = rnet[sel]
        else:
            daily = np.zeros(dmask.sum()); r = np.zeros(0)
        sd = daily.std(ddof=1)
        eq = np.cumsum(daily)
        res.update({f"p{p+1}_n": int(len(r)), f"p{p+1}_win": round(float((r > 0).mean()), 3) if len(r) else np.nan,
                    f"p{p+1}_R": round(float(r.mean()), 4) if len(r) else np.nan, f"p{p+1}_usd": round(float(daily.sum()), 1),
                    f"p{p+1}_sh": round(float(daily.mean() / sd * math.sqrt(252)), 3) if sd > 0 else 0.0,
                    f"p{p+1}_dd": round(float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()), 1) if len(eq) else 0.0})
    return res


# ------------------------------------------------------------------ parallel search
_CH = {}


def _work(args):
    key, ixs = args
    ch = _CH[key]; mk = key[0]
    rows = []
    allc = list(combos())
    for i in ixs:
        ix, prm = allc[i]
        tr = run_one(ch, prm, mk)
        rows.append({"market": mk, "tf": key[1], "ix": json.dumps(ix), **prm, **stats(ch, tr, mk)})
    return rows


def search(markets_minutes, tfs=TFS, procs=int(os.environ.get("PROCS", 3)), tag="real"):
    import multiprocessing as mp
    t0 = time.time()
    for mk, m in markets_minutes.items():
        for tf in tfs:
            _CH[(mk, tf)] = tb.Chart(m, mk, tf)
    print(f"{time.time()-t0:.0f}s charts built", flush=True)
    ncomb = int(np.prod([len(v) for v in GRID.values()]))
    allrows = []
    ctx = mp.get_context("fork")
    with ctx.Pool(procs) as pool:
        for key in _CH:
            chunks = [(key, list(range(i, min(i + 540, ncomb)))) for i in range(0, ncomb, 540)]
            for rows in pool.imap_unordered(_work, chunks):
                allrows.extend(rows)
            print(f"{time.time()-t0:6.0f}s {key} done", flush=True)
            pd.DataFrame(allrows).to_csv(OUT / f"versions_{tag}.csv.gz", index=False)
    return pd.DataFrame(allrows)


def robust_pick(df, min_p1=100):
    out = []
    for (mk, tf), d in df.groupby(["market", "tf"]):
        sh = {tuple(json.loads(x)): s for x, s in zip(d.ix, d.p1_sh)}
        ok = {tuple(json.loads(x)): n >= min_p1 for x, n in zip(d.ix, d.p1_n)}
        best, bix = -9, None
        for ix, s in sh.items():
            if not ok[ix]:
                continue
            vals = [s]
            for dmn in range(len(ix)):
                for st in (-1, 1):
                    j = list(ix); j[dmn] += st; j = tuple(j)
                    if j in sh: vals.append(sh[j])
            sc = float(np.mean(vals))
            if sc > best:
                best, bix = sc, ix
        if bix is None:
            continue
        row = d[d.ix == json.dumps(list(bix))].iloc[0].to_dict(); row["robust_p1"] = round(best, 3)
        out.append(row)
    return pd.DataFrame(out)


def deflated_sharpe(sr_ann, n_days, n_trials, sr_ann_all_trials_sd, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014): probability the true Sharpe > 0 after picking the best of n_trials."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sr_ann_all_trials_sd / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


def cached_market_minutes():
    import fetch_dukascopy as fd
    from cache_loader import cached_minutes
    out = {}
    for mk, sym in fd.INSTR.items():
        m = cached_minutes(sym)
        for c in ("open", "high", "low", "close"):
            m[c] = (m[c] / 0.25).round() * 0.25
        m["et"] = m["ts_event"].dt.tz_convert("America/New_York")
        m = m[(m.et >= pd.Timestamp("2013-01-01", tz="America/New_York")) & (m.et < pd.Timestamp("2026-11-07", tz="America/New_York"))]
        out[mk] = m.reset_index(drop=True)
    return out


def synthetic_minutes():
    import lab_checks as lc
    out = {}
    for mk, seed in (("NQ", 21), ("ES", 22)):
        m = lc.random_walk_bars(1900, seed=seed, start="2019-06-03")
        m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
        base = 10000.0 if mk == "NQ" else 4000.0
        f = base / m["close"].iloc[0]
        for c in ("open", "high", "low", "close"):
            m[c] = ((m[c] * f) / 0.25).round() * 0.25
        m["et"] = m["ts_event"].dt.tz_convert("America/New_York")
        out[mk] = m.reset_index(drop=True)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "synthetic":
        global_tfs = {"15m": 15, "1h": 60}
        df = search(synthetic_minutes(), tfs=global_tfs, tag="synthetic")
        for (mk, tf), d in df.groupby(["market", "tf"]):
            allR = (d.p1_R.fillna(0) * d.p1_n + d.p2_R.fillna(0) * d.p2_n + d.p3_R.fillna(0) * d.p3_n) / (d.p1_n + d.p2_n + d.p3_n).clip(lower=1)
            print(mk, tf, "versions", len(d), "median avg R net", round(allR.median(), 4),
                  "share positive in p2&p3", round(((d.p2_usd > 0) & (d.p3_usd > 0)).mean(), 3))
    elif cmd == "run":
        from lab import guard
        with guard.unlock("final_test"):
            mm = cached_market_minutes()
        df = search(mm, tag="real")
        pk = robust_pick(df)
        pk.to_csv(OUT / "picks_real.csv", index=False)
        print(pk.to_string())
