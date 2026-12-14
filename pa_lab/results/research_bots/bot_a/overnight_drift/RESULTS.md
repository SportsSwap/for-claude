# Idea 2, overnight drift at the European open: DEAD at the first screen (2026-12-14)

Code: scripts/research_bots/bot_a/overnight_drift.py (tests: tests/test_bot_a_overnight.py, incl. random walk).
Numbers: screen.csv. Long only, Nasdaq-100 CFD; entry 02:00 NY (addendum: open of the 02:00 bar).

| Version | p1 Sharpe real MNQ | p2 | p3 | p1 at zero cost | trades p1 |
|---|---|---|---|---|---|
| 02:00-03:00 every day (the paper) | -0.49 | -1.03 | 0.54 | 1.28 | 2106 |
| 02:00-03:00 after a down day | -0.20 | -0.12 | -0.21 | 0.90 | 893 |
| 02:00-03:00 after a down last hour | 0.13 | -0.31 | 0.28 | 1.22 | 994 |
| 02:00-04:00 every day | -0.31 | -0.50 | 1.39 | 0.73 | 2107 |
| 02:00-04:00 after a down day | -0.09 | -0.02 | 1.27 | 0.56 | 893 |
| 02:00-04:00 after a down last hour | -0.42 (robust pick) | -0.14 | 0.91 | 0.22 | 993 |

The drift was real in 2013-2021 BEFORE costs (Sharpe 1.28 at zero cost, the paper's window), but it is about
1.5 basis points a night and a round trip on MNQ (1.12 points, ~4 bp of price in 2013) costs more than it earns.
Best p1 version at real cost: 0.13 < 0.3 -> dead. 1 of 6 versions positive in p1 at real cost. p2 (2021-24) was
negative even before costs, matching the authors' own 2026 note that the drift disappeared after 2020.
