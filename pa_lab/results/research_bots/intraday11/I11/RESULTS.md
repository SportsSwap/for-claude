# I11 Turn of the month, day session only - RESULTS (tester i11c, 2026-12-28)

**FAILED - first screen: about zero from Dec 2012 to Sep 2021 (lab score 0.02, 0.30 was needed).** As sent (last 1 + first 3
trading days, buy 09:31, sell 16:00) is also the lab pick; the other two versions did worse there.

**The clean test (Dec 2012 - Apr 2019, years the sender never used): $35 a YEAR on 1 MNQ, $0.84 a trade, Sharpe 0.02, 266
trades. That is nothing, and at twice the cost it is a loss (Sharpe -0.16).**

- It did make money later: Sharpe 0.58 (Oct 2021 - Jul 2024) and 0.96 (Aug 2024 - Dec 2025), $596 a year over the whole span.
  Those are the years the sender picked it on. 2025 alone is $4,174 of the $7,796 total; 2021 lost $2,697.
- There is no stop, and the worst drop was $5,355 on 1 MNQ, almost nine years of average profit.

## Results
### As sent: last 1 + first 3 days (also the lab pick)

| period | Sharpe strict | Sharpe TradingView way | trades | $ a year | $ a trade | winners | worst drop | losses in a row |
|---|---|---|---|---|---|---|---|---|
| Unseen years Dec 2012 - Apr 2019 | 0.02 | 0.02 | 266 | $35 | $0.84 | 48% | $1,717 | 6 |
| p1 Dec 2012 - Sep 2021 | 0.06 | 0.06 | 382 | $36 | $0.84 | 50% | $2,045 | 6 |
| p2 Oct 2021 - Jul 2024 | 0.58 | 0.58 | 136 | $1,274 | $26.54 | 57% | $4,178 | 5 |
| p3 Aug 2024 - Dec 2025 | 0.96 | 0.96 | 67 | $2,726 | $57.70 | 66% | $1,335 | 5 |
| whole span | 0.30 | 0.30 | 585 | $596 | $13.33 | 54% | $5,355 | 6 |

Trades a year 45; held 385 minutes on average (median 388); stopped out 0%. Worst month -$1,414. Total $7,796; without the best 1% of trades $2,489. Buys 585 trades $7,796; sells 0 trades $0.

Per year ($, 1 MNQ): 2012 $16, 2013 -$52, 2014 -$91, 2015 -$552, 2016 -$120, 2017 -$132, 2018 $359, 2019 -$186, 2020 $2,812, 2021 -$2,697, 2022 $592, 2023 $2,650, 2024 $1,022, 2025 $4,174.

| cost | Sharpe U | p1 | p2 | p3 | whole span |
|---|---|---|---|---|---|
| real MNQ cost (main) | 0.02 | 0.06 | 0.58 | 0.96 | 0.30 |
| twice that | -0.16 | -0.09 | 0.53 | 0.93 | 0.20 |
| bad fills (+2 ticks a side) | -0.14 | -0.07 | 0.54 | 0.93 | 0.21 |
| sender's cost (2 points) | -0.12 | -0.06 | 0.54 | 0.94 | 0.23 |
| 0.005% | 0.17 | 0.17 | 0.59 | 0.96 | 0.37 |
| 0.02% | 0.05 | 0.06 | 0.51 | 0.87 | 0.28 |

On 1 NNQ (E-nano, 2.25 points cost): $50 a year, $1.11 a trade.
Trade order reshuffled 10,000 times: worst drop median $4,404, 1 in 20 worse than $6,992 (real order $5,355).


Strict and TradingView-way fills are the same here: no stop and no target.

## Every version (strict; TradingView-way whole-span Sharpe in the last column)

| version | lab score p1 | U | p1 | p2 | p3 | whole span | $ a year | $ a trade | at 0.02% | TV way |
|---|---|---|---|---|---|---|---|---|---|---|
| last 1 + first 3 days (as sent) (pick) | 0.02 | 0.02 | 0.06 | 0.58 | 0.96 | 0.30 | $596 | $13.33 | 0.28 | 0.30 |
| last 2 + first 2 days | -0.04 | -0.18 | -0.02 | 0.93 | -0.43 | 0.20 | $265 | $5.90 | 0.17 | 0.20 |
| last 3 + first 3 days | -0.09 | -0.10 | -0.16 | 0.96 | 0.09 | 0.19 | $430 | $6.36 | 0.15 | 0.19 |

Positive versions out of 3: U 1, p1 1, p2 3, p3 2, whole span 3; in p1, p2 and p3 all three: 1.


## Is the turn of the month special?
| what | trades | U | p1 | p2 | p3 | whole span | $ a trade |
|---|---|---|---|---|---|---|---|
| the rule | 585 | 0.02 | 0.06 | 0.58 | 0.96 | 0.30 | $13.33 |
| every other day of the month, same trade | 2504 | -0.11 | 0.10 | 0.03 | -0.13 | 0.05 | -$0.90 |
| entry 09:35 (5-minute chart) | 585 | -0.06 | -0.02 | 0.67 | 0.93 | 0.28 | $13.26 |
| entry 10:00 (30-minute chart) | 585 | 0.08 | 0.12 | 0.52 | 0.60 | 0.29 | $10.08 |

