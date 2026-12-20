# Larry Williams Smash Day (long) - results (tester R6-T1a, 2026-12-20)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2*.md (Dukascopy minutes Dec 2012 - 31 Dec 2025; 2026 never read), ../DAYSHIFT_TEST.md, ../SYNTHETIC.md. Script: candidate.pine.

## The pick: NEAR-MISS - failed 30 trades per period

In plain words: Smash day = close below the lowest low of the 5 days before, OR an up close in the bottom 25% of the range; buy stop 1 tick above its high, good to the next close; sell at the first close above the fill (cap 10); stop 3 ATR.

Works on the Nasdaq (94% winners, many small wins), weaker on the S&P (0.06 in Oct 2021-Jul 2024). But the buy-stop confirmation COSTS money: buying all the same smash setups at the 16:00 close would have earned about 3x more on the Nasdaq (filled + missed setups $35k vs the pick's $11.7k). Too few trades per period (26 and 17 on Nasdaq in p2/p3).

- p1 pick (robust neighbour score): `type=both,N=5,trend=0,exit=bailC,k=3.0`.
- Real-cost Sharpe p1 / p2 / p3 (Nasdaq): 0.83 / 1.48 / 0.79; trades 70 / 26 / 17.
- 1 MNQ: $892 a year (worst drop $2,928, worst month $-1,878, longest losing streak 1, without the best 1% $8,528, 113 trades, held 2.3 days on average, longest 11). 1 MES: $380 a year (worst drop $2,151, worst month $-1,191, longest losing streak 2, without the best 1% $3,279, 124 trades, held 2.1 days on average, longest 11). All trades are buys (no sells in this long-only family).
- 0.02% stress cost: still profitable (51% summed).
- Luck: t-test t 2.81, Bonferroni (x284,062) p 1.00; deflated Sharpe 0.11; day-shift placebo single p 0.195, family-wise over all 774 versions p 1.00; trade-order Monte Carlo worst drop 95% 9.0 R (real 5.7 R).
- Failed: 30 trades per period, day-shift family-wise p <= 0.05, Bonferroni t-test p <= 0.05, deflated Sharpe >= 0.95.
