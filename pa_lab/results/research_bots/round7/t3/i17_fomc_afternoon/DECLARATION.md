# Idea 17 - FOMC afternoon: press-conference reversal held one night + afternoon follow - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Merged card (SHORTLIST 17): scout_papers.md D1 (Boguth, Gregoire & Martineau 2019 reversal; Gomez-Cram & Grotteria
2022 continuation) + scout_designs.md D6 (afternoon follow). All variants are versions of ONE idea for the luck tests.
Who pays: order-imbalance price pressure after the statement (hedgers, vol-target funds, stops) overshoots while
liquidity providers step back; it comes back once that flow is done (reversal), or the press conference keeps
moving price while the chair talks (continuation).

## Days
Scheduled FOMC statement days 2013-2025 (statement 14:00 ET). Family R and C use press-conference days only
(Mar/Jun/Sep/Dec 2013-2018, all from 2019); family F uses all scheduled statement days. Unscheduled actions
(3 and 15 Mar 2020) are not in the list. Half days never occur on these dates (checked by the calendar code).

## Family R - press-conference reversal (scout D1), held into the next day
- m = price(14:00+E) / price(14:10) - 1, E in {30, 50, 60} minutes (price(hh:mm) = close of the bar before).
- If |m| >= 0.10%: enter AGAINST m at price(14:00+E).
- Exit X in {same day 16:00, next trading day 10:00, next trading day 16:00}.
- Target T in {none, price(14:10) = a full retrace} (resting limit, through-fill; touch variant reported).
- Disaster stop: the 14:00..(14:00+E) extreme on the move's side +/- 0.5 x the 14:00..(14:00+E) range.
- Grid (ordered axes) E (3) x X (3) x T (2) = 18.
## Family C - continuation (Gomez-Cram & Grotteria)
- Move = price(14:20) / price(13:50) - 1; if |move| >= 0.10%, enter WITH it at price(14:30); no stop; exit at
  {15:30, 16:00}. 2 versions (one axis).
## Family F - afternoon follow (scout designs D6), all scheduled FOMC days
- Dm = price(15:00) - price(13:55); if |Dm| >= m x ATR14 (prior completed day), enter in the direction of Dm at
  price(15:00); stop at the opposite 14:00-14:59 extreme; exit in {16:00, next day 10:00}. m in {0.25, 0.5}.
  Grid m (2) x exit (2) = 4.
## Family M - the mirror of F (fade the afternoon move, same stops mirrored to the other extreme +0.5 range): 4 versions,
  report only (not candidates), but counted in the trial total and in the family-wise luck test.
Total 28 versions per market; 24 candidates.

## Markets and pick
Pooled MES + MNQ (about 80 press-conference events in 13 years, ~11 in p3). Pick = best robust pooled p1 score among
the 24 candidates (neighbours inside a family). Each market reported apart.

## Luck tests
COMMON (c) placebo dates: the same clock rules on random non-FOMC trading days (no CPI/NFP/FOMC days, no half days,
no day before a holiday for the next-day exits), the same number per year as the real set used by each family
(press-conference count for R and C, all meetings for F and M), 1,000 draws, family-wise over all 28 versions.
Natural placebo: family R and C rules on the 2013-2018 meetings WITHOUT a press conference (the paper predicts nothing).

## Hold, Sydney
Family R: entry 14:30-15:00 ET = 04:30-07:00 Sydney (alarm or automation; 8 nights a year), exit next day 16:00
(07:00-08:00 Sydney summer). The target and stop are resting orders. Family F: 15:00 ET = 07:00 Sydney in summer
(by hand); winter needs automation.
