# I17 Opening candle + 09:25 filter - RESULTS (2026-12-28)

**PASSED all but luck test**

## In plain words
- Rule: if the 09:25-09:30 candle and the first 5-minute candle go the same way, trade that way at 09:35. Stop just beyond the first candle.
- **As sent (with the 200-day average) it made about nothing on the unseen years (Dec 2012 - Apr 2019):** Sharpe 0.02, $45 a year,
  $0.89 a trade. It was weak on the seen years too (0.44, $612 a year) and lost after Aug 2024 (-0.18).
- **The 200-day average hurts.** The trades it removed made $16.40 each, the ones it kept $5.61.
- **Pick (chosen on 2013-Sep 2021): the same rule without the average, target 10R.** Sharpe 0.49 / 0.76 / 1.35, $1,283 a year, $10.92 a trade,
  about 118 trades a year. On the unseen years: 0.30, $271 a year, $2.52 a trade.
- It passes every item of the pass bar except luck: over this rule's 12 versions the shuffle p is 0.005, over i11a's 33 it is 0.012,
  but over all 82 versions of the 11 rules it is about 0.09. The t-test also fails once the versions tried are counted.
- **Fragile, for four reasons.** (1) The 2013-21 score is 0.32, just over the 0.30 line. (2) Start the first candle 2, 3 or 4 minutes
  later and the whole-span Sharpe falls from 0.67 to 0.29, 0.24 and 0.10. (3) Only 24% of trades win, and without the best 1% of trades
  the 13-year profit falls from $16,790 to $2,627. (4) Two extra ticks a side make the unseen years a loss (-0.15).
- Filling 1 minute late hardly matters (0.63 against 0.67).
- The 09:25 filter helps mostly in recent years: unseen years $2.52 kept against $0.27 for disagreeing trades (a random split does as
  well 35% of the time); seen years $17.79 against -$3.88 (0.7% of the time).

## As sent: I17 SMA200 5m 10R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.02 | 0.02 | $45 | $45 | $0.89 | 324 | 22% |
| Seen by the run: May 2019 - Dec 2025 | 0.44 | 0.44 | $612 | $612 | $8.96 | 456 | 26% |
| p1: Dec 2012 - Sep 2021 | 0.28 | 0.28 | $287 | $287 | $5.39 | 470 | 24% |
| p2: Oct 2021 - Jul 2024 | 0.44 | 0.44 | $761 | $761 | $9.99 | 216 | 24% |
| p3: Aug 2024 - Dec 2025 | -0.18 | -0.18 | -$225 | -$225 | -$3.39 | 94 | 24% |
| Whole span | 0.28 | 0.28 | $334 | $334 | $5.61 | 780 | 24% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $712 | $1,713 | $1,713 |
| Worst month | -$268 | -$675 | -$675 |
| Longest losing streak | 16 | 18 | 18 |
| Total $ | $288 | $4,086 | $4,374 |
| Total $ without the best 1% of trades | -$950 | -$56 | -$1,605 |
| Buys: $ (a trade) | $230 ($0.82) | $2,850 ($8.14) | $3,079 ($4.89) |
| Sells: $ (a trade) | $58 ($1.32) | $1,237 ($11.67) | $1,295 ($8.63) |

Dollars per year: 2013 -$14, 2014 -$179, 2015 -$354, 2016 $286, 2017 -$157, 2018 $567, 2019 $486, 2020 -$702, 2021 $2,286, 2022 $1,760, 2023 $899, 2024 $24, 2025 -$528.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.39 | 0.57 | 0.54 | -0.09 | 0.48 | $468 |
| Real MNQ, 1.12 points | 0.02 | 0.28 | 0.44 | -0.18 | 0.28 | $334 |
| The sender's ~2 points | -0.28 | 0.04 | 0.37 | -0.26 | 0.12 | $229 |
| 2x real cost | -0.36 | -0.02 | 0.35 | -0.28 | 0.08 | $201 |
| +1 tick a side on stop / market orders | -0.15 | 0.15 | 0.4 | -0.22 | 0.19 | $275 |
| +2 ticks a side (bad fills) | -0.31 | 0.02 | 0.36 | -0.26 | 0.1 | $217 |
| 0.005% | 0.31 | 0.5 | 0.48 | -0.18 | 0.41 |  |
| 0.02% | 0.07 | 0.27 | 0.3 | -0.44 | 0.21 |  |

