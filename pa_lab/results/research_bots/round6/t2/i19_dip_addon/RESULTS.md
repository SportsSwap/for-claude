# Idea 19 - Dip + morning add-on (results 2026-12-20, data to 31 Dec 2025)

**What it is:** the IBS dip buy (leg 1, the user's #1) plus ONE extra contract in the next 2 sessions when the
bounce shows strength intraday (leg 2).
**Versions:** 12 (leg 2). ALL 12 positive in p1 and over 2013-2025; 9 positive in all three periods.
**Pick (15-minute bullish engulfing above its EMA50, first 2 sessions, VWAP stop that day, then rides with leg 1):**
leg 2 alone Sharpe 0.79 / 0.47 / 0.40 at real MNQ cost; 0.65 at $1.50/side, 0.63 at 2x cost, 0.68 at 0.02%.
**Dollars, 1 MNQ (leg 2 alone):** about $358 a year, ~15 add-ons a year; worst month -$1,685, worst drop -$2,128,
losing streak 6; 2024 -$1,624; without the best 1% +$3,539. Buys only. MES: 0.60 / -0.36 / -0.32 (about $4 a year).
**Leg 1 alone (control):** 1.94 / 1.27 / 1.96, $45,602 over 2013-2025. **Both legs:** 1.81 / 1.28 / 1.89, $50,190 -
about $350 a year more money, but slightly LOWER Sharpe than leg 1 alone and bigger swings.
**Does the dip context matter? Yes:** the same add-on rule on all non-dip days lost (-0.22); 2,000 random non-dip
samples with the same number of trades per year never matched it (p 0.002).
**Luck:** slot shuffle single p 0.028, family-wise over its 12 versions 0.064, over all 714 R6-T2 versions 0.35 -
FAIL. t-test with allowance 0.17, deflated Sharpe 0.003.
**Fate:** NEAR-MISS - failed "Sharpe 0.5 in p2 and p3" by a little (0.47 / 0.40) and the luck tests. Script
candidate.pine. Hold: leg 1 1-15 days; add-on ~2.5 hours, or (16% of the time) rides with leg 1 (~7 days).
Leg 1 is placeable at the close; the add-on needs automation.
