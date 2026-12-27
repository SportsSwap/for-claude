# I22 08:00-open reversion (MNQ, 1-minute candles, extended hours) - FAILED - first screen
(tester i11b, 2026-12-28; rules in ../DECLARATION.md; 2026 never read; not run on TradingView)

**As sent, on the years the sender never saw: about break-even: Sharpe 0.20, $34 a year on 1 MNQ.** Whole span as sent:
0.11, $94 a year, and it lost in p1 as a whole (-0.29).
**The lab's pick (0.75 stdev, out at 11:00) trades 4 times a year** and fails: 0.15 / 0.75 / -0.75, $46 a year; p1 score 0.05 (0.3
needed), luck tests failed, far fewer than 30 trades in p2 and p3.

- Only 2022 made real money ($1,313 of the $1,235 total as sent).
- The stop at 1 stdev hurts: as sent without it Sharpe 0.47 and $368 a year (report-only, still p1 0.19: no pass).
- Decided at 09:35 on a 5-minute chart instead of 09:31: nothing left ($71 a year, U negative).
- 69 days without 08:00 prices were skipped (18 in Dec 2012, 36 in 2013, 9 in 2014, 6 later).

## The numbers (1 MNQ, real costs of 1.12 points a round trip)

| | As sent: k0.5_out12:00 | | | Lab pick: k0.75_out11:00 | | |
|---|---|---|---|---|---|---|
| Period | Sharpe strict / TradingView way | $ a year | trades | Sharpe strict / TradingView way | $ a year | trades |
| Dec 2012-Apr 2019 (unseen by the sender) | 0.20 / 0.20 | $34 | 65 | 0.34 / 0.34 | $19 | 18 |
| p1 Dec 2012-Sep 2021 (picks) | -0.29 / -0.29 | -$87 | 102 | 0.15 / 0.15 | $4 | 31 |
| p2 Oct 2021-Jul 2024 | 0.80 / 0.80 | $653 | 60 | 0.75 / 0.75 | $318 | 14 |
| p3 Aug 2024-Dec 2025 | 0.02 / 0.02 | $106 | 23 | -0.75 / -0.75 | -$233 | 8 |
| whole span | 0.11 / 0.11 | $94 | 185 | 0.27 / 0.27 | $46 | 53 |

The strict and the TradingView way give the same trades here (no 1-minute bar ever held both the stop and the target).

| | As sent | Lab pick |
|---|---|---|
| $ a trade, win rate | $6.68, 38% | $11.35, 26% |
| Trades a year, held (median) | 14, 21 min | 4, 6 min |
| Exits: stop / target / time | 107 / 55 / 23 | 39 / 10 / 4 |
| Worst drop (on U), worst month | $1,317 ($425), -$498 | $738 ($104), -$188 |
| Longest losing streak | 12 | 8 |
| Total, without the best 1% of trades | $1,235, $309 | $601, $69 |
| Buys / sells | 102: $1,066 / 83: $169 | 29: $941 / 24: -$340 |
| Whole-span Sharpe at: 2x cost / bad fills / 0.005% / 0.02% / sender's 2 points | 0.01 / 0.04 / 0.17 / 0.06 / 0.03 | 0.21 / 0.22 / 0.31 / 0.25 / 0.22 |
| 1 NNQ (2.25 points a trade), $ a year | $6 | $4 |
| Reshuffled trade order (10,000): worst drop median, 95% | $1,475, $2,346 | $599, $943 |
| Slot shuffle p: alone / this rule's 9 versions / my 4 rules | 0.200 / 0.486 / 0.866 | 0.108 / 0.215 / 0.573 |
| t-test p, allowance for 177 tries: on % / on R | 1.000 / 1.000 | 1.000 / 1.000 |
| Deflated Sharpe: all lab trials / this family (0.95 needed) | 0.00 / 0.06 | 0.00 / 0.13 |
| Daily correlation with holding MNQ | -0.03 | -0.03 |

Slot shuffle: 1000 draws (each minute swapped with the same minute of another day of the same year). Over all 11 rules together was not
worked out here (the other rules are with other testers). Counting this tester's report-only tries as well, the t-test p of
the pick is 1.000 on % and 1.000 on R.

## Dollars per year

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As sent | $84 | $46 | -$124 | -$35 | -$156 | $282 | -$259 | -$170 | -$589 | $1,313 | $495 | $220 | $127 |
| Lab pick | $25 | $50 | -$43 | -$24 | -$11 | $62 | -$20 | $177 | -$183 | $784 | $186 | -$288 | -$112 |

## All 9 versions (strict, real cost)

