# M12 52-week-high anchor - NEAR-MISS (failed Aug 2024-2025) (RESULTS, 2026-12-26, tester mom4d)

Rules exactly as in ../DECLARATION.md ("all 15 rules" addendum + the "mom4d" addendum, written before any run).
Data: Dukascopy Nasdaq-100 minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was never read. MNQ only.

## In plain words
- The idea: be long when price is above where it was a year ago and above its 200-bar average; hold less when price is
  far under its one-year high.
- 6 versions: daily or 4-hour bars, look-backs x 0.5 / 1 / 2. Long only by design.
- **The pick** (chosen on 2013-Sep 2021 only): **4-hour bars, look-backs x 0.5.** Sharpe 0.84 / 1.19 / 0.20 (2013-Sep 2021
  / Oct 2021-Jul 2024 / Aug 2024-2025). **About $2,200 a year** holding 0, 1 or 2 MNQ. Worst drop $7,100.
- **It has been weak lately:** 2024 made $390 while holding 1 MNQ made $8,400. Its best year against holding was 2022 (+$570
  against -$10,800).
- On 4-hour bars with half look-backs the "52-week high" is really a ONE-MONTH high, and that part of the rule never
  changed the number of contracts. What is left is a plain two-vote trend rule.
- **Not better than holding 1 MNQ overall:** Sharpe 0.84 vs 0.90, $2,200 vs $3,400 a year (smaller worst drop: $7,100 vs $11,800).
  About equal to #54 (0.84, $2,400 a year, worst drop $5,900).
- **Worth knowing:** the rule as it was sent (daily chart, normal look-backs) scored 0.76 / 0.88 / 1.02, $3,000 a year, worst
  drop $7,500, about 12 orders a year. It was not the pick by the rule fixed beforehand (robust p1 score 0.63 vs 0.76), and
  choosing it now would be choosing with hindsight - but it is steadier, needs one look a day and is a fair thing to test
  on TradingView (daily chart, scale 1).
- **The luck test fails.** With each year's own moves in random order the same rule usually gets a Sharpe of about 0.69
  (real 0.84). Shuffled markets did at least this well 23% of the time for this version alone, and 85% counting
  that the best of its versions was picked. So most of the result is being long the Nasdaq while it rose.
- Verdict: **NEAR-MISS: failed the last period** (Sharpe 0.20 in Aug 2024-2025; the lab needs 0.5 in both late periods), and the
  luck test. Not better than holding or #54. Script: candidate.pine.

## Pass bar
| Check | Result | |
|---|---|---|
| Old-years gate: as-sent version, ^NDX 1993-2012, long only, 0.02% | Sharpe 0.50, sum +177% (holding 0.49, +292%) | PASS |
| First screen: p1 robust Sharpe >= 0.3 | 0.76 | PASS |
| Sharpe >= 0.5 in BOTH p2 and p3, real cost | 1.19 and 0.20 | FAIL |
| Positive in p2 and p3 | 1.19 and 0.20 | PASS |
| Positive at 0.02% cost | 0.85 / 1.16 / 0.15 | PASS |
| Slot-shuffle luck test p <= 0.05 | single p 0.225; over the rule's 6 versions 0.846; over all 30 0.964 | FAIL |
| Bonferroni t-test (186 versions), daily P&L | t 3.04, p 0.002 -> 0.45 (x 30: 0.07) | FAIL |
| Deflated Sharpe >= 0.95 | 0.573 (186 trials), 0.0417 (all 288,765 lab trials) | FAIL |
| Beats simply holding MNQ (whole-span Sharpe, and not worse in p2 and p3) | 0.84 vs 0.90; p2 1.19 vs 0.53, p3 0.20 vs 0.94 | FAIL |
| Beats the #54 momentum-cross pick (whole-span Sharpe) | 0.84 vs 0.84 | FAIL |

No limit, target or intrabar stop orders are used (every order is a market order at the next open), so the TradingView way
of counting fills and the strict lab way give the same numbers.

