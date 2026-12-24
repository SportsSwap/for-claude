# Idea 11 - Gold reaction to NFP / CPI, follow to the settle (P-G4) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** on US jobs (NFP) and CPI days, follow gold's first 5 or 15 minutes after the 08:30 New York release
  until the London close or the COMEX settle.
- **Result: DEAD - no better than random days (as on the Nasdaq in round 7).** The release is real (gold moves 34 bp in
  the first 5 minutes vs 9 bp on other days), but following it does not pay reliably. Pick (only big 5-minute
  reactions, stop at the pre-release price, out 11:30): robust p1 score 0.24 (< 0.3), Sharpe 0.42 / 0.47 / 0.07, only
  7 trades in p3; following every release loses. Against 1,000 sets of random non-event days the pick is unremarkable
  (family-wise p 0.58). No script.

**Fate: DEAD at the first screen**

Versions run: 24 (16 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 8, p2 6, p3 2, all three 2 of 16.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score 0.24): `E5|c1.0|X1|S=P0`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 0.42 | 0.47 | 0.07 | 0.4 |
| no cost | 0.51 | 0.54 | 0.11 | 0.48 |
| 0.005% a round trip | 0.49 | 0.52 | 0.09 | 0.46 |
| 0.02% a round trip | 0.43 | 0.46 | 0.03 | 0.4 |
| 2x real cost | 0.32 | 0.4 | 0.03 | 0.32 |
| bad fills (+2 ticks a side) | 0.3 | 0.39 | 0.03 | 0.3 |
| GC cost view | 0.44 | 0.49 | 0.08 | 0.42 |
| TradingView way (touch fills, O-H-L-C order), real cost | 0.42 | 0.47 | 0.07 | 0.4 |

