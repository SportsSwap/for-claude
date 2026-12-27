"""Step 3: how the Dukascopy 09:00-09:35 minutes look year by year; start-stamps; against Yahoo ^NDX / QQQ."""
import sys, lzma, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import i11v_core as V
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
g = V.load_grid(); O, H, L, C = (g[k] for k in "ohlc"); days = g["days"]
yr = np.array([dt.date.fromordinal(int(d)).year for d in days])
raw = V.LAB / "vendor_cache/dukascopy/USATECHIDXUSD"
print("raw time stamps, first and last second-of-day in the file:")
from lab.guard import unlock
tick = {}
with unlock("final_test"):
    for d in ("2013-09-04", "2016-06-08", "2019-06-05", "2022-06-08", "2025-06-04"):
        a = np.frombuffer(lzma.decompress((raw / f"{d}_BID.bi5").read_bytes()), dtype=">i4").reshape(-1, 6)
        print(" ", d, "rows", len(a), "first", a[0, 0], "last", a[-1, 0], "| all rows fit low<=open,close<=high:",
              bool(((a[:, 3] <= a[:, 1]) & (a[:, 3] <= a[:, 2]) & (a[:, 4] >= a[:, 1]) & (a[:, 4] >= a[:, 2])).all()))
ses = np.nanmax(H[:, 90:], 1) - np.nanmin(L[:, 90:], 1)
norm = pd.Series(ses).shift(1).rolling(20, min_periods=10).mean().to_numpy()       # day's normal range = mean of 20 prior sessions
rg = H - L
print("\nmean minute range as % of the day's normal range (a start-stamped 09:30 must be the first big one)")
q = {f"{8+m//60:02d}:{m%60:02d}": pd.Series(rg[:, m] / norm * 100).groupby(yr).mean() for m in (29, 30, 31, 60, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 100, 120, 121)}
print(pd.DataFrame(q).round(1).to_string())
W = np.s_[:, 60:95]
pre = np.s_[:, 60:90]
def dec(a):   # smallest price step: share of quotes on a 0.25 / 0.1 / 0.01 / 0.001 grid
    a = a[np.isfinite(a)]; f = lambda s: np.mean(np.abs(a / s - np.round(a / s)) < 1e-4)
    return f(1), f(.25), f(.1), f(.01)
rows = {}
c5 = lambda a, b: np.log(C[:, b - 1] / O[:, a])
for y in np.unique(yr):
    m = yr == y; r = {}
    r["days"] = m.sum()
    r["miss% 0900-29"] = 100 * np.isnan(O[m][pre]).mean(); r["miss% 0930-34"] = 100 * np.isnan(O[m][:, 90:95]).mean()
    r["days box<20"] = int((np.isfinite(O[m][pre]).sum(1) < 20).sum())
    r["zero range%"] = 100 * np.nanmean(np.where(np.isfinite(O[m][pre]), rg[m][pre] == 0, np.nan))
    r["zero chg%"] = 100 * np.nanmean(np.where(np.isfinite(O[m][pre]), C[m][pre] == O[m][pre], np.nan))
    r["pre rng med pts"] = np.nanmedian(rg[m][pre]); r["pre rng bp"] = np.nanmedian(rg[m][pre] / C[m][pre]) * 1e4
    r["box/norm%"] = 100 * np.nanmedian((np.nanmax(H[m][pre], 1) - np.nanmin(L[m][pre], 1)) / norm[m])
    r["0925 body/norm%"] = 100 * np.nanmedian(np.abs(C[m][:, 89] - O[m][:, 85]) / norm[m])
    r["1st5 rng/norm%"] = 100 * np.nanmedian((np.nanmax(H[m][:, 90:95], 1) - np.nanmin(L[m][:, 90:95], 1)) / norm[m])
    j = np.abs(O[m][:, 90] - C[m][:, 89]) / norm[m] * 100
    r["jump 0929>0930/norm%"] = np.nanmedian(j)
    r["norm pts"] = np.nanmedian(norm[m]); r["norm bp"] = np.nanmedian(norm[m] / C[m][:, 90]) * 1e4
    a = dec(C[m][W]); r["on 1.0%"], r["on .25%"], r["on .1%"], r["on .01%"] = [100 * z for z in a]
    rows[y] = r
