# I09 Abnormal-day momentum (MNQ) - NEAR-MISS - failed the 30-trades-per-period bar
(tester i11b, 2026-12-28; rules in ../DECLARATION.md; 2026 never read; not run on TradingView)

**As sent (decide at 14:00, 1.5 stdev), on the years the sender never saw: it made money: Sharpe 0.57, $242 a year on 1 MNQ**
(first possible trade in September 2013: 120 days of history are needed). But 2020 and 2021 gave it all back: whole span
Sharpe 0.24, $187 a year, worst drop $3,304.
**The lab's pick (decide at 15:00, 2 stdev) reaches every Sharpe bar**: 0.78 / 0.67 / 1.16, $426 a year, $40.99 a trade, worst drop
only $696. **It fails because it trades too rarely**: 27 trades in p2 and 18 in p3 (30 needed). The slot shuffle is passed;
the t-test with the allowance for all tries is not.

- All 9 versions have a Sharpe above zero in every period (as sent only just in p1, where it lost $71 a year in dollars). 15:00 was the best decision time in p1.
- The stop (0.5 daily ATR) hardly matters: only 8 of the pick's 136 trades hit it.
- The band is what works: riding ORDINARY days to the close the same way loses on U and p1 and makes next to nothing overall (table below).
- As sent it is mostly the lab's noise-area rule (#7) entered later: 84% same day and side.

## The numbers (1 MNQ, real costs of 1.12 points a round trip)

| | As sent: at14:00_k1.5 | | | Lab pick: at15:00_k2 | | |
|---|---|---|---|---|---|---|
| Period | Sharpe strict / TradingView way | $ a year | trades | Sharpe strict / TradingView way | $ a year | trades |
| Dec 2012-Apr 2019 (unseen by the sender) | 0.57 / 0.57 | $242 | 123 | 0.94 / 0.94 | $229 | 69 |
| p1 Dec 2012-Sep 2021 (picks) | 0.04 / 0.04 | -$71 | 169 | 0.78 / 0.78 | $242 | 91 |
| p2 Oct 2021-Jul 2024 | 0.99 / 0.99 | $815 | 49 | 0.67 / 0.67 | $418 | 27 |
| p3 Aug 2024-Dec 2025 | 0.30 / 0.30 | $534 | 31 | 1.16 / 1.16 | $1,587 | 18 |
| whole span | 0.24 / 0.24 | $187 | 249 | 0.81 / 0.81 | $426 | 136 |

The strict and the TradingView way give the same trades here (no target in this rule, so nothing can differ).

| | As sent | Lab pick |
|---|---|---|
| $ a trade, win rate | $9.80, 49% | $40.99, 60% |
| Trades a year, held (median) | 19, 120 min | 10, 60 min |
| Exits: stop / target / time | 44 / 0 / 205 | 8 / 0 / 128 |
| Worst drop (on U), worst month | $3,304 ($456), -$993 | $696 ($231), -$616 |
| Longest losing streak | 9 | 4 |
| Total, without the best 1% of trades | $2,440, $78 | $5,575, $4,055 |
| Buys / sells | 84: $707 / 165: $1,733 | 37: $1,901 / 99: $3,674 |
| Whole-span Sharpe at: 2x cost / bad fills / 0.005% / 0.02% / sender's 2 points | 0.16 / 0.17 / 0.29 / 0.22 / 0.18 | 0.74 / 0.75 / 0.85 / 0.79 / 0.76 |
| 1 NNQ (2.25 points a trade), $ a year | $14 | $40 |
| Reshuffled trade order (10,000): worst drop median, 95% | $2,165, $3,411 | $848, $1,373 |
| Slot shuffle p: alone / this rule's 9 versions / my 4 rules | 0.102 / 0.405 / 0.632 | 0.001 / 0.005 / 0.006 |
| t-test p, allowance for 177 tries: on % / on R | 1.000 / 1.000 | 0.683 / 0.221 |
| Deflated Sharpe: all lab trials / this family (0.95 needed) | 0.00 / 0.04 | 0.05 / 0.62 |
| Daily correlation with holding MNQ | -0.04 | -0.09 |

Slot shuffle: 1000 draws (each minute swapped with the same minute of another day of the same year). Over all 11 rules together was not
worked out here (the other rules are with other testers). Counting this tester's report-only tries as well, the t-test p of
the pick is 0.807 on % and 0.261 on R.

## Dollars per year

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As sent | $65 | -$96 | $48 | -$141 | $206 | $1,562 | -$171 | -$1,406 | -$1,241 | $3,192 | $343 | -$1,424 | $1,503 |
| Lab pick | $52 | $26 | $177 | -$131 | $24 | $1,324 | $1 | $664 | -$337 | $1,271 | -$49 | $196 | $2,355 |

## All 9 versions (strict, real cost)

