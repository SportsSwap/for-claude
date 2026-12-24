# Idea 13 - ASX closing-auction flush, one night: plain-words result (R8-T3, 2026-12-24)

Full tables: RESULTS_tables.md (scripts/research_bots/round8/t3/r8t3_run13.py); all versions: all_versions.csv.

## What was tested
Buy the SPI at 16:25 Sydney when the ASX closes near its low (IBS below 0.15 or 0.25) and down on the day; sell the
next ASX day at 10:15, 12:00 or 16:25. Optional hedge: sell a beta-matched amount of MES (S&P micro futures) at the
same minute and buy it back with the SPI, so only the ASX's own snap-back is left. Optional gate: only when the ASX
volatility index (XVI, Yahoo ^AXVI; ^VIX on days XVI was missing) is stretched above its 10-day average.
24 versions + 3 "every day" baselines. Contract SPI AP (A$25/pt, 2.24 pts) plus MES 0.75 pts x beta when hedged.

## Result: DEAD at the first screen
- The p1 pick (IBS < 0.25, hold to 16:25 next day, hedged, no gate): real-cost Sharpe p1 0.09, p2 0.06, p3 0.27
  (all 0.09) - far under the 0.3 screen. About A$390 a year on 1 AP (A$12 a trade); the mini SPI loses (-A$77 a year).
  Bad fills or 2x costs turn it negative. Without the best 1% of trades it loses A$23,400.
- Only 3 of 24 versions were positive in p1. Unhedged versions made money in 2021-2025 but lost clearly in p1
  (2013-2021) - almost half of their ups and downs are just the US night (R-squared 0.46 on the ES move).
- The hedge removes the US beta but leaves only ~6 bp a trade before costs - less than the two legs' cost.
- The XVI gate leaves too few trades (8-20 per period) and did not help in p1.
- The every-day baselines (buy 16:25, sell next day) lose in every period: costs.
- Strict and TradingView-way fills are the same here (time exits only). Random walk: no edge (mean Sharpe 0.10).

## How the user would place it
By hand at 16:25 Sydney (SPI and MES on Globex), exit next morning or afternoon. Not worth doing on this evidence.
No candidate.pine (it did not pass the first screen).
