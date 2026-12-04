"""Wickless candle entry model. See results/wickless/declaration.md. Run from pa_lab with LAB_UNLOCK=final_test."""
import sys, math, itertools, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
LAB = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(LAB)); sys.path.insert(0, str(LAB / "scripts"))
import noise_band_qqq as nb  # noqa: E402
OUT = Path(__file__).resolve().parents[1] / "results" / "wickless"
TICK = 0.25
TFS = {"1h": 60, "2h": 120, "4h": 240, "1D": 0}
TRENDS = ["none", "ema200", "ema50_200", "ema20_50"]
CLUSTERS = {"newest": 0, "first": 1, "skip": 2}
STOPS = ["swing5", "swing10", "swing20", "atr0.5", "atr1", "atr1.5", "atr2", "atr3"]
TGTS = [1.0, 1.5, 2.0]
EXPIRY = [10, 50]
MAXHOLD = 100
COSTS = (0.00005, 0.0002)
P2 = (dt.date(2021, 10, 1), dt.date(2024, 8, 1))   # starts of period 2 and 3


def minutes(market):
    m = nb.load_minutes(market)
    et = m["ts_event"].dt.tz_convert("America/New_York")
    for c in ("open", "high", "low", "close"):
        m[c] = (m[c] / TICK).round() * TICK
    m["et"] = et
    return m


