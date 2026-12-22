"""R7-T2 extra checks for the idea-11 pick (results/research_bots/round7/t2/i11_open_drive/).
  confirm: the pick UNCHANGED on DAX / Nikkei / Russell (results/confirmation_markets/DECLARATION.md), each market's own
           cash session, 0.02% a round trip, data to 31 Dec 2025 only (round 6/7 rule).
  sens:    report-only sensitivity lines (entry one minute later; correlation with holding MNQ).
LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round7/t2/r7t2_extra.py confirm|sens
"""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t2_core as core  # noqa: E402
import r7t2_run as R  # noqa: E402
import r7t2_sims as S  # noqa: E402

lc = core.lc
CONF = {"DAX": ("DEUIDXEUR", "Europe/Berlin", 540, 510), "Nikkei": ("JPNIDXJPY", "Asia/Tokyo", 540, 360),
        "Russell": ("USSC2000IDXUSD", "America/New_York", 570, 390)}
SF = core.OUT / "i11_open_drive" / "summary_i11.json"


def pick_v():
    return json.load(open(core.OUT / "summary_all.json"))["i11"]["pick_v"]


def confirm():
    from lab.guard import unlock
    sys.path.insert(0, str(core.LAB / "scripts" / "two_breaks" / "round2"))
    import cache_loader
    Z, st, tg = pick_v()
    out = {}
    for nm, (sym, tz, a, L) in CONF.items():
        with unlock("final_test"):
            m = cache_loader.cached_minutes(sym)
        m = m[pd.to_datetime(m["ts_event"], utc=True) < core.CUT][["ts_event", "open", "high", "low", "close", "volume"]]
        g = core.session_grid(m, tz, a, L)
        D = core.C6.Daily(g)
        # the rule uses bar L-1 as the session close (timed exit at the last minute)
        tr = S.i11_trades(g, D, Z, st, tg) if L == 390 else _i11_any(g, D, Z, st, tg, L - 1)
        pnl = core.daily(tr, g.days, "hi")
        out[nm] = {"from": dt.date.fromordinal(int(g.days[0])).isoformat(),
                   "to": dt.date.fromordinal(int(g.days[-1])).isoformat(), "days": int(len(g.days)),
                   "trades": int(len(tr)), "sum_pct_at_0.02pct": round(float(pnl.sum()), 3),
                   "sharpe_at_0.02pct": round(lc.sharpe(pnl), 3),
                   "win": round(float((core.pct(tr, "hi") > 0).mean()), 3) if len(tr) else None,
                   "gross_sharpe": round(lc.sharpe(core.daily(tr, g.days, "gross")), 3)}
        print(nm, out[nm], flush=True)
    n_pos = sum(v["sum_pct_at_0.02pct"] > 0 for v in out.values())
    out["verdict"] = f"{'CONFIRMS' if n_pos >= 2 else 'DOES NOT CONFIRM'} ({n_pos} of 3 profitable at 0.02%)"
    rep = json.load(open(SF))
    rep["confirmation_markets"] = out
    json.dump(rep, open(SF, "w"), indent=1, default=str)
    print(out["verdict"])


def _i11_any(g, D, Z, stop, target, xend):
    z, m5 = S.open_drive_z(g)
    with np.errstate(invalid="ignore"):
        sel = np.isfinite(z) & (z >= Z)
    side = np.where(sel, np.sign(m5), 0.0)
    entry = g.o[:, 5]
    st = np.where(side > 0, g.l[:, :5].min(axis=1), g.h[:, :5].max(axis=1)) if stop == "range" else \
        entry - side * 0.10 * D.p["atr14"]
    t = S.timed(g.o, g.h, g.l, g.c, np.isfinite(st), side, np.full(len(g.days), 5), True, st,
                3.0 if target == "3R" else 0.0, xend)
    return S._cat([S.to_frame(t, g.days, "NQ")])


def sens():
    cN, cE, j = R.load_all()
    g, D = cN.g, cN.D
    Z, st, tg = pick_v()
    base = S.i11_trades(g, D, Z, st, tg, zm=cN.zm)
    late = S.i11_trades(g, D, Z, st, tg, zm=cN.zm, ebar=6)
    pnl = core.daily(base, g.days, "main")
    bh = np.r_[0.0, np.diff(g.last) / g.last[:-1]] * 100
    years = sorted({dt.date.fromordinal(int(x)).year for x in g.days})
    yrs = np.array([dt.date.fromordinal(int(x)).year for x in g.days])
    rep = json.load(open(SF))
    rep["sens_entry_0936"] = core.metrics(late, g.days)
    rep["sens_entry_0936_usd"] = core.dollar_report(late, g.days)
    rep["corr_daily_pnl_vs_holding_nq"] = round(float(np.corrcoef(pnl, bh)[0, 1]), 3)
    rep["sharpe_by_year_main"] = {int(y): round(lc.sharpe(pnl[yrs == y]), 2) for y in years}
    mix = pnl + bh
    rep["hold_nq_plus_this_sharpe_all"] = round(lc.sharpe(mix), 3)
    rep["hold_nq_alone_sharpe_all"] = round(lc.sharpe(bh), 3)
    pt = core.per_trade(base)
    rep["exit_kinds"] = {"stopped": int(((base["xt"] == 1) & (base["xbar"] < 389)).sum()),
                         "target": int((base["xt"] == 0).sum()), "at_16:00": int((base["xbar"] == 389).sum())}
    rep["avg_risk_pts_by_period"] = {p: round(float(pt["risk"][(pt["day"] >= a) & (pt["day"] < b)].mean()), 2)
                                     for p, a, b in core.all_bounds()}
    json.dump(rep, open(SF, "w"), indent=1, default=str)
    for k in ("sens_entry_0936", "corr_daily_pnl_vs_holding_nq", "sharpe_by_year_main", "hold_nq_plus_this_sharpe_all",
              "hold_nq_alone_sharpe_all", "exit_kinds", "avg_risk_pts_by_period"):
        print(k, rep[k])
    print("late $", {k: rep["sens_entry_0936_usd"][k] for k in ("usd_per_year", "avg_usd_per_trade", "worst_drop")})


if __name__ == "__main__":
    {"confirm": confirm, "sens": sens}[sys.argv[1]]()
