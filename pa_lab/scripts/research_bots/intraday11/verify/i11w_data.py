"""Independent checker (i11w): data -> regular-hours minute grid. Written from DECLARATION.md only.
Minutes come from bot_a/common.load_minutes (logged unlock) and are cut at 31 Dec 2025 straight away."""
import datetime as dt, os, sys
from pathlib import Path
import numpy as np, pandas as pd
LAB = Path(__file__).resolve().parents[4]
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/i11w"); SCR.mkdir(exist_ok=True)
GRID = SCR / "rth.npz"
o_ = lambda y, m, d: dt.date(y, m, d).toordinal()
PER = {"U": (o_(2012,12,1), o_(2019,5,1)), "seen": (o_(2019,5,1), o_(2026,1,1)), "p1": (o_(2012,12,1), o_(2021,10,1)),
       "p2": (o_(2021,10,1), o_(2024,8,1)), "p3": (o_(2024,8,1), o_(2026,1,1)), "all": (o_(2012,12,1), o_(2026,1,1))}

def half_days():
    s = set()
    for y in range(2012, 2026):
        for m, d in ((7, 3), (12, 24)):
            if dt.date(y, m, d).weekday() < 5: s.add(o_(y, m, d))
        d = dt.date(y, 11, 1); th = [d + dt.timedelta(i) for i in range(30) if (d + dt.timedelta(i)).weekday() == 3][3]
        s.add(th.toordinal() + 1)
    return s
def holidays():
    from pandas.tseries.holiday import (AbstractHolidayCalendar, Holiday, nearest_workday, USMartinLutherKingJr, USPresidentsDay,
        GoodFriday, USMemorialDay, USLaborDay, USThanksgivingDay, sunday_to_monday)
    class N(AbstractHolidayCalendar):
        rules = [Holiday("ny", month=1, day=1, observance=sunday_to_monday), USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
                 Holiday("j", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
                 Holiday("i", month=7, day=4, observance=nearest_workday), USLaborDay, USThanksgivingDay,
                 Holiday("x", month=12, day=25, observance=nearest_workday)]
    h = {x.date().toordinal() for x in N().holidays("2012-01-01", "2026-01-01")}
    return h | {o_(2018,12,5), o_(2025,1,9)}

def build():
    sys.path[:0] = [str(LAB), str(LAB / "scripts"), str(LAB / "scripts/research_bots/bot_a")]
    import common
    m = common.load_minutes("USATECHIDXUSD")
    ts = pd.to_datetime(m["ts_event"], utc=True); m = m[ts < pd.Timestamp("2026-01-01 05:00", tz="UTC")]
    day, mod = common.local_minutes(m, "America/New_York")
    k = mod - 570; s = (k >= 0) & (k < 390)
    df = pd.DataFrame({"d": day[s], "k": k[s], **{c: m[n].to_numpy(float)[s] for c, n in zip("ohlc", ("open","high","low","close"))}})
    df = df.drop_duplicates(["d", "k"])
    hd, hol = half_days(), holidays()
    days, L = [], []
    for d, g in df.groupby("d"):
        if dt.date.fromordinal(int(d)).weekday() > 4 or d in hol: continue
        ks = set(g.k); n390 = len(ks)
        if d in hd:
            if 0 in ks and 209 in ks and sum(1 for x in ks if x < 210) >= 199: days.append(d); L.append(210)
        elif 0 in ks and 389 in ks and n390 >= 370: days.append(d); L.append(390)
    days = np.array(days); L = np.array(L)
    a = {c: np.full((len(days), 390), np.nan) for c in "ohlc"}
    df = df[df.d.isin(days)]; r = np.searchsorted(days, df.d); 
    for c in "ohlc": a[c][r, df.k] = df[c]
    for i, n in enumerate(L):
        for c in "ohlc": a[c][i, n:] = np.nan
    np.savez(GRID, days=days, L=L, **a)

def load():
    z = np.load(GRID); return {k: z[k] for k in z.files}
if __name__ == "__main__":
    build(); g = load()
    y = pd.Series([dt.date.fromordinal(int(d)).year for d in g["days"]])
    print(len(g["days"]), y.value_counts().sort_index().to_dict(), (g["L"]==210).sum(), dt.date.fromordinal(int(g["days"][0])), dt.date.fromordinal(int(g["days"][-1])))
    print("missing mins", np.isnan(g["c"])[g["L"]==390].sum(1).max()); gg=np.diff(g["days"]); 
    for i in np.flatnonzero(gg>5): print(dt.date.fromordinal(int(g["days"][i])), gg[i])