def make_bars(m, kind, tf):
    """Returns minute arrays (O,H,L,C, day) used for simulation and the bar table with first/last minute index."""
    et = m["et"]
    hm = et.dt.hour * 60 + et.dt.minute
    if kind == "stock":
        k = (hm - 570).to_numpy()
        keep = (k >= 0) & (k < 390)
        mm = m.loc[keep].reset_index(drop=True)
        k = k[keep]
        day = mm["et"].dt.date.to_numpy()
    else:
        mm = m[m["et"] >= pd.Timestamp("2019-01-01", tz="America/New_York")].reset_index(drop=True)
        hm2 = mm["et"].dt.hour * 60 + mm["et"].dt.minute
        k = ((hm2 - 1080) % 1440).to_numpy()
        day = (mm["et"] + pd.Timedelta(hours=6)).dt.date.to_numpy()     # trading day starts 18:00 the evening before
    slot = np.zeros(len(mm), dtype=np.int64) if tf == 0 else k // tf
    key = pd.Series(list(zip(day, slot)))
    bid = (key != key.shift()).cumsum().to_numpy() - 1
    g = pd.DataFrame({"bid": bid, "i": np.arange(len(mm)), "o": mm["open"], "h": mm["high"], "l": mm["low"], "c": mm["close"]})
    b = g.groupby("bid").agg(first=("i", "first"), last=("i", "last"), o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    mday = np.array([d.toordinal() for d in day], dtype=np.int64)
    return (mm["open"].to_numpy(float), mm["high"].to_numpy(float), mm["low"].to_numpy(float), mm["close"].to_numpy(float), mday), b


@njit(cache=True)
def sim(mO, mH, mL, mC, bfirst, blast, bH, bL, sig, level, atr, cluster, stop_kind, stop_n, stop_m, k, expiry, maxhold):
    """sig: +1 bullish wickless (buy zone), -1 bearish (sell zone), already trend-filtered. Returns trades:
    side, entry, exit, exit minute index."""
    nbars = len(bfirst)
    out = np.zeros((nbars + 10, 4)); n = 0
    zl = np.array([np.nan, np.nan]); zb = np.array([-1, -1])       # waiting level and its candle bar, [buy, sell]
    pos = 0; entry = 0.0; stop = 0.0; tgt = 0.0; ebar = 0
    for b in range(nbars):
        for i in range(bfirst[b], blast[b] + 1):
            if pos == 0:
                for z in range(2):
                    if np.isnan(zl[z]) or b > zb[z] + expiry:
                        continue
                    side = 1 if z == 0 else -1
                    L = zl[z]
                    hit = (mL[i] <= L) if side == 1 else (mH[i] >= L)
                    if hit:
                        px = min(L, mO[i]) if side == 1 else max(L, mO[i])
                        a = atr[zb[z]]
                        if stop_kind == 0:
                            lo = zb[z] - stop_n + 1
                            if lo < 0:
                                lo = 0
                            if side == 1:
                                ref = 1e18
                                for j in range(lo, b):
                                    ref = min(ref, bL[j])
                                st = ref - 0.1 * a
                                if px - st < 0.25 * a:
                                    st = px - 0.25 * a
                            else:
                                ref = -1e18
                                for j in range(lo, b):
                                    ref = max(ref, bH[j])
                                st = ref + 0.1 * a
                                if st - px < 0.25 * a:
                                    st = px + 0.25 * a
                        else:
                            st = px - side * stop_m * a
                        risk = abs(px - st)
                        zl[z] = np.nan
                        if risk <= 0 or np.isnan(risk):
                            continue
                        pos = side; entry = px; stop = st; tgt = px + side * k * risk; ebar = b
                        # stop can also be hit in the entry minute
                        if (side == 1 and mL[i] <= stop) or (side == -1 and mH[i] >= stop):
                            out[n, 0] = pos; out[n, 1] = entry; out[n, 2] = stop; out[n, 3] = i; n += 1; pos = 0
                        break
                continue
            # in a trade
            if pos == 1:
                if mL[i] <= stop:
                    ex = min(stop, mO[i]); out[n, 0] = 1; out[n, 1] = entry; out[n, 2] = ex; out[n, 3] = i; n += 1; pos = 0
                elif mH[i] >= tgt:
                    ex = max(tgt, mO[i]); out[n, 0] = 1; out[n, 1] = entry; out[n, 2] = ex; out[n, 3] = i; n += 1; pos = 0
            else:
                if mH[i] >= stop:
                    ex = max(stop, mO[i]); out[n, 0] = -1; out[n, 1] = entry; out[n, 2] = ex; out[n, 3] = i; n += 1; pos = 0
                elif mL[i] <= tgt:
                    ex = min(tgt, mO[i]); out[n, 0] = -1; out[n, 1] = entry; out[n, 2] = ex; out[n, 3] = i; n += 1; pos = 0
        if pos != 0 and b - ebar >= maxhold:
            i = blast[b]
            out[n, 0] = pos; out[n, 1] = entry; out[n, 2] = mC[i]; out[n, 3] = i; n += 1; pos = 0
        # new wickless candle at this bar's close
        s = sig[b]
        if s != 0:
            z = 0 if s == 1 else 1
            if cluster == 0:
                zl[z] = level[b]; zb[z] = b
            elif cluster == 1:
                if np.isnan(zl[z]) or b > zb[z] + expiry:
                    zl[z] = level[b]; zb[z] = b
            else:
                cnt = 0
                for j in range(max(0, b - 2), b + 1):
                    if sig[j] == s:
                        cnt += 1
                if cnt >= 2:
                    zl[z] = np.nan
                else:
                    zl[z] = level[b]; zb[z] = b
    return out[:n]


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def period_index(days, kind):
    p1 = dt.date(2019, 1, 1) if kind == "futures" else dt.date(2013, 1, 1)
    return np.where(days < p1, -1, np.where(days < P2[0], 0, np.where(days < P2[1], 1, 2)))


def stats(daily):
    sd = daily.std(ddof=1); eq = daily.cumsum()
    return (round(float(daily.sum()), 1), round(float(daily.mean() / sd * math.sqrt(252)), 2) if sd > 0 else 0.0,
            round(float((eq.cummax().clip(lower=0) - eq).max()), 1))


def main():
    rows = []
    for market in ("NQ", "ES"):
        m = minutes(market)
        for kind in ("futures", "stock"):
            for tfname, tf in TFS.items():
                (mO, mH, mL, mC, mday), b = make_bars(m, kind, tf)
                bf, bl = b["first"].to_numpy(np.int64), b["last"].to_numpy(np.int64)
                o, h, l, c = (b[x].to_numpy(float) for x in "ohlc")
                bear = (c < o) & (o == h)
                bull = (c > o) & (o == l)
                raw = np.where(bull, 1, np.where(bear, -1, 0))
                pc = np.r_[c[0], c[:-1]]
                tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
                atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
                e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
                trend = {"none": np.ones(len(c)) * 2, "ema200": np.sign(c - e200), "ema50_200": np.sign(e50 - e200), "ema20_50": np.sign(e20 - e50)}
                warm = np.arange(len(c)) < 200
                # calendar of days for Sharpe: every day with minutes
                udays = np.unique(mday)
                dper = period_index(np.array([dt.date.fromordinal(int(x)) for x in udays]), kind)
                didx = {d: i for i, d in enumerate(udays)}
                wick_rate = float((raw != 0).mean())
                for tname in TRENDS:
                    t = trend[tname]
                    sig = np.where(warm, 0, np.where((t == 2) | (t == raw), raw, 0)).astype(np.int64)
                    for (cname, cl), sname, kk, ex in itertools.product(CLUSTERS.items(), STOPS, TGTS, EXPIRY):
                        sk = 0 if sname.startswith("swing") else 1
                        sn = int(sname[5:]) if sk == 0 else 0
                        sm = float(sname[3:]) if sk == 1 else 0.0
                        trd = sim(mO, mH, mL, mC, bf, bl, h, l, sig, o.copy(), atr, cl, sk, sn, sm, kk, ex, MAXHOLD)
                        gross = trd[:, 0] * (trd[:, 2] / trd[:, 1] - 1) if len(trd) else np.zeros(0)
                        di = np.array([didx[mday[int(i)]] for i in trd[:, 3]], dtype=np.int64) if len(trd) else np.zeros(0, np.int64)
                        tper = dper[di] if len(trd) else np.zeros(0, np.int64)
                        for cost in COSTS:
                            r = (gross - cost) * 100
                            daily = np.bincount(di, weights=r, minlength=len(udays)) if len(trd) else np.zeros(len(udays))
                            row = {"market": market, "kind": kind, "tf": tfname, "trend": tname, "cluster": cname, "stop": sname,
                                   "target": kk, "expiry": ex, "cost": cost, "wickless_%_of_bars": round(100 * wick_rate, 1)}
                            for p in range(3):
                                sel = dper == p
                                s_, sh_, dd_ = stats(pd.Series(daily[sel]))
                                tp = tper == p
                                row.update({f"p{p+1}_sum": s_, f"p{p+1}_sharpe": sh_, f"p{p+1}_dd": dd_, f"p{p+1}_trades": int(tp.sum()),
                                            f"p{p+1}_win": round(float((r[tp] > 0).mean()), 3) if tp.any() else None})
                            rows.append(row)
                print(market, kind, tfname, "bars", len(c), "wickless", f"{100*wick_rate:.1f}%", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "all_results.csv", index=False)


if __name__ == "__main__":
    main()
