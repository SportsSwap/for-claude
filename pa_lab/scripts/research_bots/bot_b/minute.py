"""Bot B ideas 9-11 on 1-minute bars (results/research_bots/bot_b/COMMON_RULES.md, minute-only addendum).

Minutes(df) indexes a load_minutes-style frame (ts_event UTC, open, high, low, close) by New York time and
regular-hours day. orders_* build orders {"place", "last_fill", "end" (bar indices), "legs": [(side, kind, E, S, T)]};
run_orders runs them through levels.sim_minutes and prices them in MNQ points/dollars and in % of price.
"""
import numpy as np
import pandas as pd

import levels as lv

NY = "America/New_York"
MNQ_RT_PTS = 1.12          # $1.24 commission + 1 tick slippage each side, round trip, in index points
MNQ_USD_PT = 2.0
KIND = {"stop": 0, "limit": 1, "market": 2}
NAN = float("nan")
MIN = np.timedelta64(1, "m")


class Minutes:
    def __init__(self, df, min_rth_bars=60):
        et = df["ts_event"].dt.tz_convert(NY).dt.tz_localize(None).to_numpy().astype("datetime64[m]")
        order = np.argsort(et, kind="stable")
        self.et = et[order]
        self.o, self.h, self.l, self.c = (df[x].to_numpy(float)[order] for x in ("open", "high", "low", "close"))
        d = self.et.astype("datetime64[D]")
        mod = (self.et - d).astype(np.int64)
        rth = (mod >= 570) & (mod < 960)
        ud, cnt = np.unique(d[rth], return_counts=True)
        self.days64 = ud[cnt >= min_rth_bars]
        self.days = np.array([pd.Timestamp(x).date() for x in self.days64], dtype=object)
        idx = np.flatnonzero(rth)
        self.rth_first = np.array([idx[np.searchsorted(d[idx], x)] for x in self.days64], dtype=np.int64)
        self.rth_last = np.array([idx[np.searchsorted(d[idx], x, side="right") - 1] for x in self.days64], dtype=np.int64)
        n = len(self.days64)
        self.rth_o, self.rth_h, self.rth_l, self.rth_c = (np.empty(n) for _ in range(4))
        for j in range(n):
            a, b = self.rth_first[j], self.rth_last[j]
            m = rth[a:b + 1]
            self.rth_o[j] = self.o[a]; self.rth_c[j] = self.c[b]
            self.rth_h[j] = self.h[a:b + 1][m].max(); self.rth_l[j] = self.l[a:b + 1][m].min()
        self.at = lv.atr_before(self.rth_h, self.rth_l, self.rth_c)

    def at_time(self, day64, mod):
        return day64 + int(mod) * MIN

    def first_at(self, j, mod):
        """Index of the first bar at or after `mod` minutes into regular-hours day j."""
        return int(np.searchsorted(self.et, self.at_time(self.days64[j], mod)))

    def _span(self, start, end):
        return int(np.searchsorted(self.et, start)), int(np.searchsorted(self.et, end))

    def on_day(self, i, j):
        return 0 <= i < len(self.et) and self.et[i].astype("datetime64[D]") == self.days64[j]


def _targets(side, E, risk, target):
    if target == "close":
        return NAN
    m = 1.0 if target == "1R" else 2.0
    return E + side * m * risk


def _range_orders(M, j, lo_i, hi_i, place, mode, s, target):
    H, L = float(M.h[lo_i:hi_i].max()), float(M.l[lo_i:hi_i].min())
    W = H - L
    if W <= 0:
        return None
    r = s * W
    if mode == "break":
        legs = [(1, "stop", H, H - r, _targets(1, H, r, target)), (-1, "stop", L, L + r, _targets(-1, L, r, target))]
    else:
        legs = [(-1, "limit", H, H + r, _targets(-1, H, r, target)), (1, "limit", L, L - r, _targets(1, L, r, target))]
    end = int(M.rth_last[j])
    return {"place": place, "last_fill": end, "end": end, "legs": legs, "day": j}


def orders_on_range(M, mode="break", s=0.5, target="close", min_bars=300):
    out = []
    for j, d in enumerate(M.days64):
        i0, i1 = M._span(M.at_time(d - np.timedelta64(1, "D"), 18 * 60), M.at_time(d, 8 * 60))
        if i1 - i0 < min_bars or not M.on_day(i1, j) or i1 >= M.rth_last[j]:
            continue
        od = _range_orders(M, j, i0, i1, i1, mode, s, target)
        if od is not None:
            out.append(od)
    return out


