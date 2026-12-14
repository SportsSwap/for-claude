# "2 breaks, 1 tap" (tradingnoir video, "+224R in 5 weeks") - declared 2026-12-13, before any data is looked at

The video's rules (transcribed):
1. Bias: on a bigger chart (the 4-hour) find a fair value gap; GEX data shows where big players are positioned.
   "If both point up, we only look for buys."
2. Zoom in (3-minute in the video), wait for a break of structure: price breaks above the last high it made.
3. Do not buy yet: wait for price to dip back into the area that caused the break ("mitigation").
4. Then wait for it to break the next high. "2 breaks, 1 tap. That's your entry."
5. Stop and target are drawn on its chart (stop under the mitigation area; targets 2-2.5x the risk).
Its headline numbers (+224R, 8,200 pips, 265 trades, 51.7% winners, 23 of 28 days green) are measured "at the
highest target each trade reached", i.e. the best point price reached, not a real exit, over 5 weeks of gold.
That is hindsight; the lab uses real exits (stop, target, end of the session).

## How the lab defines it (bullish; sells are the mirror image)
Swing high/low: a bar whose high (low) is the highest (lowest) of N bars each side, known N bars later.
BOS 1: a close above the last swing high. The leg that broke it starts at its lowest low since that swing high;
  the "area that caused the break" = the last down-close candle at or before that low (its low to its high),
  or [the leg low, the leg low + 25% of the leg] if there is no down candle within 10 bars.
The high after BOS 1 is tracked until price comes back into the area (mitigation). A close below the area cancels.
BOS 2: after mitigation, a close above that high -> BUY at the close.
Stop: below the lower of the area's low and the mitigation low, minus 0.1 x ATR(14). Target: R x the risk.
A setup that has not entered within 200 bars of BOS 1 is dropped. One trade at a time.
Bias (the GEX part is left out: the lab has no GEX history): [none; the direction of the most recent 4-hour fair
value gap; 4-hour close vs its 50 EMA].

## Grid ("tweak for the best results", done honestly)
N [2, 3, 5]; R [1, 1.5, 2, 2.5, 3]; bias [none, 4h FVG, 4h EMA50]; hours [all; 03:00-12:00 New York (London + New
York mornings, as in the video's chart times)]; chart [1m, 3m, 5m]. Day trades: out at 16:55 New York.
Markets: Nasdaq-100 and S&P 500 (the lab's data), and gold (XAUUSD) once downloaded.
Costs: 0.005% a round trip (also 0.02%).
Pick on period 1 only by the robust score; holds up if Sharpe >= 0.5 and positive in periods 2 and 3; then the
family-wise slot-shuffle test (round 7's method) over every pick. Also shown: the video's own way of counting
(best point reached per trade, in R) next to the real exits, so the gap is visible.

Addendum (2026-12-13, at the user's request, before any data was looked at): run every chart from 1 minute up to
4 hours: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h. The direction still comes from the 4-hour chart for all of them (on the
4-hour chart itself that means its own previous fair value gap). Same grid, picking and tests; each chart is its own
pick, so the family-wise shuffle test covers all of them (8 charts x 3 markets = 24 picks).

Preliminary look (2026-12-13, NOT the declared test): while the long minute history downloads, the video's settings
(swing 3, target 2R, 4h fair value gap direction, all hours) were run on Yahoo's recent futures bars (5-minute: last
60 days; 1-hour: last 2.4 years) for NQ, ES and gold, charts 5m-4h: preliminary_yahoo.csv. Small samples (3-44
trades), so nothing is judged from it; it mainly shows the gap between real exits and the video's way of counting.

Addendum 2 (2026-12-14, at the user's request "try different ratios and stuff to find the best risk to reward",
written before the long minute history is looked at; only the Yahoo preliminary look above has been seen):
the grid gets wider, and everything else (picking on period 1 by the robust score, the holds rule, the family-wise
shuffle test over all 24 picks) stays the same.
- Target R: [1, 1.5, 2, 2.5, 3, 4] (4 added).
- Stop: [zone (as above: under the lower of the area's low and the tap low); tap (under the tap low only, a
  tighter stop)], each minus 0.1 x ATR(14).
- Break-even: [off; on (once price has gone 1R in the trade's favour, the stop moves to the entry price from the
  next bar)].
So 3 x 6 x 3 x 2 x 2 x 2 = 432 versions per chart and market. Periods: p1 = Dec 2012 - Sep 2021 (gold: from 2013),
p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 6 Nov 2026, as in the lab's other rounds. Days after 6 Nov 2026 are
not read. The shuffle test uses 300 shuffles (not 1000) to fit the time; p-values are then in steps of 1/301.
Gold dropped (2026-12-14, the user: "don't need the gold one"), before any long data was looked at: the test is
Nasdaq-100 and S&P 500 only, 8 charts x 2 markets = 16 picks in the family-wise shuffle test.
