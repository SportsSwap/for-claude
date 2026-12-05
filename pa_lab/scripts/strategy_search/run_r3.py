"""Strategy search round 3: event days (see DECLARATION_R3.md). Run from pa_lab with LAB_UNLOCK=final_test."""
import sys, time, json, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402
import bars as B        # noqa: E402
NEWS = Path(__file__).resolve().parents[2] / "data" / "news"
NPLACEBO = 200


def event_days():
    a = pd.read_csv(NEWS / "fomc_history.csv"); b = pd.read_csv(NEWS / "news_calendar.csv")
    ev = pd.concat([a[["date", "event"]], b[["date", "event"]]]).drop_duplicates()
    out = {}
    for name in ("FOMC", "NFP", "CPI"):
        out[name] = np.array(sorted({dt.date.fromisoformat(x).toordinal() for x in ev[ev.event == name].date}), dtype=np.int64)
    return out


def nyse_holidays(y0=2012, y1=2027):
    from pandas.tseries.holiday import (AbstractHolidayCalendar, Holiday, USMartinLutherKingJr, USPresidentsDay, GoodFriday,
                                        USMemorialDay, USLaborDay, USThanksgivingDay, nearest_workday)

    class NYSE(AbstractHolidayCalendar):
        rules = [Holiday("NY", month=1, day=1, observance=nearest_workday), USMartinLutherKingJr, USPresidentsDay, GoodFriday,
                 USMemorialDay, Holiday("J19", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
                 Holiday("July4", month=7, day=4, observance=nearest_workday), USLaborDay, USThanksgivingDay,
                 Holiday("Xmas", month=12, day=25, observance=nearest_workday)]
    h = NYSE().holidays(f"{y0}-01-01", f"{y1}-12-31")
    return np.array(sorted(x.date().toordinal() for x in h if x.weekday() < 5), dtype=np.int64)


# --------------------------------------------------------------------------- kernels (5m stock bars)
@njit(cache=True)
def _h1(k, newday, lastofday, isev, isprev, entry0935, exit1355):
    n = len(k); pos = np.zeros(n); p = 0.0
    for t in range(n):
        if p == 1.0 and isev[t] and ((exit1355 and k[t] >= 260) or lastofday[t]):
            p = 0.0
        if p == 0.0:
            if (not entry0935) and isprev[t] and lastofday[t]:
                p = 1.0
            elif entry0935 and isev[t] and k[t] == 0:
                p = 1.0
        if p == 1.0 and not isev[t] and not isprev[t]:
            p = 0.0
        pos[t] = p
    return pos


@njit(cache=True)
def _h2(c, k, lastofday, isev, kdir, follow):
    n = len(c); pos = np.zeros(n); p = 0.0; p0 = np.nan
    for t in range(n):
        if not isev[t]:
            p = 0.0; pos[t] = 0.0; continue
        if k[t] == 260:
            p0 = c[t]
        if k[t] == kdir and not np.isnan(p0):
            s = 1.0 if c[t] > p0 else (-1.0 if c[t] < p0 else 0.0)
            p = s if follow else -s
        if lastofday[t]:
            p = 0.0; p0 = np.nan
        pos[t] = p
    return pos


@njit(cache=True)
def _h3(c, k, newday, lastofday, isev, follow, exit_k):
    n = len(c); pos = np.zeros(n); p = 0.0; prevclose = np.nan; dayclose = np.nan
    for t in range(n):
        if newday[t]:
            prevclose = dayclose; p = 0.0
        if p != 0.0 and (k[t] >= exit_k or lastofday[t]):
            p = 0.0
        if isev[t] and k[t] == 0 and not np.isnan(prevclose):
            s = 1.0 if c[t] > prevclose else (-1.0 if c[t] < prevclose else 0.0)
            p = s if follow else -s
        if lastofday[t]:
            dayclose = c[t]; p = 0.0
        pos[t] = p
    return pos


def flags(d, evdays):
    ud = d.udays
    isev_day = np.isin(ud, evdays)
    isprev_day = np.r_[isev_day[1:], False]           # the trading day before an event day
    return isev_day[d.dayidx], isprev_day[d.dayidx]


def h1(d, entry, exit):
    isev, isprev = flags(d, d.ev["FOMC"])
    return _h1(d.k, d.newday, d.lastofday, isev, isprev, entry == "09:35", exit == "13:55"), E.nanx(len(d.c))


def h2(d, after, how):
    isev, _ = flags(d, d.ev["FOMC"])
    kdir = {"14:05": 270, "14:15": 280, "14:30": 295}[after]
    return _h2(d.c, d.k, d.lastofday, isev, kdir, how == "follow"), E.nanx(len(d.c))


def h3(d, events, how, T):
    ev = {"NFP": d.ev["NFP"], "CPI": d.ev["CPI"], "both": np.union1d(d.ev["NFP"], d.ev["CPI"])}[events]
    isev, _ = flags(d, ev)
    return _h3(d.c, d.k, d.newday, d.lastofday, isev, how == "follow", min(T, 385)), E.nanx(len(d.c))


def h4(d, held):
    # daily bars: hold into the last trading day(s) before a holiday
    ud = d.udays
    nxt = np.r_[ud[1:], ud[-1] + 7]
    H = set(int(x) for x in d.ev["HOL"])
    # a holiday lies between this day and the next (real holidays), or the next day is a placebo holiday
    pre = np.array([any(h in H for h in range(a + 1, b)) or int(b) in H for a, b in zip(ud, nxt)])
    hold = pre.copy()
    if held == 2:
        hold |= np.r_[pre[1:], False]
    pos = np.zeros(len(d.c))
    pos[:-1] = hold[1:].astype(float)               # position from close t earns day t+1
    return pos, E.nanx(len(d.c))


FAMS = {"H1_prefomc": (h1, {"entry": ["16:00", "09:35"], "exit": ["13:55", "16:00"]}, True),
        "H2_fomcreact": (h2, {"after": ["14:05", "14:15", "14:30"], "how": ["follow", "fade"]}, False),
        "H3_report": (h3, {"events": ["NFP", "CPI", "both"], "how": ["follow", "fade"], "T": [60, 180, 385]}, False),
        "H4_preholiday": (h4, {"held": [1, 2]}, True)}
for f, (fn, g, lo) in FAMS.items():
    E.FAMILIES[f] = (fn, g)


def daily_loose(market):
    """Regular-hours daily bars keeping half days (for H4)."""
    import wickless_backtest as wb
    m = wb.minutes(market)
    et = m["et"]; hm = (et.dt.hour * 60 + et.dt.minute).to_numpy(); k = hm - 570
    keep = (k >= 0) & (k < 390)
    s = m.loc[keep, ["open", "high", "low", "close"]].reset_index(drop=True)
    s["k"] = k[keep]; s["day"] = et[keep].dt.date.map(lambda x: x.toordinal()).to_numpy()
    cnt = s.groupby("day")["k"].agg(["size", "min"])
    s = s[s["day"].isin(set(cnt.index[(cnt["size"] >= 150) & (cnt["min"] <= 5)])) & (s["day"] >= B.STOCK_START)]
    b = B.agg(s.reset_index(drop=True), 0)
    return E.Data(b, "stock", "1D")


def placebo_ev(d, fam, rng):
    ev = dict(d.ev)
    ud = d.udays
    yrs = np.array([dt.date.fromordinal(int(x)).year for x in ud])
    keys = ["HOL"] if fam == "H4_preholiday" else (["FOMC"] if fam in ("H1_prefomc", "H2_fomcreact") else ["NFP", "CPI"])
    for key in keys:
        real = d.ev[key]
        if key == "HOL":
            # fake holidays: weekdays that are trading days, same count per year; the day before them becomes "pre-holiday"
            ryrs = np.array([dt.date.fromordinal(int(x)).year for x in real])
            fake = []
            for y in np.unique(yrs):
                cand = ud[(yrs == y)]
                nn = int((ryrs == y).sum())
                fake += list(rng.choice(cand, size=min(nn, len(cand)), replace=False))
            ev[key] = np.array(sorted(fake), dtype=np.int64)
        else:
            others = np.setdiff1d(ud, np.concatenate([d.ev["FOMC"], d.ev["NFP"], d.ev["CPI"]]))
            oyrs = np.array([dt.date.fromordinal(int(x)).year for x in others])
            ryrs = np.array([dt.date.fromordinal(int(x)).year for x in np.intersect1d(real, ud)])
            fake = []
            for y in np.unique(ryrs):
                fake += list(rng.choice(others[oyrs == y], size=int((ryrs == y).sum()), replace=False))
            ev[key] = np.array(sorted(fake), dtype=np.int64)
    return ev


def main():
    t0 = time.time()
    evs = event_days(); evs["HOL"] = nyse_holidays()
    rows = []; datas = {}
    for market in ("NQ", "ES"):
        d5 = R.make(market, "stock", "5m"); d5.ev = evs
        dd = daily_loose(market); dd.ev = evs
        datas[market] = (d5, dd)
        bh5, bhd = R.bh(d5), R.bh(dd)
        for fam in FAMS:
            d = dd if fam == "H4_preholiday" else d5
            b = bhd if fam == "H4_preholiday" else bh5
            rows += R.rows_for(d, fam, market, {"bh_p1": b[0], "bh_p2": b[1], "bh_p3": b[2]})
            print(f"{time.time()-t0:6.0f}s", market, fam, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "all_versions_r3.csv", index=False)
    lo = df[df.cost == E.COSTS[0]]
    picks = lo.sort_values("robust_p1").groupby(["family", "market"]).tail(1).copy()
    picks["holds"] = (picks.p2_sum > 0) & (picks.p3_sum > 0) & (picks.p2_sharpe >= 0.5) & (picks.p3_sharpe >= 0.5)
    picks["long_only"] = picks.family.map(lambda f: FAMS[f][2])
    picks["beats_bh"] = ~picks.long_only | ((picks.p2_sharpe > picks.bh_p2) & (picks.p3_sharpe > picks.bh_p3))
    picks["placebo_p"] = np.nan
    for i, r in picks.iterrows():          # placebo test on every pick (cheap), judged only where it matters
        d5, dd = datas[r.market]
        d = (dd if r.family == "H4_preholiday" else d5).slice_p1()
        real_ev = d5.ev
        if d.tf == "5m":
            d.atrp = E.daily_atr_pct(d)
        rng = np.random.default_rng(R.SEED)
        ge = 0
        for _ in range(NPLACEBO):
            d.ev = real_ev
            d.ev = placebo_ev(d, r.family, rng)
            res = E.search(d, r.family, E.COSTS[0])
            sc, _ = E.robust_scores(res, d.dper, 0)
            ge += max(sc.values()) >= r.robust_p1
        picks.loc[i, "placebo_p"] = (ge + 1) / (NPLACEBO + 1)
        print("placebo", r.family, r.market, picks.loc[i, "placebo_p"], flush=True)
    picks.to_csv(OUT / "picks_r3.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
