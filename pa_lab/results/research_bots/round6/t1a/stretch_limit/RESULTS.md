# VIX-stretch dip with a deeper limit entry - results (tester R6-T1a, 2026-12-20)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2*.md (Dukascopy minutes Dec 2012 - 31 Dec 2025; 2026 never read), ../DAYSHIFT_TEST.md, ../SYNTHETIC.md. Script: candidate.pine.

## The pick: NEAR-MISS - failed 30 trades per period

In plain words: Setup = the user's round-3 'Dip buy + VIX stretch' signal (any of the 4 dip signals + VXN/VIX >= s above its 10-day average). Entry: at the close (E0), only a next-day limit at close - f x ATR (E1), or the close plus a second-unit limit (E2). Exit first close above the 5-day average (cap 7); stop 6 ATR.

The p1 pick is the CLOSE entry (E0) with an 8% stretch, i.e. the deeper limit did NOT improve the favourite. Limit-only (E1) fills about half the setups and misses the best bounces: setups the limit missed averaged 1.77% bought at the close vs 1.35% for the filled ones (Nasdaq). Close + second limit (E2) scores the same Sharpe as E0 (robust 1.05 vs 1.06) and makes more dollars (about $3,100 a year on Nasdaq using up to 2 MNQ), but that is a bigger position, not a better edge. The E0 pick is about equal to the round-3 pick on the same days (1.14/1.67/1.28 vs 1.24/1.57/1.56). Only 25 pooled trades in Aug 2024-Dec 2025 -> fails the 30-trade bar.

- p1 pick (robust neighbour score): `E=E0,s=0.08,exit=ma5,k=6.0`.
- Real-cost Sharpe p1 / p2 / p3 (pooled Nasdaq + S&P): 1.14 / 1.67 / 1.28; trades 190 / 53 / 25.
- 1 MNQ: $1,813 a year (worst drop $1,784, worst month $-1,784, longest losing streak 3, without the best 1% $18,911, 131 trades, held 2.8 days on average, longest 7). 1 MES: $854 a year (worst drop $2,675, worst month $-1,278, longest losing streak 3, without the best 1% $9,606, 137 trades, held 2.8 days on average, longest 7). All trades are buys (no sells in this long-only family).
- 0.02% stress cost: still profitable (206% summed).
- Luck: t-test t 4.76, Bonferroni (x284,062) p 0.89; deflated Sharpe 0.32; day-shift placebo single p 0.011, family-wise over all 774 versions p 0.48; trade-order Monte Carlo worst drop 95% 18.9 R (real 15.8 R).
- Failed: 30 trades per period, day-shift family-wise p <= 0.05, Bonferroni t-test p <= 0.05, deflated Sharpe >= 0.95.
