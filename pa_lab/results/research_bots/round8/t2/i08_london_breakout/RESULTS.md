# Idea 8 - Gold Asian-range -> London breakout (S-1) + London first-30-min breakout (S-5) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** gold's Asian range (01:05-04:05 London) is broken during London / New York hours; buy a break above
  it or sell a break below it with resting stop orders, 1% protective stop, everything closed at 19:00 London.
- **Result: HOLDS UP in the lab (a survivor).** Sharpe 1.20 / 0.68 / 0.91 (p1/p2/p3) at real MGC cost, the same the
  TradingView way (1.21 / 0.68 / 0.91), profitable at 0.02% cost in every period, ~280 trades a year, $8 a trade,
  about $2,240 a year on 1 MGC ($25,000 on GC), worst drop $4,592 (MGC). Buys and sells both make money. All 8 versions
  with the "A" range were positive in every period (22 of 40 overall). Luck tests: t-test passes the allowance
  (Bonferroni p 0.005), the slot-shuffle market null passes (p 0.050 on p2+p3, 0.005 over all years), a random-side
  control with the same fills loses. The deflated Sharpe over all ~288,000 lab trials fails, as it does for every lab
  strategy. My own independent re-coding of the rule from the raw minutes gave exactly the same 828 trades in 2015-2017.
- **Be careful:** the profit is thin against slippage - with 2 extra ticks a side on every stop/market fill the
  Sharpe drops to 0.50 / 0.18 / 0.64 ($1,117 a year). Most of the profit comes from the best 1% of trades (37 big trend
  days); without them it is +$6,213 over 13 years. Losing years: 2019 and 2023. The S-5 London 30-minute breakout
  (the other family) was weak (best robust score 0.12).
- **From Sydney:** the range ends 15:05 Sydney (summer) / 13:05 (winter): set both stop orders and their 1% stops by
  hand in the afternoon. The 19:00 London exit is 06:00 / 04:00 Sydney (asleep): needs a broker time exit or an
  alert-to-broker. Script: candidate.pine (LAB SURVIVOR, untested in TradingView).

**Fate: passes the first screen (see below)**

Versions run: 40 (40 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 25, p2 34, p3 38, all three 22 of 40.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score 0.79): `S1|A|touch|stopA|none|19:00`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 1.2 | 0.68 | 0.91 | 1.05 |
| no cost | 1.77 | 1.1 | 1.13 | 1.55 |
| 0.005% a round trip | 1.65 | 0.97 | 1.03 | 1.43 |
| 0.02% a round trip | 1.29 | 0.61 | 0.71 | 1.07 |
| 2x real cost | 0.63 | 0.27 | 0.69 | 0.56 |
| bad fills (+2 ticks a side) | 0.5 | 0.18 | 0.64 | 0.45 |
| GC cost view | 1.36 | 0.8 | 0.98 | 1.2 |
| TradingView way (touch fills, O-H-L-C order), real cost | 1.21 | 0.68 | 0.91 | 1.06 |