## The pick next to holding and #54 (1 MNQ base, real cost: 1.12 points a round trip per contract)
| | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| **M12_4h_x0.5_L** | 0.84 | 1.19 | 0.20 | 0.84 | $2,205 | $7,105 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | $11,768 |
| #54 momentum cross (4h, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |
| as sent: daily, x1, long only | 0.76 | 0.88 | 1.02 | 0.80 | $3,019 | $7,507 |
| the pick at 5x size, per contract (report only) | 0.93 | 1.31 | 0.21 | 0.93 | $2,408 | $6,270 |

- Worst month -$2,000. Longest losing streak 10 trades (a trade = flat to flat; size changes inside it are not counted).
- 358 trades, win rate 35%, average $81. 756 orders in all (58 a year, size changes included).
- Held (calendar days): 10% under 0, 25% under 0, median 1, 75% under 8, longest 76.
- In the market 58% of bars; contracts 0 / 1 / 2 on 42% / 43% / 15% of bars (average 0.73).
- Without the best 1% of trades (4): $15,302 in total instead of $28,840. Without the best 1% of days (34): $85 a year (Sharpe 0.28); an index holder has the same dependence on a few big days.
- Buys 358 trades $28,840; sells 0 (long-only pick). Daily correlation: with holding 0.50, with #54 0.71.
- Nasdaq's average day while the rule was in / out: p1 +0.118% / +0.008%, p2 +0.169% / -0.102%, p3 +0.113% / +0.010%.

| Cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| real | 0.84 | 1.19 | 0.20 | 0.84 | $2,205 | $7,105 |
| 2x | 0.78 | 1.17 | 0.18 | 0.79 | $2,127 | $7,176 |
| bad fills +2 ticks a side | 0.79 | 1.17 | 0.19 | 0.80 | $2,135 | $7,168 |
| 0.005% | 0.89 | 1.19 | 0.20 | 0.87 | $2,248 | $7,099 |
| 0.02% | 0.85 | 1.16 | 0.15 | 0.83 | $2,140 | $7,293 |
| NNQ view (2.25 pts) | 0.78 | 1.17 | 0.18 | 0.79 | $213 | $718 |

| Year | Sharpe | $ (1 MNQ base) | $ holding 1 MNQ |
|---|---|---|---|
| 2013 | 0.26 | $185 | $1,320 |
| 2014 | 0.39 | $396 | $1,363 |
| 2015 | -0.19 | -$218 | $721 |
| 2016 | 0.59 | $357 | $465 |
| 2017 | 1.50 | $2,531 | $3,063 |
| 2018 | -0.15 | -$529 | -$117 |
| 2019 | 2.03 | $4,039 | $4,812 |
| 2020 | 1.63 | $5,877 | $8,279 |
| 2021 | 0.66 | $2,495 | $6,918 |
| 2022 | 0.26 | $568 | -$10,769 |
| 2023 | 2.71 | $9,602 | $11,730 |
| 2024 | 0.12 | $389 | $8,420 |
| 2025 | 0.60 | $3,149 | $8,430 |

## All 6 versions (versions.csv)
Positive at real cost: p1 6, p2 5, p3 6, all three 5 of 6. Name = rule, bar size, look-back scale, L long only / LS long and short.

| Version | robust p1 | p1 | p2 | p3 | whole | $ a year | worst drop | p1 orders | first held |
|---|---|---|---|---|---|---|---|---|---|
| M12_1D_x0.5_L | 0.58 | 0.40 | 0.70 | 0.73 | 0.48 | $1,774 | $8,626 | 159 | 2013-01-03 |
| M12_1D_x1_L | 0.63 | 0.76 | 0.88 | 1.02 | 0.80 | $3,019 | $7,507 | 130 | 2012-12-04 |
| M12_1D_x2_L | 0.74 | 0.73 | -0.05 | 0.63 | 0.59 | $1,950 | $10,298 | 120 | 2012-12-04 |
| **M12_4h_x0.5_L** (pick) | 0.76 | 0.84 | 1.19 | 0.20 | 0.84 | $2,205 | $7,105 | 492 | 2013-05-28 |
| M12_4h_x1_L | 0.72 | 0.67 | 0.60 | 0.68 | 0.66 | $2,037 | $7,035 | 390 | 2013-06-07 |
| M12_4h_x2_L | 0.65 | 0.64 | 0.98 | 0.04 | 0.63 | $1,821 | $8,941 | 295 | 2013-08-06 |

