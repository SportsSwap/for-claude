# Idea 12 - ASX after the US night: results (R8-T3, run 2026-12-24)

Declared in DECLARATION.md (D3 Sydney relay 72, G3 bad-US-night rebound 36, S4 fade the Wall St gap 24, mirrors 43; 175 versions). ASX = Dukascopy AUSIDXAUD minutes (Sydney), US = ES/NQ minutes. Data to 31 Dec 2025 only. Main cost: SPI 200 AP (A$25/pt, 2.24 pts a round trip). Strict fills pick; TradingView way beside.

## Days used (thin-data rule: the 10:10-16:25 window must be >= 80% full)

| year | ASX trading days (^AXJO) | usable D3/G3 (window + US day) | usable S4 (window) | skipped D3/G3 | skipped S4 |
|---|---|---|---|---|---|
| 2013 | 250 | 124 | 188 | 126 | 62 |
| 2014 | 252 | 170 | 177 | 82 | 75 |
| 2015 | 254 | 99 | 103 | 155 | 151 |
| 2016 | 253 | 156 | 161 | 97 | 92 |
| 2017 | 251 | 170 | 178 | 81 | 73 |
| 2018 | 253 | 223 | 228 | 30 | 25 |
| 2019 | 252 | 243 | 248 | 9 | 4 |
| 2020 | 255 | 247 | 252 | 8 | 3 |
| 2021 | 254 | 239 | 246 | 15 | 8 |
| 2022 | 251 | 242 | 242 | 9 | 9 |
| 2023 | 252 | 237 | 242 | 15 | 10 |
| 2024 | 254 | 246 | 248 | 8 | 6 |
| 2025 | 253 | 248 | 249 | 5 | 4 |

## How many versions are positive (AP real cost, strict fills)

| family | versions | p1 > 0 | p2 > 0 | p3 > 0 | all three > 0 | best p1 Sharpe | best robust p1 |
|---|---|---|---|---|---|---|---|
| D3 | 72 | 38 | 0 | 72 | 0 | 0.52 | 0.35 |
| G3 | 36 | 14 | 16 | 30 | 2 | 0.23 | 0.18 |
| S4 | 24 | 20 | 6 | 24 | 6 | 0.35 | 0.29 |
| D3m | 12 | 0 | 10 | 0 | 0 | -0.29 |  |
| D3u | 12 | 3 | 0 | 12 | 0 | 0.21 |  |
| G3m | 18 | 11 | 6 | 14 | 3 | 0.35 |  |
| NIGHT | 1 | 0 | 0 | 0 | 0 | -0.62 |  |

## Top 12 by robust p1 score (pickable versions)

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | bp_p1 | bp_p2 | bp_p3 | robust |
|---|---|---|---|---|---|---|---|---|---|---|
| D3 U1|G0.25|E1|X1|S1ATR | 175 | 103 | 31 | 0.52 | -1.54 | 1.25 | 14.78 | -13.13 | 13.45 | 0.35 |
| D3 U1|G0.25|E1|X1|Snone | 175 | 103 | 31 | 0.48 | -1.52 | 1.33 | 13.77 | -13.47 | 14.12 | 0.32 |
| D3 U2|G0.25|E1|X1|S1ATR | 169 | 100 | 34 | 0.35 | -1.36 | 0.69 | 9.23 | -11.57 | 7.51 | 0.31 |
| S4 k1.0|downs|X16:10|S1ATR20 | 76 | 48 | 23 | 0.32 | 0.29 | 0.91 | 19.84 | 4.01 | 15.34 | 0.29 |
| S4 k1.0|both|X16:10|S1ATR20 | 118 | 80 | 39 | 0.35 | 0.17 | 1.49 | 14.32 | 1.58 | 17.74 | 0.29 |
| D3 U2|G0.25|E1|X1|Snone | 169 | 100 | 34 | 0.32 | -1.36 | 0.76 | 8.37 | -12.30 | 8.12 | 0.29 |
| D3 U1|G0.5|E1|X1|S1ATR | 121 | 73 | 24 | 0.38 | -1.48 | 1.48 | 15.01 | -16.05 | 19.35 | 0.28 |
| S4 k1.0|downs|X16:10|Snone | 76 | 48 | 23 | 0.31 | 0.32 | 0.73 | 19.37 | 5.02 | 13.13 | 0.27 |
| S4 k1.0|both|X16:10|Snone | 118 | 80 | 39 | 0.34 | 0.16 | 1.32 | 13.98 | 1.70 | 16.44 | 0.26 |
| D3 U1|G0.25|E1|X2|S1ATR | 175 | 103 | 31 | 0.44 | -1.36 | 1.46 | 7.66 | -11.81 | 15.18 | 0.25 |
| D3 U1|G0.5|E1|X1|Snone | 121 | 73 | 24 | 0.34 | -1.44 | 1.58 | 13.59 | -16.49 | 20.21 | 0.25 |
| S4 k0.5|downs|X16:10|S1ATR20 | 280 | 134 | 60 | 0.32 | -1.19 | 0.51 | 6.19 | -9.03 | 4.39 | 0.24 |

