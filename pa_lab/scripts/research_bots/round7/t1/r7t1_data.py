"""R7-T1 data: one global minute path per market (Dukascopy, all hours, from the round-6 T1a cache which is already
cut at 2025-12-31; read under unlock('final_test')), sessions (09:30-16:00 NY incl. half-days) with Yahoo warm-up days
in front, time look-ups ("price at T", "open at T"), daily indicators, metrics, dollars and TRIALS logging."""
import csv
import datetime as dt
import io
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, LAB / "scripts", LAB):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round7" / "t1"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO = LAB / "data" / "yahoo"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r7t1")
R6 = Path("/tmp/claude-0/s/721108676186/scratchpad/r6t1a")
END = pd.Timestamp("2025-12-31")
BOT = "R7-T1"
NY = "America/New_York"
MARKET = {"NQ": {"yahoo": "^NDX", "pts": 1.12, "usd": 2.0, "iv": ("^VXN", "^VIX"), "name": "MNQ"},
          "ES": {"yahoo": "^GSPC", "pts": 0.75, "usd": 5.0, "iv": ("^VIX",), "name": "MES"}}
NNQ_PTS, NNQ_USD = 2.25, 0.20
PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01")]
GAP_MIN = 5 * 1440


# ------------------------------------------------------------------ sessions from minutes
def local_minutes(ts_utc_ns):
    """UTC ns timestamps -> New York wall-clock minutes since 1970-01-01 (int64)."""
    loc = pd.to_datetime(np.asarray(ts_utc_ns, np.int64), utc=True).tz_convert(NY).tz_localize(None)
    return (loc.to_numpy().astype("datetime64[m]").astype(np.int64))


def build_path(ts_utc_ns, po, ph, pl, pc):
    ts = np.asarray(ts_utc_ns, np.int64)
    loc = local_minutes(ts)
    utc_min = ts // 60_000_000_000
    gap = np.r_[False, np.diff(utc_min) > GAP_MIN]
    return {"po": np.asarray(po, float), "ph": np.asarray(ph, float), "pl": np.asarray(pl, float),
            "pc": np.asarray(pc, float), "gap": gap, "loc": loc}


def sessions(P, min_minutes=150, first_by=575):
    """Sessions = NY dates with regular-hours minutes 09:30-15:59 (>= min_minutes, first by 09:35). Columns: date,
    open, high, low, close, oi (09:30 bar index), ci (last regular bar index), half (regular hours end by 13:00)."""
    loc = P["loc"]
    day = loc // 1440
    mod = loc - day * 1440
    rth = (mod >= 570) & (mod < 960)
    idx = np.flatnonzero(rth)
    g = pd.DataFrame({"day": day[idx], "i": idx, "h": P["ph"][idx], "l": P["pl"][idx], "mod": mod[idx]}).groupby("day")
    a = g.agg(n=("i", "size"), first=("i", "min"), last=("i", "max"), high=("h", "max"), low=("l", "min"),
              fmod=("mod", "min"), lmod=("mod", "max"))
    a = a[(a.n >= min_minutes) & (a.fmod <= first_by)]
    first, last = a["first"].to_numpy(), a["last"].to_numpy()
    return pd.DataFrame({"date": pd.to_datetime(a.index.to_numpy() * 86400, unit="s"),
                         "open": P["po"][first], "high": a.high.to_numpy(), "low": a.low.to_numpy(),
                         "close": P["pc"][last], "oi": first, "ci": last, "half": a.lmod.to_numpy() < 780,
                         "lmod": a.lmod.to_numpy()}).reset_index(drop=True)


def nyse_clean(S, holidays, unplanned, half_days):
    """Addendum 2026-12-22: drop NYSE holiday dates (the CFD trades a short session on them), mark half-days from
    the NYSE rule list, and drop other sessions whose regular-hours data ends before 15:50 (data gaps).
    Returns (cleaned sessions, counts dict)."""
    d = pd.DatetimeIndex(S.date)
    hol = d.isin(pd.DatetimeIndex(holidays)) | d.isin(pd.DatetimeIndex(sorted(unplanned)))
    half = d.isin(pd.DatetimeIndex(half_days))
    short = (S.lmod.to_numpy() < 950) & ~half
    keep = ~hol & ~short
    S2 = S[keep].copy()
    S2["half"] = half[keep]
    cnt = {"holiday_sessions_dropped": int(hol.sum()), "short_data_sessions_dropped": int((short & ~hol).sum()),
           "half_days": int(half[keep].sum()), "half_days_ending_after_1305": int((half[keep] & (S.lmod.to_numpy()[keep] > 785)).sum())}
    return S2.reset_index(drop=True), cnt