- Trades p1/p2/p3: 2458 / 819 / 391; $ per period on 1 MGC: 18,603 / 5,074 / 5,595 (TradingView way 18,820 / 5,074 / 5,595).
- 1 MGC, real cost: $2,239 a year, $7.98 a trade (gross 1.12 pts vs 0.324 cost), win rate 50%, worst month $-1,272, worst drop $4,592, longest losing streak 10 trades, without the best 1% (37 trades) $6,213 in total.
- Buys 1861 trades $17,152; sells 1807 trades $12,120. Median hold 763 minutes.
- 2x cost $1,330 a year; bad fills $1,117 a year; GC ($100/pt) $25,023 a year (worst drop $44,841). Exits: {'time': 3224, 'stop': 444, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 23 | -138 | -6.00 | 48.00 | -1.11 |
| 2013 | 285 | 3,047 | 10.70 | 53.00 | 1.48 |
| 2014 | 288 | 1,353 | 4.70 | 47.00 | 0.90 |
| 2015 | 287 | 1,271 | 4.40 | 52.00 | 0.89 |
| 2016 | 270 | 3,302 | 12.20 | 54.00 | 2.34 |
| 2017 | 271 | 133 | 0.50 | 47.00 | 0.06 |
| 2018 | 269 | 959 | 3.60 | 48.00 | 0.88 |
| 2019 | 277 | -1,756 | -6.30 | 46.00 | -1.30 |
| 2020 | 287 | 5,406 | 18.80 | 53.00 | 2.15 |
| 2021 | 272 | 4,809 | 17.70 | 49.00 | 2.24 |
| 2022 | 294 | 1,477 | 5.00 | 51.00 | 0.67 |
| 2023 | 289 | -398 | -1.40 | 45.00 | -0.20 |
| 2024 | 284 | 5,531 | 19.50 | 54.00 | 1.91 |
| 2025 | 272 | 4,276 | 15.70 | 49.00 | 0.90 |

## Extra checks

- Best S1 (Asian range): `S1|A|touch|stopA|none|19:00` robust 0.79, Sharpe 1.20 / 0.68 / 0.91, trades 2458/819/391, avg $7.98.
- Best S5 (London 30 min): `S5|other|none|16:00` robust 0.12, Sharpe 0.42 / -0.59 / 0.60, trades 2250/729/363, avg $1.69.
- Correlation of daily pnl S1 pick vs S5 pick (days both trade): 0.24 on 3227 days.
- Trading days kept by the range-size rules (of 3376 gold days): S1 stopA rows ~3,262, stopB rows ~2,326, S5 ~3,342.
- Pick: average initial risk (points) by period: p1 13.90, p2 19.38, p3 31.94 vs the 0.324-point cost.
- Random-side control (the pick's fills and exits, random direction, 20 seeds): Sharpe p1/p2/p3 [-0.74, -0.62, -0.37] (sd [0.32, 0.53, 0.99]), avg $-4.27 a trade (sd 2.33).

## Luck tests (pick)

- t-test on net % per trade: t 3.83, p 0.0001, Bonferroni (idea) p 0.005, Bonferroni (all r8t2 versions) p 0.038.
- Trade-order reshuffle (10,000): worst drop $ median 3,887, 5-95% 2,767 - 5,990, worst 10,724 (real order 4,592).
- Deflated Sharpe (all 288,303 TRIALS.csv rows): probability 0.000 (needs ~0.95; Sharpe 1.05 vs the luck bar 2.05).
- Market-structure null (slot shuffle year by year, 200 draws, max over all 40 versions), family-wise, statistic p2+p3 Sharpe: p = 0.050; all-period statistic p = 0.005.

## What the range-size filter removes (CLAUDE.md item 6)

| rows | trades | n_p1/p2/p3 | avg_usd | win% | sh_p1 | sh_p2 | sh_p3 |
|---|---|---|---|---|---|---|---|
| kept (range <= 1%, the pick) | 3668 | 2458/819/391 | 7.98 | 50.0 | 1.2 | 0.68 | 0.91 |
| skipped (range > 1%) | 117 | 72/9/36 | 19.17 | 47.0 | 0.41 | -0.25 | 0.47 |

## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| S1|A|touch|stopA|none|19:00 | 2458 | 0.79 | 1.20 | 0.68 | 0.91 | 7.98 | 1.12 |
| S1|A|touch|stopA|none|16:55 | 2421 | 0.75 | 1.10 | 0.73 | 0.87 | 7.34 | 1.06 |
| S1|A|touch|stopA|2.5R+BE|19:00 | 2459 | 0.71 | 1.16 | 0.65 | 0.78 | 7.15 | 1.04 |
| S1|A|touch|stopA|2.5R+BE|16:55 | 2422 | 0.67 | 1.06 | 0.70 | 0.88 | 6.91 | 1.02 |
| S1|A|close5|stopA|none|19:00 | 2444 | 0.64 | 0.90 | 0.68 | 1.13 | 7.19 | 1.04 |
| S1|A|close5|stopA|none|16:55 | 2406 | 0.59 | 0.84 | 0.84 | 1.21 | 7.10 | 1.03 |
| S1|A|close5|stopA|2.5R+BE|19:00 | 2445 | 0.56 | 0.83 | 0.62 | 1.06 | 6.38 | 0.96 |
| S1|A|close5|stopA|2.5R+BE|16:55 | 2407 | 0.52 | 0.79 | 0.80 | 1.24 | 6.70 | 0.99 |
| S1|B|touch|stopA|none|19:00 | 2165 | 0.47 | 0.40 | 0.35 | 0.66 | 3.62 | 0.69 |
| S1|B|touch|stopA|none|16:55 | 2163 | 0.42 | 0.32 | 0.52 | 0.68 | 3.52 | 0.68 |
| S1|B|touch|stopA|2.5R+BE|19:00 | 2165 | 0.40 | 0.33 | 0.36 | 0.58 | 2.97 | 0.62 |
| S1|B|touch|stopA|2.5R+BE|16:55 | 2163 | 0.36 | 0.27 | 0.50 | 0.70 | 3.13 | 0.64 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 40 rows (bot r8t2).