Each family's own best robust version:

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | bp_p1 | bp_p2 | bp_p3 | robust |
|---|---|---|---|---|---|---|---|---|---|---|
| D3 U1|G0.25|E1|X1|S1ATR | 175 | 103 | 31 | 0.52 | -1.54 | 1.25 | 14.78 | -13.13 | 13.45 | 0.35 |
| S4 k1.0|downs|X16:10|S1ATR20 | 76 | 48 | 23 | 0.32 | 0.29 | 0.91 | 19.84 | 4.01 | 15.34 | 0.29 |
| G3 NUS|Z1.0|X16:05|Snone | 167 | 103 | 45 | 0.22 | -1.18 | 0.05 | 5.76 | -11.39 | 0.58 | 0.18 |

## Mirrors and the night leg (report only, never picked)

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | bp_p1 | bp_p2 | bp_p3 | robust |
|---|---|---|---|---|---|---|---|---|---|---|
| D3m short-continue G0.25|X1|Snone | 478 | 210 | 105 | -0.60 | 0.57 | -1.60 | -8.03 | 3.51 | -9.16 |  |
| D3m short-continue G0.25|X1|S1ATR | 478 | 210 | 105 | -0.50 | 0.56 | -1.62 | -5.06 | 3.43 | -9.22 |  |
| D3m short-continue G0.25|X2|Snone | 478 | 210 | 105 | -0.78 | 0.20 | -1.31 | -9.63 | 1.09 | -7.45 |  |
| D3m short-continue G0.25|X2|S1ATR | 478 | 210 | 105 | -0.76 | 0.19 | -1.33 | -6.66 | 1.01 | -7.51 |  |
| D3m short-continue G0.25|X3|Snone | 478 | 210 | 105 | -0.95 | -0.11 | -1.67 | -10.89 | -0.51 | -8.30 |  |
| D3m short-continue G0.25|X3|S1ATR | 478 | 210 | 105 | -1.04 | -0.13 | -1.70 | -8.00 | -0.59 | -8.36 |  |
| D3m short-continue G0.5|X1|Snone | 269 | 135 | 63 | -0.43 | 0.61 | -0.97 | -9.00 | 5.06 | -8.42 |  |
| D3m short-continue G0.5|X1|S1ATR | 269 | 135 | 63 | -0.29 | 0.60 | -0.99 | -4.21 | 4.93 | -8.53 |  |
| D3m short-continue G0.5|X2|Snone | 269 | 135 | 63 | -0.55 | 0.54 | -0.89 | -11.06 | 3.95 | -7.62 |  |
| D3m short-continue G0.5|X2|S1ATR | 269 | 135 | 63 | -0.47 | 0.53 | -0.91 | -6.27 | 3.82 | -7.72 |  |
| D3m short-continue G0.5|X3|Snone | 269 | 135 | 63 | -0.59 | 0.21 | -1.30 | -11.27 | 1.31 | -9.83 |  |
| D3m short-continue G0.5|X3|S1ATR | 269 | 135 | 63 | -0.56 | 0.19 | -1.33 | -6.49 | 1.19 | -9.93 |  |
| D3u fade-gap-up U0|G0.25|X1 | 571 | 260 | 127 | -0.05 | -1.25 | 0.32 | -0.39 | -5.34 | 1.44 |  |
| D3u fade-gap-up U0|G0.25|X2 | 571 | 260 | 127 | -0.44 | -0.93 | 0.40 | -2.84 | -3.86 | 1.74 |  |
| D3u fade-gap-up U0|G0.25|X3 | 571 | 260 | 127 | -0.65 | -0.45 | 0.23 | -3.65 | -1.72 | 0.91 |  |
| D3u fade-gap-up U0|G0.5|X1 | 307 | 147 | 79 | 0.09 | -1.03 | 0.11 | 0.83 | -5.60 | 0.68 |  |
| D3u fade-gap-up U0|G0.5|X2 | 307 | 147 | 79 | -0.14 | -0.87 | 0.15 | -1.15 | -4.80 | 0.91 |  |
| D3u fade-gap-up U0|G0.5|X3 | 307 | 147 | 79 | -0.37 | -0.32 | 0.20 | -3.00 | -1.71 | 1.11 |  |
| D3u fade-gap-up U1up|G0.25|X1 | 285 | 160 | 73 | 0.21 | -0.77 | 0.19 | 2.73 | -3.93 | 1.15 |  |
| D3u fade-gap-up U1up|G0.25|X2 | 285 | 160 | 73 | -0.22 | -0.59 | 0.32 | -2.00 | -2.92 | 1.85 |  |
| D3u fade-gap-up U1up|G0.25|X3 | 285 | 160 | 73 | -0.27 | -0.13 | 0.52 | -2.20 | -0.62 | 2.81 |  |
| D3u fade-gap-up U1up|G0.5|X1 | 171 | 103 | 50 | 0.11 | -0.77 | 0.28 | 1.50 | -4.78 | 2.13 |  |
| D3u fade-gap-up U1up|G0.5|X2 | 171 | 103 | 50 | -0.07 | -0.60 | 0.34 | -0.84 | -3.85 | 2.52 |  |
| D3u fade-gap-up U1up|G0.5|X3 | 171 | 103 | 50 | -0.13 | -0.13 | 0.72 | -1.51 | -0.81 | 5.05 |  |
| G3m short-up-night N|Z1.0|X12:00 | 39 | 30 | 14 | 0.02 | -0.11 | 1.36 | 0.42 | -1.18 | 20.40 |  |
| G3m short-up-night N|Z1.0|X14:00 | 39 | 30 | 14 | 0.12 | -0.17 | 1.46 | 2.72 | -1.72 | 22.55 |  |
| G3m short-up-night N|Z1.0|X16:05 | 39 | 30 | 14 | 0.18 | -0.53 | 1.37 | 4.73 | -6.79 | 23.77 |  |
| G3m short-up-night N|Z1.5|X12:00 | 6 | 6 | 2 | 0.06 | 0.35 | 0.89 | 2.67 | 5.94 | 76.23 |  |
| G3m short-up-night N|Z1.5|X14:00 | 6 | 6 | 2 | 0.19 | 0.70 | 0.96 | 9.54 | 14.35 | 87.53 |  |
| G3m short-up-night N|Z1.5|X16:05 | 6 | 6 | 2 | 0.08 | 0.98 | 0.92 | 5.64 | 16.38 | 93.85 |  |
| G3m short-up-night N|Z2.0|X12:00 | 0 | 1 | 1 | 0.00 | -0.60 | 0.84 |  | -11.57 | 142.42 |  |
| G3m short-up-night N|Z2.0|X14:00 | 0 | 1 | 1 | 0.00 | 0.60 | 0.84 |  | 0.72 | 150.11 |  |
| G3m short-up-night N|Z2.0|X16:05 | 0 | 1 | 1 | 0.00 | -0.60 | 0.84 |  | -11.53 | 168.81 |  |
| G3m short-up-night NUS|Z1.0|X12:00 | 166 | 119 | 49 | 0.03 | -0.69 | -0.29 | 0.29 | -3.13 | -1.85 |  |
| G3m short-up-night NUS|Z1.0|X14:00 | 166 | 119 | 49 | 0.35 | -1.15 | -0.48 | 5.52 | -6.35 | -3.26 |  |
| G3m short-up-night NUS|Z1.0|X16:05 | 166 | 119 | 49 | 0.12 | -1.76 | -0.65 | 2.35 | -10.80 | -5.33 |  |
| G3m short-up-night NUS|Z1.5|X12:00 | 72 | 50 | 24 | -0.06 | -0.74 | 0.25 | -1.12 | -5.70 | 2.78 |  |
| G3m short-up-night NUS|Z1.5|X14:00 | 72 | 50 | 24 | 0.20 | -1.00 | 0.30 | 5.71 | -8.98 | 3.40 |  |
| G3m short-up-night NUS|Z1.5|X16:05 | 72 | 50 | 24 | 0.27 | -1.30 | 0.18 | 9.57 | -13.17 | 2.50 |  |
| G3m short-up-night NUS|Z2.0|X12:00 | 31 | 17 | 9 | -0.55 | 0.58 | 0.38 | -12.89 | 7.72 | 11.06 |  |
| G3m short-up-night NUS|Z2.0|X14:00 | 31 | 17 | 9 | -0.58 | 0.25 | 0.09 | -13.81 | 3.61 | 2.44 |  |
| G3m short-up-night NUS|Z2.0|X16:05 | 31 | 17 | 9 | -0.11 | -0.30 | -0.15 | -3.26 | -4.59 | -4.86 |  |
| night hold 16:30 -> 09:55 every day | 1490 | 688 | 353 | -0.62 | -0.43 | -0.36 | -3.76 | -1.83 | -1.75 |  |

