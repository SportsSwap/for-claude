# Idea 13 - ASX closing-auction flush, one night, optional MES hedge (C-D4; declared 2026-12-24, before any data)

Shared rules: ../COMMON_DECLARATION.md.

**Why it might work:** the ASX 16:10 closing auction concentrates index-fund, super-fund and margin selling; a close
near the day's low is the ASX's own forced-seller close (the lab's IBS mechanism). The ASX's night IS the US session,
so an unhedged hold is mostly US beta; a beta-matched short MES leaves the ASX's own snap-back.
**How it could fail:** two legs of cost eat a small residual; the beta is unstable in crises; an ASX weak close may
be local news (banks, miners after China data) that keeps going.

## Rules (ASX day d)
- Needed window: the day session from its first bar to 16:25 has bars in >= 80% of its minutes; the next ASX day
  exists (no hole between) and has a price at the exit time.
- Signal at 16:25 Sydney: IBS_d = (P(16:25) - L) / (H - L), H and L over the day-session bars before 16:25;
  need IBS_d < q AND P(16:25) < C(d-1) (down on the day).
- Gate: off, or "stretch on": ^AXVI last close dated before d >= 1.05 x the mean of its last 10 closes dated before d
  (if ^AXVI has no close in the 7 days before d, ^VIX is used the same way, closes dated before d; the count of
  fallback days is reported).
- Entry: buy SPI at P(16:25).
- Hedge off / on. On: at the same minute sell beta x (SPI notional / ES notional) of MES at the ES price at 16:25
  Sydney, beta = OLS slope of the SPI log return P(16:25, d') -> P(10:15, next ASX day) on the ES log return over the
  same two instants, over the prior 250 such windows that ended before d (needs >= 100), clipped to [0.3, 1.2].
  (Notional-matched, fractional MES; FX is ignored for the hedge P&L over one night. 1 AP ~ 4-6 MES, 1 mini ~ 1 MES.)
- Exit (both legs together): X1 next ASX day P(10:15); X2 next ASX day P(12:00); X3 next ASX day P(16:25).
  A hole (> 120 h) before the exit -> out at the last close before it.
- No stop (as the card).
- Grid q {0.15, 0.25} x exit {X1, X2, X3} x hedge {off, on} x gate {off, on} = 24; neighbour axes in that order.

## Costs
- AP 2.24 points; hedged: + beta x 0.75 / ES price (as % of ES notional, per matched MES notional). Mini 3.2 points.
  Bad fills: +2 SPI points a side, +0.5 ES point a side. 0.005% / 0.02% applied per leg.

## Extra reports
- Hedged vs unhedged by period; share of the unhedged P&L explained by the ES window return (regression).
- Unconditional baseline: buy every ASX day at P(16:25), out at X1/X2/X3 (report only, 3 rows, counted).
- Placed from Sydney: by hand, buy the SPI (and sell MES on Globex) at 16:25 Sydney, exit at 10:15 / 12:00 / 16:25
  the next ASX day.

## Pick and tests
Pick on p1 (robust, >= 20 p1 trades) among the 24; random-day placebo family-wise over 27 versions (24 + 3 baseline);
random walk; t-test; MC; deflated Sharpe; strict vs TradingView-way (no limits/targets here, so the two are the same:
said so).

## Addendum 2026-12-24 (after the runs; no rule changed)
- Hedged versions also drop the few signal days without an ES price at entry or exit, so they have slightly fewer
  trades than their unhedged twins (e.g. p1 249 vs 275). Every version needs the 250-day beta (>= 100 windows), so
  2013 has almost no trades.
