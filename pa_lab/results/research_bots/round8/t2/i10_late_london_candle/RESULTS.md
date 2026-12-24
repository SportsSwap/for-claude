# Idea 10 - Krueger late-London 15-minute candle, first break (S-6) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** Krueger's 15-minute "reference candle" in the late London morning (05:00-06:45 New York): buy a break
  of its high or sell a break of its low, stop at the other side, first break only.
- **Result: DEAD, and the random walk confirms why.** All 9 versions lost in p1 (robust -1.81). Before costs the real
  gold result was ~0 R a trade (-0.04 to +0.04 R) - the same as on a driftless random walk (40 seeds, |t| mostly < 2,
  no positive edge). The candles are tiny (median risk ~1.4 points), so the 0.324-point cost eats ~0.26 R a trade and
  the pick wins only 13% of its trades. (On the random walk the strict "target must trade one tick through" rule
  costs a little, -0.05 R for the 2R-target rows: a conservative fill, not an edge.) This agrees with Krueger's own corrected test ("no edge"); their older +0.26 R was a backtest
  artefact. No script.

**Fate: DEAD at the first screen**

Versions run: 9 (9 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 0, p2 0, p3 1, all three 0 of 9.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score -1.81): `K|06:30|T2_16:00`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | -1.0 | -1.76 | -0.8 | -1.13 |
| no cost | 0.07 | -0.89 | -0.36 | -0.17 |
| 0.005% a round trip | -0.15 | -1.15 | -0.57 | -0.4 |
| 0.02% a round trip | -0.83 | -1.92 | -1.19 | -1.09 |
| 2x real cost | -2.08 | -2.62 | -1.23 | -2.08 |
| bad fills (+2 ticks a side) | -2.33 | -2.82 | -1.33 | -2.3 |
| GC cost view | -0.69 | -1.51 | -0.67 | -0.85 |
| TradingView way (touch fills, O-H-L-C order), real cost | -1.0 | -1.76 | -0.8 | -1.13 |

