"""Bot A idea 1: late-day momentum (results/research_bots/bot_a/late_day_momentum/DECLARATION.md).

    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/bot_a/late_day_momentum.py screen
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

lc = C.lc
OUT = C.OUT / "late_day_momentum"
TIMES = ["15:30", "15:00"]
GS = [0.0, 0.5, 1.0]
N = 390


class Grid:
    """Used regular-hours days x 390 minute closes (forward-filled inside the day), New York time."""

    def __init__(self, m):
        s = C.session_minutes(m, C.NY, 570, 960, min_share=370 / 390, max_late=5)
        has_last = s.groupby("day")["k"].max() == N - 1
        s = s[s["day"].isin(set(has_last.index[has_last]))]
        self.days, row = np.unique(s["day"].to_numpy(), return_inverse=True)
        cl = np.full((len(self.days), N), np.nan)
        cl[row, s["k"].to_numpy()] = s["c"].to_numpy(float)
        self.close = pd.DataFrame(cl).ffill(axis=1).to_numpy()
        self.last = self.close[:, N - 1]
        self.prev = np.r_[np.nan, self.last[:-1]]
        ret = self.last / self.prev - 1.0                      # day i's close-to-close return
        # sigma for day i: std of the 20 returns of days i-20 .. i-1 (all known before day i opens)
        self.sigma = pd.Series(ret).rolling(20).std(ddof=1).shift(1).to_numpy()

    def price_at(self, hhmm):
        """Price at time hh:mm = close of the minute bar starting one minute earlier."""
        h, mi = map(int, hhmm.split(":"))
        return self.close[:, h * 60 + mi - 570 - 1]


def trades(g, T, gmult):
    pT = g.price_at(T)
    r = pT / g.prev - 1.0
    with np.errstate(invalid="ignore"):
        ok = ~np.isnan(r) & (r != 0)
        if gmult > 0:
            ok &= ~np.isnan(g.sigma) & (np.abs(r) >= gmult * g.sigma)
    return pd.DataFrame({"day": g.days[ok], "side": np.sign(r[ok]).astype(int), "entry": pT[ok], "exit": g.last[ok]})


def version_name(T, gm):
    return f"T={T},g={gm}"


def screen():
    m = C.load_minutes("USATECHIDXUSD")
    g = Grid(m)
    p1 = lc.lab_periods()[0]
    rows, sh = [], {}
    for i, T in enumerate(TIMES):
        for j, gm in enumerate(GS):
            tr = trades(g, T, gm)
            row = {"version": version_name(T, gm)}
            for nm, cost in (("real", {"pts": C.MNQ_PTS}), ("lo", {"pct": C.COST_LO}), ("hi", {"pct": C.COST_HI})):
                t = C.period_table(tr, g.days, **cost).set_index("period")
                for p in ("p1", "p2", "p3"):
                    row[f"{p}_sharpe_{nm}"] = round(t.loc[p, "sharpe"], 3)
                    row[f"{p}_sum_{nm}"] = round(t.loc[p, "sum_pct"], 2)
            row["p1_trades"] = int(((tr.day >= p1[1]) & (tr.day < p1[2])).sum())
            sh[(i, j)] = row["p1_sharpe_real"]
            rows.append(row)
    rob = lc.robust(sh)
    for (i, j), v in rob.items():
        rows[i * len(GS) + j]["robust_p1_real"] = round(v, 3)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "screen.csv", index=False)
    C.log_trials("late_day_momentum", df.version.tolist(), "p1 screen (p2/p3 shown in screen.csv)")
    pick = df.sort_values("robust_p1_real").iloc[-1]
    print(df.to_string())
    print("PICK", pick.version, "p1 Sharpe real", pick.p1_sharpe_real, "->", "DEAD" if pick.p1_sharpe_real < 0.3 else "survives screen")
    return df, pick


if __name__ == "__main__":
    if sys.argv[1:] == ["screen"]:
        screen()
