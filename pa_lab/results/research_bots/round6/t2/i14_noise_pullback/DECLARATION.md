# Idea 14 - Noise area with a pullback ("fast alpha") entry (declared 2026-12-20, before reading data)

Source: Pagani & Zarattini (Concretum 2026) "QuanTip: fast alphas" (streak rule is our own declared reading);
scout_papers P2. Common rules: ../COMMON_DECLARATION.md.

## Signal (fixed, round-5 pick): VM 1.5, L 20, checks at :00/:30, stop = max(upper, VWAP) for longs (mirror), flips
allowed (a flip = exit, then a new PENDING signal), flat at 16:00.

## New: the entry after a signal at a check
- The signal opens a pending order. Entry type (in order): S1, S2, S3 = wait until N = 1, 2, 3 consecutive 5-minute
  bars (aligned to 09:30, starting after the signal check) close AGAINST the signal (close < that 5m bar's open for a
  long), enter at the close of the bar completing the streak; K05, K10 = resting limit at the signal price minus
  k x A5 for a long (plus for a short), k = 0.5 / 1.0, A5 = mean 5-minute bar range (high-low) over the prior 14
  days, filled only if traded THROUGH (at the limit, or at the open if a bar opens beyond it; touch variant
  reported).
- Window W {30, 60} minutes from the signal. If not filled: nofill {skip, market = enter at the close W minutes after
  the signal}.
- A pending order is cancelled at a later check if the close is no longer beyond the band in the signal's direction
  (replaced by a new pending order if the opposite band is broken). No entries after 15:45.
- Exit overlay O {none; O1: once the trade is in profit, exit at the close of the 3rd consecutive 5-minute bar closing
  in the trade's direction}. Otherwise exits as the signal engine (band/VWAP at the checks, 16:00).

## Grid (40 versions), order: entry type {S1,S2,S3,K05,K10} x W {30,60} x nofill {skip, market} x O {none, O1}.
Control: the immediate entry (round-5 pick) shown alongside. Report the skipped signals (were they winners or losers
with an immediate entry?). Hold: minutes to hours. Needs automation.
