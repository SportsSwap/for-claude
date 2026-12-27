# I01 Friday opening-range breakout - RESULTS (2026-12-28)

**FAILED - first screen (2013-21 robust Sharpe 0.21, needs 0.30), Aug 2024-Dec 2025, positive at 0.02% cost, luck test**

## In plain words
- Rule: on Fridays, buy a break above or sell a break below the 09:30-10:00 range. Stop 1 range width away, out at 16:00.
- **On the unseen years (Dec 2012 - Apr 2019), as sent, it made a little:** Sharpe 0.23, $147 a year, $3.16 a trade over 297 Fridays.
  Two extra ticks a side bring it to zero. Seen years: 0.68, $1,449 a year.
- **Is Friday special? Somewhat.** On the unseen years Friday was the only weekday that made money (Mon -$235, Tue -$327, Wed -$69,
  Thu -$236 a year). A random weekday each week does as well 4% of the time there, 14% on the seen years, 3% over the whole span.
  With 5 weekdays to choose from that is a hint, not proof.
- Since May 2019 the every-day version made more dollars ($3,449 a year, Sharpe 0.72) than Fridays alone, but lost $720 a year before.
- Pick (chosen on 2013-Sep 2021): 60-minute range, stop 1.5 widths. It did well on the unseen years (0.80, $352 a year) and then stopped
  working: seen years 0.04, and -$776 a year after Aug 2024. Its 2013-21 score of 0.21 fails the first screen.
- The as-sent version is steadier than the pick (0.09 / 1.14 / 1.07) but was weak in 2013-21.

## As sent: I01 30m stop1x
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.23 | 0.23 | $147 | $147 | $3.16 | 297 | 45% |
| Seen by the run: May 2019 - Dec 2025 | 0.68 | 0.68 | $1,449 | $1,449 | $28.95 | 334 | 51% |
| p1: Dec 2012 - Sep 2021 | 0.09 | 0.09 | $75 | $75 | $1.59 | 416 | 46% |
| p2: Oct 2021 - Jul 2024 | 1.14 | 1.14 | $2,083 | $2,083 | $41.27 | 143 | 54% |
| p3: Aug 2024 - Dec 2025 | 1.07 | 1.07 | $2,851 | $2,851 | $56.16 | 72 | 50% |
| Whole span | 0.5 | 0.5 | $811 | $811 | $16.81 | 631 | 48% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $566 | $2,729 | $2,729 |
| Worst month | -$345 | -$1,324 | -$1,324 |
| Longest losing streak | 11 | 6 | 11 |
| Total $ | $940 | $9,668 | $10,608 |
| Total $ without the best 1% of trades | $82 | $5,650 | $4,494 |
| Buys: $ (a trade) | $514 ($3.45) | $5,110 ($28.87) | $5,624 ($17.25) |
| Sells: $ (a trade) | $426 ($2.88) | $4,558 ($29.03) | $4,984 ($16.34) |

Dollars per year: 2012 -$21, 2013 -$194, 2014 $16, 2015 $213, 2016 $111, 2017 -$88, 2018 $1,002, 2019 $186, 2020 -$441, 2021 -$126, 2022 $3,612, 2023 $759, 2024 $1,835, 2025 $3,745.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.51 | 0.3 | 1.2 | 1.12 | 0.65 | $919 |
| Real MNQ, 1.12 points | 0.23 | 0.09 | 1.14 | 1.07 | 0.5 | $811 |
| The sender's ~2 points | 0.01 | -0.08 | 1.1 | 1.04 | 0.38 | $726 |
| 2x real cost | -0.04 | -0.13 | 1.09 | 1.03 | 0.35 | $703 |
| +1 tick a side on stop / market orders | 0.11 | -0.01 | 1.12 | 1.05 | 0.43 | $763 |
| +2 ticks a side (bad fills) | -0.02 | -0.1 | 1.09 | 1.04 | 0.37 | $715 |
| 0.005% | 0.45 | 0.25 | 1.17 | 1.08 | 0.6 |  |
| 0.02% | 0.28 | 0.09 | 1.05 | 0.95 | 0.46 |  |

