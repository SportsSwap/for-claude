# Idea 1: Turtle Soup Plus One (failed N-day breakout) - declared 2026-12-14, before any data was looked at

Source: Raschke & Connors, Street Smarts (1995). Reason: stop-loss cascades beyond obvious lows/highs (Osler 2003);
trapped breakout sellers buy back. Shared rules: ../COMMON_RULES.md.

## Rule (long; short is the exact mirror with highs)
Setup day (completed): its low is below the previous N-day low L (lowest low of the N days before it), the day on
which L was set is at least 3 days before the setup day, and the setup day closes at or below L.
Next day (order placed before bed, lives one day): buy-stop at L. Protective stop = setup day's low - 0.05 x ATR(14)
(ATR from completed days). Target = entry + R x risk (risk = entry level - stop). Time exit at the close of day H.
One trade at a time; if both a long and a short setup appear the same day, no trade.

## Versions (12): N in {10, 20} x R in {1, 2, 3} x H in {1, 5}. Both sides traded together in every version.
MAIN version (daily-screen judge): N = 20, R = 2, H = 5.

## Judged by the shared rules (daily screen, then minute data and the full pass bar). Buys and sells reported
separately; the slot-shuffle and Bonferroni counts include all 12 versions.
