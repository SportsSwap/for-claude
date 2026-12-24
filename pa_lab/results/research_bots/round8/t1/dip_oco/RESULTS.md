# dip_oco - Dip-day OCO long (limit below OR buy stop above): RESULTS (R8-T1, 2026-12-23)

**Status: NEAR-MISS - failed beats holding the index.** Pick (p1 robust score 0.74, pooled NQ + ES): `k=0.5|s=0.25|E=E0|P=P0|G=G0`.
Versions: 48 (+16 report-only single-leg rows); pooled real-cost Sharpe positive in p1 48, p2 48, p3 48 of 48.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt) a round trip. Sharpe from daily % pnl on all sessions of the period.

## The rule in plain words
After a 16:00 New York close in the bottom quarter of the day's range (IBS < 0.25), place two buy orders for the next session, one cancels the other: a buy limit 0.5 x ATR14 below the close, and a buy stop 0.25 x ATR14 above it. Whichever fills first is the trade; the other is cancelled. Limit leg: sell at a resting target at the prior close, else at the 16:00 close. Stop leg: sell at the 16:00 close. No stop. No VIX gate.

## Pooled NQ + ES (the judged unit)

| period | trades | Sharpe real | 0.02% | 2x cost | bad fills |
|---|---|---|---|---|---|
| p1 | 824 | 0.73 | 0.78 | 0.50 | 0.53 |
| p2 | 354 | 0.58 | 0.52 | 0.48 | 0.49 |
| p3 | 129 | 1.19 | 1.14 | 1.15 | 1.15 |
| all | 1307 | 0.75 | 0.75 | 0.59 | 0.61 |

## Nasdaq (MNQ)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 413 | 1.12 | 0.97 | 1.02 | 1.23 | 1.12 | 0.97 | 1.14 | 4,200.94 | 10.17 | 0.58 |
| p2 | 188 | 0.67 | 0.61 | 0.63 | 0.69 | 0.58 | 0.61 | 0.67 | 2,246.44 | 11.95 | 0.60 |
| p3 | 63 | 1.18 | 1.16 | 1.17 | 1.18 | 1.13 | 1.16 | 1.18 | 3,393.69 | 53.87 | 0.62 |
| all | 664 | 0.98 | 0.88 | 0.92 | 1.05 | 0.96 | 0.88 | 0.99 | 9,841.07 | 14.82 | 0.59 |

## S&P 500 (MES), unchanged

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 411 | 0.11 | -0.16 | -0.17 | 0.35 | 0.21 | 0.13 | 91.75 | 0.22 | 0.53 |
| p2 | 166 | 0.38 | 0.23 | 0.23 | 0.48 | 0.36 | 0.38 | 275.50 | 1.66 | 0.54 |
| p3 | 66 | 1.15 | 1.09 | 1.09 | 1.19 | 1.11 | 1.19 | 769.00 | 11.65 | 0.59 |
| all | 643 | 0.34 | 0.13 | 0.13 | 0.51 | 0.39 | 0.36 | 1,136.25 | 1.77 | 0.53 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 664 | 1,505 | 30 | -2,418 | 3,895 | 6 | 11,173 | 19,682 | 59% |
| 1 MNQ (2x cost) | 664 | 1,391 | 27 | -2,433 | 3,947 | 6 | 9,702 | 18,195 | 59% |
| 1 MNQ (bad fills) | 664 | 1,427 | 28 | -2,429 | 3,931 | 6 | 10,170 | 18,673 | 59% |
| 1 NNQ (2.25 pts) | 664 | 139 | 3 | -243 | 395 | 6 | 969 | 1,818 | 59% |
| 1 MES (real cost) | 643 | 434 | 9 | -1,048 | 1,512 | 7 | 522 | 5,681 | 53% |
| 1 MES (bad fills) | 643 | 244 | 5 | -1,070 | 1,885 | 11 | -1,950 | 3,189 | 52% |

## Which leg made the money

Nasdaq:

| leg | trades | avg pts | net pts | $ 1 contract | win |
|---|---|---|---|---|---|
| limit | 227 | 15.52 | 3,522.01 | 7,044.02 | 0.63 |
| stop | 437 | 14.46 | 6,319.06 | 12,638.12 | 0.57 |

