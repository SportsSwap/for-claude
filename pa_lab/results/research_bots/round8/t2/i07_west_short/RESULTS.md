# Idea 7 - Short gold's Western session after an Asian run-up (P-G1) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** short gold for the New York day after it rose in Asian hours ("New York sells what Asia bought").
- **Result: DEAD.** The pick (short at the London open after a run-up of >= 0.5 ATR, out 16:59, 1 ATR stop) had a
  robust p1 score 0.20 (< 0.3), Sharpe 0.14 / -0.50 / -1.40, -$13 a trade. No version was positive in all three
  periods (0 of 36). The plain "short every Western session" (no gate) lost in most years; gold's 2019-2025 bull market
  ran over the shorts (2025: -$3,046 on the pick). The mirror (long the Western session) lost too, so there is no
  clean day-session pattern to trade in 2013-2025. Hold ~14 hours. No script (failed the first screen).

**Fate: DEAD at the first screen**

Versions run: 42 (36 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 17, p2 17, p3 4, all three 0 of 36.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score 0.20): `r0.5|E2|X2|S=1ATR`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 0.14 | -0.5 | -1.4 | -0.25 |
| no cost | 0.28 | -0.43 | -1.34 | -0.14 |
| 0.005% a round trip | 0.25 | -0.45 | -1.37 | -0.17 |
| 0.02% a round trip | 0.16 | -0.52 | -1.45 | -0.25 |
| 2x real cost | -0.0 | -0.58 | -1.45 | -0.36 |
| bad fills (+2 ticks a side) | -0.04 | -0.6 | -1.46 | -0.39 |
| GC cost view | 0.18 | -0.48 | -1.38 | -0.22 |
| TradingView way (touch fills, O-H-L-C order), real cost | 0.14 | -0.5 | -1.4 | -0.25 |