- Placebo dates (10,000 draws, each month's 4 days put at a random other place in the month): p 0.09 over the whole span,
  p 0.36 in the unseen years, p2 0.09, p3 0.13. Not proven anywhere.
- Moving the whole window by some days: 4 of 20 moves did better than the real one over the whole span, 8 of 20 in U.

| moved by (trading days) | -10 | -9 | -8 | -7 | -6 | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sharpe U | 0.7 | 0.4 | -0.4 | -0.9 | -0.5 | -0.6 | -0.3 | -0.1 | -0.1 | -0.2 | 0.0 | 0.4 | 0.1 | 0.3 | 0.4 | -0.2 | -0.1 | -0.4 | -0.2 | 0.7 | 0.6 |
| Sharpe whole span | 0.2 | 0.2 | -0.4 | -0.5 | -0.3 | -0.5 | -0.1 | -0.1 | 0.0 | 0.2 | 0.3 | 0.4 | 0.5 | 0.3 | 0.3 | 0.1 | 0.0 | -0.1 | 0.1 | 0.6 | 0.5 |

Each day on its own:

| trading day | trades | U: $ a trade | U: t | May 2019 - 2025: $ a trade | t | all: $ a trade | t |
|---|---|---|---|---|---|---|---|
| -8 from the end | 148 | -$4 | -0.5 | -$7 | -0.5 | -$6 | -0.7 |
| -7 from the end | 146 | $2 | -0.2 | $25 | 0.7 | $14 | 0.5 |
| -6 from the end | 148 | -$26 | -1.7 | -$81 | -1.9 | -$56 | -2.6 |
| -5 from the end | 146 | -$18 | -1.5 | $37 | 1.3 | $12 | -0.2 |
| -4 from the end | 150 | $14 | 0.9 | -$15 | -0.6 | -$2 | 0.0 |
| -3 from the end | 149 | -$10 | -0.6 | $1 | -0.2 | -$4 | -0.5 |
| -2 from the end | 149 | $0 | 0.0 | -$20 | 0.1 | -$10 | 0.1 |
| last (in the rule) | 147 | -$8 | -0.9 | -$2 | 0.2 | -$5 | -0.2 |
| day 1 (in the rule) | 146 | $12 | 1.1 | -$10 | -0.2 | $0 | 0.4 |
| day 2 (in the rule) | 146 | -$14 | -1.1 | $84 | 2.2 | $40 | 1.1 |
| day 3 (in the rule) | 146 | $13 | 0.8 | $24 | 0.5 | $19 | 0.9 |
| day 4 | 146 | $17 | 1.1 | -$42 | -0.4 | -$15 | 0.4 |
| day 5 | 147 | -$4 | -0.6 | $52 | 1.5 | $26 | 0.9 |
| day 6 | 146 | -$4 | -0.4 | -$9 | -0.1 | -$7 | -0.3 |
| day 7 | 148 | $17 | 1.8 | $29 | 0.2 | $24 | 0.9 |
| day 8 | 147 | -$16 | -1.4 | -$24 | -0.5 | -$20 | -1.3 |

The "last day", the heart of the idea, lost a little. The second day of the month did most of the work, but only in the years
after 2019; in the unseen years it lost. Nothing here repeats from one half to the other.

## Next to the lab's earlier turn-of-the-month tests
| test | what | result |
|---|---|---|
| Papers study (McConnell & Xu), 2009-2026 | SPY / QQQ, last day to 3rd day, held overnight | 2.2% a year, Sharpe 0.15 / 4.0%, 0.33: failed |
| Round 4 (video rule) | MNQ, 5th-last close to 3rd day's close, held overnight | 0.88 / 0.71 / -0.17, $1,429 a year: failed |
| Round 7 (dash for cash) | MNQ, after a weak week only, about 8 days | 0.70 / 1.35 / -1.15, $791 a year: near-miss |
| **this test** | MNQ, day sessions only | 0.06 / 0.58 / 0.96, $596 a year: failed |

The overnight versions earned more in the early years and lost after Aug 2024; the day-session version is the other way round.
Two versions of the same idea working in opposite years is what luck looks like, and it agrees with the earlier finding that
the month-end effect is not reliable any more.

## Next to the benchmarks

| | U | p1 | p2 | p3 | whole span | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| hold 1 MNQ | 1.05 | 1.04 | 0.53 | 0.96 | 0.90 | $3,394 | $11,785 |
| long every 09:30-16:00 | -0.10 | 0.20 | 0.56 | 0.19 | 0.29 | $862 | $8,540 |
| #54 | 0.49 | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| this rule, as sent | 0.02 | 0.06 | 0.58 | 0.96 | 0.30 | $596 | $5,355 |

## Luck tests

- As sent: last 1 + first 3 days: t-test t 1.09, p 0.28, with the allowance for 177 versions p 1.00. Shuffled market (500 draws, same minute and same year): p 0.186 alone, 0.31 over this rule's versions, 0.60 over the 13 versions of I10, I18 and I11. Deflated Sharpe over all 288,864 lab trials: 0.06 (0.95 would be needed).
- Made-up random market (5 x 13 years): I11 (1,3): -1.22 points before costs (t -0.78), -$4.68 a trade after costs; I11 trade on every day: 0.339 points before costs (t 0.5), -$1.56 a trade after costs. No edge, as it should be.

## Days
628 turn-of-the-month days on the New York calendar, 43 skipped (mostly the Feb - May 2013 data hole and incomplete days in 2013-2015).

## Sydney
Buy 09:31 New York = 01:31 in the Sydney summer, 23:31 in the winter; sell 16:00 = 08:00 / 06:00.

Rules: ../DECLARATION.md (the sender's code addendum and the i11c addendum). Versions: versions.csv. Everything in numbers:
report.json. Trades: trades_as_sent.csv, trades_pick.csv. Script: candidate.pine. Code: scripts/research_bots/intraday11/
i11c_core.py and i11c_run.py; tests: tests/test_i11c_core.py. Data to 31 Dec 2025; 2026 was not read. Costs: real MNQ
(1.12 points a round trip, $2 a point) unless said otherwise. "Sharpe" is from daily results, days without a trade count 0.