1 NNQ: $70 a year. Held 333 minutes in the median, 259 on average. Targets hit 0 times. Median entry 10:05 New York; in Sydney 0% of entries come 22:00-24:00, 96% 00:00-03:00, 4% 03:00-08:00.

## Lab pick (chosen on p1 only): I01 60m stop1.5x
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.8 | 0.8 | $352 | $352 | $8.02 | 281 | 55% |
| Seen by the run: May 2019 - Dec 2025 | 0.04 | 0.04 | $202 | $202 | $4.25 | 317 | 54% |
| p1: Dec 2012 - Sep 2021 | 0.21 | 0.21 | $52 | $52 | $1.16 | 395 | 54% |
| p2: Oct 2021 - Jul 2024 | 0.91 | 0.91 | $1,498 | $1,498 | $30.98 | 137 | 61% |
| p3: Aug 2024 - Dec 2025 | -0.37 | -0.37 | -$776 | -$776 | -$16.68 | 66 | 47% |
| Whole span | 0.32 | 0.32 | $275 | $275 | $6.02 | 598 | 55% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $474 | $3,616 | $3,616 |
| Worst month | -$321 | -$1,559 | -$1,559 |
| Longest losing streak | 6 | 6 | 6 |
| Total $ | $2,254 | $1,347 | $3,601 |
| Total $ without the best 1% of trades | $1,396 | -$2,334 | -$1,427 |
| Buys: $ (a trade) | $1,019 ($6.75) | $2,552 ($15.56) | $3,571 ($11.34) |
| Sells: $ (a trade) | $1,235 ($9.50) | -$1,205 (-$7.88) | $30 ($0.11) |

Dollars per year: 2012 -$43, 2013 -$110, 2014 $43, 2015 $770, 2016 $257, 2017 $490, 2018 $566, 2019 -$117, 2020 -$1,337, 2021 $11, 2022 $3,484, 2023 $481, 2024 -$97, 2025 -$796.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 1.06 | 0.4 | 0.97 | -0.32 | 0.46 | $378 |
| Real MNQ, 1.12 points | 0.8 | 0.21 | 0.91 | -0.37 | 0.32 | $275 |
| The sender's ~2 points | 0.59 | 0.06 | 0.86 | -0.4 | 0.21 | $195 |
| 2x real cost | 0.53 | 0.02 | 0.85 | -0.41 | 0.18 | $173 |
| +1 tick a side on stop / market orders | 0.68 | 0.12 | 0.88 | -0.39 | 0.26 | $230 |
| +2 ticks a side (bad fills) | 0.56 | 0.04 | 0.85 | -0.41 | 0.2 | $184 |
| 0.005% | 1.01 | 0.35 | 0.93 | -0.37 | 0.42 |  |
| 0.02% | 0.84 | 0.21 | 0.82 | -0.49 | 0.29 |  |

1 NNQ: $17 a year. Held 308 minutes in the median, 277 on average. Targets hit 0 times. Median entry 10:47 New York; in Sydney 0% of entries come 22:00-24:00, 80% 00:00-03:00, 20% 03:00-08:00.

## Is Friday special? The same rule on every weekday (I01 30m stop1x)
| Day | Sharpe unseen | $ a year unseen | Sharpe seen | $ a year seen | p1 | p2 | p3 | Whole | $ a year whole |
|---|---|---|---|---|---|---|---|---|---|
| Mon | -0.71 | -$235 | -0.01 | -$102 | -0.32 | -0.31 | 0.03 | -0.28 | -$167 |
| Tue | -1.0 | -$327 | 0.52 | $897 | -0.68 | 1.02 | 0.85 | -0.07 | $297 |
| Wed | -0.16 | -$69 | 0.12 | $359 | -0.03 | -0.11 | 0.28 | 0.01 | $150 |
| Thu | -0.54 | -$236 | 0.28 | $846 | -0.69 | 0.92 | 0.77 | -0.03 | $316 |
| Fri | 0.23 | $147 | 0.68 | $1,449 | 0.09 | 1.14 | 1.07 | 0.5 | $811 |
| every day | -0.93 | -$720 | 0.72 | $3,449 | -0.72 | 1.33 | 1.24 | 0.08 | $1,406 |

