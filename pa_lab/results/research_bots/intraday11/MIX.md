# MIX: 1 MNQ each of M01 + I24 + I01 + I22 + I21 + I10 (tester i11c, 2026-12-28; report only, no pass or fail)

**In the years the sender never used (Dec 2012 - Apr 2019) the mix as sent made $546 a year, Sharpe 0.39. Simply holding 1 MNQ
made $1,474, Sharpe 1.05. At twice the cost the mix LOST money in those years (Sharpe -0.44).**
From Oct 2021 on it looks excellent (Sharpe 2.43 and 2.20), but those are the years the sender chose the six rules on, so that part proves little:
six rules picked because they worked in 2019-2025 must look good together in 2019-2025.

| period | mix as sent: Sharpe | $ a year | worst drop | mix, lab picks: Sharpe | $ a year | worst drop | holding 1 MNQ: Sharpe | $ a year | worst drop |
|---|---|---|---|---|---|---|---|---|---|
| Dec 2012 - Apr 2019 (unseen by the sender) | 0.39 | $546 | $1,375 | 0.80 | $1,127 | $1,328 | 1.05 | $1,474 | $3,527 |
| p1 Dec 2012 - Sep 2021 | 0.38 | $831 | $4,853 | 0.61 | $1,120 | $4,204 | 1.04 | $2,636 | $5,539 |
| p2 Oct 2021 - Jul 2024 | 2.43 | $11,891 | $2,261 | 2.21 | $11,033 | $2,348 | 0.53 | $3,286 | $11,785 |
| p3 Aug 2024 - Dec 2025 | 2.20 | $13,605 | $4,028 | 1.10 | $7,116 | $5,254 | 0.96 | $8,326 | $10,142 |
| whole span | 1.19 | $4,613 | $4,853 | 1.10 | $3,918 | $5,254 | 0.90 | $3,394 | $11,785 |

Strict and TradingView-way fills gave the same trades for all six rules, so one set of numbers is shown. "Seen" years May 2019 - Dec 2025:
as sent Sharpe 1.72, $8,518 a year; lab picks 1.33, $6,597; holding 0.84, $5,237.

## What is good and what is not
- Good: the rules hardly move together (table below) and the mix does not follow the market (correlation with holding 0.04). It made
  $18,498 in 2022, when holding lost $10,785, and its worst drop was $4,853 against $11,785 for holding.
- Not good: it made almost nothing for years (-$557 in 2013, $2 in 2014, -$92 in 2017) and lost $1,114 in 2020. 2022 and 2024 alone are
  56% of all its profit.
- It lives on small gains: 385 trades a year at $11.99 each. Sharpe U / p2 / p3 at other costs: twice the cost -0.44 / 2.24 / 2.06, bad fills -0.29 / 2.28 / 2.08, the sender's 2 points -0.26 / 2.28 / 2.09, 0.02% 0.52 / 2.14 / 1.79. Lab picks: twice the cost 0.18 / 2.05 / 0.98, bad fills 0.26 / 2.07 / 0.99, the sender's 2 points 0.31 / 2.09 / 1.00, 0.02% 0.89 / 1.97 / 0.74.
- It is not a 1-contract plan. Up to 4 contracts are open at once, 2 or more on 37% of the days with a trade. On 5% of those days one
  rule is long while another is short; on one account those cancel out, but both still pay costs. TradingView cannot run six scripts as one.
- Worst month -$2,280, worst day -$834 (as sent); lab picks -$2,336 and -$1,112.

## Per year ($)
| year | mix as sent | mix, lab picks | holding 1 MNQ |
|---|---|---|---|
| 2012 | -$46 | -$51 | -$24 |
| 2013 | -$557 | -$657 | $1,206 |
| 2014 | $2 | $415 | $1,376 |
| 2015 | $871 | $1,966 | $630 |
| 2016 | $758 | $1,197 | $431 |
| 2017 | -$92 | $19 | $3,063 |
| 2018 | $1,402 | $2,770 | -$131 |
| 2019 | $1,671 | $1,063 | $4,790 |
| 2020 | -$1,114 | -$830 | $8,300 |
| 2021 | $6,162 | $6,685 | $6,908 |
| 2022 | $18,498 | $20,189 | -$10,785 |
| 2023 | $6,186 | $4,684 | $11,787 |
| 2024 | $15,416 | $6,267 | $8,367 |
| 2025 | $11,168 | $7,527 | $8,468 |

