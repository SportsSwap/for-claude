"""R8-T4 calendars and the FRED 2-year yield signal (results/research_bots/round8/t4/COMMON_DECLARATION.md).

FOMC days (round-7 r7t3_cal for 2013-2025, data/news/fomc_1994_2012.csv for the old-years gate), RBA decision days
(data/news/rba_decisions.csv, rba.gov.au), monthly / quarterly options-expiry Fridays, COMEX gold option expiries,
festival dates (round8/scout_papers.md H3), and the DGS2 surprise z-score (prior 250 changes only).
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
R7 = LAB / "scripts" / "research_bots" / "round7" / "t3"
for p in (HERE, R7, LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import r7t3_cal as c7  # noqa: E402

NEWS = LAB / "data" / "news"
FRED = LAB / "data" / "fred"
LAB_END = np.datetime64("2025-12-31")
HOL = c7.HOL                      # NYSE holidays (datetime64[D])

fomc_days = c7.fomc_days
press_conference = c7.press_conference
release_days = c7.release_days
half_days = c7.half_days
nyse_days = c7.nyse_days


def fomc_old():
    """Scheduled FOMC statement days 1994-2012 (old-years gate only)."""
    d = pd.read_csv(NEWS / "fomc_1994_2012.csv").date.to_numpy().astype("datetime64[D]")
    return np.unique(d)


def rba_days(scheduled=True, end=LAB_END):
    """RBA monetary-policy decision days (14:30 Sydney); unscheduled (19 Mar 2020) dropped by default."""
    r = pd.read_csv(NEWS / "rba_decisions.csv")
    if scheduled:
        r = r[r.scheduled.astype(str) == "True"]
    d = np.unique(r.date.to_numpy().astype("datetime64[D]"))
    return d[d <= np.datetime64(end)]


# ------------------------------------------------------------------ 2-year yield
def dgs2():
    """FRED DGS2 as a float Series on dates (missing days dropped), to 31 Dec 2025."""
    d = pd.read_csv(FRED / "DGS2.csv")
    d.columns = ["date", "y"]
    d["y"] = pd.to_numeric(d.y, errors="coerce")
    d = d.dropna()
    idx = d.date.to_numpy().astype("datetime64[D]")
    s = pd.Series(d.y.to_numpy(float), index=idx)
    return s[s.index <= LAB_END]


def yield_signal(dates, series=None, win=250):
    """(s, z) for each date: s = y(t) - y(previous value), z = s / sd of the `win` changes BEFORE t.
    nan where t has no value or fewer than `win` prior changes."""
    y = dgs2() if series is None else series
    yi = y.index.to_numpy().astype("datetime64[D]")
    ch = np.r_[np.nan, np.diff(y.to_numpy(float))]
    dates = np.asarray(dates, "datetime64[D]")
    s = np.full(len(dates), np.nan); z = np.full(len(dates), np.nan)
    pos = np.searchsorted(yi, dates)
    for j, (d, p) in enumerate(zip(dates, pos)):
        if p >= len(yi) or yi[p] != d or p < win + 1:
            continue
        prior = ch[p - win:p]
        sd = np.nanstd(prior, ddof=1)
        s[j] = ch[p]
        z[j] = ch[p] / sd if sd > 0 else np.nan
    return s, z


# ------------------------------------------------------------------ expiry calendars
def third_fridays(y0, y1, months=range(1, 13)):
    """3rd Friday of each month; an NYSE holiday moves it to the Thursday before."""
    out = []
    for y in range(y0, y1 + 1):
        for m in months:
            d = dt.date(y, m, 15)
            d = d + dt.timedelta(days=(4 - d.weekday()) % 7)
            d = np.datetime64(d)
            if not np.is_busday(d, holidays=HOL):
                d = np.busday_offset(d, 0, roll="backward", holidays=HOL)
            out.append(d)
    return np.array(out, dtype="datetime64[D]")


def opex_days(kind="quarterly", y0=2012, y1=2025):
    return third_fridays(y0, y1, (3, 6, 9, 12) if kind == "quarterly" else range(1, 13))


def comex_og_expiry(y0=2012, y1=2026):
    """COMEX gold monthly option expiry for each contract month: 4 business days before the end of the month BEFORE the
    contract month; one business day earlier if that is a Friday or the day before a holiday (NYSE days stand in for
    CME business days). Returns (expiry dates, contract month 1-12)."""
    exp, mon = [], []
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            first_of_contract = np.datetime64(f"{y:04d}-{m:02d}-01")
            last_prev = np.busday_offset(first_of_contract - np.timedelta64(1, "D"), 0, roll="backward",
                                         holidays=HOL)                        # last business day of the month before
            e = np.busday_offset(last_prev, -4, roll="backward", holidays=HOL)
            nxt = np.busday_offset(e, 1, roll="forward", holidays=HOL)
            is_fri = (e.astype("datetime64[D]").astype(int) + 3) % 7 == 4    # 1970-01-01 was a Thursday
            pre_hol = (not is_fri) and (nxt - e).astype(int) > 1
            if is_fri or pre_hol:
                e = np.busday_offset(e, -1, roll="backward", holidays=HOL)
            exp.append(e); mon.append(m)
    return np.array(exp, dtype="datetime64[D]"), np.array(mon)


FESTIVALS = {
    "lunar": ["2013-02-10", "2014-01-31", "2015-02-19", "2016-02-08", "2017-01-28", "2018-02-16", "2019-02-05",
              "2020-01-25", "2021-02-12", "2022-02-01", "2023-01-22", "2024-02-10", "2025-01-29"],
    "diwali": ["2013-11-03", "2014-10-23", "2015-11-11", "2016-10-30", "2017-10-19", "2018-11-07", "2019-10-27",
               "2020-11-14", "2021-11-04", "2022-10-24", "2023-11-12", "2024-10-31", "2025-10-20"],
    "eid": ["2013-08-08", "2014-07-28", "2015-07-17", "2016-07-06", "2017-06-25", "2018-06-15", "2019-06-04",
            "2020-05-24", "2021-05-13", "2022-05-02", "2023-04-21", "2024-04-10", "2025-03-30"],
    "christmas": [f"{y}-12-25" for y in range(2012, 2026)],
}


def festival_dates(which="all"):
    keys = ["lunar", "diwali", "eid"] + (["christmas"] if which == "all" else [])
    return np.sort(np.array([d for k in keys for d in FESTIVALS[k]], dtype="datetime64[D]"))
