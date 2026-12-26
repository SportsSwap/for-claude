# M11 KAMA system - PASSED all but the luck test (RESULTS, 2026-12-26, tester mom4d)

Rules exactly as in ../DECLARATION.md ("all 15 rules" addendum + the "mom4d" addendum, written before any run).
Data: Dukascopy Nasdaq-100 minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was never read. MNQ only.

## In plain words
- The idea: an average line (KAMA) that moves fast in clean trends and nearly stops in choppy markets. Buy when the line
  turns up by more than its usual wobble, get out when it turns down. Smaller size when the market is wild.
- 12 versions: daily or 4-hour bars, look-backs x 0.5 / 1 / 2, long only or long and short.
- **The pick** (chosen on 2013-Sep 2021 only): **4-hour bars, look-backs x 2, long only.** Sharpe 0.74 / 0.60 / 0.52
  (2013-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-2025). **About $1,970 a year** holding 0, 1 or 2 MNQ. Worst drop $8,600.
- **Holding 1 MNQ did better:** Sharpe 0.90 vs 0.68, $3,400 vs $1,970 a year (worst drop $11,800). #54 did better too: 0.84,
  $2,400 a year, worst drop $5,900.
- Shorting ruins it: all six long-and-short versions have a whole-span Sharpe between -0.50 and 0.39.
- **The luck test fails.** With each year's own moves in random order the same rule usually gets a Sharpe of about 0.76
  (real 0.68). Shuffled markets did at least this well 67% of the time for this version alone, and 99% counting
  that the best of its versions was picked. So most of the result is being long the Nasdaq while it rose.
- Verdict: **"PASSED all but the luck test"** (CLAUDE.md item 8), but worse than holding and worse than #54. No reason
  found to prefer it over #54. Script: candidate.pine.

## Pass bar
| Check | Result | |
|---|---|---|
| Old-years gate: as-sent version, ^NDX 1993-2012, long only, 0.02% | Sharpe 0.39, sum +121% (holding 0.49, +292%) | PASS |
| First screen: p1 robust Sharpe >= 0.3 | 0.76 | PASS |
| Sharpe >= 0.5 in BOTH p2 and p3, real cost | 0.60 and 0.52 | PASS |
| Positive in p2 and p3 | 0.60 and 0.52 | PASS |
| Positive at 0.02% cost | 0.74 / 0.59 / 0.50 | PASS |
| Slot-shuffle luck test p <= 0.05 | single p 0.674; over the rule's 12 versions 0.987; over all 30 0.999 | FAIL |
| Bonferroni t-test (186 versions), daily P&L | t 2.47, p 0.014 -> 1.00 (x 30: 0.41) | FAIL |
| Deflated Sharpe >= 0.95 | 0.355 (186 trials), 0.0110 (all 288,765 lab trials) | FAIL |
| Beats simply holding MNQ (whole-span Sharpe, and not worse in p2 and p3) | 0.68 vs 0.90; p2 0.60 vs 0.53, p3 0.52 vs 0.94 | FAIL |
| Beats the #54 momentum-cross pick (whole-span Sharpe) | 0.68 vs 0.84 | FAIL |

No limit, target or intrabar stop orders are used (every order is a market order at the next open), so the TradingView way
of counting fills and the strict lab way give the same numbers.

## The pick next to holding and #54 (1 MNQ base, real cost: 1.12 points a round trip per contract)
| | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| **M11_4h_x2_L** | 0.74 | 0.60 | 0.52 | 0.68 | $1,966 | $8,575 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | $11,768 |
| #54 momentum cross (4h, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| as sent: daily, x1, long only | 0.55 | 0.48 | 0.92 | 0.57 | $2,098 | $8,884 |
| as sent: daily, x1, long/short | -0.13 | 0.20 | 0.38 | -0.00 | $1,005 | $10,191 |
| the pick at 5x size, per contract (report only) | 0.84 | 0.85 | 0.62 | 0.81 | $2,294 | $7,770 |

