# M13 Quality momentum - NEAR-MISS (failed Oct 2021-Jul 2024 and Aug 2024-2025) (RESULTS, 2026-12-26, tester mom4d)

Rules exactly as in ../DECLARATION.md ("all 15 rules" addendum + the "mom4d" addendum, written before any run).
Data: Dukascopy Nasdaq-100 minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was never read. MNQ only.

## In plain words
- The idea: follow the trend, with more size when it was built from many small up days (not a few jumps) and when it is
  speeding up, and half size when the last weeks are bending up too fast.
- 12 versions: daily or 4-hour bars, look-backs x 0.5 / 1 / 2, long only or long and short.
- **The pick** (chosen on 2013-Sep 2021 only): **daily bars, look-backs x 2, long only.** Sharpe 0.73 / 0.17 / 0.40 (2013-Sep
  2021 / Oct 2021-Jul 2024 / Aug 2024-2025). **About $2,250 a year** holding 0, 1 or 2 MNQ (1.24 on average).
- **It is a poor deal next to holding 1 MNQ:** Sharpe 0.59 vs 0.90, $2,250 vs $3,400 a year with a bigger average position,
  and the same worst drop ($11,300 vs $11,800). #54: 0.84, $2,400 a year, worst drop $5,900.
- It lost $2,600 in 2022 AND $4,700 in 2023, when holding made $11,700: it was out from late January 2022 until May 2023
  (missing the first part of the rebound), then went in and out many times in 2023 at a loss.
  In all three periods the Nasdaq's average day was better while the rule was OUT than while it was IN.
- Only 44 trades and 27% winners; a few very long holds make all the money.
- The clever parts do not help: the plain two trend votes alone score 0.68 over the whole span against 0.59 with them.
- **The luck test fails.** With each year's own moves in random order the same rule usually gets a Sharpe of about 0.72
  (real 0.59). Shuffled markets did at least this well 84% of the time for this version alone, and 99% counting
  that the best of its versions was picked. So most of the result is being long the Nasdaq while it rose.
- Verdict: **NEAR-MISS: failed both late periods** (0.17 and 0.40; the lab needs 0.5 in each), and the luck test. The weakest
  of these three. Script: candidate.pine.

## Pass bar
| Check | Result | |
|---|---|---|
| Old-years gate: as-sent version, ^NDX 1993-2012, long only, 0.02% | Sharpe 0.48, sum +200% (holding 0.49, +292%) | PASS |
| First screen: p1 robust Sharpe >= 0.3 | 0.60 | PASS |
| Sharpe >= 0.5 in BOTH p2 and p3, real cost | 0.17 and 0.40 | FAIL |
| Positive in p2 and p3 | 0.17 and 0.40 | PASS |
| Positive at 0.02% cost | 0.73 / 0.17 / 0.39 | PASS |
| Slot-shuffle luck test p <= 0.05 | single p 0.840; over the rule's 12 versions 0.992; over all 30 1.000 | FAIL |
| Bonferroni t-test (186 versions), daily P&L | t 2.15, p 0.032 -> 1.00 (x 30: 0.95) | FAIL |
| Deflated Sharpe >= 0.95 | 0.246 (186 trials), 0.0047 (all 288,765 lab trials) | FAIL |
| Beats simply holding MNQ (whole-span Sharpe, and not worse in p2 and p3) | 0.59 vs 0.90; p2 0.17 vs 0.53, p3 0.40 vs 0.94 | FAIL |
| Beats the #54 momentum-cross pick (whole-span Sharpe) | 0.59 vs 0.84 | FAIL |

No limit, target or intrabar stop orders are used (every order is a market order at the next open), so the TradingView way
of counting fills and the strict lab way give the same numbers.

## The pick next to holding and #54 (1 MNQ base, real cost: 1.12 points a round trip per contract)
| | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| **M13_1D_x2_L** | 0.73 | 0.17 | 0.40 | 0.59 | $2,255 | $11,345 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | $11,768 |
| #54 momentum cross (4h, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| as sent: daily, x1, long only | 0.46 | 0.74 | 0.72 | 0.55 | $2,682 | $11,163 |
| as sent: daily, x1, long/short | 0.42 | 0.82 | 0.72 | 0.54 | $2,791 | $11,163 |
| the pick at 5x size, per contract (report only) | 0.84 | 0.30 | 0.54 | 0.71 | $2,832 | $11,246 |

