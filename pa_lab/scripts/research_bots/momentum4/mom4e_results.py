"""Writes M03/RESULTS.md, M02/EXTENSION.md, M06/EXTENSION.md (numbers read from the result files)."""
import csv
import json
from pathlib import Path

import mom4e_pine_text as X

OUT = X.OUT
MY, L, BE, usd = X.MY, X.MYL, X.BE, X.usd
RW = json.load(open(OUT / "M03" / "random_walk.json")); PC = json.load(open(OUT / "M03" / "pinecheck.json"))
P3 = ("p1", "p2", "p3")
bh, p54 = BE["buy_hold"], BE["pick54"]


def rows(rule):
    return list(csv.DictReader(open(OUT / rule / ("versions.csv" if rule == "M03" else "extension.csv"))))


def tri(d, k="{}"):
    return " / ".join(f"{float(d[k.format(p)]):.2f}" for p in P3)


def grid_table(rule):
    t = ["| Version | Sharpe p1 / p2 / p3 | whole | p1 with neighbours | $ a year | worst drop | size changes in p1 | in a trade | first exposure |",
         "|---|---|---|---|---|---|---|---|---|"]
    pk = MY["picks"][rule]["version"]
    for r in rows(rule):
        nm = r["version"].replace(rule + "_", "").replace("1D", "daily").replace("_LS", " long+short").replace("_L", " long only").replace("_x", " x")
        b = "**" if r["version"] == pk else ""
        t.append(f"| {b}{nm}{b} | {tri(r, 'sh_{}')} | {float(r['sh_all']):.2f} | {float(r['robust']):.2f} | {usd(float(r['usd_year']))} | "
                 f"{usd(float(r['worst_drop']))} | {r['changes_p1']} | {float(r['days_in_market']) * 100:.0f}% | {r['first_position_day']} |")
    return "\n".join(t)


def positives(rule):
    R = rows(rule)
    c = [sum(float(r["sh_" + p]) > 0 for r in R) for p in P3]
    al = sum(all(float(r["sh_" + p]) > 0 for p in P3) for r in R)
    hi = sum(all(float(r["sh02_" + p]) > 0 for p in P3) for r in R)
    return f"Positive at real cost: p1 {c[0]}, p2 {c[1]}, p3 {c[2]}, all three {al} of 12 (all three at 0.02%: {hi})."


def luck_line(v):
    s, p = L["shuffle"]["versions"][v], L["placebo"]["versions"][v]
    return s, p


def rw_txt(rule):
    f = lambda k: [v for n, v in RW[k]["mean"].items() if n.startswith(rule)]
    a, b = f("no_drift"), f("drift")
    lo = sum(v for n, v in RW["drift"]["mean"].items() if n.startswith(rule) and n.endswith("_L")) / 6
    return (f"{RW['no_drift']['n']} random walks, no drift: mean Sharpe of the 12 versions {sum(a) / 12:.2f} (range {min(a):.2f} to {max(a):.2f}, "
            f"standard error of one version about {RW['no_drift']['se']:.2f}). With a 15% a year drift: {sum(b) / 12:.2f} (buy and hold there "
            f"{RW['drift']['mean']['buy_hold']:.2f}; the 6 long-only versions {lo:.2f})")


def cost_table(r):
    nm = {"real": "Real MNQ (1.12 pts)", "x2": "2 x real", "bad_fills": "Bad fills (+2 ticks a side)", "pct0.005": "0.005%",
          "pct0.02": "0.02% (stress)", "nnq": "NNQ view (2.25 pts, $0.20)", "gross": "no cost"}
    return "\n".join(["| Cost a round trip | p1 / p2 / p3 | whole | $ a year | worst drop |", "|---|---|---|---|---|"] +
                     [f"| {nm[k]} | {tri(c)} | {c['all']:.2f} | {usd(c['usd_year'])} | {usd(c['worst_drop'])} |" for k, c in r["costs"].items()])


