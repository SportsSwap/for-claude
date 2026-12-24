# Idea 12 - ASX after the US night: plain-words result (R8-T3, 2026-12-24)

Full tables: RESULTS_tables.md (made by scripts/research_bots/round8/t3/r8t3_run12.py). All 175 versions:
all_versions.csv. Luck: placebo.csv, random_walk.csv. Script to look at: candidate.pine (titled FAILED p2).

## What was tested
Three ideas about the same moment: the ASX opens after Wall Street has closed. All long trades are bought at 10:10
Sydney (after the staggered open) and sold the same afternoon.
- D3 "Sydney relay" (72 versions): buy a gap-down at 10:10 after a weak US close (ES or NQ closed in the bottom
  quarter of its day and down), out by 16:25, with limit-entry, gap-fill target and stop variants.
- G3 "bad US night" (36): buy after a big overnight drop (measured on the ASX gap or on ES overnight), out at 12:00,
  14:00 or 16:05.
- S4 "fade the Wall St gap" (24): sell gap-ups, buy gap-downs at 10:10, out at 16:10 or 16:30 - the both-sides baseline.
- Mirrors (43, never picked): short the gap-down (continuation), fade gap-ups after strong US closes, short after a big
  up night, and simply holding the ASX overnight.
Contract: SPI 200 AP (A$25 a point, 2.24 points a round trip) unless said; mini SPI (A$5, 3.2 points) beside it.

## Data
Dukascopy ASX 200 CFD minutes, Jan 2013 - Dec 2025, plus ES/NQ minutes for the US night. Days whose 10:10-16:25 window
had bars in fewer than 80% of its minutes were skipped (2013-2017 lose 60-155 days a year; 2015 is the thinnest, only
~100 usable days; 2018-2025 lose under 30 a year). 2013 also loses the US data hole (Feb-May 2013).

## The p1 pick: D3, weak ES close + gap-down of at least 0.25 ATR, buy 10:10, stop 1 ATR, sell 16:25
- Real-cost Sharpe (AP, strict fills): p1 0.52, p2 **-1.54**, p3 1.25 (all years 0.26). TradingView way: the same
  (this version has only a stop and a time exit, so both fill rules agree). Mini SPI: 0.47 / -1.69 / 1.15.
- About 24 trades a year; A$1,117 a year on 1 AP (A$47 a trade, 50% winners); mini A$109 a year. Hold ~6 hours.
- Worst month -A$4,134, worst drop -A$32,400, longest losing run 6.
- Fragile: three trades in March-May 2020 made A$30,000 of the A$14,500 total; without the best 1% of trades it loses
  A$15,200. Every year 2021-2024 lost money (2022: -A$15,600).
- The weak-US-close condition does remove losers in p1 (the 484 gap-downs it skips averaged -5 bp), but the kept
  trades still lost in p2.
- Why it is not a real ASX edge: the trade's result is almost fully explained by ES (S&P futures) moving during the
  Sydney day (R-squared 0.49, nothing left over: -0.3 bp a trade). On these days the ASX simply follows the US futures'
  Asian-hours bounce - which the lab already found unreliable (the round-7 overnight weak-close bounce died).
- 2025 apart (single ASX open from 23 Jun 2025): H1 13 trades +A$5,600; H2 9 trades +A$800.
- Luck: t-test p 0.37 (Bonferroni 1.0); random-day placebo single p 0.02 but family-wise p 0.999 over 174 versions;
  deflated Sharpe 0.00. Random walk: no edge (mean Sharpe -0.05).

## The other families
- S4 (fade the gap, both sides) was the steadiest: the k = 1 ATR version, out at 16:10, was positive in all three
  periods (0.35 / 0.17 / 1.49, all 0.39, ~18 trades a year) - but below the 0.5 bar and not the pick. Smaller gaps lost.
- G3 (big bad night): best robust 0.18 in p1 - weak; 2 of 36 versions positive in all periods.
- Mirrors: shorting the gap-down (continuation) lost in p1 and p3 (but made money in 2022-24 - the falling market);
  holding the ASX overnight every day lost after costs in every period (-0.62 / -0.43 / -0.36).
- Versions positive in all three periods: D3 0 of 72, G3 2 of 36, S4 6 of 24.

## Verdict: FAILED (passed the first screen in p1, then lost in p2)
Sharpe 0.26 < 0.5, loses in p2 at real cost and at 0.02%, luck test family-wise p 0.999.

## How the user would place it (if ever)
Fully by hand in the Sydney day: check the US close at breakfast; at 10:10 buy if the rules say so and rest the stop;
sell at 16:25. candidate.pine does exactly this on ASX24:AP1!/AM1! 1-5 minute charts.
