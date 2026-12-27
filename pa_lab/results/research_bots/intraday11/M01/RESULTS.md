# M01 Pre-open box breakout + 09:25 filter - RESULTS (2026-12-28)

**FAILED - first screen (2013-21 robust Sharpe 0.14, needs 0.30)**

## In plain words
- Rule: I16 (the 09:00-09:30 box breakout), but only when the 09:25-09:30 candle went the same way as the break.
- **This was the run's best rule (it claimed Sharpe 1.28). The claim is real for its own years:** at the run's ~2 point cost the
  lab gets 1.27 for May 2019 - Dec 2025 (1.38 at real MNQ cost, $3,922 a year).
- **On the years the run never saw (Dec 2012 - Apr 2019) it made about nothing:** Sharpe 0.06, $101 a year, $0.82 a trade over 793
  trades. One extra tick a side makes it a loss (Sharpe -0.17), two ticks -0.39.
- **The 09:25 filter did nothing on the unseen years.** Kept trades averaged -0.04R after costs and the ones it removed about 0.00R
  (disagreeing trades +0.01R); a random split does as well 71% of the time. On the seen years kept trades made $27.93 each,
  removed ones $0.33 (a random split does as well 3% of the time, before counting ~95 versions tried).
- By year: 2013-2021 together made $1,550 (Sharpe 0.08). 2022-2025 made $25,270 (Sharpe 2.06), 94% of all the money. Either the market
  changed around 2022, or the run found what happened to work in those years. The past cannot tell which; 2026 can.
- **It hangs on that one 5-minute candle.** Using the 09:20 candle for the filter drops the whole-span Sharpe from 0.87 to 0.29, the
  09:30 candle to 0.25. The box is less touchy: 5 minutes earlier 0.74, 5 minutes later 0.69. Filling 1 minute late: 0.69,
  and on the unseen years 0.06 becomes -0.39.
- Pick (chosen on 2013-Sep 2021): 15-minute closes, 5R target. Sharpe 0.22 / 2.00 / 1.88, but its 2013-21 score of 0.14 fails the first
  screen of 0.30. It holds up better to a 1-minute delay (0.95 against 0.92).
- It passes the shuffled-market test over the whole span (p about 0.004-0.008 over all 82 versions). That says the 2022-25 gains are
  not random noise in a market with no pattern. It does not undo the choice of the rule on those same years.

## As sent: M01 5m 3R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.06 | 0.06 | $101 | $101 | $0.82 | 793 | 32% |
| Seen by the run: May 2019 - Dec 2025 | 1.38 | 1.38 | $3,922 | $3,922 | $27.93 | 937 | 37% |
| p1: Dec 2012 - Sep 2021 | 0.04 | 0.04 | $108 | $108 | $0.85 | 1115 | 32% |
| p2: Oct 2021 - Jul 2024 | 1.83 | 1.83 | $4,531 | $4,531 | $31.62 | 406 | 38% |
| p3: Aug 2024 - Dec 2025 | 2.36 | 2.36 | $9,187 | $9,187 | $62.34 | 209 | 41% |
| Whole span | 0.87 | 0.87 | $2,050 | $2,050 | $15.50 | 1730 | 34% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $1,605 | $3,189 | $3,189 |
| Worst month | -$596 | -$1,913 | -$1,913 |
| Longest losing streak | 12 | 20 | 20 |
| Total $ | $649 | $26,170 | $26,819 |
| Total $ without the best 1% of trades | -$1,333 | $16,898 | $12,719 |
| Buys: $ (a trade) | $687 ($1.70) | $10,392 ($22.99) | $11,078 ($12.94) |
| Sells: $ (a trade) | -$38 (-$0.10) | $15,779 ($32.53) | $15,741 ($18.01) |

