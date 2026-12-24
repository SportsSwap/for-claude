"""Independent re-implementation (verifier, 2026-12-24) of round-8 T1 idea 3 weekly_flush4, pick Z=Z2|gold=out|relay=on.
Written from results/research_bots/round8/t1/weekly_flush4/DECLARATION.md (+ addenda) and t1/COMMON_RULES.md only;
no tester strategy code is imported. Data: NQ/ES minute path from the lab's round-7 minute cache (read inside
lab.guard.unlock("final_test"), already cut at 31 Dec 2025); gold / ASX minutes from r8_markets.load_minutes.
NYSE holiday / half-day dates come from the round-7 calendar helper (calendar facts only).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round8/verify/r8v_flush4.py
"""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round8",
          LAB / "scripts" / "research_bots" / "round7" / "t1"):
    sys.path.insert(0, str(p))

SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r8v")
END = pd.Timestamp("2025-12-31")
PER = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01"),
       ("all", "2012-12-01", "2026-01-01")]
COST = {"NQ": (1.12, 2.0), "ES": (0.75, 5.0), "ASX": (2.24, 25.0), "GOLD": (0.324, 10.0)}
GAP = 5 * 1440


# ---------------------------------------------------------------- data
def ny_path(mk):
    from lab.guard import unlock
    with unlock("final_test"):
        with open(f"/tmp/claude-0/s/721108676186/scratchpad/r7t1/mkt_{mk}.pkl", "rb") as fh:
            P, _ = pickle.load(fh)          # minute path only; sessions are rebuilt below
    loc = np.asarray(P["loc"], np.int64)
    assert pd.Timestamp(loc[-1] * 60, unit="s") < pd.Timestamp("2026-01-01")
    ts = pd.to_datetime(loc * 60, unit="s").tz_localize("America/New_York", ambiguous="NaT",
                                                           nonexistent="shift_forward")
    ts = ts.tz_convert("UTC").as_unit("ns").asi8
    return {"po": P["po"], "ph": P["ph"], "pl": P["pl"], "pc": P["pc"], "loc": loc, "ts": ts}


def local_path(mk):
    f = SCR / f"path_{mk}.pkl"
    if f.exists():
        return pickle.load(open(f, "rb"))
    import r8_markets as rm
    from lab.guard import unlock
    with unlock("final_test"):
        m = rm.load_minutes(mk)
    assert m.ts_event.max() < pd.Timestamp("2026-01-01", tz="UTC")
    tz = rm.MARKETS[mk]["tz"]
    ts = pd.DatetimeIndex(m.ts_event).as_unit("ns").asi8
    loc = pd.DatetimeIndex(m.ts_event).tz_convert(tz).tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
    P = {"po": m.open.to_numpy(float), "ph": m.high.to_numpy(float), "pl": m.low.to_numpy(float),
         "pc": m.close.to_numpy(float), "loc": loc, "ts": ts}
    SCR.mkdir(parents=True, exist_ok=True)
    pickle.dump(P, open(f, "wb"))
    return P


def add_gap(P):
    utc_min = np.asarray(P["ts"], np.int64) // 60_000_000_000
    P["gap"] = np.r_[False, np.diff(utc_min) > GAP]
    return P


def group_days(P, shift, a, b):
    x = P["loc"] + shift
    day = x // 1440
    mod = x - day * 1440
    idx = np.flatnonzero((mod >= a) & (mod < b))
    g = pd.DataFrame({"day": day[idx], "i": idx, "h": P["ph"][idx], "l": P["pl"][idx], "m": mod[idx]}).groupby("day")
    s = g.agg(n=("i", "size"), oi=("i", "min"), ci=("i", "max"), high=("h", "max"), low=("l", "min"),
              fm=("m", "min"), lm=("m", "max"))
    s["date"] = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
    return s.reset_index(drop=True), mod


