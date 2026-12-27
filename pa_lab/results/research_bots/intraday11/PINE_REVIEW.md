# Review of the 11 intraday scripts, 2026-12-28

**None of these scripts has been compiled.** There is no TradingView compiler in the lab. The first real proof is pasting each one
into the Pine Editor.

## What was checked, and how strong it is
- Read line by line against DECLARATION.md (the sender's-code addendum decides).
- A syntax parser accepts all 11. A small home-made checker found no unknown or out-of-block names, no wrong argument names in the
  main calls, no plots inside blocks and no history functions inside branches. It does not check types.
- The real script text was run candle by candle in the lab's home-made Pine reader, on the lab's own minutes (parts of June 2022 -
  Dec 2025), and compared with the lab's trades (table below). Unlike the authors' own runs, the extended-hours charts here held real night
  candles, plus made-up candles 100 points away after 16:00, so a sale after the close would show.
- Also run: 1, 2, 3, 5 and 15-minute charts, regular against extended hours, QQQ settings, the last candle of every day missing, an
  early close at 14:10 that no calendar lists, and the same prices moved to gold and ASX hours.
- The reader follows my understanding of Pine. If TradingView behaves differently somewhere, it would not show it.
- Header numbers: every result number in the headers was found in RESULTS.md or report.json (some rounded). Titles are 95-110
  characters with the label and "UNTESTED - needs to be backtested".

## The one serious problem: could hold overnight
All 11 scripts sell with "immediately = true" on the session's last candle, which fills at that candle's CLOSE, not at the next open. So
normal days and the listed 13:00 half days are flat at 16:00 / 13:00 on every candle size and on both kinds of chart. That part was right.

But M01, I16, I17, I01, I24, I21, I22 and I09 only knew the clock. If the day ended early and the calendar did not list it (ASX half days,
a sudden closure, a share from another country), or the last candle was missing, a chart without after-hours candles went from one day
straight into the next and the trade stayed open. In I24, I21, I09 and I01 it could then run through the whole next day.

| Chart without night candles, 14:10 close on every 3rd day | Old: held overnight | of which past the next morning's first candle | Fixed |
|---|---|---|---|
| I24 (50 trades) | 3 | 3 | 0 |
| I01 (38) | 8 | 8 | 0 |
| I21 (93) | 14 | 7 | 0 |
| I09 (22) | 7 | 6 | 0 |
| M01 (128) / I16 (192) / I17 (58) | 10 / 14 / 3 | 0 (closed on the first candle before the open) | 0 |

The fix (no rule, setting or lab number changed): also close on the exchange's own last regular candle (TradingView's
session.islastbar_regular) and on any candle of a later day. I11 and I18 already had the later-day check and got the first one.
I10 was left alone: Fed days are never half days and it has the later-day check.

**What cannot be fixed:** if the last candle is simply missing on a chart without after-hours candles, no script can know it in advance. It now
closes at the end of the next morning's first candle. Likewise if TradingView does not know about an early close. MNQ1!, NQ1!, QQQ
and SPY practically always have that candle; thinly traded shares may not.

## Other fixes
| Script | Fix |
|---|---|
| M01, I16, I17 | The "no candles before the open" message told people to use MNQ1!, which does not help if MNQ1! itself is set to regular hours. It now says: set Session to EXTENDED (futures: electronic hours, ETH, not RTH) |
| M01, I16, I21 | No new trade on the exchange's last regular candle (it would have filled the next morning) |
| I01, I18 | Unfilled stop orders from an earlier day are cancelled and never carried past the exchange's last candle |
| I01, I24, I21, I09 | A day without its 09:30 candle no longer uses an older day's open or range (no trade that day) |
| I22 | On candles bigger than 5 minutes it quietly traded a different rule; now it does not trade and says to use 1-minute candles |

## Match with the lab after the fixes
M01, I16, I21 and I22 got a last small edit after these runs; their final text was run again on 9 months (Oct 2024-Jun 2025 for I22): all
trades the same.

