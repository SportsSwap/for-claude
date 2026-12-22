# Idea 9 - Two-index agreement noise area (C-D4) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy NQ + ES minutes, days both have (23 May 2013 - 31 Dec 2025; ES has no earlier data). Declaration
unchanged. Costs: MNQ $0.62/side + 1 tick/side. Sharpe p1 / p2 / p3.

## Verdict: the IDEA failed; its screen pick is the plain noise area -> "PASSED all but the luck test"
The S&P-agreement filter (the new part) made the noise area WORSE in every one of the 8 matched settings. So the
neighbour-averaged p1 pick is the control A0 (no agreement): band 1.5 x the 14-day noise, round-5 VWAP/band stop at the
:00/:30 checks, re-entries allowed. That is the noise-area rule already on the testing page (14 days instead of 20).
It passes everything but the luck tests: shuffle p 0.006 within this idea but 0.079 over all 245 R7-T2 versions
(fails), Bonferroni t-test fails (p 0.47 over 24 versions), deflated Sharpe 0.51 (fails).

## Versions (24 declared + the same 24 traded on ES): 22 of 24 positive in p1, 6 with p1 >= 0.3, 24 of 24 positive
over 2013-2025, 22 positive in all three periods. The agreement versions (A1/A2) had p1 -0.01 to 0.30, all below their
A0 twins. ES traded with NQ as the confirmer: 23 of 24 positive overall but weak (pick setting: -0.29 / 0.91 / 0.27).

## Pick on 1 MNQ: i9:1.5,A0,r5,all
| | p1 | p2 | p3 | all |
|---|---|---|---|---|
| Sharpe, real cost | 0.50 | 1.19 | 0.66 | 0.70 |
| 2x cost | 0.07 | 1.01 | 0.56 | 0.38 |
| bad fills | 0.12 | 1.03 | 0.57 | 0.41 |
| 0.02% | 0.48 | 0.91 | 0.36 | 0.57 |
| avg $ a trade | 3.75 | 15.54 | 11.98 | 7.89 |
- 1,628 trades (~130 a year), 40% winners, hold ~100 minutes (median 60). $1,018 a year on 1 MNQ.
- Per year: 2013 -212, 2014 +245, 2015 +108, 2016 +126, 2017 +420, 2018 +1,983, 2019 -115, 2020 +348, 2021 +1,462,
  2022 +3,375, 2023 +988, 2024 +2,833, 2025 +1,276.
- Worst month -$1,240, worst drop -$2,083 (reshuffled: median $2,799, 95% $4,413), longest losing streak 14.
- Without the best 1% of trades: only +$765 in total (the big trend days carry it). Buys +$5,869, sells +$6,969.
- Avg $ a trade: no cost $10.13, real $7.89, 2x $5.65, bad fills $5.89, NNQ $0.56.
- MES (ES traded, same setting): about $177 a year, avg $1.40 a trade.

## What the agreement filter removed (the test the declaration asked for)
Trades A1 removed (NQ broke its band, ES did not), same VM/exit/entries: Sharpe 0.52 / 0.80 / -0.20, +$5,393 in total -
they were WINNERS in p1 and p2, so the filter threw away good trades. Fading them lost (-1.23 / -1.08 / -0.05).
Reason it failed: NQ-only breaks were often the big tech-led trend days, not single-stock noise.

## How the user places it from Sydney
Needs automation (checks 10:00-15:30 New York = 02:00-07:30 Sydney summer). TradingView alerts to a broker bridge.
Data hole: flat every day. Files: summary_i9.json, grid_NQ_i9.csv, candidate.pine.
