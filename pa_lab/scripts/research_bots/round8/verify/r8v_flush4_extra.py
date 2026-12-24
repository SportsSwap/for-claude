"""Verifier extras for weekly_flush4: holiday-week relay timing, Pine-mismatch impact (Tuesday relays), thin-day
selection impact, same-bar re-entries. Needs r8v_flush4.py run first.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round8/verify/r8v_flush4_extra.py
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8v_flush4 as v  # noqa: E402


def book_sh(S, T, drop=None):
    drop = drop or {}
    grp = {"NQ": ["NQ"], "ES": ["ES"], "ASX": ["ASX", "relay"]}
    G = {}
    for g, ls in grp.items():
        G[g] = []
        for l in ls:
            t = T[l]
            if l in drop:
                t = t[~t.d_in.isin(pd.DatetimeIndex(drop[l]))]
            G[g].append(v.daily(S[v.mkt_of(l)], t, v.net(t, v.mkt_of(l))))
    return v.psh(v.book(G))


def main():
    S, T = pickle.load(open(v.SCR / "state.pkl", "rb"))
    es, tr = S["ES"], T["relay"]
    R = {}
    rows = []
    for _, r in tr.iterrows():
        k = es.date[es.date < r.d_in].index[-1]
        if r.d_in.day_name() != "Monday":
            rows.append({"us_last": str(es.date[k].date()), "us_dow": es.date[k].day_name(), "asx_entry": str(r.d_in.date()),
                         "asx_dow": r.d_in.day_name(), "hours_after_us_close": round((r.t_in_utc - es.t_close[k]) / 3.6e12, 2),
                         "A$": round(float(v.net(pd.DataFrame([r]), "ASX").iloc[0] * 25))})
    R["relay_not_monday"] = rows
    tue = [x["asx_entry"] for x in rows if x["asx_dow"] == "Tuesday"]
    R["tuesday_relays_A$"] = sum(x["A$"] for x in rows if x["asx_dow"] == "Tuesday")
    R["book_lab"] = book_sh(S, T)
    R["book_without_tuesday_relays (as the Pine would trade)"] = book_sh(S, T, {"relay": tue})
    thinA = ["2013-01-08", "2014-03-20", "2014-04-14", "2014-06-04", "2014-12-23", "2014-12-30", "2023-09-06"]
    R["book_without_thin_day_selected_trades"] = book_sh(S, T, {"ASX": thinA, "relay": ["2022-02-22"]})
    R["book_without_relay"] = book_sh(S, {k: (x if k != "relay" else x.iloc[0:0]) for k, x in T.items()})
    R["book_without_asx_weekly_leg"] = book_sh(S, {k: (x if k != "ASX" else x.iloc[0:0]) for k, x in T.items()})
    # same-bar re-entries (entry at the close where the previous trade of the leg exited)
    R["same_bar_reentries"] = {l: int((T[l].a.to_numpy()[1:] == T[l].x.to_numpy()[:-1]).sum()) for l in T}
    # gap exits
    R["gap_exits"] = {l: int((T[l].how == "gap").sum()) for l in T}
    # Thanksgiving / half-day weeks among US signals (Pine treats half-days as not full sessions)
    for m in ("NQ", "ES"):
        s = S[m]
        R[f"{m}_signals_on_half_days"] = [str(d.date()) for d in s.date[s.flush & s.half]]
    print(json.dumps(R, indent=1, default=str))
    (v.SCR / "extra.json").write_text(json.dumps(R, indent=1, default=str))


if __name__ == "__main__":
    main()