def us_sessions(P):
    import r7t1_ideas as ri
    s, mod = group_days(P, 0, 570, 960)
    hol = pd.DatetimeIndex(ri.nyse_holidays(2012, 2026)).union(pd.DatetimeIndex(sorted(ri.UNPLANNED)))
    half = s.date.isin(pd.DatetimeIndex(ri.rule_half_days(2012, 2026)))
    keep = (s.date.dt.day_of_week < 5) & ~s.date.isin(hol) & (s.n >= 150) & (s.fm <= 575) & ((s.lm >= 950) | half)
    s = s[keep].copy()
    s["half"] = half[keep]
    # half-days: the 13:00 cash close (last bar starting before 13:00), range 09:30-12:59
    for k in np.flatnonzero(s.half.to_numpy()):
        r = s.index[k]
        oi = s.at[r, "oi"]; ci = s.at[r, "ci"]
        seg = np.arange(oi, ci + 1)
        seg = seg[(P["loc"][seg] - (P["loc"][seg] // 1440) * 1440) < 780]
        s.at[r, "ci"] = seg[-1]
        s.at[r, "high"] = P["ph"][seg].max(); s.at[r, "low"] = P["pl"][seg].min()
    return finish(s, P)


def asx_sessions(P, strict=True):
    s, _ = group_days(P, 0, 590, 990)
    wk = s.date.dt.day_of_week < 5
    keep = wk & (s.n >= 320) & (s.lm >= 984) if strict else wk
    return finish(s[keep].copy(), P)


def gold_sessions(P):
    s, _ = group_days(P, 360, 0, 1380)
    keep = (s.date.dt.day_of_week < 5) & (s.n >= 966)
    return finish(s[keep].copy(), P)


def finish(s, P):
    s = s[s.date <= END].reset_index(drop=True)
    s["open"] = P["po"][s.oi.to_numpy()]
    s["close"] = P["pc"][s.ci.to_numpy()]
    s["t_close"] = np.asarray(P["ts"])[s.ci.to_numpy()]
    s["week"] = s.date - pd.to_timedelta(s.date.dt.day_of_week, unit="D")
    c = s.close.to_numpy()
    s["sma5"] = pd.Series(c).rolling(5).mean().to_numpy()
    wk = s.week.to_numpy()
    s["wlast"] = np.r_[wk[1:] != wk[:-1], True]
    H = s.groupby("week").high.transform("max").to_numpy(); L = s.groupby("week").low.transform("min").to_numpy()
    s["wibs"] = np.where(H > L, (c - L) / np.where(H > L, H - L, 1), 0.5)
    s["flush"] = s.wlast & (s.wibs < 0.25)
    s.loc[s.index[-1], "flush"] = False         # last week of 2025 may be cut: no entry on the last session
    return s


# ---------------------------------------------------------------- trades
def exit_after(ok, t, cap, include_t=False):
    n = len(ok)
    lo = t if include_t else t + 1
    end = min(t + cap - (1 if include_t else 0), n - 1)
    for u in range(lo, end + 1):
        if ok[u]:
            return u
    return end


def sess_of_bar(S, j):
    return int(np.searchsorted(S.ci.to_numpy(), j, "left"))


def run(S, P, sig_idx, entry_bar=None, size=None, include_t=False, cap=10):
    """Buy at the close of session t (or at bar entry_bar[t]); sell at the close of the first session with
    close > SMA5 (t+1.. or t.. for the relay), at most `cap` closes; >5-day gap: out at the last close before it."""
    ok = (S.close > S.sma5).to_numpy()
    ci = S.ci.to_numpy()
    rows, last = [], -1
    for t in sig_idx:
        a = ci[t] if entry_bar is None else entry_bar[t]
        if a < 0 or a < last:
            continue
        u = exit_after(ok, t, cap, include_t)
        if u < t or (u == t and not include_t):
            continue
        x = ci[u]
        if x <= a:
            continue
        g = np.flatnonzero(P["gap"][a + 1:x + 1])
        how = "rule"
        if len(g):
            x = a + g[0]; how = "gap"
            u = sess_of_bar(S, x)
        rows.append({"t": t, "u": u, "a": a, "x": x, "px_in": P["pc"][a], "px_out": P["pc"][x],
                     "d_in": S.date.iat[t], "d_out": S.date.iat[min(u, len(S) - 1)], "size": 1.0 if size is None else size[t],
                     "how": how, "t_in_utc": np.asarray(P["ts"])[a]})
        last = x
    return pd.DataFrame(rows)


def net(t, mk, cost=None, pct=0.0):
    c = COST[mk][0] if cost is None else cost
    return (t.px_out - t.px_in) * t["size"] - t["size"] * (c + pct * t.px_in)


def daily(S, t, nt):
    d = pd.Series(0.0, index=pd.DatetimeIndex(S.date))
    if len(t):
        v = (nt / t.px_in * 100.0).groupby(pd.DatetimeIndex(t.d_out)).sum()
        d = d.add(v, fill_value=0.0)
    return d


def sharpe(x):
    x = np.asarray(x, float)
    sd = x.std(ddof=1) if len(x) > 1 else 0
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def psh(d):
    return {nm: round(sharpe(d[(d.index >= a) & (d.index < b)]), 3) for nm, a, b in PER}


def ptr(t):
    return {nm: int(((t.d_in >= a) & (t.d_in < b)).sum()) for nm, a, b in PER} if len(t) else {}


def book(groups):
    cols = [pd.concat(v, axis=1, sort=True).fillna(0).sum(axis=1) for v in groups.values()]
    return pd.concat(cols, axis=1, sort=True).fillna(0).mean(axis=1)


def breadth(entry_utc, week, tabs):
    """markets whose week (same Monday key) flushed and closed (UTC) at or before entry_utc."""
    B = 0
    for tb in tabs.values():
        if week in tb.index and tb.at[week, "flush"] and tb.at[week, "t"] <= entry_utc:
            B += 1
    return B


def wtab(S):
    return S.groupby("week").agg(flush=("flush", "max"), t=("t_close", "max"))


def relay_entries(SA, PA, dates_us, t_us=None):
    """For each US date: first ASX session dated after it, its 10:09 bar (last bar starting before 10:10, within
    15 min, inside that session); -> (asx session index, bar) pairs."""
    d = pd.DatetimeIndex(SA.date)
    out = {}
    for k, du in enumerate(pd.DatetimeIndex(dates_us)):
        i = int(np.searchsorted(d, du, "right"))
        if i >= len(SA):
            continue
        T = (d[i].value // 60_000_000_000) + 609
        j = int(np.searchsorted(PA["loc"], T + 1, "left") - 1)
        if j < SA.oi.iat[i] or j >= SA.ci.iat[i] or PA["loc"][j] < T - 14:
            continue
        if t_us is not None:
            assert PA["ts"][j] > t_us[k], "relay entry before the US close"
        out[i] = j
    return out


# ---------------------------------------------------------------- main
def main():
    SCR.mkdir(parents=True, exist_ok=True)
    P = {"NQ": add_gap(ny_path("NQ")), "ES": add_gap(ny_path("ES")), "ASX": add_gap(local_path("ASX")),
         "GOLD": add_gap(local_path("GOLD"))}
    S = {"NQ": us_sessions(P["NQ"]), "ES": us_sessions(P["ES"]), "ASX": asx_sessions(P["ASX"]),
         "GOLD": gold_sessions(P["GOLD"])}
    tabs = {m: wtab(S[m]) for m in S}
    res = {"sessions": {m: int(len(S[m])) for m in S}}
    T, D = {}, {}
    sizes = {}
    for m in ("NQ", "ES", "ASX"):
        s = S[m]
        sig = np.flatnonzero(s.flush.to_numpy())
        B = np.zeros(len(s), int)
        for t in sig:
            B[t] = breadth(s.t_close.iat[t], s.week.iat[t], tabs)
        sizes[m] = np.where(B >= 2, 2.0, 1.0)
        T[m] = run(s, P[m], sig, size=sizes[m])
        T[m]["B"] = B[T[m].t.to_numpy()]
    # relay: ES flush sessions -> next kept ASX session 10:09 bar, entry day's close counts as close no. 1 of 10
    es = S["ES"]
    fr = np.flatnonzero(es.flush.to_numpy())
    ent = relay_entries(S["ASX"], P["ASX"], es.date.iloc[fr], es.t_close.iloc[fr].to_numpy())
    eb = np.full(len(S["ASX"]), -1, np.int64)
    for i, j in ent.items():
        eb[i] = j
    T["relay"] = run(S["ASX"], P["ASX"], sorted(ent), entry_bar=eb, include_t=True)
    res["relay_signals"] = {"es_flush_weeks": int(len(fr)), "with_entry_bar": len(ent), "trades": int(len(T["relay"]))}
    grp = {"NQ": ["NQ"], "ES": ["ES"], "ASX": ["ASX", "relay"]}
    mkt = {"NQ": "NQ", "ES": "ES", "ASX": "ASX", "relay": "ASX"}
    for kind, kw in (("real", {}), ("0.02%", {"cost": 0.0, "pct": 2e-4}), ("0.005%", {"cost": 0.0, "pct": 5e-5})):
        G = {g: [daily(S[mkt[l]], T[l], net(T[l], mkt[l], **kw)) for l in ls] for g, ls in grp.items()}
        res[f"book_{kind}"] = psh(book(G))
    res["book_trades"] = {nm: sum(ptr(T[l]).get(nm, 0) for l in T) for nm, _, _ in PER}
    res["legs"] = {l: {"trades": ptr(T[l]), "sharpe": psh(daily(S[mkt[l]], T[l], net(T[l], mkt[l])))} for l in T}
    # dollars per contract (x size)
    yrs = (END - pd.Timestamp("2012-12-01")).days / 365.25
    for l in T:
        usd = net(T[l], mkt[l]) * COST[mkt[l]][1]
        res["legs"][l]["per_year"] = round(float(usd.sum() / yrs), 0)
        res["legs"][l]["avg_trade"] = round(float(usd.mean()), 1)
    for l in T:
        T[l].assign(net=net(T[l], mkt[l])).to_csv(SCR / f"trades_{l}.csv", index=False)
    pickle.dump((S, T), open(SCR / "state.pkl", "wb"))
    print(json.dumps(res, indent=1, default=str))
    (SCR / "main.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()


def mkt_of(leg):
    return "ASX" if leg == "relay" else leg