1 NNQ: $20 a year. Held 28 minutes in the median, 123 on average. Targets hit 18 times. Median entry 09:35 New York; in Sydney 51% of entries come 22:00-24:00, 49% 00:00-03:00, 0% 03:00-08:00.

## Lab pick (chosen on p1 only): I17 noSMA 5m 10R
Real MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.

| Period | Sharpe strict | Sharpe TradingView way | $ a year strict | $ a year TV way | $ a trade | Trades | Winners |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | 0.3 | 0.3 | $271 | $271 | $2.52 | 691 | 22% |
| Seen by the run: May 2019 - Dec 2025 | 0.9 | 0.9 | $2,255 | $2,255 | $17.79 | 846 | 26% |
| p1: Dec 2012 - Sep 2021 | 0.49 | 0.49 | $624 | $624 | $5.59 | 987 | 23% |
| p2: Oct 2021 - Jul 2024 | 0.76 | 0.76 | $1,753 | $1,753 | $13.88 | 358 | 24% |
| p3: Aug 2024 - Dec 2025 | 1.35 | 1.35 | $4,447 | $4,447 | $32.85 | 192 | 30% |
| Whole span | 0.67 | 0.67 | $1,283 | $1,283 | $10.92 | 1537 | 24% |

| 1 MNQ, strict | Unseen years | Seen years | Whole span |
|---|---|---|---|
| Worst drop | $1,447 | $2,512 | $2,512 |
| Worst month | -$381 | -$1,465 | -$1,465 |
| Longest losing streak | 24 | 15 | 24 |
| Total $ | $1,741 | $15,049 | $16,790 |
| Total $ without the best 1% of trades | -$564 | $6,147 | $2,627 |
| Buys: $ (a trade) | $692 ($2.07) | $5,541 ($13.26) | $6,233 ($8.28) |
| Sells: $ (a trade) | $1,048 ($2.95) | $9,508 ($22.22) | $10,557 ($13.47) |

Dollars per year: 2013 -$86, 2014 -$170, 2015 -$779, 2016 $681, 2017 $64, 2018 $1,628, 2019 $904, 2020 -$326, 2021 $2,928, 2022 $4,410, 2023 $600, 2024 $3,592, 2025 $3,344.

| Costs (strict) | Unseen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|
| No costs | 0.82 | 0.88 | 0.88 | 1.44 | 0.94 | $1,547 |
| Real MNQ, 1.12 points | 0.3 | 0.49 | 0.76 | 1.35 | 0.67 | $1,284 |
| The sender's ~2 points | -0.1 | 0.19 | 0.67 | 1.28 | 0.46 | $1,076 |
| 2x real cost | -0.22 | 0.11 | 0.65 | 1.26 | 0.4 | $1,021 |
| +1 tick a side on stop / market orders | 0.08 | 0.32 | 0.71 | 1.31 | 0.55 | $1,168 |
| +2 ticks a side (bad fills) | -0.15 | 0.15 | 0.66 | 1.27 | 0.43 | $1,052 |
| 0.005% | 0.71 | 0.78 | 0.81 | 1.35 | 0.85 |  |
| 0.02% | 0.38 | 0.49 | 0.59 | 1.08 | 0.58 |  |

1 NNQ: $102 a year. Held 28 minutes in the median, 123 on average. Targets hit 48 times. Median entry 09:35 New York; in Sydney 51% of entries come 22:00-24:00, 49% 00:00-03:00, 0% 03:00-08:00.