- Worst month -$2,584. Longest losing streak 7 trades (a trade = flat to flat; size changes inside it are not counted).
- 179 trades, win rate 40%, average $144. 407 orders in all (31 a year, size changes included).
- Held (calendar days): 10% under 1, 25% under 4, median 11, 75% under 22, longest 99.
- In the market 63% of bars; contracts 0 / 1 / 2 on 37% / 48% / 15% of bars (average 0.78).
- Without the best 1% of trades (2): $16,517 in total instead of $25,715. Without the best 1% of days (34): -$274 a year (Sharpe 0.14); an index holder has the same dependence on a few big days.
- Buys 179 trades $25,715; sells 0 (long-only pick). Daily correlation: with holding 0.56, with #54 0.74.
- Nasdaq's average day while the rule was in / out: p1 +0.087% / +0.065%, p2 +0.120% / -0.061%, p3 +0.114% / +0.012%.

| Cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| real | 0.74 | 0.60 | 0.52 | 0.68 | $1,966 | $8,575 |
| 2x | 0.71 | 0.59 | 0.51 | 0.66 | $1,926 | $8,595 |
| bad fills +2 ticks a side | 0.72 | 0.59 | 0.51 | 0.66 | $1,930 | $8,592 |
| 0.005% | 0.76 | 0.60 | 0.52 | 0.70 | $1,988 | $8,574 |
| 0.02% | 0.74 | 0.59 | 0.50 | 0.68 | $1,932 | $8,627 |
| NNQ view (2.25 pts) | 0.71 | 0.59 | 0.51 | 0.66 | $193 | $859 |

| Year | Sharpe | $ (1 MNQ base) | $ holding 1 MNQ |
|---|---|---|---|
| 2013 | 0.22 | $196 | $1,320 |
| 2014 | 0.32 | $439 | $1,363 |
| 2015 | -0.88 | -$954 | $721 |
| 2016 | 0.12 | $26 | $465 |
| 2017 | 1.99 | $3,324 | $3,063 |
| 2018 | 0.19 | $186 | -$117 |
| 2019 | 2.05 | $4,524 | $4,812 |
| 2020 | 1.48 | $5,231 | $8,279 |
| 2021 | 0.59 | $2,282 | $6,918 |
| 2022 | -0.70 | -$3,375 | -$10,769 |
| 2023 | 2.02 | $7,865 | $11,730 |
| 2024 | 0.57 | $3,224 | $8,420 |
| 2025 | 0.48 | $2,748 | $8,430 |

## All 12 versions (versions.csv)
Positive at real cost: p1 9, p2 10, p3 10, all three 8 of 12. Name = rule, bar size, look-back scale, L long only / LS long and short.

| Version | robust p1 | p1 | p2 | p3 | whole | $ a year | worst drop | p1 orders | first held |
|---|---|---|---|---|---|---|---|---|---|
| M11_1D_x0.5_L | 0.39 | 0.23 | 0.04 | 0.47 | 0.21 | $580 | $11,360 | 319 | 2012-12-04 |
| M11_1D_x1_L | 0.46 | 0.55 | 0.48 | 0.92 | 0.57 | $2,098 | $8,884 | 150 | 2012-12-04 |
| M11_1D_x2_L | 0.57 | 0.60 | 0.68 | 1.17 | 0.67 | $2,683 | $6,340 | 110 | 2012-12-21 |
| M11_1D_x0.5_LS | -0.36 | -0.58 | -0.39 | -0.27 | -0.50 | -$2,032 | $28,850 | 355 | 2012-12-04 |
| M11_1D_x1_LS | -0.19 | -0.13 | 0.20 | 0.38 | -0.00 | $1,005 | $10,191 | 183 | 2012-12-04 |
| M11_1D_x2_LS | 0.01 | 0.15 | 0.41 | 0.82 | 0.28 | $2,190 | $9,597 | 119 | 2012-12-04 |
| M11_4h_x0.5_L | 0.67 | 0.55 | 0.89 | 0.28 | 0.60 | $1,785 | $8,448 | 1363 | 2013-05-28 |
| M11_4h_x1_L | 0.69 | 0.78 | 0.24 | 0.68 | 0.64 | $1,632 | $8,341 | 580 | 2013-05-28 |
| **M11_4h_x2_L** (pick) | 0.76 | 0.74 | 0.60 | 0.52 | 0.68 | $1,966 | $8,575 | 256 | 2013-05-28 |
| M11_4h_x0.5_LS | -0.06 | -0.21 | 0.76 | -0.28 | 0.01 | $394 | $13,046 | 1393 | 2013-05-28 |
| M11_4h_x1_LS | -0.02 | 0.08 | -0.21 | 0.36 | 0.05 | $90 | $16,973 | 609 | 2013-05-28 |
| M11_4h_x2_LS | 0.07 | 0.05 | 0.27 | 0.01 | 0.10 | $759 | $12,357 | 281 | 2013-05-28 |