## The six rules, as sent
| rule | version | U | p1 | p2 | p3 | whole span | $ a year | worst drop | mix U / whole span without it |
|---|---|---|---|---|---|---|---|---|---|
| M01 | M01 5m 3R | 0.06 | 0.04 | 1.83 | 2.35 | 0.87 | $2,051 | $3,189 | 0.48 / 1.01 |
| I24 | ER0.4_trail3.5 | 0.36 | 0.49 | 1.14 | 1.11 | 0.73 | $806 | $1,231 | 0.32 / 1.09 |
| I01 | I01 30m stop1x | 0.23 | 0.09 | 1.14 | 1.07 | 0.50 | $811 | $2,729 | 0.36 / 1.18 |
| I22 | k0.5_out12:00 | 0.20 | -0.29 | 0.79 | 0.02 | 0.11 | $94 | $1,317 | 0.37 / 1.18 |
| I21 | L6_S8.5_tgt0.35 | 0.24 | 0.42 | 1.47 | -0.23 | 0.64 | $661 | $2,851 | 0.36 / 1.11 |
| I10 | all Fed days, sell 14:55 | 0.26 | 0.32 | 0.69 | 0.03 | 0.40 | $190 | $887 | 0.36 / 1.14 |

## The six rules, lab picks
| rule | version | U | p1 | p2 | p3 | whole span | $ a year | worst drop | mix U / whole span without it |
|---|---|---|---|---|---|---|---|---|---|
| M01 | M01 15m 5R | 0.25 | 0.22 | 2.00 | 1.87 | 0.92 | $2,239 | $3,832 | 1.00 / 0.90 |
| I24 | ER0.5_trail5 | 0.73 | 0.84 | 1.49 | 1.01 | 1.02 | $1,098 | $1,153 | 0.65 / 0.90 |
| I01 | I01 60m stop1.5x | 0.79 | 0.21 | 0.91 | -0.37 | 0.32 | $275 | $3,616 | 0.61 / 1.15 |
| I22 | k0.75_out11:00 | 0.34 | 0.15 | 0.75 | -0.75 | 0.27 | $46 | $738 | 0.78 / 1.09 |
| I21 | L8_S8_tgt0.5 | 0.28 | 0.23 | 1.02 | -0.76 | 0.32 | $262 | $3,182 | 0.82 / 1.14 |
| I10 | press conference days, sell 14:25 | 0.42 | 0.51 | -0.31 | -0.67 | 0.14 | -$2 | $1,207 | 0.76 / 1.10 |

M01 carries the recent years; without it the as-sent mix falls from 2.20 to 1.09 in p3, and the lab-pick mix from 1.10 to -0.31. In the unseen years M01 added nothing
(the mix is better without it: 0.48 against 0.39).

## Correlation of daily results, whole span, as sent
| | M01 | I24 | I01 | I22 | I21 | I10 | hold MNQ |
|---|---|---|---|---|---|---|---|
| M01 | 1.00 | 0.25 | 0.17 | -0.03 | 0.13 | -0.01 | 0.02 |
| I24 | 0.25 | 1.00 | 0.10 | -0.01 | 0.12 | 0.00 | 0.00 |
| I01 | 0.17 | 0.10 | 1.00 | 0.01 | 0.17 | 0.00 | -0.04 |
| I22 | -0.03 | -0.01 | 0.01 | 1.00 | -0.04 | 0.00 | -0.03 |
| I21 | 0.13 | 0.12 | 0.17 | -0.04 | 1.00 | 0.03 | 0.12 |
| I10 | -0.01 | 0.00 | 0.00 | 0.00 | 0.03 | 1.00 | 0.09 |

## The same in the unseen years, as sent
| | M01 | I24 | I01 | I22 | I21 | I10 | hold MNQ |
|---|---|---|---|---|---|---|---|
| M01 | 1.00 | 0.23 | 0.11 | 0.01 | 0.10 | -0.01 | 0.05 |
| I24 | 0.23 | 1.00 | 0.13 | -0.05 | 0.22 | 0.00 | -0.04 |
| I01 | 0.11 | 0.13 | 1.00 | -0.03 | 0.17 | 0.00 | -0.02 |
| I22 | 0.01 | -0.05 | -0.03 | 1.00 | -0.04 | 0.00 | 0.03 |
| I21 | 0.10 | 0.22 | 0.17 | -0.04 | 1.00 | 0.05 | 0.14 |
| I10 | -0.01 | 0.00 | 0.00 | 0.00 | 0.05 | 1.00 | 0.11 |

## How it was made
Daily results of the six rules at real MNQ cost, one contract each, added up; Sharpe from the summed daily % results, days without a trade 0;
drops from daily closed results. The lab picks were chosen on Dec 2012 - Sep 2021, which overlaps the unseen years, so for the picks the first
row is not a clean test (the as-sent row is). M01 and I01: tester i11a's saved trades. I24, I22, I21: re-run with tester i11b's own code. I10: mine.
Every leg's trade count and unseen-years $ a trade matched its owner's versions.csv on 27 Dec 2026 20:32 UTC; if a tester changes a
rule after that, run scripts/research_bots/intraday11/i11c_mix.py again. No luck test was run on the mix. Numbers: MIX.json; daily dollars: MIX_daily.csv.
