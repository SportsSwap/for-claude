# The reel "VWAP vs gamma flip" (rules A and B) - FAILED. The script is here to look at, not to trade.
(tester gvA, 2 Jan 2027; rules and addenda gvA-1 to gvA-5 in ../DECLARATION.md; no test used anything from 2026; not run on TradingView)

**Is the reel's main claim true? No, not in a way you can trade.** Buying the low of the range on "brake" days (gamma above zero) made **0.0 points a
trade before costs** on the Nasdaq (2,487 trades; likely range -0.8 to +0.8). That is a coin flip, and MNQ costs 1.12 points. On "gas pedal" days it made
**-2.6 points** (260 trades; likely range -8.6 to +3.7). That leans the way the reel says, but the gap could easily be luck, and if you hold for 60 or 120
minutes instead of aiming for the range high it shrinks or turns round. So brake days are not good for buying the low, and gas days are not
a proven trap.

**Part B (sell the pullback to VWAP on gas days) lost as sent**: -$14 a trade on MNQ. It did worse on gas days than on other days, the opposite of the reel
(110 trades, so that gap may be luck).

| 1 contract, real costs, Dec 2012 - Dec 2025 | MNQ, real gamma | MNQ, stand-in (what the script trades) | MES, stand-in |
|---|---|---|---|
| **Script as sent (A + B)** | -$104 a year, -$7.19 a trade | **-$88 a year, -$7.08 a trade** | -$37 a year, -$1.24 a trade |
| of it A, buy the range low | $16 a year, 79 trades | $9 a year, 77 trades | -$25 a year, 269 trades |
| of it B, sell the VWAP pullback | -$120 a year, 110 trades | -$97 a year, 86 trades | -$12 a year, 106 trades |
| **Script with the lab picks** | $182 a year, $4.11 a trade | $273 a year, $5.90 a trade | -$54 a year, -$0.89 a trade |

Holding 1 MNQ the whole time: $3,382 a year, Sharpe 0.91, worst drop $11,785.

## The central claim in numbers (buy the range low, above VWAP, target the range high, last-60-minute range)
Points a trade BEFORE costs with the 95% range. Take off 1.12 (MNQ) or 0.75 (MES) for the result after costs.

| | Brake days | after cost | Gas days | after cost | Brake minus gas |
|---|---|---|---|---|---|
| MNQ, above / below zero | 0.0 (-0.8 to 0.8), 2,487 trades | -1.1 | -2.6 (-8.6 to 3.7), 260 | -3.7 | +2.6 (-3.6 to 8.6) |
| MNQ, top / bottom half | 0.0 (-1.0 to 1.0), 1,504 | -1.1 | -0.6 (-2.3 to 1.2), 1,243 | -1.7 | +0.6 (-1.4 to 2.6) |
| MNQ, top / bottom quarter | -0.5 (-1.7 to 0.6), 855 | -1.7 | -1.5 (-4.3 to 1.3), 662 | -2.6 | +1.0 (-2.0 to 4.0) |
| MES, above / below zero | 0.0 (-0.2 to 0.2), 2,246 | -0.8 | -0.8 (-2.2 to 0.6), 255 | -1.5 | +0.8 (-0.7 to 2.2) |
| MES, top / bottom half | 0.0 (-0.3 to 0.3), 1,303 | -0.8 | -0.2 (-0.6 to 0.2), 1,198 | -0.9 | +0.2 (-0.3 to 0.7) |
| MNQ with absorption on (as sent) | 2.5 (-1.5 to 6.7), 79 | +1.3 | -11.9, only 4 trades | -13.1 | too few trades to say |
| MES with absorption on (as sent) | 0.3 (-0.5 to 1.0), 278 | -0.5 | -2.8 (-11.2 to 4.3), 14 | -3.6 | +3.1 (-4.1 to 11.5) |

- **Over all 9 range and exit choices without absorption**, measured in % of price, brake days beat gas days in 5 of 9 (above / below zero), 3 of 9 (halves) and 1 of 9
  (quarters) on MNQ; 2, 1 and 3 of 9 on MES. The difference was never clearly in favour of the brake (0 of 54) and clearly against it 4 times.
- **"Above both" against "below both", the reel's exact words** (added after the first run, report only; no absorption): MNQ above both -0.1 points
  (-1.0 to 1.0, 1,725 trades), below both +0.2 (-6.2 to 7.0, 371 trades). MES 0.0 and -1.1 (-2.8 to 0.8). No clear trap.
