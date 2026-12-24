"""Idea 15 - ASX calendar sweep (results/research_bots/round8/t3/i15_asx_calendar/DECLARATION.md).
15a index event day short into the close (2 versions); 15b end of financial year long (4 versions)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import r8t3_data as D
import r8t3_stats as S


def asx_calendar(start="1992-01-01"):
    ax = D.load_yahoo("^AXJO")
    ax = ax[ax.date >= start].reset_index(drop=True)
    return ax


def event_days(cal: pd.DataFrame):
    """S&P/ASX quarterly rebalance days (3rd Friday of Mar/Jun/Sep/Dec, else the ASX day before) and MSCI days (last
    ASX day of Feb/May/Aug/Nov). Returns (dates array, kind array 'SP'/'MSCI')."""
    days = cal.date.to_numpy().astype("datetime64[D]")
    out, kind = [], []
    for y in range(days[0].astype("datetime64[Y]").astype(int) + 1970, 2026):
        for mo in (3, 6, 9, 12):
            first = np.datetime64(f"{y}-{mo:02d}-01")
            wd = (first.astype(np.int64) + 3) % 7                 # Monday 0
            fri3 = first + np.timedelta64((4 - wd) % 7 + 14, "D")
            k = np.searchsorted(days, fri3, side="right") - 1
            if k >= 0 and (fri3 - days[k]).astype(int) <= 3:
                out.append(days[k]); kind.append("SP")
        for mo in (2, 5, 8, 11):
            nxt = np.datetime64(f"{y}-{mo + 1:02d}-01")
            k = np.searchsorted(days, nxt) - 1
            if k >= 0 and days[k].astype("datetime64[M]") == np.datetime64(f"{y}-{mo:02d}"):
                out.append(days[k]); kind.append("MSCI")
    o = np.array(out, "datetime64[D]"); kd = np.array(kind)
    s = np.argsort(o, kind="stable")
    return o[s], kd[s]


def event_versions():
    return [dict(family="EV", E=0, pickable=True, name="15a short event day 15:10 -> 16:12"),
            dict(family="EV", E=1, pickable=True, name="15a short event day 15:40 -> 16:12")]


def event_trades(g, rows_idx, E):
    e = ["15:10", "15:40"][E]
    a, b = g.P(e), g.P("16:12")
    ok = (g.full("15:10", "16:12") >= 0.8) & np.isfinite(a) & np.isfinite(b)
    d = np.asarray([r for r in rows_idx if ok[r]], np.int64)
    return S.make_trades(d, d, -np.ones(len(d)), a[d], b[d], hold=np.full(len(d), D.hm("16:12") - D.hm(e)))


def eofy_versions():
    V = []
    for i, (en, ex) in enumerate([(3, 5), (3, 10), (1, 5), (1, 10)]):
        V.append(dict(family="EOFY", En=en, Ex=ex, pickable=True,
                      name=f"15b buy close of {'3rd-last' if en == 3 else 'last'} June day, sell close of July day {ex}"))
    return V


def eofy_dates(cal, en, ex):
    """[(year, entry date, exit date)] from the trading calendar."""
    days = pd.to_datetime(cal.date)
    out = []
    for y in sorted(days.dt.year.unique()):
        jun = days[(days.dt.year == y) & (days.dt.month == 6)]
        jul = days[(days.dt.year == y) & (days.dt.month == 7)]
        if len(jun) >= en and len(jul) >= ex:
            out.append((y, jun.iloc[-en], jul.iloc[ex - 1]))
    return out


def eofy_trades(g, cal, en, ex):
    idx = {d: i for i, d in enumerate(g.dates)}
    rows, skipped = [], []
    for y, a, b in eofy_dates(cal, en, ex):
        ia, ib = idx.get(np.datetime64(a.date(), "D")), idx.get(np.datetime64(b.date(), "D"))
        if ia is None or ib is None or not np.isfinite(g.dC[ia]) or not np.isfinite(g.dC[ib]):
            if 2013 <= y <= 2025:
                skipped.append(y)
            continue
        if g.hole_before[ia + 1:ib + 1].any():
            skipped.append(y); continue
        rows.append((ia, ib))
    if not rows:
        return S.make_trades([], [], [], [], []), skipped
    ia, ib = np.array(rows).T
    t = S.make_trades(ia, ib, np.ones(len(ia)), g.dC[ia], g.dC[ib],
                      hold=(g.dates[ib] - g.dates[ia]).astype(int) * 1440.0)
    return t, skipped


def eofy_gate(cal, en, ex, y0=1993, y1=2012):
    c = cal.set_index(pd.to_datetime(cal.date)).close
    r = []
    for y, a, b in eofy_dates(cal, en, ex):
        if y0 <= y <= y1:
            pa, pb = c.loc[a], c.loc[b]
            r.append({"year": y, "gross_pct": (pb / pa - 1) * 100, "net_pct": (pb / pa - 1 - S.AP_RT / pa) * 100})
    return pd.DataFrame(r)


def rw_runs(g, es):
    cal = pd.DataFrame({"date": pd.to_datetime(g.dates), "close": g.dC})
    ev, kd = event_days(cal)
    idx = {d: i for i, d in enumerate(g.dates)}
    rws = [idx[d] for d in ev if d in idx]
    out = [(v["name"], event_trades(g, rws, v["E"])) for v in event_versions()]
    for v in eofy_versions():
        out.append((v["name"], eofy_trades(g, cal, v["En"], v["Ex"])[0]))
    return out