def m03():
    r = MY["reports"]["M03_pick"]; m = r["main"]; a = MY["reports"]["M03_as_sent"]["main"]; s, p = luck_line(r["version"])
    T = MY["threshold_check"]; g = MY["gate_M03"]["x1"]; b5 = r["B5"]; pc = PC["M03"]
    st = X.status("M03")
    fam_ok = s["family12_p"] <= 0.05
    yr = "\n".join(f"| {y} | {v['sharpe']:.2f} | {usd(v['usd'])} | {usd(bh['per_year'][y])} | {usd(p54['per_year'][y])} |"
                   for y, v in m["per_year"].items())
    return f"""# M03 t-stat trend (Baltas & Kosowski) on MNQ - RESULTS (2026-12-26)

Rules and grid as in ../DECLARATION.md (main text + mom4e addenda, written before any run). Dukascopy Nasdaq-100
minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was not used in any number. Tester: mom4e.

## In plain words
- The idea: draw a straight line through the last 126 and 252 days of prices. If the slope is clearly up (t-stat over 2)
  be long, clearly down be short, otherwise stay out. Size by volatility: calm market 2 MNQ, wild market 1 or 0.
- 12 versions were run (daily / 4-hour x half, normal, double lookback x long only / long and short).
- **The pick** (chosen on 2013-Sep 2021 only): **daily bars, half lookbacks (63 and 126 days), long only.**
  Real MNQ costs: Sharpe **{tri(m)}** (p1 / p2 / p3), whole span {m['all']:.2f}.
  **About {usd(m['usd_year'])} a year** holding 0, 1 or 2 MNQ ({m['avg_contracts_held']:.2f} on average). Worst drop {usd(m['worst_drop'])}, worst month {usd(m['worst_month'])}.
- **It does not beat simply holding 1 MNQ** (whole span {m['all']:.2f} vs {bh['sharpe']['all']:.2f}; {usd(m['usd_year'])} vs {usd(bh['usd_year'])} a year), **nor #54** ({p54['sharpe']['all']:.2f},
  {usd(p54['usd_year'])} a year). Its plus is about half the worst drop of holding ({usd(m['worst_drop'])} vs {usd(bh['worst_drop'])}), because it was
  flat for almost all of 2022. #54 has nearly the same drop ({usd(p54['worst_drop'])}).
- Without its best 1% of days ({m['n_best1pct_days']} days) it makes only {usd(m['usd_year_wo_best1pct_days'])} a year, so nearly all the profit sits in a few big days.
- Only {m['episodes']} holds in 13 years (median {m['hold_days_median']:.0f} days). That is far longer than your usual 2 weeks, and too few to prove much.
- The choice of pick was very close: the three daily long-only versions score {', '.join(f"{float(x['robust']):.3f}" for x in rows('M03') if x['tf'] == '1D' and x['dir'] == 'L')} (half / normal / double).
- Verdict: **"{st}"**. A slow way of being long the Nasdaq with smaller drops, not a proven edge.
  Script: candidate.pine (labelled with this).

## Pass bar (read as in the DECLARATION's clarification, which was written after the first grids existed)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 at real cost | {float(MY['picks']['M03']['robust']):.2f} | PASS |
| Old-years gate: as sent, long only, Yahoo ^NDX 1993-2012 at 0.02% | Sharpe {g['sharpe']:.2f} (holding {g['bh_sharpe']:.2f}) | PASS |
| Sharpe >= 0.5 in both p2 and p3 (real cost) | {m['p2']:.2f} and {m['p3']:.2f} | {'PASS' if min(m['p2'], m['p3']) >= 0.5 else 'FAIL'} |
| Positive at 0.02% cost | {tri(r['costs']['pct0.02'])} | PASS |
| Slot-shuffle luck test <= 0.05 ({L['shuffle']['n']:,} draws) | single p {s['single_p']:.2f}; best of its 12 p {s['family12_p']:.2f}; best of this tester's 36 p {s['family36_p']:.2f} | {'PASS' if fam_ok else 'FAIL'} |
| Bonferroni t-test (x 186 versions of all 15 rules) | daily t {r['ttest_daily']['x186']['t']:.2f}, p {r['ttest_daily']['x186']['p']:.3f} -> {r['ttest_daily']['x186']['p_bonf']:.2f} (x 12: {r['ttest_daily']['x12']['p_bonf']:.2f}) | FAIL |
| Deflated Sharpe (needs 0.95) | {r['dsr_186']['dsr']:.2f} with 186 trials; {r['dsr_all_trials']['dsr']:.2f} with all {r['dsr_all_trials']['n_trials']:,} lab trials | FAIL |
| Beats holding MNQ: higher whole-span Sharpe | {m['all']:.2f} vs {bh['sharpe']['all']:.2f} | FAIL |
| ... and not worse in p2 and p3 | p2 {m['p2']:.2f} vs {bh['sharpe']['p2']:.2f} (better), p3 {m['p3']:.2f} vs {bh['sharpe']['p3']:.2f} (worse) | FAIL |
| Beats #54 (whole span) | {m['all']:.2f} vs {p54['sharpe']['all']:.2f} (p1 {p54['sharpe']['p1']:.2f}, p2 {p54['sharpe']['p2']:.2f}, p3 {p54['sharpe']['p3']:.2f}) | FAIL |
| Random walk shows no edge | see below | {'PASS' if abs(sum(v for n, v in RW['no_drift']['mean'].items() if n.startswith('M03')) / 12) < 0.1 else 'CHECK'} |

There are no limit orders, targets or stops (market orders at the next bar's open only), so the TradingView way of
counting fills and the strict lab way give the same result.

## All 12 versions (versions.csv)
{grid_table('M03')}

{positives('M03')} Over the whole span long only beats long and short at every setting; the shorts lost money in all 6 long-and-short versions.
The 4-hour versions have no warm-up history (first exposure Jul-Aug 2013) and are hit by the missing overnight prices of
2015-early 2018 (about 4 candles a day instead of 6, so their lookbacks and volatility are off in those years).
As sent (daily, normal lookbacks, long and short): {tri(a)}, whole {a['all']:.2f}, {usd(a['usd_year'])} a year, worst drop {usd(a['worst_drop'])};
buys {usd(a['long_usd'])}, sells {usd(a['short_usd'])}.

## The pick at each cost
{cost_table(r)}

| | Sharpe p1 / p2 / p3 | whole | $ a year | worst month | worst drop |
|---|---|---|---|---|---|
| M03 pick (0-2 MNQ) | {tri(m)} | {m['all']:.2f} | {usd(m['usd_year'])} | {usd(m['worst_month'])} | {usd(m['worst_drop'])} |
| Buy and hold 1 MNQ | {tri(bh['sharpe'])} | {bh['sharpe']['all']:.2f} | {usd(bh['usd_year'])} | {usd(bh['worst_month'])} | {usd(bh['worst_drop'])} |
| #54 momentum cross (1 MNQ) | {tri(p54['sharpe'])} | {p54['sharpe']['all']:.2f} | {usd(p54['usd_year'])} | {usd(p54['worst_month'])} | {usd(p54['worst_drop'])} |
| M03 pick, 5 x finer sizing (per MNQ, report only) | {tri(b5)} | {b5['all']:.2f} | {usd(b5['usd_year'])} | {usd(b5['worst_month'])} | {usd(b5['worst_drop'])} |

Finer sizing is worse ({b5['all']:.2f}), so part of the 1-MNQ result comes from how the exposure happens to round. That is a warning, not a plus.

- In a trade {m['share_days_in_market'] * 100:.0f}% of days. {m['episodes']} holds (win rate {m['episode_win'] * 100:.0f}%), median {m['hold_days_median']:.0f} days, longest {m['hold_days_max']:.0f}. {m['rebalances_a_year']:.1f} size changes a year.
- Longest losing streak: {m['longest_losing_streak_episodes']} holds, {m['longest_losing_streak_months']} months. Without the best 1% of days: Sharpe {tri(r['wo_best1pct_days'])}.
- Buys {usd(m['long_usd'])}; no sells (long only). Daily P&L correlation with holding {r['corr_buy_hold']:.2f}, with #54 {r['corr_54']:.2f}.
- Sharpe on points instead of %: {tri(r['points_basis'])}, whole {r['points_basis']['all']:.2f}.

| Year | Sharpe | $ (0-2 MNQ) | Hold 1 MNQ | #54 |
|---|---|---|---|---|
{yr}

## What the |t| > 2 rule does
Using only the direction of the line (no threshold) at the same settings: Sharpe {tri(T['no_threshold'])}, whole {T['no_threshold']['all']:.2f},
{usd(T['no_threshold']['usd_year'])} a year. The threshold holds less on {T['bars_threshold_holds_less']} days (it left out {usd(T['usd_of_contracts_it_leaves_out'])}, which were winners) and more on
{T['bars_threshold_holds_more']} days (it added {usd(T['usd_of_contracts_it_adds'])}: a weak down-slope no longer cancels a clear up-slope). So it does not remove
losers; its gain comes from staying long more often in a rising market.

## Luck tests
- Slot shuffle ({L['shuffle']['n']:,} draws; 4-hour moves swapped within the year and time slot, daily bars rebuilt): real {s['real']:.2f}, shuffled median
  {s['null_median']:.2f}, 95% {s['null_p95']:.2f}. **Single p {s['single_p']:.2f}, best-of-12 p {s['family12_p']:.2f}, best-of-36 p {s['family36_p']:.2f}.** The shuffle keeps each year's rise, so
  this asks whether the timing adds anything beyond being long in rising years.
- Day-shift placebo ({L['placebo']['n']:,} draws, same positions moved to other dates): median {p['null_median']:.2f}, single p {p['single_p']:.2f}, best-of-12 p {p['family12_p']:.2f}.
- Trade-order reshuffle (10,000), by month: median worst drop {usd(r['mc_months']['dd_median'])}, 5-95% {usd(r['mc_months']['dd_p5'])}-{usd(r['mc_months']['dd_p95'])}, worst {usd(r['mc_months']['dd_worst'])}. By hold
  (only {r['mc_episodes']['trades']} of them): median {usd(r['mc_episodes']['dd_median'])}. Plan for a drop of $6,000-$10,000, not {usd(m['worst_drop'])}.
- {rw_txt('M03')}. The simulator invents no edge: with no drift there is
  nothing, and a rising market alone already gives a long-only version a good part of the real result.

## Placing it from Sydney
The daily bar closes at 09:00 Sydney (Nov to early Mar), 08:00 (a few weeks in Mar and Oct) or 07:00 (Apr-Sep). The order fills at the 18:00
New York open, one hour later (10:00 / 09:00 / 08:00). About {m['rebalances_a_year']:.0f} orders a year, so by hand is easy.

## Script against lab
- candidate.pine was not compiled (no Pine compiler here). Its formulas were copied into a bar-by-bar Python replica
  (mom4e_pine.py), which gives the same contracts as the lab on {pc['same_contracts_as_lab'] * 100:.0f}% of days.
- The script reads its numbers from NQ1! by default (history from about 1999): the replica then gives {pc['from_1999_like_NQ1!']['same_all_nq_days'] * 100:.0f}% the same contracts.
  With only MNQ1!'s own history (from May 2019) it is the same as the lab on {pc['from_2019_like_MNQ1!']['same_all_nq_days'] * 100:.0f}% of days since then and {pc['from_2019_like_MNQ1!']['same_from_Oct_2021'] * 100:.0f}% since Oct 2021 (first value {pc['from_2019_like_MNQ1!']['first_exposure']}).
- The lab's CFD day ends about 16:15 New York, futures at 17:00; no overnight prices in the lab for most of 2015-early 2018.

## Files
versions.csv, report.json, luck.json, random_walk.json, pinecheck.json, candidate.pine. Code: scripts/research_bots/momentum4/mom4e_*.py.
Tests: tests/test_mom4e_tstat.py. TRIALS.csv: 37 rows, bot "mom4e" (36 grid versions of M03 / M02 / M06 + the no-threshold run).
The deflated Sharpe here uses the spread of all 36 versions ({MY['sd_trials_ann']:.2f}); the M02 / M06 main tester used the spread of his 18 ({0.099:.2f}).
"""


