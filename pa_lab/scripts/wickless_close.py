"""Wickless candle: 'enter at the close' variant + tap rates. See DECLARATION.md addendum."""
import sys, itertools, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wickless_backtest as wb  # noqa: E402
OUT = Path(__file__).resolve().parents[1] / "results" / "wickless"

@njit(cache=True)
def sim_close(mO, mH, mL, mC, bfirst, blast, bH, bL, sig, atr, stop_kind, stop_n, stop_m, k, maxhold):
    nbars = len(bfirst)
    out = np.zeros((nbars + 10, 4)); n = 0
    pos = 0; entry = 0.0; stop = 0.0; tgt = 0.0; ebar = 0
    for b in range(nbars):
        for i in range(bfirst[b], blast[b] + 1):
            if pos == 1:
                if mL[i] <= stop:
                    out[n, 0] = 1; out[n, 1] = entry; out[n, 2] = min(stop, mO[i]); out[n, 3] = i; n += 1; pos = 0
                elif mH[i] >= tgt:
                    out[n, 0] = 1; out[n, 1] = entry; out[n, 2] = max(tgt, mO[i]); out[n, 3] = i; n += 1; pos = 0
            elif pos == -1:
                if mH[i] >= stop:
                    out[n, 0] = -1; out[n, 1] = entry; out[n, 2] = max(stop, mO[i]); out[n, 3] = i; n += 1; pos = 0
                elif mL[i] <= tgt:
                    out[n, 0] = -1; out[n, 1] = entry; out[n, 2] = min(tgt, mO[i]); out[n, 3] = i; n += 1; pos = 0
        if pos != 0 and b - ebar >= maxhold:
            i = blast[b]; out[n, 0] = pos; out[n, 1] = entry; out[n, 2] = mC[i]; out[n, 3] = i; n += 1; pos = 0
        s = sig[b]
        if s != 0 and pos == 0:
            px = mC[blast[b]]; a = atr[b]
            if stop_kind == 0:
                lo = max(0, b - stop_n + 1)
                if s == 1:
                    ref = 1e18
                    for j in range(lo, b + 1):
                        ref = min(ref, bL[j])
                    st = ref - 0.1 * a
                    if px - st < 0.25 * a:
                        st = px - 0.25 * a
                else:
                    ref = -1e18
                    for j in range(lo, b + 1):
                        ref = max(ref, bH[j])
                    st = ref + 0.1 * a
                    if st - px < 0.25 * a:
                        st = px + 0.25 * a
            else:
                st = px - s * stop_m * a
            risk = abs(px - st)
            if risk > 0:
                pos = s; entry = px; stop = st; tgt = px + s * k * risk; ebar = b
    return out[:n]

def main():
    rows, taps = [], []
    for market in ("NQ", "ES"):
        m = wb.minutes(market)
        for kind in ("futures", "stock"):
            for tfname, tf in wb.TFS.items():
                (mO, mH, mL, mC, mday), b = wb.make_bars(m, kind, tf)
                bf, bl = b["first"].to_numpy(np.int64), b["last"].to_numpy(np.int64)
                o, h, l, c = (b[x].to_numpy(float) for x in "ohlc")
                raw = np.where((c > o) & (o == l), 1, np.where((c < o) & (o == h), -1, 0))
                # tap rates: does price come back to the open within 10 / 50 bars?
                idx = np.flatnonzero(raw != 0)
                for W_ in (10, 50):
                    hit = []
                    for j in idx:
                        seg = slice(j + 1, min(j + 1 + W_, len(c)))
                        hit.append((l[seg] <= o[j]).any() if raw[j] == 1 else (h[seg] >= o[j]).any())
                    taps.append({"market": market, "kind": kind, "tf": tfname, "within_bars": W_, "candles": len(idx), "tapped_%": round(100 * float(np.mean(hit)), 1)})
                pc = np.r_[c[0], c[:-1]]
                tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
                atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
                e20, e50, e200 = wb.ema(c, 20), wb.ema(c, 50), wb.ema(c, 200)
                trend = {"none": np.ones(len(c)) * 2, "ema200": np.sign(c - e200), "ema50_200": np.sign(e50 - e200), "ema20_50": np.sign(e20 - e50)}
                warm = np.arange(len(c)) < 200
                udays = np.unique(mday)
                dper = wb.period_index(np.array([dt.date.fromordinal(int(x)) for x in udays]), kind)
                didx = {d: i for i, d in enumerate(udays)}
                for tname in wb.TRENDS:
                    t = trend[tname]
                    sig = np.where(warm, 0, np.where((t == 2) | (t == raw), raw, 0)).astype(np.int64)
                    for sname, kk in itertools.product(wb.STOPS, wb.TGTS):
                        sk = 0 if sname.startswith("swing") else 1
                        sn = int(sname[5:]) if sk == 0 else 0
                        sm = float(sname[3:]) if sk == 1 else 0.0
                        trd = sim_close(mO, mH, mL, mC, bf, bl, h, l, sig, atr, sk, sn, sm, kk, wb.MAXHOLD)
                        gross = trd[:, 0] * (trd[:, 2] / trd[:, 1] - 1)
                        di = np.array([didx[mday[int(i)]] for i in trd[:, 3]], dtype=np.int64)
                        tper = dper[di] if len(trd) else np.zeros(0, np.int64)
                        r = (gross - 0.00005) * 100
                        daily = np.bincount(di, weights=r, minlength=len(udays)) if len(trd) else np.zeros(len(udays))
                        row = {"market": market, "kind": kind, "tf": tfname, "trend": tname, "stop": sname, "target": kk}
                        for p in range(3):
                            s_, sh_, dd_ = wb.stats(pd.Series(daily[dper == p]))
                            tp = tper == p
                            row.update({f"p{p+1}_sum": s_, f"p{p+1}_sharpe": sh_, f"p{p+1}_trades": int(tp.sum()),
                                        f"p{p+1}_win": round(float((r[tp] > 0).mean()), 3) if tp.any() else None})
                        rows.append(row)
                print(market, kind, tfname, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "close_results.csv", index=False)
    pd.DataFrame(taps).to_csv(OUT / "tap_rates.csv", index=False)

if __name__ == "__main__":
    main()
