# I18 Momentum Pinball, day trade - RESULTS (tester i11c, 2026-12-28)

**FAILED - first screen, by a hair: the lab score on Dec 2012 - Sep 2021 is 0.2996 and 0.30 was needed. It would also fail
later: Sharpe 0.13 in Oct 2021 - Jul 2024 (0.5 needed), and the luck tests.**

**The clean test (Dec 2012 - Apr 2019, years the sender never used): as sent it made $117 a year on 1 MNQ, $4.28 a trade,
Sharpe 0.25, 175 trades.** A little, not a loss, but at twice the cost only Sharpe 0.07 is left.

- Lab pick = the first 30 minutes instead of 60: Sharpe 0.34 / 0.13 / 1.58 strict, 0.37 / 0.13 / 1.58 the TradingView way, $507 a
  year. More than half of its $6,628 came since Aug 2024, in 47 trades (2025 alone $2,945).
- As sent is weaker: 0.38 / -0.25 / 0.21, $127 a year.
- The best few trades carry it: without the best 1% the pick keeps $2,890 of $6,628; as sent turns into a loss (-$1,145).

## Results
### As sent: RSI 30/70, first 60 min

| period | Sharpe strict | Sharpe TradingView way | trades | $ a year | $ a trade | winners | worst drop | losses in a row |
|---|---|---|---|---|---|---|---|---|
| Unseen years Dec 2012 - Apr 2019 | 0.25 | 0.25 | 175 | $117 | $4.28 | 50% | $788 | 7 |
| p1 Dec 2012 - Sep 2021 | 0.39 | 0.39 | 247 | $267 | $9.53 | 51% | $855 | 7 |
| p2 Oct 2021 - Jul 2024 | -0.25 | -0.25 | 94 | -$314 | -$9.46 | 46% | $2,355 | 5 |
| p3 Aug 2024 - Dec 2025 | 0.21 | 0.21 | 42 | $137 | $4.63 | 40% | $1,363 | 4 |
| whole span | 0.20 | 0.20 | 383 | $127 | $4.33 | 49% | $2,408 | 7 |

Trades a year 29; held 236 minutes on average (median 273); stopped out 20%. Worst month -$937. Total $1,659; without the best 1% of trades -$1,145. Buys 220 trades -$889; sells 163 trades $2,548.

Per year ($, 1 MNQ): 2012 $16, 2013 -$22, 2014 $242, 2015 -$401, 2016 $214, 2017 $93, 2018 $2, 2019 $343, 2020 $900, 2021 $2,133, 2022 -$1,134, 2023 $939, 2024 -$1,494, 2025 -$171.

| cost | Sharpe U | p1 | p2 | p3 | whole span |
|---|---|---|---|---|---|
| real MNQ cost (main) | 0.25 | 0.39 | -0.25 | 0.21 | 0.20 |
| twice that | 0.07 | 0.23 | -0.30 | 0.16 | 0.08 |
| bad fills (+2 ticks a side) | 0.09 | 0.25 | -0.29 | 0.17 | 0.09 |
| sender's cost (2 points) | 0.11 | 0.26 | -0.29 | 0.17 | 0.10 |
| 0.005% | 0.40 | 0.50 | -0.23 | 0.21 | 0.28 |
| 0.02% | 0.28 | 0.39 | -0.33 | 0.07 | 0.16 |

On 1 NNQ (E-nano, 2.25 points cost): $6 a year, $0.21 a trade.
Trade order reshuffled 10,000 times: worst drop median $2,685, 1 in 20 worse than $4,194 (real order $2,408).

### Lab pick: RSI 30/70, first 30 min

