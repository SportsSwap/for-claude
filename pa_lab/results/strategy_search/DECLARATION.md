# Strategy search, round 1 (declared 2026-12-05, before any result is looked at)

Asked for by the user after a video ("How to find trading strategies"): try many strategy ideas on
stock-index markets (no crypto), keep only what survives. The video's filters are used: fees and
slippage in, a "robust zone" instead of one lucky setting, and a permutation test (shuffled prices
must not do as well). On top, the lab's usual out-of-sample rule.

## Markets and bars
Nasdaq-100 (NQ / QQQ / MNQ) and S&P 500 (ES / SPY / MES), Dukascopy CFD minutes, prices on the 0.25 tick.
- "fut": 24-hour bars, trading day starts 18:00 ET, 2019-01 .. 2026-11. Charts 15m, 1h, 4h, 1D.
- "stock": regular hours 09:30-16:00 ET, 2013-01 .. 2026-11. Charts 5m (intraday families only), 15m, 1h, 1D.
  Holding past 16:00 earns the overnight gap.

## Periods
Period 1 = start .. 2021-09-30 (fut: 2019-01 .. 2021-09; stock: 2013-01 .. 2021-09); period 2 = 2021-10 .. 2024-07;
period 3 = 2024-08 .. 2026-11 (the sealed window, logged unlock LAB_UNLOCK=final_test).

## Engine
Signals use data up to a bar's close and are filled at that close (like process_orders_on_close).
Position -1/0/+1. Costs 0.005% of price per round trip (0.0025% each side), also shown at 0.02%.
Daily P&L in % of price, Sharpe on every trading day (zero days count), annualised with sqrt(252).

## Families (grid in brackets; "mode" = long only or long/short)
F1 EMA cross: fast [5,10,20,30,50] x slow [50,100,150,200,300] (fast < slow) x mode.
F2 Donchian breakout: enter on close above the N-bar high (below the N-bar low), exit on close below the
   M-bar low (above the M-bar high). N [10,20,40,60,100] x M [5,10,20,40] (M < N) x mode.
F3 Time-series momentum: position = sign of the return over L bars. L [10,20,50,100,200] x mode.
F4 RSI pullback: RSI(p) below x -> buy, exit when RSI above y (shorts mirrored at 100-x / 100-y).
   p [2,3,5,14] x x [5,10,20,30] x y [50,70] x 200-SMA trend filter [off, on] x mode.
F5 Bollinger fade: z = (close - SMA n)/stdev n; z < -k buy, z > k sell (if short allowed), exit when z crosses 0.
   n [10,20,50] x k [1,1.5,2,2.5] x mode.
F6 Bollinger breakout: z > k buy, z < -k sell, exit when z crosses 0. Same grid.
F7 Opening range breakout (stock 5m, flat at 15:55): range = first R minutes, R [5,15,30,60]; enter at the first
   5m close beyond it until 12:00, one trade a day; stop at the other side of the range [on, off]; mode.
F8 Intraday momentum (stock 5m): the return from the previous close to 10:00 (or 10:30) sets the direction held
   over the last 30 or 60 minutes (exit 16:00 close). first [10:00, 10:30] x last [30, 60] x mode.
F9 Calendar (stock 1D): overnight hold (close -> next open) [always, after a down day, after an up day];
   turn of month long: last N trading days + first M [N 1,2,3 x M 1,3,5]; long only.
F10 Gap (stock 5m): at 09:35 if |open gap| > g x ATR(14 days), g [0.25,0.5,1], fade it or follow it
    [fade, follow]; exit at the gap fill (fade) / 15:55, or after T minutes T [60,180,385].
F11 Pairs NQ vs ES: spread = log NQ - b x log ES (b from a rolling 250-bar regression), z over n
    [20,50,100] bars, enter |z| > k [1.5,2,2.5], exit z crosses 0; costs on both legs. fut and stock, 1h and 1D.

## Picking and judging
For each family x market x kind x chart the version is picked on PERIOD 1 ONLY, by the "robust score": the
mean of its period-1 Sharpe and the period-1 Sharpes of its grid neighbours (one step away in one setting).
It HOLDS UP if positive with Sharpe >= 0.5 in both period 2 and period 3 at 0.005% costs.
For each version that holds up: permutation test on period 1, 200 shuffles: bars are shuffled (inside each day for
the intraday families, across the period otherwise), prices rebuilt, the WHOLE grid search re-run, and the best
robust score kept; p = share of shuffles at least as good as the real one. Survivor = holds up AND p <= 0.05.
Also shown: buy-and-hold Sharpe per period (a long-only version that holds up may just be riding the market), and
the time in the market.
About 95 picks are made, so a few will hold up by luck; the count is reported against that.

Fix (2026-12-05, after round 1's first run, applies to rounds 1-3): the free data has no bars from 2013-02-25 to
2013-05-22, so a position held across the hole earned three months in one bar. Stock-style bars now start on
2013-05-23; rounds 1 and 2 were re-run with this fix (rules unchanged). Shorter holes (about 40 single days
over 2013-2026) are left in.
