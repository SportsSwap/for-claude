"""Auditor: explains the gap between the independent Supertrend and the lab's published numbers by adding the lab's
conventions one at a time (results in results/research_bots/audit/AUDIT.md).
Run: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/audit/explain_nq_gap.py"""
import sys, datetime as dt
sys.path.insert(0, "/home/user/for-claude/pa_lab/scripts/research_bots/audit")
import pandas as pd, numpy as np
import supertrend_independent as st

m = st.load_minutes("USATECHIDXUSD")
ts = pd.to_datetime(m.ts_event, utc=True).dt.tz_convert("America/New_York")
k = (ts.dt.hour*60+ts.dt.minute).to_numpy()-570; keep=(k>=0)&(k<390)
dd = pd.DataFrame({"day":[d.toordinal() for d in ts[keep].dt.date], "k":k[keep]})
cnt = dd.groupby("day").k.agg(["size","min"])
good = set(cnt.index[(cnt["size"]>=300)&(cnt["min"]<=5)])
gap = dd[(dd.day>=dt.date(2013,2,25).toordinal())&(dd.day<dt.date(2013,5,23).toordinal())].day.nunique()
print("cache days with RTH minutes 2013-02-25..05-22:", gap, "| days total", len(cnt), "short/odd days", len(cnt)-len(good))
b0 = st.session_bars(m, "America/New_York", "09:30", "16:00", 15); b0 = b0[b0.day <= dt.date(2026,11,6).toordinal()]
mt = m.copy()
for c in ("open","high","low","close"): mt[c] = (mt[c]/0.25).round()*0.25
bt = st.session_bars(mt, "America/New_York", "09:30", "16:00", 15); bt = bt[bt.day <= dt.date(2026,11,6).toordinal()]
START = dt.date(2013,5,23).toordinal()
def run(b, label, filtered_exit=False):
    b = st.add_indicators(b.reset_index(drop=True))
    if filtered_exit:
        f = b.flip.to_numpy().copy(); c = b.close.to_numpy(); e = b.ema.to_numpy()
        ok = ((f==1)&(c>e))|((f==-1)&(c<e)); b["flip"] = np.where(ok, f, 0)
    t = st.simulate(b, 825)
    r = st.report(b, t, 0.005, 0.02, 1.12, 2.0, None); p = r["periods"]
    print(f"{label:58}", " ".join(f"{k}:{v['base']['sharpe_pct']:.2f}" for k, v in p.items()),
          f"| tr/y {r['all']['base']['trades_per_year']:.1f} win {100*r['all']['base']['win']:.1f}")
run(b0, "A. audit rule as written (all days, from 2012-12)")
run(b0[b0.day>=START], "B. A + data from 2013-05-23 (lab start)")
run(b0[b0.day.isin(good)], "C. A + drop short days (<300 min / late open), lab filter")
run(b0, "D. A + exit only on the EMA-filtered opposite signal", True)
run(bt[bt.day.isin(good)&(bt.day>=START)], "E. B+C+D + prices rounded to 0.25 (lab conventions)", True)