- A gap of up to about 9 points a trade on below-zero days cannot be ruled out: there are few such days. But even then the brake side stays at zero.

## Does gamma help? The four controls (MNQ, whole span; "yes" needs all four on both yardsticks)
Each box: daily Sharpe, average result after costs in hundredths of a percent a trade, dollars a trade.

| | A as sent | A pick | B as sent | B pick |
|---|---|---|---|---|
| With gamma | 0.13, 1.0, $2.70 | 0.03, 0.4, $1.13 | -0.52, -9.0, -$14.29 | 0.32, 2.8, $4.52 |
| (1) all days | 0.00, 0.0, $1.31: beaten | -0.05, -0.6, -$0.22: beaten | -0.77, -2.1, -$3.19: NOT | 0.26, 1.2, $3.25: beaten |
| (2) opposite days | 4 trades: beaten | 4 trades: beaten | -0.57, -1.4, -$2.09: NOT | -0.02, -0.1, $2.26: beaten |
| (3) the same split by VIX | 0.07, 0.5, $1.99: beaten | -0.01, -0.1, $0.41: beaten | -0.72, -14.2, -$23.45: beaten | 0.10, 0.9, $1.84: beaten |
| (4) shuffled gamma labels (95% needed) | beats 93%: NOT | beats 87%: NOT | beats 0-17%: NOT | beats 78-88%: NOT |
| **Does gamma help?** | **No** | **No** | **No** | **No** |
| With the stand-in | No | No | No | No |
| MES, gamma / stand-in | No / yes, but still -$1.16 a trade | No / No | No / No | No / No |

Of all 72 versions, gamma passed all four in 2 (A, first hour, absorption on, 60 and 120 minutes: 34 trades in 13 years against ONE gas-day trade) and in 0 on MES.
One trade on the other side cannot show anything.

## The picks (picked on Dec 2012 - Sep 2021 only), real gamma
Strict count and TradingView way give the same Sharpe on MNQ here; on MES A as sent changes (TradingView way in brackets).

| | A as sent: sign, last 60 min, absorption, range high | A pick: same, out after 120 min | B as sent: sign, 0.5 ATR, day's low | B pick: lower half, 1 ATR, 120 min |
|---|---|---|---|---|
| p1 robust score (0.3 needed) | -0.22 | -0.04 | -0.63 | 0.08 |
| MNQ Sharpe p1 / p2 / p3 | -0.09 / 0.87 / -0.39 | 0.05 / -0.05 / 0.33 | -0.70 / -0.33 / -0.04 | 0.31 / 0.61 / -0.31 |
| MNQ with the stand-in | -0.17 / 0.87 / -0.84 | -0.02 / -0.05 / -0.84 | -0.64 / -0.21 / -0.14 | 0.15 / 0.81 / 0.33 |
| $ a year, $ a trade | $16, $2.70 | $7, $1.13 | -$120, -$14.29 | $174, $4.52 |
| Trades p1 / p2 / p3, a year | 72 / 5 / 2, 6 | 70 / 5 / 2, 6 | 60 / 48 / 2, 8 | 352 / 113 / 39, 39 |
| Held (median), win rate | 20 min, 56% | 65 min, 46% | 20 min, 40% | 93 min, 42% |
| Worst drop, worst month, losing streak | $263, -$95, 4 | $412, -$184, 6 | $2,218, -$442, 7 | $1,753, -$817, 11 |
| Sharpe at 2x cost / bad fills / 0.005% / 0.02% | -0.13 / -0.05 / 0.33 / 0.12 | -0.14 / -0.12 / 0.16 / 0.02 | -0.60 / -0.58 / -0.46 / -0.54 | 0.13 / 0.15 / 0.46 / 0.29 |
| Total without the best 1% | $32 | -$286 | -$2,074 | -$1,792 |
| MES Sharpe p1 / p2 / p3 | -0.73 / 0.27 / -0.42 (-0.55 / 0.27 / -0.42) | -0.55 / 0.05 / 0.87 | 0.13 / -1.00 / 0.84 | 0.01 / -0.09 / -0.33 |
| MES $ a year, trades | -$53, 278 | -$8, 277 | -$47, 125 | -$32, 480 |
| Luck: own 54 / 18 versions, all 81 | 0.81, 0.95 | 0.92, 1.00 | 0.99, 1.00 | 0.19, 0.62 |
| **Label** | **FAILED - first screen** | **FAILED - first screen** | **FAILED - first screen** | **FAILED - first screen** |

