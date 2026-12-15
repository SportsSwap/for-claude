# R3-D2 scoreboard: flows and calendar ideas (2026-12-15)

**Survivors: none.** All three ideas passed the 1993-2012 Yahoo gate and the p1 screen, then failed on 2021-2026 data
and on the luck tests. Nothing goes to the confirmation markets or to PA Lab.

Real cost: MNQ 1.12 points a round trip ($2/pt), MES 0.75 points ($5/pt). Sharpe from all days; "$/yr" is per 1 contract.
p1 = Dec 2012-Sep 2021 (the pick was made here only), p2 = Oct 2021-Jul 2024, p3 = Aug 2024-6 Nov 2026.

| idea | versions | market | p1 pick | Sharpe p1 / p2 / p3 | $/yr p1 / p2 / p3 | shuffle p (family-wise) | fate |
|---|---|---|---|---|---|---|---|
| 9 Pension 60/40 month-end | 186 | MNQ | threshold x=1.5% (15 trades) | dead at the screen (< 30 p1 trades); p2/p3 not read | | | dead |
| | | MES | W=5, reversal day, big-months filter | 0.85 / 0.76 / 0.31 | +901 / +1,032 / +507 | 0.745 | FAILS (p3 Sharpe, p3 trades, luck, below buy & hold) - **best near-miss** |
| 10 FOMC even weeks 2/4/6 | 48 | MNQ | the paper's rule (weeks 2/4/6) | 1.02 / 0.18 / -0.08 | +1,085 / +115 / -368 | 0.924 (placebo dates 0.962) | FAILS |
| | | MES | same | 0.83 / 0.42 / -0.11 | +734 / +703 / -156 | 0.864 (placebo 0.973) | FAILS |
| 11 MAC(5) 4-day reversal | 144 | MNQ | always-in long-only, high-vol days, 2 ATR stop | 1.08 / -0.37 / -0.31 | +1,890 / -1,211 / -1,091 | 1.000 | FAILS |
| | | MES | big drops only (k=1), long, 3-day hold, 2 ATR stop | 0.70 / -0.02 / 1.43 | +733 / -66 / +3,710 | 0.863 | FAILS |

Versions positive in p1 at real cost: idea 9 178/186 (MNQ) and 176/186 (MES); idea 10 40/48 and 30/48; idea 11 126/144
and 117/144. Versions with Sharpe >= 0.5 in BOTH p2 and p3: idea 9 MES 16/186, idea 10 0/48 on both, idea 11 32/144
(MNQ) and 15/144 (MES). None of those was the p1 pick.

## What we learned (plain words)
- All three published effects were real in the papers' own years (1993-2012 gate: every version of ideas 9 and 10 made
  money) and still worked 2013-2021, then faded after 2021, as the lab's "expect 1/3 less after publication" rule warns.
- The papers' plain rules were weaker than the p1 picks even in p1 (pension MNQ 0.22, MES 0.63; MAC MNQ 0.42, MES 0.23).
- Long-only picks partly just earn the index's rise; none beat simply holding the index in p2 and p3.
- Filters picked in p1 (big-months, high-volatility) did not keep removing losers after 2021 (CLAUDE.md item 6 tables in
  each RESULTS.md).

## Checks done
Declarations before data (each DECLARATION.md + COMMON_RULES.md); 20 unit tests (tests/test_r3_d2_engine.py,
tests/test_r3_d2_ideas.py); random-walk check (synthetic_check.md: no edge, 6 of 378 versions |t| > 2 vs about 18 by
chance); Yahoo gate; p1-only screen; full run with real / 0.005% / 0.02% costs, dollars, per-year, buys vs sells,
without best 1%, filter-removed trades, one-hour-late execution, Bonferroni t-test, 10,000 trade-order reshuffles, 1,000
slot shuffles (family-wise over all versions), deflated Sharpe, and for idea 10 a placebo-calendar test. 1,704 trial
rows logged in ../../TRIALS.csv (bot R3-D2).

## Files
- results/research_bots/round3/d2_flows/: COMMON_RULES.md, SCOREBOARD.md, synthetic_check.md
- per idea (pension_rebalance, fomc_cycle, mac_reversal): DECLARATION.md, RESULTS.md, gate.md, screen.md, full.md, csvs
- near-miss Pine (not tested in TradingView, NOT added to PA Lab): pension_rebalance/candidate.pine
- code: scripts/research_bots/round3/d2_flows/ (d2lib.py, ideas.py, run_d2.py, build_fomc_dates.py, fomc_dates.csv)