Chance that one random weekday per week does as well (10,000 draws): U 0.0385, seen 0.1412, p1 0.0905, p2 0.1457, p3 0.2056, all 0.0265.

## Is Friday special? The same rule on every weekday (I01 60m stop1.5x)
| Day | Sharpe unseen | $ a year unseen | Sharpe seen | $ a year seen | p1 | p2 | p3 | Whole | $ a year whole |
|---|---|---|---|---|---|---|---|---|---|
| Mon | -0.06 | $17 | 0.22 | $115 | 0.12 | 0.35 | -0.72 | 0.11 | $67 |
| Tue | -0.62 | -$169 | 0.43 | $693 | -0.48 | 0.8 | 0.91 | 0.01 | $270 |
| Wed | -0.46 | -$201 | 0.01 | $140 | -0.31 | -0.11 | 0.16 | -0.17 | -$27 |
| Thu | -0.88 | -$429 | 0.0 | $296 | -0.96 | 0.9 | 0.06 | -0.33 | -$59 |
| Fri | 0.8 | $352 | 0.04 | $202 | 0.21 | 0.91 | -0.37 | 0.32 | $275 |
| every day | -0.58 | -$430 | 0.28 | $1,445 | -0.67 | 1.31 | 0.16 | -0.05 | $526 |

Chance that one random weekday per week does as well (10,000 draws): U 0.0013, seen 0.6025, p1 0.0516, p2 0.2826, p3 0.6721, all 0.0795.

## How much hangs on the exact minute (report only, strict)
| I01 30m stop1x (as sent) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.23 | 0.68 | 0.09 | 1.14 | 1.07 | 0.5 | $811 |
| range 1 min shorter | 0.13 | 0.54 | -0.03 | 0.94 | 1.12 | 0.38 | $694 |
| range 1 min longer | 0.28 | 0.57 | 0.11 | 0.93 | 1.1 | 0.45 | $709 |
| orders 1 min late | 0.21 | 0.62 | 0.1 | 1.07 | 0.84 | 0.45 | $722 |
| +1 tick slippage a side | 0.11 | 0.65 | -0.01 | 1.12 | 1.05 | 0.43 | $763 |
| +2 ticks slippage a side | -0.02 | 0.62 | -0.1 | 1.09 | 1.04 | 0.37 | $714 |

| I01 60m stop1.5x (pick) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.8 | 0.04 | 0.21 | 0.91 | -0.37 | 0.32 | $275 |
| range 1 min shorter | 0.75 | -0.01 | 0.14 | 0.83 | -0.28 | 0.27 | $231 |
| range 1 min longer | 0.75 | 0.14 | 0.17 | 0.97 | 0.09 | 0.37 | $397 |
| orders 1 min late | 0.77 | 0.18 | 0.19 | 1.01 | 0.13 | 0.4 | $428 |
| +1 tick slippage a side | 0.68 | 0.01 | 0.12 | 0.88 | -0.39 | 0.26 | $230 |
| +2 ticks slippage a side | 0.56 | -0.02 | 0.04 | 0.85 | -0.41 | 0.2 | $184 |

On 5-minute candles (as a 5-minute TradingView chart sees it), Sharpe unseen / seen / whole: as sent 0.23 / 0.69 / 0.51; pick 0.8 / 0.05 / 0.33.

## All 9 versions (strict; the TradingView way is in versions.csv)
| Version | p1 robust | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|---|
| I01 15m stop0.5x | -0.19 | -0.04 | 0.54 | -0.14 | 0.91 | 1.01 | 0.3 | $474 |
| I01 15m stop1x | -0.12 | -0.26 | 0.52 | -0.15 | 0.63 | 1.08 | 0.21 | $541 |
| I01 15m stop1.5x | -0.12 | -0.49 | 0.66 | -0.27 | 0.88 | 1.29 | 0.21 | $645 |
| I01 30m stop0.5x | -0.04 | -0.06 | 0.41 | -0.28 | 0.89 | 1.0 | 0.22 | $411 |
| I01 30m stop1x (as sent) | 0.02 | 0.23 | 0.68 | 0.09 | 1.14 | 1.07 | 0.5 | $811 |
| I01 30m stop1.5x | 0.02 | 0.18 | 0.83 | 0.05 | 1.61 | 0.89 | 0.57 | $998 |
| I01 60m stop0.5x | 0.09 | 0.5 | 0.27 | 0.16 | 1.14 | -0.61 | 0.36 | $334 |
| I01 60m stop1x | 0.21 | 0.96 | 0.21 | 0.38 | 0.97 | -0.02 | 0.5 | $452 |
| I01 60m stop1.5x **pick** | 0.21 | 0.8 | 0.04 | 0.21 | 0.91 | -0.37 | 0.32 | $275 |

