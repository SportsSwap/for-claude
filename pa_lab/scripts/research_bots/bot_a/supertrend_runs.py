"""Supertrend Day Trade runs for Bot A.

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/bot_a/supertrend_runs.py bar_sizes
        Nasdaq cache: plumbing check (15m vs the lab's 1.12/1.49/1.24) + idea 3 (10/20/30m, with 5/15m neighbours)
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/bot_a/supertrend_runs.py confirm
        Job 1: the unchanged rule on DAX, Nikkei, Russell (results/research_bots/bot_a/supertrend_confirm/)
"""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C          # noqa: E402
import supertrend_any as S  # noqa: E402
import engine as E          # noqa: E402  (scripts/strategy_search, put on the path by supertrend_any)

lc = C.lc
MARKETS = {  # symbol: (time zone, open minute, close minute)
    "USATECHIDXUSD": (C.NY, 570, 960),
    "DEUIDXEUR": ("Europe/Berlin", 540, 1050),
    "JPNIDXJPY": ("Asia/Tokyo", 540, 900),
    "USSC2000IDXUSD": (C.NY, 570, 960),
}
NAMES = {"USATECHIDXUSD": "Nasdaq-100", "DEUIDXEUR": "DAX", "JPNIDXJPY": "Nikkei 225", "USSC2000IDXUSD": "Russell 2000"}


def run_one(sess, tf):
    """Bars, trade list and daily pnl at the two % costs (engine.run, as the lab) for one bar size."""
    b = C.agg_bars(sess, tf)
    pos, x = S.positions(b)
    d = E.Data(b, "stock", f"{tf}m")
    out = {"bars": b, "days": d.udays, "tr": S.trades_from_pos(d.c, pos, x, d.day)}
    for nm, cost in (("lo", C.COST_LO), ("hi", C.COST_HI)):
        out[nm] = E.run(d.c, pos, x, d.dayidx, len(d.udays), cost)[0]
    return out


def stats_rows(res, label, real_pts=None):
    rows = []
    b = lc.lab_periods() + [("all", lc.lab_periods()[0][1], lc.lab_periods()[-1][2])]
    tr = res["tr"]
    r = tr.side * (tr.exit / tr.entry - 1) * 100
    costs = [("lo", res["lo"]), ("hi", res["hi"])]
    if real_pts is not None:
        costs.append(("real", C.daily_pnl(tr, res["days"], pts=real_pts)))
    for nm, pnl in costs:
        t = lc.per_period(res["days"], pnl, tr.day.to_numpy(), r.to_numpy(), b)
        for _, row in t.iterrows():
            rows.append({"what": label, "cost": nm, "period": row.period, "sharpe": round(row.sharpe, 3),
                         "sum_pct": round(row.sum_pct, 2), "dd_pct": round(row.dd_pct, 2), "trades": row.trades,
                         "win": round(row.win, 3) if row.trades else np.nan})
    return rows


def bar_sizes():
    m = C.load_minutes("USATECHIDXUSD")
    sess = C.session_minutes(m, *MARKETS["USATECHIDXUSD"])
    out = C.OUT / "supertrend_bar_sizes"
    rows, sh = [], {}
    for i, tf in enumerate([5, 10, 15, 20, 30]):
        res = run_one(sess, tf)
        rr = stats_rows(res, f"{tf}m", real_pts=C.MNQ_PTS)
        rows += rr
        sh[(i,)] = [x for x in rr if x["cost"] == "real" and x["period"] == "p1"][0]["sharpe"]
        if tf == 15:   # same cut-off as the lab: bars.STOCK_START = 734921 = 2013-02-22 (its comment says 2013-05-23 by mistake)
            keep = res["days"] >= 734921
            sub = {"days": res["days"][keep], "tr": res["tr"][res["tr"].day >= 734921],
                   "lo": res["lo"][keep], "hi": res["hi"][keep]}
            rows += stats_rows(sub, "15m from 2013-02-22 (lab cut-off 734921)")
    rob = lc.robust(sh)
    df = pd.DataFrame(rows)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "results.csv", index=False)
    piv = df[df.period.isin(["p1", "p2", "p3", "all"])].pivot_table(index=["what", "cost"], columns="period",
                                                                     values="sharpe")
    print(piv.to_string())
    print("robust p1 (real MNQ) by bar size:", {f"{[5, 10, 15, 20, 30][k[0]]}m": round(v, 3) for k, v in rob.items()})
    json.dump({f"{[5, 10, 15, 20, 30][k[0]]}m": v for k, v in rob.items()}, open(out / "robust_p1_real.json", "w"), indent=1)
    C.log_trials("supertrend_bar_sizes", ["10m", "20m", "30m"], "2012-12..2026-11-06 all periods (Nasdaq cache)")


