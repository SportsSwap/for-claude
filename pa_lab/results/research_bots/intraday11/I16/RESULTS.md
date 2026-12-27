# I16 Pre-open box breakout - RESULTS (2026-12-28)

**FAILED - first screen (2013-21 robust Sharpe -0.02, needs 0.30), luck test**

## In plain words
- Rule: take the high and low of 09:00-09:30. The first 5-minute candle that closes outside decides the trade. Stop at the other side.
- **On the years the research run never saw (Dec 2012 - Apr 2019), as sent, it made about nothing:** Sharpe -0.03, $64 a year,
  $0.29 a trade over 1,432 trades. One extra tick of slippage a side turns that into a clear loss. 0 of 6 versions had a
  positive Sharpe there.
- On the years the run picked it on (May 2019 - Dec 2025) it looks good: Sharpe 1.09, $3,959 a year.
- 2020 lost $1,775. 2022-2025 made $25,787 of the $26,826 total. So this is a recent-years result, not a steady one.
- Pick (chosen on 2013-Sep 2021): 5-minute closes with a 5R target. Its 2013-21 score is -0.02, so it fails the first screen.
- It trades almost every day (about 237 trades a year), so costs matter a lot: 1.12 points a trade ate the whole 2013-19 profit.

## As sent: I16 5m 3R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | -0.03 | -0.03 | $64 | $64 | $0.29 | 1432 | 32% |
| Seen by the run: May 2019 - Dec 2025 | 1.09 | 1.09 | $3,959 | $3,959 | $15.83 | 1669 | 35% |
| p1: Dec 2012 - Sep 2021 | -0.02 | -0.02 | $30 | $30 | $0.13 | 2037 | 32% |
| p2: Oct 2021 - Jul 2024 | 1.5 | 1.5 | $4,795 | $4,795 | $19.14 | 710 | 35% |
| p3: Aug 2024 - Dec 2025 | 2.01 | 2.01 | $9,149 | $9,149 | $36.65 | 354 | 39% |
| Whole span | 0.66 | 0.66 | $2,050 | $2,050 | $8.65 | 3101 | 34% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $1,604 | $4,294 | $4,294 |
| Worst month | -$565 | -$1,761 | -$1,761 |
| Longest losing streak | 15 | 17 | 17 |
| Total $ | $410 | $26,415 | $26,826 |
| Total $ without the best 1% of trades | -$3,109 | $12,531 | $4,480 |
| Buys: $ (a trade) | -$35 (-$0.05) | $10,885 ($12.85) | $10,851 ($6.73) |
| Sells: $ (a trade) | $445 ($0.67) | $15,530 ($18.89) | $15,975 ($10.74) |

Dollars per year: 2013 -$322, 2014 $147, 2015 -$738, 2016 $277, 2017 $5, 2018 $614, 2019 $1,148, 2020 -$1,775, 2021 $1,686, 2022 $6,317, 2023 $4,199, 2024 $7,514, 2025 $7,756.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.75 | 0.56 | 1.67 | 2.13 | 1.06 | $2,582 |
| Real MNQ, 1.12 points | -0.03 | -0.02 | 1.5 | 2.01 | 0.66 | $2,051 |
| The sender's ~2 points | -0.64 | -0.49 | 1.37 | 1.92 | 0.34 | $1,633 |
| 2x real cost | -0.81 | -0.61 | 1.33 | 1.89 | 0.25 | $1,520 |
| +1 tick a side on stop / market orders | -0.34 | -0.26 | 1.43 | 1.96 | 0.49 | $1,836 |
| +2 ticks a side (bad fills) | -0.65 | -0.5 | 1.36 | 1.91 | 0.33 | $1,623 |
| 0.005% | 0.58 | 0.41 | 1.56 | 2.02 | 0.93 |  |
| 0.02% | 0.08 | -0.03 | 1.23 | 1.67 | 0.54 |  |

1 NNQ: $152 a year. Held 49 minutes in the median, 124 on average. Targets hit 605 times. Median entry 09:35 New York; in Sydney 50% of entries come 22:00-24:00, 50% 00:00-03:00, 0% 03:00-08:00.