| Version | U | p1 | p2 | p3 | whole | p1 score | trades | $ a year |
|---|---|---|---|---|---|---|---|---|
| k0.25_out11:00 | 0.09 | 0.14 | 0.56 | -0.70 | 0.17 | -0.05 | 805 | $60 |
| k0.25_out12:00 | -0.08 | -0.17 | 0.39 | -0.60 | -0.05 | -0.17 | 805 | -$78 |
| k0.25_out13:00 | -0.19 | -0.35 | 0.60 | -0.46 | -0.08 | -0.25 | 805 | -$48 |
| k0.5_out11:00 | 0.27 | -0.12 | 0.93 | 0.28 | 0.28 | -0.03 | 185 | $176 |
| k0.5_out12:00 (as sent) | 0.20 | -0.29 | 0.80 | 0.02 | 0.11 | -0.14 | 185 | $94 |
| k0.5_out13:00 | 0.25 | -0.23 | 0.78 | 0.22 | 0.16 | -0.20 | 185 | $120 |
| k0.75_out11:00 (PICK) | 0.34 | 0.15 | 0.75 | -0.75 | 0.27 | 0.05 | 53 | $46 |
| k0.75_out12:00 | 0.29 | 0.12 | 0.58 | -0.89 | 0.18 | 0.02 | 53 | $23 |
| k0.75_out13:00 | 0.24 | 0.09 | 0.54 | -0.89 | 0.15 | -0.01 | 53 | $16 |

Versions that made money: U 7/9, p1 4/9, p2 9/9, p3 3/9, all 7/9.

## What the filters do, and report-only variants

| Variant | trades | U | p1 | p2 | p3 | whole | $ a year | $ a trade |
|---|---|---|---|---|---|---|---|---|
| as sent: no stop | 206 | 0.27 | 0.18 | 1.09 | 0.00 | 0.47 | $368 | $23 |
| as sent: decided at the 09:35 close (5-minute chart) | 299 | -0.43 | -0.46 | 1.17 | -0.54 | 0.02 | $71 | $3 |
| as sent: target must be passed by 1 tick | 185 | 0.20 | -0.29 | 0.67 | 0.02 | 0.07 | $72 | $5 |
| as sent: REMOVED by the band: days inside it | 2855 | -0.98 | -0.99 | -1.14 | -1.67 | -1.10 | -$1,513 | -$7 |
| pick: no stop | 74 | 0.32 | 0.44 | 1.26 | -0.42 | 0.63 | $232 | $41 |
| pick: decided at the 09:35 close (5-minute chart) | 56 | -0.34 | -0.44 | 0.49 | 0.50 | 0.08 | $43 | $10 |
| pick: target must be passed by 1 tick | 53 | 0.35 | 0.15 | 0.75 | -0.75 | 0.27 | $46 | $11 |
| pick: REMOVED by the band: days inside it | 2987 | -0.69 | -0.77 | -0.63 | -1.45 | -0.80 | -$1,062 | -$5 |

## Against the lab's noise-area rule (testing page #7, same costs and years)

#7 alone: Sharpe 0.52 (U) / 0.30 / 1.44 / 1.19, whole 0.70, $1,291 a year, worst drop $2,028, 1773 trades.

| | As sent | Lab pick |
|---|---|---|
| Trades on the same day and side as #7 / other side / no #7 trade | 15% / 34% / 51% | 8% / 38% / 55% |
| Of the same-side ones, entered before #7 | 100% | 100% |
| $ a trade: same side / other side / no #7 trade | $70 / -$51 / $27 | $84 / -$28 / $28 |
| Daily P&L correlation | -0.03 | -0.02 |
| 1 MNQ of each: Sharpe U / p1 / p2 / p3 / whole | 0.56 / 0.22 / 1.59 / 1.20 / 0.71 | 0.55 / 0.32 / 1.55 / 1.15 / 0.73 |
| 1 MNQ of each: $ a year, worst drop | $1,386, $2,445 | $1,337, $2,009 |
| What it earns beyond #7 (t value; 2 is the usual bar) | 0.5 | 1.0 |

The opposite kind of trade (fades the morning move), so no overlap to speak of, but it earns too little to add anything.

## Benchmarks

| | U | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| Holding 1 MNQ | 1.03 | 1.07 | 0.53 | 0.96 | 0.91 | $3,383 | $11,785 |
| Long every 09:30-16:00 | -0.05 | 0.23 | 0.56 | 0.21 | 0.32 | $906 | $8,540 |
| #54 (holds for weeks) | - | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |

## Sydney

In at 01:31 Sydney summer / 23:31 winter, out by 03:00 / 01:00 (pick) or an hour later (as sent). In October and mid-March to early April add one hour to the winter times.

## Checks

- 3170 session days (28 half days). Tests: tests/test_i11b_rules.py (22: hand-made fills, plain-loop copies of the rules, no look-ahead,
  flat by the session end, one trade a day). On four 10-year random walks the rules make about nothing before costs and lose after costs:
  I22 strict -0.08 before, -0.28 after (mean Sharpe).
- The script text itself was run bar by bar in the lab's home-made Pine reader on the lab's own 1-minute bars: pick, last 400 days: 9 of 9 trades the same; as sent, last 700 days: 50 of 50 (exits within 0.13 point).
- The script has NOT been compiled or run on TradingView.
- Data: Dukascopy CFD prices, not CME futures; the 22 Feb - 22 May 2013 hole has no trades.