## What the 09:25 filter removes (I17 SMA200 5m 10R without the filter, split when the signal comes)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | agrees | 324 | $0.89 | -0.054 | $288 | 0.02 | 0.5783 |
|  | disagrees | 393 | $0.56 | 0.062 | $219 | 0.21 |  |
|  | no direction or data | 32 | -$7.34 | -0.967 | -$235 | -1.0 |  |
| Seen by the run: May 2019 - Dec 2025 | agrees | 456 | $8.96 | 0.222 | $4,086 | 0.44 | 0.1629 |
|  | disagrees | 413 | -$1.86 | 0.068 | -$769 | 0.01 |  |
|  | no direction or data | 2 | -$153.28 | -1.015 | -$307 | -0.54 |  |
| p1: Dec 2012 - Sep 2021 | agrees | 470 | $5.39 | 0.034 | $2,535 | 0.28 | 0.5201 |
|  | disagrees | 561 | $1.92 | 0.103 | $1,080 | 0.3 |  |
|  | no direction or data | 34 | -$15.92 | -0.97 | -$541 | -0.93 |  |
| p2: Oct 2021 - Jul 2024 | agrees | 216 | $9.99 | 0.206 | $2,158 | 0.44 | 0.1809 |
|  | disagrees | 166 | -$9.73 | -0.025 | -$1,615 | -0.49 |  |
| p3: Aug 2024 - Dec 2025 | agrees | 94 | -$3.39 | 0.251 | -$319 | -0.18 | 0.2412 |
|  | disagrees | 79 | -$0.20 | -0.018 | -$15 | 0.17 |  |

## What the 200-day average removes (I17 SMA200 5m 10R without it)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | with the average | 324 | $0.89 | -0.054 | $288 | 0.02 | 0.6392 |
|  | against it | 367 | $3.96 | 0.022 | $1,453 | 0.39 |  |
| Seen by the run: May 2019 - Dec 2025 | with the average | 456 | $8.96 | 0.222 | $4,086 | 0.44 | 0.6496 |
|  | against it | 390 | $28.11 | 0.293 | $10,963 | 0.81 |  |
| p1: Dec 2012 - Sep 2021 | with the average | 470 | $5.39 | 0.034 | $2,535 | 0.28 | 0.5521 |
|  | against it | 517 | $5.76 | 0.055 | $2,979 | 0.41 |  |
| p2: Oct 2021 - Jul 2024 | with the average | 216 | $9.99 | 0.206 | $2,158 | 0.44 | 0.4073 |
|  | against it | 142 | $19.79 | 0.142 | $2,811 | 0.64 |  |
| p3: Aug 2024 - Dec 2025 | with the average | 94 | -$3.39 | 0.251 | -$319 | -0.18 | 0.8762 |
|  | against it | 98 | $67.61 | 0.755 | $6,626 | 1.67 |  |

## What the 09:25 filter removes (I17 noSMA 5m 10R without the filter, split when the signal comes)
| Period | At the signal | Trades | $ a trade | Average R | Total $ | Sharpe | p: a random split is this good |
|---|---|---|---|---|---|---|---|
| Unseen: Dec 2012 - Apr 2019 | agrees | 691 | $2.52 | -0.013 | $1,741 | 0.3 | 0.3468 |
|  | disagrees | 734 | $0.27 | -0.017 | $201 | 0.12 |  |
|  | no direction or data | 67 | -$3.35 | -0.603 | -$224 | -0.42 |  |
| Seen by the run: May 2019 - Dec 2025 | agrees | 846 | $17.79 | 0.255 | $15,049 | 0.9 | 0.0074 |
|  | disagrees | 823 | -$3.88 | -0.033 | -$3,191 | -0.16 |  |
|  | no direction or data | 4 | -$176.25 | -1.014 | -$705 | -0.76 |  |
| p1: Dec 2012 - Sep 2021 | agrees | 987 | $5.59 | 0.045 | $5,514 | 0.49 | 0.2573 |
|  | disagrees | 1043 | $0.09 | 0.013 | $94 | 0.09 |  |
|  | no direction or data | 71 | -$13.09 | -0.626 | -$929 | -0.7 |  |
| p2: Oct 2021 - Jul 2024 | agrees | 358 | $13.88 | 0.18 | $4,968 | 0.76 | 0.0988 |
|  | disagrees | 352 | -$2.82 | -0.059 | -$993 | -0.16 |  |
| p3: Aug 2024 - Dec 2025 | agrees | 192 | $32.85 | 0.508 | $6,307 | 1.35 | 0.0039 |
|  | disagrees | 162 | -$12.91 | -0.202 | -$2,091 | -0.65 |  |

