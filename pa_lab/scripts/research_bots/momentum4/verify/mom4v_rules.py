"""Verifier's own M07 and M06 forecasts, volatility sizing and next-open simulator (from DECLARATION.md only)."""
import numpy as np
import pandas as pd

M07_PAIRS = ((16, 48), (32, 96), (64, 192))
M06_H = (32, 64, 128, 256, 512)
HALF_RT = 1.12 / 2  # Nasdaq points per contract changed
USD = 2.0


def m07(c, pairs=M07_PAIRS, ddof=1):
    u = []
    for f, s in pairs:
        x = c.ewm(alpha=1 / f, adjust=False).mean() - c.ewm(alpha=1 / s, adjust=False).mean()
        y = x / c.rolling(63).std(ddof=ddof)
        z = y / y.rolling(252, min_periods=126).std(ddof=ddof)
        u.append(z * np.exp(-z * z / 4) / 0.89)
    return (20 * sum(u) / len(u)).clip(-20, 20)


def m06(c, hs=M06_H, decay="exp", scale=True):
    r = np.log(c).diff()
    x = (r / r.rolling(252, min_periods=60).std()).clip(-6, 6)
    xv = x.fillna(0.0).to_numpy()
    fs = []
    for T in hs:
        q = np.exp(-2.0 / T) if decay == "exp" else 1 - 2.0 / T   # weights (k+1) q^k, average age about T
        e1 = e2 = 0.0
        out = np.empty(len(xv))
        for i, v in enumerate(xv):
            e1 = q * e1 + v          # sum q^k x
            e2 = q * e2 + e1         # sum (k+1) q^k x
            out[i] = e2
        w = (np.arange(40 * T) + 1.0) * q ** np.arange(40 * T)
        phi = np.clip(out / np.sqrt((w * w).sum()), -2.5, 2.5)   # unit variance for white noise
        fs.append(np.where(np.abs(phi) > 1.78, 0.0, phi - phi ** 3 / 1.78 ** 2))
    f = pd.Series(np.mean(fs, axis=0), index=c.index).where(x.notna())
    if scale:
        f = f * 10 / f.abs().expanding(min_periods=20).mean()
    return f.clip(-20, 20)


def ewvol(c, span=35):
    v = c.pct_change(fill_method=None).ewm(span=span).std() * np.sqrt(252)
    return np.maximum(v, v.rolling(504, min_periods=126).quantile(0.05).fillna(0))


def exposure(fc, vol):
    return (fc / 10 * 0.20 / vol).clip(0, 2)      # long only


def contracts(ex, thr=0.5):
    """Round half up; thr 0.4 / 0.6 shifts the rounding point."""
    return np.floor(ex.fillna(0.0) + (1 - thr) + 1e-12)


def simulate(b, want, delay=0, half_rt=HALF_RT):
    """want[t] decided at close t, held from open t+1. Flat over any gap over 5 days: closed at the last close
    before it, and the first new decision is at the first close after it."""
    o, c = b["o"].to_numpy(float), b["c"].to_numpy(float)
    day = b.index.to_numpy()
    w = np.asarray(want, float)
    n = len(b)
    if delay:
        w = np.r_[np.zeros(delay), w[:-delay]]
    gap = np.r_[False, np.diff(day) > np.timedelta64(5, "D")]
    held = np.r_[0.0, w[:-1]]
    held[gap] = 0.0                      # nothing carried over the hole
    pts = np.zeros(n); chg = np.zeros(n); prev = 0.0
    for i in range(n):
        if i and not gap[i]:
            pts[i] += prev * (o[i] - c[i - 1])
        chg[i] += abs(held[i] - prev)
        pts[i] += held[i] * (c[i] - o[i])
        prev = held[i]
        if i == n - 1 or gap[i + 1]:     # close out at this close
            chg[i] += abs(prev); prev = 0.0
    net = pts - chg * half_rt
    base = np.r_[o[0], c[:-1]]; base[gap] = o[gap]
    return pd.DataFrame({"held": held, "pts": net, "usd": net * USD, "pct": net / base * 100, "chg": chg}, index=b.index)


PER = {"p1": ("2012-12-01", "2021-09-30"), "p2": ("2021-10-01", "2024-07-31"), "p3": ("2024-08-01", "2025-12-31"),
       "all": ("2012-12-01", "2025-12-31")}


def sharpe(x):
    x = np.asarray(x, float)
    return x.mean() / x.std(ddof=1) * np.sqrt(252)


def dd(x):
    e = np.cumsum(np.asarray(x, float))
    return float((np.maximum.accumulate(np.maximum(e, 0)) - e).max())


def summary(s):
    yrs = len(s) / 252   # trading-day years
    cal = (s.index[-1] - s.index[0]).days / 365.25
    out = {k: round(sharpe(s.loc[a:z, "pct"]), 2) for k, (a, z) in PER.items()}
    out.update(usd_yr=round(s["usd"].sum() / cal), dd_usd=round(dd(s["usd"])), pct_yr=round(s["pct"].sum() / cal, 1),
               dd_pct=round(dd(s["pct"]), 1), chg=int(s["chg"].sum()), chg_days=int((s["chg"] > 0).sum()),
               avg=round(s["held"].mean(), 3), in_mkt=round((s["held"] > 0).mean(), 3))
    return out