print("\n", pd.DataFrame(rows).T.round(2).to_string())
# bounce / staleness: autocorrelation of 1-minute close-to-close moves
print("\nlag-1 autocorrelation of 1-minute moves, and variance ratio 5 min / 5 x 1 min")
rows = {}
for y in np.unique(yr):
    m = yr == y; r = {}
    for nm, (a, b) in {"0900-29": (60, 90), "0930-59": (90, 120), "1000-1559": (120, 480)}.items():
        x = np.diff(np.log(C[m][:, a - 1:b]), axis=1); u, v = x[:, :-1].ravel(), x[:, 1:].ravel(); k = np.isfinite(u) & np.isfinite(v)
        r[nm + " ac1"] = np.corrcoef(u[k], v[k])[0, 1]
        n5 = x.shape[1] // 5; s = x[:, :n5 * 5].reshape(len(x), n5, 5).sum(2)
        r[nm + " VR5"] = np.nanvar(s) / (5 * np.nanvar(x))
    # does the 09:30 minute continue a move made before it (a lagging feed would)?
    u = np.log(C[m][:, 89] / C[m][:, 84]); v = np.log(C[m][:, 90] / C[m][:, 89]); k = np.isfinite(u + v); r["corr 0925-29 > 0930 min"] = np.corrcoef(u[k], v[k])[0, 1]
    u = np.log(C[m][:, 90] / O[m][:, 90]); v = np.log(C[m][:, 94] / C[m][:, 90]); k = np.isfinite(u + v); r["corr 0930 > 0931-34"] = np.corrcoef(u[k], v[k])[0, 1]
    rows[y] = r
print(pd.DataFrame(rows).T.round(3).to_string())
# outside check: Yahoo index and QQQ
def yh(t):
    d = pd.read_csv(V.LAB / f"data/yahoo/{t}.csv"); d["date"] = d["date"].str[:10]; d = d[(d.date >= "2012-11-01") & (d.date <= "2025-12-31")]
    d["day"] = [dt.date.fromisoformat(s).toordinal() for s in d.date]; return d.set_index("day")
N, Q = yh("^NDX"), yh("QQQ")
last = np.array([C[i, e - 1] for i, e in enumerate(g["end"])])
D = pd.DataFrame({"y": yr, "o": O[:, 90], "c": last, "h": np.nanmax(H[:, 90:], 1), "l": np.nanmin(L[:, 90:], 1), "c35": C[:, 94]}, index=days)
D = D.join(N[["open", "high", "low", "close"]].add_prefix("n_")).join(Q[["open", "high", "low", "close"]].add_prefix("q_"))
D["prev"] = D.c.shift(1); D["qprev"] = D.q_close.shift(1); D["nprev"] = D.n_close.shift(1)
rows = {}
for y, x in D.groupby("y"):
    x = x[(x.index.to_series().diff().fillna(1) < 6)]
    r = {}
    bp = lambda s: np.nanmedian(np.abs(s)) * 1e4
    oc, qoc = np.log(x.c / x.o), np.log(x.q_close / x.q_open)
    r["corr open-close move, CFD v QQQ"] = oc.corr(qoc)
    r["median gap diff bp"] = bp(np.log(x.o / x.prev) - np.log(x.q_open / x.qprev))
    r["open-close diff bp"] = bp(oc - qoc)
    r["range CFD/QQQ"] = np.nanmedian((x.h / x.l - 1) / (x.q_high / x.q_low - 1))
    r["range CFD/NDX"] = np.nanmedian((x.h / x.l - 1) / (x.n_high / x.n_low - 1))
    r["close CFD-NDX bp"] = np.nanmedian(x.c / x.n_close - 1) * 1e4
    rows[y] = r
print("\nagainst Yahoo\n", pd.DataFrame(rows).T.round(3).to_string())
