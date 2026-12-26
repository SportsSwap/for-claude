"""M15 Close momentum, stress-gated (Gao et al. 2018; Baltussen et al. 2021) - the lab's pure functions.

Rules: results/research_bots/momentum4/DECLARATION.md (M15 bullet and the M15 tester's addendum, 2026-12-26).
Minutes are start-stamped (UTC ts_event). 5-minute bars aligned to the clock in New York time:
    15:30 price = close of the 15:25 bar, 16:00 price = close of the 15:55 bar.
Daily bars = the 18:00-17:00 New York futures day (its last 5-minute close); day i uses the last daily bar that
finished before day i (completed before 15:30 on day i).
"""
import numpy as np
import pandas as pd

NY = "America/New_York"
DAY_OFF = 1380                      # minutes 18:00 .. 16:59 New York (the 17:00 hour is dropped)
SLOT_ENTRY = (925 + 360) // 5       # the 15:25 bar (minute of day 925, shifted to the 18:00 anchor)
SLOT_EXIT = (955 + 360) // 5        # the 15:55 bar
MNQ_PTS, MNQ_USD = 1.12, 2.0


# ------------------------------------------------------------------ bars
def _local(m):
    loc = pd.DatetimeIndex(pd.to_datetime(m["ts_event"], utc=True)).tz_convert(NY).tz_localize(None).to_numpy()
    dayn = loc.astype("datetime64[D]")
    mod = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)
    return dayn.astype(np.int64) + 719163, mod


