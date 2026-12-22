# Idea 22 - Weekly Flush, weekly IBS (SHORTLIST 22, scout_designs.md C-S2) - DECLARATION

Declared 2026-12-22 by R7-T4 before any market data was read. Family rules: ../COMMON_RULES.md.

## Reason (who pays us)
The user's IBS edge one horizon up. Funds that de-risk after a bad week do it into the last close of the week
(nobody wants unhedged risk over a weekend after a weak week); weekly-rebalanced products and weekly-option hedgers
add to it. That selling is mechanical and gives back over the following days.

## Rules, long only
- Week = calendar week (Monday-Friday sessions); its bar = first session's 09:30 open .. last session's 15:59 close
  (regular hours only). The last session of the week is known ahead from the calendar (holidays).
- At the week's last close: weekly IBS = (weekC - weekL) / (weekH - weekL) < theta AND (when z > 0) weekly return
  (this week's close / last week's close - 1) <= -z x st. dev. of the 26 weekly returns BEFORE this week.
- Buy 1 at that close.
- Exit (grid): MID = first later daily close above the flush week's midpoint (weekH + weekL) / 2; or SMA5 = first
  later daily close above the daily SMA5. Time cap: 10th close after entry.
- Stop (grid): resting 3 x ATR14 (daily) below entry, or none (time cap only).
- Target (exit/risk grid): none, or a resting sell limit at entry + 2 x ATR14.

## Grid (32 versions)
theta {0.15, 0.25} x z {0, 1.0} x exit {MID, SMA5} x stop {3 ATR, none} x target {2 ATR, none}.
Ordered: theta, z, target (2 ATR < none). Categorical: exit, stop.
Main version (gate rule): theta 0.25, z 0, MID, 3 ATR, no target.
Judged on pooled NQ + ES. Report extra: overlap with daily IBS on the same closes (trades only the weekly rule takes
vs trades both take).

## Expected
8-12 trades a year; hold 2-10 days. Fully hand-placeable (Friday close = Saturday 08:00 Sydney in summer, 06:00 in
winter; stop rests). How it could fail: index weekly returns have tended to trend, not reverse; few trades; may be
just daily IBS on Fridays.

## Pass bar
../COMMON_RULES.md "Holds up".