- Trades p1/p2/p3: 59 / 26 / 7; $ per period on 1 MGC: 799 / 516 / 162 (TradingView way 799 / 516 / 162).
- 1 MGC, real cost: $113 a year, $16.05 a trade (gross 1.93 pts vs 0.324 cost), win rate 53%, worst month $-203, worst drop $583, longest losing streak 6 trades, without the best 1% (1 trades) $1,126 in total.
- Buys 52 trades $676; sells 40 trades $801. Median hold 175 minutes.
- 2x cost $90 a year; bad fills $85 a year; GC ($100/pt) $1,196 a year (worst drop $5,752). Exits: {'time': 62, 'stop': 30, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 0 | 0.00 | - | - | 0.00 |
| 2013 | 5 | 162 | 32.50 | 60.00 | 0.73 |
| 2014 | 5 | 96.00 | 19.30 | 60.00 | 0.76 |
| 2015 | 8 | 404 | 50.50 | 75.00 | 1.31 |
| 2016 | 5 | -215 | -43.10 | 40.00 | -0.95 |
| 2017 | 8 | 32.00 | 4.10 | 50.00 | 0.23 |
| 2018 | 8 | 11.00 | 1.30 | 50.00 | 0.07 |
| 2019 | 7 | 89.00 | 12.70 | 71.00 | 0.57 |
| 2020 | 4 | 71.00 | 17.70 | 50.00 | 0.26 |
| 2021 | 11 | 236 | 21.40 | 36.00 | 0.54 |
| 2022 | 9 | 265 | 29.40 | 56.00 | 0.90 |
| 2023 | 7 | 216 | 30.90 | 57.00 | 0.52 |
| 2024 | 9 | -228 | -25.30 | 44.00 | -0.40 |
| 2025 | 6 | 339 | 56.40 | 50.00 | 0.64 |

## Extra checks

- NFP: 64 trades, $919 in total, avg $14.36, win 53%.
- CPI: 28 trades, $558 in total, avg $19.94, win 54%.
- Average |08:29 -> 08:34 close| move: event days 34.3 bp vs other days 8.6 bp (the release is real).
- Mean $ a trade (real cost), event days vs placebo days (average over 1000 draws), per version:

| version | event_avg_usd | placebo_avg_usd | placebo_p95_usd | event_sh_all | placebo_sh_all_p95 |
|---|---|---|---|---|---|
| E5|c0.0|X1|S=none | -4.59 | -0.92 | 7.71 | -0.34 | 0.33 |
| E5|c0.0|X1|S=P0 | -1.59 | -1.98 | 2.20 | -0.08 | 0.11 |
| E5|c0.0|X2|S=none | -4.74 | -1.37 | 8.05 | -0.29 | 0.29 |
| E5|c0.0|X2|S=P0 | -1.61 | -1.84 | 2.90 | -0.07 | 0.13 |
| E5|c1.0|X1|S=none | 14.22 | 1.91 | 21.12 | 0.29 | 0.41 |
| E5|c1.0|X1|S=P0 | 16.05 | 1.23 | 14.73 | 0.40 | 0.35 |
| E5|c1.0|X2|S=none | 11.43 | 0.97 | 23.07 | 0.26 | 0.39 |
| E5|c1.0|X2|S=P0 | 13.08 | 1.27 | 16.90 | 0.35 | 0.34 |
| E15|c0.0|X1|S=none | -5.07 | -2.25 | 6.31 | -0.35 | 0.25 |
| E15|c0.0|X1|S=P0 | -4.01 | -1.49 | 3.69 | -0.22 | 0.20 |
| E15|c0.0|X2|S=none | -6.81 | -3.50 | 6.48 | -0.38 | 0.20 |
| E15|c0.0|X2|S=P0 | -4.43 | -1.30 | 4.44 | -0.24 | 0.20 |
| E15|c1.0|X1|S=none | -1.95 | -0.89 | 19.72 | -0.04 | 0.37 |
| E15|c1.0|X1|S=P0 | -8.72 | 1.97 | 17.75 | -0.18 | 0.39 |
| E15|c1.0|X2|S=none | -7.74 | -4.23 | 19.53 | -0.13 | 0.30 |
| E15|c1.0|X2|S=P0 | -12.94 | 2.33 | 20.39 | -0.25 | 0.40 |


Placebo dates (1000 draws, same count per year): pick's p2+p3 Sharpe 0.37; single p 0.227; family-wise p 0.583; all-period statistic family-wise p 0.183.


## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| E5|c1.0|X1|S=P0 | 59 | 0.24 | 0.42 | 0.47 | 0.07 | 16.05 | 1.93 |
| E5|c1.0|X2|S=P0 | 59 | 0.24 | 0.45 | 0.23 | 0.03 | 13.08 | 1.63 |
| E5|c1.0|X2|S=none | 59 | 0.17 | 0.36 | 0.29 | -0.44 | 11.43 | 1.47 |
| E5|c1.0|X1|S=none | 59 | 0.17 | 0.39 | 0.29 | -0.25 | 14.22 | 1.75 |
| E15|c1.0|X1|S=P0 | 64 | 0.11 | 0.06 | -0.36 | -1.55 | -8.72 | -0.55 |
| E15|c1.0|X2|S=P0 | 64 | 0.09 | 0.05 | -0.64 | -1.48 | -12.94 | -0.97 |
| E15|c1.0|X1|S=none | 64 | 0.06 | 0.08 | -0.04 | -1.32 | -1.95 | 0.13 |
| E15|c1.0|X2|S=none | 64 | 0.02 | 0.00 | -0.18 | -1.38 | -7.74 | -0.45 |
| E5|c0.0|X2|S=P0 | 208 | -0.03 | -0.07 | 0.08 | -0.44 | -1.61 | 0.16 |
| E5|c0.0|X1|S=P0 | 208 | -0.03 | -0.10 | 0.17 | -0.46 | -1.59 | 0.16 |
| E15|c0.0|X1|S=P0 | 208 | -0.08 | -0.06 | -0.47 | -0.60 | -4.01 | -0.08 |
| E15|c0.0|X2|S=P0 | 208 | -0.11 | -0.11 | -0.41 | -0.56 | -4.43 | -0.12 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 24 rows (bot r8t2).
