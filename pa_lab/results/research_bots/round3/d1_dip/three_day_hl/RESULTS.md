# 3. 3-Day High/Low and Multiple Days Down - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

3 lower highs and lower lows below the 5-day average. Too few trades (13 in p2, 15 in p3) and p2/p3 Sharpe 0.11/0.19.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES; SURVIVES. 3DHL: main version Sharpe ^NDX 0.73, ^GSPC 0.78, 142 of 142 versions positive on ^NDX; MDD: main version Sharpe ^NDX 0.78, ^GSPC 0.75, 141 of 142 versions positive on ^NDX.
- Versions run: 284 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 282 / 265 / 259.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=3DHL,trend=1,kind=rt,H=10,k=2.0,R=1.5`.
- Real-cost Sharpe p1 / p2 / p3: 1.27 / 0.11 / 0.19 (S&P alone: 0.57 / -0.22 / 1.37); whole span 0.87 vs holding NQ 0.92. Trades p1 / p2 / p3: 46 / 13 / 15.
- 1 MNQ: about $1,175 a year (total $16,451, 74 trades), worst month $-1,769, worst drop $5,349, longest losing streak 3, without the best 1% of trades $13,223; all trades are buys. 1 MES: about $601 a year, worst drop $2,307.
- 0.02% stress cost: still profitable (86% summed).
- Luck: t-test t 3.49, Bonferroni (x275,972) p 1; deflated Sharpe 0.10; day-shuffle p2+p3: single p 0.567, family-wise over the 8 picks 0.972, over all 3,820 versions 1.000; trade-order Monte Carlo worst drop 95% 12.0 R (real 6.9 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05.