| period | Sharpe strict | Sharpe TradingView way | trades | $ a year | $ a trade | winners | worst drop | losses in a row |
|---|---|---|---|---|---|---|---|---|
| Unseen years Dec 2012 - Apr 2019 | 0.20 | 0.20 | 201 | $101 | $3.23 | 45% | $701 | 8 |
| p1 Dec 2012 - Sep 2021 | 0.34 | 0.37 | 282 | $284 | $8.89 | 47% | $931 | 8 |
| p2 Oct 2021 - Jul 2024 | 0.13 | 0.13 | 106 | $227 | $6.07 | 45% | $1,730 | 5 |
| p3 Aug 2024 - Dec 2025 | 1.58 | 1.58 | 47 | $2,454 | $74.04 | 53% | $681 | 4 |
| whole span | 0.41 | 0.43 | 435 | $507 | $15.24 | 47% | $1,730 | 8 |

Trades a year 33; held 244 minutes on average (median 302); stopped out 33%. Worst month -$794. Total $6,628; without the best 1% of trades $2,890. Buys 247 trades $2,224; sells 188 trades $4,404.

Per year ($, 1 MNQ): 2012 $15, 2013 -$19, 2014 -$35, 2015 -$330, 2016 $353, 2017 $62, 2018 $51, 2019 $263, 2020 $912, 2021 $2,312, 2022 -$1,307, 2023 $1,750, 2024 -$343, 2025 $2,945.

| cost | Sharpe U | p1 | p2 | p3 | whole span |
|---|---|---|---|---|---|
| real MNQ cost (main) | 0.20 | 0.34 | 0.13 | 1.58 | 0.41 |
| twice that | 0.00 | 0.18 | 0.07 | 1.54 | 0.29 |
| bad fills (+2 ticks a side) | 0.02 | 0.20 | 0.08 | 1.55 | 0.30 |
| sender's cost (2 points) | 0.04 | 0.21 | 0.08 | 1.55 | 0.31 |
| 0.005% | 0.36 | 0.47 | 0.15 | 1.58 | 0.49 |
| 0.02% | 0.23 | 0.34 | 0.04 | 1.47 | 0.38 |

On 1 NNQ (E-nano, 2.25 points cost): $43 a year, $1.30 a trade.
Trade order reshuffled 10,000 times: worst drop median $2,019, 1 in 20 worse than $3,238 (real order $1,730).


## Every version (strict; TradingView-way whole-span Sharpe in the last column)

| version | lab score p1 | U | p1 | p2 | p3 | whole span | $ a year | $ a trade | at 0.02% | TV way |
|---|---|---|---|---|---|---|---|---|---|---|
| RSI 20/80, first 30 min | 0.21 | 0.21 | 0.17 | -0.62 | 1.11 | 0.12 | $73 | $10.72 | 0.11 | 0.12 |
| RSI 20/80, first 60 min | 0.22 | 0.19 | 0.11 | -0.78 | -0.41 | -0.12 | -$58 | -$9.52 | -0.13 | -0.12 |
| RSI 30/70, first 30 min (pick) | 0.30 | 0.20 | 0.34 | 0.13 | 1.58 | 0.41 | $507 | $15.24 | 0.38 | 0.43 |
| RSI 30/70, first 60 min (as sent) | 0.28 | 0.25 | 0.39 | -0.25 | 0.21 | 0.20 | $127 | $4.33 | 0.16 | 0.20 |

Positive versions out of 4: U 4, p1 4, p2 1, p3 3, whole span 3; in p1, p2 and p3 all three: 1.


## Does the RSI signal help? (pick's settings; the trades it keeps and the trades it removes)
| what | trades | U | p1 | p2 | p3 | whole span | $ a trade |
|---|---|---|---|---|---|---|---|
| buy the break, RSI below 30 (kept) | 247 | 0.07 | 0.15 | -0.09 | 0.89 | 0.17 | $9.01 |
| buy the break, all other days (removed) | 1940 | -0.40 | -0.20 | 1.30 | 0.90 | 0.36 | $7.78 |
| sell the break, RSI above 70 (kept) | 188 | 0.21 | 0.32 | 0.25 | 1.33 | 0.40 | $23.43 |
| sell the break, all other days (removed) | 1824 | -0.64 | -0.56 | 0.38 | 0.40 | -0.20 | $1.94 |
| pick without the stop | 435 | -0.04 | 0.25 | 0.24 | 1.71 | 0.37 | $18.39 |
| as sent without the stop | 383 | -0.03 | 0.16 | -0.16 | 0.34 | 0.09 | $4.81 |

