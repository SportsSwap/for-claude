# Idea 21 - Washout Thrust (SHORTLIST 21, scout_designs.md C-S1) - DECLARATION

Declared 2026-12-22 by R7-T4 before any market data was read. Family rules: ../COMMON_RULES.md.

## Reason (who pays us)
After a washout, volatility-target and trend (CTA) funds have cut exposure; once realised volatility starts to fall
they must buy back mechanically over the next 1-2 weeks, and short sellers cover. A big, strong-closing up day just
after a 20-day low marks the switch from forced sellers to forced buyers (Zweig / Desmond thrust idea, index prices
only). Unlike the lab's dip rules this buys STRENGTH after the low, at the close of the thrust day.

## Rules (daily regular-hours bars, decided at the 15:59 close), long only
- Washout: some day j among the N sessions before today (i-N .. i-1) closed at the lowest close of its own 20
  sessions (c[j] = min of c[j-19..j]).
- Thrust day (today): ret >= z x sigma20 (sigma20 from the 20 returns before today) AND IBS >= 0.7.
- Buy 1 at today's close.
- Stop S1: exit at the first later close below the thrust day's low (no resting stop).
  Stop S2: resting stop at thrust low - 0.5 x ATR14 (ATR of the thrust day).
- Target (exit/risk grid, round-3 addendum): none, or a resting sell limit at entry + T x ATR14, T in {2, 3}.
- Time exit at the H-th close after entry.

## Grid (48 versions)
N {5, 10} x z {1.5, 2.0} x H {5, 10} x stop {S1, S2} x target {2 ATR, 3 ATR, none}.
Ordered settings for the robust score: N, z, H, target (2 < 3 < none). Categorical: stop.
Main version (gate rule): N 10, z 1.5, H 10, S2, no target.
Report only (1 extra trial, logged): the pick with "breadth" = the other index passes the same thrust test the same day.
Judged on pooled NQ + ES (few trades). Gate: Yahoo ^NDX / ^GSPC 1993-2012 (2000-03 and 2008 bear rallies are the test).

## Expected
6-10 trades a year per market, clustered in corrections; hold 3-10 days. Fully hand-placeable from Sydney (close
order at the NY close, stop rests). How it could fail: bear-market rallies throw many failed thrusts; too few trades;
"the market went up" (must beat the day-shift placebo and holding the index).

## Pass bar
../COMMON_RULES.md "Holds up".
