# M01 EWMAC (Carver) on MNQ - RESULTS (2026-12-26, tester mom4a)

Rules, grid, costs and luck tests exactly as in ../DECLARATION.md (main text, "all 15 rules" addendum and the mom4a
addenda, written before any data was loaded for this rule; the label addendum after). Data: Dukascopy Nasdaq-100 CFD
minutes 3 Dec 2012 - 31 Dec 2025 (read inside the logged unlock), Yahoo ^NDX daily from 1985 as warm-up only.
**2026 was never read.**

## In plain words
- The rule: compare a fast and a slow moving average of the price (four speed pairs), size each gap by how jumpy the
  market is, average them, and hold that much MNQ: 0, 1 or 2 contracts (lab sizing), long only.
- 12 versions were run (daily or 4-hour bars, look-backs x0.5 / x1 / x2, long only or long and short). **All 6 long-only
  versions make money; long-and-short versions on 4-hour bars are weak (whole-span Sharpe -0.04 to 0.39)** - the shorts
  lose in a rising market.
- **The pick** (chosen on Dec 2012 - Sep 2021 only): **daily bars, look-backs x2 (speeds 16-128 days), long only.**
  Real MNQ costs: Sharpe **0.85 / 0.78 / 0.09** in the three periods (whole span 0.74). **About $2,900 a year** on
  0-2 MNQ; worst drop about $13,300; worst month -$4,540. It changes its contract count about 8 times a year and goes
  completely flat about once a year. Costs hardly matter.
- **It went weak in the last period (Aug 2024 - Dec 2025: Sharpe 0.09).** The lab needs 0.5 there -> **NEAR-MISS.**
  (The thread's own settings, daily x1, did better there: 0.58 / 0.90 / 0.75, $3,000 a year, worst drop $7,700 - but
  they were not the p1 pick, and they also fail the luck test.)
- **Not better than simply holding 1 MNQ** (whole-span Sharpe 0.74 vs 0.90, $2,900 vs $3,400 a year, a slightly
  bigger worst drop). Not better than #54 either (0.84). Its plus: it was nearly flat for most of 2022 (-$3,700 vs
  -$10,800 for holding).
