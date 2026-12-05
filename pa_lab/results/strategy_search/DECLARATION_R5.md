# Round 5: indicator strategies, day trading and swing trading (declared 2026-12-05, before running anything below)

Asked for by the user: "trading with indicators ... actual day trading / swing trading". Rounds 1-4 used simple
always-in or close-to-close rules. Round 5 trades popular indicators the way traders use them: an indicator
signal at a bar's close, a stop loss and a target, one trade at a time.

Markets/data/periods/costs as rounds 1-4 (Nasdaq-100 and S&P 500; stock-style regular hours from 2013-05-23,
futures-style 24h from 2019; period 1 to 2021-09, period 2 to 2024-07, period 3 Aug 2024-Nov 2026; 0.005% and
0.02% a round trip).

## Charts
DAY TRADING: stock-hours 5m and 15m. Entries on bars closing 09:35-15:00 ET; out by the close (15:55 on 5m,
16:00 on 15m); never held overnight.
SWING TRADING: futures 1h, 4h, 1D; stock-hours 1h, 1D. Held overnight; out after 100 bars at most.

## Indicator signals (all at a bar's close; S = the mirror image)
I1 MACD: MACD line crosses its signal line; settings [12/26/9, 8/21/5]; [anywhere, only below zero for buys (above for sells)].
I2 Supertrend flips up: ATR 10 x [2, 3, 4].
I3 Stochastic 14/3/3: %K crosses above %D while %K below [20, 30] (sells: above 80 / 70).
I4 DMI/ADX 14: +DI crosses above -DI while ADX above [20, 25].
I5 Squeeze (TTM-style): Bollinger 20/2 inside Keltner 20 x [1.5, 2.0] ATR, then releases; direction = sign of
   close minus the average of the 20-bar Donchian middle and SMA 20.
I6 Parabolic SAR flips up: [0.02/0.2, 0.01/0.1].
I7 Heikin Ashi: first green HA candle after [1, 2] red ones.
I8 Ichimoku 9/26/52: Tenkan crosses above Kijun; [no cloud filter, close above the cloud].
I9 CCI 20: [crosses back above -100 (reversal), crosses above +100 (breakout)].
I10 Keltner breakout: close above EMA 20 + [1.5, 2.0, 2.5] x ATR 20.
I11 Hull MA [20, 55]: slope turns up.
I12 Williams %R 14: crosses back above [-80, -90].
(VWAP is left out: the bars carry no real volume, and EMA9+VWAP was already tested and failed.)

## Shared settings (every indicator)
Trend filter [none, close above EMA 200 for buys / below for sells]; direction [buys only, buys and sells];
stop = ATR 14 x [1, 1.5, 2, 3] from the entry; target = [1, 1.5, 2, 3] x the stop distance, or [none: exit on the
opposite signal]. Stop checked before target inside a bar (cautious); gaps fill at the open.
About 13 x 7 charts x 2 markets = 168 picks, ~35,000 versions.

## Judging (same as before)
Pick per indicator x market x chart on PERIOD 1 only by the robust score (own Sharpe averaged with its grid
neighbours). Holds up: positive with Sharpe >= 0.5 in periods 2 and 3. Long-only picks must also beat
buy-and-hold's Sharpe in periods 2 and 3. Then (a) the period-1 permutation test (200 shuffles, whole grid
re-run; inside each day for day trading), and (b) the round-4 test on the frozen rule over periods 2+3
(5,000 shuffles), Bonferroni over the number of candidates. Survivor = passes (b) at the Bonferroni level.
