"""MIX (report only): 1 MNQ each of M01 + I24 + I01 + I22 + I21 + I10, as sent and with the lab's picks.
M01 and I01 come from tester i11a's saved trade files, I24 / I22 / I21 are re-run with tester i11b's own (read-only) code,
I10 from i11c. Every leg is checked against its owner's published numbers before it is used.
Run from pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/intraday11/i11c_mix.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11c_core as C  # noqa: E402
import i11c_run as RUN  # noqa: E402
import i11b_core as BK  # noqa: E402
import i11b_rules as BR  # noqa: E402
import lab_checks as lc  # noqa: E402

R7 = C.R7
A = Path("/tmp/claude-0/s/721108676186/scratchpad/i11a")
LEGS = ("M01", "I24", "I01", "I22", "I21", "I10")
PER = ("U", "p1", "p2", "p3", "seen", "all")


def legs():
    """{who: {way: {rule: trades}}}, {who: {rule: version name}}, check table."""
    D = BK.Data(*BK.load()); G = C.load()
    out = {w: {f: {} for f in ("strict", "tv")} for w in ("as_sent", "pick")}
    names = {w: {} for w in out}
    chk = []
    for r in ("M01", "I01"):
        for w in out:
            for f in ("strict", "tv"):
                t = pd.read_csv(A / f"trades_{r}_{w}_{f}.csv"); out[w][f][r] = t
            v = pd.read_csv(C.OUT / r / "versions.csv"); j = json.loads((C.OUT / r / "report.json").read_text())
            names[w][r] = j[w]
            q = v[(v.fills == "strict") & (v.version == j[w])].iloc[0]
            t = out[w]["strict"][r]
            chk.append([r, w, j[w], len(t), int(q.U_trades + q.seen_trades), round(C.usd(t)[(t.day < C.d(2019, 5, 1)).to_numpy()].mean(), 2), q.U_usd_trade])
    for r in ("I24", "I22", "I21"):
        v = pd.read_csv(C.OUT / r / "versions.csv"); j = json.loads((C.OUT / r / "report.json").read_text())
        pk = j["pick"]["version"] if isinstance(j["pick"], dict) else j["pick"]
        vs = {BR.vname(r, x): x for _, x in BR.versions(r)}
        for w, x in (("as_sent", BR.AS_SENT[r]), ("pick", vs[pk])):
            for f, way in (("strict", 0), ("tv", 1)):
                out[w][f][r] = BR.run(D, r, x, way=way)
            names[w][r] = BR.vname(r, x)
            q = v[v.version == names[w][r]].iloc[0]; t = out[w]["strict"][r]
            chk.append([r, w, names[w][r], len(t), int(q.trades), round(C.usd(t)[(t.day < C.d(2019, 5, 1)).to_numpy()].mean(), 2), q.U_usd_trade])
    V = {ix: (nm, fn) for ix, nm, fn in RUN.versions(G)["I10"]}
    for w, ix in (("as_sent", (0, 1)), ("pick", (1, 0))):
        names[w]["I10"] = V[ix][0]
        for f in ("strict", "tv"):
            out[w][f]["I10"] = V[ix][1](G, f == "tv")
        t = out[w]["strict"]["I10"]; q = pd.read_csv(C.OUT / "I10" / "versions.csv"); q = q[(q.version == V[ix][0]) & (q.fills == "strict")].iloc[0]
        chk.append(["I10", w, V[ix][0], len(t), int(q.all_trades), round(C.usd(t)[(t.day < C.d(2019, 5, 1)).to_numpy()].mean(), 2), q.U_usd_trade])
    chk = pd.DataFrame(chk, columns=["rule", "who", "version", "trades", "owner_trades", "U_usd_trade", "owner_U_usd_trade"])
    days = np.unique(np.concatenate([G["days"], D.days]))
    return out, names, chk, days


def stats(pct, us, days):
    o = {}
    for p, a, b in C.BOUNDS:
        m = (days >= a) & (days < b)
        o[p] = {"sharpe": round(lc.sharpe(pct[m]), 2), "usd_year": round(float(us[m].sum()) / C.years(a, b, days)),
                "worst_drop": round(C.drop(us[m]))}
    y = np.array([dt.date.fromordinal(int(x)).year for x in days]); mo = y * 100 + np.array([dt.date.fromordinal(int(x)).month for x in days])
    o["per_year"] = {int(k): round(float(us[y == k].sum())) for k in np.unique(y)}
    o["worst_month"] = round(float(pd.Series(us).groupby(mo).sum().min())); o["worst_day"] = round(float(us.min()))
    return o


def peak(ts):
    """Most contracts open at once, the share of days with 2 or more, and with a buy and a sell open together."""
    t = pd.concat([x.assign(off=35 if r in ("M01", "I01") else 0) for r, x in ts.items()])   # i11a counts from 08:55
    best, both = [], []
    for _, g in t.groupby("day"):
        e = np.zeros(1400); n = np.zeros(1400)
        for a, b, sd in zip(g["ebar"] - g["off"], g["xbar"] - g["off"], g["side"]):
            e[int(a):int(b) + 1] += 1; n[int(a):int(b) + 1] += sd
        best.append(e.max()); both.append((np.abs(n) < e).any())
    best = np.array(best)
    return int(best.max()), round(float((best >= 2).mean()), 2), round(float(np.mean(both)), 2)


def main():
    out, names, chk, days = legs()
    print(chk.to_string())
    ok = (chk.trades == chk.owner_trades).all() and (chk.U_usd_trade - chk.owner_U_usd_trade).abs().max() < 0.02
    res = {"legs_match_owners": bool(ok), "check": chk.to_dict("records"), "names": names}
    z = np.load(C.SCR / "bench.npz"); hold = np.zeros(len(days)); hp = hold.copy(); ix = np.searchsorted(days, z["days"])
    hold[ix] = z["hold"]; hp[ix] = z["hold_pct"]
    res["hold"] = stats(hp, hold, days)
    save = {"day": [dt.date.fromordinal(int(x)).isoformat() for x in days], "hold_1_MNQ": hold.round(2)}
    for w in out:
        for f in out[w]:
            P = {r: C.daily(out[w][f][r], days) for r in LEGS}
            U = {}
            for r in LEGS:
                t = out[w][f][r]; u = np.zeros(len(days)); np.add.at(u, np.searchsorted(days, t["day"]), C.usd(t)); U[r] = u
            pct, us = sum(P.values()), sum(U.values())
            q = {"mix": stats(pct, us, days), "legs": {r: stats(P[r], U[r], days) for r in LEGS}}
            for cost in ("x2", "bad", "hi", "sender"):
                pc = sum(C.daily(out[w][f][r], days, cost) for r in LEGS)
                q[f"mix_sharpe_{cost}"] = {p: round(lc.sharpe(pc[(days >= a) & (days < b)]), 2) for p, a, b in C.BOUNDS}
            if f == "strict":
                cr = pd.DataFrame(P)[list(LEGS)]; cr["hold MNQ"] = hp; cr["mix"] = pct
                q["corr"] = cr.corr().round(2).to_dict()
                q["corr_U"] = cr[days < C.d(2019, 5, 1)].corr().round(2).to_dict()
                q["peak_contracts"], q["share_trading_days_2_or_more"], q["share_trading_days_buy_and_sell_open"] = peak(out[w][f])
                q["trades_year"] = round(sum(len(x) for x in out[w][f].values()) / C.years(*C.BOUNDS[-1][1:], days))
                q["usd_trade"] = round(us.sum() / sum(len(x) for x in out[w][f].values()), 2)
                q["mix_without"] = {r: {p: round(lc.sharpe((pct - P[r])[(days >= a) & (days < b)]), 2) for p, a, b in C.BOUNDS} for r in LEGS}
                save[f"mix_{w}"] = us.round(2)
                for r in LEGS:
                    save[f"{r}_{w}"] = U[r].round(2)
            res[f"{w}_{f}"] = q
    RUN.jr(res, C.OUT / "MIX.json")
    pd.DataFrame(save).to_csv(C.OUT / "MIX_daily.csv", index=False)
    for k in ("as_sent_strict", "as_sent_tv", "pick_strict", "pick_tv"):
        print(k, json.dumps(res[k]["mix"])); print({r: [v[p]["sharpe"] for p in PER] + [v["all"]["usd_year"]] for r, v in res[k]["legs"].items()})
    print("hold", json.dumps(res["hold"])); print("match", ok)
    for w in ("as_sent", "pick"):
        q = res[f"{w}_strict"]; print(pd.DataFrame(q["corr"]).to_string()); print({k: v for k, v in q.items() if k not in ("mix", "legs", "corr", "corr_U")})


if __name__ == "__main__":
    main()
