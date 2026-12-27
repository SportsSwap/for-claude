# I24 Early trend + efficiency ratio (MNQ, 5-minute candles) - PASSED the declared bar
(tester i11b, 2026-12-28; rules in ../DECLARATION.md; 2026 never read; not run on TradingView)

**As sent, on the years the sender never saw (Dec 2012 - Apr 2019): it made money, but little: Sharpe 0.36, $117 a year on
1 MNQ.** Over the whole span as sent: 0.73, $806 a year.
**The lab's pick (efficiency ratio 0.5, trail 5 ATR) passed every declared bar**: Sharpe 0.84 / 1.49 / 1.02, $1,098 a year,
$21.75 a trade, worst drop $1,153. It is the only one of these four rules to pass.

Read this with it:
- The sender chose the rule after looking at May 2019 - Dec 2025, so p2 and p3 are not clean evidence. The clean years are
  positive for all 9 versions, but at small dollars (the index was at 2,700-7,700).
- The efficiency setting matters. Outside the grid (report-only), 0.6 drops p3 to Sharpe 0.12. The trail hardly matters
  (5, 7 or no trail at all: 1.02 / 0.94 / 0.99 whole span), so the edge is the entry, held most of the day.
- Trend days do the work: about 42% of trades win. Most dollars came in 2021, 2022 and 2024.
- The deflated Sharpe over every trial the lab ever ran is not passed (0.66, 0.95 needed); over the 177 tries of this
  family it is (0.97).
- Per dollar of drop it is far better than holding MNQ; in dollars it makes about a third of holding ($1,098 vs $3,383).

## The numbers (1 MNQ, real costs of 1.12 points a round trip)

| | As sent: ER0.4_trail3.5 | | | Lab pick: ER0.5_trail5 | | |
|---|---|---|---|---|---|---|
| Period | Sharpe strict / TradingView way | $ a year | trades | Sharpe strict / TradingView way | $ a year | trades |
| Dec 2012-Apr 2019 (unseen by the sender) | 0.36 / 0.36 | $117 | 358 | 0.73 / 0.73 | $344 | 302 |
| p1 Dec 2012-Sep 2021 (picks) | 0.49 / 0.49 | $343 | 493 | 0.84 / 0.84 | $622 | 424 |
| p2 Oct 2021-Jul 2024 | 1.14 / 1.14 | $1,681 | 187 | 1.49 / 1.49 | $2,307 | 152 |
| p3 Aug 2024-Dec 2025 | 1.12 / 1.12 | $1,940 | 95 | 1.02 / 1.02 | $1,643 | 84 |
| whole span | 0.73 / 0.73 | $806 | 775 | 1.02 / 1.02 | $1,098 | 660 |

The strict and the TradingView way give the same trades here (no target in this rule, so nothing can differ).

| | As sent | Lab pick |
|---|---|---|
| $ a trade, win rate | $13.60, 41% | $21.75, 42% |
| Trades a year, held (median) | 59, 101 min | 50, 168 min |
| Exits: stop / target / time | 722 / 0 / 53 | 508 / 0 / 152 |
| Worst drop (on U), worst month | $1,231 ($741), -$893 | $1,153 ($603), -$753 |
| Longest losing streak | 9 | 9 |
| Total, without the best 1% of trades | $10,539, $5,430 | $14,357, $9,828 |
| Buys / sells | 422: $7,101 / 353: $3,437 | 359: $9,012 / 301: $5,345 |
| Whole-span Sharpe at: 2x cost / bad fills / 0.005% / 0.02% / sender's 2 points | 0.52 / 0.54 / 0.88 / 0.67 / 0.56 | 0.86 / 0.87 / 1.14 / 0.97 / 0.89 |
| 1 NNQ (2.25 points a trade), $ a year | $67 | $98 |
| Reshuffled trade order (10,000): worst drop median, 95% | $1,789, $2,801 | $1,541, $2,408 |
| Slot shuffle p: alone / this rule's 9 versions / my 4 rules | 0.002 / 0.002 / 0.013 | 0.001 / 0.001 / 0.001 |
| t-test p, allowance for 177 tries: on % / on R | 1.000 / 0.257 | 0.048 / 0.012 |
| Deflated Sharpe: all lab trials / this family (0.95 needed) | 0.24 / 0.76 | 0.66 / 0.97 |
| Daily correlation with holding MNQ | 0.00 | -0.02 |

