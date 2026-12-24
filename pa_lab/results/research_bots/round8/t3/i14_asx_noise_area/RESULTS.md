# Idea 14 - ASX day-session noise area + early bird: plain-words result (R8-T3, 2026-12-24)

Full tables: RESULTS_tables.md (scripts/research_bots/round8/t3/r8t3_run14.py); all versions: all_versions.csv.

## What was tested
- D7 noise area (16 versions): anchor at the 10:10 SPI price; every half hour 10:30-15:30, go long if price is above
  the band "normal move for this time of day" (1.0 or 1.5 x the average of the last 14 or 20 days), short below it;
  exit when price comes back inside the band, else flat at 16:05 or 16:25; both sides, or only in the direction of the
  overnight gap. The same logic as the lab's Nasdaq noise area that the user likes.
- G5 early bird (6 versions, the baseline): buy at 10:10 or 10:30, sell at 15:30, 16:05 or 16:30, every day.
Contract SPI AP (A$25/pt, 2.24 pts a round trip); mini 3.2 pts.

## Result: both DEAD at the first screen
- D7 pick (1.5 x band, 14 days, out 16:25, with the gap only): real-cost Sharpe p1 -0.29, p2 -0.46, p3 -1.79.
  All 16 versions lost money in every period. Before costs the best versions made ~1-2.6 bp a trade in 2013-2024
  (about 1 SPI point a trade) - against a 2.24-point AP cost (3.2 on the mini). The ASX simply does not trend enough
  inside the day to pay for the SPI's cost, and in p3 even the gross result is negative. Win rate 30%, losing runs of
  38 trades. The "with the gap" filter removed trades that lost too, but what remained still lost.
- G5 early bird: no edge at all before costs (0.04 points a trade); after costs -0.7 Sharpe in p1, all 6 versions
  negative in every period. It confirms the papers' warning that the ASX has little intraday momentum.
- Market orders only: strict and TradingView way are the same. Random walk: no edge (mean Sharpe -0.13).

## How the user would place it
By hand with alerts every half hour 10:30-15:30 Sydney. Not worth doing: costs are larger than the move.
No candidate.pine (it did not pass the first screen).
