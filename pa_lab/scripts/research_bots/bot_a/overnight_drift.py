"""Bot A idea 2: overnight drift at the European open (results/research_bots/bot_a/overnight_drift/DECLARATION.md).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/bot_a/overnight_drift.py screen
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

lc = C.lc
OUT = C.OUT / "overnight_drift"
EXITS = ["03:00", "04:00"]
CONDS = ["always", "prior_day_down", "prior_last_hour_down"]


def _mins(hhmm):
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


class Data:
    def __init__(self, m):
        day, mod = C.local_minutes(m, C.NY)
        f = pd.DataFrame({"day": day, "mod": mod, "o": m["open"].to_numpy(float), "c": m["close"].to_numpy(float)})
        f = f.sort_values(["day", "mod"], kind="stable")
        wk = np.array([pd.Timestamp.fromordinal(int(d)).weekday() for d in np.unique(f["day"])])
        weekdays = set(np.unique(f["day"])[wk < 5])
        f = f[f["day"].isin(weekdays)]
        ent = f[(f["mod"] >= 120) & (f["mod"] < 130)].groupby("day")["o"].first()
        self.entry = ent
        self.exits = {X: f[(f["mod"] >= _mins(X) - 10) & (f["mod"] < _mins(X))].groupby("day")["c"].last() for X in EXITS}
        # regular sessions (same "day used" test as idea 1)
        s = C.session_minutes(m, C.NY, 570, 960, min_share=370 / 390, max_late=5)
        has_last = s.groupby("day")["k"].max() == 389
        s = s[s["day"].isin(set(has_last.index[has_last]))]
        last = s.groupby("day")["c"].last()
        p1500 = s[s["k"] < 330].groupby("day")["c"].last()          # 15:00 price = close of the 14:59 minute
        self.rth = pd.DataFrame({"close": last, "p1500": p1500.reindex(last.index)})
        self.rth["prev_close"] = self.rth["close"].shift(1)
        self.days = np.array(sorted(set(self.rth.index) | set(ent.index)))

    def prior(self, day_ords):
        """Row of the latest regular session dated before each day (NaN row when none)."""
        idx = np.searchsorted(self.rth.index.to_numpy(), day_ords, side="left") - 1
        out = self.rth.iloc[np.clip(idx, 0, None)].copy()
        out.loc[idx < 0] = np.nan
        out.index = day_ords
        return out


def trades(d, X, cond):
    ex = d.exits[X]
    days = np.array(sorted(set(d.entry.index) & set(ex.index)))
    en, xp = d.entry.reindex(days).to_numpy(), ex.reindex(days).to_numpy()
    pr = d.prior(days)
    ok = ~np.isnan(pr["close"].to_numpy())
    if cond == "prior_day_down":
        ok &= (pr["close"] < pr["prev_close"]).to_numpy()
    elif cond == "prior_last_hour_down":
        ok &= (pr["close"] < pr["p1500"]).to_numpy()
    return pd.DataFrame({"day": days[ok], "side": 1, "entry": en[ok], "exit": xp[ok]})


def screen():
    m = C.load_minutes("USATECHIDXUSD")
    d = Data(m)
    p1 = lc.lab_periods()[0]
    rows, sh = [], {}
    for i, X in enumerate(EXITS):
        for j, cond in enumerate(CONDS):
            tr = trades(d, X, cond)
            row = {"version": f"exit={X},cond={cond}"}
            for nm, cost in (("real", {"pts": C.MNQ_PTS}), ("zero", {"pct": 0.0}), ("lo", {"pct": C.COST_LO}),
                             ("hi", {"pct": C.COST_HI})):
                t = C.period_table(tr, d.days, **cost).set_index("period")
                for p in ("p1", "p2", "p3"):
                    row[f"{p}_sharpe_{nm}"] = round(t.loc[p, "sharpe"], 3)
                    row[f"{p}_sum_{nm}"] = round(t.loc[p, "sum_pct"], 2)
            row["p1_trades"] = int(((tr.day >= p1[1]) & (tr.day < p1[2])).sum())
            row["all_trades"] = len(tr)
            sh[(i, j)] = row["p1_sharpe_real"]
            rows.append(row)
    rob = lc.robust(sh)
    for (i, j), v in rob.items():
        rows[i * len(CONDS) + j]["robust_p1_real"] = round(v, 3)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "screen.csv", index=False)
    C.log_trials("overnight_drift", df.version.tolist(), "p1 screen (p2/p3 shown in screen.csv)")
    pick = df.sort_values("robust_p1_real").iloc[-1]
    print(df.to_string())
    print("PICK", pick.version, "p1 Sharpe real", pick.p1_sharpe_real, "->", "DEAD" if pick.p1_sharpe_real < 0.3 else "survives screen")
    return df, pick


if __name__ == "__main__":
    if sys.argv[1:] == ["screen"]:
        screen()