## The p1 pick: D3 U1|G0.25|E1|X1|S1ATR

Robust p1 score 0.35; own p1 Sharpe 0.52 (first screen bar 0.3: PASSES).

Sharpe by period, trades and average net basis points a trade:

| run | sh_p1 | sh_p2 | sh_p3 | sh_all | n_p1 | n_p2 | n_p3 | bp_p1 | bp_p2 | bp_p3 |
|---|---|---|---|---|---|---|---|---|---|---|
| AP strict (main) | 0.52 | -1.54 | 1.25 | 0.26 | 175 | 103 | 31 | 14.78 | -13.13 | 13.45 |
| mini SPI strict | 0.47 | -1.69 | 1.15 | 0.18 | 175 | 103 | 31 | 13.11 | -14.46 | 12.29 |
| 0.005% strict | 0.64 | -1.25 | 1.43 | 0.40 | 175 | 103 | 31 | 18.18 | -10.52 | 15.68 |
| 0.02% strict | 0.59 | -1.42 | 1.31 | 0.33 | 175 | 103 | 31 | 16.68 | -12.02 | 14.18 |
| 2x AP cost | 0.39 | -1.88 | 1.01 | 0.09 | 175 | 103 | 31 | 10.88 | -16.24 | 10.73 |
| bad fills (+2 pts/side on market & stop) | 0.28 | -2.13 | 0.81 | -0.05 | 175 | 103 | 31 | 7.81 | -18.68 | 8.60 |
| gross (no cost) | 0.66 | -1.19 | 1.48 | 0.42 | 175 | 103 | 31 | 18.68 | -10.02 | 16.18 |
| AP, touch fills | 0.52 | -1.54 | 1.25 | 0.26 | 175 | 103 | 31 | 14.78 | -13.13 | 13.45 |
| AP, TradingView way | 0.52 | -1.54 | 1.25 | 0.26 | 175 | 103 | 31 | 14.78 | -13.13 | 13.45 |

