# Idea 20 - Gold settlement-window momentum (13:00 -> 13:30 New York) - RESULTS (R8-T4, 2026-12-24)

**Fate: NEAR-MISS (weak) - the p1 pick passes the first screen (0.41) but loses in p2 (-0.79) and is flat in p3
(-0.01), and fails the declared luck test (slot shuffle p 0.63 on 2021-2025). About $14 a year on 1 MGC: the edge
before costs is real but the same size as the cost.** Script: candidate.pine (labelled NEAR-MISS).

Rules: DECLARATION.md (+ 2026-12-24 addendum). Tables: full.md; all versions: all_versions.csv; luck: luck_summary.json,
luck_extras.json. TradingView-way fills: no stops, targets or limits, so the numbers are the same.

## The idea in plain words
At 13:00 New York, see how far gold has moved since yesterday's 13:30 settlement. If the move is big (at least 1.5
times its usual size over the last 20 days), trade in the same direction for the last half hour into today's 13:30
settle (hedgers who are short options have to trade with the move).

## Versions (3): Sharpe at real cost p1 / p2 / p3 (trades over 2013-2025)
| version | p1 | p2 | p3 | trades | gross % a trade | cost % a trade |
|---|---|---|---|---|---|---|
| every day (c 0, reported) | -2.05 | -2.05 | -0.78 | 3,251 | 0.005% | 0.021% |
| move >= 1.0 sd | -0.21 | -0.36 | 0.21 | 904 | 0.017% | 0.021% |
| **move >= 1.5 sd (pick)** | **0.41** | -0.79 | -0.01 | 476 | 0.024% | 0.021% |
Positive versions: p1 1 of 3, p2 0, p3 1. Before costs all three make money (gross Sharpe 0.55 / 0.93 / 0.85 over
2013-2025) - bigger moves carry more momentum, as the paper says.

## Pick in dollars (1 MGC, real cost, Dec 2012 - Dec 2025)
+$185 in 13 years (**about $14 a year**), 476 trades (~37 a year), avg +$0.40 a trade, 46% winners, worst month -$133,
worst drop $882, losing streak 13, without the best 1% -$479. Buys -$736, sells +$920. Per year: 2013 +177, 2014 +33,
2015 -54, 2016 +54, 2017 +11, 2018 +98, 2019 -16, 2020 +309, 2021 -163, 2022 -70, 2023 -254, 2024 -29, 2025 +88.
2x cost -$104 a year; bad fills (+2 ticks a side) -$131 a year; 0.02% cost 0.55 / -0.93 / -0.32; GC view (lower cost
per dollar) +$483 a year but still negative in 2021-2025. Holding gold: Sharpe 0.09 / 0.89 / 2.26. Hold 30 minutes.

## Luck tests
- Slot shuffle (200 draws of gold minutes re-shuffled within each New York minute of the day; family-wise over 3):
  declared statistic (2021-2025 Sharpe -0.45) p 0.63 - fails. Over 2013-2025 the real minutes beat every shuffle
  (p 0.01): the momentum pattern is real, but it is too small to pay the cost.
- t-test on net % per trade: t 0.43, p 0.67 (Bonferroni 1.0). Deflated Sharpe 0.0. Trade-order reshuffles: worst drop
  real $882, typical $682 (95%: $1,026).
- Random walk: no edge (random_walk_gold_asx.csv, plus 20 extra seeds random_walk_i20_extra_seeds.csv: mean t 0.11).

## Why it fails
p2 -0.79 and p3 -0.01 (needs >= 0.5 and positive in both); luck test fails; the move per trade is about the cost.

## Can the user place it from Sydney?
13:00 New York = 05:00 Sydney (Nov-Mar) / 03:00 (Apr-Oct): automation (an alert to the broker) only.
