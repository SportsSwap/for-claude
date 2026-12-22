# R7-T3 scoreboard - events and institutional flows (round 7, SHORTLIST ideas 15-20), 2026-12-22

Data: Dukascopy minute CFDs, S&P 500 (MES) and Nasdaq-100 (MNQ), Dec 2012 - 31 Dec 2025 only (all of 2026 is left for
the user's TradingView test). Yahoo SPY/IEF/^TNX/^VIX for the 60/40 signals, cut at 31 Dec 2025. Event dates from the
official calendars already in the repo (data/news: Federal Reserve FOMC calendars, BLS CPI and Employment Situation
archives). 104 versions per market (208 runs) + 64 Yahoo-gate runs, all logged in TRIALS.csv as bot R7-T3 (304 rows).
Picks made on p1 (Dec 2012 - Sep 2021) only. Real costs: MNQ 1.12 points a round trip ($2/pt), MES 0.75 ($5/pt).
Rules: COMMON_DECLARATION.md and each idea's DECLARATION.md (all written before any data was read).

**Survivors: none.** Four ideas passed the first screen and got the full luck tests and a labelled candidate script;
all four lost money in p2 or p3 and failed the declared family-wise luck test. Two died at the first screen.

| rank | idea | pick (p1) | Sharpe p1 / p2 / p3 (real cost) | $ a year 1 MNQ / 1 MES | avg $ a trade MNQ / MES | hold | verdict |
|---|---|---|---|---|---|---|---|
| 1 | 17 FOMC press-conference reversal, 1 night | fade the 14:10-14:30 move, out next day 10:00 | pooled 0.70 / 1.12 / -0.55 (MNQ 0.57 / 1.19 / -0.51; MES 0.80 / 0.95 / -0.47) | $365 / $246 | $88 / $70 | ~19.5 h (one night), 4-8 a year | NEAR-MISS: p3 negative on 9 trades; placebo family-wise p 0.32 on 2021-25 (but 0.015 over 2013-25) |
| 2 | 16 Dash-for-cash turn of month (settlement-moved) | buy the close before the dash day after a down 5 days, out T+3 | pooled 0.78 / 1.50 / -1.19 (MES 0.79 / 1.60 / -1.15; MNQ 0.70 / 1.35 / -1.15) | $791 / $690 | $188 / $146 | ~8 days | NEAR-MISS: p3 negative on 11 trades; day-shift p 0.17; no better than holding the index |
| 3 | 18 CPI/NFP morning: 09:45 follow | g 0.25 ATR beyond yesterday's close + beyond the open, 2R target | pooled 0.71 / -0.15 / 1.51 (MNQ 0.76 / -0.06 / 1.77; MES 0.48 / -0.24 / 1.02) | $354 / $95 | $42 / $10 | ~1 h (day trade) | NEAR-MISS: p2 negative; placebo p 0.79 (random days do as well) |
| 4 | 15 60/40 threshold-rebalancing front-run | drift <= -1%, long only, max 3 days | MES 0.57 / 0.36 / -1.01 (MNQ 0.84 / 0.60 / -1.15) | $304 / $140 | $117 / $54 | 1-2 days, 2-3 a year | NEAR-MISS (weak): 2 trades in p3, luck p 1.00 |
| 5 | 19 Month-end last-hour pension flow | - | best pooled p1 -0.04 (0 of 8 positive in p1; 7 of 8 positive in p2 and p3) | ~$25 / ~$15 | ~$4 / ~$2 | 1-1.5 h | DEAD at the first screen |
| 6 | 20 Noise area only with the flow | - | MES best p1 -0.18 (MNQ, info only: 0.40 / 1.80 / 0.60) | - | - | intraday | DEAD at the first screen (MES pick, declared) |

Bad fills (+2 ticks a side) and 2x cost change ideas 15, 16 and 17 by at most 0.05 Sharpe (large average trades); idea
18 on MES loses most of its edge at NES or bad-fill costs (MNQ holds). NNQ view ($0.20/pt, ~2.25 pts a round trip):
idea 16 about $78 a year per NNQ, idea 17 $36, idea 18 $33, idea 15 $30.

## What was learned (plain words)
- The event and flow ideas are real-money-sized per trade ($40-$190 on 1 MNQ), so costs are not the problem; the
  problem is that each has only 4-12 trades a year, and the last 17 months (p3) went against three of the four.
- FOMC reversal: the clearest sign of a real effect in this group - only on press-conference meetings, only when measured
  in the first 30 minutes, and weaker on meetings without a press conference (as the paper says). Still too few trades
  to pass, and 2024 lost.
- Dash for cash: worked 2013-2024 and the "window fell" condition removed losing months in every period, but it is a
  buy-only rule in a rising market and moving the calendar to other weeks does almost as well (p 0.17).
- The 60/40 drift does predict the next day a little in every period (+0.06 to +0.12% on the S&P after a 0.5% drift),
  but the rule picked on p1 (big drifts only) traded too rarely after 2021.
- News mornings: the bedtime bracket (orders placed at 08:25) lost in every version and period; the release-candle
  straddle lost too; the pre-release-range straddle and the noise area did well only after 2021.

## Luck tests run (for the four that passed the first screen)
Placebo dates (17, 18: 1,000 sets of random non-event days, all versions each time, family-wise), day-shift placebo
(15, 16: 1,000 shifts of 20-60 trading days), Bonferroni t-test (per idea and over all 304 R7-T3 rows), deflated Sharpe
(all 286,807 TRIALS.csv rows), 10,000 trade-order reshuffles, random-walk runs of every version of all six ideas (three
seeds; no edge anywhere: random_walk_summary.csv). The 2013 data hole is handled (positions closed before any gap > 5
days; FOMC/CPI events inside the hole simply do not exist). No survivor, so the confirmation markets were not run.

## Candidate scripts (all titled with their lab status; NOT added to PA Lab or the testing page)
- i17_fomc_afternoon/candidate.pine - NEAR-MISS (failed p3 + luck test) - best near-miss of the group
- i16_dash_for_cash/candidate.pine - NEAR-MISS (failed p3 + luck test)
- i18_news_morning/candidate.pine - NEAR-MISS (failed p2 + luck test)
- i15_threshold_rebal/candidate.pine - NEAR-MISS (failed p3 + luck test)
Event dates are hard-coded through Dec 2026 from the official calendars; 2027+ must be added.

## Files
Code: scripts/research_bots/round7/t3/r7t3_{cal,data,engine,ideas,report,run,luck,results}.py; tests
tests/test_r7_t3_{engine,data,rw}.py. Per idea: DECLARATION.md, RESULTS.md, full.md, all_versions.csv, trades_pick_*.csv,
luck_placebo.csv + luck_summary.json (15-18), gate_all_versions.csv (15, 16), candidate.pine (15-18).
