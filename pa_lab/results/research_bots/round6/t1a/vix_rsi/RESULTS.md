# VIX-RSI dip (Connors) and VIX-reversal dip - results (tester R6-T1a, 2026-12-20)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2*.md (Dukascopy minutes Dec 2012 - 31 Dec 2025; 2026 never read), ../DAYSHIFT_TEST.md, ../SYNTHETIC.md. Script: candidate.pine.

## Sub-rule 2a: NEAR-MISS - failed Sharpe >= 0.5 in p2; profitable p2 and p3 at real cost; 30 trades per period

In plain words: 2a Connors VIX RSI (lagged one day): yesterday's VIX RSI(2) > 85, VIX opened higher today, IBS < 0.2, above the 200-day average; sell at the first close above the 5-day average (cap 10); stop 6 ATR.

Connors' 'VIX opened up' condition does not help on the Nasdaq (the trades it removes did as well: 0.77% vs 0.69% a trade). Lost money Oct 2021-Jul 2024 and traded once in Aug 2024-Dec 2025. Near-miss.

- p1 pick (robust neighbour score): `sub=2a,v=85,idx=ibs20,trend=1,exit=ma5,H=10,k=6.0`.
- Real-cost Sharpe p1 / p2 / p3 (pooled Nasdaq + S&P): 0.85 / -0.02 / 0.85; trades 45 / 16 / 1.
- 1 MNQ: $246 a year (worst drop $1,323, worst month $-1,202, longest losing streak 2, without the best 1% $2,320, 33 trades, held 3.3 days on average, longest 9). 1 MES: $228 a year (worst drop $506, worst month $-506, longest losing streak 2, without the best 1% $2,441, 29 trades, held 3.2 days on average, longest 8). All trades are buys (no sells in this long-only family).
- 0.02% stress cost: still profitable (44% summed).
- Luck: t-test t 3.31, Bonferroni (x284,062) p 1.00; deflated Sharpe 0.05; day-shift placebo single p 0.210, family-wise over all 774 versions p 1.00; trade-order Monte Carlo worst drop 95% 8.7 R (real 6.0 R).
- Failed: Sharpe >= 0.5 in p2, profitable p2 and p3 at real cost, 30 trades per period, day-shift family-wise p <= 0.05, Bonferroni t-test p <= 0.05, deflated Sharpe >= 0.95.

## Sub-rule 2b: NEAR-MISS - failed 30 trades per period

In plain words: 2b VIX reversal: yesterday's VIX >= 15% above its 10-day average, index RSI(2) < 30, and TODAY the VIX opened below yesterday's close (fear starting to turn); sell at the first close with RSI(2) > 65 (cap 10); stop 6 ATR.

The turn is a real filter: stretch days WITHOUT the VIX opening lower earned almost nothing (Nasdaq 0.24% a trade vs 1.49% with it; S&P -0.07% vs 0.96%). Good in every period, but only about 3-4 trades a year per market (12 pooled in Aug 2024-Dec 2025), so it fails the 30-trades-per-period bar and the luck tests are weak.

- p1 pick (robust neighbour score): `sub=2b,s=0.15,R=R2,exit=rsi65,H=10,k=6.0`.
- Real-cost Sharpe p1 / p2 / p3 (pooled Nasdaq + S&P): 1.06 / 1.21 / 0.62; trades 64 / 19 / 12.
- 1 MNQ: $948 a year (worst drop $3,552, worst month $-3,552, longest losing streak 2, without the best 1% $8,354, 44 trades, held 3.4 days on average, longest 9). 1 MES: $584 a year (worst drop $1,831, worst month $-1,759, longest losing streak 2, without the best 1% $5,331, 51 trades, held 3.1 days on average, longest 10). All trades are buys (no sells in this long-only family).
- 0.02% stress cost: still profitable (115% summed).
- Luck: t-test t 3.14, Bonferroni (x284,062) p 1.00; deflated Sharpe 0.01; day-shift placebo single p 0.077, family-wise over all 774 versions p 0.95; trade-order Monte Carlo worst drop 95% 16.7 R (real 12.3 R).
- Failed: 30 trades per period, day-shift family-wise p <= 0.05, Bonferroni t-test p <= 0.05, deflated Sharpe >= 0.95.