## Lab pick (chosen on p1 only): I16 5m 5R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | -0.03 | -0.03 | $128 | $128 | $0.57 | 1432 | 29% |
| Seen by the run: May 2019 - Dec 2025 | 1.13 | 1.13 | $4,404 | $4,404 | $17.60 | 1669 | 32% |
| p1: Dec 2012 - Sep 2021 | 0.01 | 0.01 | $137 | $137 | $0.59 | 2037 | 29% |
| p2: Oct 2021 - Jul 2024 | 1.66 | 1.66 | $6,038 | $6,038 | $24.10 | 710 | 33% |
| p3: Aug 2024 - Dec 2025 | 1.58 | 1.58 | $8,382 | $8,382 | $33.58 | 354 | 35% |
| Whole span | 0.69 | 0.69 | $2,308 | $2,308 | $9.74 | 3101 | 31% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $1,942 | $4,277 | $4,277 |
| Worst month | -$542 | -$1,722 | -$1,722 |
| Longest losing streak | 17 | 17 | 17 |
| Total $ | $820 | $29,382 | $30,202 |
| Total $ without the best 1% of trades | -$3,436 | $11,587 | $1,550 |
| Buys: $ (a trade) | -$104 (-$0.14) | $15,230 ($17.98) | $15,126 ($9.38) |
| Sells: $ (a trade) | $924 ($1.39) | $14,152 ($17.22) | $15,076 ($10.13) |

Dollars per year: 2013 -$519, 2014 $100, 2015 -$814, 2016 $286, 2017 -$271, 2018 $1,209, 2019 $1,673, 2020 -$2,002, 2021 $2,617, 2022 $9,104, 2023 $4,525, 2024 $4,813, 2025 $9,481.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.68 | 0.55 | 1.81 | 1.69 | 1.05 | $2,840 |
| Real MNQ, 1.12 points | -0.03 | 0.01 | 1.66 | 1.58 | 0.69 | $2,309 |
| The sender's ~2 points | -0.59 | -0.41 | 1.54 | 1.5 | 0.4 | $1,891 |
| 2x real cost | -0.74 | -0.53 | 1.51 | 1.48 | 0.32 | $1,778 |
| +1 tick a side on stop / market orders | -0.34 | -0.22 | 1.6 | 1.54 | 0.53 | $2,080 |
| +2 ticks a side (bad fills) | -0.64 | -0.45 | 1.53 | 1.49 | 0.37 | $1,852 |
| 0.005% | 0.52 | 0.41 | 1.72 | 1.59 | 0.93 |  |
| 0.02% | 0.07 | 0.01 | 1.43 | 1.29 | 0.58 |  |

1 NNQ: $177 a year. Held 69 minutes in the median, 155 on average. Targets hit 226 times. Median entry 09:35 New York; in Sydney 50% of entries come 22:00-24:00, 50% 00:00-03:00, 0% 03:00-08:00.

## What the 09:25 filter removes (I16 5m 3R without the filter, split when the signal comes)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | agrees | 793 | $0.82 | -0.044 | $649 | 0.06 | 0.7054 |
|  | disagrees | 633 | -$0.28 | 0.007 | -$176 | -0.1 |  |
|  | no direction or data | 6 | -$10.48 | -0.552 | -$63 | -0.3 |  |
| Seen by the run: May 2019 - Dec 2025 | agrees | 937 | $27.93 | 0.181 | $26,170 | 1.38 | 0.0306 |
|  | disagrees | 732 | $0.33 | 0.031 | $245 | 0.01 |  |
| p1: Dec 2012 - Sep 2021 | agrees | 1115 | $0.85 | -0.029 | $951 | 0.04 | 0.6825 |
|  | disagrees | 916 | -$0.68 | 0.01 | -$625 | -0.08 |  |
|  | no direction or data | 6 | -$10.48 | -0.552 | -$63 | -0.25 |  |
| p2: Oct 2021 - Jul 2024 | agrees | 406 | $31.62 | 0.245 | $12,839 | 1.83 | 0.0464 |
|  | disagrees | 304 | $2.46 | 0.029 | $749 | 0.13 |  |
| p3: Aug 2024 - Dec 2025 | agrees | 209 | $62.34 | 0.317 | $13,029 | 2.36 | 0.0856 |
|  | disagrees | 145 | -$0.37 | 0.064 | -$54 | -0.17 |  |

