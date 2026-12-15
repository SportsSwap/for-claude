# 7. Combined dip signal, NQ+ES pooled - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

Any one of the four dip signals, NQ+ES pooled. Many trades, positive every period, but p3 Sharpe 0.31 < 0.5 and nothing near significance after the luck allowances.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.41, ^GSPC 0.39, 425 of 426 versions positive on ^NDX.
- Versions run: 426 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 426 / 391 / 416.
- p1 pick (robust neighbour-averaged p1 Sharpe, pooled NQ+ES): `side=1,sub=-,m=1,trend=0,kind=rsi,H=7,k=2.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.30 / 0.84 / 0.31 (S&P alone: 0.69 / 0.86 / 0.49); whole span 1.01 vs holding NQ 0.92. Trades p1 / p2 / p3: 578 / 217 / 149.
- 1 MNQ: about $1,862 a year (total $27,929, 472 trades), worst month $-3,222, worst drop $9,285, longest losing streak 3, without the best 1% of trades $18,684; all trades are buys. 1 MES: about $1,077 a year, worst drop $4,688.
- 0.02% stress cost: still profitable (297% summed).
- Luck: t-test t 4.34, Bonferroni (x275,972) p 1; deflated Sharpe 0.21; day-shuffle p2+p3: single p 0.313, family-wise over the 8 picks 0.612, over all 3,820 versions 0.996; trade-order Monte Carlo worst drop 95% 28.7 R (real 15.8 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 1.00 > 0.05.
