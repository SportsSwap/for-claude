"""R5-C library (results/research_bots/round5/crypto/DECLARATION.md): Binance daily data, the Donchian ensemble
(Zarattini/Pagani/Barbon 2025), the portfolio engine with monthly sleeves, the BTC SMA filter, the Turtle systems,
and the stats / luck helpers (day-shift placebo, block bootstrap).

Conventions: arrays are indexed by day (UTC dates). A weight / holding decided at close t earns the return of day t+1.
Costs are charged on traded notional at the close where the trade happens.
"""
import datetime as dt
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

LAST_DAY = pd.Timestamp("2025-12-31")
TRAIN_END = pd.Timestamp("2022-12-31")
ANN = 365.0
LOOKBACKS = (5, 10, 20, 30, 60, 90, 150, 250, 360)

_STABLE = {"USDC", "BUSD", "TUSD", "PAX", "USDP", "DAI", "FDUSD", "USDS", "UST", "SUSD", "EUR", "GBP", "AUD", "TRY",
           "BRL", "RUB", "BIDR", "IDRT", "NGN", "UAH", "ZAR", "AEUR", "EURI", "USDE", "PYUSD", "XUSD", "BFUSD", "RLUSD",
           "USD1", "PAXG", "USTC", "USDSB", "BKRW", "VAI", "TUSDB"}
_WRAPPED = {"WBTC", "WBETH", "BETH", "WETH"}