def orders_ib_range(M, mode="break", s=0.5, target="close", min_bars=50):
    out = []
    for j, d in enumerate(M.days64):
        i0, i1 = M._span(M.at_time(d, 570), M.at_time(d, 630))
        if i1 - i0 < min_bars or not M.on_day(i1, j) or i1 >= M.rth_last[j]:
            continue
        od = _range_orders(M, j, i0, i1, i1, mode, s, target)
        if od is not None:
            out.append(od)
    return out


def orders_weekend_gap(M, at, mode="fade", g=0.1, k=1.0, exit="mon08"):
    out = []
    brk = np.flatnonzero(np.diff(M.et) > np.timedelta64(36 * 60, "m"))
    for b in brk:
        r = b + 1
        if r + 1 >= len(M.et):
            continue
        db, dr = M.et[b].astype("datetime64[D]"), M.et[r].astype("datetime64[D]")
        jp = int(np.searchsorted(M.days64, db, side="right"))      # days completed up to the break
        j1 = int(np.searchsorted(M.days64, dr))                     # first regular-hours day after the reopen
        if j1 >= len(M.days64) or jp >= len(at):
            continue
        a = at[jp]
        F, WO = float(M.c[b]), float(M.o[r])
        gap = WO - F
        if not np.isfinite(a) or abs(gap) < g * a or gap == 0:
            continue
        E = float(M.c[r])
        side = -int(np.sign(gap)) if mode == "fade" else int(np.sign(gap))
        T = F if mode == "fade" else NAN
        if mode == "fade" and side * (T - E) <= 0:
            continue
        S = E - side * k * a
        end = (int(np.searchsorted(M.et, M.at_time(M.days64[j1], 480))) - 1) if exit == "mon08" else int(M.rth_last[j1])
        if end < r + 1:
            continue
        out.append({"place": r + 1, "last_fill": r + 1, "end": end, "legs": [(side, "market", E, S, T)], "day": j1})
    return out


def run_orders(o, h, l, c, orders, through=0.25):
    """Trades (one at a time) with points, dollars per MNQ, R and % of price at three costs."""
    orders = sorted(orders, key=lambda x: x["place"])
    K = len(orders)
    cols = ["place", "fill_i", "exit_i", "side", "E", "S", "T", "fill", "exit", "how", "risk", "pts", "pts_net",
            "usd", "R", "R_net", "pct_mnq", "pct_stress", "pct_low", "day"]
    if K == 0:
        return pd.DataFrame(columns=cols)
    L = np.full((K, 2, 5), np.nan)
    for k, od in enumerate(orders):
        for jj, (side, kind, E, S, T) in enumerate(od["legs"]):
            L[k, jj] = [side, KIND[kind], E, S, T]
    pl = np.array([od["place"] for od in orders], np.int64)
    lf = np.array([od["last_fill"] for od in orders], np.int64)
    en = np.array([od["end"] for od in orders], np.int64)
    res = lv.sim_minutes(np.asarray(o, float), np.asarray(h, float), np.asarray(l, float), np.asarray(c, float),
                         L, pl, lf, en, float(through))
    rows = []
    for k in np.flatnonzero(res[:, 0] == 1):
        side = int(res[k, 1])
        jj = 0 if L[k, 0, 0] == side else 1
        E, S, T = L[k, jj, 2], L[k, jj, 3], L[k, jj, 4]
        fill, ex = res[k, 2], res[k, 4]
        risk = abs(E - S)
        pts = side * (ex - fill)
        rows.append({"place": int(pl[k]), "fill_i": int(res[k, 3]), "exit_i": int(res[k, 5]), "side": side, "E": E,
                     "S": S, "T": T, "fill": fill, "exit": ex, "how": {1: "stop", 2: "target", 3: "time"}[int(res[k, 6])],
                     "risk": risk, "pts": pts, "pts_net": pts - MNQ_RT_PTS, "usd": MNQ_USD_PT * (pts - MNQ_RT_PTS),
                     "R": pts / risk, "R_net": (pts - MNQ_RT_PTS) / risk, "pct_mnq": (pts - MNQ_RT_PTS) / fill * 100,
                     "pct_stress": pts / fill * 100 - 0.02, "pct_low": pts / fill * 100 - 0.005,
                     "day": orders[k].get("day", -1)})
    return pd.DataFrame(rows, columns=cols)