Dollars per year: 2013 -$195, 2014 -$119, 2015 -$599, 2016 $596, 2017 -$62, 2018 $461, 2019 $757, 2020 -$1,499, 2021 $2,211, 2022 $7,217, 2023 $3,007, 2024 $7,366, 2025 $7,680.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.61 | 0.47 | 1.96 | 2.44 | 1.16 | $2,347 |
| Real MNQ, 1.12 points | 0.06 | 0.04 | 1.83 | 2.36 | 0.87 | $2,051 |
| The sender's ~2 points | -0.38 | -0.29 | 1.73 | 2.29 | 0.65 | $1,817 |
| 2x real cost | -0.5 | -0.39 | 1.71 | 2.28 | 0.58 | $1,754 |
| +1 tick a side on stop / market orders | -0.17 | -0.13 | 1.78 | 2.33 | 0.75 | $1,931 |
| +2 ticks a side (bad fills) | -0.39 | -0.3 | 1.73 | 2.29 | 0.64 | $1,812 |
| 0.005% | 0.49 | 0.37 | 1.88 | 2.36 | 1.06 |  |
| 0.02% | 0.14 | 0.04 | 1.64 | 2.13 | 0.78 |  |

1 NNQ: $175 a year. Held 52 minutes in the median, 127 on average. Targets hit 341 times. Median entry 09:35 New York; in Sydney 50% of entries come 22:00-24:00, 50% 00:00-03:00, 0% 03:00-08:00.

## Lab pick (chosen on p1 only): M01 15m 5R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.25 | 0.25 | $238 | $238 | $2.05 | 745 | 32% |
| Seen by the run: May 2019 - Dec 2025 | 1.37 | 1.37 | $4,160 | $4,160 | $30.37 | 914 | 38% |
| p1: Dec 2012 - Sep 2021 | 0.22 | 0.22 | $254 | $254 | $2.09 | 1072 | 33% |
| p2: Oct 2021 - Jul 2024 | 2.0 | 2.0 | $5,423 | $5,423 | $39.40 | 390 | 41% |
| p3: Aug 2024 - Dec 2025 | 1.88 | 1.88 | $8,230 | $8,230 | $59.24 | 197 | 42% |
| Whole span | 0.92 | 0.92 | $2,238 | $2,238 | $17.65 | 1659 | 36% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $1,711 | $3,832 | $3,832 |
| Worst month | -$842 | -$1,521 | -$1,521 |
| Longest losing streak | 16 | 16 | 16 |
| Total $ | $1,529 | $27,756 | $29,285 |
| Total $ without the best 1% of trades | -$1,254 | $16,839 | $13,163 |
| Buys: $ (a trade) | $895 ($2.35) | $14,684 ($31.85) | $15,579 ($18.50) |
| Sells: $ (a trade) | $634 ($1.74) | $13,072 ($28.86) | $13,706 ($16.78) |

Dollars per year: 2013 -$409, 2014 $295, 2015 -$2, 2016 $775, 2017 -$947, 2018 $1,168, 2019 $585, 2020 -$1,011, 2021 $3,007, 2022 $9,102, 2023 $2,973, 2024 $4,980, 2025 $8,768.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.69 | 0.56 | 2.11 | 1.95 | 1.16 | $2,523 |
| Real MNQ, 1.12 points | 0.25 | 0.22 | 2.0 | 1.88 | 0.92 | $2,239 |
| The sender's ~2 points | -0.09 | -0.05 | 1.92 | 1.83 | 0.74 | $2,015 |
| 2x real cost | -0.18 | -0.13 | 1.9 | 1.81 | 0.69 | $1,955 |
| +1 tick a side on stop / market orders | 0.06 | 0.07 | 1.96 | 1.85 | 0.82 | $2,114 |
| +2 ticks a side (bad fills) | -0.13 | -0.09 | 1.91 | 1.82 | 0.71 | $1,991 |
| 0.005% | 0.6 | 0.47 | 2.04 | 1.88 | 1.08 |  |
| 0.02% | 0.32 | 0.21 | 1.84 | 1.69 | 0.85 |  |

1 NNQ: $195 a year. Held 162 minutes in the median, 194 on average. Targets hit 72 times. Median entry 09:45 New York; in Sydney 39% of entries come 22:00-24:00, 61% 00:00-03:00, 0% 03:00-08:00.

## What the 09:25 filter removes (M01 5m 3R without the filter, split when the signal comes)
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