# ------------------------------------------------------------------ data
def read_daily_zip(raw: bytes) -> pd.DataFrame:
    """One Binance kline zip -> date, o, h, l, c, v, qv (USDT volume). Handles ms / us timestamps and a header row."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(txt), header=None, usecols=[0, 1, 2, 3, 4, 5, 7],
                    names=["t", "o", "h", "l", "c", "v", "qv"])
    d = d[pd.to_numeric(d["t"], errors="coerce").notna()]
    t = d["t"].astype(np.int64).to_numpy()
    t = np.where(t > 10 ** 14, t // 1000, t)
    out = pd.DataFrame({"date": pd.to_datetime(t, unit="ms").normalize()})
    for k in ("o", "h", "l", "c", "v", "qv"):
        out[k] = d[k].astype(float).to_numpy()
    return out


def cut(d: pd.DataFrame) -> pd.DataFrame:
    return d[d["date"] <= LAST_DAY]


def excluded(sym: str) -> bool:
    base = sym[:-4] if sym.endswith("USDT") else sym
    if base in _STABLE or base in _WRAPPED:
        return True
    if base.endswith(("UP", "DOWN", "BULL", "BEAR")) and len(base) > 4 and base not in ("JUP", "SUPER"):
        return True
    if base.endswith("USD") or base.startswith("USD"):
        return True
    return False


def load_symbol(dir_: Path) -> pd.DataFrame:
    fr = [read_daily_zip(f.read_bytes()) for f in sorted(Path(dir_).glob("*.zip"))]
    if not fr:
        return pd.DataFrame()
    d = cut(pd.concat(fr, ignore_index=True))
    d = d.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    d = d[(d.c > 0) & (d.h > 0) & (d.l > 0) & (d.o > 0)]
    return d


def load_funding(dir_: Path) -> pd.Series:
    """Funding zips -> daily sum of funding rates (UTC date)."""
    fr = []
    for f in sorted(Path(dir_).glob("*.zip")):
        with zipfile.ZipFile(io.BytesIO(f.read_bytes())) as z:
            txt = z.read(z.namelist()[0])
        d = pd.read_csv(io.BytesIO(txt), header=None)
        d = d[pd.to_numeric(d[0], errors="coerce").notna()]
        t = d[0].astype(np.int64).to_numpy()
        t = np.where(t > 10 ** 14, t // 1000, t)
        fr.append(pd.DataFrame({"date": pd.to_datetime(t, unit="ms").normalize(), "f": d[2].astype(float).to_numpy()}))
    if not fr:
        return pd.Series(dtype=float)
    d = pd.concat(fr)
    d = d[d.date <= LAST_DAY]
    return d.groupby("date").f.sum()


# ------------------------------------------------------------------ Donchian ensemble
@njit(cache=True)
def _donch(c, n, low_exit):
    T = len(c)
    pos = np.zeros(T)
    chg = np.zeros(T, dtype=np.bool_)
    p = 0
    stop = 0.0
    for t in range(T):
        if t < n - 1:
            continue
        up = c[t - n + 1]; dn = c[t - n + 1]
        for j in range(t - n + 1, t + 1):
            if c[j] > up:
                up = c[j]
            if c[j] < dn:
                dn = c[j]
        lvl = dn if low_exit else 0.5 * (up + dn)
        if p == 1:
            if c[t] <= stop:
                p = 0
                chg[t] = True
            else:
                if lvl > stop:
                    stop = lvl
        else:
            if c[t] >= up:
                p = 1
                stop = lvl
                chg[t] = True
        pos[t] = p
    return pos, chg


def donchian_pos(c, n, exit_mode="mid", return_change=False):
    pos, chg = _donch(np.asarray(c, float), int(n), exit_mode == "low")
    return (pos, chg) if return_change else pos


def ann_vol(c, win=90):
    return pd.Series(np.asarray(c, float)).pct_change().rolling(win).std().to_numpy() * np.sqrt(ANN)


def combo_weights(c, lookbacks=LOOKBACKS, target=0.25, cap=2.0, exit_mode="mid"):
    """Paper Section 4.3: mean over lookbacks of min(target / sigma_90, cap) x Pos_n. Returns (w, signal_change)."""
    vol = ann_vol(c)
    size = np.where(np.isnan(vol) | (vol <= 0), 0.0, np.minimum(target / np.where(vol > 0, vol, 1), cap))
    w = np.zeros(len(c)); chg = np.zeros(len(c), bool)
    for n in lookbacks:
        p, ch = donchian_pos(c, n, exit_mode, True)
        w += size * p
        chg |= ch
    return w / len(lookbacks), chg


# ------------------------------------------------------------------ portfolio engine
@njit(cache=True)
def _portfolio(c, W, sel, month_end, B, cost, thresh, sig, fund):
    T, K = c.shape
    V = 1.0
    S = np.zeros(K)          # sleeve values (holding + sleeve cash)
    h = np.zeros(K)          # dollar holdings
    last = np.full(K, np.nan)
    ret = np.zeros(T); hold = np.zeros((T, K)); wt = np.zeros((T, K)); turn = np.zeros(T)
    for t in range(T):
        V0 = V
        pnl = 0.0
        # 1) mark to market and funding on yesterday's holdings
        for i in range(K):
            if h[i] != 0.0:
                if np.isfinite(c[t, i]) and np.isfinite(last[i]):
                    g = h[i] * (c[t, i] / last[i] - 1.0)
                    f = h[i] * fund[t, i]
                    h[i] += g
                    S[i] += g - f
                    pnl += g - f
        V += pnl
        # 2) sleeves at the first day / month end
        reset = t == 0 or month_end[t]
        if reset:
            for i in range(K):
                S[i] = V / B if sel[t, i] else 0.0
        # 3) targets: trade on a signal change, an exit, or a weight gap above the threshold; else let it drift
        tc = 0.0
        for i in range(K):
            ok = np.isfinite(c[t, i]) and sel[t, i]
            tgt = h[i]
            if not ok:
                tgt = 0.0
            else:
                tw = W[t, i]
                aw = h[i] / S[i] if S[i] > 0 else 0.0
                if sig[t, i] or reset or tw == 0.0 or abs(tw - aw) > thresh:
                    tgt = S[i] * tw
            d = tgt - h[i]
            if d != 0.0:
                tc += abs(d)
                S[i] -= abs(d) * cost
                h[i] = tgt
            if np.isfinite(c[t, i]):
                last[i] = c[t, i]
            hold[t, i] = h[i]
            wt[t, i] = h[i] / S[i] if S[i] > 0 else 0.0
        V -= tc * cost
        turn[t] = tc / V0
        ret[t] = V / V0 - 1.0
    return ret, hold, wt, turn


def portfolio(c, W, sel, month_end, B, cost, thresh=0.0, sig_change=None, funding=None):
    """Monthly-sleeve portfolio (paper Section 7.2). c, W, sel: (days x coins). A coin's sleeve gets 1/B of the account
    at the first day and at each month_end close; holdings = sleeve x weight; sleeves drift in between. A coin with no
    price that day (or not selected) is sold at its last close. Returns dict(ret, hold, weight, turnover)."""
    c = np.asarray(c, float); W = np.nan_to_num(np.asarray(W, float))
    sel = np.asarray(sel, bool)
    sig = np.zeros_like(sel) if sig_change is None else np.asarray(sig_change, bool)
    fund = np.zeros_like(c) if funding is None else np.nan_to_num(np.asarray(funding, float))
    ret, hold, wt, turn = _portfolio(c, W, sel, np.asarray(month_end, bool), float(B), float(cost), float(thresh),
                                     sig, fund)
    return {"ret": ret, "hold": hold, "weight": wt, "turnover": turn}


# ------------------------------------------------------------------ SMA filter
def sma_weights(c, n):
    c = np.asarray(c, float)
    s = pd.Series(c).rolling(n).mean().to_numpy()
    return np.where(np.isfinite(s) & (c > s), 1.0, 0.0)


def sma_stop_sim(o, h, l, c, sma_len, stop, cost=0.0, funding=None):
    """All-in long when close > SMA, flat when close <= SMA; optional stop `stop` below the entry close (touch / open
    gap). After a stop, re-entry needs a fresh cross (a close <= SMA then a close > SMA). Returns (ret, held, trades)."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    T = len(c)
    sm = pd.Series(c).rolling(sma_len).mean().to_numpy()
    fund = np.zeros(T) if funding is None else np.nan_to_num(np.asarray(funding, float))
    ret = np.zeros(T); held = np.zeros(T)
    trades = []
    pos = 0; entry = 0.0; e_day = 0; armed = True
    for t in range(T):
        r = 0.0
        if pos:
            r = c[t] / c[t - 1] - 1.0 - fund[t]
            if stop is not None and stop > 0:
                sl = entry * (1 - stop)
                px = o[t] if o[t] <= sl else (sl if l[t] <= sl else None)
                if px is not None:
                    r = px / c[t - 1] - 1.0 - fund[t] - cost * px / c[t - 1]
                    trades.append({"eday": e_day, "xday": t, "entry": entry, "exit": px, "ret": px / entry - 1 - 2 * cost})
                    pos = 0; armed = False
                    ret[t] = r; held[t] = 0
                    if np.isfinite(sm[t]) and c[t] <= sm[t]:
                        armed = True
                    continue
        above = np.isfinite(sm[t]) and c[t] > sm[t]
        if not above:
            armed = True
        if pos and not above:
            r -= cost * c[t] / c[t - 1]
            trades.append({"eday": e_day, "xday": t, "entry": entry, "exit": c[t], "ret": c[t] / entry - 1 - 2 * cost})
            pos = 0
        elif not pos and above and armed:
            pos = 1; entry = c[t]; e_day = t
            r -= cost
        ret[t] = r; held[t] = pos
    return ret, held, trades