- On the buy side the RSI does NOT help: buying the same break on the days it rejects had the higher Sharpe over the whole span
  (0.36 against 0.17), mostly from 2021 on, and about the same dollars a trade.
- On the sell side it does look useful (0.40 kept against -0.20 removed), but that rests on 16 sells since Aug 2024.
- Of 651 signal days, 27 were skipped for missing minutes. On the rest the break often never came.

## Next to round 6's Pinball (testing page #37)
| | Sharpe p1 / p2 / p3 | $ a year |
|---|---|---|
| round 6 pick: RSI of the 2-day change, 200-day filter, first hour, skips wide first hours, winners held one night | 0.81 / 0.10 / -0.91 | $321 |
| round 6's version closest to "as sent" (1-day change, no filter, first hour, out at 16:00) | 0.26 / -0.44 / 0.22 | $22 |
| this test, as sent | 0.38 / -0.25 / 0.21 | $127 |
| this test, lab pick (first 30 minutes) | 0.34 / 0.13 / 1.58 | $507 |

The same rule tested twice gives the same picture. The dollar gap comes from small differences: this test counts half days and
almost-complete days (the RSI signal differs on 47 of 3,138 days) and puts the stop 1 tick further away. That such small
changes move the result by $100 a year shows how thin the edge is. Both tests agree that 2022-2024 was bad for it.

## Next to the benchmarks

| | U | p1 | p2 | p3 | whole span | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| hold 1 MNQ | 1.05 | 1.04 | 0.53 | 0.96 | 0.90 | $3,394 | $11,785 |
| long every 09:30-16:00 | -0.10 | 0.20 | 0.56 | 0.19 | 0.29 | $862 | $8,540 |
| #54 | 0.49 | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| this rule, as sent | 0.25 | 0.39 | -0.25 | 0.21 | 0.20 | $127 | $2,408 |
| this rule, lab pick | 0.20 | 0.34 | 0.13 | 1.58 | 0.41 | $507 | $1,730 |

## Luck tests

- As sent: RSI 30/70, first 60 min: t-test t 0.29, p 0.77, with the allowance for 177 versions p 1.00. Shuffled market (500 draws, same minute and same year): p 0.132 alone, 0.39 over this rule's versions, 0.79 over the 13 versions of I10, I18 and I11. Deflated Sharpe over all 288,864 lab trials: 0.02 (0.95 would be needed).
- Lab pick: RSI 30/70, first 30 min: t-test t 0.68, p 0.50, with the allowance for 177 versions p 1.00. Shuffled market (500 draws, same minute and same year): p 0.042 alone, 0.14 over this rule's versions, 0.38 over the 13 versions of I10, I18 and I11. Deflated Sharpe over all 288,864 lab trials: 0.10 (0.95 would be needed).
- Made-up random market (5 x 13 years): I18 as sent strict: 0.066 points before costs (t 0.05), -$2.11 a trade after costs; I18 as sent tradingview: 0.066 points before costs (t 0.05), -$2.11 a trade after costs. No edge, as it should be.

## Sydney
Orders go in at 10:00 New York (pick) = 02:00 in the Sydney summer, midnight in the winter; last entry 15:30 = 07:30 / 05:30; out at
16:00 = 08:00 / 06:00.

Rules: ../DECLARATION.md (the sender's code addendum and the i11c addendum). Versions: versions.csv. Everything in numbers:
report.json. Trades: trades_as_sent.csv, trades_pick.csv. Script: candidate.pine. Code: scripts/research_bots/intraday11/
i11c_core.py and i11c_run.py; tests: tests/test_i11c_core.py. Data to 31 Dec 2025; 2026 was not read. Costs: real MNQ
(1.12 points a round trip, $2 a point) unless said otherwise. "Sharpe" is from daily results, days without a trade count 0.