- **Luck tests fail.** On shuffled markets (each year's own moves in random order) the same rule does about as well
  (median 0.77 vs the real 0.74). Moving the held contracts to random other dates also does about as well. So the
  result is "being long the Nasdaq most of the time (76% of days, 1.2 MNQ on average)", not a timing edge.
- Old years (1993-2012, the thread's settings): made money (Sharpe 0.41 vs 0.48 for holding) - passes the gate.
- **Verdict: "NEAR-MISS - failed Aug 2024-Dec 2025 (Sharpe 0.09) and the luck test".** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as the declaration's "Clarification")
| check | result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 | 0.71 | PASS |
| Old-years gate (Yahoo 1993-2012 makes money) | Sharpe 0.41, +2,273 index points | PASS |
| p1 Sharpe >= 0.5 | 0.85 | PASS |
| p2 Sharpe >= 0.5 | 0.78 | PASS |
| p3 Sharpe >= 0.5 | 0.09 | **FAIL** |
| Positive at 0.02% in every period | 0.85 / 0.78 / 0.08 | PASS |
| Slot-shuffle family-wise p <= 0.05 | 0.74 (single 0.61) | **FAIL** |
| Beats holding MNQ (beside the label) | 0.74 vs 0.90 whole; p2 0.78 vs 0.53 but p3 0.09 vs 0.94 | no |
| Beats #54 | 0.74 vs 0.84 | no |

## All 12 versions (versions.csv; real MNQ cost; Sharpe of daily P&L)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02%: p1 / p2 / p3 | $ a year | worst drop | changes in p1 | avg MNQ | first trade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M01_1D_x0.5_L | 0.55 | 0.53 | 1.02 | 0.29 | 0.61 | 0.53 / 1.01 / 0.28 | $2,454 | $8,667 | 168 | 1.01 | 2013-01-09 |
| M01_1D_x0.5_LS | 0.39 | 0.25 | 0.42 | 0.32 | 0.30 | 0.25 / 0.41 / 0.31 | $1,845 | $9,076 | 206 | 1.10 | 2012-12-27 |
| M01_1D_x1_L (thread's own) | 0.65 | 0.58 | 0.90 | 0.75 | 0.67 | 0.58 / 0.90 / 0.74 | $2,989 | $7,720 | 123 | 1.12 | 2013-01-11 |
| M01_1D_x1_LS | 0.54 | 0.53 | 0.33 | 0.25 | 0.45 | 0.53 / 0.33 / 0.25 | $2,077 | $11,827 | 131 | 1.18 | 2013-01-11 |
| M01_1D_x2_L **(pick)** | 0.71 | 0.85 | 0.78 | 0.09 | 0.74 | 0.85 / 0.78 / 0.08 | $2,926 | $13,295 | 68 | 1.23 | 2013-01-10 |
| M01_1D_x2_LS | 0.69 | 0.85 | 0.22 | 0.09 | 0.62 | 0.85 / 0.22 / 0.08 | $2,383 | $13,295 | 68 | 1.25 | 2013-01-10 |
| M01_4h_x0.5_L | 0.55 | 0.65 | 0.72 | -0.25 | 0.57 | 0.65 / 0.69 / -0.31 | $1,306 | $8,367 | 722 | 0.75 | 2013-06-10 |
| M01_4h_x0.5_LS | -0.12 | -0.07 | 0.18 | -0.32 | -0.04 | -0.06 / 0.14 / -0.37 | $119 | $10,387 | 1170 | 1.01 | 2013-06-10 |
| M01_4h_x1_L | 0.61 | 0.45 | 1.04 | -0.09 | 0.53 | 0.45 / 1.02 / -0.11 | $1,549 | $6,920 | 390 | 0.83 | 2013-05-31 |
| M01_4h_x1_LS | 0.05 | -0.17 | 0.43 | -0.25 | -0.04 | -0.16 / 0.41 / -0.28 | $183 | $11,981 | 620 | 1.03 | 2013-05-31 |
| M01_4h_x2_L | 0.58 | 0.71 | 1.17 | 0.34 | 0.77 | 0.71 / 1.16 / 0.32 | $2,626 | $7,428 | 204 | 0.93 | 2013-05-31 |
| M01_4h_x2_LS | 0.10 | 0.37 | 0.52 | 0.24 | 0.39 | 0.37 / 0.51 / 0.23 | $1,901 | $10,424 | 277 | 1.05 | 2013-05-31 |

Positive at real cost: p1 10, p2 12, p3 8 of 12; all three 8; whole span 10. Long-only: 4 of 6 positive in all three; long/short: 4 of 6. Versions with Sharpe >= 0.5 in both p2 and p3: 1 of 12.
Robust score = own p1 Sharpe averaged with the scale neighbours (same bar size and direction); >= 30 p1 contract
changes needed (all met it). 4h versions have no warm-up (no 4h data before Dec 2012): they start on the 'first trade'
day; every day still counts in the Sharpe.

## The pick in dollars (1 MNQ per 1.0 of exposure = 0, 1 or 2 MNQ; daily mark to market)
| cost | Sharpe p1 | p2 | p3 | whole | $ a year | worst month | worst drop |
|---|---|---|---|---|---|---|---|
| Real MNQ (1.12 pts a round trip per contract) | 0.85 | 0.78 | 0.09 | 0.74 | $2,926 | -$4,540 | $13,295 |
| 2 x real | 0.84 | 0.78 | 0.09 | 0.74 | $2,916 | -$4,541 | $13,314 |
| Bad fills (+2 ticks a side) | 0.84 | 0.78 | 0.09 | 0.74 | $2,917 | -$4,541 | $13,312 |
| 0.005% a round trip | 0.85 | 0.78 | 0.09 | 0.75 | $2,930 | -$4,540 | $13,293 |
| 0.02% a round trip (stress) | 0.85 | 0.78 | 0.08 | 0.74 | $2,916 | -$4,544 | $13,345 |
| No cost | 0.85 | 0.78 | 0.09 | 0.75 | $2,935 | -$4,539 | $13,276 |
| NNQ view (2.25 pts, $0.20 a point) | 0.84 | 0.78 | 0.09 | 0.74 | $292 | -$454 | $1,331 |
| Finer sizing B = 5 (0-10 MNQ), per contract, report only | 0.73 | 0.88 | 0.57 | 0.74 | $3,230 | -$3,545 | $8,517 |
| The thread's own settings (daily, x1, long only), real cost | 0.58 | 0.90 | 0.75 | 0.67 | $2,989 | -$3,408 | $7,720 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,411 | -$4,019 | $11,768 |
| #54 momentum cross (4h, k50, z0.5, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | -$1,893 | $5,948 |

- Contract changes: 109 (68 / 19 / 22 in p1 / p2 / p3), 8.3 a year. Flat-to-flat trades (episodes): 16 (1.2 a year), all buys (long only), win rate 50%, $2,391 each, longest losing streak 3.
- Held (episode length, days): 10% 25.5, 25% 55.8, median 168.0, 75% 224.5, 90% 610.5, longest 802. Closed at a close before the 2013 data hole or at the data end: 2.
- In the market 76% of days; share of bars by contracts held: 0 MNQ 24%, 1 MNQ 29%, 2 MNQ 47% (average 1.23).
- Without the best 1% of days (34 days): Sharpe 0.25, $338 a year. Without the best 1% of trades (1): $25,518 in total (of $38,262).
- Buys vs sells: long trades $38,262, short trades $0 (long only).
- Daily correlation with holding MNQ 0.66, with #54 0.51.
- Fills: market orders at the next bar's open only (no limits, stops or targets), so the TradingView way of counting
  fills and the strict lab way give the same result.

## Per year (1 MNQ base, real cost)
| year | Sharpe | $ | avg MNQ held | holding 1 MNQ $ | #54 $ |
|---|---|---|---|---|---|
| 2012 | 0.00 | $0 | 0.00 | -$22 | $0 |
| 2013 | 2.46 | $2,271 | 1.48 | $1,321 | $645 |
| 2014 | 0.94 | $1,730 | 1.75 | $1,363 | $725 |
| 2015 | -0.54 | -$1,172 | 1.27 | $721 | -$599 |
| 2016 | -0.72 | -$1,028 | 0.90 | $465 | -$372 |
| 2017 | 2.69 | $6,127 | 2.00 | $3,063 | $684 |
| 2018 | 0.44 | $1,235 | 1.15 | -$117 | -$320 |
| 2019 | 0.62 | $1,891 | 1.05 | $4,812 | $3,220 |
| 2020 | 1.49 | $8,759 | 1.03 | $8,279 | $8,094 |
| 2021 | 1.00 | $8,502 | 1.63 | $6,918 | $4,560 |
| 2022 | -1.92 | -$3,693 | 0.06 | -$10,769 | -$4,098 |
| 2023 | 0.92 | $5,343 | 1.04 | $11,730 | $9,235 |
| 2024 | 0.57 | $5,255 | 1.58 | $8,420 | $5,187 |
| 2025 | 0.28 | $3,042 | 1.24 | $8,432 | $4,542 |
(2012 = 3-31 Dec only.)

## Luck tests
| test | result | pass? |
|---|---|---|
| t-test, daily net % P&L, Bonferroni x 186 | t 2.70, p 0.007 -> 1.00 | FAIL |
| t-test, $ per flat-to-flat trade (16), Bonferroni x 186 | t 2.16, p 0.047 -> 1.00 | FAIL |
| Slot shuffle A (declared: daily moves swapped within calendar years; 1000 draws) | real 0.74 vs shuffled median 0.77 (95%: 0.98); single p 0.61, family-wise p 0.74 over the rule's 6 daily versions (0.92 over all 18 daily) | FAIL |
| Slot shuffle B (4h moves swapped within year and slot, daily rebuilt; 501 draws, stopped early on the shared machine) | real 0.74 vs shuffled median 0.80 (95%: 0.99); single p 0.69, family-wise p 0.87 over the rule's 12 (0.99 over all 36) | FAIL |
| Day-shift placebo (held contracts shifted in time; 1000 draws) | real 0.74 vs shifted median 0.73; single p 0.48, family-wise p 0.68 (rule's 12) | FAIL |
| Deflated Sharpe | 0.21 over all 288,543 lab trials; 0.73 over the 186 | FAIL |
| Trade-order reshuffle (10,000), worst drop | trades: real $3,844, median $3,476, 95% $5,015, worst $6,443; months: real $8,946, median $10,656, 95% $17,171, worst $28,694 | (range) |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, thread's settings, long only, 0.02%) | 2,273 index points, Sharpe 0.41 (holding 0.48); 1993-99 115%, 2000-09 21%, 2010-12 26% | PASS (made money) |
| Random walk, no drift | the lab's 24h minute walks (10 paths, gross, long/short): mean Sharpe 0.14 (+- 0.06); plain walks (60 paths x 3 scales): daily 0.02 (+- 0.04), 4h -0.00 (+- 0.04) | PASS (no edge) |
| Random walk WITH a 16%-a-year drift (10 paths) | long/short 0.61; long-only versions (all three rules) 0.89 vs the paths' buy and hold 1.17 | drift alone gives most of it |

## Fill times (Sydney clock, from the lab's order list)
Fills at the next bar's open: 08:00 x59, 10:00 x38, 09:00 x10.
Lab decision times (bar close, New York): 16:15 x72, 16:01 x21, 17:00 x10, 16:00 x2, 16:52 x1, 16:57 x1.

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