S&P:

| leg | trades | avg pts | net pts | $ 1 contract | win |
|---|---|---|---|---|---|
| limit | 212 | 1.02 | 216.00 | 1,080.00 | 0.55 |
| stop | 431 | 2.14 | 920.25 | 4,601.25 | 0.53 |

Hold: average 5.4 hours, median 6.5, longest 6.5 (MNQ). All trades are buys (long-only idea).

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 4 | 50.02 | 100.04 | 3.76 |
| 2013 | 29 | -63.73 | -127.46 | -0.78 |
| 2014 | 46 | 456.73 | 913.46 | 2.36 |
| 2015 | 60 | -190.45 | -380.90 | -0.56 |
| 2016 | 52 | 332.01 | 664.02 | 1.43 |
| 2017 | 29 | 355.77 | 711.54 | 2.14 |
| 2018 | 61 | 937.18 | 1,874.36 | 1.54 |
| 2019 | 36 | -16.57 | -33.14 | 0.11 |
| 2020 | 57 | 2,142.91 | 4,285.82 | 2.49 |
| 2021 | 55 | 358.40 | 716.80 | 0.41 |
| 2022 | 81 | 676.03 | 1,352.06 | 0.47 |
| 2023 | 60 | 1,407.80 | 2,815.60 | 1.61 |
| 2024 | 53 | 519.14 | 1,038.28 | 0.54 |
| 2025 | 41 | 2,875.83 | 5,751.66 | 1.25 |

## Per year (MES, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2013 | 32 | -67.75 | -338.75 | -1.59 |
| 2014 | 46 | 61.25 | 306.25 | 0.75 |
| 2015 | 57 | -29.50 | -147.50 | -0.22 |
| 2016 | 50 | 59.25 | 296.25 | 0.67 |
| 2017 | 33 | 14.25 | 71.25 | 0.44 |
| 2018 | 63 | -5.25 | -26.25 | 0.04 |
| 2019 | 36 | -107.50 | -537.50 | -1.09 |
| 2020 | 56 | 230.25 | 1,151.25 | 0.96 |
| 2021 | 50 | -46.25 | -231.25 | -0.24 |
| 2022 | 65 | 299.50 | 1,497.50 | 0.82 |
| 2023 | 60 | -13.75 | -68.75 | -0.04 |
| 2024 | 52 | -68.25 | -341.25 | -0.28 |
| 2025 | 43 | 810.00 | 4,050.00 | 1.48 |

## Extra checks from the declaration (and CLAUDE.md item 6)
- Nasdaq: 690 signals; the limit alone would fill 283; the OCO filled 664. Signal days the limit would NOT fill: 407, next-session RTH return (09:30 open -> 16:00) +0.518% on average vs close-to-close +0.995% (the rest is the overnight gap). Stop-leg fills at a gapped open: 220 (avg 14.39 net pts). Ambiguous bars (both legs in one minute): 0.
- Nasdaq, what the IBS < 0.25 signal removes: the same OCO after the other closes (IBS >= 0.25) made 2260 trades averaging -5.49 net pts (per period avg p1 -1.72, p2 -7.89, p3 -23.25; Sharpe p1 -0.47, p2 -0.52, p3 -1.52). Buying every 09:30 open and selling at 16:00: avg +0.038%, Sharpe 0.58.
- S&P: 677 signals; the limit alone would fill 276; the OCO filled 643. Signal days the limit would NOT fill: 401, next-session RTH return (09:30 open -> 16:00) +0.341% on average vs close-to-close +0.717% (the rest is the overnight gap). Stop-leg fills at a gapped open: 227 (avg 2.68 net pts). Ambiguous bars (both legs in one minute): 0.
- S&P, what the IBS < 0.25 signal removes: the same OCO after the other closes (IBS >= 0.25) made 2179 trades averaging -1.26 net pts (per period avg p1 -0.67, p2 -1.43, p3 -4.34; Sharpe p1 -0.58, p2 -0.47, p3 -1.25). Buying every 09:30 open and selling at 16:00: avg +0.022%, Sharpe 0.43.

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Baselines added on 2026-12-23 (report only, logged in TRIALS.csv)
- Holding NQ + ES equal-weight (close to close): Sharpe p1 1.03, p2 0.56, p3 0.97, all 0.91 (the OCO pooled: 0.73 /
  0.58 / 1.19, all 0.75). The OCO is in the market only ~5 hours on ~1 day in 5, so its dollars per unit of risk are
  different from holding, but by the lab's bar it does not beat holding.