- Trades p1/p2/p3: 177 / 52 / 46; $ per period on 1 MGC: 527 / -839 / -3,271 (TradingView way 527 / -839 / -3,271).
- 1 MGC, real cost: $-274 a year, $-13.03 a trade (gross -0.98 pts vs 0.324 cost), win rate 48%, worst month $-1,051, worst drop $6,799, longest losing streak 7 trades, without the best 1% (3 trades) $-6,219 in total.
- Buys 0 trades $0; sells 275 trades $-3,583. Median hold 839 minutes.
- 2x cost $-342 a year; bad fills $-358 a year; GC ($100/pt) $-2,543 a year (worst drop $66,964). Exits: {'time': 247, 'stop': 28, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 1 | -107 | -106 | 0.00 | -3.46 |
| 2013 | 14 | -1.00 | -0.10 | 43.00 | 0.03 |
| 2014 | 17 | -221 | -13.00 | 41.00 | -0.64 |
| 2015 | 16 | 231 | 14.40 | 75.00 | 0.71 |
| 2016 | 27 | 306 | 11.40 | 44.00 | 0.36 |
| 2017 | 25 | 68.00 | 2.70 | 56.00 | 0.17 |
| 2018 | 21 | -374 | -17.80 | 48.00 | -1.14 |
| 2019 | 24 | 360 | 15.00 | 58.00 | 0.81 |
| 2020 | 24 | 426 | 17.80 | 54.00 | 0.71 |
| 2021 | 12 | -304 | -25.30 | 42.00 | -0.50 |
| 2022 | 17 | -1,289 | -75.80 | 41.00 | -1.83 |
| 2023 | 18 | 86.00 | 4.80 | 56.00 | 0.11 |
| 2024 | 22 | 283 | 12.90 | 50.00 | 0.29 |
| 2025 | 37 | -3,046 | -82.30 | 27.00 | -1.59 |

## The plain Western-hours drift (r = 0, no gate, no stop) by year

| year | $ r0.0|E1|X1|S=none | Sh r0.0|E1|X1|S=none | $ r0.0|E2|X1|S=none | Sh r0.0|E2|X1|S=none | $ mirror_long|r0.0|E1|X1 | Sh mirror_long|r0.0|E1|X1 | $ mirror_long|r0.0|E2|X1 | Sh mirror_long|r0.0|E2|X1 |
|---|---|---|---|---|---|---|---|---|
| 2012 | -266 | -5.32 | -216 | -3.82 | 227 | 4.74 | 178 | 3.22 |
| 2013 | 692 | 0.29 | 4,730 | 1.82 | -2,351 | -1.22 | -6,389 | -2.51 |
| 2014 | -610 | -0.52 | -935 | -0.66 | -1,062 | -0.83 | -737 | -0.42 |
| 2015 | 350 | 0.21 | 1,552 | 1.03 | -2,021 | -1.58 | -3,224 | -2.18 |
| 2016 | 843 | 0.57 | 121 | -0.04 | -2,515 | -1.91 | -1,793 | -1.05 |
| 2017 | -1,520 | -1.83 | -1,983 | -2.09 | -146 | -0.15 | 318 | 0.37 |
| 2018 | -548 | -0.64 | -1,146 | -1.08 | -1,124 | -1.29 | -526 | -0.44 |
| 2019 | -946 | -0.86 | -1,810 | -1.36 | -726 | -0.62 | 138 | 0.12 |
| 2020 | -1,121 | -0.56 | -1,498 | -0.60 | -558 | -0.16 | -181 | 0.05 |
| 2021 | 232 | 0.07 | 1,679 | 0.76 | -1,904 | -0.99 | -3,351 | -1.57 |
| 2022 | -1,131 | -0.69 | -609 | -0.35 | -541 | -0.21 | -1,063 | -0.38 |
| 2023 | -97.00 | -0.11 | -493 | -0.28 | -1,568 | -0.74 | -1,172 | -0.48 |
| 2024 | 247 | 0.01 | -1,537 | -0.61 | -1,925 | -0.72 | -142 | 0.02 |
| 2025 | -719 | -0.28 | -4,565 | -1.08 | -953 | -0.15 | 2,893 | 0.75 |

Pick split (real cost, 1 MGC): Mondays 80 trades avg $-26.84; other days 195 avg $-7.37. NFP/CPI days 13 avg $-13.35; other days avg $-13.01.
2013-2018: 121 trades $-99; 2019-2025 (gold bull years): 154 trades $-3,484.

Mirror rows (long the Western session), Sharpe p1/p2/p3: mirror_long|r0.0|E1|X1 -0.91/-0.44/-0.65; mirror_long|r0.5|E1|X1 -0.89/-0.61/-0.66; mirror_long|r1.0|E1|X1 -0.66/-0.47/-0.43; mirror_long|r0.0|E2|X1 -0.92/-0.26/0.38; mirror_long|r0.5|E2|X1 -0.65/-1.01/-1.28; mirror_long|r1.0|E2|X1 -0.68/-1.27/-0.91


## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| r1.0|E2|X2|S=1ATR | 27 | 0.40 | 0.65 | 0.73 | -1.11 | 23.78 | 2.70 |
| r1.0|E2|X2|S=none | 27 | 0.38 | 0.68 | 1.03 | -1.09 | 40.17 | 4.34 |
| r1.0|E2|X1|S=1ATR | 27 | 0.25 | 0.40 | 0.82 | -0.90 | 16.93 | 2.02 |
| r1.0|E2|X3|S=1ATR | 27 | 0.21 | 0.36 | 0.79 | -0.90 | 11.63 | 1.49 |
| r1.0|E2|X1|S=none | 27 | 0.21 | 0.42 | 1.11 | -0.74 | 33.49 | 3.67 |
| r0.5|E2|X2|S=1ATR | 177 | 0.20 | 0.14 | -0.50 | -1.40 | -13.03 | -0.98 |
| r0.0|E2|X2|S=1ATR | 2253 | 0.17 | 0.40 | -0.53 | -1.29 | -1.25 | 0.20 |
| r1.0|E2|X3|S=none | 27 | 0.17 | 0.38 | 1.11 | -0.74 | 28.20 | 3.14 |
| r0.5|E2|X2|S=none | 177 | 0.14 | 0.01 | -0.23 | -1.38 | -12.51 | -0.93 |
| r0.0|E1|X2|S=1ATR | 2253 | 0.14 | 0.26 | -0.31 | -0.42 | -0.02 | 0.32 |
| r0.5|E1|X2|S=1ATR | 283 | 0.14 | 0.29 | -0.40 | -1.48 | -7.78 | -0.45 |
| r1.0|E1|X2|S=1ATR | 55 | 0.14 | 0.18 | 0.59 | -1.72 | -8.52 | -0.53 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 42 rows (bot r8t2).
