# I10 Fed day long - RESULTS (tester i11c, 2026-12-28)

**FAILED - the lab's pick lost money from Oct 2021 on (Sharpe -0.31 and -0.67) and made about zero over 13 years (-$24).**
The version as sent did better but is not proven either: on its own it would be a near-miss (p3 Sharpe 0.03, only 23 and
11 trades in p2 and p3, fails the luck tests once its versions are counted).

**The clean test (Dec 2012 - Apr 2019, years the sender never used): as sent it made $28 a YEAR on 1 MNQ, $3.87 a trade,
Sharpe 0.26, 46 trades.** That is not a loss, but it is next to nothing. The money came later: $2,302 of the $2,480 total
was made in May 2019 - Dec 2025, the years the sender picked it on.

## This is a bet through a news release
The rule buys at 13:55 New York, five minutes BEFORE the Fed statement at 14:00, and is still in the trade when it comes out.
- Prices jump at 14:00. The fills in this test (1 tick) are not realistic there: real slippage is far worse, on the exit, and
  above all on the stop, which does not protect against a jump.
- With 5 extra ticks on every exit, as sent makes $22.55 a trade instead of $25.05 (Sharpe U / p1 / p2 / p3 0.14 / 0.21 / 0.67 / 0.00);
  with 10 extra ticks $20.05 (0.02 / 0.11 / 0.65 / -0.04). In the unseen years 10 ticks take it to zero.
  The lab pick, already at zero, goes to -$2.81 and -$5.31 a trade.
- 23% of the as-sent trades were stopped out. Without the stop the whole-span Sharpe is 0.47 against 0.40: the stop did not help.
- Nearly all the money comes from holding THROUGH the news: without the stop and before costs, about $4 of the $30 a trade
  was made by 14:00 and about $26 after it. Buying only at the 14:00 open (with the stop) made $7.89 a trade, Sharpe 0.08.

## Results
### As sent: all Fed days, sell 14:55

| period | Sharpe strict | Sharpe TradingView way | trades | $ a year | $ a trade | winners | worst drop | losses in a row |
|---|---|---|---|---|---|---|---|---|
| Unseen years Dec 2012 - Apr 2019 | 0.26 | 0.26 | 46 | $28 | $3.87 | 54% | $496 | 4 |
| p1 Dec 2012 - Sep 2021 | 0.32 | 0.32 | 65 | $74 | $10.00 | 57% | $496 | 4 |
| p2 Oct 2021 - Jul 2024 | 0.69 | 0.69 | 23 | $672 | $82.78 | 65% | $813 | 3 |
| p3 Aug 2024 - Dec 2025 | 0.03 | 0.03 | 11 | -$52 | -$6.72 | 46% | $887 | 5 |
| whole span | 0.40 | 0.40 | 99 | $190 | $25.05 | 58% | $887 | 5 |

Trades a year 8; held 52 minutes on average (median 60); stopped out 23%. Worst month -$426. Total $2,480; without the best 1% of trades $1,965. Buys 99 trades $2,480; sells 0 trades $0.

Per year ($, 1 MNQ): 2013 $25, 2014 $47, 2015 $262, 2016 -$22, 2017 -$10, 2018 -$423, 2019 $230, 2020 $241, 2021 $944, 2022 -$647, 2023 $845, 2024 $1,040, 2025 -$51.

| cost | Sharpe U | p1 | p2 | p3 | whole span |
|---|---|---|---|---|---|
| real MNQ cost (main) | 0.26 | 0.32 | 0.69 | 0.03 | 0.40 |
| twice that | 0.15 | 0.22 | 0.67 | 0.00 | 0.34 |
| bad fills (+2 ticks a side) | 0.16 | 0.23 | 0.67 | 0.00 | 0.35 |
| sender's cost (2 points) | 0.17 | 0.24 | 0.68 | 0.01 | 0.36 |
| 0.005% | 0.34 | 0.39 | 0.70 | 0.03 | 0.45 |
| 0.02% | 0.27 | 0.32 | 0.66 | -0.06 | 0.39 |

On 1 NNQ (E-nano, 2.25 points cost): $17 a year, $2.28 a trade.
Trade order reshuffled 10,000 times: worst drop median $1,052, 1 in 20 worse than $1,696 (real order $887).

### Lab pick: press conference days, sell 14:25

