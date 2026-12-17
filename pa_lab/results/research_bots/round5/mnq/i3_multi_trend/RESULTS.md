# Idea 3 - Multi-horizon trend on the Nasdaq-100 (results 2026-12-17)

**What it is:** at the close, look at whether the Nasdaq-100 is up over 1, 3 and 12 months. Average the three
(each up = +1, down = -1). Hold in proportion to that score, sized so the account moves about 15% a year.

**Versions:** 12 (monthly / weekly / daily rebalance x 20 or 60-day volatility x long-short or long-only). All 12
made money in 1986-2012 (old-years gate) and all 12 were positive in p1. The p1 pick: weekly rebalance, 20-day
volatility, long-only (the source's long-short main version: Sharpe 0.54 / 0.36 / 1.06, weaker).

**Pick, real MNQ cost:** Sharpe 0.84 (p1) / 0.92 (p2) / 0.77 (p3); 1986-2012 0.65. Still 0.84 at the 0.02% stress
and 0.82 at 2x cost (it trades about 2-3 times a year). Dukascopy cross-check: 0.85 / 0.95 / 0.81.

**Dollars, 1 MNQ (long when the score is above 0, flat otherwise), 2013-2025:** about $3,100 a year ($39,450 in
31 trades); worst month -$1,535; worst drop -$2,127; longest losing streak 4 trades; without the best 1% of
trades $29,160. Buys only (no sells). Only losing year 2022 (-$2,127). Same with lab cost ($3,100) or 2x ($3,086).
Holding 1 MNQ the whole time: $45,156 (~$3,500 a year) but -$10,761 in 2022.

**Luck tests:** t-test p 0.004 (0.04 after the 12-version allowance); deflated Sharpe 0.78 (counting all 280,515
trials); trade-order reshuffle drop range $1,535-$3,027 (5-95%). Day-shift placebo (the same positions moved to
random other dates): real 0.84 vs placebo median 0.70, p 0.25 (family-wise 0.43) - FAIL.
Vs holding at the same volatility: Sharpe 0.84 vs 0.93 - it does NOT beat simple holding.

**Fate:** PASSED all but the luck test (Sharpe, p2, p3, costs all fine). In plain words: it is mostly the market's
own rise, and its value is skipping big bear markets (2022 lost $2,127 instead of $10,761), not extra profit.
candidate.pine written (labelled). Fits the user's "act near the New York close, once a week" preference.
