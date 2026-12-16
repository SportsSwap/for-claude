"""R4-E: the seven round-4 ETF ideas as entry/exit arrays (DECLARATION.md), version grids and the two portfolios."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r4e_core as rc  # noqa: E402

EXIT5 = [(0, 0), (2, 0), (3, 0), (2, 2), (3, 2)]          # (stop x ATR, target R); (0, 0) = main


def versions(idea):
    """[(name, grid index tuple, params)] - the main version is flagged main=True."""
    out = []
    if idea in (1, 3, 4):
        vals = {1: [5, 10, 15], 3: [2.0, 2.5, 3.0], 4: [5, 10, 15]}[idea]
        main = {1: 10, 3: 2.5, 4: 10}[idea]
        for a, v in enumerate(vals):
            for e, (s, t) in enumerate(EXIT5):
                out.append((f"x={v} stop={s} tgt={t}", (a, e), dict(x=v, stop=s, tgt=t, main=(v == main and s == 0))))
    elif idea == 2:
        for a, E in enumerate([6, 5, 4]):
            for b, X in enumerate([2, 3, 4]):
                out.append((f"entry={E}th-last exit=day{X} stop=0", (a, b, 0), dict(E=E, X=X, stop=0, tgt=0,
                                                                                    main=(E == 5 and X == 3))))
        for k, s in enumerate([2, 3]):
            out.append((f"entry=5th-last exit=day3 stop={s}", (1, 1, k + 1), dict(E=5, X=3, stop=s, tgt=0, main=False)))
    elif idea == 5:
        for a, off in enumerate([-1, 0, 1]):
            for b, X in enumerate([1, 2, 3]):
                out.append((f"entry_off={off} exit=July day{X}", (a, b), dict(off=off, X=X, stop=0, tgt=0,
                                                                              main=(off == 0 and X == 1))))
    elif idea == 6:
        for a, f in enumerate([2, 3, 4]):
            for b, s in enumerate([8, 10, 12]):
                out.append((f"fast={f}m slow={s}m", (a, b), dict(fast=f, slow=s, main=(f == 3 and s == 10))))
    elif idea == 7:
        for a, E in enumerate([10, 15, 20]):
            for b, X in enumerate([20, 35, 50]):
                out.append((f"entry<{E} exit>{X} stop=0", (a, b, 0), dict(E=E, X=X, stop=0, tgt=0,
                                                                         main=(E == 15 and X == 20))))
        for k, s in enumerate([2, 3]):
            out.append((f"entry<15 exit>20 stop={s}", (1, 0, k + 1), dict(E=15, X=20, stop=s, tgt=0, main=False)))
    return out


# ------------------------------------------------------------------ calendars
def month_positions(dates, last_complete=None):
    """k_start (1 = first trading day of the month) and k_end (1 = last); k_end is 0 in an unfinished final month."""
    d = pd.to_datetime(pd.Series(dates))
    ym = (d.dt.year * 100 + d.dt.month).to_numpy()
    k_start = pd.Series(1, index=d.index).groupby(ym).cumsum().to_numpy()
    k_end = pd.Series(1, index=d.index)[::-1].groupby(ym[::-1]).cumsum()[::-1].to_numpy()
    last = d.iloc[-1]
    nxt = last + pd.offsets.BDay(1)
    if nxt.month == last.month:                          # final month not finished in the data
        k_end = np.where(ym == ym[-1], 0, k_end)
    return k_start, k_end


def week_end(dates):
    d = pd.to_datetime(pd.Series(dates))
    wk = (d - pd.to_timedelta(d.dt.day_of_week, unit="D")).to_numpy()
    we = np.r_[wk[1:] != wk[:-1], d.iloc[-1].weekday() == 4]
    return we, wk


# ------------------------------------------------------------------ signals
def signals(idea, df, p, ext=None):
    """(entry, exit, mode, max_hold, atr) on the daily bars df (columns date, o, h, l, c, v)."""
    o, h, l, c = (df[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    a14 = rc.atr(h, l, c, 14)
    n = len(c)
    if idea == 1:
        r2 = rc.rsi(c, 2); s5 = rc.sma(c, 5); s200 = rc.sma(c, 200)
        e = (c > s200) & (c < s5) & (r2 < p["x"])
        return e, c > s5, "open", 0, a14
    if idea == 3:
        rng = rc.sma(h - l, 5)
        hh = pd.Series(h).rolling(5, min_periods=5).max().to_numpy()
        e = c < hh - p["x"] * rng
        x = np.r_[False, c[1:] > h[:-1]]
        return e, x, "close", 0, a14
    if idea == 4:
        if ext is not None:                              # MNQ traded on the QQQ signal (ext = QQQ entry/exit by date)
            return ext[0], ext[1], "close", 10, a14
        m = rc.mfi(h, l, c, df["v"].to_numpy(float), 2)
        e = m < p["x"]
        x = np.r_[False, c[1:] > h[:-1]]
        return e, x, "close", 10, a14
    if idea == 2:
        ks, ke = month_positions(df.date)
        return ke == p["E"], ks == p["X"], "close", 0, a14
    if idea == 5:
        d = pd.to_datetime(df.date)
        e = np.zeros(n, bool); x = np.zeros(n, bool)
        for y in sorted(d.dt.year.unique()):
            after = np.flatnonzero((d.dt.year == y) & (d.dt.month == 6) & (d.dt.day > 23))
            july = np.flatnonzero((d.dt.year == y) & (d.dt.month == 7))
            if len(after) == 0 or len(july) < p["X"]:
                continue
            i_in = after[0] + p["off"]; i_out = july[p["X"] - 1]
            if 0 <= i_in < i_out:
                e[i_in] = True; x[i_out] = True
        return e, x, "close", 0, a14
    if idea == 7:
        we, wk = week_end(df.date)
        wi = np.flatnonzero(we)
        g = pd.DataFrame({"wk": wk, "h": h, "l": l}).groupby("wk")
        wh, wl = g.h.max(), g.l.min()
        wc = c[wi]
        wr = rc.rsi(wc, 2)
        watr = rc.atr(wh.loc[wk[wi]].to_numpy(), wl.loc[wk[wi]].to_numpy(), wc, 14)
        e = np.zeros(n, bool); x = np.zeros(n, bool); at = np.full(n, np.nan)
        e[wi] = wr < p["E"]; x[wi] = wr > p["X"]; at[wi] = watr
        return e, x, "close", 0, at
    raise ValueError(idea)


def run(idea, df, p, touch=False, ext=None, tradable=None):
    e, x, mode, mh, at = signals(idea, df, p, ext)
    if tradable is not None:
        e = e & tradable
    b = df_bars(df)
    return b, rc.simulate(b, e, x, mode=mode, stop_k=p.get("stop", 0), tgt_R=p.get("tgt", 0), atr=at,
                          max_hold=mh, touch=touch)


def df_bars(df):
    b = rc.Bars(df.o, df.h, df.l, df.c, df["v"] if "v" in df else None)
    for a in ("os", "hs", "ls"):
        if a in df:
            setattr(b, a, df[a].to_numpy(float))
    return b


# ------------------------------------------------------------------ idea 6: Faber 3 vs 10 month, thirds
def faber(closes, dates, fast, slow, cost):
    """closes: (n_days, k) total-return closes of k assets on common days. At each month-end close each asset is held
    next month if SMA(fast monthly closes) > SMA(slow). Weights 1/k per held asset, reset monthly; cost per side on
    every weight change (drift included). Returns daily portfolio returns, trades table and the held matrix."""
    n, k = closes.shape
    ks, ke = month_positions(dates)
    me = np.flatnonzero(ke == 1)
    mc = closes[me]
    sf = np.vstack([rc.sma(mc[:, j], fast) for j in range(k)]).T
    ss = np.vstack([rc.sma(mc[:, j], slow) for j in range(k)]).T
    hold_m = sf > ss                                       # decided at month-end close me[m]
    dr = np.vstack([np.zeros(k), closes[1:] / closes[:-1] - 1])
    w = np.zeros(k); r = np.zeros(n); trades = []
    open_at = [None] * k
    nxt = 0
    for i in range(n):
        if i > 0:
            gross = float((w * dr[i]).sum())
            r[i] += gross
            tot = 1 + gross
            w = w * (1 + dr[i]) / tot if tot > 0 else w
        if nxt < len(me) and me[nxt] == i:
            tgt = np.where(hold_m[nxt], 1.0 / k, 0.0)
            r[i] -= cost * float(np.abs(tgt - w).sum())
            for j in range(k):
                if tgt[j] > 0 and open_at[j] is None:
                    open_at[j] = i
                elif tgt[j] == 0 and open_at[j] is not None:
                    trades.append((j, open_at[j], i, closes[open_at[j], j], closes[i, j])); open_at[j] = None
            w = tgt
            nxt += 1
    for j in range(k):
        if open_at[j] is not None:
            trades.append((j, open_at[j], n - 1, closes[open_at[j], j], closes[n - 1, j]))
    t = pd.DataFrame(trades, columns=["asset", "i_in", "i_out", "px_in", "px_out"])
    t["how"] = "exit"
    return r, t


def equal_hold(closes, dates, cost):
    """Equal-third buy-and-hold, rebalanced at each month-end (the Faber baseline)."""
    n, k = closes.shape
    _, ke = month_positions(dates)
    dr = np.vstack([np.zeros(k), closes[1:] / closes[:-1] - 1])
    w = np.full(k, 1.0 / k); r = np.zeros(n); r[0] -= cost
    for i in range(1, n):
        g = float((w * dr[i]).sum()); r[i] = g
        w = w * (1 + dr[i]) / (1 + g)
        if ke[i] == 1:
            r[i] -= cost * float(np.abs(1.0 / k - w).sum()); w = np.full(k, 1.0 / k)
    return r


# ------------------------------------------------------------------ idea 1 members (SURVIVORSHIP-BIASED)
def members_portfolio(panel, thr, cost, slots=4):
    """panel: dict of (n_days, m) arrays o, h, l, c on a master calendar (NaN where a member has no bar).
    Connors RSI(2) with up to `slots` positions of 1/slots each, lowest RSI first, entry next open, exit at the close
    when close > SMA5. Daily return = sum of 1/slots x each held position's daily return."""
    o, c = panel["o"], panel["c"]
    n, m = c.shape
    s5 = np.full((n, m), np.nan); s200 = np.full((n, m), np.nan); r2 = np.full((n, m), np.nan)
    for j in range(m):
        ok = np.flatnonzero(np.isfinite(c[:, j]))
        if len(ok) < 210:
            continue
        cj = c[ok, j]
        s5[ok, j] = rc.sma(cj, 5); s200[ok, j] = rc.sma(cj, 200); r2[ok, j] = rc.rsi(cj, 2)
    with np.errstate(invalid="ignore"):
        sig = (c > s200) & (c < s5) & (r2 < thr)
        ex = c > s5
    w = 1.0 / slots
    r = np.zeros(n); held = {}; pending = []; trades = []
    for i in range(n):
        for j in pending:
            if np.isfinite(o[i, j]) and len(held) < slots:
                held[j] = [i, o[i, j], o[i, j]]          # entry day, entry px, reference px
                r[i] -= w * cost
        pending = []
        for j in list(held):
            if not np.isfinite(c[i, j]):
                continue
            r[i] += w * (c[i, j] / held[j][2] - 1)
            held[j][2] = c[i, j]
            if ex[i, j]:
                trades.append((j, held[j][0], i, held[j][1], c[i, j])); r[i] -= w * cost
                del held[j]
        free = slots - len(held)
        if free > 0 and i + 1 < n:
            cand = [j for j in np.flatnonzero(sig[i]) if j not in held]
            cand.sort(key=lambda j: r2[i, j])
            pending = cand[:free]
    for j, (a, px, ref) in held.items():
        trades.append((j, a, n - 1, px, ref))
    t = pd.DataFrame(trades, columns=["asset", "i_in", "i_out", "px_in", "px_out"])
    return r, t