def half_day_close(P, S):
    """Half-days close at 13:00 (the cash close): close = price at 13:00, high/low over 09:30-12:59."""
    S = S.copy()
    h = np.flatnonzero(S.half.to_numpy())
    if len(h):
        j = at_before(P, wall(S.date.iloc[h], 13, 0))
        ok = j > S.oi.to_numpy()[h]
        h, j = h[ok], j[ok]
        cuts = np.vstack([S.oi.to_numpy()[h], j + 1]).T.ravel()
        S.loc[S.index[h], "high"] = np.maximum.reduceat(P["ph"], cuts)[::2]
        S.loc[S.index[h], "low"] = np.minimum.reduceat(P["pl"], cuts)[::2]
        S.loc[S.index[h], "close"] = P["pc"][j]
        S.loc[S.index[h], "ci"] = j
    return S


def at_before(P, T):
    """Index of the last bar starting before T (wall minutes; "price at T" = its close), -1 if none within 15 min."""
    T = np.asarray(T, np.int64)
    j = np.searchsorted(P["loc"], T, "left") - 1
    ok = (j >= 0)
    jj = np.where(ok, j, 0)
    ok &= P["loc"][jj] >= T - 15
    return np.where(ok, j, -1)


def at_open(P, T):
    """Index of the first bar starting at/after T ("open at T"), -1 if none within 15 min."""
    T = np.asarray(T, np.int64)
    j = np.searchsorted(P["loc"], T, "left")
    ok = j < len(P["loc"])
    jj = np.where(ok, j, 0)
    ok &= P["loc"][jj] <= T + 15
    return np.where(ok, j, -1)


def wall(dates, hh, mm, day_offset=0):
    """Wall minutes of hh:mm on each date (+ day_offset calendar days)."""
    d = pd.DatetimeIndex(dates).to_numpy().astype("datetime64[D]").astype(np.int64) + day_offset
    return d * 1440 + hh * 60 + mm


# ------------------------------------------------------------------ market object
class Market:
    """S: sessions (warm-up Yahoo rows first, lab=False; no minute indices for them); P: the minute path."""

    def __init__(self, P, S, mk="NQ"):
        self.P, self.S, self.mk = P, S.reset_index(drop=True), mk
        self.n = len(self.S)
        self.lab = self.S["lab"].to_numpy(bool)
        self.nw = int((~self.lab).sum())
        self.ci = self.S["ci"].to_numpy(np.int64)
        self.oi = self.S["oi"].to_numpy(np.int64)
        self.dates = pd.DatetimeIndex(self.S["date"])
        self.half = self.S["half"].to_numpy(bool)
        nxt = np.r_[self.dates[1:].to_numpy(), np.datetime64("NaT", "ns")]
        self.next_date = pd.DatetimeIndex(nxt)
        self.pts, self.usd = MARKET.get(mk, MARKET["NQ"])["pts"], MARKET.get(mk, MARKET["NQ"])["usd"]
        labci = np.where(self.lab, self.ci, -1)
        self._labci = labci
        self._lab_sess = np.flatnonzero(self.lab)
        self.pmask = {}
        for nm, a, b in PERIODS:
            self.pmask[nm] = self.lab & (self.dates >= a) & (self.dates < b)
        self.pmask["all"] = self.lab.copy()

    def sess_of_bar(self, j):
        """Session whose path segment holds bar j (bars after session s-1's close up to session s's close)."""
        ls = self._lab_sess
        k = np.searchsorted(self.ci[ls], np.asarray(j, np.int64), "left")
        k = np.minimum(k, len(ls) - 1)
        return ls[k]


def splice(warm, S):
    w = warm[warm.date < S.date.iloc[0]].copy()
    w["oi"] = -1; w["ci"] = -1; w["half"] = False; w["lab"] = False; w["lmod"] = -1
    S = S.copy(); S["lab"] = True
    return pd.concat([w[S.columns], S], ignore_index=True)


