# Idea 7: break of yesterday's high/low with stop orders - declared 2026-12-14

HONESTY NOTE: this idea was prompted by a RESULT: idea 4 (fading yesterday's high/low) lost far more than on random
walks in the 1993-2012 daily screen, a hint that breaks of yesterday's extremes continue. So its 1993-2012 daily
screen is NOT independent evidence (the same data suggested it); it is run only as the required gate. The real test
is the minute data 2013-2026, which nobody has looked at for this rule. Counted as a trial in TRIALS.csv like any other.

Reason: stop-loss orders cluster just beyond obvious levels like yesterday's high/low and their execution pushes price
further (Osler 2003/2005 "price cascades"); option dealers who are short gamma hedge in the direction of the move
(Baltussen, Da, Lammers & Martens 2021), so breaks of widely watched levels tend to run into the close.
Shared rules: ../COMMON_RULES.md (including the "path" fill addendum).

## Rule
Placed before bed, live one day, one cancels the other: buy-stop at yesterday's high + b x ATR(14), sell-stop at
yesterday's low - b x ATR(14). Protective stop = entry -/+ s x ATR(14). Exit: "close" = the day's close;
"t2" = target 2 x risk, else the close. Both sides touched in one day = the worse order of events.

## Versions (8): b in {0, 0.1} x s in {0.5, 1.0} x exit {close, t2}.  MAIN version: b = 0, s = 0.5, exit = close.
Judged by the shared rules; buys and sells reported separately.
