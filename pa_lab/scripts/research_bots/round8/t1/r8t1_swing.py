"""R8-T1 swing family on minutes (ideas 3-5): market adapters (US via the R7-T1 cache; gold COMEX day / gold 24h day /
ASX SPI day from r8_markets minutes, Yahoo warm-up rows spliced in front), daily-close swing requests for the R7-T1
order engine (entry at a session close, exit at a later session close, resting stop on minutes, >5-day gap rule),
and the per-market weekly flush (round-7 pick, unchanged).

    LAB_UNLOCK=final_test python -I scripts/research_bots/round8/t1/r8t1_swing.py us_flush
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402

rd, en, lc = co.rd, co.en, co.lc
NAN = np.nan
# session windows in local wall minutes after a shift: (shift minutes, start, end, full minutes, tz market)
SESS = {"comex": (0, 500, 810, 310, "GOLD"), "gold24": (360, 0, 1380, 1380, "GOLD"), "asx": (0, 590, 990, 400, "ASX"),
        "asx1625": (0, 590, 985, 395, "ASX")}
# (min share of the full minute count, last bar within this many minutes of the window end or None) - COMMON_RULES
# addendum 2026-12-24: ASX 80% + last-bar rule; gold keeps the declared 70%
RULE = {"comex": (0.7, None), "gold24": (0.7, None), "asx": (0.8, 5), "asx1625": (0.8, 5)}
YWARM = {"comex": "GC=F", "gold24": "GC=F", "asx": "^AXJO", "asx1625": "^AXJO"}
TICK = {"comex": 0.10, "gold24": 0.10, "asx": 1.0, "asx1625": 1.0, "NQ": 0.25, "ES": 0.25}
LAST_DROP = pd.Series(dtype=int)


def sessions_local(P, kind, holidays=()):
    """Sessions from a minute path whose P['loc'] is local wall minutes: key day = floor((loc + shift) / 1440),
    bars with (loc + shift) mod 1440 in [start, end); weekdays only; >= RULE share of the full minute count (70%;
    ASX 80% and the last bar within 5 minutes of the window end). LAST_DROP = weekday days dropped, per year."""
    global LAST_DROP
    shift, a, b, full, _ = SESS[kind]
    share, slack = RULE[kind]
    x = P["loc"] + shift
    day = x // 1440
    mod = x - day * 1440
    keep = (mod >= a) & (mod < b)
    idx = np.flatnonzero(keep)
    g = pd.DataFrame({"day": day[idx], "i": idx, "h": P["ph"][idx], "l": P["pl"][idx]}).groupby("day")
    s = g.agg(n=("i", "size"), first=("i", "min"), last=("i", "max"), high=("h", "max"), low=("l", "min"))
    dates = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
    wkday = (dates.day_of_week < 5) & ~dates.isin(pd.DatetimeIndex(list(holidays)))
    ok = (s.n.to_numpy() >= share * full) & wkday
    if slack is not None:
        lm = mod[s["last"].to_numpy()]
        ok &= lm >= b - 1 - slack
    LAST_DROP = pd.Series(1, index=dates[wkday & ~ok]).groupby(dates[wkday & ~ok].year).sum() if (wkday & ~ok).any() \
        else pd.Series(dtype=int)
    s = s[ok]; dates = dates[ok]
    first, last = s["first"].to_numpy(), s["last"].to_numpy()
    return pd.DataFrame({"date": dates, "open": P["po"][first], "high": s.high.to_numpy(), "low": s.low.to_numpy(),
                         "close": P["pc"][last], "oi": first, "ci": last, "half": False,
                         "lmod": np.zeros(len(s), int)}).reset_index(drop=True), int((~ok).sum())


def local_market(kind, m=None, P=None, warm=True, mk=None):
    """Market object (rd.Market) for gold / ASX sessions from r8_markets minutes (read under unlock)."""
    import r8_markets as rm
    if P is None:
        P = rm.build_path(m, SESS[kind][4])
    hol = []
    if kind == "comex":
        import r7t1_ideas as ri
        hol = ri.nyse_holidays(2012, 2026)
    S, dropped = sessions_local(P, kind, hol)
    S = S[S.date <= rd.END]
    if warm:
        w = rd.load_yahoo(YWARM[kind], end=S.date.iloc[0] - pd.Timedelta(days=1))
        S = rd.splice(w, S)
    else:
        S = S.copy(); S["lab"] = True
    M = rd.Market(P, S, mk or "NQ")
    M.kind = kind
    M.dropped = dropped
    M.drop_by_year = LAST_DROP.copy()
    return M


def features(M, iv_names=None):
    """Daily features on a market's sessions (+ SMA100, 63-day return, prior high, weekly flush)."""
    iv = rd.iv_series(M.dates, iv_names) if iv_names else np.full(M.n, NAN)
    F = rd.daily_features(M.S, "NQ", iv=iv, vix=iv)
    c = F["c"]
    F["sma100"] = rd.sma(c, 100)
    F["ret63"] = np.r_[np.full(63, NAN), c[63:] / c[:-63] - 1]
    F["pdh"] = np.r_[NAN, F["h"][:-1]]
    wk = (M.dates - pd.to_timedelta(M.dates.day_of_week, unit="D")).normalize()
    g = pd.DataFrame({"wk": wk, "h": F["h"], "l": F["l"]}).groupby("wk")
    H, L = g.h.transform("max").to_numpy(), g.l.transform("min").to_numpy()
    last = np.r_[wk[1:] != wk[:-1], True]
    with np.errstate(invalid="ignore", divide="ignore"):
        wibs = np.where(H > L, (c - L) / np.where(H > L, H - L, 1), 0.5)
    F["wflush"] = last & (wibs < 0.25)
    F["week"] = wk
    return F