Slot shuffle: 1000 draws (each minute swapped with the same minute of another day of the same year). Over all 11 rules together was not
worked out here (the other rules are with other testers). Counting this tester's report-only tries as well, the t-test p of
the pick is 0.056 on % and 0.015 on R.

## Dollars per year

| | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As sent | $7 | -$44 | $83 | $547 | $183 | $75 | -$523 | $651 | $161 | $3,080 | $2,456 | $107 | $3,408 | $348 |
| Lab pick | $0 | -$33 | $40 | $669 | $186 | $201 | $570 | $493 | $1,007 | $3,317 | $4,378 | $153 | $2,832 | $543 |

## All 9 versions (strict, real cost)

| Version | U | p1 | p2 | p3 | whole | p1 score | trades | $ a year |
|---|---|---|---|---|---|---|---|---|
| ER0.3_trail2.5 | 0.25 | 0.37 | 0.93 | 0.76 | 0.56 | 0.40 | 872 | $577 |
| ER0.3_trail3.5 | 0.34 | 0.25 | 0.84 | 0.83 | 0.47 | 0.39 | 872 | $548 |
| ER0.3_trail5 | 0.60 | 0.44 | 0.95 | 0.41 | 0.57 | 0.47 | 872 | $649 |
| ER0.4_trail2.5 | 0.27 | 0.59 | 1.16 | 0.97 | 0.78 | 0.56 | 775 | $755 |
| ER0.4_trail3.5 (as sent) | 0.36 | 0.49 | 1.14 | 1.12 | 0.73 | 0.54 | 775 | $806 |
| ER0.4_trail5 | 0.70 | 0.73 | 1.04 | 0.74 | 0.81 | 0.63 | 775 | $885 |
| ER0.5_trail2.5 | 0.47 | 0.79 | 1.59 | 0.83 | 1.00 | 0.67 | 660 | $868 |
| ER0.5_trail3.5 | 0.42 | 0.62 | 1.70 | 1.18 | 0.97 | 0.69 | 660 | $998 |
| ER0.5_trail5 (PICK) | 0.73 | 0.84 | 1.49 | 1.02 | 1.02 | 0.73 | 660 | $1,098 |

Versions that made money: U 9/9, p1 9/9, p2 9/9, p3 9/9, all 9/9.

## What the filters do, and report-only variants

| Variant | trades | U | p1 | p2 | p3 | whole | $ a year | $ a trade |
|---|---|---|---|---|---|---|---|---|
| as sent: without the noise band | 1080 | 0.34 | 0.48 | 0.92 | 0.87 | 0.64 | $748 | $9 |
| as sent: REMOVED by the noise band | 373 | 0.22 | 0.28 | 0.12 | 0.57 | 0.27 | $141 | $5 |
| as sent: without the efficiency ratio | 1007 | 0.29 | 0.33 | 1.20 | 0.33 | 0.57 | $757 | $10 |
| as sent: REMOVED by the efficiency ratio | 284 | 0.09 | -0.10 | 0.66 | -2.24 | -0.03 | -$49 | -$2 |
| as sent: without the average slope | 777 | 0.31 | 0.46 | 1.14 | 1.12 | 0.71 | $799 | $13 |
| as sent: REMOVED by the average slope | 2 | -0.46 | -0.39 | 0.00 | 0.00 | -0.32 | -$7 | -$46 |
| pick: without the noise band | 900 | 0.85 | 0.92 | 1.35 | 0.65 | 1.01 | $1,116 | $16 |
| pick: REMOVED by the noise band | 300 | 0.56 | 0.52 | 0.06 | 0.19 | 0.35 | $132 | $6 |
| pick: without the efficiency ratio | 1007 | 0.59 | 0.47 | 1.22 | -0.17 | 0.61 | $778 | $10 |
| pick: REMOVED by the efficiency ratio | 404 | 0.22 | -0.07 | 0.59 | -1.98 | -0.01 | -$100 | -$3 |
| pick: without the average slope | 661 | 0.69 | 0.81 | 1.49 | 1.02 | 1.01 | $1,092 | $22 |
| pick: REMOVED by the average slope | 1 | -0.41 | -0.35 | 0.00 | 0.00 | -0.28 | -$6 | -$81 |
| pick: outside the grid: ER 0.6, trail 5 | 532 | 0.43 | 0.66 | 1.45 | 0.12 | 0.82 | $787 | $19 |
| pick: outside the grid: ER 0.6, trail 7 | 532 | 0.33 | 0.57 | 1.28 | -0.13 | 0.70 | $696 | $17 |
| pick: outside the grid: ER 0.5, trail 7 | 660 | 0.73 | 0.80 | 1.33 | 0.82 | 0.94 | $1,021 | $20 |
| pick: outside the grid: ER 0.5, no trail | 660 | 0.74 | 0.79 | 1.54 | 0.84 | 0.99 | $1,095 | $22 |

