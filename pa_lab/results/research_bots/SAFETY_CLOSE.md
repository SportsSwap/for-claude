# Safety close added to the older day-trade scripts (28 Dec 2026)
Asked for by the user, for the older day trades on the testing page, as long as it does not change the strategies.
Scripts: #7 noise area, #28 15-min range, #36 noise area on narrow days, #39 gap-and-go, #41 dip-day limit, #43 opening
drive, #49 dip-day OCO, #52 quad-witching, #70 close momentum. Not touched: #47 (already had one), #50 (leaves at 03:00, has a
late exit), the ones meant to hold a night (#35, #37, #46), swing scripts, and everything in pa_lab/tradingview.

What it does: when the normal closing candle does not come, it closes on the exchange's own last regular candle, or at the
latest on the first candle after the session or of a later day. #7, #28 and #36 also open nothing new after an early close;
#41 and #49 also cancel unfilled orders then.

Check (old and new script text, same candles, home-made Pine reader, 5-minute, Mar - Dec 2024; NOT TradingView):
- Normal days: every trade identical on extended and regular hours. #7 103/112 trades, #28 167/166, #36 4, #39 9, #41 19, #43 48,
  #49 41, #70 125 (#41/#49 also on QQQ), #52 8 expiry days 2022-2024.
- Half days: the old #7 and #28 held trades past the 13:00 close (3 and 1-2 times in those 10 months, up to two days);
  the new ones close at 13:00. Those trades and the ones right after them are the only differences.
- Made-up surprise closes at 14:10: 0 held overnight when TradingView marks the close; otherwise out by the next first candle.
- #52 on 15-minute candles never found its 15:55 exit and could run for weeks (June 2023: 4 weeks). It now leaves at 16:00.
  Use 1 or 5 minutes.
- #36 had only 4 trades, #39 9 and #52 8, so their checks are thinner.
Known limit, not changed: #41 and #49 need extended hours on futures; on regular hours they make no trades.
