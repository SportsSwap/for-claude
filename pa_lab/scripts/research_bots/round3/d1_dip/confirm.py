"""R3-D1: run a pick UNCHANGED on the confirmation markets (results/confirmation_markets/DECLARATION.md).

Each market's own cash session (DAX 09:00-17:30 Berlin, Nikkei 09:00-15:00 Tokyo, Russell 09:30-16:00 New York, as Bot A
and the auditor used), daily bars closing at the session close, stops on the 1-minute path, 0.02% a round trip,
whole span to 6 Nov 2026. Confirms if profitable on at least 2 of 3.

    LAB_UNLOCK=final_test python -I scripts/research_bots/round3/d1_dip/confirm.py IDEA
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402
import d1minute as mn  # noqa: E402

MARKETS = {"DAX": ("DEUIDXEUR", "Europe/Berlin", 540, 1050), "Nikkei": ("JPNIDXJPY", "Asia/Tokyo", 540, 900),
           "Russell": ("USSC2000IDXUSD", "America/New_York", 570, 960)}


def run(idea):
    scr = pd.read_csv(dl.OUT / "stage2_screen.csv").set_index("idea").loc[idea]
    p = next(v for v in ide.versions(idea) if ide.vname(v) == scr.pick)
    rows = []
    for nm, (sym, tz, a, b) in MARKETS.items():
        m = mn.load_minutes(sym)
        d, P = mn.daily_and_path(m, tick=None, tz=tz, open_min=a, close_min=b, min_share=0.8)
        d = d[d.date <= dl.LAST_DAY].reset_index(drop=True); P["seg"] = P["seg"][:len(d) + 1]
        F = ide.features(d)
        tr = ide.run_version(F, p, path={"po": P["po"], "ph": P["ph"], "pl": P["pl"], "seg": P["seg"]})
        net = dc.net_pct(tr, pct_cost=0.0002)
        daily = dc.book(tr, net, len(d))
        hold = np.r_[0, np.diff(d.close) / d.close.to_numpy()[:-1] * 100]
        rows.append({"market": nm, "from": d.date.iloc[0].date(), "to": d.date.iloc[-1].date(), "days": len(d),
                     "trades": len(tr), "win": float((net > 0).mean()), "avg_pct": float(net.mean()),
                     "sum_pct": float(net.sum()), "sharpe": dl.lc.sharpe(daily), "hold_sharpe": dl.lc.sharpe(hold)})
        print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    npos = int((df.sum_pct > 0).sum())
    verdict = f"CONFIRMS ({npos} of 3 profitable)" if npos >= 2 else f"DOES NOT CONFIRM ({npos} of 3)"
    txt = (f"# {idea}: confirmation markets (pick unchanged)\n\nGenerated {dt.date.today().isoformat()} by "
           "scripts/research_bots/round3/d1_dip/confirm.py. Pick: `" + scr.pick + "`. Cost 0.02% a round trip; each market's own "
           "cash session; stops on the 1-minute path.\n\n**Verdict: " + verdict + "**\n\n" + dl.md(df) + "\n")
    (dl.OUT / idea / "CONFIRM.md").write_text(txt)
    dl.log_trials([(idea, ide.vname(p), "confirmation markets DAX/Nikkei/Russell Dukascopy to 2026-11-06")])
    return df, verdict


if __name__ == "__main__":
    for i in sys.argv[1:]:
        print(run(i)[1])