Positive versions (Sharpe above 0): U 5/9, seen 9/9, p1 5/9, p2 9/9, p3 6/9, all 9/9.

## Pass bar (on the pick)
| Check | Strict | TradingView way |
|---|---|---|
| p1 robust >= 0.3 | FAIL | FAIL |
| p2 Sharpe >= 0.5 | pass | pass |
| p3 Sharpe >= 0.5 | FAIL | FAIL |
| positive at 0.02% cost | FAIL | FAIL |
| 30+ trades in each period | pass | pass |
| luck: family-wise p <= 0.05 | FAIL | FAIL |
| made money over the whole span | pass | pass |

## Luck tests (strict)
| Test (1,000 shuffles) | As sent | Pick |
|---|---|---|
| Slot shuffle, whole span: single p | 0.012 | 0.0569 |
| ... family-wise over this rule's 9 versions | 0.048 | 0.1698 |
| ... family-wise over the 33 versions of I16, M01, I17, I01 | 0.0859 | 0.3037 |
| ... family-wise over all 82 versions of the 11 rules (500 draws) | 0.4012 | 0.8323 |
| ... unseen years only, single p | 0.1329 | 0.005 |
| ... seen years only, single p | 0.036 | 0.4116 |
| Median Sharpe on shuffled markets | -0.11 | -0.12 |
| t-test on R: t, p, p x 177 versions | 2.49, 0.0130, 1.00 | 1.81, 0.0709, 1.00 |
| Average R before costs: unseen / seen | 0.071 / 0.244 | 0.096 / 0.045 |
| Deflated Sharpe over 288,877 lab trials (needs 0.95) | 0.0233 | 0.0055 |
| Worst drop if the trades came in another order (10,000): middle / 1 in 20 | $2,602 / $4,140 | $3,711 / $5,842 |

Random walk (6 runs of 13 years, as sent): average Sharpe 0.06 before costs, -0.13 after - no edge, as it should be.

## Benchmarks (1 MNQ)
|  | Unseen: Sharpe, $ a year | Seen | p1 | p2 | p3 | Whole | Worst drop |
|---|---|---|---|---|---|---|---|
| holding 1 MNQ | 1.03, $1,448 | 0.86, $5,237 | 1.07, $2,616 | 0.53, $3,286 | 0.96, $8,326 | 0.91, $3,380 | $11,785 |
| long every 09:30-16:00 session | -0.05, -$63 | 0.55, $1,793 | 0.23, $566 | 0.56, $2,270 | 0.19, $91 | 0.31, $884 | $8,540 |
| #54 (4-hour momentum, holds for weeks) | 0.5, $454 | 1.1, $4,285 | 0.89, $1,726 | 0.75, $3,258 | 1.01, $4,954 | 0.86, $2,408 | $5,940 |

## Data and checks
- Dukascopy Nasdaq-100 CFD minutes to 31 Dec 2025; 2026 never read. 3,169 of 3,290 trading days kept (27 half days);
  121 dropped for missing minutes, most of them the Feb-May 2013 hole and Oct 2013. No pre-open minutes are needed.
- Oct 2013 - Mar 2014 days miss 14:15-14:34 (price held flat there).
- A second, separately written plain-loop program re-made all 631 as-sent trades from the raw minutes: every side, fill and exit matched.
- The script (candidate.pine) was never compiled or run on TradingView. Its logic was copied line by line into a second program and run
  on 5-minute candles: 631 trades against the lab's 631 as sent, 598 against 598 for the pick, total points within
  10 points.
- Prices are a CFD, not MNQ itself: fills in the first minutes after 09:30 can differ on the real contract.
