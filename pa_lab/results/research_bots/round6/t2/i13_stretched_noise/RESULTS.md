# Idea 13 - Noise area only on trend-prone / stretched days (results 2026-12-20, data to 31 Dec 2025)

**What it is:** the noise-area momentum day trade (the user's "very good to use" near-miss), but only on days a
paper says trend more: after a compression day (NR4 / triangle), low RSI(5), high or stretched VXN, or a wide day.

**Versions:** 128 (8 day filters x band 1.0/1.5 x 14/20 days x all entries / first only x two exits). 80 positive in
p1, 31 reach the 0.3 screen, 92 positive over 2013-2025, 48 positive in all three periods.
**Pick (filter D7 = NR4-or-triangle AND RSI(5) < 50, band 1.0, 14 days, first entry only), real MNQ cost:**
Sharpe 0.45 (p1) / 0.88 (p2) / 0.19 (p3). 0.47 at $1.50/side, 0.46 at 2x cost, 0.52 at the 0.02% stress.
**Dollars, 1 MNQ:** about $255 a year (only ~11 trades a year; 6% of days qualify); worst month -$492, worst drop
-$925, losing streak 12; without the best 1% $1,998 total; buys +$1,175, sells +$2,128. MES: $135 a year, p3 -1.73.
**The filter does NOT help:** the same rule on all days made $14,656 (Sharpe 0.66) vs $3,303 with the filter; the
days it removed made money in p2 (1.21) and p3 (0.53). Placebo (random days, same number per year): family-wise
p 0.78 (single 0.07). Slot shuffle: single p 0.010, idea family-wise 0.15, over all 714 R6-T2 versions 0.78.
t-test with allowance 1.0, deflated Sharpe 0.003.
**Fate:** NEAR-MISS - passes the first screen but fails "Sharpe 0.5 in p3", the placebo and the luck tests.
Useful finding: at the 1.12-pt cost the plain noise area (no filter) reaches p1 ~0.3 (see idea 14's control).
Hold: about 2.3 hours, flat daily. Needs automation (NY session). Script: candidate.pine (NEAR-MISS label).
