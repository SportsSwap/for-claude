# I21 Open + ATR extension (MNQ, 5-minute candles) - NEAR-MISS - failed p3 (and the t-test)
(tester i11b, 2026-12-28; rules in ../DECLARATION.md; 2026 never read; not run on TradingView)

**As sent, on the years the sender never saw: it made a little: Sharpe 0.24, $119 a year on 1 MNQ.** Whole span as sent:
0.64, $661 a year - but it LOST in p3 (Aug 2024 - Dec 2025, Sharpe -0.23; 2025: -$682).
**The lab's pick (8 / 8 ATR, target 0.50) was worse than the version as sent**: 0.23 / 1.02 / -0.77, $262 a year, worst drop $3,182. The
pick only just clears the first screen (p1 score 0.33) and fails p3.

- Costs decide it: a trade makes $2.50-$5.40 after costs; with 2 extra ticks a side on stops and market orders the pick is
  at Sharpe 0.01.
- Most of the money is 2022 ($4,548 of $8,647 as sent, $3,499 of $3,422 with the pick).
- Entering much earlier (4 ATR both ways) with the 0.50 target was better in p2 and p3 but lost on U: not a pick.

## The numbers (1 MNQ, real costs of 1.12 points a round trip)

| | As sent: L6_S8.5_tgt0.35 | | | Lab pick: L8_S8_tgt0.5 | | |
|---|---|---|---|---|---|---|
| Period | Sharpe strict / TradingView way | $ a year | trades | Sharpe strict / TradingView way | $ a year | trades |
| Dec 2012-Apr 2019 (unseen by the sender) | 0.24 / 0.24 | $119 | 716 | 0.28 / 0.28 | $136 | 597 |
| p1 Dec 2012-Sep 2021 (picks) | 0.42 / 0.42 | $319 | 1041 | 0.23 / 0.23 | $108 | 867 |
| p2 Oct 2021-Jul 2024 | 1.47 / 1.47 | $2,272 | 375 | 1.02 / 1.02 | $1,591 | 323 |
| p3 Aug 2024-Dec 2025 | -0.23 / -0.23 | -$428 | 196 | -0.77 / -0.77 | -$1,437 | 171 |
| whole span | 0.64 / 0.64 | $661 | 1612 | 0.32 / 0.32 | $262 | 1361 |

The strict and the TradingView way give the same trades here (no 1-minute bar ever held both the stop and the target).

| | As sent | Lab pick |
|---|---|---|
| $ a trade, win rate | $5.36, 53% | $2.51, 49% |
| Trades a year, held (median) | 123, 99 min | 104, 105 min |
| Exits: stop / target / time | 472 / 353 / 787 | 409 / 146 / 806 |
| Worst drop (on U), worst month | $2,851 ($524), -$949 | $3,182 ($641), -$676 |
| Longest losing streak | 8 | 12 |
| Total, without the best 1% of trades | $8,647, $3,460 | $3,422, -$2,149 |
| Buys / sells | 1140: $7,428 / 472: $1,219 | 822: $4,894 / 539: -$1,472 |
| Whole-span Sharpe at: 2x cost / bad fills / 0.005% / 0.02% / sender's 2 points | 0.21 / 0.30 / 0.93 / 0.51 / 0.30 | -0.05 / 0.01 / 0.57 / 0.20 / 0.03 |
| 1 NNQ (2.25 points a trade), $ a year | $38 | $3 |
| Reshuffled trade order (10,000): worst drop median, 95% | $2,332, $3,686 | $3,035, $4,721 |
| Slot shuffle p: alone / this rule's 9 versions / my 4 rules | 0.001 / 0.002 / 0.041 | 0.012 / 0.044 / 0.460 |
| t-test p, allowance for 177 tries: on % / on R | 1.000 / 1.000 | 1.000 / 1.000 |
| Deflated Sharpe: all lab trials / this family (0.95 needed) | 0.18 / 0.65 | 0.02 / 0.23 |
| Daily correlation with holding MNQ | 0.12 | 0.07 |

Slot shuffle: 1000 draws (each minute swapped with the same minute of another day of the same year). Over all 11 rules together was not
worked out here (the other rules are with other testers). Counting this tester's report-only tries as well, the t-test p of
the pick is 1.000 on % and 1.000 on R.

## Dollars per year

| | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As sent | -$32 | -$232 | -$70 | $572 | -$74 | $150 | $602 | $106 | $594 | $642 | $4,548 | $975 | $1,547 | -$682 |
| Lab pick | -$7 | -$171 | -$53 | $420 | $2 | $313 | $590 | -$105 | $58 | -$31 | $3,499 | $655 | -$1,248 | -$500 |