## What the 09:25 filter removes (I16 5m 5R without the filter, split when the signal comes)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | agrees | 793 | $1.20 | -0.062 | $951 | 0.04 | 0.7838 |
|  | disagrees | 633 | -$0.11 | 0.023 | -$68 | -0.08 |  |
|  | no direction or data | 6 | -$10.48 | -0.552 | -$63 | -0.3 |  |
| Seen by the run: May 2019 - Dec 2025 | agrees | 937 | $32.56 | 0.226 | $30,508 | 1.45 | 0.0091 |
|  | disagrees | 732 | -$1.54 | 0.011 | -$1,126 | -0.07 |  |
| p1: Dec 2012 - Sep 2021 | agrees | 1115 | $1.78 | -0.029 | $1,985 | 0.11 | 0.6727 |
|  | disagrees | 916 | -$0.78 | 0.013 | -$716 | -0.1 |  |
|  | no direction or data | 6 | -$10.48 | -0.552 | -$63 | -0.25 |  |
| p2: Oct 2021 - Jul 2024 | agrees | 406 | $39.49 | 0.323 | $16,033 | 1.98 | 0.0321 |
|  | disagrees | 304 | $3.54 | 0.046 | $1,076 | 0.15 |  |
| p3: Aug 2024 - Dec 2025 | agrees | 209 | $64.31 | 0.305 | $13,441 | 2.01 | 0.0531 |
|  | disagrees | 145 | -$10.72 | -0.024 | -$1,554 | -0.6 |  |

## How much hangs on the exact minute (report only, strict)
| I16 5m 3R (as sent) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | -0.03 | 1.09 | -0.02 | 1.5 | 2.01 | 0.66 | $2,050 |
| fill 1 minute late | -0.49 | 1.04 | -0.43 | 1.6 | 2.05 | 0.46 | $1,869 |
| box 5 min early (08:55-09:24) | -0.27 | 0.93 | -0.23 | 1.34 | 1.82 | 0.48 | $1,718 |
| box 5 min late (09:05-09:34, watch from 09:35) | -0.67 | 0.6 | -0.45 | 1.05 | 0.74 | 0.12 | $1,010 |
| candles start 1 min later | -0.14 | 0.85 | -0.06 | 1.19 | 1.45 | 0.47 | $1,527 |
| candles start 2 min later | -0.33 | 0.64 | -0.3 | 0.88 | 1.56 | 0.27 | $1,191 |
| candles start 3 min later | -0.59 | 0.66 | -0.46 | 1.04 | 1.39 | 0.19 | $1,134 |
| candles start 4 min later | -0.06 | 0.65 | -0.12 | 1.03 | 1.32 | 0.37 | $1,344 |
| +1 tick slippage a side | -0.34 | 1.01 | -0.26 | 1.43 | 1.96 | 0.49 | $1,836 |
| +2 ticks slippage a side | -0.65 | 0.93 | -0.5 | 1.36 | 1.91 | 0.33 | $1,622 |

| I16 5m 5R (pick) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | -0.03 | 1.13 | 0.01 | 1.66 | 1.58 | 0.69 | $2,308 |
| fill 1 minute late | -0.26 | 1.21 | -0.21 | 1.77 | 2.03 | 0.66 | $2,581 |
| box 5 min early (08:55-09:24) | -0.07 | 1.0 | -0.06 | 1.51 | 1.54 | 0.6 | $2,098 |
| box 5 min late (09:05-09:34, watch from 09:35) | -0.33 | 0.63 | -0.26 | 1.16 | 0.7 | 0.26 | $1,202 |
| candles start 1 min later | -0.09 | 1.1 | 0.03 | 1.49 | 1.65 | 0.64 | $2,230 |
| candles start 2 min later | -0.13 | 0.76 | -0.12 | 1.02 | 1.51 | 0.42 | $1,674 |
| candles start 3 min later | -0.21 | 0.87 | -0.15 | 1.21 | 1.54 | 0.46 | $1,849 |
| candles start 4 min later | 0.13 | 0.84 | 0.11 | 1.29 | 1.13 | 0.56 | $1,767 |
| +1 tick slippage a side | -0.34 | 1.05 | -0.22 | 1.6 | 1.54 | 0.53 | $2,080 |
| +2 ticks slippage a side | -0.64 | 0.98 | -0.45 | 1.53 | 1.49 | 0.37 | $1,852 |

On 5-minute candles (as a 5-minute TradingView chart sees it), Sharpe unseen / seen / whole: as sent -0.03 / 1.1 / 0.66; pick -0.03 / 1.13 / 0.69.

