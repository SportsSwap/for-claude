"""R5-C data: Binance daily USDT pairs -> dense (day x coin) panel cached in vendor_cache/binance/r5c_panel.npz.
Also the point-in-time universe (paper Section 7.1) and the funding matrix.

    .venv/bin/python -I scripts/research_bots/round5/crypto/r5c_data.py build
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r5c_lib as L  # noqa: E402

LAB = HERE.parents[3]
VC = LAB / "vendor_cache" / "binance"
PANEL = VC / "r5c_panel.npz"


def build():
    syms = sorted(p.name for p in (VC / "daily").iterdir() if p.is_dir() and not L.excluded(p.name))
    frames = {}
    for s in syms:
        d = L.load_symbol(VC / "daily" / s)
        if len(d) >= 30:
            frames[s] = d.set_index("date")
    days = pd.date_range(min(d.index.min() for d in frames.values()), L.LAST_DAY, freq="D")
    names = sorted(frames)
    K, T = len(names), len(days)
    arr = {k: np.full((T, K), np.nan) for k in ("o", "h", "l", "c", "qv")}
    for j, s in enumerate(names):
        d = frames[s].reindex(days)
        for k in arr:
            arr[k][:, j] = d[k].to_numpy()
    fund = np.full((T, K), np.nan)
    for j, s in enumerate(names):
        fd = VC / "funding" / s
        if fd.exists():
            f = L.load_funding(fd)
            if len(f):
                fund[:, j] = f.reindex(days).to_numpy()
    np.savez_compressed(PANEL, days=days.values.astype("datetime64[D]").astype(np.int64), names=np.array(names),
                        fund=fund, **arr)
    print(f"{K} coins, {T} days {days[0].date()}..{days[-1].date()}")


def load():
    z = np.load(PANEL, allow_pickle=False)
    P = {k: z[k] for k in z.files}
    P["days"] = pd.to_datetime(P["days"].astype("datetime64[D]"))
    P["names"] = [str(x) for x in P["names"]]
    return P


def funding_matrix(P, approx_daily=0.0003):
    """Daily funding per coin; days without Binance funding data use the declared +0.01%/8h (0.03%/day)."""
    f = P["fund"].copy()
    f[np.isnan(f)] = approx_daily
    return f


def month_end_mask(days):
    d = pd.DatetimeIndex(days)
    return np.r_[d[1:].month != d[:-1].month, True]


def universe(P, B, exclude=(), min_vol=2e6, list_days=365):
    """Point-in-time selection: at each month-end close, coins listed >= list_days with 30-day median USDT volume
    >= min_vol, top B by that median; held the next month. Mid-month removal (sleeve to cash) when the 30-day median
    volume < $1M or the 30-day median absolute daily change < 0.5%. Returns (sel bool days x coins, month_end)."""
    c, qv = P["c"], P["qv"]
    T, K = c.shape
    medv = pd.DataFrame(qv).rolling(30, min_periods=20).median().to_numpy()
    r = np.abs(pd.DataFrame(c).pct_change(fill_method=None).to_numpy())
    medr = pd.DataFrame(r).rolling(30, min_periods=20).median().to_numpy()
    first = np.argmax(np.isfinite(c), axis=0)
    age = np.arange(T)[:, None] - first[None, :]
    me = month_end_mask(P["days"])
    ex = np.array([n in exclude for n in P["names"]])
    sel = np.zeros((T, K), bool)
    cur = np.zeros(K, bool)
    for t in range(T):
        if me[t]:
            ok = (age[t] >= list_days) & (medv[t] >= min_vol) & np.isfinite(c[t]) & ~ex
            score = np.where(ok, medv[t], -1)
            cur = np.zeros(K, bool)
            top = np.argsort(-score)[:B]
            cur[top[score[top] > 0]] = True
        sel[t] = cur
    bad = (medv < 1e6) | (medr < 0.005)
    # removal applies from the day after month end (the month-end pick already passed the stricter filter)
    keep = sel & ~(bad & ~me[:, None])
    # once removed, out for the rest of the month
    out = keep.copy()
    for t in range(1, T):
        if not me[t - 1]:
            out[t] &= out[t - 1] | ~sel[t - 1]
    return out, me


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "build":
    build()