## How much hangs on the exact minute (report only, strict)
| I17 SMA200 5m 10R (as sent) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.02 | 0.44 | 0.28 | 0.44 | -0.18 | 0.28 | $334 |
| fill 1 minute late | -0.08 | 0.36 | 0.18 | 0.2 | 0.29 | 0.19 | $301 |
| first candle starts 1 min later | -0.26 | 0.56 | 0.02 | 0.28 | 1.19 | 0.26 | $499 |
| first candle starts 2 min later | -0.19 | 0.19 | 0.02 | 0.21 | -0.35 | 0.05 | $139 |
| first candle starts 3 min later | 0.12 | 0.0 | 0.11 | -0.13 | 0.2 | 0.05 | $145 |
| first candle starts 4 min later | -0.27 | 0.15 | -0.19 | 0.36 | -0.2 | -0.0 | $119 |
| agree bar 5 min early (09:20-09:24) | 0.04 | -0.04 | -0.08 | -0.18 | 0.84 | -0.01 | $31 |
| +1 tick slippage a side | -0.15 | 0.39 | 0.15 | 0.4 | -0.22 | 0.19 | $275 |
| +2 ticks slippage a side | -0.31 | 0.35 | 0.02 | 0.36 | -0.26 | 0.1 | $216 |

| I17 noSMA 5m 10R (pick) | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|
| base | 0.3 | 0.9 | 0.49 | 0.76 | 1.35 | 0.67 | $1,283 |
| fill 1 minute late | 0.24 | 0.88 | 0.4 | 0.62 | 1.67 | 0.63 | $1,303 |
| first candle starts 1 min later | 0.29 | 0.67 | 0.32 | 0.28 | 1.75 | 0.51 | $1,031 |
| first candle starts 2 min later | 0.1 | 0.43 | 0.2 | 0.51 | 0.28 | 0.29 | $584 |
| first candle starts 3 min later | 0.09 | 0.35 | -0.05 | 0.36 | 1.43 | 0.24 | $642 |
| first candle starts 4 min later | -0.3 | 0.36 | -0.37 | 0.61 | 1.29 | 0.1 | $512 |
| agree bar 5 min early (09:20-09:24) | 0.42 | 0.25 | 0.12 | 0.61 | 0.68 | 0.31 | $516 |
| +1 tick slippage a side | 0.08 | 0.85 | 0.32 | 0.71 | 1.31 | 0.55 | $1,168 |
| +2 ticks slippage a side | -0.15 | 0.79 | 0.15 | 0.66 | 1.27 | 0.43 | $1,052 |

On 5-minute candles (as a 5-minute TradingView chart sees it), Sharpe unseen / seen / whole: as sent 0.03 / 0.46 / 0.29; pick 0.31 / 0.91 / 0.68.