## All 9 versions (strict, real cost)

| Version | U | p1 | p2 | p3 | whole | p1 score | trades | $ a year |
|---|---|---|---|---|---|---|---|---|
| L4_S4_tgt0.25 | -0.50 | -0.05 | 0.67 | 1.52 | 0.31 | 0.09 | 2746 | $897 |
| L4_S4_tgt0.35 | -0.52 | -0.08 | 0.91 | 1.28 | 0.34 | 0.12 | 2746 | $1,012 |
| L4_S4_tgt0.5 | -0.03 | 0.20 | 1.23 | 1.29 | 0.59 | 0.19 | 2746 | $1,439 |
| L6_S8.5_tgt0.25 | 0.23 | 0.41 | 1.30 | 0.34 | 0.65 | 0.25 | 1612 | $692 |
| L6_S8.5_tgt0.35 (as sent) | 0.24 | 0.42 | 1.47 | -0.23 | 0.64 | 0.30 | 1612 | $661 |
| L6_S8.5_tgt0.5 | 0.43 | 0.45 | 1.22 | 0.06 | 0.61 | 0.33 | 1612 | $663 |
| L8_S8_tgt0.25 | 0.18 | 0.23 | 1.43 | -1.25 | 0.37 | 0.32 | 1361 | $293 |
| L8_S8_tgt0.35 | 0.26 | 0.31 | 1.28 | -0.84 | 0.44 | 0.30 | 1361 | $361 |
| L8_S8_tgt0.5 (PICK) | 0.28 | 0.23 | 1.02 | -0.77 | 0.32 | 0.33 | 1361 | $262 |

Versions that made money: U 6/9, p1 7/9, p2 9/9, p3 5/9, all 9/9.

## What the filters do, and report-only variants

| Variant | trades | U | p1 | p2 | p3 | whole | $ a year | $ a trade |
|---|---|---|---|---|---|---|---|---|
| as sent: enter at 4 ATR instead | 2746 | -0.52 | -0.08 | 0.91 | 1.28 | 0.34 | $1,012 | $5 |
| pick: enter at 4 ATR instead | 2746 | -0.03 | 0.20 | 1.23 | 1.29 | 0.59 | $1,439 | $7 |

## Against the lab's noise-area rule (testing page #7, same costs and years)

#7 alone: Sharpe 0.52 (U) / 0.30 / 1.44 / 1.19, whole 0.70, $1,291 a year, worst drop $2,028, 1773 trades.

| | As sent | Lab pick |
|---|---|---|
| Trades on the same day and side as #7 / other side / no #7 trade | 52% / 1% / 47% | 59% / 1% / 41% |
| Of the same-side ones, entered before #7 | 26% | 19% |
| $ a trade: same side / other side / no #7 trade | $19 / -$30 / -$9 | $12 / -$26 / -$11 |
| Daily P&L correlation | 0.30 | 0.39 |
| 1 MNQ of each: Sharpe U / p1 / p2 / p3 / whole | 0.51 / 0.43 / 1.74 / 0.96 / 0.83 | 0.51 / 0.33 / 1.46 / 0.61 / 0.65 |
| 1 MNQ of each: $ a year, worst drop | $1,952, $2,708 | $1,553, $3,114 |
| What it earns beyond #7 (t value; 2 is the usual bar) | 1.6 | 0.2 |

Half of its trades are the same bet as #7; the other half lose. As sent the pair is a little better than #7 alone, with the pick a little worse.

## Benchmarks

| | U | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| Holding 1 MNQ | 1.03 | 1.07 | 0.53 | 0.96 | 0.91 | $3,383 | $11,785 |
| Long every 09:30-16:00 | -0.05 | 0.23 | 0.56 | 0.21 | 0.32 | $906 | $8,540 |
| #54 (holds for weeks) | - | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |

## Sydney

Any time 01:35-07:55 Sydney summer, 23:35-05:55 winter. In October and mid-March to early April add one hour to the winter times.

## Checks

- 3170 session days (28 half days). Tests: tests/test_i11b_rules.py (22: hand-made fills, plain-loop copies of the rules, no look-ahead,
  flat by the session end, one trade a day). On four 10-year random walks the rules make about nothing before costs and lose after costs:
  I21 strict 0.06 before, -0.35 after (mean Sharpe).
- The script text itself was run bar by bar in the lab's home-made Pine reader on the lab's own bars: pick, last 400 days: 181 of 181 trades the same; as sent, last 500 days: 252 of 252 (exits within 0.13 point).
- The script has NOT been compiled or run on TradingView.
- Data: Dukascopy CFD prices, not CME futures; the 22 Feb - 22 May 2013 hole has no trades.
