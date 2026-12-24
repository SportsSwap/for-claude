# weekly_flush4 - weekly flush on Nasdaq, S&P, ASX (+ gold), sized by breadth, + US->ASX Monday relay: RESULTS (R8-T1, 2026-12-24)

**Status: PASSED all but luck test.** Pick (p1 robust score 1.15): `Z=Z2|gold=out|relay=on`.
12 versions; book real-cost Sharpe positive in p1 12, p2 12, p3 12 of 12.

Data: Dukascopy minutes to 31 Dec 2025 only (2026 never read): NQ/ES Dec 2012-, gold Dec 2012-, ASX Jan 2013- (thin ASX days skipped, see ../markets_info.json). Costs MNQ 1.12 pts ($2), MES 0.75 ($5), MGC 0.324 ($10), SPI AP 2.24 pts (A$25); book dollars convert A$ at 0.70. Book Sharpe = equal-weight mean of the legs' daily % (contracts included) on the union of their dates.

**Look-ahead fix (DECLARATION addendum 2026-12-24):** the first run sized the ASX leg with US / gold weekly closes that happen after its Friday 16:29 Sydney entry. Fixed: a leg counts only weeks already closed at its entry. The pick is the same; the corrected run is the one reported (first run's p1 kept in the table).

## The rule in plain words
Each market on its own: at the last close of a calendar week (Nasdaq and S&P 16:00 New York; ASX SPI 16:29 Sydney), if the week closed in the bottom quarter of its week range (weekly IBS < 0.25), buy 1 contract at that close. Sell at the first later daily close above the 5-day average, or at the 10th close. No stop. Size: 2 contracts when at least 2 of the four markets (Nasdaq, S&P, gold, ASX) had a flush week that was already closed at your entry (for the US legs: Nasdaq, S&P, ASX; for the ASX leg: only the ASX itself). Relay: after a S&P flush week, also buy 1 SPI at 10:10 Sydney on the next ASX day (Monday), same exit (the Monday close itself can be the exit). Gold is NOT traded in the pick (gold out); it still counts in breadth only where its week closed first (never, on Fridays).

## Book (the judged unit)

| period | trades | Sharpe real | TradingView way | 0.005% | 0.02% | 2x cost | bad fills | avg net pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 325 | 1.07 | 1.07 | 1.12 | 1.09 | 1.02 | 1.00 | 41.47 | 0.76 |
| p2 | 130 | 0.78 | 0.78 | 0.82 | 0.78 | 0.73 | 0.71 | 46.25 | 0.65 |
| p3 | 55 | 1.95 | 1.95 | 1.96 | 1.94 | 1.93 | 1.92 | 219.81 | 0.78 |
| all | 510 | 1.13 | 1.13 | 1.17 | 1.14 | 1.08 | 1.06 | 61.92 | 0.74 |

TradingView way = touch fills; this rule has only market orders at closes and no stop, so it equals the strict result (they agree).

## Each leg (real cost, per contract x size)

| leg | contract | p1 trades | p1 Sharpe | p2 trades | p2 Sharpe | p3 trades | p3 Sharpe | all trades | all Sharpe | avg net pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ | MNQ | 85 | 1.00 | 39 | 0.88 | 16 | 1.58 | 140 | 1.05 | 154.29 | 0.71 |
| ES | MES | 82 | 0.84 | 28 | 0.38 | 13 | 1.93 | 123 | 0.89 | 39.72 | 0.80 |
| ASX | SPI AP (A$) | 88 | 0.29 | 33 | 0.10 | 14 | -0.02 | 135 | 0.23 | 9.14 | 0.67 |
| ASX relay | SPI AP (A$) | 70 | 0.89 | 30 | 0.62 | 12 | 1.53 | 112 | 0.90 | 34.49 | 0.77 |

## Dollars per 1 contract (x size on breadth weeks), whole window

| leg | contract | cur | trades | per year | avg a trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ | 1 MNQ (real cost) | $ | 140 | 3,311 | 309 | -3,990 | 5,397 | 4 | 33,585 | 43,200 | 71% |
| NQ | 1 MNQ (2x cost) | $ | 140 | 3,268 | 305 | -3,995 | 5,421 | 4 | 33,034 | 42,640 | 71% |
| NQ | 1 MNQ (bad fills) | $ | 140 | 3,273 | 305 | -3,994 | 5,419 | 4 | 33,093 | 42,700 | 71% |
| NQ | 1 NNQ (NNQ 2.25 pts) | $ | 140 | 327 | 30 | -400 | 542 | 4 | 3,303 | 4,264 | 71% |
| ES | 1 MES (real cost) | $ | 123 | 1,898 | 199 | -2,328 | 3,960 | 4 | 19,039 | 24,426 | 80% |
| ES | 1 MES (2x cost) | $ | 123 | 1,830 | 191 | -2,342 | 4,016 | 4 | 18,180 | 23,552 | 79% |
| ES | 1 MES (bad fills) | $ | 123 | 1,807 | 189 | -2,348 | 4,061 | 4 | 17,894 | 23,261 | 79% |
| ASX | 1 SPI AP (A$) (real cost) | A$ | 135 | 2,376 | 228 | -28,513 | 34,766 | 5 | 15,738 | 30,840 | 67% |
| ASX | 1 SPI AP (A$) (2x cost) | A$ | 135 | 1,793 | 172 | -28,681 | 34,822 | 5 | 8,290 | 23,280 | 67% |
| ASX | 1 SPI AP (A$) (bad fills) | A$ | 135 | 1,336 | 128 | -28,813 | 34,896 | 5 | 2,438 | 17,340 | 67% |
| ASX | 1 mini SPI (A$) (mini SPI 3.2 pts) | A$ | 135 | 425 | 41 | -5,717 | 6,958 | 5 | 2,509 | 5,520 | 67% |
| ASX relay | 1 SPI AP (A$) (real cost) | A$ | 112 | 7,502 | 862 | -4,581 | 15,567 | 3 | 68,023 | 96,561 | 77% |
| ASX relay | 1 SPI AP (A$) (2x cost) | A$ | 112 | 7,015 | 806 | -4,637 | 15,903 | 3 | 61,863 | 90,289 | 74% |
| ASX relay | 1 SPI AP (A$) (bad fills) | A$ | 112 | 6,632 | 762 | -4,681 | 16,167 | 3 | 57,023 | 85,361 | 73% |
| ASX relay | 1 mini SPI (A$) (mini SPI 3.2 pts) | A$ | 112 | 1,459 | 168 | -921 | 3,142 | 3 | 13,077 | 18,775 | 76% |

Book together in US$ (A$ x 0.70), 1 MNQ + 1 MES + the SPI legs (x 2 on breadth weeks):
- with the MINI SPI (A$5/pt, 3.2 pts cost; sizes like MNQ/MES - the main line): about $6,487 a year, $166 a trade (510 trades), worst month $-4,977, worst drop $11,756, longest losing streak 4, without the best 1% $64,700 (total $84,632).
- with the full SPI AP (A$25/pt, a big contract, about A$200k notional): about $12,020 a year, $307 a trade, worst month $-20,463, worst drop $39,778 (total $156,807).

Hold: average 3.0 sessions (5.8 calendar days), median 3 sessions, longest 10 sessions. All trades are buys (long-only idea): buys vs sells = 510 vs 0.

## Per year (real cost)

| year | unit Sharpe | NQ trades | NQ $ | ES trades | ES $ | ASX trades | ASX A$ | ASX relay trades | ASX relay A$ |
|---|---|---|---|---|---|---|---|---|---|
| 2012 | 6.36 | 3 | 253.78 | 0 | 0.00 | 0 | 0.00 | 0 | 0.00 |
| 2013 | 0.90 | 5 | 287.34 | 5 | 346.25 | 7 | -5,342.00 | 5 | 695.00 |
| 2014 | 2.58 | 10 | 863.20 | 10 | 725.00 | 13 | 12,934.37 | 9 | 4,969.65 |
| 2015 | 0.57 | 11 | 834.72 | 16 | 1,293.75 | 4 | -17,896.53 | 8 | 3,018.50 |
| 2016 | 2.10 | 12 | 1,660.22 | 10 | 957.50 | 10 | 6,655.88 | 7 | 9,522.63 |
| 2017 | 2.68 | 5 | 787.08 | 5 | 950.00 | 10 | 8,769.85 | 4 | 1,376.00 |
| 2018 | -0.66 | 12 | -2,049.54 | 10 | -3,247.50 | 13 | 13,152.22 | 12 | 4,400.73 |
| 2019 | 1.78 | 7 | 740.86 | 6 | 1,581.25 | 8 | 4,566.38 | 6 | -1,060.90 |
| 2020 | 1.59 | 13 | 8,948.00 | 12 | 4,652.50 | 14 | -8,106.27 | 11 | 21,558.50 |
| 2021 | 3.04 | 11 | 7,018.44 | 10 | 3,623.75 | 13 | 19,851.75 | 10 | 17,720.25 |
| 2022 | 0.56 | 20 | 2,424.60 | 15 | 2,327.50 | 13 | -8,006.08 | 16 | 7,029.18 |
| 2023 | 0.82 | 10 | 3,247.18 | 7 | -37.50 | 13 | 833.75 | 8 | -906.05 |
| 2024 | 1.31 | 9 | 3,904.16 | 8 | 1,636.25 | 8 | 3,045.25 | 8 | 6,710.25 |
| 2025 | 2.01 | 12 | 14,279.96 | 9 | 9,617.50 | 9 | 381.15 | 8 | 21,527.00 |

## All 12 versions (book, real cost; robust = own p1 averaged with its breadth neighbours)

| version | p1_sh | p2_sh | p3_sh | all_sh | p1_sh_tv | all_sh_0.02% | p1_tr | p2_tr | p3_tr | robust_p1 | first run (look-ahead) p1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Z=Z0|gold=in|relay=off | 0.78 | 0.94 | 1.74 | 0.93 | 0.78 | 0.94 | 357 | 130 | 54 | 0.87 | 0.78 |
| Z=Z0|gold=in|relay=on | 0.94 | 1.01 | 2.07 | 1.08 | 0.94 | 1.10 | 427 | 160 | 66 | 1.01 | 0.94 |
| Z=Z0|gold=out|relay=off | 0.89 | 0.79 | 1.74 | 0.98 | 0.89 | 0.99 | 255 | 100 | 43 | 1.01 | 0.89 |
| Z=Z0|gold=out|relay=on | 1.04 | 0.87 | 2.09 | 1.13 | 1.04 | 1.14 | 325 | 130 | 55 | 1.14 | 1.04 |
| Z=Z3|gold=in|relay=off | 0.97 | 0.86 | 1.22 | 0.97 | 0.97 | 0.98 | 357 | 130 | 54 | 0.87 | 0.80 |
| Z=Z3|gold=in|relay=on | 1.09 | 0.93 | 1.44 | 1.10 | 1.09 | 1.11 | 427 | 160 | 66 | 1.01 | 0.91 |
| Z=Z3|gold=out|relay=off | 1.13 | 0.76 | 1.32 | 1.07 | 1.13 | 1.08 | 255 | 100 | 43 | 1.00 | 0.92 |
| Z=Z3|gold=out|relay=on | 1.24 | 0.83 | 1.57 | 1.20 | 1.24 | 1.21 | 325 | 130 | 55 | 1.12 | 1.02 |
| Z=Z2|gold=in|relay=off | 0.87 | 0.89 | 1.63 | 0.98 | 0.87 | 0.99 | 357 | 130 | 54 | 0.92 | 0.90 |
| Z=Z2|gold=in|relay=on | 0.99 | 0.95 | 1.83 | 1.09 | 0.99 | 1.11 | 427 | 160 | 66 | 1.04 | 0.99 |
| Z=Z2|gold=out|relay=off | 0.96 | 0.71 | 1.73 | 1.02 | 0.96 | 1.02 | 255 | 100 | 43 | 1.05 | 0.98 |
| Z=Z2|gold=out|relay=on | 1.07 | 0.78 | 1.95 | 1.13 | 1.07 | 1.14 | 325 | 130 | 55 | 1.15 | 1.07 |

## Each market's weekly flush unchanged (1 contract, no breadth, no relay) - incl. the gold and ASX runs

| market | contract | trades | p1 Sharpe | p2 Sharpe | p3 Sharpe | all Sharpe | 0.02% all | p3 trades | per year | avg a trade | worst drop | also daily IBS<0.2 | hold index all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ | MNQ | 140 | 0.92 | 1.06 | 1.63 | 1.05 | 1.05 | 16 | 1,768.45 | 164.79 | 2,541.94 | 51% | 0.95 |
| ES | MES | 123 | 0.96 | 0.39 | 1.93 | 0.97 | 0.98 | 13 | 1,029.28 | 107.70 | 1,980.00 | 50% | 0.81 |
| GOLD | MGC | 143 | -0.12 | 0.58 | 0.56 | 0.07 | 0.07 | 11 | 178.52 | 15.88 | 2,610.98 | 46% | 0.54 |
| ASX | SPI AP (A$) | 135 | 0.29 | 0.10 | -0.02 | 0.23 | 0.25 | 14 | 2,375.91 | 228.44 | 34,766.50 | 44% | 0.42 |

'also daily IBS<0.2' = share of the weekly-flush entries that are also daily IBS dip days (overlap). 'hold index' = buy-and-hold Sharpe of that market.

## Relay trades alone (1 SPI at 10:10 Sydney after a S&P flush week)

112 trades: Sharpe p1 0.89, p2 0.62, p3 1.53; avg 34.5 net pts; about A$7,502 a year, A$862 a trade on 1 SPI AP (worst drop A$15,567). 21 of 133 S&P flush weeks gave no relay trade (no kept ASX session or no 10:09 bar after it, or a relay trade was still open).

## Breadth: do multi-market flush weeks pick better trades? (1 contract each)

| leg | breadth at entry | trades | avg net pts | avg $ 1 contract |
|---|---|---|---|---|
| NQ | B >= 3 | 42 | 142.89 | 285.77 |
| NQ | B = 2 | 68 | 59.76 | 119.51 |
| NQ | B <= 1 | 30 | 49.03 | 98.06 |
| ES | B >= 3 | 44 | 30.36 | 151.82 |
| ES | B = 2 | 66 | 13.63 | 68.16 |
| ES | B <= 1 | 13 | 31.83 | 159.13 |
| ASX | B >= 3 | 0 |  |  |
| ASX | B = 2 | 0 |  |  |
| ASX | B <= 1 | 135 | 9.14 | 228.44 |

## Holding the same markets (Nasdaq, S&P, ASX equal-weight, close to close)

Sharpe p1 1.00, p2 0.61, p3 1.05, all 0.91; the book: p1 1.07, p2 0.78, p3 1.95, all 1.13.

## Luck tests
- (a) t-test on R per trade (net points / ATR14 of the signal day, per contract; 510 trades): t 4.45, p 0.0000; Bonferroni x 287,776 TRIALS.csv rows: p 1.000; x 120 SWING-family versions: p 0.001.
- (b) trade-order Monte Carlo (10,000 reshuffles, R): worst drop real 33.6 R, median 17.9, 95th percentile 28.4, worst 46.5 (final 155.4 R).
- (c) day-shift placebo (536 shifts of every signal series, s = 63, 68, ... sessions; family = 120 SWING versions of ideas 3-5): real whole-window Sharpe 1.13 vs placebo median 0.70 (95th 1.21); single p 0.102; family-wise p 0.177 (family max median 0.88).
- (d) deflated Sharpe (287,776 trials): 0.015 (needs >= 0.95; trial-adjusted bar 1.70 vs Sharpe 1.13).
- (e) random walk: the swing builders and the engine show no edge on synthetic random-walk minutes (tests/test_r8_t1_stage2.py::test_swing_rules_show_no_edge_on_random_walk_minutes; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- PASS: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- PASS: profitable p2 and p3
- PASS: 30 trades per period
- PASS: profitable at 0.02%
- PASS: works on the S&P (ES leg positive p1-p3)
- PASS: beats holding the same markets
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

## How the user places it from Sydney
- ASX leg: at 16:25-16:29 Sydney on Friday (the week's last ASX day) check the week's range; buy 1 SPI (AP or mini) with a market order just before the 16:30 close, by hand (Sydney afternoon, any season). Exit checks at 16:29 Sydney each day.
- Nasdaq / S&P legs: the Friday 16:00 New York close is Saturday 08:00 Sydney (Nov-Mar) or 06:00 (Apr-Oct): use a market-on-close order or a TradingView alert to a broker, placed Friday evening Sydney; exits are at 16:00 New York closes (08:00 / 06:00 Sydney) - market-on-close orders or alerts.
- Relay: Monday 10:10 Sydney, by hand (buy 1 SPI if the S&P had a flush week).
- Breadth size: on Friday evening Sydney you already know the ASX week; the US weeks are known at their close, so the US leg's second contract is decided with the ASX week and the other US market at 16:00.
