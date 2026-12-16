# R4-C results - ideas 8-13 (4h / 8h indicator systems) - 2026-12-16

Rules, versions and pass bar: DECLARATION.md (written before any data; addendum 1 = the user's end-2025 cap).
Data ends 31 Dec 2025 everywhere. 2026 data was never used for any result. The only 2026 contact: the Nasdaq
1h-bar cache had been built up to 6 Nov 2026 before the new instruction arrived, then cut to 2025 before any
strategy ran, and some unopened 2026 Binance zips were deleted unread.

## How to read this
- Sharpe = return per unit of wobble, a year (above 0.5 is decent, above 1 is good). Costs are already taken off.
- Crypto = 8 Binance coins (BTC ETH BNB SOL XRP ADA DOGE LTC), each trade 1/8 of the account, 0.1% fee + 0.05%
  slippage each way (0.30% a round trip); stress = 0.40%. Train = up to end 2022 (settings picked here only), test = 2023-2025.
  The % figures add trades up at a fixed size (no compounding), so a "34% worst drop" means 34% of the starting account.
- Nasdaq = the same rules unchanged on Dukascopy Nasdaq-100 4h / 8h bars, 1 MNQ, real cost 1.12 points a round
  trip; p1 = Dec 2012-Sep 2021 (settings picked here), p2 = Oct 2021-Jul 2024, p3 = Aug 2024-Dec 2025.
- "video" = the rules exactly as sent. "pick" = the best of the small declared grid (bar size 4h/8h, stop size,
  target none/2R/3R, video exit on/off; long-only too for 11 and 12), chosen on train only by the neighbour-averaged score.
- "Beats both" = higher Sharpe than buy-and-hold AND MACD(12,144,9) (same bar size and direction) over the test
  years (crypto 2023-25; Nasdaq p2+p3).

## Crypto (as sent)
| Idea | Version | Sharpe train | Sharpe test | p1 / p2 / p3 | Test Sharpe at 0.40% cost | Trades | Worst drop % | Versions positive train / test | Beats both? |
|---|---|---|---|---|---|---|---|---|---|
| 8 Vortex+MACD | video: long, 4h, stop=1.5ATR, target=none, exit=video | 1.52 | 1.31 | 1.85 / 0.27 / 1.88 | 1.16 | 2133 | 33 | 30/30 , 21/30 | YES |
|  | pick: long, 4h, stop=2ATR, target=none, exit=video | 1.56 | 1.46 | 1.90 / 0.43 / 1.92 | 1.32 | 2051 | 35 | 30/30 , 21/30 | YES |
| 9 BB squeeze | video: long, 8h, stop=2ATR, target=none, exit=video | 1.21 | 1.05 | 1.41 / 0.67 / 1.02 | 1.00 | 631 | 45 | 30/30 , 29/30 | no |
|  | pick: long, 4h, stop=3ATR, target=3R, exit=video | 1.62 | 0.91 | 2.06 / -0.12 / 1.56 | 0.80 | 1118 | 26 | 30/30 , 29/30 | no |
| 10 RSI vs its EMA9 | video: long, 4h, stop=1.5ATR, target=none, exit=video | 1.19 | 0.94 | 1.49 / 0.33 / 0.83 | 0.87 | 1598 | 70 | 26/30 , 12/30 | no |
|  | pick: long, 8h, stop=2ATR, target=none, exit=video | 0.96 | 0.89 | 1.15 / 0.38 / 0.72 | 0.86 | 675 | 189 | 26/30 , 12/30 | no |
| 11 Rolling VWAP+MACD | video: ls, 4h, stop=3ATR, target=none, exit=video | 0.76 | 0.69 | 0.80 / 0.69 / 0.62 | 0.58 | 866 | 32 | 60/60 , 47/60 | no |
|  | pick: ls, 4h, stop=3ATR, target=3R, exit=off | 0.82 | 0.06 | 0.57 / 1.02 / -0.26 | 0.01 | 555 | 44 | 60/60 , 47/60 | no |
| 12 EMA 34/55/200 | video: ls, 4h, stop=2ATR, target=none, exit=video | 1.19 | 1.02 | 1.38 / 0.79 / 0.87 | 0.97 | 1125 | 82 | 58/60 , 32/60 | no |
|  | pick: ls, 4h, stop=3ATR, target=none, exit=video | 1.24 | 1.00 | 1.46 / 0.75 / 0.82 | 0.95 | 1125 | 86 | 58/60 , 32/60 | no |
| 13 3 green candles | video: long, 8h, stop=none, target=none, exit=video | 1.47 | 0.75 | 1.83 / 0.19 / 0.74 | 0.62 | 1894 | 50 | 30/30 , 27/30 | no |
|  | pick: long, 8h, stop=none, target=none, exit=video | 1.47 | 0.75 | 1.83 / 0.19 / 0.74 | 0.62 | 1894 | 50 | 30/30 , 27/30 | no |

Baselines (same costs):
- MACD(12,144,9) 4h long: Sharpe train 1.19, test 0.92
- MACD(12,144,9) 4h ls: Sharpe train 0.83, test 0.26
- MACD(12,144,9) 8h long: Sharpe train 1.41, test 1.24
- MACD(12,144,9) 8h ls: Sharpe train 1.30, test 0.76
- buy and hold: Sharpe train 0.99, test 1.08

Buy-and-hold made more money than idea 8 in the test years (+195% vs +122% at fixed size) but with far bigger
swings (worst drop 54% vs 17%), so its Sharpe was lower. The MACD 8h long baseline (1.24) was also below idea 8's pick.

### Idea 8 (Vortex + MACD, 4h, long) - the only one that beat both baselines
- Pick (stop 2 ATR, else as the video): train Sharpe 1.56, test 1.46; at the 0.40% stress cost still 1.32 (test +111%).
  The video's own 1.5 ATR stop: 1.52 / 1.31. All 30 versions made money in train, 21 of 30 in test.
- Per year (% of account, fixed size): 2017 +34, 2018 +5, 2019 +15, 2020 +70, 2021 +244, 2022 -11, 2023 +27,
  2024 +84, 2025 +12. 2021 alone is half of the total; without the best 1% of trades the total drops from +479% to +177%
  (still positive). Worst month -8.7% (Aug 2020); worst drop 35% (all) / 17% (test); longest losing run 21 trades;
  34% winners, average +0.38R. Long only (no sells). All 8 coins positive in train, 7 of 8 in test (LTC -3%).
- Weak spot: lab p2 (Oct 2021-Jul 2024, the crypto bear market and recovery) Sharpe only 0.43 (video 0.27).
- Volume filter check: it removed 1,503 trades that averaged +0.17R (29% winners) vs +0.38R for the trades kept,
  so it does remove the weaker trades. Without it the test Sharpe falls to 0.94.
- Luck tests: (a) t-test on R per trade p = 2e-9 (6e-8 after Bonferroni for its 30 versions, 9e-7 for all 480); test years
  alone p = 0.006 after Bonferroni. (b) Trade-order reshuffle (10,000): worst drop median 23R, 95% range up to 34R;
  the real order's 31R is near the bad end. (c) Market shuffle (1,000 shuffled 2023-25 markets, hour-of-day moves
  kept): this one version beat the shuffles with p = 0.015 (video 0.018), but NOT family-wise. Over the 12 judged
  versions (6 videos + 6 picks), the best shuffled result reached its Sharpe 38% of the time (video 46%). Simple
  long-only trend rules on shuffled crypto that still drifts up often score 1.3-2.2. (d) Random walk: no edge (60
  independent paths x 240 versions: mean -0.03R, t -1.1; video versions +0.008R, t 0.35).
