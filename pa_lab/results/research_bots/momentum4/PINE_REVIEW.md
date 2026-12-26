# Review of the 16 momentum scripts (M01-M15 and the 15-minute momentum cross), 2026-12-26

**None of these scripts has been compiled.** There is no TradingView compiler in the lab. The first real proof is pasting
each one into the Pine Editor.

## What was checked, and how strong it is
- Read line by line against DECLARATION.md, for Pine v6 types, `na` handling, history look-back and order behaviour.
- A free syntax parser (pynescript 0.3.0) accepts all 16. It checks grammar only, not types, argument names or limits.
- M01-M14: the actual script text was run bar by bar in a small home-made interpreter on Yahoo ^NDX daily bars 1996-2012
  (4,280 bars; for the 4-hour scripts the same bars were treated as 4-hour bars). Contracts and next-open fills are
  **identical to the lab's own functions on every bar**, for the default settings and (where there is one) for long and
  short. Largest exposure gap 0.003 (M09, early bars), otherwise under 0.000001. M09 and the 4-hour rules traded little
  on this data (4 to 30 fills), so for those the exposure match is the better evidence.
- M15 and the 15-minute cross: run on made-up intraday bars; every trade matched a separate Python calculation
  (60 and 67 fills). For the cross's "New York day only" option, only the times were checked (entries 09:45-15:45, all out by 16:00).
  Its optional ATR stop was read, not simulated.
- The interpreter follows my understanding of Pine. If TradingView behaves differently somewhere, it would not show it.
- Header numbers were compared by eye with RESULTS.md / report files: main Sharpes, dollars, worst drop, losing years, label. Not every
  secondary number was traced. Titles are 100-117 characters, with status and "UNTESTED - needs to be backtested".

## Settled questions
- **Arrays inside request.security: allowed.** TradingView's page for error RE10139 shows this pattern (a function that
  uses an array inside but returns only numbers) as the recommended one. Used by M01-M14.
- **Position changes 1 to 2 and 2 to 1:** strategy.order ignores the pyramiding setting (TradingView strategies page), and
  an opposite order reduces the position. So both really happen.
- **Look-ahead:** M01-M14 read the history symbol on the same timeframe with lookahead off. M15 and the cross read daily
  values with lookahead on plus a one-day offset, TradingView's documented way of getting yesterday's finished bar.

## Changes made to all or most scripts
| Change | Where | Why |
|---|---|---|
| Message box when there are no trades at all | all 16 | Says why: too few candles, wrong candle size, one share costs too much, or size never reached 0.5 contract |
| Starting capital 10,000 -> 50,000 | M01-M14 | Lab worst drops were $5,500-$13,300. A $10,000 account could go to or below zero, or nearly, and TradingView's % figures would mean little. Dollar results on futures do not change |
| Header lines: capital per symbol | all 16 | As asked. Amounts are rounded from rough contract values |
| Header lines: contract rolls | M01-M14 (the cross already had one) | Unadjusted roll jumps count as profit or loss |
| Header lines: how many candles TradingView loads | M05, M09, M11, M12, M15, cross | A 5-minute test may cover only about 18-72 trading days |
| Adding a value at the end of a sorted list now uses push | M01-M07, M11-M14 | The docs do not say whether insert works there; if not, the script would stop with an error early on |
| "Day ends about 16:15" corrected | all that said it | True only from 2018 (VERIFY_M06_M07.md) |

## Per script
| Script | Its own problems and fixes | Doubts left |
|---|---|---|
| M01 EWMAC | Weekly/monthly charts used 252 bars a year, so size came out less than half; now 52 / 12 | None special |
| M02 Breakout | Shared fixes only | Average uses all past bars: history from 2019 only gives 94% of the lab's contracts |
| M03 t-stat | Candles under about 18 minutes needed a window longer than 5,000 bars; now a message | Two loops per bar: slow on 4-hour charts with scale 2, could time out on a small plan |
| M04 Dynamic speed | Weekly/monthly fix; "not ready" looked like "zero size", now separate; missing losing year 2015 (-$120) added | None special |
| M05 Straddle | Weekly/monthly fix | Needs 1,000 four-hour candles before its first trade |
| M06 Cubic | Header now says the lead over holding is not proven and is mostly 2022 | History from 1999 matches 97% of days, from 2019 only 89% |
| M07 AHL sigmoid | Weekly/monthly fix; same "not ready" fix; same "not proven" text | None special |
| M08 New high | On MNQ it read MNQ's short history; Auto now reads NQ1! (ES1! for MES), as the other rules do | TradingView's percentile method may differ a hair |
| M09 Clenow | Same history fix | Same; its regression functions were not checked against TradingView |
| M10 Trend Intensity | Same history fix | Same percentile doubt |
| M11 KAMA | Shared fixes only | None special |
| M12 52-week high | Shared fixes only | None special |
| M13 Quality | Shared fixes only | Needs about 2,020 daily candles, so it depends on NQ1! history being read |
| M14 Trend Core | Weekly/monthly fix; candles under about 36 minutes now give a message; exact-tie rounding fixed (shorts only) | Heaviest script; needs 1,008 candles before its first trade |
| M15 Close momentum | An exact tie at volatility rank 1/3 or 2/3 could trade when the lab did not; fixed. In the made-up test this removed 2 of 32 trades | Needs a candle closing at 15:30 and at 16:00; otherwise the message shows |
| 15-minute cross | Shared fixes only | On a free plan about 54 trading days load, roughly 9 trades |

## Still unproven without TradingView, most important first
1. Whether each script compiles: types, argument names, script size.
2. Whether reading NQ1! from an MNQ1! chart brings in candles from before the chart's first one. I found no clear
   statement in the docs. If not, the start is later. If MNQ1! shows the "not enough candles" message, use NQ1!.
3. How TradingView behaves if equity falls below zero with margin 0. Not documented clearly; the higher capital avoids it.
4. Speed limits for M14, M03 and M13 on charts with many candles.
5. Live only: at a candle's close, NQ1! may finish a moment after MNQ1!, so a live signal could differ from history.

## Note for later
- The lab's CFD prices and an unadjusted MNQ1! chart both leave out the cost of carrying futures from quarter to quarter.
  A back-adjusted chart includes it, so long holds will probably show less profit on TradingView than in the lab, and so
  will buy-and-hold MNQ. This was not measured.
- M02, M03 and M06 were written by scripts/research_bots/momentum4/mom4e_make_pine.py. Running it again would overwrite
  these fixes.