- Trades p1/p2/p3: 2205 / 724 / 363; $ per period on 1 MGC: -6,535 / -4,528 / -2,789 (TradingView way -6,535 / -4,528 / -2,789).
- 1 MGC, real cost: $-1,059 a year, $-4.21 a trade (gross -0.10 pts vs 0.324 cost), win rate 13%, worst month $-985, worst drop $14,833, longest losing streak 46 trades, without the best 1% (33 trades) $-27,538 in total.
- Buys 1636 trades $-8,552; sells 1656 trades $-5,300. Median hold 60 minutes.
- 2x cost $-1,875 a year; bad fills $-2,066 a year; GC ($100/pt) $-8,227 a year (worst drop $118,467). Exits: {'time': 436, 'stop': 2856, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 19 | -75.00 | -4.00 | 11.00 | -1.54 |
| 2013 | 249 | -5.00 | -0.00 | 17.00 | -0.09 |
| 2014 | 249 | -673 | -2.70 | 13.00 | -1.00 |
| 2015 | 250 | -442 | -1.80 | 14.00 | -0.61 |
| 2016 | 251 | -1,208 | -4.80 | 10.00 | -1.76 |
| 2017 | 250 | -1,268 | -5.10 | 10.00 | -3.15 |
| 2018 | 250 | -854 | -3.40 | 12.00 | -1.83 |
| 2019 | 248 | -653 | -2.60 | 12.00 | -1.10 |
| 2020 | 251 | -834 | -3.30 | 16.00 | -0.65 |
| 2021 | 251 | -482 | -1.90 | 14.00 | -0.58 |
| 2022 | 256 | -3,361 | -13.10 | 9.00 | -3.64 |
| 2023 | 254 | -1,037 | -4.10 | 12.00 | -1.07 |
| 2024 | 258 | 190 | 0.70 | 16.00 | 0.10 |
| 2025 | 256 | -3,151 | -12.30 | 13.00 | -1.39 |

## R per trade, random walk and control

Real gold, all 9 versions (R = initial risk = candle range + any fill gap; real cost):

| name | trades | R_gross | R_net | risk_pts | sh_p1 | sh_p2 | sh_p3 |
|---|---|---|---|---|---|---|---|
| K|05:00|T1trail | 3292 | -0.01 | -0.26 | 1.51 | -2.94 | -1.95 | -2.03 |
| K|05:00|T2_16:00 | 3292 | -0.02 | -0.26 | 1.51 | -1.12 | -1.30 | -0.34 |
| K|05:00|T3_2R | 3292 | -0.04 | -0.28 | 1.51 | -2.73 | -1.57 | -1.56 |
| K|05:45|T1trail | 3295 | 0.01 | -0.26 | 1.37 | -3.26 | -1.34 | -0.78 |
| K|05:45|T2_16:00 | 3295 | -0.00 | -0.28 | 1.37 | -1.28 | -0.62 | 0.06 |
| K|05:45|T3_2R | 3295 | -0.01 | -0.29 | 1.37 | -2.65 | -1.70 | -0.71 |
| K|06:30|T1trail | 3292 | -0.01 | -0.27 | 1.46 | -2.71 | -3.15 | -2.27 |
| K|06:30|T2_16:00 | 3292 | 0.04 | -0.23 | 1.46 | -1.00 | -1.76 | -0.80 |
| K|06:30|T3_2R | 3292 | -0.02 | -0.28 | 1.46 | -2.24 | -2.59 | -2.02 |


RANDOM WALK (40 seeds x 260 days, driftless 24h minutes, gold-like volatility), before costs:

| name | trades | mean_R | mean_bp | t |
|---|---|---|---|---|
| K|05:00|T1trail | 10400 | -0.024 | -0.205 | -2.352 |
| K|05:00|T2_16:00 | 10400 | -0.031 | -0.256 | -0.801 |
| K|05:00|T3_2R | 10400 | -0.053 | -0.486 | -3.910 |
| K|05:45|T1trail | 10400 | -0.011 | -0.069 | -1.024 |
| K|05:45|T2_16:00 | 10400 | 0.028 | 0.188 | 0.699 |
| K|05:45|T3_2R | 10400 | -0.036 | -0.313 | -2.637 |
| K|06:30|T1trail | 10400 | 0.004 | 0.062 | 0.329 |
| K|06:30|T2_16:00 | 10400 | 0.048 | 0.381 | 1.214 |
| K|06:30|T3_2R | 10400 | -0.021 | -0.140 | -1.513 |

Krueger's older chain booked about +0.26 R on gold and positive R on a random market; this simulator shows about zero on the random walk (|t| small), so whatever the real result is, it is not an engine artefact.

- Random-side control for the pick (20 seeds): Sharpe p1/p2/p3 [-1.44, -1.72, -0.12] (sd [0.35, 0.46, 0.51]), avg $-4.34 a trade.


## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| K|06:30|T2_16:00 | 2205 | -1.81 | -1.00 | -1.76 | -0.80 | -4.21 | -0.10 |
| K|05:45|T2_16:00 | 2208 | -1.86 | -1.28 | -0.62 | 0.06 | -2.89 | 0.04 |
| K|06:30|T3_2R | 2205 | -1.96 | -2.24 | -2.59 | -2.02 | -4.51 | -0.13 |
| K|05:00|T2_16:00 | 2205 | -2.02 | -1.12 | -1.30 | -0.34 | -3.68 | -0.04 |
| K|05:00|T3_2R | 2205 | -2.17 | -2.73 | -1.57 | -1.56 | -4.56 | -0.13 |
| K|05:45|T3_2R | 2208 | -2.23 | -2.65 | -1.70 | -0.71 | -3.75 | -0.05 |
| K|06:30|T1trail | 2205 | -2.32 | -2.71 | -3.15 | -2.27 | -4.28 | -0.10 |
| K|05:00|T1trail | 2205 | -2.44 | -2.94 | -1.95 | -2.03 | -3.86 | -0.06 |
| K|05:45|T1trail | 2208 | -2.54 | -3.26 | -1.34 | -0.78 | -3.32 | -0.01 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 9 rows (bot r8t2).