def ext(rule):
    pk = MY["picks"][rule]["version"]; r = MY["reports"][rule + "_ext_pick"]; m = r["main"]; s, p = luck_line(pk)
    th = X.TH[rule]; tm = th["main"]["costs"]["real"]["sharpe"]; td = th["main"]["dollars"]
    pc = PC[rule]
    nm = {"M02": "Breakout (Carver)", "M06": "Cubic trend (Schmidhuber)"}[rule]
    note = {"M02": "The grid uses all five lookbacks (as sent) x 0.5 / 1 / 2. The main pick (slow set 80 / 160 / 320) is not in it.",
            "M06": "The three daily long-only versions here are the same as the main grid; both testers' numbers agree."}[rule]
    say = {"M02": f"The extension does not help: its pick is weak in Aug 2024-Dec 2025 ({m['p3']:.2f}) and has a bigger worst drop ({usd(m['worst_drop'])}).",
           "M06": "Allowing shorts changes almost nothing at these settings (they lost about $1,400 in 13 years), so the simpler long-only main pick stays the better choice."}[rule]
    return f"""# {rule} {nm}: extension grid (2026-12-26)

Report only, next to the main results (../RESULTS.md, by another tester). Same data, costs, sizing (0-2 MNQ) and
periods. 12 versions: daily / 4-hour x lookback scale 0.5 / 1 / 2 x long only / long and short. {note}

## In plain words
- Extension pick (2013-Sep 2021 only, version + neighbours): **{pk.replace('_', ' ')}** (L = long only, LS = long and short): Sharpe {tri(m)}, whole {m['all']:.2f},
  {usd(m['usd_year'])} a year, worst drop {usd(m['worst_drop'])}.
- Main pick for comparison ({th['pick']}): {tm['p1']:.2f} / {tm['p2']:.2f} / {tm['p3']:.2f}, whole {tm['all']:.2f}, {usd(td['usd_year'])} a year, worst drop {usd(td['worst_drop'])}.
- Holding 1 MNQ: {tri(bh['sharpe'])}, whole {bh['sharpe']['all']:.2f}, {usd(bh['usd_year'])} a year, worst drop {usd(bh['worst_drop'])}. #54: whole {p54['sharpe']['all']:.2f}.
- {say}
{('- Caution on the main pick: its Aug 2024-Dec 2025 Sharpe (%.3f) only just clears the 0.50 bar, and with a 600-day warm-up it is %.2f, under the bar.' % (tm['p3'], th['warmup_600_bars_check']['p3']) + chr(10)) if rule == 'M02' else ''}- The 4-hour versions are weaker than the daily ones on average, trade far more often, and start later (no warm-up history).

## All 12 versions (extension.csv)
{grid_table(rule)}

{positives(rule)}

## Luck tests on the extension pick
- Slot shuffle ({L['shuffle']['n']:,} draws): real {s['real']:.2f}, shuffled median {s['null_median']:.2f}; single p {s['single_p']:.2f}, best-of-12 p {s['family12_p']:.2f}, best-of-36 p {s['family36_p']:.2f}.
- Day-shift placebo ({L['placebo']['n']:,}): single p {p['single_p']:.2f}, best-of-12 p {p['family12_p']:.2f}.
- t-test x 186: p {r['ttest_daily']['x186']['p_bonf']:.2f}. Deflated Sharpe {r['dsr_186']['dsr']:.2f} (186 trials), {r['dsr_all_trials']['dsr']:.2f} (all lab trials).
- {rw_txt(rule)}.
- Without the best 1% of days: {tri(r['wo_best1pct_days'])}; {usd(m['usd_year_wo_best1pct_days'])} a year.
- 5 x finer sizing (per MNQ): {tri(r['B5'])}, whole {r['B5']['all']:.2f}, {usd(r['B5']['usd_year'])} a year.

## Script
candidate.pine uses the MAIN pick as its defaults; the settings above are inputs. Not compiled. A bar-by-bar Python replica of its formulas
gives the lab's contracts on {pc['same_contracts_as_lab'] * 100:.0f}% of days with the lab's history, {pc['from_1999_like_NQ1!']['same_from_Oct_2021'] * 100:.1f}% since Oct 2021 with history from 1999
(like NQ1!), and {pc['from_2019_like_MNQ1!']['same_from_Oct_2021'] * 100:.1f}% with history from May 2019 (like MNQ1!), because the scaling averages over all past bars.
The script therefore reads its numbers from CME_MINI:NQ1! by default on an MNQ chart (History symbol = Auto).
"""


if __name__ == "__main__":
    (OUT / "M03" / "RESULTS.md").write_text(m03())
    for r in ("M02", "M06"):
        (OUT / r / "EXTENSION.md").write_text(ext(r))
    print("written")