| Script | Lab pick | As sent | Notes |
|---|---|---|---|
| I24 | 199 of 199 (June 2022-Dec 2025) | 235 of 235 | Same day, side, entry and exit. Extended hours with real night candles: also all the same, so night candles do not leak into the averages. Entries only 09:45-10:00 |
| I17 | 261 of 261 | 136 of 136 | 1-minute chart: 113 of 113 |
| M01 | 196 of 196 | 208 of 208 | 1-minute chart: 114 of 114 |
| I16 | 353 of 353 | 353 of 353 | 1-minute chart: 191 of 191 |
| I01 | 171 of 171 | 182 of 182 | One entry differs, see below |
| I21 | 157 of 157 | 181 of 181 | |
| I09 | 30 of 30 | 56 of 56 | |
| I22 | 8 of 8 | 23 of 23 | Few trades, so weak evidence |
| I18 | 129 of 129 | 118 of 118 | One entry differs by 0.4 point |
| I11 | 170 of 170 | same version | On 5-minute candles it buys at 09:35, not 09:31, as its header says; on 1-minute candles 38 of 38 are the same |
| I10 | 29 of 29 | 29 of 29 | Its Fed dates 2013-2025 equal the lab's list |

- 3 Jul 2025: M01, I16, I17 and I11 trade that half day; the lab left it out because of one or two missing minutes.
- I01 on 10 Oct 2025: the lab's short filled at 24,990 because price jumped over the order inside a 5-minute candle; a 5-minute chart shows
  25,105, which is 115 points ($230) too good. Use a 1-minute chart or the bar magnifier for the stop-order scripts (I01, I18).

## Wrong chart: what the user sees (each one tested)
- M01, I16, I17, I22 on a regular-hours chart (futures or shares): no trades and a red box saying to turn on extended hours. No wrong trades.
- M01, I16, I17, I01 on 2, 3 or 15-minute charts: no trades, "use a 1-minute or 5-minute chart". I24, I21 on anything but 5 minutes: same idea.
- I09, I10, I11, I18 trade on 1 to 30-minute candles, as their headers say.
- Gold (moved prices): all found 08:20-13:30 and were out by 13:30. ASX shares: out by 16:00 Sydney (0 to 3 trades per
  script ran over on US half days, whose moved prices simply stop early). M01, I16 and I17 cannot trade on ASX
  and say so. SPI futures: entry times are right, but the close was not tested (the moved prices end at 16:20). This tests the clock only, not whether the rules work there.

## Settled by reading
- **Look-ahead:** none found. I10, I17 and I18 read yesterday's finished daily value (lookahead on plus a one-day offset, TradingView's
  documented way). I21, I22 and I09 read half-hour candles with lookahead off and only use finished days.
- **Clock changes:** all times are asked in New York (or Sydney) time, so summer and winter time shift by themselves.
- **Real fill price:** stops given as a distance (I24, I21, I09, I10, I01) are measured by TradingView from the fill. M01, I16 and I17 have a fixed
  stop; their target is re-set from the fill after the first candle, and during that first candle it is measured from the signal's close.
- **One trade a day**, and in I01 the first filled order cancels the other: seen in every normal run.

## Still unproven without TradingView, most important first
1. Whether each script compiles.
2. Whether TradingView marks the last regular candle correctly on early closes. If not, the later-day check still ends the trade the next morning.
3. MNQ1! contract rolls: no trade sits over a roll, but I24's and I21's 5-minute averages run across the night, so the price jump on a roll day
   (about 4 days a year) enters them. The lab's prices have no such jump. A back-adjusted chart avoids it.
4. TradingView's daily candle for futures may end later than 16:00, so I17 "As sent" (200-day average), I10 and I18 can differ on a few days.
5. Live trading: the closing order goes out AT 16:00. Futures still trade then; for shares the regular market has just closed, so a real order
   may fill in after-hours trading or not at all.

## Note for later
- The scripts were made by generators: scripts/research_bots/intraday11/i11a_pine.py (M01, I16, I17, I01), and in the scratchpad i11b/pine/make.py
  (I24, I21, I22, I09) and i11c/pine/build.py (I10, I11, I18). **Running them again would overwrite these fixes.**
- The checking programs are in the scratchpad folder i11rev (pr.py, sc.py, before.py, mkt.py, lint.py). Prices were read through the lab's logged
  unlock, to 31 Dec 2025; one early count of present minutes (no prices) read the testers' saved copy directly.
