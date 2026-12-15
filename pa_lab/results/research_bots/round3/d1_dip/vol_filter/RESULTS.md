# 8. Volatility filter on the combined dip signal - results (tester R3-D1, 2026-12-15)

Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md.

## In plain words

Idea 7 taken only when the VIX/VXN closed >= 5% above its 10-day average the day before (Connors' VIX stretch). Excellent p2/p3 (Sharpe 1.57/1.94 pooled), but it fails the Bonferroni t-test (p 0.09), the deflated Sharpe (0.17) and the all-version shuffle (p 0.21; it passes the shuffle counted over the 8 picks only, p 0.019). The filter's trades are the better half of idea 7's (filter check in STAGE2.md).

Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney (southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.

## The numbers

- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): SURVIVES. -: main version Sharpe ^NDX 0.38, ^GSPC 0.50, 524 of 528 versions positive on ^NDX.
- Versions run: 528 (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: 528 / 398 / 528.
- p1 pick (robust neighbour-averaged p1 Sharpe, pooled NQ+ES): `side=1,sub=-,filt=F2,m=1,trend=0,kind=ma5,H=15,k=6.0,R=0.0`.
- Real-cost Sharpe p1 / p2 / p3: 1.24 / 1.57 / 1.94 (S&P alone: 0.54 / 1.40 / 1.76); whole span 1.42 vs holding NQ 0.92. Trades p1 / p2 / p3: 230 / 68 / 60.
- 1 MNQ: about $2,048 a year (total $30,716, 174 trades), worst month $-2,217, worst drop $2,217, longest losing streak 3, without the best 1% of trades $25,908; all trades are buys. 1 MES: about $1,016 a year, worst drop $2,074.
- 0.02% stress cost: still profitable (226% summed).
- Luck: t-test t 5.21, Bonferroni (x275,972) p 0.0891; deflated Sharpe 0.17; day-shuffle p2+p3: single p 0.007, family-wise over the 8 picks 0.019, over all 3,820 versions 0.205; trade-order Monte Carlo worst drop 95% 19.4 R (real 12.9 R).
- Confirmation markets: not run (not a survivor).

## Fate: FAILS

Failed: Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.20 > 0.05.
