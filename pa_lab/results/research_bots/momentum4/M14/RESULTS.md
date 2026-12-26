# M14 Trend Core (EWMAC + breakout + straddle merge) on MNQ - RESULTS (2026-12-26, tester mom4a)

Rules, grid, costs and luck tests exactly as in ../DECLARATION.md (main text, "all 15 rules" addendum and the mom4a
addenda, written before any data was loaded for this rule; the label addendum after). Data: Dukascopy Nasdaq-100 CFD
minutes 3 Dec 2012 - 31 Dec 2025 (read inside the logged unlock), Yahoo ^NDX daily from 1985 as warm-up only.
**2026 was never read.** The breakout part reuses the research thread's code (mom4_rules.py, read-only).

## In plain words
- The rule: a blend of three trend signals (moving-average gaps from M01, price-channel breakouts, the M05 straddle
  score), a fast group and a slow group; it leans on the slow group in a pull-back inside an up-trend and on the fast
  group in a bounce inside a down-trend, softens extreme signals, and holds 0, 1 or 2 MNQ sized by volatility.
- 12 versions: all make money over the whole span (Sharpe 0.17 to 0.71); 8 of 12 are positive in all three periods.
  **None has Sharpe >= 0.5 in both later periods.**
- **The pick** (chosen on Dec 2012 - Sep 2021 only): **daily bars, look-backs x2, long only.** Real MNQ costs:
  Sharpe **0.76 / 0.82 / 0.23** (whole 0.71). **About $2,900 a year** on 0-2 MNQ; worst drop about $12,200; worst
  month -$3,940. About 11 contract changes and 2 flat-to-flat trades a year (it sits long for months).
- **Weak in the last period (Aug 2024 - Dec 2025: Sharpe 0.23; 2025 about break-even)** -> **NEAR-MISS.**
  The thread's own settings (daily x1) are worse there (-0.15).
- **Not better than holding 1 MNQ** (0.71 vs 0.90; $2,900 vs $3,400 a year; about the same worst drop) or #54 (0.84).
  Its plus: smaller loss in 2022 (-$5,200 vs -$10,800).
- **Luck tests fail**: on shuffled markets it does better than on the real one (median 0.84 vs 0.71). It is mostly
  "long the Nasdaq 80% of the days with 1.3 MNQ".
