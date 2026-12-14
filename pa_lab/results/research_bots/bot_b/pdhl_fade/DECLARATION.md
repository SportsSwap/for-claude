# Idea 4: fade yesterday's high/low with limit orders - declared 2026-12-14, before any data was looked at

Reason: take-profit orders cluster at obvious levels and turn prices (Osler 2000, 2003); index daily returns have
been mean-reverting since the 2000s; breakout buyers at yesterday's high pay the fader.
(The opposite bet to idea 2; both count as trials.) Shared rules: ../COMMON_RULES.md.

## Rule
Placed before bed, live one day, one cancels the other: sell-limit at yesterday's high + b x ATR(14) and buy-limit at
yesterday's low - b x ATR(14) (limits fill only on a trade through). Protective stop = entry +/- s x ATR(14).
Target: "pc" = yesterday's close (if it is not on the profitable side of the entry, the trade is skipped),
or "1R" = 1 x risk. Out at the entry day's close if neither is hit.
Both sides touched in one day = the worse order of events.

## Versions (8): b in {0, 0.25} x s in {0.5, 1.0} x target {pc, 1R}.
MAIN version: b = 0, s = 0.5, target = pc.

## Judged by the shared rules. Buys and sells reported separately.