## All 6 versions (strict; the TradingView way is in versions.csv)
| Version | p1 robust | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|---|
| I16 5m 2R | -0.26 | -0.64 | 0.85 | -0.36 | 1.21 | 1.34 | 0.29 | $1,096 |
| I16 5m 3R (as sent) | -0.14 | -0.03 | 1.09 | -0.02 | 1.5 | 2.01 | 0.66 | $2,050 |
| I16 5m 5R **pick** | -0.02 | -0.03 | 1.13 | 0.01 | 1.66 | 1.58 | 0.69 | $2,308 |
| I16 15m 2R | -0.32 | -0.74 | 0.83 | -0.4 | 1.2 | 1.29 | 0.23 | $1,222 |
| I16 15m 3R | -0.17 | -0.32 | 0.79 | -0.21 | 1.27 | 1.12 | 0.36 | $1,431 |
| I16 15m 5R | -0.08 | -0.14 | 0.83 | -0.05 | 1.28 | 1.01 | 0.44 | $1,629 |

Positive versions (Sharpe above 0): U 0/6, seen 6/6, p1 1/6, p2 6/6, p3 6/6, all 6/6.

## Pass bar (on the pick)
| Check | Strict | TradingView way |
|---|---|---|
| p1 robust >= 0.3 | FAIL | FAIL |
| p2 Sharpe >= 0.5 | pass | pass |
| p3 Sharpe >= 0.5 | pass | pass |
| positive at 0.02% cost | pass | pass |
| 30+ trades in each period | pass | pass |
| luck: family-wise p <= 0.05 | FAIL | FAIL |
| made money over the whole span | pass | pass |

## Luck tests (strict)
| Test (1,000 shuffles) | As sent | Pick |
|---|---|---|
| Slot shuffle, whole span: single p | 0.001 | 0.002 |
| ... family-wise over this rule's 6 versions | 0.002 | 0.002 |
| ... family-wise over the 33 versions of I16, M01, I17, I01 | 0.016 | 0.01 |
| ... family-wise over all 82 versions of the 11 rules (500 draws) | 0.1038 | 0.0719 |
| ... unseen years only, single p | 0.049 | 0.0739 |
| ... seen years only, single p | 0.004 | 0.003 |
| Median Sharpe on shuffled markets | -0.35 | -0.31 |
| t-test on R: t, p, p x 177 versions | 1.73, 0.0844, 1.00 | 1.73, 0.0844, 1.00 |
| Average R before costs: unseen / seen | 0.096 / 0.144 | 0.094 / 0.161 |
| Deflated Sharpe over 288,877 lab trials (needs 0.95) | 0.0757 | 0.0865 |
| Worst drop if the trades came in another order (10,000): middle / 1 in 20 | $4,080 / $6,343 | $4,429 / $6,853 |

Random walk (6 runs of 13 years, as sent): average Sharpe -0.1 before costs, -0.57 after - no edge, as it should be.

## Benchmarks (1 MNQ)
|  | Unseen: Sharpe, $ a year | Seen | p1 | p2 | p3 | Whole | Worst drop |
|---|---|---|---|---|---|---|---|
| holding 1 MNQ | 1.03, $1,448 | 0.86, $5,237 | 1.07, $2,616 | 0.53, $3,286 | 0.96, $8,326 | 0.91, $3,380 | $11,785 |
| long every 09:30-16:00 session | -0.05, -$63 | 0.55, $1,793 | 0.23, $566 | 0.56, $2,270 | 0.19, $91 | 0.31, $884 | $8,540 |
| #54 (4-hour momentum, holds for weeks) | 0.5, $454 | 1.1, $4,285 | 0.89, $1,726 | 0.75, $3,258 | 1.01, $4,954 | 0.86, $2,408 | $5,940 |

## Data and checks
- Dukascopy Nasdaq-100 CFD minutes to 31 Dec 2025; 2026 never read. 3,169 of 3,290 trading days kept (27 half days);
  121 dropped for missing minutes, most of them the Feb-May 2013 hole and Oct 2013. I16 / M01 / I17 also have no trades before late 2013: no pre-open minutes in 2012 and patchy ones in 2013.
- Oct 2013 - Mar 2014 days miss 14:15-14:34 (price held flat there).
- A second, separately written plain-loop program re-made all 3,101 as-sent trades from the raw minutes: every side, fill and exit matched.
- The script (candidate.pine) was never compiled or run on TradingView. Its logic was copied line by line into a second program and run
  on 5-minute candles: 3,101 trades against the lab's 3,101 as sent, 3,101 against 3,101 for the pick, total points within
  2 points.
- Prices are a CFD, not MNQ itself: fills in the first minutes after 09:30 can differ on the real contract.