- Versions that made money after costs: A 16 of 54 in p1, 15 over the whole span, 3 in every period; B 5 of 18, 4, and 1. Before costs A 29 of 54 and B 7 of 18.
- Luck details: 1,000 shuffled markets (all 81: the 500 shared with tester gvB); t-test with the allowance for 81 tries p 1.00 for all; deflated Sharpe 0.02 or less.
  A as sent alone beats its own shuffles (p 0.006) only because random markets lose more to costs; $16 a year is still nothing.
- Random walk (4 made-up markets): A -0.07 and B 0.01 Sharpe before costs, -0.33 and -0.28 after. No false edge in the code.
- The script with the lab picks and the stand-in looks best ($273 a year), but $2,130 of its $3,568 in 13 years came from 2022 alone, without the best 1% of its
  trades it lost $1,588, and the same settings lost money on MES.

- Script per year, stand-in, 1 MNQ. As sent: 2013 -$41, 2014 $181, 2015 -$20, 2016 -$39, 2017 -$54, 2018 -$411, 2019 -$217, 2020 -$663, 2021 -$46, 2022 -$182, 2023 $198, 2024 $197, 2025 -$57. Lab picks: 2013 $25, 2014 $452, 2015 $106, 2016 $185, 2017 -$70, 2018 -$321, 2019 -$167, 2020 -$322, 2021 -$193, 2022 $2130, 2023 -$279, 2024 $640, 2025 $1396.
- Times in Sydney: signals 02:05-07:00 in summer, 00:05-05:00 in winter, flat by 08:00 / 06:00 (an hour between in the change-over weeks).

## The smaller questions (real gamma, brake days, points a trade before costs)
- **Absorption.** MNQ: signals with it +2.8 (-2.6 to 8.8, 51 trades), without it -0.1 (-0.9 to 0.8, 2,436). MES: +0.3 (147) against 0.0 (2,099). It leans the right way,
  but 51 trades prove nothing, and it is a guess from candles.
- **Above VWAP.** MNQ: above -0.1 (1,725), below -0.7 (3,443). MES: 0.0 and -0.3. A tiny lean the right way, smaller than the cost.
- **VWAP or a plain average of the day (TWAP)?** No real difference: A $2.70 against $4.20 a trade, B pick $4.52 against $1.98, B as sent -$14.29 against -$10.93.
- **Mirror short at the range high:** +1.6 points (-1.5 to 5.2, 48 trades) below VWAP; -2.0 (261 trades) with no VWAP condition. Nothing there.
- **"Keep hitting"** adds nothing for the 60-minute range (the candle that made the low always counts). Asking for two earlier touches: 39 trades, -$0.73 each.

## Any timeframe (addendum gvA-5): REPORT ONLY. Nothing is picked from this table; the 5-minute result stays the result
The script now runs on every chart from 1 minute up. Up to 30 minutes it is a day trade (flat by the close), above that a swing trade (held overnight, 24 candles at most). It counts
candles: "12 candles" is 1 hour on a 5-minute chart and 12 days on a daily chart. So each row below is really a different rule with the same shape.

MNQ, 1 contract, 1.12 points a round trip, Dec 2012 - 31 Dec 2025, stand-in gamma, filled the way TradingView does on that chart's candles. Each box: trades; Sharpe p1 / p2 / p3
(Dec 2012 - Sep 2021 / Oct 2021 - Jul 2024 / Aug 2024 - Dec 2025; "-" = no trades); dollars a year; dollars a trade; typical time held (median).

