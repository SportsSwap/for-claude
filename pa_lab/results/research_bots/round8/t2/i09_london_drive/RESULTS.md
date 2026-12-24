# Idea 9 - Gold London-morning drive, noise-area style (C-D6) - RESULTS (r8t2, 2026-12-24)

## In plain words
- **What it is:** the noise-area "follow a big move" rule (the lab's live Nasdaq day trade), anchored at the London open
  on gold, checks every 30 minutes, flat by 13:00 London or 11:00 New York.
- **Result: DEAD.** Pick robust p1 score -0.02 (Sharpe 0.43 / -0.62 / -0.01); only 4 of 32 versions positive in p1,
  none in all three periods. Gold's London-morning moves do not keep going the way the Nasdaq's opening moves do: the
  average gross trade was 0.56 points in p1 and -0.13 in p2 against a 0.324 cost. No script.

**Fate: DEAD at the first screen**

Versions run: 32 (32 pickable; the rest are mirrors / reported-only rows). Positive at real cost: p1 4, p2 1, p3 6, all three 0 of 32.
Real cost = MGC 0.324 points a round trip ($3.24). Sharpe = daily, all gold days. p1 Dec 2012-Sep 2021 (pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. The daily GC=F gate was skipped (the rule needs clock times inside the gold day; see COMMON_DECLARATION.md).

### Pick (robust p1 score -0.02): `N|m1.0|N14|E2|T11:00NY|both`

| cost / fill model | p1 | p2 | p3 | all |
|---|---|---|---|---|
| real MGC cost (strict fills, MAIN) | 0.43 | -0.62 | -0.01 | 0.16 |
| no cost | 1.01 | -0.18 | 0.21 | 0.66 |
| 0.005% a round trip | 0.89 | -0.31 | 0.1 | 0.54 |
| 0.02% a round trip | 0.53 | -0.7 | -0.22 | 0.18 |
| 2x real cost | -0.14 | -1.06 | -0.24 | -0.34 |
| bad fills (+2 ticks a side) | -0.27 | -1.16 | -0.29 | -0.46 |
| GC cost view | 0.6 | -0.49 | 0.05 | 0.3 |
| TradingView way (touch fills, O-H-L-C order), real cost | 0.43 | -0.62 | -0.01 | 0.16 |

- Trades p1/p2/p3: 2003 / 678 / 331; $ per period on 1 MGC: 4,712 / -3,067 / 1,024 (TradingView way 4,712 / -3,067 / 1,024).
- 1 MGC, real cost: $204 a year, $0.89 a trade (gross 0.41 pts vs 0.324 cost), win rate 47%, worst month $-1,563, worst drop $9,943, longest losing streak 9 trades, without the best 1% (31 trades) $-15,963 in total.
- Buys 1505 trades $-2,732; sells 1507 trades $5,400. Median hold 420 minutes.
- 2x cost $-542 a year; bad fills $-717 a year; GC ($100/pt) $4,206 a year (worst drop $87,341). Exits: {'time': 3012, 'stop': 0, 'target': 0, 'gap': 0}.

Per year (strict fills, real cost, 1 MGC):

| year | trades | usd_mgc | avg_usd | win% | sharpe |
|---|---|---|---|---|---|
| 2012 | 7 | -11.00 | -1.60 | 57.00 | -0.25 |
| 2013 | 220 | 3,050 | 13.90 | 50.00 | 1.52 |
| 2014 | 236 | -679 | -2.90 | 41.00 | -0.60 |
| 2015 | 209 | 1,307 | 6.30 | 55.00 | 1.18 |
| 2016 | 245 | 654 | 2.70 | 48.00 | 0.54 |
| 2017 | 221 | -467 | -2.10 | 47.00 | -0.69 |
| 2018 | 225 | 876 | 3.90 | 51.00 | 0.99 |
| 2019 | 222 | 300 | 1.40 | 49.00 | 0.29 |
| 2020 | 241 | 49.00 | 0.20 | 46.00 | 0.08 |
| 2021 | 243 | -1,231 | -5.10 | 42.00 | -0.67 |
| 2022 | 233 | 621 | 2.70 | 50.00 | 0.37 |
| 2023 | 239 | -2,650 | -11.10 | 41.00 | -1.52 |
| 2024 | 240 | 171 | 0.70 | 48.00 | -0.00 |
| 2025 | 231 | 678 | 2.90 | 42.00 | -0.13 |

## Extra checks

- Average gross trade (points) by period vs the 0.324 cost: p1 0.56 (2003 trades), p2 -0.13 (678 trades), p3 0.63 (331 trades)
- Trades with the 10:30 London AM auction inside: 2458 avg $4.83; not: 554 avg $-16.61.
- Trades per trading day when it trades: 1.09 (2755 days with a trade).


## Top 12 versions by robust p1 score

| name | n_p1 | robust | sh_p1 | sh_p2 | sh_p3 | avg_usd | avg_gross_pts |
|---|---|---|---|---|---|---|---|
| N|m1.0|N14|E2|T11:00NY|both | 2003 | -0.02 | 0.43 | -0.62 | -0.01 | 0.89 | 0.41 |
| N|m1.0|N20|E2|T11:00NY|both | 1966 | -0.02 | 0.34 | -0.27 | -0.27 | 0.72 | 0.40 |
| N|m1.5|N14|E2|T11:00NY|both | 1351 | -0.09 | 0.20 | -0.02 | -0.61 | 0.23 | 0.35 |
| N|m1.5|N20|E2|T11:00NY|both | 1344 | -0.10 | 0.11 | -0.22 | -0.73 | -0.87 | 0.24 |
| N|m1.0|N20|E2|T11:00NY|long | 965 | -0.18 | -0.07 | -0.27 | -0.18 | -1.75 | 0.15 |
| N|m1.0|N14|E2|T11:00NY|long | 975 | -0.19 | -0.01 | -0.76 | 0.12 | -1.81 | 0.14 |
| N|m1.5|N14|E2|T11:00NY|long | 643 | -0.23 | -0.16 | 0.01 | -0.93 | -3.63 | -0.04 |
| N|m1.5|N20|E2|T11:00NY|long | 641 | -0.24 | -0.15 | -0.17 | -0.86 | -3.68 | -0.04 |
| N|m1.0|N20|E2|T13:00L|both | 1966 | -0.44 | -0.41 | -0.91 | -0.03 | -1.48 | 0.18 |
| N|m1.0|N14|E2|T13:00L|both | 2003 | -0.49 | -0.50 | -1.11 | 0.14 | -1.73 | 0.15 |
| N|m1.0|N20|E1|T11:00NY|both | 2566 | -0.49 | -0.54 | -1.31 | -0.16 | -1.80 | 0.14 |
| N|m1.5|N14|E1|T11:00NY|both | 1723 | -0.50 | -0.51 | -0.55 | -0.43 | -1.77 | 0.15 |


All versions: all_versions.csv. Trials logged to TRIALS.csv: 32 rows (bot r8t2).
