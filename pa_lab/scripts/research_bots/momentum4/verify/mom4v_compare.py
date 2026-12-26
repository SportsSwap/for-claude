"""Part 1b/2: compare with the tester's own series, explain gaps, cut-off tests, splice and hole, data hours.
Written after the verifier's own numbers existed (mom4v_first.py)."""
import sys
from pathlib import Path
from mom4v_data import *
from mom4v_rules import *
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mom4_core as K
import mom4_four as F

m = minutes(); b = daily(m); c = close_series(b); vol = ewvol(c)
mine = {"M07": contracts(exposure(m07(c), vol)).loc[b.index], "M06": contracts(exposure(m06(c), vol)).loc[b.index]}
ndx = K.read_ndx_daily(); bars = K.load_bars(); mk = K.market("1D", bars, ndx)
td = pd.to_datetime([dt.date.fromordinal(int(x)) for x in mk["day"]])
P = {"M07": F.as_params("M07", 2.0), "M06": F.as_params("M06", 2.0)}
print("days: mine", len(b), "tester", len(td), "only mine", list(b.index.difference(td).date)[:8], "only tester", list(td.difference(b.index).date)[:8])
j = b.join(pd.DataFrame({"to": mk["o"], "tc": mk["c"]}, index=td), how="inner")
print("open differs", int((j.o != j.to).sum()), "close differs", int((j.c != j.tc).sum()), "max close gap pts", (j.c - j.tc).abs().max())
print(j[(j.o != j.to) | (j.c != j.tc)][["o", "to", "c", "tc", "t0", "t1"]].head(12).to_string())
print("tester gap bars", [str(td[i].date()) for i in np.flatnonzero(mk["gapn"])])
for r in P:
    e = F.exposure(r, mk["W"], P[r])[mk["n_warm"]:]
    res = K.run(mk, e)
    ts = pd.DataFrame({"q": res["q"], "held": res["r"]["held"], "pts": res["pts"], "pct": res["pct"]}, index=td)
    print("\n", r, "tester re-run", {k: round(v, 3) for k, v in K.period_sharpes(mk["days"], res["pct"]).items()},
          "changes", int(res["r"]["changed"].sum()), "days changed", int((res["r"]["changed"] > 0).sum()))
    s = simulate(b, mine[r]); print(" mine", summary(s))
    a = s.join(ts, rsuffix="_t", how="inner")
    df = a[a.held != a.held_t]
    print(" days held differs", len(df), "by year", df.groupby(df.index.year).size().to_dict(), "$ mine - tester on those days", round((df.usd - 2 * df.pts_t).sum()))
    # tester's positions in my simulator, my positions on tester's splice constant
    q = pd.Series(res["q"], td).reindex(b.index).ffill()
    print(" tester contracts in my simulator", {k: v for k, v in summary(simulate(b, q)).items() if k in ("p1", "p2", "p3", "all", "usd_yr", "dd_usd", "chg")})
    k = mk["c"][0] / float(ndx.loc[ndx.date == td[0], "close"].iloc[0])
    c2 = pd.concat([yahoo_before(b.index[0]) * k, b["c"]])
    w2 = contracts(exposure((m07 if r == "M07" else m06)(c2), ewvol(c2))).loc[b.index]
    print(" mine with the tester's splice constant: days differing from tester", int((simulate(b, w2).held.reindex(td) != ts.held).sum()),
          {k: v for k, v in summary(simulate(b, w2)).items() if k in ("p1", "p2", "p3", "all", "usd_yr", "dd_usd", "chg")})
    # cut-off test: mine and the tester's code
    bad = badt = n = 0
    for cut in ["2013-02-20", "2013-07-01", "2015-08-24", "2018-12-24", "2020-03-16", "2021-09-30", "2022-06-15", "2024-08-05", "2025-04-08"]:
        cu = pd.Timestamp(cut)
        cc = c2[c2.index <= cu]; ww = contracts(exposure((m07 if r == "M07" else m06)(cc), ewvol(cc)))
        bad += int((ww.loc[b.index[0]:] != w2[w2.index <= cu]).sum())
        full = exposure((m07 if r == "M07" else m06)(c2), ewvol(c2)); part = exposure((m07 if r == "M07" else m06)(cc), ewvol(cc))
        bad += int(((full[full.index <= cu] - part).abs() > 1e-12).sum())
        nn = int((td <= cu).sum()); B2 = {"1D": bars["1D"].iloc[:nn].copy()}
        mk2 = K.market("1D", B2, ndx[ndx.date <= cu]); e2 = F.exposure(r, mk2["W"], P[r])[mk2["n_warm"]:]
        badt += int((np.abs(e2 - e[:nn]) > 1e-12).sum()); n += nn
    print(" cut-off test, 9 dates,", n, "day-values: changed in mine", bad, ", in the tester's code", badt)
    # peeking control: the test must be able to fail
    peek = (c2.rolling(63, center=True).mean()); pc = c2[c2.index <= pd.Timestamp("2020-03-16")].rolling(63, center=True).mean()
    if r == "M07": print(" control (centred average) changed values:", int((peek.reindex(pc.index).fillna(-1) != pc.fillna(-1)).sum()))
    # the 2013 hole: indicators on Yahoo closes inside the hole instead of one 3-month jump
    y = yahoo_before("2013-06-01"); hole = y[(y.index > "2013-02-22") & (y.index < "2013-05-22")]
    pre = c2[c2.index <= "2013-02-22"]; post = c2[c2.index >= "2013-05-22"]
    c3 = pd.concat([pre, hole * (pre.iloc[-1] / y.loc["2013-02-22"]), post])
    w3 = contracts(exposure((m07 if r == "M07" else m06)(c3), ewvol(c3))).loc[b.index]
    print(" hole filled with Yahoo closes for the indicators only: days changed", int((w3 != w2).sum()), {k: v for k, v in summary(simulate(b, w3)).items() if k in ("p1", "all", "usd_yr", "dd_usd", "chg")})
    w4 = contracts(exposure((m07 if r == "M07" else m06)(close_series(b, warm=600)), ewvol(close_series(b, warm=600)))).loc[b.index]
    print(" only 600 warm-up days:", {k: v for k, v in summary(simulate(b, w4)).items() if k in ("p1", "p2", "p3", "all", "usd_yr", "chg")})
v2 = ewvol(c2); i = c2.index.get_loc(b.index[0])
print("\ntester splice: returns", c2.pct_change().iloc[i-2:i+4].round(4).to_dict())
print("vol around the hole", v2.loc["2013-02-20":"2013-06-10"].round(3).to_dict())
print("jump over hole", b.c.loc["2013-05-22"] / b.c.loc["2013-02-22"] - 1)
g = b.assign(y=b.index.year, start=b.t0.dt.strftime("%H:%M"), end=b.t1.dt.strftime("%H:%M")).groupby("y")
print(g.agg(days=("n", "size"), med_min=("n", "median"), start=("start", lambda x: x.mode()[0]), end=("end", lambda x: x.mode()[0]),
            sh18=("start", lambda x: round((x <= "18:05").mul(x >= "18:00").mean(), 2)), early_end=("end", lambda x: round((x < "16:00").mean(), 3))).to_string())
print("minutes stamped 17:00-17:59", int((m.ny.dt.hour == 17).sum()))