## What each part of the rule does (report only, pick settings)
- The 6 x ATR stop never decided an exit in the pick: KAMA always turned first. Do not count on it to limit a loss.
- The noise filter did not earn its place: without it (every turn of KAMA counts) the result is slightly better, with about
  2.6 times the orders. This was looked at after the pick and is not a new pick.
- Trades of the no-filter rule, split at the moment of entry: the pick was already long at that close: 187 trades, $99 each (28% winners). The pick was not long yet: 313 trades, $26 each (26% winners). So the skipped trades were small winners on average, not losers.

| Variant | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| the pick | 0.74 | 0.60 | 0.52 | 0.68 | $1,966 | $8,575 |
| no stop | 0.74 | 0.60 | 0.52 | 0.68 | $1,966 | $8,575 |
| filter off (f = 0) | 0.81 | 0.69 | 0.55 | 0.75 | $2,039 | $6,844 |

## Luck tests
- Slot shuffle (1,500 draws; each year's own bar moves in random order): real Sharpe 0.68, shuffled median 0.76, 95% 1.04. Single p 0.674, over this rule's versions 0.987, over all 30 of this tester 0.999. (Not run jointly over all 186 versions of the 15 rules: that p could only be higher.) The year's drift stays in, so this asks whether the TIMING adds anything to being long in rising years.
- Day-shift placebo (1,400 circular shifts of the held contracts): median 0.66, 95% 0.92; single p 0.432, over this rule's versions 0.876, over 30 0.967.
- t-test: daily P&L t 2.47 (p 0.014, x 186 = 1.00); per trade t 2.12 (p 0.036, x 186 = 1.00).
- 10,000 reshuffles of the trade order: drop on closed trades real $5,570, median $5,553, 95% $8,860, worst $17,234. Of the monthly results: real $4,946, median $5,948, 95% $9,653, worst $17,207.
- Random walk (100 driftless 13-year walks on the real bar clock): pick's mean Sharpe +0.02 (+-0.03) before costs, -0.04 after - no edge out of nothing. With Nasdaq's own drift: +0.71 (holding 0.98), 95% 1.11 - that much comes from the drift alone.

## Placing it from Sydney
4-hour candles (from 18:00 New York) close at about 14:00, 18:00, 22:00, 02:00, 06:00, 09:00 Sydney (Nov-Mar) and 12:00, 16:00,
20:00, 00:00, 04:00, 07:00 (Apr-Sep). The order fills as the next candle opens - the same moment, or an hour later after the
17:00 New York close. **47% of the lab's orders came at 00:00-07:00 Sydney**, so it needs a TradingView alert sent to a broker,
or placing it at the next candle you are awake for (not tested).

## Notes on data and build
- 4h bars have no history before Dec 2012, so nothing is held until the look-backs are full (May 2013 here; the empty months count as
  zero days). **Data gap:** no overnight minutes for most of 2015, all of 2016-2017 and early 2018 (about 4 bars a day instead
  of 6). In those years the look-backs covered more days and the volatility estimate read about 20-30% too high (2016:
  0.21 against 0.16 on daily bars), so the size was too small. TradingView will differ most there. Sharpe 2015-2018 / 2019-2025: 0.46 / 0.88
  (holding 2019-2025: 0.94, #54: 1.19).
- Stop: checked on completed closes; the exit would be at the next open after the close that breaches it.
- Decided at a bar's close, filled at the next bar's open. No position was held over the Feb-May 2013 data hole.
- The CFD day ends about 16:15 New York, not 17:00.
- Checked: a second, separately written version of the signal matches on every bar, and another tester's simulator
  (mom4_core.backtest) gives the same Sharpes and dollars. No look-ahead (tested by cutting and by changing later bars).
- Pine differences that cannot be avoided: TradingView's futures prices and daily close (settlement) differ from the CFD; contract
  rolls; the start of the data. The Pine code was read line by line, but there is no Pine compiler here, so it has not been compiled.
- Code: scripts/research_bots/momentum4/mom4d_rules.py, mom4d_core.py, mom4d_run.py. Tests: tests/test_mom4d_rules.py,
  tests/test_mom4d_core.py. Files: versions.csv, report.json, pick_episodes.csv, random_walk.json, candidate.pine.
