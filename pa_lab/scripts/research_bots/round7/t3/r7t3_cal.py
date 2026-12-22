"""R7-T3 calendars: NYSE trading days and holidays (round-3 d2lib), half days, FOMC statement days and press
conferences, CPI / NFP release days (data/news, official BLS and Federal Reserve calendars), settlement lag."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
D2 = LAB / "scripts" / "research_bots" / "round3" / "d2_flows"
for p in (LAB, LAB / "scripts", D2):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import d2lib  # noqa: E402

NEWS = LAB / "data" / "news"
LAB_END = np.datetime64("2025-12-31")
HOL = d2lib._HOL


def nyse_days(start, end):
    return d2lib.nyse_days(start, end)


def half_days(y0=2012, y1=2027):
    """13:00 closes: the Friday after Thanksgiving, 24 Dec and 3 Jul when they fall Monday-Thursday."""
    out = []
    for y in range(y0, y1 + 1):
        out.append(d2lib._nth_weekday(y, 11, 3, 4) + dt.timedelta(days=1))
        for d in (dt.date(y, 12, 24), dt.date(y, 7, 3)):
            if d.weekday() <= 3:
                out.append(d)
    return np.array(sorted(np.datetime64(d) for d in out), dtype="datetime64[D]")


def fomc_days(end=LAB_END):
    """Scheduled FOMC statement days (14:00 ET) from 2013, to `end` (lab: 31 Dec 2025)."""
    a = pd.read_csv(NEWS / "fomc_history.csv")
    b = pd.read_csv(NEWS / "news_calendar.csv")
    b = b[b.event == "FOMC"]
    d = np.unique(np.concatenate([a.date.to_numpy(), b.date.to_numpy()]).astype("datetime64[D]"))
    return d[(d >= np.datetime64("2013-01-01")) & (d <= np.datetime64(end))]


def press_conference(days):
    """Press conference after the statement: Mar/Jun/Sep/Dec meetings to 2018, every meeting from 2019."""
    days = np.asarray(days, "datetime64[D]")
    y = days.astype("datetime64[Y]").astype(int) + 1970
    m = days.astype("datetime64[M]").astype(int) % 12 + 1
    return (y >= 2019) | np.isin(m, [3, 6, 9, 12])


def release_days(event, end=LAB_END):
    """CPI or NFP release days (08:30 ET) from 2012-12, to `end`."""
    b = pd.read_csv(NEWS / "news_calendar.csv")
    d = np.unique(b[b.event == event].date.to_numpy().astype("datetime64[D]"))
    return d[(d >= np.datetime64("2012-12-01")) & (d <= np.datetime64(end))]


def settlement_lag(day):
    """US equity settlement: T+5 before 7 Jun 1995, T+3 to 4 Sep 2017, T+2 to 27 May 2024, T+1 after."""
    day = np.datetime64(day, "D")
    if day < np.datetime64("1995-06-07"):
        return 5
    if day < np.datetime64("2017-09-05"):
        return 3
    if day < np.datetime64("2024-05-28"):
        return 2
    return 1


def is_month_end(days):
    """True where the next NYSE trading day is in a later month."""
    days = np.asarray(days, "datetime64[D]")
    nxt = np.busday_offset(days, 1, roll="forward", holidays=HOL)
    return nxt.astype("datetime64[M]") != days.astype("datetime64[M]")


def pre_holiday(days):
    """True where the next NYSE trading day is more than 3 calendar days later, or a weekday is skipped."""
    days = np.asarray(days, "datetime64[D]")
    nxt = np.busday_offset(days, 1, roll="forward", holidays=HOL)
    nxt_wd = np.busday_offset(days, 1, roll="forward")
    return nxt != nxt_wd
