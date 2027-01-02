"""The stand-in's day labels (PROXY.md, tester gvB), rebuilt here from the formula and checked against proxy_daily.csv."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvA_core as G  # noqa: E402

CUTS = {"sign": (0.910, 0.910), "half": (0.456, 0.456), "quarter": (0.700, 0.276)}      # gas at or above, brake below


def score(days):
    d, v = G.series(G.LAB / "data" / "yahoo" / "^VIX.csv", "close")
    e, s = G.series(G.LAB / "data" / "yahoo" / "^GSPC.csv", "close")
    r = s / pd.Series(s).rolling(20).mean().to_numpy()
    q = np.full(len(r), np.nan); q[19:] = G.rank252(r[19:])
    return (G.before(days, d, G.rank252(v)) + 1 - G.before(days, e, q)) / 2


def regimes(days):
    x = pd.read_csv(G.OUT / "proxy_daily.csv", parse_dates=["date"])
    o = np.array([t.toordinal() for t in x["date"].dt.date]); i = np.searchsorted(o, days)
    assert (o[i] == days).all()
    return {(g, k): (x[f"standin_{g}"].to_numpy()[i] == (1 if k == "gas" else -1)) for g in G.REG for k in ("brake", "gas")}


if __name__ == "__main__":
    import json

    import gvA_run as U
    step = sys.argv[1]
    for mk in ("NQ", "ES"):
        D = G.Day5(G.load(mk), mk)
        s = score(D.days); R = regimes(D.days)
        x = pd.read_csv(G.OUT / "proxy_daily.csv", parse_dates=["date"]).set_index("date")["standin_score"]
        c = x[[pd.Timestamp.fromordinal(int(t)) for t in D.days]].to_numpy()
        bad = {f"{g} {k}": int(((s >= CUTS[g][0]) if k == "gas" else (s < CUTS[g][1])).__ne__(R[g, k]).sum()) for g in G.REG for k in ("brake", "gas")}
        print(mk, "days", len(s), "largest score gap to gvB's file", np.nanmax(np.abs(s - c)), "label differences", bad)
        if step == "run":
            p = {r: json.load(open(G.SCR / "real_NQ.json"))[r]["pick"]["version"] for r in "AB"}
            U.real(mk, picks=p, R=regimes, tag="_proxy")
