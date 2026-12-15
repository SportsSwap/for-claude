# 4. RSI-25 with a 2nd unit / TPS scale-in - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

The pick is plain RSI(4) < 30 with 1 unit, out when RSI(2) > 70 or after 3 days; the scale-in versions did not win the p1 pick. p2 Sharpe 0.31 and only 28 p2 trades.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES; SURVIVES. 4a: main version Sharpe ^NDX 0.97, ^GSPC 0.89, 474 of 474 versions positive on ^NDX; 4b: main version Sharpe ^NDX 1.22, ^GSPC 1.06, 126 of 126 versions positive on ^NDX.
- Versions run: 600 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 596 / 446 / 588.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=4a,x=30,units=1,kind=rsi,H=3,k=2.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 0.94 / 0.31 / 0.98 (S&P alone: 0.71 / -0.07 / 1.32); whole span 0.84 vs holding NQ 0.92. Trades p1 / p2 / p3: 116 / 28 / 39.
- 1 MNQ: about $1,413 a year (total $19,779, 183 trades), worst month $-3,352, worst drop $3,854, longest losing streak 5, without the best 1% of trades $15,921; all trades are buys. 1 MES: about $785 a year, worst drop $2,376.
- 0.02% stress cost: still profitable (96% summed).
- Luck: t-test t 3.40, Bonferroni (x275,972) p 1; deflated Sharpe 0.02; day-shuffle p2+p3: single p 0.149, family-wise over the 8 picks 0.653, over all 3,820 versions 0.997; trade-order Monte Carlo worst drop 95% 14.3 R (real 7.3 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Sharpe >= 0.5 in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05.