def confirm():
    out = C.OUT / "supertrend_confirm"
    out.mkdir(parents=True, exist_ok=True)
    rows, years, sides = [], [], []
    for sym in ("DEUIDXEUR", "JPNIDXJPY", "USSC2000IDXUSD", "USATECHIDXUSD"):
        m = C.load_minutes(sym)
        sess = C.session_minutes(m, *MARKETS[sym])
        res = run_one(sess, 15)
        name = NAMES[sym]
        rows += stats_rows(res, name)
        tr = res["tr"]
        r = tr.side * (tr.exit / tr.entry - 1) * 100
        yt = lc.per_year(res["days"], res["hi"], tr.day.to_numpy(), r.to_numpy())
        yt.insert(0, "market", name)
        years.append(yt)
        for sd, nm in ((1, "buys"), (-1, "sells")):
            t = tr[tr.side == sd]
            rr = t.side * (t.exit / t.entry - 1) * 100 - C.COST_HI * 100
            sides.append({"market": name, "side": nm, "trades": len(t), "sum_pct_after_0.02%": round(rr.sum(), 2),
                          "win": round((rr > 0).mean(), 3)})
        d0, d1 = dt.date.fromordinal(int(res["days"][0])), dt.date.fromordinal(int(res["days"][-1]))
        print(name, "days used", len(res["days"]), d0, d1, "trades", len(tr), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / "results.csv", index=False)
    pd.concat(years).to_csv(out / "per_year_0.02pct.csv", index=False)
    pd.DataFrame(sides).to_csv(out / "buys_sells.csv", index=False)
    print(df[df.cost == "hi"].pivot_table(index="what", columns="period", values=["sharpe", "sum_pct"]).to_string())
    print(df[df.cost == "lo"].pivot_table(index="what", columns="period", values="sharpe").to_string())
    print(pd.DataFrame(sides).to_string())




def dollars():
    """Cheap checklist items in 1-MNQ dollars for the idea-3 pick (20m) and, for comparison, the lab's 15m rule."""
    m = C.load_minutes("USATECHIDXUSD")
    sess = C.session_minutes(m, *MARKETS["USATECHIDXUSD"])
    out = C.OUT / "supertrend_bar_sizes"
    rep = {}
    for tf in (20, 15):
        res = run_one(sess, tf)
        tr = res["tr"]
        r = {"all": C.dollar_report(tr)}
        for nm, s, e in lc.lab_periods():
            r[nm] = C.dollar_report(tr[(tr.day >= s) & (tr.day < e)])
        usd = C.net_usd(tr)
        r["ttest_usd_per_trade"] = lc.ttest_R(usd, n_tests=1)
        mc = lc.trade_order_mc(usd, n=10000, seed=1)
        r["trade_order_mc_usd"] = mc
        rep[f"{tf}m"] = r
        a = r["all"]
        print(f"{tf}m: trades {a['trades']}, total ${a['total']:.0f}, per year", {k: round(v) for k, v in a["per_year"].items()})
        print(f"   worst month ${a['worst_month']:.0f}, worst drop ${a['max_dd']:.0f}, losing streak {a['longest_losing_streak']},"
              f" without best 1% ${a['without_top1pct']:.0f}, buys ${a['buys']['usd']:.0f}, sells ${a['sells']['usd']:.0f}")
        for p in ("p1", "p2", "p3"):
            q = r[p]
            print(f"   {p}: ${q['total']:.0f}, worst month ${q['worst_month']:.0f}, worst drop ${q['max_dd']:.0f}, buys ${q['buys']['usd']:.0f} sells ${q['sells']['usd']:.0f}")
        print(f"   trade-order MC worst drop $: median {mc['dd_median']:.0f}, 95% {mc['dd_p95']:.0f}, real {mc['dd_real']:.0f}")
    json.dump(rep, open(out / "dollars_1mnq.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    {"bar_sizes": bar_sizes, "confirm": confirm, "dollars": dollars}[sys.argv[1]]()
