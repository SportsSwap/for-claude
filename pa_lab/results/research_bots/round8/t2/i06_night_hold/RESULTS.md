# Idea 6 - Gold night hold (S-2 + P-G2 baseline, C-D5 conditional) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** buy gold for the night. Baseline (S-2 / P-G2): buy every night at the COMEX settle or the 18:00 New
  York reopen and sell at 02:00-08:20 New York. Conditional (C-D5): only after a hard COMEX sell-off, with a buy limit
  below the settle during Asian hours.
- **Baseline: a 2024-2025 regime, not an edge.** The best plain night hold (buy 18:00, sell 02:00 New York, every
  night) made money at real cost only thinly before 2024: Sharpe 0.35 / 0.21 / 2.14 (p1/p2/p3), $3.44 a trade, and it
  turns into a loss with 2x cost or 2 ticks of slippage. It is no better than holding gold at other times of the day
  (placebo clock windows p 0.69). S-2 exactly as published (18:05 -> 03:00, Mon-Thu): Sharpe -0.05 in p1 - flat in
  2013-2021, as the outside study warned. Holding gold through the night mostly caught gold's 2024-2025 bull run.
- **Conditional pick (NEAR-MISS):** after a COMEX day that fell hard (return <= -1 x its 20-day sd) and closed in the
  bottom quarter of its range, put a buy limit 0.25 x ATR below the settle from the 18:00 reopen to 02:55, take profit
  at the COMEX midpoint, else sell at 03:00 New York (London open). Sharpe 0.64 / 0.48 / 1.66 (TradingView way 0.68 /
  0.48 / 1.66), about 10 trades a year, $29 a trade and $284 a year on 1 MGC ($2,900 on GC), worst drop $285. It
  survives 2x cost and bad fills. It FAILS the bar on: p2 Sharpe 0.48 (< 0.5), too few trades in p2/p3 (28 / 12), and
  the luck test (signal day-shift placebo p 0.15 on p2+p3; 0.025 over all years). The same limit order on nights
  WITHOUT the signal earns ~$2.70 a trade (Sharpe 0.04 / -0.40 / 1.38): the weak-day filter does the work.
- **From Sydney:** fully by hand - place the limit at the 10:00 (summer) / 08:00 (winter) reopen, sell what is left at
  19:00 / 17:00 Sydney. Script: candidate.pine (labelled NEAR-MISS).

**Fate: passes the first screen (see below)**

Versions run: 150 (108 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 47, p2 96, p3 97, all three 40 of 108.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score 0.49): `C|Z1.0|IBS1|C2|X3|S=none`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 0.64 | 0.48 | 1.66 | 0.78 |
| no cost | 0.78 | 0.64 | 1.69 | 0.89 |
| 0.005% a round trip | 0.75 | 0.6 | 1.68 | 0.86 |
| 0.02% a round trip | 0.66 | 0.46 | 1.65 | 0.78 |
| 2x real cost | 0.51 | 0.32 | 1.64 | 0.66 |
| bad fills (+2 ticks a side) | 0.56 | 0.39 | 1.65 | 0.71 |
| GC cost view | 0.68 | 0.53 | 1.67 | 0.81 |
| TradingView way (touch fills, O-H-L-C order), real cost | 0.68 | 0.48 | 1.66 | 0.8 |