Buy-and-hold ASX (day close to day close) Sharpe: p1 0.40, p2 0.33, p3 0.46, all 0.39.

### Per year (AP strict)

| year | trades | sharpe | A$_AP | net_bp |
|---|---|---|---|---|
| 2013 | 16 | 1.26 | 3,707.57 | 18.55 |
| 2014 | 22 | 0.45 | 1,603.96 | 5.81 |
| 2015 | 17 | 1.34 | 2,588.40 | 12.00 |
| 2016 | 14 | 0.22 | 572.80 | 3.16 |
| 2017 | 12 | 1.56 | 2,408.03 | 13.74 |
| 2018 | 27 | -1.74 | -7,713.33 | -19.77 |
| 2019 | 19 | -0.20 | -767.96 | -2.36 |
| 2020 | 32 | 1.53 | 30,648.75 | 76.57 |
| 2021 | 22 | -0.30 | -1,294.04 | -3.61 |
| 2022 | 43 | -2.28 | -15,554.96 | -20.30 |
| 2023 | 40 | -1.04 | -5,355.29 | -7.26 |
| 2024 | 23 | -0.71 | -2,805.08 | -6.55 |
| 2025 | 22 | 1.32 | 6,471.90 | 15.24 |

### Dollars on 1 contract (strict fills)