## What the 09:25 filter removes (M01 15m 5R without the filter, split when the signal comes)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | agrees | 745 | $2.05 | -0.064 | $1,529 | 0.25 | 0.4561 |
|  | disagrees | 681 | -$1.83 | -0.071 | -$1,243 | -0.5 |  |
|  | no direction or data | 6 | -$12.08 | -0.478 | -$72 | -0.31 |  |
| Seen by the run: May 2019 - Dec 2025 | agrees | 914 | $30.37 | 0.18 | $27,756 | 1.37 | 0.0025 |
|  | disagrees | 755 | -$8.81 | -0.042 | -$6,653 | -0.37 |  |
| p1: Dec 2012 - Sep 2021 | agrees | 1072 | $2.09 | -0.049 | $2,246 | 0.22 | 0.5574 |
|  | disagrees | 959 | -$1.00 | -0.035 | -$957 | -0.32 |  |
|  | no direction or data | 6 | -$12.08 | -0.478 | -$72 | -0.26 |  |
| p2: Oct 2021 - Jul 2024 | agrees | 390 | $39.40 | 0.313 | $15,368 | 2.0 | 0.0008 |
|  | disagrees | 320 | -$6.39 | -0.088 | -$2,045 | -0.33 |  |
| p3: Aug 2024 - Dec 2025 | agrees | 197 | $59.24 | 0.236 | $11,671 | 1.88 | 0.0179 |
|  | disagrees | 157 | -$31.17 | -0.117 | -$4,894 | -1.5 |  |

## How much hangs on the exact minute (report only, strict)
| M01 5m 3R (as sent) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.06 | 1.38 | 0.04 | 1.83 | 2.36 | 0.87 | $2,050 |
| fill 1 minute late | -0.39 | 1.35 | -0.23 | 1.75 | 2.36 | 0.69 | $1,878 |
| box 5 min early (08:55-09:24) | -0.04 | 1.21 | -0.07 | 1.73 | 2.05 | 0.74 | $1,825 |
| box 5 min late (09:05-09:34, watch from 09:35) | -0.1 | 1.2 | 0.01 | 1.71 | 1.52 | 0.69 | $1,744 |
| candles start 1 min later | 0.09 | 1.24 | 0.17 | 1.48 | 2.1 | 0.79 | $1,792 |
| candles start 2 min later | 0.09 | 1.15 | 0.15 | 1.32 | 2.05 | 0.74 | $1,748 |
| candles start 3 min later | -0.19 | 1.15 | -0.13 | 1.51 | 2.08 | 0.64 | $1,693 |
| candles start 4 min later | 0.17 | 0.97 | 0.08 | 1.19 | 2.09 | 0.66 | $1,602 |
| agree bar 5 min early (09:20-09:24) | 0.05 | 0.45 | -0.3 | 1.22 | 1.02 | 0.29 | $746 |
| agree bar 5 min late (09:30-09:34, watch from 09:35) | -0.23 | 0.54 | -0.18 | 0.85 | 0.95 | 0.25 | $942 |
| +1 tick slippage a side | -0.17 | 1.32 | -0.13 | 1.78 | 2.33 | 0.75 | $1,931 |
| +2 ticks slippage a side | -0.39 | 1.27 | -0.3 | 1.73 | 2.29 | 0.64 | $1,811 |

| M01 15m 5R (pick) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.25 | 1.37 | 0.22 | 2.0 | 1.88 | 0.92 | $2,238 |
| fill 1 minute late | 0.29 | 1.39 | 0.26 | 1.9 | 2.05 | 0.95 | $2,286 |
| box 5 min early (08:55-09:24) | 0.14 | 1.34 | 0.14 | 2.09 | 1.67 | 0.87 | $2,165 |
| box 5 min late (09:05-09:34, watch from 09:35) | -0.0 | 1.04 | -0.11 | 1.53 | 1.95 | 0.62 | $1,766 |
| candles start 1 min later | 0.22 | 1.42 | 0.21 | 2.07 | 1.85 | 0.95 | $2,301 |
| candles start 2 min later | 0.15 | 1.36 | 0.2 | 1.86 | 1.88 | 0.88 | $2,119 |
| candles start 3 min later | -0.02 | 1.38 | 0.05 | 2.06 | 1.79 | 0.83 | $2,082 |
| candles start 4 min later | 0.13 | 1.21 | 0.02 | 1.83 | 2.0 | 0.78 | $2,016 |
| agree bar 5 min early (09:20-09:24) | 0.24 | 0.23 | -0.08 | 0.74 | 0.7 | 0.23 | $576 |
| agree bar 5 min late (09:30-09:34, watch from 09:35) | 0.06 | 0.84 | 0.23 | 1.12 | 0.65 | 0.52 | $1,395 |
| +1 tick slippage a side | 0.06 | 1.32 | 0.07 | 1.96 | 1.85 | 0.82 | $2,114 |
| +2 ticks slippage a side | -0.13 | 1.26 | -0.09 | 1.91 | 1.82 | 0.71 | $1,990 |

