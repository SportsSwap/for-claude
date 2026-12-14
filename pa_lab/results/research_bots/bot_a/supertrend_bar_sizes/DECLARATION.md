# Bot A idea 3: Supertrend Day Trade on other bar sizes (declared 2026-12-14, before running it)

Purpose: is the lab's 15-minute survivor a lucky bar size, or does the same rule work on nearby bar sizes?
Already known (round 5): 5m Sharpe 0.18 / 0.78 / 0.44, 15m 1.12 / 1.49 / 1.24 (p1/p2/p3, 0.005%).

## Rule: the Supertrend Day Trade exactly as in supertrend_confirm/DECLARATION.md (Supertrend 10 x 3 flip at a bar
close, EMA 200 filter, stop 1 x ATR 14, opposite signal flips, entries on bars starting < 270 min after 09:30, out at
16:00), on Nasdaq-100 regular-hours bars from the lab cache (USATECHIDXUSD), same day filter.

## Versions (3): bar size in {10, 20, 30} minutes. (Indicator lengths stay in bars, as the rule is written.)

## Judging
- Reported for all three, with 5m and 15m recomputed on the same data as neighbours: p1/p2/p3 Sharpe at real MNQ
  cost (1.12 points round trip), 0.005% and 0.02%.
- Robustness reading: the 15m result is called "not a lucky bar size" only if 10m and 20m are both positive with
  Sharpe >= 0.3 in p1 at real MNQ cost.
- A bar size other than 15m becomes a candidate only if it is the p1 robust-score pick (own Sharpe averaged with its
  bar-size neighbours, 5/10/15/20/30) AND passes the first screen; then the full checklist and pass bar of idea 1.