def load_yahoo(sym, start=None, end=None):
    d = pd.read_csv(YAHOO / f"{sym}.csv", parse_dates=["date"])
    d = d[d.date <= END]
    if start is not None:
        d = d[d.date >= start]
    if end is not None:
        d = d[d.date <= end]
    d = d.dropna(subset=["open", "high", "low", "close"])
    d = d[(d.open > 0) & (d.high >= d.low)].reset_index(drop=True)
    d["high"] = d[["open", "high", "close"]].max(axis=1); d["low"] = d[["open", "low", "close"]].min(axis=1)
    return d[["date", "open", "high", "low", "close"]]


def market(mk):
    """Lab market (cached in SCR). Reading the lab-window minutes needs LAB_UNLOCK=final_test."""
    from lab.guard import unlock
    SCR.mkdir(parents=True, exist_ok=True)
    f = SCR / f"mkt_{mk}.pkl"
    with unlock("final_test"):
        if f.exists():
            with open(f, "rb") as fh:
                P, S = pickle.load(fh)
            return Market(P, S, mk)
        with open(R6 / f"prep_{mk}.pkl", "rb") as fh:
            d, P0, nw = pickle.load(fh)
    s0 = int(P0["seg"][nw])
    P = build_path(P0["ts"][s0:], P0["po"][s0:], P0["ph"][s0:], P0["pl"][s0:], P0["pc"][s0:])
    S = sessions(P)
    assert S.date.iloc[-1] <= END, "data after 31 Dec 2025"
    import r7t1_ideas as ri
    S, cnt = nyse_clean(S, ri.nyse_holidays(2012, 2026), ri.UNPLANNED, ri.rule_half_days(2012, 2026))
    S = half_day_close(P, S)
    (SCR / f"sessions_{mk}.json").write_text(__import__("json").dumps(cnt))
    S = splice(d.iloc[:nw][["date", "open", "high", "low", "close"]], S)
    with open(f, "wb") as fh:
        pickle.dump((P, S), fh)
    return Market(P, S, mk)


def synthetic_market(n_days=1500, seed=0, start="2015-01-05", warm=260):
    """Random-walk 24-hour minutes (lab_checks.random_walk_bars) -> Market; first `warm` sessions act as warm-up."""
    m = lc.random_walk_bars(n_days, seed=seed, start=start, session="24h")
    tick = 0.25
    o, h, l, c = ((m[x].to_numpy(float) / tick).round() * tick for x in ("open", "high", "low", "close"))
    h = np.maximum(h, np.maximum(o, c)); l = np.minimum(l, np.minimum(o, c))
    ts = pd.DatetimeIndex(m.ts_event).as_unit("ns").asi8
    P = build_path(ts, o, h, l, c)
    S = sessions(P)
    S["lab"] = np.arange(len(S)) >= warm
    return Market(P, S, "NQ")


# ------------------------------------------------------------------ indicators on session bars
def sma(x, n):
    return pd.Series(x).rolling(n, min_periods=n).mean().to_numpy()


def atr(h, l, c, n):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()


def rsi_wilder(c, n):
    d = np.diff(c, prepend=np.nan)
    up, dn = np.where(d > 0, d, 0.0), np.where(d < 0, -d, 0.0)
    up[0] = dn[0] = np.nan
    au = pd.Series(up).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    ad = pd.Series(dn).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    r[(ad == 0) & (au > 0)] = 100.0
    return r


def ibs(h, l, c):
    rng = h - l
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)


def iv_series(dates, names):
    out = pd.Series(np.nan, index=pd.DatetimeIndex(dates))
    for nm in names:
        f = YAHOO / f"{nm}.csv"
        v = pd.read_csv(f, parse_dates=["date"])
        v = v[v.date <= END].dropna(subset=["close"]).set_index("date")["close"]
        al = v.reindex(out.index.union(v.index)).ffill().reindex(out.index)
        al[al.index < v.index[0]] = np.nan
        out = out.fillna(al)
    return out.to_numpy()


