# Wickless candle entry model (video: bard.fx, "88%+ winrate entry model") - declared 2026-12-04, before looking
Video (AUD/CHF, 15 min, indicator "xGhost Wickless Candles"):
  bearish trend: a bearish candle with NO TOP WICK (open = high). Mark its open. When price comes back
  up and taps it, SELL. Bullish trend: a bullish candle with NO BOTTOM WICK (open = low); when price comes
  back down and taps it, BUY. "Stop loss at the most recent high with breathing room. Keep it at roughly
  one to one." Claims close to 90% win rate. The trend is not defined; no stop size; no expiry.
Tested as (lab data: Nasdaq-100 = QQQ/NQ/MNQ, S&P 500 = SPY/ES/MES; 1-minute CFD bars rounded to the
0.25 futures tick, so "no wick" means open = high (or low) exactly on a 0.25 grid):
  Charts: 1 hour, 2 hours, 4 hours, 1 day, two kinds:
    "futures": nearly 24-hour bars like MNQ1!/ES1! (session from 18:00 New York), 2019-Nov 2026 only
               (night data is complete from 2019); periods 2019-Sep 2021 / 2022-Jul 2024 / Aug 2024-Nov 2026.
    "stock":   regular-hours bars like QQQ/SPY (09:30-16:00, bars from 09:30), 2013-Nov 2026;
               periods 2013-Sep 2021 / 2022-Jul 2024 / Aug 2024-Nov 2026. Positions are held overnight
               (gaps are filled at the next open).
  Entry: a limit order at the wickless candle's open, live from the next bar; filled when a 1-minute bar
    reaches it (at the open of that minute if it gaps through). One trade at a time.
  Stops and targets checked minute by minute (stop first when both fall in the same minute; the stop is
    also checked in the entry minute, the target from the next minute). Gaps fill at the open.
  Max hold 100 chart bars (then out at the close). Costs 0.005% a round trip (MNQ-like); also shown at 0.02%.
Settings searched (the video leaves these open):
  trend: none (control) / close vs 200 EMA / 50 EMA vs 200 EMA / 20 EMA vs 50 EMA, at the signal candle;
  many candles at once: "newest" (a new candle replaces the waiting one) / "first" (ignore new ones while
    one waits) / "skip clusters" (2+ same-direction wickless candles within 3 bars cancel them all);
  stop: most recent high/low of the last 5 / 10 / 20 bars + 0.1 ATR room (at least 0.25 ATR), or
    0.5 / 1 / 1.5 / 2 / 3 x ATR(14) from the entry;
  target: 1 / 1.5 / 2 x the stop distance;  the level waits 10 or 50 bars, then is dropped.
"Video default": 200 EMA trend, newest, swing-10 stop, 1:1, waits 50 bars.
Per market, chart kind and timeframe the best is picked on the FIRST period's Sharpe only; it holds up if it
makes money with Sharpe >= 0.5 in both later periods. 9,216 versions: some will look good by luck.

Addendum 2026-12-04 (before looking; the user saw wickless candles that ran away without a retest):
"Enter at the close" variant: buy (sell) at the close of the wickless candle itself, in the trend's
direction, instead of waiting for the tap. Stop: recent low/high of the last 5/10/20 bars including the
candle, + 0.1 ATR room (at least 0.25 ATR), or 0.5-3 x ATR; target 1/1.5/2 x risk; max hold 100 bars;
one trade at a time (new candles ignored while in a trade). Same markets, charts, trends, costs and
judging rule (best on the first period's Sharpe; holds if Sharpe >= 0.5 and positive in both later ones).
Also counted: how often a wickless candle's level gets tapped at all within 10 / 50 bars.

Addendum 2 (2026-12-04, before looking; the user saw it work best on 1/5-minute and 1-hour charts and
asked for other profit:loss ratios, e.g. 3:1, with smaller losses allowed):
Charts: 1, 5, 15 minutes and 1 hour (futures-style 24h bars 2019-2026, stock-style regular hours 2013-2026).
The video's other choices fixed: wait for the tap, 200 EMA trend, newest replaces, a level waits 50 bars.
Stops (smaller ones added): 0.1 / 0.25 / 0.5 / 1 x ATR(14) from the entry, or the recent low/high of the
last 3 / 5 / 10 bars + 0.1 ATR (at least 0.25 ATR). Profit:loss 1, 1.5, 2, 2.5, 3, 4, 5 : 1.
Max hold 100 bars. Costs 0.005% a round trip (also 0.02%). 7 x 7 = 49 versions per chart, market and kind
(784 in all). Picked on the first period's Sharpe; holds if positive with Sharpe >= 0.5 in both later ones.

Addendum 3 (2026-12-04, written after seeing the 1m-1h ratio results, at the user's request): the same 49
versions also on 4-hour and 1-day charts (same rules, same judging). Results in rr_results_4h1D.csv.
