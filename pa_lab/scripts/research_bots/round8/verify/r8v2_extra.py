"""Verifier r8v2: dollar risk numbers and timing diagnostics for the re-implemented pick."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8v2_london_bo as V  # noqa: E402

with open(V.SCR / "prep.pkl", "rb") as f:
    A = pickle.load(f)
T = V.trades(A)
usd = (T.gross - V.RT) * V.USD
eq = usd.cumsum()
print("worst drop $", round(float((eq.cummax() - eq).max()), 0))
mon = usd.groupby(T.day.dt.to_period("M")).sum()
print("worst month $", round(float(mon.min()), 0), mon.idxmin())
neg = (usd < 0).astype(int).to_numpy()
run = best = 0
for v in neg:
    run = run + 1 if v else 0
    best = max(best, run)
print("longest losing streak", best)
lm = A["lm"]
em = pd.Series(lm[T.ei.to_numpy()])
print("entry London time: share at 04:05 bar", round(float((em == 245).mean()), 3),
      "| share 04:05-08:00", round(float(((em >= 245) & (em < 480)).mean()), 3),
      "| 08:00-13:30", round(float(((em >= 480) & (em < 810)).mean()), 3), "| after 13:30", round(float((em >= 810).mean()), 3))
gap_open = ((T.side == 1) & (A["o"][T.ei.to_numpy()] >= T.ep)) | ((T.side == -1) & (A["o"][T.ei.to_numpy()] <= T.ep))
print("entries filled at a bar open beyond the level:", int(gap_open.sum()))
xm = pd.Series(lm[T.xi.to_numpy()])
print("time-exit bar London time counts:", xm[T.stopx == 0].value_counts().head(4).to_dict())
# DST mismatch weeks: London-NY offset != 5h on the trade day
ts_off = []
for d in T.day.unique():
    t = pd.Timestamp(d) + pd.Timedelta(hours=12)
    ts_off.append((d, (t.tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
                       - t.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)) / pd.Timedelta("1h")))
off = pd.DataFrame(ts_off, columns=["day", "off"])
mis = set(off.day[off.off != -5])
k = T.day.isin(mis)
print("trades in London/NY 4h-offset weeks:", int(k.sum()), "usd", round(float(usd[k].sum()), 0),
      "range-end bar London times there:", pd.Series(lm[T.ei[k].to_numpy()]).min())
# check the range is computed from bars starting 01:05..04:04 London in mismatch weeks too
ld = A["ld"]
d0 = np.int64(np.datetime64(sorted(mis)[3], "D").astype(np.int64))
ii = np.flatnonzero((ld == d0) & (lm >= 65) & (lm < 245))
ts = pd.read_pickle(V.SCR / "gold_min.pkl").ts_event
print("mismatch-day example", sorted(mis)[3], "range bars UTC", ts.iloc[ii[0]], "->", ts.iloc[ii[-1]],
      "NY", ts.iloc[ii[0]].tz_convert("America/New_York"), "->", ts.iloc[ii[-1]].tz_convert("America/New_York"))