| period | Sharpe strict | Sharpe TradingView way | trades | $ a year | $ a trade | winners | worst drop | losses in a row |
|---|---|---|---|---|---|---|---|---|
| Unseen years Dec 2012 - Apr 2019 | 0.41 | 0.41 | 24 | $38 | $10.02 | 62% | $271 | 2 |
| p1 Dec 2012 - Sep 2021 | 0.51 | 0.51 | 43 | $81 | $16.53 | 65% | $271 | 2 |
| p2 Oct 2021 - Jul 2024 | -0.31 | -0.31 | 23 | -$104 | -$12.86 | 52% | $1,058 | 6 |
| p3 Aug 2024 - Dec 2025 | -0.67 | -0.67 | 11 | -$310 | -$39.91 | 36% | $752 | 3 |
| whole span | 0.14 | 0.14 | 77 | -$2 | -$0.31 | 57% | $1,207 | 6 |

Trades a year 6; held 27 minutes on average (median 30); stopped out 14%. Worst month -$402. Total -$24; without the best 1% of trades -$320. Buys 77 trades -$24; sells 0 trades $0.

Per year ($, 1 MNQ): 2013 $41, 2014 $39, 2015 $151, 2016 $1, 2017 -$26, 2018 -$187, 2019 $228, 2020 $276, 2021 $564, 2022 -$1,058, 2023 $236, 2024 $88, 2025 -$377.

| cost | Sharpe U | p1 | p2 | p3 | whole span |
|---|---|---|---|---|---|
| real MNQ cost (main) | 0.41 | 0.51 | -0.31 | -0.67 | 0.14 |
| twice that | 0.34 | 0.43 | -0.34 | -0.70 | 0.08 |
| bad fills (+2 ticks a side) | 0.34 | 0.44 | -0.34 | -0.70 | 0.09 |
| sender's cost (2 points) | 0.35 | 0.45 | -0.34 | -0.69 | 0.09 |
| 0.005% | 0.47 | 0.56 | -0.30 | -0.66 | 0.18 |
| 0.02% | 0.42 | 0.50 | -0.36 | -0.78 | 0.11 |

On 1 NNQ (E-nano, 2.25 points cost): -$2 a year, -$0.26 a trade.
Trade order reshuffled 10,000 times: worst drop median $1,088, 1 in 20 worse than $1,665 (real order $1,207).


Strict and TradingView-way fills are the same here: the rule has no target, so there is nothing to count differently.

## Every version (strict; TradingView-way whole-span Sharpe in the last column)

| version | lab score p1 | U | p1 | p2 | p3 | whole span | $ a year | $ a trade | at 0.02% | TV way |
|---|---|---|---|---|---|---|---|---|---|---|
| all Fed days, sell 14:25 | 0.41 | 0.28 | 0.40 | -0.31 | -0.67 | 0.09 | -$4 | -$0.59 | 0.07 | 0.09 |
| all Fed days, sell 14:55 (as sent) | 0.32 | 0.26 | 0.32 | 0.69 | 0.03 | 0.40 | $190 | $25.05 | 0.39 | 0.40 |
| all Fed days, sell 15:55 | 0.19 | -0.04 | 0.02 | 0.43 | -0.33 | 0.14 | $93 | $12.86 | 0.13 | 0.14 |
| press conference days, sell 14:25 (pick) | 0.48 | 0.41 | 0.51 | -0.31 | -0.67 | 0.14 | -$2 | -$0.31 | 0.11 | 0.14 |
| press conference days, sell 14:55 | 0.39 | 0.55 | 0.53 | 0.69 | 0.03 | 0.52 | $207 | $35.09 | 0.49 | 0.52 |
| press conference days, sell 15:55 | 0.26 | 0.24 | 0.22 | 0.43 | -0.33 | 0.24 | $111 | $19.34 | 0.22 | 0.24 |

Positive versions out of 6: U 5, p1 6, p2 4, p3 2, whole span 6; in p1, p2 and p3 all three: 2.


The pick (highest lab score on Dec 2012 - Sep 2021) was the wrong one afterwards: selling at 14:25 lost in both later periods.