## What each part of the rule does (report only, pick settings)
- The 52-week-high cut was active on only 9 of the 10,581 long 4-hour bars and never moved the rounded contract number, so the
  row without it is identical. On the as-sent daily version it was active on 354 of 2,669 long days but changed the
  contracts on only 7 of them.
- The pick's trades, split at the moment of entry: full size: 355 trades, $81 each (35% winners). Size cut by the 52-week-high part: 3 trades, $2 each (67% winners).

| Variant | p1 | p2 | p3 | whole | $ a year | worst drop |
|---|---|---|---|---|---|---|
| the pick | 0.84 | 1.19 | 0.20 | 0.84 | $2,205 | $7,105 |
| no 52-week-high multiplier | 0.84 | 1.19 | 0.20 | 0.84 | $2,205 | $7,105 |

## Luck tests
- Slot shuffle (1,500 draws; each year's own bar moves in random order): real Sharpe 0.84, shuffled median 0.69, 95% 0.99. Single p 0.225, over this rule's versions 0.846, over all 30 of this tester 0.964. (Not run jointly over all 186 versions of the 15 rules: that p could only be higher.) The year's drift stays in, so this asks whether the TIMING adds anything to being long in rising years.
- Day-shift placebo (1,400 circular shifts of the held contracts): median 0.62, 95% 0.91; single p 0.116, over this rule's versions 0.505, over 30 0.705.
- t-test: daily P&L t 3.04 (p 0.002, x 186 = 0.45); per trade t 2.63 (p 0.009, x 186 = 1.00).
- 10,000 reshuffles of the trade order: drop on closed trades real $4,974, median $4,057, 95% $6,505, worst $12,489. Of the monthly results: real $4,798, median $4,956, 95% $8,082, worst $14,191.
- Random walk (100 driftless 13-year walks on the real bar clock): pick's mean Sharpe +0.02 (+-0.03) before costs, -0.11 after - no edge out of nothing. With Nasdaq's own drift: +0.62 (holding 0.98), 95% 1.10 - that much comes from the drift alone.

## Placing it from Sydney
4-hour candles (from 18:00 New York) close at about 14:00, 18:00, 22:00, 02:00, 06:00, 09:00 Sydney (Nov-Mar) and 12:00, 16:00,
20:00, 00:00, 04:00, 07:00 (Apr-Sep). The order fills as the next candle opens - the same moment, or an hour later after the
17:00 New York close. **56% of the lab's orders came at 00:00-07:00 Sydney**, so it needs a TradingView alert sent to a broker,
or placing it at the next candle you are awake for (not tested).

## Notes on data and build
- 4h bars have no history before Dec 2012, so nothing is held until the look-backs are full (May 2013 here; the empty months count as
  zero days). **Data gap:** no overnight minutes for most of 2015, all of 2016-2017 and early 2018 (about 4 bars a day instead
  of 6). In those years the look-backs covered more days and the volatility estimate read about 20-30% too high (2016:
  0.21 against 0.16 on daily bars), so the size was too small. TradingView will differ most there. Sharpe 2015-2018 / 2019-2025: 0.49 / 1.12
  (holding 2019-2025: 0.94, #54: 1.19).
- Decided at a bar's close, filled at the next bar's open. No position was held over the Feb-May 2013 data hole.
- The CFD day ends about 16:15 New York, not 17:00.
- Checked: a second, separately written version of the signal matches on every bar, and another tester's simulator
  (mom4_core.backtest) gives the same Sharpes and dollars. No look-ahead (tested by cutting and by changing later bars).
- Pine differences that cannot be avoided: TradingView's futures prices and daily close (settlement) differ from the CFD; contract
  rolls; the start of the data. The Pine code was read line by line, but there is no Pine compiler here, so it has not been compiled.
- Code: scripts/research_bots/momentum4/mom4d_rules.py, mom4d_core.py, mom4d_run.py. Tests: tests/test_mom4d_rules.py,
  tests/test_mom4d_core.py. Files: versions.csv, report.json, pick_episodes.csv, random_walk.json, candidate.pine.