def bars5(m):
    """Minutes -> 5-minute futures-day bars: fday (ordinal of the New York date the day ends on; equals the calendar
    date for 18:00-23:59 + 6 h shift, so regular-hours bars carry their own date), slot (0..275 from 18:00), c."""
    day, mod = _local(m)
    off = (mod + 360) % 1440
    fday = day + ((mod + 360) >= 1440)
    keep = off < DAY_OFF
    fday, slot, c = fday[keep], off[keep] // 5, m["close"].to_numpy(float)[keep]
    key = fday * 1000 + slot
    o = np.argsort(key, kind="stable")
    key, c = key[o], c[o]
    last = np.r_[np.flatnonzero(key[1:] != key[:-1]), len(key) - 1]
    return {"fday": key[last] // 1000, "slot": key[last] % 1000, "c": c[last]}


def used_days(m):
    """New York weekdays with >= 370 of the 390 regular-hours minutes and the 15:59 minute present."""
    day, mod = _local(m)
    rth = (mod >= 570) & (mod < 960)
    d = pd.DataFrame({"day": day[rth], "mod": mod[rth]})
    g = d.groupby("day")["mod"].agg(["size", "max"])
    wd = (g.index.to_numpy() + 0) % 7          # ordinal % 7: Monday 1 ... Sunday 0
    ok = (g["size"].to_numpy() >= 370) & (g["max"].to_numpy() == 959) & (wd != 0) & (wd != 6)
    return g.index.to_numpy()[ok]


def daily_closes(B):
    """(daily bar day ordinals, closes) = last 5-minute close of each futures day."""
    f = B["fday"]
    last = np.r_[np.flatnonzero(f[1:] != f[:-1]), len(f) - 1]
    return f[last], B["c"][last]


# ------------------------------------------------------------------ daily features
def m04_weight(close, slow=252, fast=21, a_co=0.10, a_re=0.60):
    """The research thread's dynamic_speed_weight, as sent (M04, previous completed bar is the caller's job)."""
    close = pd.Series(np.asarray(close, float))
    S = np.sign(close / close.shift(slow) - 1)
    F = np.sign(close / close.shift(fast) - 1)
    w = pd.Series(np.nan, index=close.index)
    agree = S == F
    w[agree] = S[agree]
    w[(S > 0) & (F < 0)] = (1 - a_co) * 1 + a_co * -1
    w[(S < 0) & (F > 0)] = (1 - a_re) * -1 + a_re * 1
    return w.fillna(0.0)


def vol_rank(close, n_vol=20, n_rank=252):
    """rv = stdev of the last n_vol daily returns; rank = share of the previous n_rank rv values <= today's rv
    (Pine ta.percentrank(rv, n_rank) / 100). NaN until both windows are full."""
    c = np.asarray(close, float)
    rv = pd.Series(c).pct_change().rolling(n_vol).std(ddof=0).to_numpy()
    out = np.full(len(c), np.nan)
    for i in range(n_rank, len(c)):
        w = rv[i - n_rank:i]
        if np.isnan(rv[i]) or np.isnan(w).any():
            continue
        out[i] = float((w <= rv[i]).mean())
    return out


def daily_features(close):
    """Per daily bar: M04 direction (sign of the as-sent weight; NaN in the warm-up) and the vol rank."""
    w = m04_weight(close).to_numpy()
    d = np.sign(w)
    d[:252] = np.nan                              # S not defined yet
    return d, vol_rank(close)


# ------------------------------------------------------------------ the day table and trades
def day_table(B, used, D, dirn, rank, max_gap=5, require_exit=True):
    """One row per used day with a 15:30 price: p_prev (previous used day's 16:00 close, NaN if more than max_gap
    calendar days back), p_entry (15:30), p_exit (16:00), and the features of the last daily bar before the day."""
    used = np.unique(np.asarray(used, np.int64))

    def at(slot):
        msk = B["slot"] == slot
        fd, cc = B["fday"][msk], B["c"][msk]          # sorted by day, one bar per day at most
        i = np.clip(np.searchsorted(fd, used), 0, max(len(fd) - 1, 0))
        hit = (len(fd) > 0) & (fd[i] == used) if len(fd) else np.zeros(len(used), bool)
        return np.where(hit, cc[i] if len(fd) else np.nan, np.nan)

    pe, px = at(SLOT_ENTRY), at(SLOT_EXIT)
    pp = np.r_[np.nan, px[:-1]]
    far = np.r_[True, np.diff(used) > max_gap]
    pp[far] = np.nan
    j = np.searchsorted(np.asarray(D), used, side="left") - 1
    okj = j >= 0
    dj = np.where(okj, np.asarray(dirn, float)[np.maximum(j, 0)], np.nan)
    rj = np.where(okj, np.asarray(rank, float)[np.maximum(j, 0)], np.nan)
    F = pd.DataFrame({"day": used, "p_prev": pp, "p_entry": pe, "p_exit": px, "dirn": dj, "rank": rj})
    keep = ~np.isnan(pe) & (~np.isnan(px) if require_exit else True)
    return F[keep].reset_index(drop=True)


def build(m, warm=None, require_exit=True):
    """Minutes -> day table. warm = (day ordinals, closes) of earlier daily closes (already scaled) placed before the
    futures-day closes, used only for the daily features."""
    B = bars5(m)
    D, c = daily_closes(B)
    return table_from_bars(B, used_days(m), D, c, warm, require_exit)


def table_from_bars(B, used, D, c, warm=None, require_exit=True):
    if warm is not None:
        wd, wc = warm
        msk = np.asarray(wd) < D[0]
        D = np.r_[np.asarray(wd)[msk], D]
        c = np.r_[np.asarray(wc, float)[msk], c]
    dirn, rank = daily_features(c)
    return day_table(B, used, D, dirn, rank, require_exit=require_exit)


def trades(F, gate=True, filt=True, long_only=False, sizing="main"):
    """Trades of one version. sizing: main (1-contract base, half rounds up to 1), base2 (full 2, half 1), skip
    (1-contract base, half skipped), weight (exact 1 / 0.5)."""
    r = F["p_entry"].to_numpy(float) / F["p_prev"].to_numpy(float) - 1.0
    with np.errstate(invalid="ignore"):
        side = np.sign(r)
        ok = ~np.isnan(r) & (side != 0)
        if long_only:
            ok &= side > 0
        if filt:
            dn = F["dirn"].to_numpy(float)
            ok &= ~np.isnan(dn) & (dn == side)
        rk = F["rank"].to_numpy(float)
        full = rk > 2 / 3
        half = (rk > 1 / 3) & ~full
    if gate:
        q = {"main": np.where(full | half, 1.0, 0.0), "base2": np.where(full, 2.0, np.where(half, 1.0, 0.0)),
             "skip": np.where(full, 1.0, 0.0), "weight": np.where(full, 1.0, np.where(half, 0.5, 0.0))}[sizing]
    else:
        q = np.full(len(r), 2.0 if sizing == "base2" else 1.0)
    ok &= q > 0
    return pd.DataFrame({"day": F["day"].to_numpy()[ok], "side": side[ok].astype(int), "qty": q[ok],
                         "entry": F["p_entry"].to_numpy(float)[ok], "exit": F["p_exit"].to_numpy(float)[ok]})


def net_pts(tr, pts=None, pct=None):
    """Net index points per trade for its contracts (cost per contract per round trip)."""
    side, q, en, ex = (tr[c].to_numpy(float) for c in ("side", "qty", "entry", "exit"))
    cost = (pts if pts is not None else 0.0) + (pct * en if pct is not None else 0.0)
    return q * (side * (ex - en) - cost)


def net_usd(tr, pts=MNQ_PTS, pct=None, usd=MNQ_USD):
    return net_pts(tr, pts, pct) * usd


def daily_pct(tr, days, pts=None, pct=None):
    """Daily % P&L on `days` (zeros on days without a trade): net points / entry x 100."""
    out = np.zeros(len(days))
    if len(tr):
        v = net_pts(tr, pts, pct) / tr["entry"].to_numpy(float) * 100.0
        np.add.at(out, np.searchsorted(np.asarray(days), tr["day"].to_numpy()), v)
    return out


# ------------------------------------------------------------------ luck
def shuffle_closes(c, day, slot, gapn, rng):
    """Slot-shuffle null: every bar-to-bar log return is swapped with a random one from the same calendar year and
    the same time-of-day slot; the return out of a bar flagged gapn (before a data hole) stays in place."""
    c = np.asarray(c, float)
    r = np.diff(np.log(c))
    dd = np.asarray(day, np.int64)[1:] - 719163
    yr = dd.astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64)
    key = yr * 10000 + np.asarray(slot, np.int64)[1:]
    free = np.flatnonzero(~np.asarray(gapn, bool)[:-1])
    kf = key[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    r2 = r.copy()
    r2[a] = r[b]
    return c[0] * np.exp(np.r_[0.0, np.cumsum(r2)])
