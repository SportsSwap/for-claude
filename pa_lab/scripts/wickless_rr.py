"""Wickless candles: profit:loss ratios and smaller stops on 1/5/15/60-minute charts. DECLARATION addendum 2."""
import sys, itertools, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wickless_backtest as wb  # noqa: E402
OUT = Path(__file__).resolve().parents[1] / "results" / "wickless"
TFS = {"1m": 1, "5m": 5, "15m": 15, "1h": 60}
STOPS = ["atr0.1", "atr0.25", "atr0.5", "atr1", "swing3", "swing5", "swing10"]
RRS = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]

def main():
    rows = []
    for market in ("NQ", "ES"):
        m = wb.minutes(market)
        for kind in ("futures", "stock"):
            for tfname, tf in TFS.items():
                (mO, mH, mL, mC, mday), b = wb.make_bars(m, kind, tf)
                bf, bl = b["first"].to_numpy(np.int64), b["last"].to_numpy(np.int64)
                o, h, l, c = (b[x].to_numpy(float) for x in "ohlc")
                raw = np.where((c > o) & (o == l), 1, np.where((c < o) & (o == h), -1, 0))
                pc = np.r_[c[0], c[:-1]]
                tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
                atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
                t = np.sign(c - wb.ema(c, 200))
                sig = np.where(np.arange(len(c)) < 200, 0, np.where(t == raw, raw, 0)).astype(np.int64)
                udays = np.unique(mday)
                dper = wb.period_index(np.array([dt.date.fromordinal(int(x)) for x in udays]), kind)
                pos_of = np.searchsorted(udays, mday)
                for sname, kk in itertools.product(STOPS, RRS):
                    sk = 0 if sname.startswith("swing") else 1
                    sn = int(sname[5:]) if sk == 0 else 0
                    sm = float(sname[3:]) if sk == 1 else 0.0
                    trd = wb.sim(mO, mH, mL, mC, bf, bl, h, l, sig, o.copy(), atr, 0, sk, sn, sm, kk, 50, wb.MAXHOLD)
                    gross = trd[:, 0] * (trd[:, 2] / trd[:, 1] - 1)
                    di = pos_of[trd[:, 3].astype(np.int64)] if len(trd) else np.zeros(0, np.int64)
                    tper = dper[di] if len(trd) else np.zeros(0, np.int64)
                    risk_pct = np.zeros(0)
                    for cost in wb.COSTS:
                        r = (gross - cost) * 100
                        daily = np.bincount(di, weights=r, minlength=len(udays)) if len(trd) else np.zeros(len(udays))
                        row = {"market": market, "kind": kind, "tf": tfname, "stop": sname, "rr": kk, "cost": cost,
                               "avg_loss_%": round(float(-r[r < 0].mean()), 3) if (r < 0).any() else 0.0}
                        for p in range(3):
                            s_, sh_, dd_ = wb.stats(pd.Series(daily[dper == p]))
                            tp = tper == p
                            row.update({f"p{p+1}_sum": s_, f"p{p+1}_sharpe": sh_, f"p{p+1}_dd": dd_, f"p{p+1}_trades": int(tp.sum()),
                                        f"p{p+1}_win": round(float((r[tp] > 0).mean()), 3) if tp.any() else None})
                        rows.append(row)
                print(market, kind, tfname, "bars", len(c), "wickless %.1f%%" % (100 * (raw != 0).mean()), flush=True)
    pd.DataFrame(rows).to_csv(OUT / "rr_results.csv", index=False)

if __name__ == "__main__":
    main()
