# Idea 19 - Gold calendar sweep (month-end long, festival drift, COMEX options-expiry short) - RESULTS (R8-T4, 2026-12-24)

**Fate: DEAD at the first screen - all three p1 picks have a real-cost p1 Sharpe below 0.3 (month-end -0.26,
festivals 0.24, options-expiry short -0.25). No rescue filters.** No script (none passed the first screen).

Rules: DECLARATION.md (+ 2026-12-24 addendum written before the gold data was read). Tables: full.md; all versions:
all_versions.csv; old years: gate_all_versions.csv; luck / random baseline: luck_summary.json; trades: trades_pick_19*.csv.
Gold = Dukascopy XAUUSD minutes (spot gold CFD), gold days end at 17:00 New York; real MGC cost 0.324 pts a round trip.
TradingView-way fills: no stops, targets or limits, so the numbers are the same.

## The three calendar cards in plain words
- 19a month-end: buy gold near the end of each month and sell on the last day (or the first day of the next month).
- 19b festivals: buy gold 1-2 days before Lunar New Year, Diwali, Eid al-Fitr (and Christmas), sell 2 days after.
- 19c options expiry: short gold 5 days before the monthly COMEX gold options expiry, cover on expiry day.

## Versions run (12) - Sharpe at real cost, p1 / p2 / p3 (trades p1/p2/p3)
| version | p1 | p2 | p3 | trades |
|---|---|---|---|---|
| 19a last 2 days, 17:00 close | -0.75 | 0.58 | 0.43 | 106/34/17 |
| 19a last 2 days, 13:30 settle | -0.84 | 0.66 | 0.13 | 106/34/17 |
| 19a last 3 days, close | -0.82 | 0.25 | 0.17 | 106/34/17 |
| 19a last 3 days, settle | -0.93 | 0.26 | 0.34 | 106/34/17 |
| **19a last 2 + first day, close (pick)** | **-0.26** | 1.38 | 1.35 | 106/34/16 |
| 19a last 2 + first day, settle | -0.29 | 1.03 | 1.15 | 106/34/16 |
| **19b D-2, all four festivals (pick)** | **0.24** | 0.62 | -0.56 | 35/12/6 |
| 19b D-2, Asian three | -0.17 | 0.39 | -0.26 | 26/9/4 |
| 19b D-1, all four | 0.05 | 0.52 | -0.64 | 35/12/6 |
| 19b D-1, Asian three | -0.25 | 0.38 | -0.33 | 26/9/4 |
| **19c short, all months (pick)** | **-0.25** | 0.28 | -0.60 | 106/34/17 |
| 19c short, active months | -0.26 | 0.52 | -1.48 | 53/17/8 |
Positive versions: p1 2 of 12, p2 12, p3 6, all three periods 0. (19b has fewer than 20 p1 trades in two versions;
picked with the stated >= 10 rule.) Holding gold: Sharpe 0.09 / 0.89 / 2.26.

## Picks in dollars (1 MGC, real cost, Dec 2012 - Dec 2025)
- 19a: +$529 a year, 156 trades, avg +$44, worst drop $3,430, losing streak 8; per-year Sharpe negative 2013-2019,
  positive 2020-2025 - this is gold's bull run since 2020, not a month-end effect: random 3-day gold longs averaged
  +0.077% net a trade vs the pick's +0.120% (Sharpe 0.16 vs 0.26 over 2013-2025).
- 19b: -$92 a year, 53 trades, avg -$23, worst drop $3,756 (the random-day baseline did as well: 0.115 vs 0.132).
- 19c: -$163 a year, 157 shorts, avg -$14, worst drop $7,577 (random 5-day shorts: -0.19% a trade; the pick -0.13%).
- Holds: 2-3 trading days (19a, 19b), 5 days (19c). 19a and 19c share no held days.

## Old years (GLD daily Nov 2004 - Nov 2012, MGC cost as % of price) - for the record
Month-end versions were strong then (Sharpe 0.62-0.81, +0.36% to +0.46% a trade, a gold bull market), festivals
0.38-0.58, the expiry short lost (-0.46). The 2013-2021 period then broke the month-end and festival patterns.

## Luck (1,000 placebo draws, random start days, same count a year; family-wise over 12)
19a pick: 2021-2025 single p 0.015, family-wise 0.12; 2013-2025 family-wise 0.97. 19b family-wise 1.00; 19c 1.00.
Random walk: the daily hold code shows no edge (random_walk_gold_asx.csv; the small positive mean is the long-only
convexity of a driftless log walk).

## From Sydney (if ever used)
All by hand at the 17:00 New York close = 09:00 Sydney (summer) / 07:00 (winter); the 13:30 settle = 05:30 / 03:30.
