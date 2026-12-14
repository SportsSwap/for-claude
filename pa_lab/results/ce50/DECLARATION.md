# "CE50" opening-range strategy (ticker_trading.y reel, "59% a year for 10 years") - declared 2026-12-14,
# before any data is looked at

## The video's rules (transcribed from the reel the user sent)
1. Mark the high and the low from 08:30 to 09:30 New York time; split that range in half (the 50% line, "CE50").
2. After the 09:30 open, if the first 3-minute candle (09:30-09:33) closes above the middle, buy; below it, sell.
3. Stop on the other side of the range. Trail it behind every swing on the 15-minute chart until 16:00.
4. The one filter that "held up" (of 10 the video tried): only trade when that first candle closes OUTSIDE the
   range (above the range high to buy, below the range low to sell). Candles that close past the middle but still
   inside the range: 28.3% winners, +0.02R a trade in the video.
Video's own numbers (its tests, NQ 1-minute, Jan 2016 - Aug 2026, 1 point cost each side): unfiltered about 17% a
year at 1% risk, every year green but 2017; filtered: 1,218 trades, 39.2% winners, +0.15R a trade, profit factor
1.28, deepest drawdown 28R; 18 versions (range start 8:00/8:30/9:00 x trail/hold x out 15:00/15:30/16:00) all
positive; 2016-2022 and 2023-2026 both positive (+0.14R); 1,000 trade-order reshuffles; t = 3.13 on the trades,
p = 0.17% (with a Bonferroni allowance for the 10 filters).

## How the lab defines it (exact)
- Bars: 1-minute CFD bars (Nasdaq-100 = NQ, S&P 500 = ES), New York time. A day needs bars in the range window
  and at 09:32; otherwise no trade.
- Range: high and low of the 1-minute bars from range start to 09:29 inclusive (the bar that closes at 09:30).
  Middle = (high + low) / 2.
- Signal candle: the 3-minute candle 09:30-09:32 (its close = the 09:32 bar's close). Close > middle: buy; close
  < middle: sell; exactly equal: no trade. Entry at that close (09:33).
- Filter "outside" (the video's): buy only if the close > range high; sell only if the close < range low.
  A close exactly ON the range high/low ("stops on the line") counts as INSIDE (no trade under the filter).
- Stop: range low for a buy, range high for a sell (minus/plus one tick). Risk R = entry - stop (buy).
- Trail (the "trail" versions): 15-minute bars from 09:30 (09:30-09:44, ...). A swing low is a 15-minute bar whose
  low is below the low of the bar before and the bar after; it is known when the bar after closes. Each new swing
  low above the current stop moves the stop to one tick under it (buys; sells mirror with swing highs).
  "Hold" versions keep the first stop.
- Exits: stop (filled at the stop, or at the bar's open if it opens through it), else at the close of the exit
  time's minute (15:00, 15:30 or 16:00). One trade a day.
- Costs: 0.005% a round trip (and 0.02% as a stress test); results in R and in % of price.

## Versions
Range start [08:00, 08:30, 09:00] x stop [trail, hold] x out [15:00, 15:30, 16:00] x filter [none, outside]
= 36 per market. The video's own pick (08:30, trail, 16:00, outside) is reported as THE version; the grid shows
whether its neighbours agree. Nothing is picked from the later periods.

## Tests (the lab's standard checks, CLAUDE.md, all of them)
Periods p1 = Dec 2012 - Sep 2021, p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 6 Nov 2026 (also shown: 2016-2022 vs
2023-2026, the video's split). Per year. The filtered-out trades shown separately: inside closes, and inside closes
whose candle poked outside with its wick but closed back inside ("stopped on the line"). Trade-order reshuffle
(10,000) for the drawdown range. t-test on the R per trade with a Bonferroni allowance (10 filters, as the video,
and x36 versions). Slot-shuffle (round 7's market-structure null) over the video's pick and its 'none' twin.
Random-walk check of the simulator (no edge must come out). Cost stress. Days after 6 Nov 2026 are not read now;
they are kept as a fresh holdout.
It "holds up" if the video's pick has Sharpe >= 0.5 and is positive in p2 and p3, positive after 0.02% costs, and
the shuffle p <= 0.05.