- Worst month -$5,167. Longest losing streak 9 trades (a trade = flat to flat; size changes inside it are not counted).
- 44 trades, win rate 27%, average $670. 183 orders in all (14 a year, size changes included).
- Held (calendar days): 10% under 1, 25% under 2, median 6, 75% under 32, longest 847.
- In the market 76% of bars; contracts 0 / 1 / 2 on 24% / 28% / 48% of bars (average 1.24).
- Without the best 1% of trades (1): $14,851 in total instead of $29,492. Without the best 1% of days (34): -$1,381 a year (Sharpe 0.07); an index holder has the same dependence on a few big days.
- Buys 44 trades $29,492; sells 0 (long-only pick). Daily correlation: with holding 0.70, with #54 0.49.
- Nasdaq's average day while the rule was in / out: p1 +0.055% / +0.234%, p2 +0.034% / +0.059%, p3 +0.044% / +0.273%.

| Cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| real | 0.73 | 0.17 | 0.40 | 0.59 | $2,255 | $11,345 |
| 2x | 0.72 | 0.17 | 0.40 | 0.59 | $2,237 | $11,355 |
| bad fills +2 ticks a side | 0.73 | 0.17 | 0.40 | 0.59 | $2,239 | $11,354 |
| 0.005% | 0.73 | 0.17 | 0.40 | 0.60 | $2,264 | $11,339 |
| 0.02% | 0.73 | 0.17 | 0.39 | 0.59 | $2,235 | $11,349 |
| NNQ view (2.25 pts) | 0.72 | 0.17 | 0.40 | 0.59 | $224 | $1,136 |

| Year | Sharpe | $ (1 MNQ base) | $ holding 1 MNQ |
|---|---|---|---|
| 2013 | 2.36 | $2,397 | $1,320 |
| 2014 | 0.66 | $1,224 | $1,363 |
| 2015 | -0.12 | -$343 | $721 |
| 2016 | 0.46 | $654 | $465 |
| 2017 | 2.69 | $6,127 | $3,063 |
| 2018 | 0.39 | $1,121 | -$117 |
| 2019 | 0.58 | $1,814 | $4,812 |
| 2020 | 0.29 | $4,303 | $8,279 |
| 2021 | 0.70 | $5,861 | $6,918 |
| 2022 | -1.51 | -$2,583 | -$10,769 |
| 2023 | -1.02 | -$4,690 | $11,730 |
| 2024 | 1.03 | $10,425 | $8,420 |
| 2025 | 0.26 | $3,200 | $8,430 |

## All 12 versions (versions.csv)
Positive at real cost: p1 11, p2 12, p3 12, all three 11 of 12. Name = rule, bar size, look-back scale, L long only / LS long and short.

| Version | robust p1 | p1 | p2 | p3 | whole | $ a year | worst drop | p1 orders | first held |
|---|---|---|---|---|---|---|---|---|---|
| M13_1D_x0.5_L | 0.37 | 0.28 | 0.92 | 1.16 | 0.51 | $2,907 | $8,029 | 297 | 2012-12-12 |
| M13_1D_x1_L | 0.49 | 0.46 | 0.74 | 0.72 | 0.55 | $2,682 | $11,163 | 221 | 2013-01-11 |
| **M13_1D_x2_L** (pick) | 0.60 | 0.73 | 0.17 | 0.40 | 0.59 | $2,255 | $11,345 | 105 | 2012-12-04 |
| M13_1D_x0.5_LS | 0.34 | 0.26 | 0.61 | 1.11 | 0.44 | $2,708 | $8,637 | 321 | 2012-12-12 |
| M13_1D_x1_LS | 0.47 | 0.42 | 0.82 | 0.72 | 0.54 | $2,791 | $11,163 | 242 | 2013-01-11 |
| M13_1D_x2_LS | 0.58 | 0.73 | 0.17 | 0.40 | 0.59 | $2,256 | $11,345 | 105 | 2012-12-04 |
| M13_4h_x0.5_L | 0.33 | 0.25 | 0.87 | 0.33 | 0.40 | $1,376 | $6,230 | 1158 | 2013-08-06 |
| M13_4h_x1_L | 0.31 | 0.42 | 0.71 | 0.10 | 0.44 | $1,446 | $8,943 | 705 | 2013-12-19 |
| M13_4h_x2_L | 0.34 | 0.26 | 0.81 | 0.17 | 0.37 | $1,514 | $10,097 | 445 | 2014-08-26 |
| M13_4h_x0.5_LS | 0.05 | -0.09 | 0.83 | 0.25 | 0.17 | $1,182 | $8,128 | 1584 | 2013-08-06 |
| M13_4h_x1_LS | 0.12 | 0.19 | 0.41 | 0.14 | 0.23 | $1,138 | $10,505 | 896 | 2013-12-19 |
| M13_4h_x2_LS | 0.22 | 0.26 | 0.74 | 0.29 | 0.37 | $1,670 | $10,097 | 517 | 2014-08-26 |