On 5-minute candles (as a 5-minute TradingView chart sees it), Sharpe unseen / seen / whole: as sent 0.03 / 1.39 / 0.87; pick 0.23 / 1.38 / 0.92.

## All 6 versions (strict; the TradingView way is in versions.csv)
| Version | p1 robust | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|---|
| M01 5m 2R | -0.08 | -0.4 | 1.26 | -0.15 | 1.71 | 1.83 | 0.63 | $1,378 |
| M01 5m 3R (as sent) | 0.03 | 0.06 | 1.38 | 0.04 | 1.83 | 2.36 | 0.87 | $2,050 |
| M01 5m 5R | 0.12 | 0.04 | 1.45 | 0.11 | 1.98 | 2.01 | 0.92 | $2,404 |
| M01 15m 2R | -0.06 | -0.28 | 1.31 | -0.13 | 1.89 | 2.07 | 0.69 | $1,651 |
| M01 15m 3R | 0.06 | 0.15 | 1.31 | 0.1 | 1.9 | 2.06 | 0.84 | $1,958 |
| M01 15m 5R **pick** | 0.14 | 0.25 | 1.37 | 0.22 | 2.0 | 1.88 | 0.92 | $2,238 |

Positive versions (Sharpe above 0): U 4/6, seen 6/6, p1 4/6, p2 6/6, p3 6/6, all 6/6.

## Pass bar (on the pick)
| Check | Strict | TradingView way |
|---|---|---|
| p1 robust >= 0.3 | FAIL | FAIL |
| p2 Sharpe >= 0.5 | pass | pass |
| p3 Sharpe >= 0.5 | pass | pass |
| positive at 0.02% cost | pass | pass |
| 30+ trades in each period | pass | pass |
| luck: family-wise p <= 0.05 | pass | pass |
| made money over the whole span | pass | pass |

## Luck tests (strict)
| Test (1,000 shuffles) | As sent | Pick |
|---|---|---|
| Slot shuffle, whole span: single p | 0.001 | 0.001 |
| ... family-wise over this rule's 6 versions | 0.001 | 0.001 |
| ... family-wise over the 33 versions of I16, M01, I17, I01 | 0.001 | 0.001 |
| ... family-wise over all 82 versions of the 11 rules (500 draws) | 0.008 | 0.004 |
| ... unseen years only, single p | 0.0689 | 0.037 |
| ... seen years only, single p | 0.001 | 0.001 |
| Median Sharpe on shuffled markets | -0.27 | -0.23 |
| t-test on R: t, p, p x 177 versions | 1.95, 0.0519, 1.00 | 1.70, 0.0896, 1.00 |
| Average R before costs: unseen / seen | 0.072 / 0.209 | 0.03 / 0.204 |
| Deflated Sharpe over 288,877 lab trials (needs 0.95) | 0.2501 | 0.3142 |
| Worst drop if the trades came in another order (10,000): middle / 1 in 20 | $2,729 / $4,202 | $2,990 / $4,689 |

Random walk (6 runs of 13 years, as sent): average Sharpe -0.16 before costs, -0.51 after - no edge, as it should be.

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
- A second, separately written plain-loop program re-made all 1,730 as-sent trades from the raw minutes: every side, fill and exit matched.
- The script (candidate.pine) was never compiled or run on TradingView. Its logic was copied line by line into a second program and run
  on 5-minute candles: 1,729 trades against the lab's 1,728 as sent, 1,658 against 1,657 for the pick, total points within
  60 points.
- Prices are a CFD, not MNQ itself: fills in the first minutes after 09:30 can differ on the real contract.