(A removed trade can also be a later or earlier entry on the same day: dropping a condition moves some entries.) The efficiency ratio is
the filter that earns its place; the noise band removes weak but not losing trades; the average slope removes 1-2 trades in 13 years.

## Against the lab's noise-area rule (testing page #7, same costs and years)

#7 alone: Sharpe 0.52 (U) / 0.30 / 1.44 / 1.19, whole 0.70, $1,291 a year, worst drop $2,028, 1773 trades.

| | As sent | Lab pick |
|---|---|---|
| Trades on the same day and side as #7 / other side / no #7 trade | 66% / 1% / 32% | 69% / 1% / 30% |
| Of the same-side ones, entered before #7 | 93% | 93% |
| $ a trade: same side / other side / no #7 trade | $45 / -$74 / -$47 | $53 / -$59 / -$48 |
| Daily P&L correlation | 0.35 | 0.39 |
| 1 MNQ of each: Sharpe U / p1 / p2 / p3 / whole | 0.53 / 0.45 / 1.57 / 1.49 / 0.86 | 0.70 / 0.62 / 1.73 / 1.47 / 0.99 |
| 1 MNQ of each: $ a year, worst drop | $2,097, $2,164 | $2,389, $2,230 |
| What it earns beyond #7 (t value; 2 is the usual bar) | 1.9 | 2.9 |

Alike in direction, but not the same trade: on 7 days of 10 both go the same way, I24 usually first and with a tighter stop. It adds something:
the pair beats #7 alone in every period, and the pick's extra return is significant. A day when #7 later agrees is a trend day, which is
only known afterwards - it cannot be used as a filter for I24.

## Benchmarks

| | U | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| Holding 1 MNQ | 1.03 | 1.07 | 0.53 | 0.96 | 0.91 | $3,383 | $11,785 |
| Long every 09:30-16:00 | -0.05 | 0.23 | 0.56 | 0.21 | 0.32 | $906 | $8,540 |
| #54 (holds for weeks) | - | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |

## Sydney

Entries 01:45-02:00 Sydney summer, 23:45-24:00 winter; closed by 08:00 / 06:00. In October and mid-March to early April add one hour to the winter times.

## Checks

- 3170 session days (28 half days). Tests: tests/test_i11b_rules.py (22: hand-made fills, plain-loop copies of the rules, no look-ahead,
  flat by the session end, one trade a day). On four 10-year random walks the rules make about nothing before costs and lose after costs:
  I24 strict -0.05 before, -0.31 after (mean Sharpe).
- A second, separately written plain-loop program re-made every trade of the pick and of the version as sent from the raw minutes: identical.
- The script text itself was run bar by bar in the lab's home-made Pine reader on the lab's own 5-minute bars: pick, last 1,500 days: 316 of 316 trades with the same day, side and entry; 315 of 316 exits within 0.13 point (one stop missed by less than a tick in the lab was hit after rounding to the tick: $12,707 vs $12,932). As sent, last 700 days: 180 of 180.
- The script has NOT been compiled or run on TradingView.
- Data: Dukascopy CFD prices, not CME futures; the 22 Feb - 22 May 2013 hole has no trades. Real fills were not checked.

## Added 2026-12-28 after the independent check (../VERIFY_I24.md)
The luck value over all 82 versions of the 11 rules, not worked out above, is p 0.006-0.008 for the pick (a pass) and
0.050-0.062 as sent (on the line). The rebuild matched the numbers and found no look-ahead. On the clean years as sent:
Sharpe 0.35, about $126 a year, t 0.9 - not distinguishable from luck. It is a close cousin of the noise area (#7).
