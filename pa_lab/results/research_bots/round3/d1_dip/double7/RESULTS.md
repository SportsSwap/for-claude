# 2. Double 7s - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

Buy at a 7-day-low close; the p1 pick exits on a 3R target with a 2 x ATR stop (not the book's 7-day-high exit). p2 Sharpe 0.06 fails the bar; worst drop $12.9k on 1 MNQ.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.72, ^GSPC 0.84, 498 of 498 versions positive on ^NDX.
- Versions run: 498 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 498 / 466 / 491.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=-,N=7,trend=0,kind=rt,H=10,k=2.0,R=3.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.43 / 0.06 / 1.07 (S&P alone: 0.81 / 0.47 / 0.55); whole span 1.07 vs holding NQ 0.92. Trades p1 / p2 / p3: 133 / 48 / 35.
- 1 MNQ: about $3,046 a year (total $45,688, 216 trades), worst month $-3,599, worst drop $12,868, longest losing streak 7, without the best 1% of trades $34,953; all trades are buys. 1 MES: about $1,243 a year, worst drop $4,447.
- 0.02% stress cost: still profitable (243% summed).
- Luck: t-test t 4.41, Bonferroni (x275,972) p 1; deflated Sharpe 0.30; day-shuffle p2+p3: single p 0.513, family-wise over the 8 picks 0.845, over all 3,820 versions 1.000; trade-order Monte Carlo worst drop 95% 21.0 R (real 23.5 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 1.00 > 0.05.
