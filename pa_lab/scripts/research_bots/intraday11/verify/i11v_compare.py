"""Step 1b: my trades against the tester's saved trade lists, one by one. Step 2: no look-ahead."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import datetime as dt
import i11v_core as V
g = V.load_grid()
T = Path("/tmp/claude-0/s/721108676186/scratchpad/i11a")
for nm, f, k in (("M01", V.m01, "M01_as_sent"), ("I17", V.i17, "I17_pick")):
    for mode in ("strict", "tv"):
        a, _ = f(g, mode); b = pd.read_csv(T / f"trades_{k}_{mode}.csv")
        if b["day"].dtype == object: b["day"] = [dt.date.fromisoformat(x[:10]).toordinal() for x in b["day"]]
        m = a.merge(b, on="day", how="outer", suffixes=("", "_t"), indicator=True)
        x = m[m._merge == "both"]
        d_en, d_ex = (x.entry - x.entry_t).abs() > 1e-6, (x.exit - x.exit_t).abs() > 1e-6
        print(nm, mode, m._merge.value_counts().to_dict(), "side differs", int((x.side != x.side_t).sum()),
              "entry differs", int(d_en.sum()), "exit differs", int(d_ex.sum()))
        q = x[d_en | d_ex].head(8)
        for r in q.itertuples():
            print("   ", dt.date.fromordinal(r.day), r.side, r.entry, r.entry_t, r.exit, r.exit_t, r.why)

print("\nLook-ahead 1: cut the data after a date; earlier trades must be identical")
full = {(n, md): f(g, md)[0] for n, f in (("M01", V.m01), ("I17", V.i17)) for md in ("strict", "tv")}
for cut in ("2014-06-30", "2017-03-15", "2019-04-30", "2021-09-30", "2024-07-31"):
    c = dt.date.fromisoformat(cut).toordinal()
    import r5m_data
    if "raw" not in globals(): raw = r5m_data.load_minutes("USATECHIDXUSD"); y = set(g["days"]) | set(g["dropped"])
    h = V.make_grid(raw[raw.ts_event < pd.Timestamp(cut, tz="America/New_York") + pd.Timedelta(days=1)], y)
    res = []
    for n, f in (("M01", V.m01), ("I17", V.i17)):
        for md in ("strict", "tv"):
            a = f(h, md)[0]; b = full[n, md]; b = b[b.day <= c]
            res.append(len(a) == len(b) and (a.drop(columns="i").values == b.drop(columns="i").values).all())
    print(cut, "same" if all(res) else "DIFFERENT", res, len(h["days"]))

print("\nLook-ahead 2: scramble every price from the entry minute on (keep the entry open); entry, side, risk must not move")
rng = np.random.default_rng(1)
for n, f in (("M01", V.m01), ("I17", V.i17)):
    a = full[n, "strict"]; h = {k: v.copy() for k, v in g.items()}
    for r in a.itertuples():
        s = np.s_[r.i, r.ecol:]
        z = g["o"][r.i, r.ecol] * np.exp(np.cumsum(rng.normal(0, .003, V.NC - r.ecol)))
        for k in "ohlc": h[k][s] = np.where(np.isfinite(g[k][s]), z, np.nan)
        h["o"][r.i, r.ecol] = r.entry
    b = f(h, "strict", rows=a.i.tolist())[0]
    print(n, "same entries", (a[["day", "side", "entry", "ecol", "risk"]].values == b[["day", "side", "entry", "ecol", "risk"]].values).all(),
          "| entry is the first minute after the signal bar:", int((g["o"][a.i, a.ecol] == a.entry).sum()), "of", len(a),
          "| entry minutes not on a 5-minute mark (gap in data):", int(((a.ecol - 90) % 5 != 0).sum()))
