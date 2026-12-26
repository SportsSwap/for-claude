# M05 Straddle score (Benhamou et al. 2025) on MNQ - RESULTS (2026-12-26, tester mom4a)

Rules, grid, costs and luck tests exactly as in ../DECLARATION.md (main text, "all 15 rules" addendum and the mom4a
addenda, written before any data was loaded for this rule; the label addendum after). Data: Dukascopy Nasdaq-100 CFD
minutes 3 Dec 2012 - 31 Dec 2025 (read inside the logged unlock), Yahoo ^NDX daily from 1985 as warm-up for daily bars.
**2026 was never read.**

## In plain words
- The rule: for several look-backs, ask "how far is today's close above the lowest close and below the highest
  close, measured in normal moves?" (like an option straddle). Near the top of the range = bullish, near the bottom =
  bearish. Short look-backs count 25%, long ones (250 and 500 bars) 75%. Hold 0, 1 or 2 MNQ, sized by volatility.
- 12 versions: every one makes money over the whole span (Sharpe 0.16 to 0.80); 9 of 12 are positive in all three
  periods.
- **The pick** (chosen on Dec 2012 - Sep 2021 only): **4-hour bars, look-backs x2 (20-120 and 500-1,000 four-hour
  bars), long only.** Real MNQ costs: Sharpe **0.74 / 1.00 / -0.48** (whole 0.64). **About $1,200 a year** on 0-2
  MNQ (usually 1); worst drop about $7,000; worst month -$4,550. About 59 contract changes and 22 flat-to-flat trades a
  year; median trade 1.5 days but some last months. Win rate 30% (many small losses, few big wins).
- **It LOST money in the last period (Aug 2024 - Dec 2025: Sharpe -0.48; 2025 -$4,300)** -> **NEAR-MISS.**
  Without its best 1% of days it loses money over the whole span (-$200 a year).
- The thread's own settings (daily, x1, long only) look steadier: 0.52 / 0.72 / 0.44, $1,400 a year, worst drop
  $6,600 - but p3 is still under 0.5, and it was not the p1 pick. Daily x2 (0.81 / 0.97 / 0.53, whole 0.80) is the
  best-looking version overall but scored a little lower on p1's robust score (0.67 vs 0.72), so it was not picked.
