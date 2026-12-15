# 5. Turnaround Tuesday (+IBS filter) - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

Monday down > 0.5% with a weak close. Works in p1/p2 but only 2 trades in p3 (Sharpe -0.71); far too few trades.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.63, ^GSPC 0.43, 426 of 426 versions positive on ^NDX.
- Versions run: 426 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 425 / 422 / 217.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=-,d=0.005,filt_on=1,kind=ma5,H=7,k=6.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.28 / 1.57 / -0.71 (S&P alone: 0.97 / 1.71 / 0.67); whole span 1.15 vs holding NQ 0.92. Trades p1 / p2 / p3: 33 / 18 / 2.
- 1 MNQ: about $809 a year (total $10,513, 53 trades), worst month $-1,477, worst drop $1,586, longest losing streak 2, without the best 1% of trades $9,326; all trades are buys. 1 MES: about $522 a year, worst drop $661.
- 0.02% stress cost: still profitable (67% summed).
- Luck: t-test t 4.25, Bonferroni (x275,972) p 1; deflated Sharpe 0.04; day-shuffle p2+p3: single p 0.082, family-wise over the 8 picks 0.409, over all 3,820 versions 0.955; trade-order Monte Carlo worst drop 95% 5.9 R (real 3.4 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); profitable in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.96 > 0.05.