def daily_features(S, mk="NQ", iv=None, vix=None):
    o, h, l, c = (S[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    r = np.r_[np.nan, c[1:] / c[:-1] - 1]
    F = {"o": o, "h": h, "l": l, "c": c, "r": r, "ibs": ibs(h, l, c), "atr14": atr(h, l, c, 14),
         "atr10": atr(h, l, c, 10), "sma5": sma(c, 5), "sma200": sma(c, 200), "rsi2": rsi_wilder(c, 2),
         "sig20": np.r_[np.nan, pd.Series(r).rolling(20, min_periods=20).std().to_numpy()[:-1]]}
    dates = pd.DatetimeIndex(S["date"])
    if iv is None:
        iv = iv_series(dates, MARKET.get(mk, MARKET["NQ"])["iv"])
    if vix is None:
        vix = iv_series(dates, ("^VIX",))
    prev = np.r_[np.nan, iv[:-1]]
    F["iv_prev"] = prev
    F["stretch"] = prev >= 1.05 * sma(prev, 10)
    F["vix"] = vix
    # session position in the month
    ym = dates.year * 12 + dates.month
    pos = pd.Series(np.ones(len(S))).groupby(ym).cumsum().to_numpy()
    cnt = pd.Series(np.ones(len(S))).groupby(ym).transform("size").to_numpy()
    F["tom"] = (pos <= 2) | (pos > cnt - 3)
    return F


# ------------------------------------------------------------------ results
def trade_table(M, tr, cost_pts):
    """Adds sessions, dates, net points, % pnl and hours held to a trade list."""
    t = tr.copy()
    if not len(t):
        for k in ("s_in", "s_out", "net", "pct", "hours"):
            t[k] = []
        return t
    t["s_in"] = M.sess_of_bar(t.i_in.to_numpy()); t["s_out"] = M.sess_of_bar(t.i_out.to_numpy())
    t["d_in"] = M.dates[t.s_in.to_numpy()]; t["d_out"] = M.dates[t.s_out.to_numpy()]
    t["hours"] = (M.P["loc"][t.i_out.to_numpy()] - M.P["loc"][t.i_in.to_numpy()]) / 60.0
    return t


def daily_pct(M, t, net):
    out = np.zeros(M.n)
    if len(t):
        np.add.at(out, t.s_out.to_numpy(np.int64), net / t.px_in.to_numpy(float) * 100.0)
    return out


def period_stats(M, t, net, R=None):
    """Per period: trades (by entry session), Sharpe, sum points, avg points, win."""
    dp = daily_pct(M, t, net)
    rows = {}
    for nm in ("p1", "p2", "p3", "all"):
        pm = M.pmask[nm]
        tm = pm[t.s_in.to_numpy(np.int64)] if len(t) else np.zeros(0, bool)
        x = net[tm]
        rows[nm] = {"trades": int(tm.sum()), "sharpe": lc.sharpe(dp[pm]), "sum_pts": float(x.sum()),
                    "avg_pts": float(x.mean()) if len(x) else np.nan, "win": float((x > 0).mean()) if len(x) else np.nan}
    return rows


def deflated_sharpe(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado (2014), as round 5 (r5m_core.deflated_sharpe)."""
    from scipy.stats import norm, skew, kurtosis
    pnl = np.asarray(pnl, float)
    sr_ann = lc.sharpe(pnl)
    sr, sd = sr_ann / math.sqrt(252), sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": float(norm.cdf(z)), "sr0_ann": float(sr0 * math.sqrt(252)), "sharpe_ann": sr_ann, "n_trials": int(n_tr)}


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(usd, exit_dates):
    usd = np.asarray(usd, float)
    ed = pd.to_datetime(pd.Series(exit_dates)).reset_index(drop=True)
    if not len(usd):
        return {"trades": 0}
    yr = pd.Series(usd).groupby(ed.dt.year.to_numpy()).sum()
    mo = pd.Series(usd).groupby((ed.dt.year * 100 + ed.dt.month).to_numpy()).sum()
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())
    ntop = math.ceil(0.01 * len(usd))
    srt = np.sort(usd)
    years = (ed.iloc[-1] - pd.Timestamp("2012-12-01")).days / 365.25 if len(ed) else 1.0
    return {"trades": int(len(usd)), "total": float(usd.sum()), "per_year_avg": float(usd.sum() / max(years, 1e-9)),
            "avg_trade": float(usd.mean()), "worst_month": float(mo.min()), "max_drop": dd,
            "longest_losing_streak": _streak(usd), "without_top1pct": float(srt[:len(srt) - ntop].sum()),
            "win": float((usd > 0).mean()), "per_year": {int(k): round(float(v)) for k, v in yr.items()}}


def log_trials(rows):
    """rows: [(idea, version, window)] appended in ONE write."""
    buf = io.StringIO(); w = csv.writer(buf); today = dt.date.today().isoformat()
    for idea, v, win in rows:
        w.writerow([BOT, idea, v, win, today])
    with open(TRIALS, "a", newline="") as f:
        f.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def md(df, digits=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:,.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[cc].iloc[i]) for cc in cols) + " |" for i in range(len(df))])
