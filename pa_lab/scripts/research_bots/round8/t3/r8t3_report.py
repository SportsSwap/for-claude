"""R8-T3 report pieces shared by the four ideas: cost / fill tables, per year, A$ report, luck numbers, verdict."""
from __future__ import annotations

import numpy as np
import pandas as pd

import r8t3_stats as S
from r8t3_stats import lc

N_T3 = 230


def trials_rows():
    import subprocess
    out = subprocess.run(["wc", "-l", str(S.LAB / "results" / "research_bots" / "TRIALS.csv")], capture_output=True,
                         text=True).stdout
    return int(out.split()[0]) - 1


def cost_table(variants: dict, dates) -> pd.DataFrame:
    """variants: label -> (trades, cost)."""
    rows = []
    for lab, (t, c) in variants.items():
        r = S.period_row(t, dates, c)
        rows.append({"run": lab, **{k: r[k] for k in ("sh_p1", "sh_p2", "sh_p3", "sh_all", "n_p1", "n_p2", "n_p3",
                                                       "bp_p1", "bp_p2", "bp_p3")}})
    return pd.DataFrame(rows)


def buy_hold(g) -> dict:
    r = np.r_[0.0, g.dC[1:] / g.dC[:-1] - 1]
    r[~np.isfinite(r) | np.isnan(g.prevC)] = 0.0
    out = {}
    for name, a, b in S.PERIODS + [("all", "2013-01-01", "2026-01-01")]:
        m = S._mask(g.dates, a, b)
        out[name] = lc.sharpe(r[m])
    return out


def luck_block(t, dates, n_idea, sd_ann, placebo_p=None, cost="ap"):
    r = S.net(t, cost)
    tt = lc.ttest_R(r, n_idea)
    tt2 = lc.ttest_R(r, N_T3)
    usd = S.dollars(t, "ap")
    mc = lc.trade_order_mc(usd, n=10000, seed=1)
    ntr = trials_rows()
    ds = S.deflated(S.daily(t, len(dates), cost), ntr, sd_ann)
    lines = [f"- t-test on net AP return per trade: n {tt['n']}, t {tt['t']:.2f}, p {tt['p']:.4f}, Bonferroni x{n_idea} "
             f"(this idea) p {tt['p_bonf']:.3f}, x{N_T3} (all t3 versions) p {tt2['p_bonf']:.3f}.",
             f"- 10,000 trade-order reshuffles (A$ on 1 AP): real worst drop A${mc['dd_real']:,.0f}; reshuffled median "
             f"A${mc['dd_median']:,.0f}, 95% A${mc['dd_p95']:,.0f}, worst A${mc['dd_worst']:,.0f}.",
             f"- Deflated Sharpe (counting {ntr:,} TRIALS.csv rows, sd of this idea's version Sharpes {sd_ann:.2f}): "
             f"{ds['dsr']:.3f} (luck bar Sharpe {ds['sr0_ann']:.2f})."]
    if placebo_p is not None:
        lines.append(f"- Market-structure null: {placebo_p}")
    return "\n".join(lines), {"t": tt, "t230": tt2, "mc": mc, "dsr": ds}


def dollar_md(t, dates):
    a, m = S.dollar_report(t, dates, "ap"), S.dollar_report(t, dates, "mini")
    keys = ["trades", "A$_per_year", "A$_per_trade", "win_rate", "worst_month", "worst_drop", "losing_streak",
            "A$_total", "A$_without_best_1pct", "buys_n", "buys_A$", "sells_n", "sells_A$", "hold_min_median"]
    df = pd.DataFrame({"measure": keys, "SPI AP (A$25/pt, 2.24 pts)": [a.get(k) for k in keys],
                       "mini SPI (A$5/pt, 3.2 pts)": [m.get(k) for k in keys]})
    return S.md(df, 2)


def verdict(strict_row, bp20_row, luck_p, n_min=30):
    """Holds-up bar (CLAUDE.md item 8 + >= 30 trades per period)."""
    fails = []
    if strict_row["sh_p1"] < 0.3:
        return "DEAD at the first screen", [f"p1 Sharpe {strict_row['sh_p1']:.2f} < 0.3 at real AP cost"]
    if strict_row["sh_all"] < 0.5:
        fails.append(f"Sharpe {strict_row['sh_all']:.2f} < 0.5")
    for p in ("p2", "p3"):
        if not strict_row[f"bp_{p}"] > 0:
            fails.append(f"loses in {p} at real AP cost")
        if not bp20_row[f"bp_{p}"] > 0:
            fails.append(f"loses in {p} at 0.02%")
        if strict_row[f"n_{p}"] < n_min:
            fails.append(f"only {strict_row[f'n_{p}']} trades in {p} (too few to judge)")
    luck_fail = luck_p is None or luck_p > 0.05
    if not fails and not luck_fail:
        return "HOLDS UP", fails
    if not fails and luck_fail:
        return "PASSED all but luck test", ["luck"]
    return "FAILED", fails + (["luck test p > 0.05"] if luck_fail else [])