## What each part of the rule does (report only, pick settings)
- Each multiplier taken out one at a time gives a higher Sharpe than the full rule; so does taking out all three. Looked at
  after the pick, not a new pick.
- Trades of the plain two-vote rule, split at the moment of entry: the extras gave the same or more size: 27 trades, $1,116 each (33% winners). The extras cut the size: 14 trades, -$160 each (43% winners). This points the right way, but it is only 41 trades, and the full rule still earns a lower Sharpe.

| Variant | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| the pick | 0.73 | 0.17 | 0.40 | 0.59 | $2,255 | $11,345 |
| base only | 0.81 | 0.09 | 0.66 | 0.68 | $2,133 | $8,649 |
| without ID | 0.87 | 0.31 | 0.70 | 0.74 | $2,549 | $9,523 |
| without z (252 fit) | 0.77 | 0.33 | 0.62 | 0.67 | $2,614 | $11,250 |
| without convexity cut | 0.75 | 0.29 | 0.52 | 0.64 | $2,766 | $11,266 |

## Luck tests
- Slot shuffle (1,500 draws; each year's own bar moves in random order): real Sharpe 0.59, shuffled median 0.72, 95% 0.94. Single p 0.840, over this rule's versions 0.992, over all 30 of this tester 1.000. (Not run jointly over all 186 versions of the 15 rules: that p could only be higher.) The year's drift stays in, so this asks whether the TIMING adds anything to being long in rising years.
- Day-shift placebo (1,400 circular shifts of the held contracts): median 0.75, 95% 1.00; single p 0.857, over this rule's versions 0.974, over 30 0.995.
- t-test: daily P&L t 2.15 (p 0.032, x 186 = 1.00); per trade t 1.31 (p 0.196, x 186 = 1.00).
- 10,000 reshuffles of the trade order: drop on closed trades real $5,716, median $7,542, 95% $12,103, worst $17,363. Of the monthly results: real $8,769, median $11,997, 95% $19,197, worst $30,804.
- Random walk (100 driftless 13-year walks on the real bar clock): pick's mean Sharpe -0.00 (+-0.03) before costs, -0.02 after - no edge out of nothing. With Nasdaq's own drift: +0.73 (holding 0.98), 95% 1.20 - that much comes from the drift alone.

## Placing it from Sydney
Easy by hand, once a day: the daily candle closes at 17:00 New York = 09:00 Sydney (Nov-Mar), 07:00 (Apr-Sep), 08:00 in the weeks
in between. Place the order for the 18:00 New York open = 10:00 / 08:00 / 09:00 Sydney. About 14 orders a year.

## Notes on data and build
- Warm-up from Yahoo ^NDX daily (1985 - Nov 2012), joined by one constant; never traded or scored. The pick needs about 2,020 daily
  bars before its first value.
- The acceleration multiplier is applied to shorts as written (no sign flip); this only touches the long-and-short versions.
- Hold times: the 847-day trade is one long stretch with size changes inside it.
- Decided at a bar's close, filled at the next bar's open. No position was held over the Feb-May 2013 data hole.
- The CFD day ends about 16:15 New York, not 17:00.
- Checked: a second, separately written version of the signal matches on every bar, and another tester's simulator
  (mom4_core.backtest) gives the same Sharpes and dollars. No look-ahead (tested by cutting and by changing later bars).
- Pine differences that cannot be avoided: TradingView's futures prices and daily close (settlement) differ from the CFD; contract
  rolls; the start of the data. The Pine code was read line by line, but there is no Pine compiler here, so it has not been compiled.
- Code: scripts/research_bots/momentum4/mom4d_rules.py, mom4d_core.py, mom4d_run.py. Tests: tests/test_mom4d_rules.py,
  tests/test_mom4d_core.py. Files: versions.csv, report.json, pick_episodes.csv, random_walk.json, candidate.pine.