- **Not better than holding 1 MNQ** (0.64 vs 0.90) or #54 (0.84).
- **Luck tests fail** (shuffled markets do as well: median 0.60 vs the real 0.64).
- Old years (1993-2012, thread's settings): made money but weakly (Sharpe 0.29, lost in 2000-2009) - passes the gate.
- **Verdict: "NEAR-MISS - failed Aug 2024-Dec 2025 (Sharpe -0.48) and the luck test".** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as the declaration's "Clarification")
| check | result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 | 0.72 | PASS |
| Old-years gate | Sharpe 0.29, +1,034 index points | PASS |
| p1 Sharpe >= 0.5 | 0.74 | PASS |
| p2 Sharpe >= 0.5 | 1.00 | PASS |
| p3 Sharpe >= 0.5 | -0.48 | **FAIL** |
| Positive at 0.02% in every period | 0.74 / 0.98 / -0.52 | **FAIL** |
| Slot-shuffle family-wise p <= 0.05 | 0.93 (single 0.44) | **FAIL** |
| Beats holding MNQ (beside the label) | 0.64 vs 0.90 | no |
| Beats #54 | 0.64 vs 0.84 | no |
(Two non-luck items fail, but both are the same thing - the loss in Aug 2024 - Dec 2025 - and the whole span is
positive, so the declaration's label is NEAR-MISS, not FAILED.)

## All 12 versions (versions.csv; real MNQ cost; Sharpe of daily P&L)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02%: p1 / p2 / p3 | $ a year | worst drop | changes in p1 | avg MNQ | first trade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M05_1D_x0.5_L | 0.50 | 0.48 | 1.06 | 0.33 | 0.57 | 0.48 / 1.05 / 0.31 | $1,569 | $5,732 | 286 | 0.69 | 2013-01-23 |
| M05_1D_x0.5_LS | 0.47 | 0.41 | 0.24 | 0.33 | 0.37 | 0.41 / 0.23 / 0.31 | $1,116 | $9,648 | 292 | 0.70 | 2013-01-23 |
| M05_1D_x1_L (thread's own) | 0.60 | 0.52 | 0.72 | 0.44 | 0.55 | 0.52 / 0.71 / 0.43 | $1,411 | $6,585 | 210 | 0.78 | 2012-12-11 |
| M05_1D_x1_LS | 0.58 | 0.52 | 0.34 | 0.44 | 0.48 | 0.52 / 0.33 / 0.43 | $1,222 | $6,585 | 210 | 0.78 | 2012-12-11 |
| M05_1D_x2_L | 0.67 | 0.81 | 0.97 | 0.53 | 0.80 | 0.81 / 0.97 / 0.53 | $2,217 | $4,815 | 147 | 0.87 | 2012-12-03 |
| M05_1D_x2_LS | 0.67 | 0.81 | 0.97 | 0.53 | 0.80 | 0.81 / 0.97 / 0.53 | $2,217 | $4,815 | 147 | 0.87 | 2012-12-03 |
| M05_4h_x0.5_L | 0.67 | 0.63 | 1.12 | 0.01 | 0.67 | 0.62 / 1.04 / -0.09 | $1,018 | $5,067 | 1084 | 0.47 | 2013-07-04 |
| M05_4h_x0.5_LS | 0.28 | 0.07 | 0.15 | 0.69 | 0.16 | 0.06 / 0.07 / 0.59 | $499 | $6,205 | 1371 | 0.52 | 2013-07-04 |
| M05_4h_x1_L | 0.69 | 0.71 | 0.79 | 0.13 | 0.66 | 0.70 / 0.74 / 0.07 | $1,102 | $4,141 | 779 | 0.52 | 2013-08-05 |
| M05_4h_x1_LS | 0.43 | 0.50 | -0.10 | 0.80 | 0.40 | 0.50 / -0.16 / 0.73 | $838 | $8,471 | 884 | 0.55 | 2013-08-05 |
| M05_4h_x2_L **(pick)** | 0.72 | 0.74 | 1.00 | -0.48 | 0.64 | 0.74 / 0.98 / -0.52 | $1,197 | $6,980 | 570 | 0.57 | 2013-12-17 |
| M05_4h_x2_LS | 0.60 | 0.71 | 0.52 | -0.06 | 0.56 | 0.71 / 0.49 / -0.10 | $1,164 | $7,510 | 606 | 0.58 | 2013-12-17 |

Positive at real cost: p1 12, p2 11, p3 10 of 12; all three 9; whole span 12. Long-only: 5 of 6 positive in all three; long/short: 4 of 6. Versions with Sharpe >= 0.5 in both p2 and p3: 2 of 12.
Robust score = own p1 Sharpe averaged with the scale neighbours (same bar size and direction); >= 30 p1 contract
changes needed (all met it). 4h versions have no warm-up (no 4h data before Dec 2012): they start on the 'first trade'
day; every day still counts in the Sharpe.

## The pick in dollars (1 MNQ per 1.0 of exposure = 0, 1 or 2 MNQ; daily mark to market)
| cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst month | worst drop |
|---|---|---|---|---|---|---|---|
| Real MNQ (1.12 pts a round trip per contract) | 0.74 | 1.00 | -0.48 | 0.64 | $1,197 | -$4,547 | $6,980 |
| 2 x real | 0.68 | 0.99 | -0.49 | 0.59 | $1,131 | -$4,563 | $7,012 |
| Bad fills (+2 ticks a side) | 0.69 | 0.99 | -0.49 | 0.59 | $1,138 | -$4,561 | $7,009 |
| 0.005% a round trip | 0.79 | 1.00 | -0.48 | 0.67 | $1,233 | -$4,549 | $6,983 |
| 0.02% a round trip (stress) | 0.74 | 0.98 | -0.52 | 0.62 | $1,144 | -$4,602 | $7,093 |
| No cost | 0.80 | 1.01 | -0.46 | 0.68 | $1,263 | -$4,532 | $6,947 |
| NNQ view (2.25 pts, $0.20 a point) | 0.68 | 0.99 | -0.49 | 0.59 | $113 | -$456 | $701 |
| Finer sizing B = 5 (0-10 MNQ), per contract, report only | 0.69 | 0.87 | 0.24 | 0.68 | $1,351 | -$2,691 | $4,506 |
| The thread's own settings (daily, x1, long only), real cost | 0.52 | 0.72 | 0.44 | 0.55 | $1,411 | -$2,360 | $6,585 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | -$4,019 | $11,768 |
| #54 momentum cross (4h, k50, z0.5, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | -$1,893 | $5,948 |

- Contract changes: 774 (570 / 98 / 106 in p1 / p2 / p3), 59.2 a year. Flat-to-flat trades (episodes): 282 (21.6 a year), all buys (long only), win rate 28%, $56 each, longest losing streak 17.
- Held (episode length, days): 10% 0.2, 25% 0.3, median 1.5, 75% 7.2, 90% 26.3, longest 160. Closed at a close before the 2013 data hole or at the data end: 0.
- In the market 57% of days; share of bars by contracts held: 0 MNQ 47%, 1 MNQ 48%, 2 MNQ 5% (average 0.57).
- Without the best 1% of days (34 days): Sharpe 0.07, -$207 a year. Without the best 1% of trades (3): $5,745 in total (of $15,653).
- Buys vs sells: long trades $15,653, short trades $0 (long only).
- Daily correlation with holding MNQ 0.47, with #54 0.57.
- Fills: market orders at the next bar's open only (no limits, stops or targets), so the TradingView way of counting
  fills and the strict lab way give the same result.

## Per year (1 MNQ base, real cost)
| year | Sharpe | $ | avg MNQ held | holding 1 MNQ $ | #54 $ |
|---|---|---|---|---|---|
| 2012 | 0.00 | $0 | 0.00 | -$22 | $0 |
| 2013 | 1.79 | $270 | 0.07 | $1,321 | $645 |
| 2014 | 0.23 | $197 | 0.94 | $1,363 | $725 |
| 2015 | -1.07 | -$910 | 0.52 | $721 | -$599 |
| 2016 | -0.03 | -$47 | 0.46 | $465 | -$372 |
| 2017 | 1.98 | $2,918 | 1.28 | $3,063 | $684 |
| 2018 | 0.52 | $625 | 0.49 | -$117 | -$320 |
| 2019 | 0.94 | $1,497 | 0.69 | $4,812 | $3,220 |
| 2020 | 1.69 | $4,767 | 0.47 | $8,279 | $8,094 |
| 2021 | 0.73 | $2,433 | 0.72 | $6,918 | $4,560 |
| 2022 | -0.96 | -$679 | 0.01 | -$10,769 | -$4,098 |
| 2023 | 1.34 | $4,650 | 0.56 | $11,730 | $9,235 |
| 2024 | 0.92 | $4,238 | 0.71 | $8,420 | $5,187 |
| 2025 | -0.67 | -$4,306 | 0.58 | $8,432 | $4,542 |
(2012 = 3-31 Dec only.)

## Luck tests
| test | result | pass? |
|---|---|---|
| t-test, daily net % P&L, Bonferroni x 186 | t 2.30, p 0.021 -> 1.00 | FAIL |
| t-test, $ per flat-to-flat trade (282), Bonferroni x 186 | t 1.63, p 0.104 -> 1.00 | FAIL |
| Slot shuffle B (4h moves swapped within year and slot, daily rebuilt; 501 draws, stopped early on the shared machine) | real 0.64 vs shuffled median 0.60 (95%: 0.89); single p 0.44, family-wise p 0.93 over the rule's 12 (1.00 over all 36) | FAIL |
| Day-shift placebo (held contracts shifted in time; 1000 draws) | real 0.64 vs shifted median 0.60; single p 0.42, family-wise p 0.82 (rule's 12) | FAIL |
| Deflated Sharpe | 0.12 over all 288,543 lab trials; 0.59 over the 186 | FAIL |
| Trade-order reshuffle (10,000), worst drop | trades: real $4,995, median $4,795, 95% $7,663, worst $14,167; months: real $6,011, median $6,386, 95% $9,814, worst $16,387 | (range) |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, thread's settings, long only, 0.02%) | 1,034 index points, Sharpe 0.29 (holding 0.48); 1993-99 92%, 2000-09 -30%, 2010-12 9% | PASS (made money) |
| Random walk, no drift | the lab's 24h minute walks (10 paths, gross, long/short): mean Sharpe 0.16 (+- 0.07); plain walks (60 paths x 3 scales): daily -0.01 (+- 0.04), 4h -0.01 (+- 0.04) | PASS (no edge) |
| Random walk WITH a 16%-a-year drift (10 paths) | long/short 0.59; long-only versions (all three rules) 0.89 vs the paths' buy and hold 1.17 | drift alone gives most of it |

## Fill times (Sydney clock, from the lab's order list)
Fills at the next bar's open: 04:00 x98, 00:00 x95, 06:00 x68, 02:00 x66, 20:00 x62, 08:00 x60, 12:00 x53, 22:00 x49, 16:00 x38, 14:00 x34, 18:00 x31, 05:00 x27.
Lab decision times (bar close, New York): 14:00 x193, 10:00 x185, 06:00 x127, 22:00 x92, 16:15 x72, 02:00 x47, 17:00 x23, 16:01 x18.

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