# ------------------------------------------------------------------ Turtle
def wilder_n(h, l, c, n=20):
    h, l, c = (np.asarray(a, float) for a in (h, l, c))
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    out[n - 1] = tr[:n].mean()
    for t in range(n, len(c)):
        out[t] = ((n - 1) * out[t - 1] + tr[t]) / n
    return out


def turtle_sim(o, h, l, c, entry, exit, stop_n, units_max, skip_rule, cost, cap=1.0, funding=None, failsafe=55, side=1,
               sub=None):
    """Long-side Turtle system (DECLARATION.md idea 6). Equity starts at 1. Returns dict(ret, expo, trades) per DAY.
    Levels (N, entry high, exit low, failsafe high) come from completed DAILY bars o/h/l/c. Orders are worked through
    `sub` = (so, sh, sl, sc, sday) intraday bars (addendum 2: hourly bars settle the order of highs and lows); within one
    sub-bar the pessimistic order applies (entries / adds first, then stops). sub=None -> the daily bars themselves.
    stop_n None/0 = no N stop. cap = max notional / equity (None = no cap). side=-1 = the short side (mirrored prices).
    Skip rule (S1): a virtual one-unit trade (2N stop, exit-low exit) is run on every breakout taken while the virtual
    book is flat; a real breakout entry is taken only if the virtual book was flat and its last trade lost. A skipped
    breakout can still be entered at the `failsafe`-day high."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    if sub is None:
        so, sh, sl, sc, sday = o, h, l, c, np.arange(len(c))
    else:
        so, sh, sl, sc = (np.asarray(a, float) for a in sub[:4]); sday = np.asarray(sub[4], np.int64)
    if side == -1:   # a short = the long rules on mirrored (negated) prices; sizes and costs use |price|
        o, h, l, c = -o, -l, -h, -c
        so, sh, sl, sc = -so, -sl, -sh, -sc
    T = len(c)
    N = wilder_n(h, l, c, 20)
    hh = pd.Series(h).rolling(entry).max().shift(1).to_numpy()
    ll = pd.Series(l).rolling(exit).min().shift(1).to_numpy()
    hfs = pd.Series(h).rolling(failsafe).max().shift(1).to_numpy()
    fund = np.zeros(T) if funding is None else np.nan_to_num(np.asarray(funding, float))
    E = 1.0
    coins = 0.0; units = 0; last_fill = 0.0; stop = -np.inf; cost_basis = 0.0; e_day = 0
    v_on = False; v_entry = 0.0; v_stop = 0.0; last_win = False
    ret = np.zeros(T); expo = np.zeros(T); trades = []
    starts = np.searchsorted(sday, np.arange(T), "left"); ends = np.searchsorted(sday, np.arange(T), "right")
    cprev = c[0]
    for t in range(1, T):
        E0 = E
        Nt = N[t - 1]
        live = np.isfinite(Nt) and np.isfinite(hh[t]) and np.isfinite(ll[t]) and Nt > 0
        E -= coins * abs(cprev) * fund[t]
        px_last = cprev
        for u in range(starts[t], ends[t]):
            o_, h_, l_, c_ = so[u], sh[u], sl[u], sc[u]
            if not live:
                continue
            if skip_rule:
                v_was_on, prev_win = v_on, last_win
                if v_on:
                    if l_ <= v_stop or l_ < ll[t]:
                        vx = max(v_stop, ll[t])
                        last_win = (o_ if o_ <= vx else vx) > v_entry; v_on = False
                elif h_ > hh[t]:
                    v_entry = max(o_, hh[t]); v_stop = v_entry - 2 * Nt; v_on = True
            if units == 0:
                lvl = None
                if h_ > hh[t] and (not skip_rule or (not v_was_on and not prev_win)):
                    lvl = hh[t]
                elif skip_rule and np.isfinite(hfs[t]) and h_ > hfs[t]:
                    lvl = hfs[t]
                if lvl is not None:
                    px = max(o_, lvl)
                    q = 0.01 * E0 / Nt
                    if cap is not None:
                        q = min(q, cap * E / abs(px))
                    if q > 0:
                        E += coins * (px - px_last)  # (flat: zero)
                        coins = q; units = 1; last_fill = px; cost_basis = px * q; e_day = t; e_sub = u
                        E -= cost * q * abs(px); px_last = px
                        stop = px - stop_n * Nt if stop_n else -np.inf
            if units > 0:
                while units < units_max:
                    lvl = last_fill + 0.5 * Nt
                    if h_ < lvl:
                        break
                    px = lvl if e_sub == u else max(o_, lvl)
                    q = 0.01 * E0 / Nt
                    if cap is not None:
                        E += coins * (px - px_last); px_last = px
                        q = min(q, (cap * E - coins * abs(px)) / abs(px))
                    if q <= 1e-12:
                        break
                    E += coins * (px - px_last); px_last = px
                    coins += q; units += 1; last_fill = px; cost_basis += px * q
                    E -= cost * q * abs(px)
                    stop = px - stop_n * Nt if stop_n else -np.inf
                if l_ <= stop or l_ < ll[t]:
                    xl = max(stop, ll[t])
                    px = o_ if (o_ <= xl and e_sub != u) else xl
                    E += coins * (px - px_last) - cost * coins * abs(px)
                    avg = cost_basis / coins
                    trades.append({"eday": e_day, "xday": t, "entry": abs(avg), "exit": abs(px), "units": units,
                                   "side": side, "ret": (px - avg) / abs(avg) - 2 * cost,
                                   "pnl_eq": coins * (px - avg) / E0})
                    coins = 0.0; units = 0; stop = -np.inf; px_last = c_
                    continue
            E += coins * (c_ - px_last); px_last = c_
        E += coins * (c[t] - px_last)
        cprev = c[t]
        ret[t] = E / E0 - 1
        expo[t] = side * coins * abs(c[t]) / E if E > 0 else 0
    return {"ret": ret, "expo": expo, "trades": trades}


# ------------------------------------------------------------------ stats / luck
def sharpe(r):
    r = np.asarray(r, float)
    r = r[np.isfinite(r)]
    if len(r) < 2 or r.std(ddof=1) == 0:
        return 0.0
    return float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))


def cagr(r):
    r = np.asarray(r, float)
    if len(r) == 0:
        return 0.0
    g = np.prod(1 + r)
    return float(g ** (ANN / len(r)) - 1) if g > 0 else -1.0


def max_dd(r):
    eq = np.cumprod(1 + np.asarray(r, float))
    peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
    return float((1 - eq / peak).max()) if len(eq) else 0.0


def shifted_returns(w, r, k, cost=0.0, funding=None):
    """Day-shift placebo: weights (days x coins) rolled by k days against returns r (days x coins, r[t] = close t-1
    -> close t). ret[t] = sum w_s[t-1] r[t] - cost x turnover at t - funding."""
    w = np.atleast_2d(np.asarray(w, float).T).T
    r = np.atleast_2d(np.asarray(r, float).T).T
    ws = np.roll(w, k, axis=0) if k else w
    out = np.zeros(len(ws))
    out[1:] = (ws[:-1] * np.nan_to_num(r[1:])).sum(1)
    if funding is not None:
        f = np.atleast_2d(np.asarray(funding, float).T).T
        out[1:] -= (ws[:-1] * np.nan_to_num(f[1:])).sum(1)
    tw = np.abs(np.diff(np.r_[np.zeros((1, ws.shape[1])), ws], axis=0)).sum(1)
    return out - cost * tw


def block_bootstrap_sharpe(r, n=5000, block=20, seed=0, other=None):
    """Stationary bootstrap (Politis-Romano, mean block length `block`) Sharpe of r (or of r - other)."""
    r = np.asarray(r, float)
    T = len(r)
    rng = np.random.default_rng(seed)
    out = np.empty(n)
    p = 1.0 / block
    for k in range(n):
        idx = np.empty(T, np.int64)
        idx[0] = rng.integers(T)
        jumps = rng.random(T) < p
        starts = rng.integers(T, size=T)
        for t in range(1, T):
            idx[t] = starts[t] if jumps[t] else (idx[t - 1] + 1) % T
        if other is None:
            out[k] = sharpe(r[idx])
        else:
            out[k] = sharpe(r[idx]) - sharpe(np.asarray(other, float)[idx])
    return out