- Verdict: PASSED everything except the family-wise luck test. Kept, per the user's 2026-12-16 rule; candidate.pine
  is titled "PASSED all but luck test - UNTESTED in TradingView". 2026 is untouched for the user's own check.

### The other five on crypto
- 9 BB squeeze (8h): steady (video 1.21 / 1.05; 29 of 30 versions positive in test), but just under buy-and-hold
  (1.08) and the 8h MACD (1.24) in the test years.
- 10 RSI vs EMA9 (4h): video 1.19 / 0.94, below buy-and-hold; very deep drops (70%, pick 189% at fixed size);
  only 12 of 30 versions positive in test.
- 11 Rolling VWAP + MACD (4h long/short): video 0.76 / 0.69, the most even across periods, but the lowest; the train
  pick fell to 0.06 in test. Shorts on spot are not really possible (booked as if they were).
- 12 EMA 34/55/200 (4h long/short): video 1.19 / 1.02, just under buy-and-hold in test; worst drop 82%.
- 13 3 green candles (8h): video 1.47 / 0.75; the grid's pick was the video itself; fell off after 2022.

## Nasdaq-100 (MNQ), same rules unchanged
| Idea | Version | Sharpe p1 / p2 / p3 | Sharpe p2+p3 | Sharpe 2023-25 | 0.02% cost (all) | $ a year 1 MNQ (p1 / p2 / p3) | Worst drop $ | Without best 1% $ | Versions positive p1 / p2+p3 | Beats both? |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 Vortex+MACD | video: long, 4h, stop=1.5ATR, target=none, exit=video | 0.79 / 0.29 / 0.60 | 0.39 | 0.46 | 0.64 | 1,237 / 746 / 2,366 | 3,930 | 5,015 | 30/30 , 29/30 | no |
|  | pick: long, 4h, stop=2ATR, target=3R, exit=video | 0.90 / 0.26 / 0.50 | 0.34 | 0.41 | 0.69 | 1,224 / 494 / 1,881 | 4,819 | 5,543 | 30/30 , 29/30 | no |
| 9 BB squeeze | video: long, 8h, stop=2ATR, target=none, exit=video | -0.32 / -1.01 / -0.07 | -0.78 | -0.66 | -0.50 | -126 / -1,141 / -98 | 4,811 | -5,236 | 10/30 , 12/30 | no |
|  | pick: long, 4h, stop=1.5ATR, target=3R, exit=off | 0.03 / -0.18 / 0.00 | -0.15 | -0.60 | -0.06 | -0 / -213 / 0 | 2,260 | -1,896 | 10/30 , 12/30 | no |
| 10 RSI vs its EMA9 | video: long, 4h, stop=1.5ATR, target=none, exit=video | 0.69 / -0.00 / 0.80 | 0.27 | 0.46 | 0.53 | 1,015 / -91 / 3,842 | 5,572 | 4,597 | 30/30 , 19/30 | no |
|  | pick: long, 8h, stop=2ATR, target=3R, exit=off | 0.90 / 0.50 / 0.05 | 0.35 | 0.80 | 0.70 | 1,687 / 1,838 / -222 | 5,821 | 13,729 | 30/30 , 19/30 | no |
| 11 Rolling VWAP+MACD | video: ls, 4h, stop=3ATR, target=none, exit=video | 0.03 / -0.15 / -0.16 | -0.15 | -0.62 | -0.05 | 203 / -802 / -410 | 5,958 | -4,601 | 51/60 , 36/60 | no |
|  | pick: long, 8h, stop=3ATR, target=2R, exit=off | 0.70 / -0.02 / 0.43 | 0.16 | 0.47 | 0.52 | 920 / 35 / 1,713 | 4,436 | 7,676 | 51/60 , 36/60 | no |
| 12 EMA 34/55/200 | video: ls, 4h, stop=2ATR, target=none, exit=video | 0.25 / 0.22 / -0.59 | -0.01 | -0.01 | 0.16 | 510 / 1,310 / -3,248 | 6,457 | -1,550 | 57/60 , 47/60 | no |
|  | pick: long, 8h, stop=3ATR, target=3R, exit=video | 0.84 / 0.63 / -0.34 | 0.37 | 1.02 | 0.68 | 1,325 / 1,626 / -1,407 | 6,201 | 10,459 | 57/60 , 47/60 | no |
| 13 3 green candles | video: long, 8h, stop=none, target=none, exit=video | 0.37 / -0.09 / 0.34 | 0.06 | 0.47 | 0.25 | 579 / -44 / 1,797 | 6,984 | -840 | 30/30 , 29/30 | no |
|  | pick: long, 4h, stop=none, target=3R, exit=off | 1.02 / 0.49 / 0.82 | 0.61 | 1.37 | 0.87 | 2,608 / 3,121 / 7,162 | 11,768 | 40,927 | 30/30 , 29/30 | no |