| measure | SPI AP (A$25/pt, 2.24 pts) | mini SPI (A$5/pt, 3.2 pts) |
|---|---|---|
| trades | 309.00 | 309.00 |
| A$_per_year | 1,116.98 | 109.22 |
| A$_per_trade | 46.96 | 4.59 |
| win_rate | 0.50 | 0.48 |
| worst_month | -4,134.20 | -846.04 |
| worst_drop | 32,421.82 | 7,170.76 |
| losing_streak | 6.00 | 6.00 |
| A$_total | 14,510.74 | 1,418.95 |
| A$_without_best_1pct | -15,245.76 | -4,517.95 |
| buys_n | 309.00 | 309.00 |
| buys_A$ | 14,510.74 | 1,418.95 |
| sells_n | 0.00 | 0.00 |
| sells_A$ | 0.00 | 0.00 |
| hold_min_median | 375.00 | 375.00 |

### Extra checks on the pick

- Ex-dividend months (Feb, Mar, Aug, Sep): 127 trades, 12.3 bp net a trade; other months: 182 trades, 0.5 bp.
- 2025 H1 (staggered open, to 20 Jun): 13 trades, 5,638 A$ AP; 2025 H2 (single open from 23 Jun): 9 trades, 834 A$ AP.
- The NEXT US session (ES RTH return, New York date = the ASX date) on the pick's days: mean 8.2 bp (all days 5.5 bp); correlation with the ASX trade 0.40.

- The US weak-close condition (filter check, CLAUDE.md item 6): U0 (any gap-down) has 793 trades; the condition removes 484. Removed trades: -5.1 bp net a trade (p1 -6.5, later -2.7); kept trades 5.3 bp. U0 Sharpe p1/p2/p3 0.10/-1.59/0.89.

## Luck tests (the pick)

- t-test on net AP return per trade: n 309, t 0.90, p 0.3672, Bonferroni x175 (this idea) p 1.000, x230 (all t3 versions) p 1.000.
- 10,000 trade-order reshuffles (A$ on 1 AP): real worst drop A$32,422; reshuffled median A$18,194, 95% A$27,834, worst A$42,078.
- Deflated Sharpe (counting 287,629 TRIALS.csv rows, sd of this idea's version Sharpes 0.25): 0.000 (luck bar Sharpe 1.15).
- Market-structure null: random-day placebo, 1000 draws, family-wise over 174 versions (night leg left out: it trades every day): pick's all-period AP Sharpe (bucketed targets) 0.26, single p 0.023, family-wise p 0.999.

- Random walk (same simulator, driftless minutes, 1050 versions x seeds): mean all-period AP-free gross Sharpe -0.05, share of versions with gross Sharpe > 0.5: 12.2% (see random_walk.csv).

## Verdict

**FAILED**: Sharpe 0.26 < 0.5; loses in p2 at real AP cost; loses in p2 at 0.02%; luck test p > 0.05
