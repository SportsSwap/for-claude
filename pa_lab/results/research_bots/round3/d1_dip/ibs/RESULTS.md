# 1. IBS (close near the day's low) - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md, CONFIRM.md.

## In plain words

Buy at the 16:00 close when the close is in the bottom 20% of the day's range; sell at the first close above the 5-day average (or after 15 days); a very wide 6 x ATR emergency stop. The strongest idea of the group: good in all three periods on Nasdaq and the S&P, 3 of 3 confirmation markets profitable (DAX only barely), and its t-test survives even a Bonferroni allowance for 275,000 trials. It still FAILS two declared luck tests: the day-shuffle null over all 3,820 D1 versions (p 0.77; a null that keeps the market's drift gives p2+p3 Sharpe ~0.4 for free and the best of 3,820 random versions ~1.5) and the deflated Sharpe (0.76 < 0.95). Much of the dollar profit is recent (NQ price is higher now); 2015, 2018 and 2022 were close to flat.

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.77, ^GSPC 0.53, 611 of 632 versions positive on ^NDX.
- Versions run: 632 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 576 / 615 / 572.
- p1 pick (robust neighbour-averaged p1 Sharpe, NQ): `side=1,sub=long,theta=0.2,trend=0,kind=ma5,H=15,k=6.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.84 / 1.03 / 1.83 (S&P alone: 0.63 / 1.05 / 2.38); whole span 1.59 vs holding NQ 0.92. Trades p1 / p2 / p3: 251 / 100 / 60.
- 1 MNQ: about $3,307 a year (total $49,606, 411 trades), worst month $-2,735, worst drop $3,966, longest losing streak 5, without the best 1% of trades $42,895; all trades are buys. 1 MES: about $1,437 a year, worst drop $3,087.
- 0.02% stress cost: still profitable (244% summed).
- Luck: t-test t 6.01, Bonferroni (x275,972) p 0.00115; deflated Sharpe 0.76; day-shuffle p2+p3: single p 0.065, family-wise over the 8 picks 0.181, over all 3,820 versions 0.767; trade-order Monte Carlo worst drop 95% 15.0 R (real 7.9 R).
- Confirmation markets: CONFIRMS (3 of 3 profitable).

## Fate: NEAR-MISS (BEST OF THE GROUP)

Failed: deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.77 > 0.05.
