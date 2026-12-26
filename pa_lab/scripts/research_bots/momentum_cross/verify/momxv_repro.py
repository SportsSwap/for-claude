"""Check 1-2: bars, pick reproduction, comparison with the tester's trade list."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import momxv_data as D, momxv_sim as S

LAB = D.LAB
OUT = LAB / "results/research_bots/momentum_cross"
m = D.load_nq()
b = D.make_bars(m, 240, 18)
b.to_parquet(D.SCR / "bars4h_a18.parquet")
loc = pd.to_datetime(b.t_open, utc=True).dt.tz_convert(D.NY)
print("bars", len(b), "open hours NY:", loc.dt.hour.value_counts().sort_index().to_dict())
print("minutes per bar (median by open hour):", b.groupby(loc.dt.hour.values).nmin.median().to_dict())
pos, T = S.simulate(b, 50, 0.5, "L", "opp")
days, dp, dpc, inm = S.daily(b, pos, 1.12)
res = {"trades": len(T), "per_period_trades": {n: int(S.trade_period(T, n).sum()) for n in ("p1", "p2", "p3")},
       "sharpe_pct": S.per_period(days, dpc), "sharpe_pts": S.per_period(days, dp)}
net = (T.gross_pts - 1.12) * 2
yrs = (days[-1] - days[0] + 1) / 365.25
res.update(usd_total=float(net.sum()), usd_year=float(dp.sum() * 2 / yrs), usd_trade=float(net.mean()),
           win=float((net > 0).mean()))
for ddof in (1,):
    pos1, T1 = S.simulate(b, 50, 0.5, "L", "opp", ddof=1)
    d1, _, dpc1, _ = S.daily(b, pos1, 1.12)
    res["ddof1"] = {"trades": len(T1), "sharpe_pct": S.per_period(d1, dpc1)}
# keep 17:00 hour minutes
bh = D.make_bars(m, 240, 18, keep_halt=True)
posh, Th = S.simulate(bh, 50, 0.5, "L", "opp")
dh, _, dpch, _ = S.daily(bh, posh, 1.12)
res["keep_17h"] = {"trades": len(Th), "sharpe_pct": S.per_period(dh, dpch)}
print(json.dumps(res, indent=1, default=float))
T.to_csv(D.SCR / "my_pick_trades.csv", index=False)
# compare with tester
tt = pd.read_csv(OUT / "pick_trades.csv", parse_dates=["entry_utc", "exit_utc"])
mine = set(T.t_in.dt.floor("min")); theirs = set(tt.entry_utc.dt.floor("min"))
print("tester trades", len(tt), "matching entry times", len(mine & theirs))
print("only mine:", sorted(mine - theirs)[:10]); print("only theirs:", sorted(theirs - mine)[:10])
mm = T.merge(tt, left_on=T.t_in.dt.floor("min"), right_on=tt.entry_utc.dt.floor("min"), how="inner")
print("max |entry diff|", float((mm.entry_x - mm.entry_y).abs().max()), "max |exit diff|", float((mm.exit_x - mm.exit_y).abs().max()))
json.dump(res, open(D.SCR / "repro.json", "w"), indent=1, default=float)