Baselines (same costs):
- MACD(12,144,9) 4h long: Sharpe p1 0.79, p2 0.21, p3 0.42, p2+p3 0.27, 2023-25 1.16
- MACD(12,144,9) 4h ls: Sharpe p1 -0.03, p2 -0.21, p3 -0.36, p2+p3 -0.26, 2023-25 0.09
- MACD(12,144,9) 8h long: Sharpe p1 0.79, p2 -0.06, p3 0.49, p2+p3 0.10, 2023-25 1.04
- MACD(12,144,9) 8h ls: Sharpe p1 -0.08, p2 -0.59, p3 -0.34, p2+p3 -0.51, 2023-25 -0.15
- buy and hold: Sharpe p1 1.09, p2 0.53, p3 0.94, p2+p3 0.66, 2023-25 1.50

- Nothing beat buy-and-hold on MNQ (p2+p3 Sharpe 0.66), so no Nasdaq luck tests were due. Idea 9 hardly trades
  (24 trades in 13 years) and loses. Idea 13's pick (no stop, 6-ATR target, no exit) is really "buy dips and hold":
  99% winners but a $11,800 worst drop, and still below holding.
- Crypto pick of idea 8 run unchanged on MNQ: Sharpe p1 0.95 / p2 0.22 / p3 0.67 (p2+p3 0.37), positive but below holding.
- Volume: Dukascopy volume is not exchange volume, so the declared MNQ main runs have the volume filter OFF.
  INFO ONLY (not judged): with Dukascopy volume switched ON, the MNQ picks of idea 8 (p2+p3 Sharpe 0.82) and
  idea 11 (0.89) did beat holding (0.66). This is a lead worth checking on TradingView with real CME volume, not a pass.

## Files
Code: scripts/research_bots/round4/crypto4h/ (r4c_data, r4c_ind, r4c_sig, r4c_sim, r4c_run, r4c_report, r4c_luck,
r4c_fetch.sh). Tests: tests/test_r4_c_core.py, tests/test_r4_c_rw.py. Grids: grid_crypto.csv, grid_nq.csv; summaries:
summary_crypto.json, summary_nq.json; luck/ (shuffles, luck_crypto.json, random_walk.json). Pine: candidate.pine.
