"""Verifier checks for weekly_flush4 (look-ahead timing, trade match with the tester, relay concentration and
baselines). Needs r8v_flush4.py run first (state.pkl in the scratch folder).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round8/verify/r8v_flush4_checks.py
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8v_flush4 as v  # noqa: E402

LAB = v.LAB
OUT = LAB / "results" / "research_bots" / "round8" / "t1" / "weekly_flush4"


def main():
    S, T = pickle.load(open(v.SCR / "state.pkl", "rb"))
    P = {"NQ": v.add_gap(v.ny_path("NQ")), "ES": v.add_gap(v.ny_path("ES")), "ASX": v.add_gap(v.local_path("ASX")),
         "GOLD": v.add_gap(v.local_path("GOLD"))}
    tabs = {m: v.wtab(S[m]) for m in S}
    R = {}
    # ---- 1a breadth: who counts for whom, vs the naive (look-ahead) count
    for m in ("NQ", "ES", "ASX"):
        t = T[m]
        contrib = {k: 0 for k in S}
        naive2 = 0
        for _, r in t.iterrows():
            wk = S[m].week.iat[r.t]
            nb = 0
            for k, tb in tabs.items():
                if wk in tb.index and tb.at[wk, "flush"]:
                    nb += 1
                    if tb.at[wk, "t"] <= r.t_in_utc and k != m:
                        contrib[k] += 1
            naive2 += nb >= 2
        R[f"breadth_{m}"] = {"trades": len(t), "size2": int((t["size"] == 2).sum()), "others_counted": contrib,
                             "size2_if_naive_lookahead": int(naive2)}
    # gold counted for a US leg = gold's week closed before the US close: list those weeks
    gl = []
    for m in ("NQ", "ES"):
        for _, r in T[m].iterrows():
            wk = S[m].week.iat[r.t]
            tb = tabs["GOLD"]
            if wk in tb.index and tb.at[wk, "flush"] and tb.at[wk, "t"] <= r.t_in_utc:
                gl.append((m, str(r.d_in.date())))
    R["gold_counted_for_US"] = gl
    # ASX counted for a US leg: check every such ASX week closed before the US entry (by construction) and the
    # converse: no US week counted for the ASX leg unless it closed earlier
    # ---- thin-day selection: entry session vs the last weekday with ANY day-session data that week
    SA_all = v.asx_sessions(P["ASX"], strict=False)
    lastday = SA_all.groupby("week").date.max()
    ta = T["ASX"]
    not_last = [str(d.date()) for d in ta.d_in if lastday.get(d - pd.Timedelta(days=d.dayofweek)) != d]
    R["asx_entries_not_on_last_data_day_of_week"] = {"n": len(not_last), "dates": not_last}
    # relay: entry session vs the first ASX weekday with any data after the US date
    es = S["ES"]
    tr = T["relay"]
    d_all = pd.DatetimeIndex(SA_all.date)
    later = []
    for _, r in tr.iterrows():
        prev_us = es.date[es.date < r.d_in].iloc[-1]
        first_any = d_all[d_all > prev_us][0]
        if first_any != r.d_in:
            later.append((str(prev_us.date()), str(first_any.date()), str(r.d_in.date())))
    R["relay_entries_after_a_skipped_thin_day"] = later
    # US-side: kept-session drops for data (not holidays) that move a week's last session
    for m in ("NQ", "ES"):
        s = S[m]
        R[f"{m}_signal_weekdays"] = s.date[s.flush].dt.day_name().value_counts().to_dict()
    R["relay_us_signal_weekdays"] = es.date[es.flush].dt.day_name().value_counts().to_dict()
    R["relay_entry_weekdays"] = tr.d_in.dt.day_name().value_counts().to_dict()
    gapdays = (tr.t_in_utc - es.set_index("date").t_close.reindex(
        [es.date[es.date < d].iloc[-1] for d in tr.d_in]).to_numpy()) / 3.6e12
    R["relay_hours_after_us_close"] = {"min": round(float(gapdays.min()), 2), "max": round(float(gapdays.max()), 2)}
    # ---- trade match with the tester's pick_trades.csv (blocks in leg order NQ, ES, ASX, relay)
    pt = pd.read_csv(OUT / "pick_trades.csv", parse_dates=["d_in", "d_out"])
    blk = np.cumsum(np.r_[True, pt.req.to_numpy()[1:] <= pt.req.to_numpy()[:-1]]) - 1
    names = ["NQ", "ES", "ASX", "relay"]
    match = {}
    for b, nm in enumerate(names):
        a = pt[blk == b]
        mine = T[nm]
        k1 = set(zip(a.d_in.dt.date, a.d_out.dt.date, a["size"]))
        k2 = set(zip(mine.d_in.dt.date, mine.d_out.dt.date, mine["size"]))
        match[nm] = {"tester": len(a), "mine": len(mine), "same_in_out_size": len(k1 & k2),
                     "only_tester": sorted(str(x) for x in k1 - k2)[:6], "only_mine": sorted(str(x) for x in k2 - k1)[:6],
                     "tester_net_sum": round(float(a.net.sum()), 1),
                     "mine_net_sum": round(float(v.net(mine, v.mkt_of(nm)).sum()), 1)}
    R["match"] = match
    # ---- 3 relay concentration
    usd = v.net(tr, "ASX") * 25.0
    yrs = (v.END - pd.Timestamp("2012-12-01")).days / 365.25
    srt = usd.sort_values(ascending=False)
    top = tr.loc[srt.index[:5]]
    R["relay"] = {"trades": len(tr), "total_A$": round(float(usd.sum())), "per_year_A$": round(float(usd.sum() / yrs)),
                  "avg_A$": round(float(usd.mean())), "median_A$": round(float(usd.median())),
                  "top5": [{"in": str(r.d_in.date()), "out": str(r.d_out.date()), "A$": round(float(usd[i]))}
                           for i, r in top.iterrows()],
                  "top5_share_of_total": round(float(srt.iloc[:5].sum() / usd.sum()), 3),
                  "without_best_1pct_A$": round(float(srt.iloc[max(1, int(len(srt) * 0.01)):].sum())),
                  "without_best_5_A$": round(float(srt.iloc[5:].sum())),
                  "without_best_5_avg_A$": round(float(srt.iloc[5:].mean())),
                  "same_day_exits": int((tr.d_in == tr.d_out).sum()),
                  "per_year_A$_by_year": usd.groupby(tr.d_in.dt.year).sum().round(0).to_dict(),
                  "avg_entry_price": round(float(tr.px_in.mean()), 1),
                  "avg_net_pts": round(float(v.net(tr, "ASX").mean()), 2)}
    # relay's return split: Monday 10:09 -> Monday close, rest
    # ---- baselines: same entry/exit machinery on other Monday sets
    SA = S["ASX"]
    us_dates_all = es.date[es.wlast]                       # every US week's last session
    es_w = es[es.wlast].reset_index(drop=True)
    prev_c = es_w.close.shift(1)
    sets = {"pick: ES week flush (IBS<0.25)": es.date[es.flush],
            "every week (unconditional Monday)": us_dates_all,
            "any down S&P week (close < prior week close)": es_w.date[es_w.close < prev_c],
            "S&P up week": es_w.date[es_w.close >= prev_c],
            "ES weekly IBS >= 0.25 (non-flush weeks)": es.date[es.wlast & ~es.flush]}
    base = {}
    for nm, dts in sets.items():
        ent = v.relay_entries(SA, P["ASX"], dts)
        eb = np.full(len(SA), -1, np.int64)
        for i, j in ent.items():
            eb[i] = j
        t = v.run(SA, P["ASX"], sorted(ent), entry_bar=eb, include_t=True)
        n = v.net(t, "ASX")
        d = v.daily(SA, t, n)
        base[nm] = {"trades": len(t), "avg_net_pts": round(float(n.mean()), 2), "avg_A$": round(float(n.mean() * 25)),
                    "win": round(float((n > 0).mean()), 2), "sharpe": v.psh(d),
                    "per_year_A$": round(float(n.sum() * 25 / yrs))}
    R["relay_baselines"] = base
    # ASX catch-up check: did the ASX already move from Friday close to the Monday 10:09 entry?
    fc = []
    for _, r in tr.iterrows():
        prev = SA[SA.date < r.d_in]
        if len(prev):
            fc.append(r.px_in - prev.close.iloc[-1])
    R["relay_fri_close_to_mon_entry_pts"] = {"mean": round(float(np.mean(fc)), 2), "median": round(float(np.median(fc)), 2)}
    # US Friday move (ES week close day return) on relay weeks vs ASX entry
    # ---- book without relay and with ASX weekly leg dropped, for context
    # ---- hold the 3 markets (equal weight, close to close)
    hold = {}
    for m in ("NQ", "ES", "ASX"):
        s = S[m]
        hold[m] = pd.Series(s.close.pct_change().to_numpy() * 100, index=pd.DatetimeIndex(s.date)).fillna(0)
    R["hold_3"] = v.psh(pd.concat(hold.values(), axis=1, sort=True).fillna(0).mean(axis=1))
    print(json.dumps(R, indent=1, default=str))
    (v.SCR / "checks.json").write_text(json.dumps(R, indent=1, default=str))


if __name__ == "__main__":
    main()