| Candle | As sent | Lab pick | As sent, absorption off |
|---|---|---|---|
| 1 min | 81.7 a year; -2.35 / 0.40 / 0.74; -$104; -$1.27; 5 min | 145.9 a year; -1.12 / -0.23 / -0.04; -$128; -$0.88; 15 min | 395.7 a year; -4.24 / -0.53 / 0.19; -$733; -$1.85; 3 min |
| 3 min | 25.1 a year; -0.85 / -0.06 / 0.18; -$85; -$3.39; 14 min | 68.9 a year; -0.77 / -0.30 / -1.42; -$467; -$6.78; 58 min | 304.7 a year; -2.36 / -0.91 / -0.43; -$746; -$2.45; 10 min |
| **5 min** (tested) | 12.5 a year; -0.66 / 0.10 / -0.28; -$88; -$7.08; 17 min | 46.3 a year; 0.15 / 0.77 / 0.29; $273; $5.90; 92 min | 200.1 a year; -1.55 / -0.33 / -1.27; -$517; -$2.58; 17 min |
| 15 min | 3.6 a year; -0.42 / 0.70 / -0.32; -$27; -$7.64; 37 min | 17.3 a year; 0.47 / 1.02 / -0.45; $349; $20.20; 2 h | 19.3 a year; -0.32 / 1.06 / -0.68; $33; $1.70; 52 min |
| 30 min | 7.3 a year; 0.56 / 0.58 / -0.10; $87; $11.85; 4 h | 12.5 a year; 0.79 / 1.18 / -0.50; $230; $18.46; 2 h | 40.9 a year; 0.50 / -0.43 / -0.34; $23; $0.57; 4 h |
| 45 min | 76.5 a year; -0.42 / 0.17 / 0.21; -$108; -$1.41; 112 min | 90.1 a year; -0.47 / 0.29 / 0.10; $93; $1.03; 18 h | 163.8 a year; -0.08 / 0.23 / 0.73; $249; $1.52; 112 min |
| 60 min | 61.2 a year; -0.39 / -0.62 / 0.26; -$343; -$5.60; 2 h | 67.7 a year; -0.26 / -0.53 / 0.27; -$348; -$5.15; 24 h | 128.3 a year; -0.15 / 0.36 / 0.78; $233; $1.81; 2 h |
| 2 h | 27.9 a year; -0.34 / -0.45 / 0.68; -$76; -$2.74; 15 h | 33.6 a year; -0.10 / 0.33 / 0.20; $149; $4.42; 2 days | 50.9 a year; -0.24 / 0.08 / 1.24; $345; $6.77; 11 h |
| 3 h | 19.1 a year; 0.41 / -0.42 / -0.54; -$37; -$1.96; 16 h | 24.2 a year; -0.03 / -0.09 / -0.28; $40; $1.66; 3 days | 34.4 a year; 0.52 / -0.09 / 0.14; $386; $11.21; 14 h |
| 4 h | 11.1 a year; 0.44 / -1.03 / -0.76; -$270; -$24.35; 18 h | 15.9 a year; 0.03 / -0.88 / -0.66; -$599; -$37.66; 4 days | 23.0 a year; 0.68 / -0.62 / 0.01; $241; $10.48; 18 h |
| 6 h | 8.0 a year; -0.10 / -0.03 / -0.01; $31; $3.80; 21 h | 10.9 a year; -0.40 / 0.08 / -0.54; -$182; -$16.66; 4 days | 17.2 a year; 0.69 / -0.79 / 0.76; $438; $25.43; 27 h |
| 8 h | 5.8 a year; 0.03 / -0.35 / 0.03; -$34; -$5.86; 27 h | 8.0 a year; -0.52 / -1.30 / 0.58; -$430; -$54.03; 4 days | 13.2 a year; 0.60 / -0.50 / 0.45; $342; $26.03; 40 h |
| 12 h | 4.7 a year; 0.26 / -0.10 / -0.93; -$169; -$35.67; 2 days | 6.0 a year; 0.28 / -0.54 / 0.43; $248; $41.58; 12 days | 11.1 a year; 0.69 / -0.39 / -0.34; $178; $16.05; 3 days |
| 1 day | 1.1 a year; 0.47 / 0.78 / -0.29; $131; $114; 2 days | 1.9 a year; -0.22 / 0.06 / 0.81; $278; $146; 25 days | 3.5 a year; 1.10 / 0.77 / 0.64; $1,059; $301; 5 days |
| 2 days | 0.6 a year; 0.03 / 0.59 / -1.43; -$248; -$405; 9 days | 0.8 a year; -0.81 / -0.82 / -1.16; -$913; -$1,085; 11 days | 1.9 a year; 0.48 / 0.17 / -1.11; $136; $71.24; 10 days |
| 3 days | 0.4 a year; -0.15 / 0.35 / -; $78; $203; 2 days | 0.6 a year; -0.63 / 0.44 / -; $217; $356; 24 days | 1.3 a year; 0.05 / -0.32 / -0.83; -$241; -$185; 11 days |

- **No timeframe rescues the rule.** As sent it lost money on 12 of 16 timeframes, the lab pick on 7 of 16, absorption off on 4 of 16. Only 2 of the 48 boxes made money in all three periods: the
  5-minute lab pick and the daily chart with absorption off.