| Version | U | p1 | p2 | p3 | whole | p1 score | trades | $ a year |
|---|---|---|---|---|---|---|---|---|
| at13:00_k1 | 0.62 | 0.36 | 1.03 | 1.55 | 0.73 | 0.28 | 538 | $1,036 |
| at13:00_k1.5 | 0.58 | 0.42 | 0.38 | 1.29 | 0.57 | 0.27 | 201 | $617 |
| at13:00_k2 | 0.34 | 0.26 | 0.24 | 1.05 | 0.35 | 0.32 | 78 | $211 |
| at14:00_k1 | 0.53 | 0.06 | 1.27 | 0.93 | 0.42 | 0.23 | 619 | $487 |
| at14:00_k1.5 (as sent) | 0.57 | 0.04 | 0.99 | 0.30 | 0.24 | 0.32 | 249 | $187 |
| at14:00_k2 | 0.61 | 0.27 | 0.41 | 0.93 | 0.38 | 0.34 | 102 | $253 |
| at15:00_k1 | 0.71 | 0.46 | 1.00 | 0.47 | 0.58 | 0.44 | 663 | $493 |
| at15:00_k1.5 | 1.14 | 0.79 | 0.76 | 0.78 | 0.78 | 0.52 | 298 | $474 |
| at15:00_k2 (PICK) | 0.94 | 0.78 | 0.67 | 1.16 | 0.81 | 0.61 | 136 | $426 |

Versions that made money: U 9/9, p1 9/9, p2 9/9, p3 9/9, all 9/9.

## What the filters do, and report-only variants

| Variant | trades | U | p1 | p2 | p3 | whole | $ a year | $ a trade |
|---|---|---|---|---|---|---|---|---|
| as sent: no stop | 249 | 0.47 | -0.04 | 0.89 | 0.33 | 0.15 | $163 | $9 |
| as sent: same-time-of-day stdev, 20 days | 465 | 0.54 | -0.17 | 0.41 | 0.94 | 0.10 | $82 | $2 |
| as sent: REMOVED by the band: ordinary days | 2774 | -1.15 | -0.52 | 0.20 | 0.16 | -0.24 | $46 | $0 |
| pick: no stop | 136 | 0.96 | 0.48 | 0.58 | 1.69 | 0.63 | $430 | $41 |
| pick: same-time-of-day stdev, 20 days | 227 | 1.07 | 0.61 | -0.04 | 1.01 | 0.54 | $254 | $15 |
| pick: REMOVED by the band: ordinary days | 2888 | -1.25 | -0.65 | 1.34 | -0.99 | -0.16 | $171 | $1 |

## Against the lab's noise-area rule (testing page #7, same costs and years)

#7 alone: Sharpe 0.52 (U) / 0.30 / 1.44 / 1.19, whole 0.70, $1,291 a year, worst drop $2,028, 1773 trades.

| | As sent | Lab pick |
|---|---|---|
| Trades on the same day and side as #7 / other side / no #7 trade | 84% / 0% / 15% | 90% / 1% / 10% |
| Of the same-side ones, entered before #7 | 6% | 3% |
| $ a trade: same side / other side / no #7 trade | $14 / $110 / -$15 | $39 / $71 / $57 |
| Daily P&L correlation | 0.35 | 0.34 |
| 1 MNQ of each: Sharpe U / p1 / p2 / p3 / whole | 0.64 / 0.24 / 1.54 / 1.04 / 0.63 | 0.73 / 0.52 / 1.47 / 1.30 / 0.85 |
| 1 MNQ of each: $ a year, worst drop | $1,478, $3,105 | $1,718, $1,951 |
| What it earns beyond #7 (t value; 2 is the usual bar) | -0.0 | 2.1 |

As sent it is a late, smaller copy of #7 and adds nothing (the pair is worse than #7 alone over the whole span). The pick is also the same bet,
90% same day and side, entered much later; it adds a little because its few trades are good ones.

## Benchmarks

| | U | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| Holding 1 MNQ | 1.03 | 1.07 | 0.53 | 0.96 | 0.91 | $3,383 | $11,785 |
| Long every 09:30-16:00 | -0.05 | 0.23 | 0.56 | 0.21 | 0.32 | $906 | $8,540 |
| #54 (holds for weeks) | - | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |

## Sydney

Pick: in at 07:00 Sydney summer / 05:00 winter, out an hour later. As sent: in one hour earlier. In October and mid-March to early April add one hour to the winter times.

## Checks

- 3170 session days (28 half days). Tests: tests/test_i11b_rules.py (22: hand-made fills, plain-loop copies of the rules, no look-ahead,
  flat by the session end, one trade a day). On four 10-year random walks the rules make about nothing before costs and lose after costs:
  I09 strict -0.02 before, -0.20 after (mean Sharpe).
- A second, separately written plain-loop program re-made every trade of the pick and of the version as sent from the raw minutes: identical.
- The script text itself was run bar by bar in the lab's home-made Pine reader on the lab's own bars: pick, last 400 days: 21 of 21 trades the same; as sent, last 700 days: 45 of 45 (exits within 0.13 point).
- The script has NOT been compiled or run on TradingView.
- Data: Dukascopy CFD prices, not CME futures; the 22 Feb - 22 May 2013 hole has no trades.
