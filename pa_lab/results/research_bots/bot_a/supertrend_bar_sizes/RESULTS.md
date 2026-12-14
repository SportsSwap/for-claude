# Idea 3, Supertrend Day Trade on other bar sizes (2026-12-14)

Code: scripts/research_bots/bot_a/supertrend_any.py + supertrend_runs.py bar_sizes / dollars (tests:
tests/test_bot_a_supertrend.py: same positions as the lab's round-5 code, trade list matches the engine, flat at the
close, no entries after 4h15m, random walk no edge). Numbers: results.csv, robust_p1_real.json, dollars_1mnq.json.

Plumbing check (15m on the Nasdaq cache, 0.005%): Sharpe 1.15 / 1.52 / 1.24 vs the lab's 1.12 / 1.49 / 1.24.

Daily Sharpe at REAL MNQ cost (1.12 points a round trip):

| Bar size | p1 2013-21 | p2 2021-24 | p3 2024-26 | whole | robust p1 (with neighbours) |
|---|---|---|---|---|---|
| 5m (known) | -0.39 | 0.74 | 0.39 | 0.04 | -0.11 |
| 10m | 0.18 | 0.89 | 0.64 | 0.44 | 0.24 |
| 15m (the lab's survivor) | 0.92 | 1.49 | 1.25 | 1.11 | 0.62 |
| 20m | 0.76 | 1.80 | **0.44** | 0.97 | **0.82 (pick)** |
| 30m | 0.77 | 1.57 | 0.38 | 0.91 | 0.77 |

- Robustness reading (declared): 10m is below 0.3 in p1, so the 15m result is NOT robust to smaller bars; it is
  robust to larger ones (20m, 30m positive in every period). Shorter bars = more trades and more noise.
- The declared pick is 20m: passes the first screen (p1 0.76) but FAILS the pass bar: p3 Sharpe 0.44 < 0.5 at real
  MNQ cost (and buys lost $909 in p3). Not taken further (no slot-shuffle or confirmation-market runs spent on it).
- Dollars, 1 MNQ, real cost, Dec 2012 - Nov 2026:
  - 20m: 888 trades, +$17,496 total; worst month -$739; worst drop $2,359; longest losing streak 12; without the best
    1% of trades +$8,366; buys +$6,676 / sells +$10,819.
  - 15m (for comparison, the existing survivor): 1,053 trades, +$22,331 (~$1,600 a year, but 2013-2021 only
    +$5,698 in 9 years); worst month -$1,059; worst drop $2,173; longest losing streak 13; without the best 1% of
    trades +$10,275 (half the profit comes from ~11 trades); buys +$7,432 / sells +$14,899.
    Per year: 2013 -264, 2014 565, 2015 799, 2016 190, 2017 -68, 2018 2781, 2019 427, 2020 30, 2021 1838,
    2022 6509, 2023 315, 2024 1434, 2025 2062, 2026 (to 6 Nov) 5712.
    Trade-order reshuffle (10,000): worst drop median $2,283, 95% $3,562 (real order $2,173).