- Old years (1993-2012, thread's settings): made money (Sharpe 0.35 vs 0.48 for holding) - passes the gate.
- **Verdict: "NEAR-MISS - failed Aug 2024-Dec 2025 (Sharpe 0.23) and the luck test".** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as the declaration's "Clarification")
| check | result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 | 0.73 | PASS |
| Old-years gate | Sharpe 0.35, +1,235 index points | PASS |
| p1 Sharpe >= 0.5 | 0.76 | PASS |
| p2 Sharpe >= 0.5 | 0.82 | PASS |
| p3 Sharpe >= 0.5 | 0.23 | **FAIL** |
| Positive at 0.02% in every period | 0.76 / 0.82 / 0.22 | PASS |
| Slot-shuffle family-wise p <= 0.05 | 0.92 (single 0.85) | **FAIL** |
| Beats holding MNQ (beside the label) | 0.71 vs 0.90 | no |
| Beats #54 | 0.71 vs 0.84 | no |
The rule's only filter (halving shorts after a 2-year loss in high volatility) never acts in a long-only version, so
there are no filtered trades to split (CLAUDE.md item 6). The x2 long/short version equals the long-only one: at x2
on daily bars the forecast was never negative.

## All 12 versions (versions.csv; real MNQ cost; Sharpe of daily P&L)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02%: p1 / p2 / p3 | $ a year | worst drop | changes in p1 | avg MNQ | first trade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M14_1D_x0.5_L | 0.65 | 0.62 | 0.77 | 0.28 | 0.62 | 0.62 / 0.77 / 0.27 | $2,126 | $10,150 | 149 | 1.11 | 2012-12-20 |
| M14_1D_x0.5_LS | 0.59 | 0.54 | 0.38 | 0.67 | 0.52 | 0.54 / 0.37 / 0.66 | $2,054 | $11,224 | 184 | 1.14 | 2012-12-10 |
| M14_1D_x1_L (thread's own) | 0.69 | 0.69 | 0.93 | -0.15 | 0.65 | 0.69 / 0.93 / -0.16 | $2,380 | $11,766 | 112 | 1.19 | 2012-12-20 |
| M14_1D_x1_LS | 0.65 | 0.64 | 0.77 | -0.15 | 0.58 | 0.64 / 0.77 / -0.16 | $2,192 | $11,766 | 120 | 1.20 | 2012-12-20 |
| M14_1D_x2_L **(pick)** | 0.73 | 0.76 | 0.82 | 0.23 | 0.71 | 0.76 / 0.82 / 0.22 | $2,860 | $12,183 | 97 | 1.26 | 2012-12-03 |
| M14_1D_x2_LS | 0.70 | 0.76 | 0.82 | 0.23 | 0.71 | 0.76 / 0.82 / 0.22 | $2,860 | $12,183 | 97 | 1.26 | 2012-12-03 |
| M14_4h_x0.5_L | 0.66 | 0.62 | 0.87 | 0.23 | 0.63 | 0.62 / 0.82 / 0.17 | $1,693 | $6,210 | 869 | 0.77 | 2013-10-11 |
| M14_4h_x0.5_LS | 0.21 | 0.14 | 0.32 | 0.06 | 0.17 | 0.14 / 0.25 / -0.01 | $739 | $9,567 | 1231 | 0.89 | 2013-10-11 |
| M14_4h_x1_L | 0.65 | 0.69 | 0.87 | -0.04 | 0.64 | 0.69 / 0.84 / -0.07 | $1,840 | $9,310 | 475 | 0.85 | 2013-10-11 |
| M14_4h_x1_LS | 0.29 | 0.28 | 0.57 | 0.46 | 0.37 | 0.28 / 0.54 / 0.43 | $1,524 | $8,992 | 663 | 0.93 | 2013-10-11 |
| M14_4h_x2_L | 0.67 | 0.64 | 0.99 | -0.06 | 0.64 | 0.64 / 0.98 / -0.08 | $2,123 | $8,625 | 245 | 0.91 | 2013-12-19 |
| M14_4h_x2_LS | 0.37 | 0.47 | 0.62 | 0.11 | 0.46 | 0.47 / 0.61 / 0.09 | $1,721 | $10,383 | 295 | 0.94 | 2013-12-19 |

Positive at real cost: p1 12, p2 12, p3 8 of 12; all three 8; whole span 12. Long-only: 3 of 6 positive in all three; long/short: 5 of 6. Versions with Sharpe >= 0.5 in both p2 and p3: 0 of 12.
Robust score = own p1 Sharpe averaged with the scale neighbours (same bar size and direction); >= 30 p1 contract
changes needed (all met it). 4h versions have no warm-up (no 4h data before Dec 2012): they start on the 'first trade'
day; every day still counts in the Sharpe.

## The pick in dollars (1 MNQ per 1.0 of exposure = 0, 1 or 2 MNQ; daily mark to market)
| cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst month | worst drop |
|---|---|---|---|---|---|---|---|
| Real MNQ (1.12 pts a round trip per contract) | 0.76 | 0.82 | 0.23 | 0.71 | $2,860 | -$3,942 | $12,183 |
| 2 x real | 0.76 | 0.82 | 0.22 | 0.71 | $2,848 | -$3,944 | $12,190 |
| Bad fills (+2 ticks a side) | 0.76 | 0.82 | 0.22 | 0.71 | $2,849 | -$3,944 | $12,190 |
| 0.005% a round trip | 0.77 | 0.82 | 0.23 | 0.71 | $2,866 | -$3,942 | $12,182 |
| 0.02% a round trip (stress) | 0.76 | 0.82 | 0.22 | 0.71 | $2,850 | -$3,946 | $12,204 |
| No cost | 0.77 | 0.82 | 0.23 | 0.72 | $2,872 | -$3,940 | $12,175 |
| NNQ view (2.25 pts, $0.20 a point) | 0.76 | 0.82 | 0.22 | 0.71 | $285 | -$394 | $1,219 |
| Finer sizing B = 5 (0-10 MNQ), per contract, report only | 0.76 | 0.69 | 0.30 | 0.69 | $2,578 | -$4,615 | $11,637 |
| The thread's own settings (daily, x1, long only), real cost | 0.69 | 0.93 | -0.15 | 0.65 | $2,380 | -$4,335 | $11,766 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | -$4,019 | $11,768 |
| #54 momentum cross (4h, k50, z0.5, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | -$1,893 | $5,948 |

- Contract changes: 138 (97 / 25 / 16 in p1 / p2 / p3), 10.6 a year. Flat-to-flat trades (episodes): 28 (2.1 a year), all buys (long only), win rate 57%, $1,336 each, longest losing streak 2.
- Held (episode length, days): 10% 3.7, 25% 5.0, median 24.5, 75% 189.3, 90% 417.1, longest 826. Closed at a close before the 2013 data hole or at the data end: 2.
- In the market 80% of days; share of bars by contracts held: 0 MNQ 20%, 1 MNQ 33%, 2 MNQ 47% (average 1.27).
- Without the best 1% of days (34 days): Sharpe 0.21, $408 a year. Without the best 1% of trades (1): $28,245 in total (of $37,404).
- Buys vs sells: long trades $37,404, short trades $0 (long only).
- Daily correlation with holding MNQ 0.69, with #54 0.48.
- Fills: market orders at the next bar's open only (no limits, stops or targets), so the TradingView way of counting
  fills and the strict lab way give the same result.

## Per year (1 MNQ base, real cost)
| year | Sharpe | $ | avg MNQ held | holding 1 MNQ $ | #54 $ |
|---|---|---|---|---|---|
| 2012 | -0.28 | -$23 | 0.95 | -$22 | $0 |
| 2013 | 2.27 | $2,253 | 1.63 | $1,321 | $645 |
| 2014 | 1.21 | $2,477 | 1.96 | $1,363 | $725 |
| 2015 | -0.34 | -$986 | 1.53 | $721 | -$599 |
| 2016 | -0.14 | -$251 | 1.16 | $465 | -$372 |
| 2017 | 2.69 | $6,127 | 2.00 | $3,063 | $684 |
| 2018 | -0.31 | -$1,584 | 1.22 | -$117 | -$320 |
| 2019 | 0.89 | $2,822 | 1.18 | $4,812 | $3,220 |
| 2020 | 0.42 | $2,208 | 0.63 | $8,279 | $8,094 |
| 2021 | 1.64 | $11,445 | 1.42 | $6,918 | $4,560 |
| 2022 | -1.52 | -$5,198 | 0.12 | -$10,769 | -$4,098 |
| 2023 | 1.11 | $5,771 | 0.95 | $11,730 | $9,235 |
| 2024 | 1.17 | $12,070 | 1.64 | $8,420 | $5,187 |
| 2025 | -0.01 | $273 | 1.14 | $8,432 | $4,542 |
(2012 = 3-31 Dec only.)

## Luck tests
| test | result | pass? |
|---|---|---|
| t-test, daily net % P&L, Bonferroni x 186 | t 2.58, p 0.010 -> 1.00 | FAIL |
| t-test, $ per flat-to-flat trade (28), Bonferroni x 186 | t 2.52, p 0.018 -> 1.00 | FAIL |
| Slot shuffle A (declared: daily moves swapped within calendar years; 1000 draws) | real 0.71 vs shuffled median 0.84 (95%: 1.05); single p 0.85, family-wise p 0.92 over the rule's 6 daily versions (0.96 over all 18 daily) | FAIL |
| Slot shuffle B (4h moves swapped within year and slot, daily rebuilt; 501 draws, stopped early on the shared machine) | real 0.71 vs shuffled median 0.86 (95%: 1.04); single p 0.89, family-wise p 0.98 over the rule's 12 (1.00 over all 36) | FAIL |
| Day-shift placebo (held contracts shifted in time; 1000 draws) | real 0.71 vs shifted median 0.75; single p 0.60, family-wise p 0.76 (rule's 12) | FAIL |
| Deflated Sharpe | 0.18 over all 288,543 lab trials; 0.69 over the 186 | FAIL |
| Trade-order reshuffle (10,000), worst drop | trades: real $1,833, median $2,336, 95% $3,905, worst $6,005; months: real $8,524, median $9,681, 95% $15,672, worst $28,553 | (range) |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, thread's settings, long only, 0.02%) | 1,235 index points, Sharpe 0.35 (holding 0.48); 1993-99 116%, 2000-09 23%, 2010-12 -15% | PASS (made money) |
| Random walk, no drift | the lab's 24h minute walks (10 paths, gross, long/short): mean Sharpe 0.16 (+- 0.07); plain walks (60 paths x 3 scales): daily 0.00 (+- 0.04), 4h -0.01 (+- 0.04) | PASS (no edge) |
| Random walk WITH a 16%-a-year drift (10 paths) | long/short 0.66; long-only versions (all three rules) 0.89 vs the paths' buy and hold 1.17 | drift alone gives most of it |

## Fill times (Sydney clock, from the lab's order list)
Fills at the next bar's open: 08:00 x61, 10:00 x46, 09:00 x29.
Lab decision times (bar close, New York): 16:15 x76, 16:01 x28, 17:00 x21, 16:00 x8, 16:50 x1, 12:14 x1, 12:59 x1.

## Script and how to place it
- candidate.pine (Pine v6, title starts "NEAR-MISS - failed 2024-25 + luck test", with "UNTESTED - needs to be
  backtested"). Lab pick settings are the defaults; the look-back scale, direction, target vol, cap, vol span and bars
  per day are inputs. Decides at a bar's close and fills at the next bar's open (process_orders_on_close = false).
  Position size Auto = round(exposure) contracts on futures (0-2), exposure x equity on stocks. Margin 0.
  History symbol Auto = CME_MINI:NQ1! on MNQ / NNQ charts (MNQ history starts May 2019; the look-backs need years).
- Not compiled here (no Pine compiler): read back line by line. The EW stdev and the erf normal CDF used in Pine are
  checked against pandas / scipy in tests/test_mom4a_core.py. Known small differences from the lab: the running
  averages start at the history symbol's first bar (lab: 1985 Yahoo warm-up on daily); TradingView's daily close is
  17:00 New York (lab CFD data mostly ended ~16:15); pandas skips a missing breakout value slightly differently (rare).

## Files
- Code: scripts/research_bots/momentum4/mom4a_core.py (rules, simulator), mom4a_lab.py (data, nulls, benchmarks),
  mom4a_run.py (grid / report / shuffle / luck / placebo / rw / gate / log), mom4a_rwplain.py; tests
  tests/test_mom4a_core.py.
- Results: versions.csv, report.json, pick_episodes.csv here; ../mom4a_grid_36.csv, ../mom4a_slot_shuffle.json,
  ../mom4a_placebo.json, ../mom4a_random_walk.json, ../mom4a_random_walk_plain.json, ../mom4a_gate.json.
- Trials: 39 rows (bot mom4a) appended once to results/research_bots/TRIALS.csv.
