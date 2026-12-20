# Fear-curve dip (VIX/VIX3M) - results (tester R6-T1a, 2026-12-20)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2*.md (Dukascopy minutes Dec 2012 - 31 Dec 2025; 2026 never read), ../DAYSHIFT_TEST.md, ../SYNTHETIC.md. Script: candidate.pine.

## The pick: PASSED all but luck test

In plain words: Buy a weak close (RSI(2) < 15) only when yesterday's VIX / VIX3M is 0.90 or more (the fear curve flat or inverted); sell at the first close above the prior day's high (cap 10 days); stop 3 x ATR.

The curve filter does what it should: the same weak closes taken while the curve was normal (contango) earned less (Nasdaq 0.45% a trade vs 0.75%; S&P 0.16% vs 0.69%). But overall it is weaker than the user's round-3 'Dip buy + VIX stretch' on the same days (pooled 1.03/1.04/0.65 vs 1.24/1.57/1.56) and the S&P side was flat in Aug 2024-Dec 2025 (0.05).

- p1 pick (robust neighbour score): `g=0.9,T=T3,exit=pdh,H=10,k=3.0`.
- Real-cost Sharpe p1 / p2 / p3 (pooled Nasdaq + S&P): 1.03 / 1.04 / 0.65; trades 165 / 69 / 30.
- 1 MNQ: $1,550 a year (worst drop $4,848, worst month $-1,772, longest losing streak 3, without the best 1% $14,841, 128 trades, held 3.0 days on average, longest 10). 1 MES: $953 a year (worst drop $3,390, worst month $-2,095, longest losing streak 3, without the best 1% $9,379, 136 trades, held 2.9 days on average, longest 9). All trades are buys (no sells in this long-only family).
- 0.02% stress cost: still profitable (190% summed).
- Luck: t-test t 3.84, Bonferroni (x284,062) p 1.00; deflated Sharpe 0.33; day-shift placebo single p 0.046, family-wise over all 774 versions p 0.95; trade-order Monte Carlo worst drop 95% 19.7 R (real 9.7 R).
- Failed: day-shift family-wise p <= 0.05, Bonferroni t-test p <= 0.05, deflated Sharpe >= 0.95.