- **The daily chart with absorption off looks best ($1,059 a year, worst drop $1,400), but do not trust it yet:** 46 trades in 13 years (28 / 12 / 6 per period), 38 of them buys of a dip in
  a market that mostly rose, and it is the best of 48 tries. Holding 1 MNQ made $3,382 a year (Sharpe 0.91). It would need its own declared test first.
- 1 and 3 minutes: the cost (1.12 points) eats small targets. 2 and 3 days: 5 to 25 trades in 13 years, which says nothing.
- Stricter fills (minute by minute, stop first, target traded through) change no box by more than $28 a year and turn no box from gain to loss (anytf.csv has both).
- Limits of the table: absorption uses the lab's count of price updates, not real volume (see below). In 2015-2017 the lab's data has only about 14 of 23 hours a day, so swing candles of
  those years are not quite TradingView's. The cost of rolling to the next futures contract is left out. Swing profit is booked on the exit day.
- Candles are built as TradingView's help page "How bars are built" says: counted from the session open (18:00 New York on MNQ1!), the last one cut at 17:00, so 4-hour candles start at 18, 22,
  02, 06, 10 and 14; 2 and 3-day candles count from the year's first trading day.
- **How the any-timeframe script was checked** (home-made Pine reader, NOT TradingView). On 5 minutes the new script makes exactly the same trades as the one before it: MNQ 2018-2025 as sent 94,
  lab pick 370, absorption off 1,619; MES June 2021-2025 as sent 153, lab pick 298; also with missing candles, early closes and a typed flip price. On all 16 timeframes of the table and
  on 1 week, the script's trades in recent years match the lab's; the few that differ (1 to 3 per run) come from rounding the stop or target to the tick. 1, 2, 3, 5, 10, 15, 30, 45, 60, 90
  minutes, 2, 3, 4, 6, 8, 12 hours, 1, 2, 3, 5 days and 1 week run without errors. Changing later prices, or later VIX and S&P values, never changed an earlier trade. No day trade was
  held overnight, apart from the rare missing-last-candle case described under "The script" below.

## What your volume does differently from the lab's (important)
- The lab has no real volume, only a count of price updates. On MNQ that count hardly moves from candle to candle in some years (2021 - 2025), so "1.5 x the
  average" almost never happened: **A as sent had only 2 trades since August 2024**. On TradingView real volume swings more, so you will probably see more A trades, on
  other candles. **The absorption check is therefore close to untested.** What is tested well is the same buy without it: about -$2.21 a trade (2,530 trades, stand-in).
- In 2014 the lab's count also has a few giant single candles. The plain-average versions, which ignore volume, give the same answer.
- Your VWAP will sit a little differently, so some signals will differ by a candle or not appear.

## The script (candidate.pine) and how it was checked
- Both parts with an on / off switch each; settings "As sent" (default), "Lab pick", "Custom"; stand-in gamma by default, or type today's flip price (current day only).
- The real script text was run candle by candle in the lab's home-made Pine reader (NOT TradingView) against the lab's own trades, stand-in on. MNQ 2018-2025: as sent
  93 of 93 trades the same, lab pick 369 of 369, three other settings 222 of 222, 472 of 472 and 1,190 of about 1,194 (the rest differ by a price tick). MES 2024-2025:
  as sent 86 of 86, lab pick 153 of 153. Same trades on extended-hours charts and as a share.
- No peeking: with VIX and S&P turned to rubbish from a day on, every trade up to and including that day stays the same. Typed flip price: older days never changed.
- Flat at 16:00, or 13:00 on half days. On a chart WITHOUT night candles, if the last candle is missing or an early close is unknown to TradingView, a trade can only be closed on
  the next morning's first candle (5-6 of about 104 in made-up cases). With night candles: none.
- Not checked: whether it compiles, and anything on TradingView itself. The typed flip price has no history, so no backtest of it exists. Stocks, gold and ASX: not tested.

## Notes
- The stand-in was rebuilt here from its formula: same score on every day (two days differ in the third decimal at the 0.910 line). In Aug 2024 - Dec 2025 it says "gas" too often (../PROXY.md).
- While looking at file layouts I printed the 5-6 Nov 2026 rows of the daily VIX, VIX3M and S&P files. No test used them; all loaders stop at 31 Dec 2025.
- MNQ days 3,170, MES days 2,830 (the lab's S&P minutes miss many days, above all in 2013, 2014 and 2017). Files: versions.csv (72 versions x MNQ / MES x gamma / stand-in), anytf.csv (the any-timeframe table, both fill ways), report.json.