## All 12 versions (strict; the TradingView way is in versions.csv)
| Version | p1 robust | Unseen | Seen | p1 | p2 | p3 | Whole | $ a year |
|---|---|---|---|---|---|---|---|---|
| I17 SMA200 5m 5R | 0.26 | -0.04 | 0.34 | 0.25 | 0.24 | -0.22 | 0.19 | $196 |
| I17 SMA200 5m 10R (as sent) | 0.27 | 0.02 | 0.44 | 0.28 | 0.44 | -0.18 | 0.28 | $334 |
| I17 SMA200 5m notarget | 0.28 | -0.01 | 0.45 | 0.27 | 0.39 | -0.01 | 0.27 | $349 |
| I17 SMA200 15m 5R | 0.06 | -0.11 | 0.56 | 0.03 | 0.82 | 0.35 | 0.31 | $556 |
| I17 SMA200 15m 10R | 0.06 | -0.05 | 0.44 | 0.05 | 0.65 | 0.24 | 0.25 | $462 |
| I17 SMA200 15m notarget | 0.07 | -0.02 | 0.45 | 0.07 | 0.62 | 0.38 | 0.27 | $482 |
| I17 noSMA 5m 5R | 0.28 | 0.18 | 0.79 | 0.47 | 0.49 | 1.15 | 0.55 | $951 |
| I17 noSMA 5m 10R **pick** | 0.32 | 0.3 | 0.9 | 0.49 | 0.76 | 1.35 | 0.67 | $1,283 |
| I17 noSMA 5m notarget | 0.29 | 0.34 | 0.93 | 0.49 | 0.78 | 1.37 | 0.7 | $1,538 |
| I17 noSMA 15m 5R | 0.07 | -0.09 | 1.01 | -0.1 | 1.26 | 2.13 | 0.58 | $1,569 |
| I17 noSMA 15m 10R | 0.04 | -0.04 | 0.98 | -0.13 | 1.3 | 2.01 | 0.59 | $1,693 |
| I17 noSMA 15m notarget | 0.08 | 0.01 | 1.02 | -0.1 | 1.34 | 2.0 | 0.63 | $1,846 |

Positive versions (Sharpe above 0): U 5/12, seen 12/12, p1 9/12, p2 12/12, p3 9/12, all 12/12.

## Pass bar (on the pick)
| Check | Strict | TradingView way |
|---|---|---|
| p1 robust >= 0.3 | pass | pass |
| p2 Sharpe >= 0.5 | pass | pass |
| p3 Sharpe >= 0.5 | pass | pass |
| positive at 0.02% cost | pass | pass |
| 30+ trades in each period | pass | pass |
| luck: family-wise p <= 0.05 | FAIL | FAIL |
| made money over the whole span | pass | pass |

## Luck tests (strict)
| Test (1,000 shuffles) | As sent | Pick |
|---|---|---|
| Slot shuffle, whole span: single p | 0.0909 | 0.002 |
| ... family-wise over this rule's 12 versions | 0.2098 | 0.005 |
| ... family-wise over the 33 versions of I16, M01, I17, I01 | 0.3896 | 0.012 |
| ... family-wise over all 82 versions of the 11 rules (500 draws) | 0.9042 | 0.0858 |
| ... unseen years only, single p | 0.1718 | 0.022 |
| ... seen years only, single p | 0.1359 | 0.003 |
| Median Sharpe on shuffled markets | -0.12 | -0.26 |
| t-test on R: t, p, p x 177 versions | 1.18, 0.2372, 1.00 | 1.98, 0.0475, 1.00 |
| Average R before costs: unseen / seen | 0.126 / 0.267 | 0.183 / 0.3 |
| Deflated Sharpe over 288,877 lab trials (needs 0.95) | 0.0021 | 0.0703 |
| Worst drop if the trades came in another order (10,000): middle / 1 in 20 | $2,772 / $4,409 | $2,917 / $4,536 |

Random walk (6 runs of 13 years, as sent): average Sharpe -0.01 before costs, -0.28 after - no edge, as it should be.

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
- A second, separately written plain-loop program re-made all 1,537 trades of the pick from the raw minutes: every side, fill and exit matched.
  The 200-day average (as sent) was checked by hand cases only.
- The script (candidate.pine) was never compiled or run on TradingView. Its logic was copied line by line into a second program and run
  on 5-minute candles: 779 trades against the lab's 779 as sent, 1,536 against 1,535 for the pick, total points within
  25 points.
- Prices are a CFD, not MNQ itself: fills in the first minutes after 09:30 can differ on the real contract.
