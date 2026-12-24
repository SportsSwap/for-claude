# Idea 21 - Short gold in the 30 minutes before the London fixes - RESULTS (R8-T4, 2026-12-24)

**Fate: DEAD at the first screen - every version loses money in p1 at real cost (the p1 pick, PM window to 15:05,
-0.69). No rescue filters, no script.** One honest footnote: the PM fix window IS unusual - shorting it did better
than shorting any other half hour of the London day (placebo p 0.007) - but the drop is smaller than the cost.

Rules: DECLARATION.md (+ 2026-12-24 addendum). Tables: full.md; all versions: all_versions.csv; placebo:
luck_summary.json. Gold = Dukascopy XAUUSD minutes, London time with real daylight saving; real MGC cost 0.324 pts.
TradingView-way fills: no stops, targets or limits, so the numbers are the same.

## The idea in plain words
Studies of 2004-2013 found gold tended to slip in the half hour before the London AM (10:30) and PM (15:00) price
fixes. Short at 10:00 or 14:30 London, cover at the auction start or 5 minutes after. Weaker after the move to the
ICE auction on 20 Mar 2015.

## Versions (6): Sharpe at real cost p1 / p2 / p3
| version | p1 | p2 | p3 | trades p1/p2/p3 |
|---|---|---|---|---|
| AM, cover 10:30 | -1.96 | -2.58 | -1.18 | 2277/731/366 |
| AM, cover 10:35 | -1.19 | -2.91 | -0.57 | 2277/731/366 |
| both, cover at start | -1.67 | -2.55 | 0.46 | 4552/1462/732 |
| both, +5 min | -1.16 | -2.15 | 1.15 | 4552/1462/732 |
| PM, cover 15:00 | -0.84 | -1.64 | 1.10 | 2275/731/366 |
| **PM, cover 15:05 (pick)** | **-0.69** | -1.09 | 1.51 | 2275/731/366 |
Positive versions: p1 0 of 6, p2 0, p3 4.

## Before / after the 20 Mar 2015 ICE auction (gross basis points a trade; cost is about 2 bp)
| version | before: gross bp, win rate, trades | after: gross bp, win rate, trades |
|---|---|---|
| AM, 10:30 | +1.7, 56%, 591 | +0.4, 51%, 2,783 |
| AM, 10:35 | +2.6, 57%, 591 | +0.5, 51%, 2,783 |
| PM, 15:00 | +0.5, 48%, 590 | +1.0, 49%, 2,782 |
| PM, 15:05 | +0.4, 49%, 590 | +1.4, 51%, 2,782 |
The AM fix effect the papers saw was there in Dec 2012 - Mar 2015 (gross) and has faded since; the PM window kept a
small drop. Neither covers the cost.

## Pick in dollars (1 MGC, real cost, Dec 2012 - Dec 2025)
About **-$93 a year** (3,372 shorts, avg -$0.40, worst drop $5,703, losing streak 14); 2x cost -$928 a year; bad fills
-$1,124 a year. 2024-2025 were positive (Sharpe 0.49, 1.45) - not enough to matter. Hold 35 minutes.

## Luck (placebo clock windows: the same shorts at 136 pairs of other half-hour starts, family-wise over 6)
The pick's 2021-2025 Sharpe (-0.17) beat every placebo pair (p 0.007; 2013-2025 also 0.007): ordinary London half
hours lose more to gold's rise than the fix windows do. This says the fix window is special, not that it pays.
Random walk: no edge (random_walk_gold_asx.csv).

## From Sydney (if ever used)
AM window 21:00-21:35 Sydney (summer) / 19:00-19:35 (winter) by hand; PM window 01:30 / 23:30 (automation in summer).