def swing_requests(M, sig, ok, cap, stop_dist=None, size=None, entry_bar=None):
    """Requests for the R7-T1 engine: market entry at the close of session t (or entry_bar[t]), exit at the close of
    the first later session u with ok[u] (cap sessions), resting stop distance stop_dist[t] (NaN none)."""
    lab = M.lab
    idx = np.flatnonzero(sig & lab & np.r_[lab[1:], False])
    rows = {f: [] for f in en.FIELDS}
    sz = []
    for t in idx:
        u = co.swing_exit(ok, t, cap)
        if u <= t or not lab[u]:
            continue
        a = M.ci[t] if entry_bar is None else entry_bar[t]
        if a < 0:
            continue
        rows["sig"].append(t); rows["side"].append(1); rows["kind"].append(0); rows["a"].append(a)
        rows["b"].append(a); rows["L"].append(NAN)
        rows["sd"].append(stop_dist[t] if stop_dist is not None else NAN)
        rows["tabs"].append(NAN); rows["toff"].append(NAN); rows["x"].append(M.ci[u]); rows["xo"].append(False)
        sz.append(1.0 if size is None else float(size[t]))
    return en.requests(rows), np.asarray(sz)


def run_swing(M, R, sz, tick):
    t = en.simulate(M.P, R, tick=tick)
    t = rd.trade_table(M, t, M.pts)
    if len(t):
        m = pd.Series(sz, index=np.asarray(R["sig"])).groupby(level=0).first()
        t["size"] = m.reindex(t.sig.to_numpy()).to_numpy()
        t["days"] = t.s_out - t.s_in
    return t


def flush_trades(M, F, size=None, tick=0.25):
    ok = F["c"] > F["sma5"]
    R, sz = swing_requests(M, F["wflush"], ok, 10, size=size)
    return run_swing(M, R, sz, tick)


def us_flush():
    """The round-7 weekly flush pick re-run with this code on NQ / ES (check against round 7's numbers)."""
    out = {}
    for mk in ("NQ", "ES"):
        M = rd.market(mk)
        F = features(M)
        t = flush_trades(M, F)
        net = co.net_pts(t, M.pts)
        ps = rd.period_stats(M, t, net)
        d = rd.dollars(net * co.COST[mk][1], t.d_out)
        out[mk] = {"trades": int(len(t)), "sharpe": {k: v["sharpe"] for k, v in ps.items()},
                   "per_year_avg": d["per_year_avg"], "avg_trade": d["avg_trade"]}
        t.to_csv(co.SCR / f"flush_{mk}.csv", index=False)
    (co.OUT / "weekly_flush4" / "us_legs_check.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    co.SCR.mkdir(parents=True, exist_ok=True)
    {"us_flush": us_flush}[sys.argv[1]]()
