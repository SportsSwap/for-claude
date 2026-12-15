# 6. NR7 (narrowest day of 7), long swing - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

Buy after the narrowest day of 7. Lost in p2 (Sharpe -0.32); only 31 of 426 versions were positive in p2.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.50, ^GSPC 0.45, 315 of 426 versions positive on ^NDX.
- Versions run: 426 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 426 / 31 / 155.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=-,N=7,trend=0,kind=pdh,H=7,k=6.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.38 / -0.32 / 0.25 (S&P alone: 0.66 / -0.35 / 0.86); whole span 0.72 vs holding NQ 0.92. Trades p1 / p2 / p3: 292 / 85 / 72.
- 1 MNQ: about $866 a year (total $12,997, 449 trades), worst month $-3,272, worst drop $8,087, longest losing streak 5, without the best 1% of trades $7,302; all trades are buys. 1 MES: about $510 a year, worst drop $4,734.
- 0.02% stress cost: still profitable (100% summed).
- Luck: t-test t 2.56, Bonferroni (x275,972) p 1; deflated Sharpe 0.31; day-shuffle p2+p3: single p 0.837, family-wise over the 8 picks 0.999, over all 3,820 versions 1.000; trade-order Monte Carlo worst drop 95% 23.4 R (real 20.0 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); profitable in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05.