- Trades p1/p2/p3: 87 / 28 / 12; $ per period on 1 MGC: 1,310 / 262 / 2,137 (TradingView way 1,392 / 261 / 2,137).
- 1 MGC, real cost: $284 a year, $29.21 a trade (gross 3.24 pts vs 0.324 cost), win rate 63%, worst month $-182, worst drop $285, longest losing streak 4 trades, without the best 1% (2 trades) $2,381 in total.
- Buys 127 trades $3,709; sells 0 trades $0. Median hold 387 minutes.
- 2x cost $252 a year; bad fills $266 a year; GC ($100/pt) $2,928 a year (worst drop $2,840). Exits: {'time': 117, 'stop': 0, 'target': 10, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 0 | 0.00 | - | - | 0.00 |
| 2013 | 15 | 287 | 19.10 | 73.00 | 0.65 |
| 2014 | 8 | 272 | 34.00 | 100 | 2.27 |
| 2015 | 6 | -104 | -17.30 | 50.00 | -0.70 |
| 2016 | 9 | 374 | 41.60 | 78.00 | 1.99 |
| 2017 | 10 | 96.00 | 9.60 | 60.00 | 1.01 |
| 2018 | 9 | 14.00 | 1.50 | 67.00 | 0.24 |
| 2019 | 8 | -34.00 | -4.20 | 50.00 | -0.44 |
| 2020 | 9 | 196 | 21.80 | 44.00 | 0.82 |
| 2021 | 13 | 209 | 16.00 | 46.00 | 0.64 |
| 2022 | 14 | 128 | 9.10 | 57.00 | 0.52 |
| 2023 | 8 | 145 | 18.20 | 62.00 | 1.04 |
| 2024 | 11 | 333 | 30.30 | 64.00 | 0.78 |
| 2025 | 7 | 1,793 | 256 | 71.00 | 1.75 |

### Baseline family pick (robust p1 score 0.30): `B|E1|X0=02:00|all|S=none`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 0.35 | 0.21 | 2.14 | 0.59 |
| no cost | 1.33 | 1.03 | 2.45 | 1.43 |
| 0.005% a round trip | 1.13 | 0.79 | 2.3 | 1.23 |
| 0.02% a round trip | 0.51 | 0.05 | 1.86 | 0.62 |
| 2x real cost | -0.64 | -0.62 | 1.83 | -0.26 |
| bad fills (+2 ticks a side) | -0.87 | -0.82 | 1.76 | -0.45 |
| GC cost view | 0.63 | 0.45 | 2.23 | 0.83 |
| TradingView way (touch fills, O-H-L-C order), real cost | 0.35 | 0.21 | 2.14 | 0.59 |

- Trades p1/p2/p3: 2243 / 730 / 366; $ per period on 1 MGC: 2,002 / 629 / 8,869 (TradingView way 2,002 / 629 / 8,869).
- 1 MGC, real cost: $880 a year, $3.44 a trade (gross 0.67 pts vs 0.324 cost), win rate 51%, worst month $-1,173, worst drop $3,939, longest losing streak 9 trades, without the best 1% (34 trades) $-2,655 in total.
- Buys 3339 trades $11,501; sells 0 trades $0. Median hold 479 minutes.
- 2x cost $52 a year; bad fills $-142 a year; GC ($100/pt) $11,196 a year (worst drop $33,088). Exits: {'time': 3339, 'stop': 0, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 20 | 76.00 | 3.80 | 60.00 | 1.11 |
| 2013 | 255 | 821 | 3.20 | 55.00 | 0.75 |
| 2014 | 233 | -83.00 | -0.40 | 49.00 | -0.07 |
| 2015 | 254 | 885 | 3.50 | 52.00 | 1.53 |
| 2016 | 258 | 1,797 | 7.00 | 50.00 | 1.67 |
| 2017 | 255 | -34.00 | -0.10 | 49.00 | 0.01 |
| 2018 | 258 | -441 | -1.70 | 46.00 | -0.87 |
| 2019 | 258 | -135 | -0.50 | 50.00 | -0.17 |
| 2020 | 259 | -1,413 | -5.50 | 49.00 | -1.08 |
| 2021 | 257 | 920 | 3.60 | 52.00 | 1.06 |
| 2022 | 258 | -1,731 | -6.70 | 47.00 | -1.55 |
| 2023 | 257 | 1,318 | 5.10 | 52.00 | 1.56 |
| 2024 | 259 | 2,078 | 8.00 | 54.00 | 1.39 |
| 2025 | 258 | 7,443 | 28.80 | 55.00 | 2.23 |

## Baseline vs conditional, side by side

| rows | trades p1/p2/p3 | Sharpe p1 / p2 / p3 | avg $ a trade | avg gross pts |
|---|---|---|---|---|
| B|E2|X1=03:00|all|S=none | 2234/730/365 | -0.22 / -0.01 / 2.21 | 2.20 | 0.54 |
| B|E2|X1=03:00|MonThu|S=none | 1791/586/291 | -0.05 / 1.05 / 1.71 | 2.82 | 0.61 |
| C|Z1.0|IBS0|C1|X1|S=none | 314/96/50 | -0.20 / 0.18 / 1.04 | 2.32 | 0.56 |
| C|Z1.5|IBS0|C1|X1|S=none | 158/50/27 | 0.09 / 0.14 / 0.32 | 3.37 | 0.66 |
| C|Z1.0|IBS1|C1|X1|S=none | 240/78/34 | -0.05 / 0.46 / 0.79 | 3.74 | 0.70 |
| C|Z1.5|IBS1|C1|X1|S=none | 134/44/23 | 0.06 / 0.27 / 0.44 | 4.14 | 0.74 |
| Cmirror|Z1.0|C1|X1|S=none | 321/102/54 | -0.50 / -0.63 / -0.75 | -7.01 | -0.38 |

Buy-and-hold gold (gold-day close to close) Sharpe: p1 0.09, p2 0.89, p3 2.26, all 0.53.

B pick by weekday of the exit morning (real cost, $ on 1 MGC / avg $):
Mon 1,331 / 2.00, Tue 2,292 / 3.42, Wed 2,618 / 3.90, Thu 864 / 1.28, Fri 4,396 / 6.67

Day leg of the B pick (long from its exit to the next entry, no cost): Sharpe p1 -0.51, p2 0.56, p3 1.37; avg gross 0.11 pts.

Reported only - B pick with a 1.0 ATR disaster stop: Sharpe 0.27 / 0.21 / 1.67.

Mirror (short after a strong COMEX day), 12 rows: p1 Sharpe range -0.58 to 0.07.

## Luck tests - baseline family pick

- t-test on net % per trade: t 2.15, p 0.0316, Bonferroni (idea) p 1.000, Bonferroni (all r8t2 versions) p 1.000.
- Trade-order reshuffle (10,000): worst drop $ median 2,707, 5-95% 1,868 - 4,232, worst 8,577 (real order 3,939).
- Deflated Sharpe (all 288,303 TRIALS.csv rows): probability 0.000 (needs ~0.95; Sharpe 0.59 vs the luck bar 1.79).
- Market-structure null (placebo clock windows, 25 shifts of 6-18 h), family-wise, statistic p2+p3 Sharpe: p = 0.692; all-period statistic p = 0.231.

## Luck tests - conditional family pick

- t-test on net % per trade: t 2.92, p 0.0041, Bonferroni (idea) p 0.619, Bonferroni (all r8t2 versions) p 1.000.
- Trade-order reshuffle (10,000): worst drop $ median 431, 5-95% 296 - 692, worst 1,098 (real order 285).
- Deflated Sharpe (all 288,303 TRIALS.csv rows): probability 0.000 (needs ~0.95; Sharpe 0.78 vs the luck bar 1.79).
- Market-structure null (day-shift placebo of the signal, +/-20-60 days, 1,000 draws), family-wise, statistic p2+p3 Sharpe: p = 0.153; all-period statistic p = 0.025.

## What the filter removes (CLAUDE.md item 6): the conditional pick's limit order on other nights

| rows | trades | n_p1/p2/p3 | avg_usd | win% | sh_p1 | sh_p2 | sh_p3 |
|---|---|---|---|---|---|---|---|
| signal nights (the pick) | 127 | 87/28/12 | 29.21 | 63.0 | 0.64 | 0.48 | 1.66 |
| nights the filter removes | 1091 | 750/211/130 | 2.68 | 55.0 | 0.04 | -0.4 | 1.38 |
| every night | 1218 | 837/239/142 | 5.44 | 56.0 | 0.35 | -0.2 | 2.04 |

## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| C|Z1.0|IBS1|C2|X3|S=none | 87 | 0.49 | 0.64 | 0.48 | 1.66 | 29.21 | 3.24 |
| C|Z1.5|IBS1|C2|X3|S=none | 49 | 0.49 | 0.54 | 0.19 | 1.45 | 37.56 | 4.08 |
| C|Z1.5|IBS0|C2|X3|S=none | 64 | 0.48 | 0.59 | 0.17 | 0.90 | 24.89 | 2.81 |
| C|Z1.0|IBS1|C2|X1|S=none | 87 | 0.47 | 0.67 | 0.50 | 1.59 | 30.31 | 3.36 |
| C|Z1.0|IBS1|C2|X3|S=1ATR | 87 | 0.46 | 0.64 | 0.48 | 1.66 | 28.93 | 3.22 |
| C|Z1.5|IBS1|C2|X1|S=none | 49 | 0.45 | 0.53 | 0.19 | 1.35 | 35.69 | 3.89 |
| C|Z1.5|IBS0|C2|X1|S=none | 64 | 0.45 | 0.57 | 0.17 | 0.78 | 23.18 | 2.64 |
| C|Z1.5|IBS1|C2|X3|S=1ATR | 49 | 0.45 | 0.53 | 0.19 | 1.45 | 37.10 | 4.03 |
| C|Z1.0|IBS1|C2|X1|S=1ATR | 87 | 0.44 | 0.67 | 0.50 | 1.59 | 30.04 | 3.33 |
| C|Z1.0|IBS1|C2|X2|S=1ATR | 87 | 0.44 | 0.65 | 0.34 | 0.58 | 21.46 | 2.47 |
| C|Z1.0|IBS0|C2|X3|S=none | 122 | 0.44 | 0.54 | 0.53 | 1.35 | 19.33 | 2.26 |
| C|Z1.5|IBS1|C2|X2|S=1ATR | 49 | 0.43 | 0.65 | 0.31 | -0.18 | 20.46 | 2.37 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 150 rows (bot r8t2).