## Checks (report only)
| what | trades | U | p1 | p2 | p3 | whole span | $ a trade |
|---|---|---|---|---|---|---|---|
| as sent | 99 | 0.26 | 0.32 | 0.69 | 0.03 | 0.40 | $25.05 |
| as sent, press conference days only | 77 | 0.55 | 0.53 | 0.69 | 0.03 | 0.52 | $35.09 |
| as sent, the days that filter removes | 22 | -0.49 | -0.41 | 0.00 | 0.00 | -0.34 | -$10.09 |
| same trade on every non-Fed day | 2957 | -0.88 | -0.90 | -0.04 | -0.53 | -0.63 | -$2.01 |
| 15-minute chart: 13:45 to 15:00 | 99 | 0.38 | 0.43 | 0.67 | 0.06 | 0.46 | $27.25 |
| 30-minute chart: 13:30 to 15:00 | 99 | 0.45 | 0.50 | 0.68 | -0.04 | 0.49 | $26.83 |

- The press-conference filter removes losers (22 trades, -$10 each), but all of them are before 2019: since then every meeting
  has one, so the filter does nothing now.
- Placebo days (10,000 draws of the same number of non-Fed days, same weekday and year): as sent beats 98% of them over the
  whole span (p 0.02), 90% in the unseen years (p 0.10), p2 p 0.11, p3 p 0.60. The lab pick: p 0.28, i.e. no better than any other day.

## Next to the benchmarks

| | U | p1 | p2 | p3 | whole span | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| hold 1 MNQ | 1.05 | 1.04 | 0.53 | 0.96 | 0.90 | $3,394 | $11,785 |
| long every 09:30-16:00 | -0.10 | 0.20 | 0.56 | 0.19 | 0.29 | $862 | $8,540 |
| #54 | 0.49 | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| this rule, as sent | 0.26 | 0.32 | 0.69 | 0.03 | 0.40 | $190 | $887 |
| this rule, lab pick | 0.41 | 0.51 | -0.31 | -0.67 | 0.14 | -$2 | $1,207 |

## Luck tests

- As sent: all Fed days, sell 14:55: t-test t 1.58, p 0.12, with the allowance for 177 versions p 1.00. Shuffled market (500 draws, same minute and same year): p 0.044 alone, 0.14 over this rule's versions, 0.39 over the 13 versions of I10, I18 and I11. Deflated Sharpe over all 288,864 lab trials: 0.10 (0.95 would be needed).
- Lab pick: press conference days, sell 14:25: t-test t 0.91, p 0.37, with the allowance for 177 versions p 1.00. Shuffled market (500 draws, same minute and same year): p 0.140 alone, 0.45 over this rule's versions, 0.87 over the 13 versions of I10, I18 and I11. Deflated Sharpe over all 288,864 lab trials: 0.02 (0.95 would be needed).
- Made-up random market (5 x 13 years): I10 trade on every day: 0.041 points before costs (t 0.17), -$2.16 a trade after costs. No edge, as it should be.

## Dates
103 scheduled statement days from data/news (2013-2025), checked against the saved Fed pages: 8 a year, 7 in 2020 (the
March 2020 meeting was cancelled). Press conferences: Mar / Jun / Sep / Dec to 2018, every meeting from 2019. Left out: the
unscheduled ones (16 Oct 2013, 4 Mar 2014, 4 Oct 2019, 3 and 15 Mar 2020) and 12 Dec 2012 (its statement came at 12:30, before the buy; that time is from memory, the lab file does not give it).
30 Jan 2013 may have come at 14:15 rather than 14:00; I could not confirm it, and it changes nothing (13:55 is before both).
Not traded for missing data: 2013-03-20, 2013-05-01, 2013-12-18, 2014-01-29 (the first two are the 2013 data hole).

## Sydney
Buy 13:55 New York = 05:55 in the Sydney summer, 03:55 in the Sydney winter. Sell 14:55 = 06:55 / 04:55.

Rules: ../DECLARATION.md (the sender's code addendum and the i11c addendum). Versions: versions.csv. Everything in numbers:
report.json. Trades: trades_as_sent.csv, trades_pick.csv. Script: candidate.pine. Code: scripts/research_bots/intraday11/
i11c_core.py and i11c_run.py; tests: tests/test_i11c_core.py. Data to 31 Dec 2025; 2026 was not read. Costs: real MNQ
(1.12 points a round trip, $2 a point) unless said otherwise. "Sharpe" is from daily results, days without a trade count 0.