- The simplest version of the same idea - buy the 09:30 open after a weak close (IBS < 0.25), sell at 16:00 - made
  15.05 net pts a trade on the Nasdaq (690 trades, Sharpe 1.03 / 0.42 / 1.22) and 1.53 on the S&P (0.01 / 0.19 /
  1.20). The OCO made 14.82 / 1.77 pts with Sharpe NQ 1.12 / 0.67 / 1.18, S&P 0.11 / 0.38 / 1.15. Plain words: most of
  this edge is "the day session after a weak close tends to go up"; the two resting orders get you in near the open
  without watching, and do a little better in 2021-24, but they are not a big extra edge.

## Luck tests
- (a) t-test on R per trade (pooled NQ + ES, 1307 trades): t 2.56, p 0.0107; Bonferroni x 287,250 TRIALS.csv rows: p 1.000; x 64 family versions: p 0.685.
- (b) trade-order Monte Carlo (10,000, MNQ R): worst drop real 6.6 R, median 7.8, 95th percentile 12.2, worst 22.0 (final 49.2 R).
- (c) day-shift placebo (614 shifts, family = 64 stage-2 versions): real pooled Sharpe 0.75 vs placebo median -0.07 (95th 0.34); single p 0.002; family-wise p 0.018 (family max median 0.29).
- (d) deflated Sharpe (287,250 trials): 0.605 (needs >= 0.95; trial-adjusted bar 0.68 vs Sharpe 0.75).
- (e) random walk: the OCO engine and all 48 versions show no edge on synthetic random-walk minutes (tests/test_r8_t1_engine.py, tests/test_r8_t1_ideas.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- PASS: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- PASS: profitable p2 and p3
- PASS: 30 trades per period
- PASS: profitable at 0.02%
- PASS: works on the S&P
- fail: beats holding the index
- PASS: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

## How the user places it from Sydney
Fully resting: after the 16:00 New York close (08:00 Sydney in summer, 06:00 in winter) check IBS; if < 0.25 place the OCO pair (buy limit + buy stop, one cancels other) with the limit's attached target at the prior close, all good for the next day session. Exit at 16:00 New York: by hand at 08:00 Sydney (Oct-Mar) or a timed / market-on-close order (Apr-Sep, 06:00 Sydney). Broker note: many brokers support OCO entry pairs for futures; otherwise a TradingView alert to a broker bridge.

## Addendum 2026-12-24: the pick unchanged on gold and the ASX (report only)

PROGRESS item 6 (optional). Same rule and settings (k 0.5, s 0.25, E0, P0, G0), the day = that market's own hours; orders live from the open to 5 minutes before the close; exit at the close. Gold tick 0.10, cost 0.324 pts (MGC $10/pt); ASX tick 1, cost 2.24 pts (SPI AP A$25/pt; thin ASX days skipped). Not picked on, not part of the near-miss verdict; logged in TRIALS.csv.

| market | trades | p1 Sharpe | p2 Sharpe | p3 Sharpe | all Sharpe | TV-way all | 0.02% all | bad fills all | avg net pts | per year | avg a trade | worst drop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gold COMEX day 08:20-13:30 NY (MGC) | 732 | -0.39 | -0.18 | -0.92 | -0.40 | -0.40 | -0.38 | -0.63 | -0.66 | -367.47 | -6.57 | 5,015.04 |
| ASX SPI day 09:50-16:30 (AP, A$) | 648 | -0.14 | -0.89 | 0.95 | -0.20 | -0.18 | -0.04 | -0.70 | -1.27 | -1,574.59 | -31.73 | 43,896.80 |
