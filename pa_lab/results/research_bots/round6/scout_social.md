# Round 6 Scout S - YouTube / Instagram / TradingView / forums (2026-12-20)

Web research only. No lab market data was read. Every number below is a creator's or a third party's figure, not a
lab result. "Independent" means someone other than the creator coded the rules and published results. None of these
tests is as strict as the lab's checks: most use 3 years of data, none has the p1/p2/p3 split or a shuffle null.

Checked against pa_lab/ontology/MEMORY.md, MEMORY_DETAILS.md and round3/scout_social.md. Nothing below is an
unchanged re-run. Where an idea is close to a lab test, the overlap and the real difference are both stated.

## 0. Read this first: what the outside evidence says (and what it means for round 6)

1. **Trader's Second Brain (TSB, https://traderssecondbrain.com/strategies) has 70 coded creator strategies. 11 made
   money; 5 of the 11 name the Nasdaq, and 4 of those 5 are 15-minute opening-range or 9:30 setups.** The positive Nasdaq ones the lab
   has NOT tested: Jdub 15-min ORB (+72.5%), Craig Percoco 9:30 FVG (+64.1%), Bull Barbie 15-min ORB with VWAP
   slope (+43.6%), The Moving Average 15-min ORB with a 1h 50-EMA trend filter (+21.1%). All four held up on only
   3-5 of 33-34 markets, and two of the four lost in "year 1" of the 3-year window. Same warning as round 3:
   that pattern often just reflects the 2023-26 Nasdaq bull run.
2. **The best outside test of NQ ORB is negative.** A QuantConnect author pre-registered an ORB on NQ (direction
   from the first 5-min bar, stop entry, volume filter), developed it on 2020-2026 and opened 2015-2019 once:
   Sharpe 0.63 in development, then **-0.33 out of sample**. It beat random direction in only 30% of runs. The
   edge depended on the day's range, which is only known after the close: about -27 bp/day on the quietest fifth of days
   and +37 bp on the widest fifth. Ten trades made 66% of the profit.
   (https://www.quantconnect.com/forum/discussion/21814/). **Lesson for every intraday idea here: a
   volatility/day-type filter known BEFORE the trade (VIX/VXN level, yesterday's range, NR4, overnight range) is
   the most promising addition.** The Zarattini noise-area paper says the same: its Sharpe rises to ~3.5 when
   VIX > 40 (QuantifiedStrategies summary, https://quantifiedstrategies.substack.com/p/systematic-intraday-trend-following).
3. **Short-term dip buying on index futures keeps showing up as the most durable retail edge.** Connors' "Multiple
   Days Down" (already tested, failed p2/p3 in the lab) still shows PF 2.6 (ES) / 3.3 (NQ) since 1997/1999 in an
   outside test (https://algotr.substack.com/p/this-2009-trading-strategy-still). The new dip ideas below change
   the TRIGGER or the ENTRY (VIX-spike, term structure, reversal stop, limit below the close) rather than the
   oversold measure, because the lab already holds the oversold measures (IBS, RSI(2), MFI(2), Double 7s).
4. **VWAP needs real volume.** MEMORY says the Dukascopy CFDs have no real volume ("VWAP trend: not tested").
   VWAP ideas need either QQQ/SPY minute volume or CME volume. Otherwise label the result "TWAP proxy", which is
   not the same thing. Note that TradingView itself gives real CME volume on MNQ1!/NQ1!, so the user's own
   check would use true VWAP.
5. **The user is asleep 00:30-07:00 Sydney (= about 08:30-15:00 New York).** Each card below says whether its orders can be
   placed before bed or at the 16:00 NY close (about 08:00 Sydney), or whether it needs automation.

Cost yardstick: MNQ ~1.12 Nasdaq points a round trip. A 15-min opening range on NQ is roughly 0.3-0.5% of price
(about 10-15 points in 2013, 80-120 points in 2025), so a 1R stop at the range costs ~8-10% of risk in 2013-16 and
~1% now. This is the "fixed costs bite harder when the index was lower" pattern in MEMORY. Expect p1 to be the hard part.

---------------------------------------------------------------------------------------------------------------------

## Ranked list (score = how worth a lab slot it is, 1-5)

| # | Strategy | Family | Hold | Score |
|---|---|---|---|---|
| 1 | Connors VIX-RSI dip buy (VIX RSI(2) > 90 + VIX opens up + RSI(2) < 30) | dip + VIX | 2-6 days | 4 |
| 2 | Noise-area momentum, only on high-volatility days, one entry a day | intraday momentum | intraday | 4 |
| 3 | Larry Williams Smash Day reversal (buy stop above a down-close day's high) | dip + reversal trigger | 1-10 days | 4 |
| 4 | Dip signal + next-day LIMIT buy below the close (Alvarez entry study) | dip, limit entry | 1-7 days | 4 |
| 5 | 15-minute ORB, close-confirmed, with VWAP-slope / 1h 50-EMA filter (TSB-tested) | ORB + filter | intraday | 3 |
| 6 | Crabel "stretch" breakout with NR4 / inside-day filter (and the Williams k x range version) | volatility breakout | intraday to 10 days | 3 |
| 7 | Raschke/Connors Momentum Pinball (3-period RSI of the 1-day change; first-hour break; hold 1 night) | dip/pop + breakout | 0-2 days | 3 |
| 8 | VIX term-structure inversion (VIX/VIX3M >= 1) as the regime filter on IBS | dip + VIX | 1-10 days | 3 |
| 9 | Williams VIX Fix (synthetic VIX from price) dip buy, any market / timeframe | dip + vol stretch | 1-5 days (daily), hours (1h) | 3 |
| 10 | Craig Percoco 9:30 FVG, limit at the gap midpoint, 1h 50-EMA filter, 4R (TSB-tested) | intraday pullback | intraday | 2 |
| 11 | Trend-day pullback: Hoffman IRB / 50-EMA touch only on days the open-range or noise band broke | pullback in trend | intraday-2 days | 3 |
| 12 | Zarattini-Aziz VWAP trend (1-min flip on VWAP), slowed to 5-15 min with an ES-agrees filter | VWAP | intraday | 2 |
| 13 | Initial-balance (first hour) break with IB-size percentile + IB-midpoint close (NQ Stats) | first hour | intraday | 2 |
| 14 | Gap fade by gap size in ATR (TradingView gap-fill engines, edgeful) | gap | intraday | 1 (do not test alone) |

---------------------------------------------------------------------------------------------------------------------

## 1. Connors "VIX RSI" dip buy -- daily setup, buy at the close, hold 2-6 days  (Score 4)

- **Creator / links:** Larry Connors & Cesar Alvarez, *Short Term Trading Strategies That Work* (2008/2009), ch. on
  VIX. Independent implementation: TuringTrader "Connors' VIX RSI"
  (https://turingtrader-com.web.app/portfolios/connors-vix-rsi). Community scripts: https://www.tradingview.com/script/M5sJBicO/ ,
  https://www.tradingview.com/script/kWluNCXY/ (these two conflict with each other; ignore their settings).
- **Popularity:** one of the best-known Connors VIX rules; TuringTrader keeps it as a live model portfolio.
- **Claimed vs independent:** Connors' book: high win rate on SPX 1995-2007, no costs (CXO's critique: no costs, no
  data-mining correction). TuringTrader (independent, next-open fills, slightly changed thresholds): "smooth equity
  curve, flat in long bear markets, trails the index but better risk-adjusted. Monte Carlo shows no better odds of a
  positive return than holding". In other words: real but small, and mostly a way of being invested less often.
- **Exact rules (TuringTrader's version):** long only, S&P above its 200-day SMA; RSI(2) of VIX > 90; today's VIX
  open > yesterday's VIX close; RSI(2) of the S&P < 30. Exit: close with RSI(2) of the S&P > 65.
- **Vague parts:** the book's exact thresholds differ slightly; whether the entry is at the close or the next open;
  no stop. For NQ, use VXN or VIX (both have history from 2001+ / 1990+).
- **Hold / trades:** 2-6 days; roughly 8-15 trades a year on one index (too few for the 30-a-period bar alone, so
  pool NQ+ES or add the "VIX RSI(2) > 80" neighbour).
- **Lab overlap:** the near-miss "Volatility filter on the dip signal" used Connors' VIX STRETCH (VIX >= 5% above its
  10-day SMA). The user called that "very, very good". The VIX RSI is a different trigger (a 2-day VIX spike plus the VIX gapping up the same
  morning, i.e. panic still building), with a different exit (RSI(2) > 65, not the 5-day MA).
- **Lab versions to declare:** VIX vs VXN; VIX RSI(2) > 85/90/95; index RSI(2) < 20/30 vs IBS < 0.2 (the lab's best
  oversold measure); exit RSI(2) > 65 / close > 5-day MA / close > prior high; 200-SMA filter on/off; 6xATR
  emergency stop. Act at the 16:00 NY close (08:00 Sydney). The VIX open condition is known by the close.
- **Red flags:** small sample; long-only (needs the day-shift placebo); "VIX open > prior close" is read at the cash
  open, so use the 09:30 VIX print, never the 16:15 settlement.
- **Why 4:** it is the user's favourite family with a genuinely different trigger, its orders fit the user's day, and there is an
  independent implementation. It is not 5 because of the low trade count.

## 2. Noise-area intraday momentum - high-volatility days only, one entry a day  (Score 4)

- **Creator / links:** Zarattini, Aziz & Barbon, "Beat the Market" (SSRN 2024; version 2025-02-03,
  https://www.alexandria.unisg.ch/handle/20.500.14171/122124). Summaries: CXO "Supported, data-snooping risk"
  (https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/),
  QuantifiedStrategies (https://quantifiedstrategies.substack.com/p/systematic-intraday-trend-following).
  Many TradingView ports, e.g. "Out of the Noise Intraday Strategy with VWAP"
  (https://in.tradingview.com/script/gJeM3LZ5-Out-of-the-Noise-Intraday-Strategy-with-VWAP-YuL).
- **Popularity:** the most-shared quant day-trading paper of 2024-25 on X/YouTube/Reddit.
- **Claimed vs independent:** SPY 2007-2024, 19.6%/yr net, Sharpe 1.33, -25% drop, costs $0.0035+$0.001/share.
  QS reports "Sharpe 3.50 when VIX > 40" and that other lookbacks also work. No outside out-of-sample test was found.
  **The lab's own run (round 5):** the direction call is real (slot-shuffle p 0.001), but at MNQ cost the run is
  dead in p1. It made money only in 2018/2021/2022/2024/2025, the high-volatility years.
- **What is new (a real variation, not a re-run):** (a) trade only when a volatility regime known before the open is
  high: VXN (or VIX) above its 1-year median, OR yesterday's true range > its 20-day average, OR the overnight
  (Globex) range in its top 40%; (b) take only the FIRST band break of the day (one entry, flip not allowed), which
  cuts the cost load that killed p1; (c) checks every 30 min until 12:00 only. Exit as before (band/VWAP trail,
  flat 16:00).
- **Vague parts:** regime cut-off level (declare 3 thresholds); whether "first break only" or "first break + one
  reversal"; VWAP needs volume (use QQQ volume or a TWAP proxy, labelled).
- **Hold / trades:** intraday; ~80-130 trades a year with the regime filter (vs ~250+ unfiltered).
- **Lab overlap:** high (it is the user's "very good to use" near-miss). The filter is the change. Per CLAUDE.md
  rule 6, report the removed low-volatility days separately: they must be the losers in p2+p3 too, not just p1.
- **Red flags:** the VIX>40 statistic covers very few days (2008, 2020, 2022). The regime filter must be declared,
  never tuned. The idea needs automation (the user is asleep at the NY open).
- **Why 4:** it attacks the one documented reason the lab's best intraday near-miss failed (p1 costs on quiet
  days), and outside evidence (QC ORB study, the paper's VIX split) points the same way.

## 3. Larry Williams "Smash Day" reversal -- daily setup, buy stop the next day  (Score 4)

- **Creator / links:** Larry Williams, *Long-Term Secrets to Short-Term Trading* (2nd ed. 2011), and his courses.
  Independent tests: The Rogue Quant, "I backtested Larry Williams' trading strategy across 15 markets" (2014-2024)
  (https://roguequant.substack.com/p/i-backtested-larry-williams-trading); Oxfordstrat sensitivity studies on 42
  futures since 1980 (https://oxfordstrat.com/?p=6062 , https://oxfordstrat.com/?p=5935); MQL5 series "Larry
  Williams Market Secrets" (https://www.mql5.com/en/articles/21228). Indicator: https://www.prorealcode.com/prorealtime-indicators/larry-williams-smash-days
- **Popularity:** a staple of Williams' seminars; many TradingView/ProRealTime ports.
- **Claimed vs independent:** Rogue Quant (2014-2024, costs $2.5 commission + $12.5 slippage per contract): S&P
  LONGS 80% win rate, PF 6.94 (small sample); Nasdaq, Dow, Russell, Nikkei "strong for longs, weak for shorts";
  stops made results worse. A forum user could not reproduce the 80% win rate (babypips thread). Oxfordstrat's figures are
  in images and could not be read.
- **Exact rules:** "Naked" smash day buy: today closes BELOW yesterday's low (optionally also below the lowest low
  of the last 3-8 days). Tomorrow: buy stop 1 tick above today's high. Sell setup mirrored. Williams' exits: the
  first profitable open ("bailout"), or a 2-3 day time stop, or reverse on the opposite signal (the version Rogue Quant tested).
  "Hidden" smash day: an up close in the bottom 25% of the day's range, then a buy stop above the high (a
  continuation version).
- **Vague parts:** lookback 3-8; exit choice; whether the order lasts one day or several days; stop (Williams
  sometimes uses a dollar stop).
- **Hold / trades:** 1-10 days; ~25-40 long setups a year, ~60% trigger.
- **Lab overlap:** related to the failed "Oops gap reversal" and "Turtle Soup Plus One" (both on yesterday's
  extreme) and to IBS (close at the low). The difference is the CONFIRMATION: the buy fills only if price turns and
  takes out the down day's high. MEMORY says "yesterday's high/low is not a level that pays", but here it is used
  as a confirmation after a weak close, not as a break level. Alvarez found confirmation entries weaker over
  2007-2021 but best in 2021 (card 4). Both entries should be tested against each other.
- **Before-bed fit:** excellent. The buy stop is known at 16:00 NY and can rest overnight as a bracket, with an
  emergency stop. Exit at a later 16:00 close.
- **Lab versions:** naked vs hidden vs both; "close below the N-day low" N = 1/3/5/8; exit first profitable open /
  close > 5-day MA / 3-day time stop / opposite signal; 200-SMA filter; longs, shorts, both (report separately).
- **Red flags:** PF 6.94 is from a small, long-only, rising-market sample; shorts are weak everywhere.
- **Why 4:** it fits the user's day, it has an independent test on several markets, and it is a new entry mechanic for the lab's best family.

## 4. Dip signal with a next-day LIMIT entry below the close (Alvarez)  (Score 4)

- **Creator / links:** Cesar Alvarez (ex-Connors research head), "Mean Reversion Entry: At Open vs. Intraday Pullback
  vs Confirmation" (2021) (https://alvarezquanttrading.com/blog/mean-reversion-entry-at-open-vs-intraday-pullback-vs-confirmation/),
  "Multi-day Limits for Mean Reversion" (https://alvarezquanttrading.com/blog/multi-day-limits-for-mean-reversion/),
  "Exiting using limit orders" (https://alvarezquanttrading.com/blog/exiting-using-limit-orders/). Same idea in the
  TradingView "Gap Reversion Strategy" by TradeAutomation, a limit buy below a gap-down open with an RSI filter
  (https://www.tradingview.com/script/sef1hUMe-Gap-Reversion-Strategy/ ; ~10k likes).
- **Claimed vs independent:** Alvarez (Russell 3000 stocks, 2007-2021, RSI(2) setup, exit RSI(2) > 70): a limit 1-4%
  below the close beat a next-open entry. Return (CAR) up ~21%, time in the market down ~33%, drawdown lower, and
  the average trade roughly doubled. Confirmation entries were worse overall but best in 2021. These are stocks, not index
  futures, so the % levels must be rescaled (use ATR).
- **Rules to declare (index-futures form):** setup at the 16:00 close = the lab's IBS < 0.2 (or MFI(2) < 10, or
  the VIX-stretch dip). Next session: limit buy at close - k x ATR(10), k = 0.25/0.5/0.75, valid 1 or 2 days.
  Exit: first close > 5-day MA (or > prior high), 10-15 day cap, 6xATR emergency stop. Fills only if price trades
  THROUGH the limit (touch-only variant reported, per CLAUDE.md rule 2).
- **Vague parts:** k; one-day vs multi-day limit; which setup.
- **Hold / trades:** 1-7 days; fills ~40-60% of setups, so ~20-35 trades a year on one index. Pool NQ+ES.
- **Lab overlap:** same setups as the IBS / MFI near-misses. Only the entry changes. MEMORY's "limit entry at a level"
  failed for FVG/wickless levels, not for dips. The test is: does the extra intraday weakness pick better
  trades, or does it just miss the V-bounces? Report the MISSED trades (rule 6).
- **Before-bed fit:** perfect. The limit is placed at about 08:00 Sydney and works through the night.
- **Red flags:** missed fills on the strongest bounces (Alvarez says exactly this). The comparison must be against
  the at-close entry on the same signals.
- **Why 4:** it is the cheapest experiment with the biggest chance of improving the user's #1 strategy (IBS), and it is
  orderable before bed.

## 5. 15-minute ORB, close-confirmed, with a VWAP-slope or 1h trend filter (three TSB-tested videos)  (Score 3)

- **Creators / links / TSB tests:**
  - Jdub Trades, "This 1 Minute Scalping Strategy Works Everyday" (https://www.youtube.com/watch?v=bITIVwysCzM) -
    TSB: https://traderssecondbrain.com/strategies/15-minute-opening-range-first-two-hours-nasdaq
  - Bull Barbie, "Battle-Tested 15-Minute ORB for Nasdaq" (https://www.youtube.com/watch?v=iLmF1DSP2Ls) -
    TSB: https://traderssecondbrain.com/strategies/15-minute-opening-range-breakout-nasdaq
  - The Moving Average, "15-Min ORB: Why Most Traders Lose (And How to Fix It)" (https://www.youtube.com/watch?v=jlShztsY3oA) -
    TSB: https://traderssecondbrain.com/strategies/15-minute-orb-nas100-trend-filter
  - Related independent: "Backtests, Not Signals" MNQ ORB + 200-day SMA filter, IS Feb 2020-Dec 2022 Sharpe 1.37,
    OOS Jan 2023-Feb 2026 Sharpe 1.10, PF 1.32, but behind buy-and-hold
    (https://backtestsnotsignals.substack.com/p/opening-range-breakout-real-edge).
    Negative: the QuantConnect pre-registered NQ ORB failed 2015-19 (section 0).
- **TSB results (3 yrs, MNQ/NQ, fees + slippage, 1% risk):** Jdub +72.5%, 1,175 trades, PF 1.10, -25% drop, by year
  +16.7k / +50.4k / +5.4k. Bull Barbie +43.6%, 885 trades, PF 1.12, -16.5%, by year -5.8k / +43k / +6.4k.
  The Moving Average +21.1%, 664 trades, PF 1.08, -18.2%, by year -7.8k / +20.2k / +8.7k; 35 of 37 one-rule
  changes made money. All three held up on only 3-4 of 33-34 markets (Nasdaq plus single tech stocks), and **all lost on the S&P**.
- **Exact rules (common core):** range = 09:30-09:45 NY high/low; 5-min bars; entry at the CLOSE of the first 5-min
  bar outside the range (re-arm after a close back inside, Jdub/Barbie); stop beyond the other side of the range;
  target 2R (Jdub) / 1R (Barbie) / 1.5R (TMA); entries until 11:30 (Jdub "first two hours") or 15:00; flat 15:55.
  Filters: Barbie - session VWAP rising for longs / falling for shorts (skip if flat), skip unusually large
  ranges; TMA - 1h close above its 50 EMA for longs (below for shorts).
- **Vague parts:** VWAP-slope measurement (over how many bars, what counts as flat); Jdub's entry cut-off (the page says
  both "two hours" and "15:00"); re-entry count; "unusually large range".
- **Hold / trades:** minutes to hours; ~200-390 a year depending on re-entries.
- **Lab overlap:** the 5-min ORB control (dead, no p1 version positive), First Candle Rule (dead), first-hour range
  (dead), CE50 (near-miss; uses 08:30-09:30 pre-range + 3-min close). New here: the 15-min range, entry on a 5-min
  CLOSE outside it, R-multiple targets, and the VWAP-slope / 1h-trend filters. Add the day-type filter from section 0
  (range or yesterday's range vs ATR) as a declared version.
- **Red flags:** TSB's own "year 1" losses on two of three; S&P loses; PF 1.08-1.12 leaves almost no room for 2013-16
  costs. Treat it as a test of whether the FILTERS add anything over the dead control.
- **Why 3:** three independent positive tests on exactly the user's market, but weak PFs and short windows.

## 6. Crabel "stretch" opening breakout with an NR4 / inside-day filter (+ Larry Williams k x range)  (Score 3)

- **Creators / links:** Toby Crabel, *Day Trading with Short Term Price Patterns and Opening Range Breakout* (1990);
  Larry Williams' volatility breakout (open + k x yesterday's range). Independent:
  Oxfordstrat narrow-range / stretch studies on 42 futures 1980-2013, rated "C" (results only in charts)
  (https://oxfordstrat.com/trading-strategies/narrow-range/ , https://oxfordstrat.com/?p=8148);
  Unger Academy "Testing Toby Crabel's ORB on Nasdaq" (https://ungeracademy.com/?p=7020). Unger's 30-min first-bar
  ORB on Nasdaq futures had an average trade of ~$84 long / ~$30 short over 6,190 trades, "not enough to cover costs".
  Broker test: WH SelfInvest Williams breakout (k = 0.25), "no losing backtests shown", which is marketing
  (https://www.whselfinvest.de/en/trading_strategies_56_volatility_break_out_larry_williams_free.php).
  The Williams version is hugely popular in Korea for KOSPI and crypto bots.
- **Exact rules (Crabel/Oxford):** noise = min(High - Open, Open - Low) per day; stretch = 10-day SMA(noise) x m
  (m = 1-2). Buy stop at Open + stretch, sell stop at Open - stretch. The first fill is the position and the other
  stop is the protective stop. Exit at the close (day trade), at the next open (Williams), or after N days (Oxford: 10 days,
  6xATR stop). Filter: only on NR4 days (today's range is the narrowest of 4) or inside days (ID/NR4), Crabel's best
  setups. Williams: Open +/- k x (yesterday's High - Low), k = 0.25-0.6, out at the first profitable open.
- **Vague parts:** "open" = 09:30 RTH or the 18:00 Globex open (matters for NQ); m/k; exit.
- **Hold / trades:** intraday to overnight (to 10 days in the Oxford form); unfiltered ~150-250 triggers a year,
  with NR4/ID ~40-70.
- **Lab overlap:** the noise-area bands are the time-of-day version of the same "move from the open beyond its normal
  noise" idea; NR7 bracket on daily bars (failed the 1993-2012 gate); narrow-week bracket (failed). New here: the
  stretch level (median noise, not a range edge), the NR4/ID day-type filter on intraday entries, and the
  overnight-hold exit.
- **Before-bed fit:** if anchored to the 18:00 Globex open or the 16:00 close (a declared version), both stops can be
  placed before bed. The 09:30 version needs automation.
- **Red flags:** Unger's numbers show the raw ORB is cost-bound; Oxford's "C" grade; old ideas, heavily arbitraged.
- **Why 3:** fully mechanical, with an independent multi-decade body of work. It answers whether a volatility-contraction
  day filter rescues the opening breakout.

## 7. Raschke/Connors "Momentum Pinball" -- daily signal, first-hour breakout, hold at most one night  (Score 3)

- **Creators / links:** Linda Raschke & Larry Connors, *Street Smarts* (1995), ch. "Momentum Pinball". Rules as
  coded by WH SelfInvest (https://www.whselfinvest.de/en/trading-platform/free-trading-strategies/tradingsystem/48-momentum-pinball-trading-indicator-raschke-linda-connors-larry),
  CryptoDataDownload (https://www.cryptodatadownload.com/blog/posts/short-term-strategy-momentum-pinball-python/),
  TradingView indicator (https://www.tradingview.com/script/fBpVB1ez-Momentum-Pinball-Indicator/).
- **Claimed vs independent:** no published numbers anywhere (Raschke presents it as a short-term swing setup). The
  lab would be the first honest test. Round 3 scored Raschke's other setups; the lab tested Holy Grail and Anti
  (both failed p2/p3), but not this one.
- **Exact rules:** LBR/RSI = RSI(3) of (Close - prior Close). Close of day 0 < 30 = buy day; > 70 = sell day. Day 1:
  buy stop above the FIRST-HOUR high (09:30-10:30), stop at the first-hour low (shorts mirrored). If it shows a profit at
  the day-1 close, hold overnight and exit on day 2 (on the open, or on "follow-through"); if it is losing, exit at the close.
  Never hold a second night. Re-entry allowed after a stop if price breaks out again.
- **Vague parts:** day-2 exit ("follow-through"): declare open / first 30 min / close; the 30/70 cut-offs; ATR
  filter on the range (WH SelfInvest option).
- **Hold / trades:** 0-2 days; ~30 long + ~25 short triggers a year.
- **Lab overlap:** the oversold measure is close to RSI(2) (tested) but this trades BOTH sides and enters on
  intraday confirmation. That is a different mechanic from the at-close dip buys.
- **Before-bed fit:** the first hour is 08:30-09:30 Sydney (asleep), so it needs automation. A declared variant can use the
  overnight Globex high instead (orderable before bed).
- **Red flags:** both-sides mean reversion on NQ has repeatedly seen the shorts lose; no prior numbers.
- **Why 3:** a famous, fully specified, never-quantified rule that mixes the user's two liked parts (dip + intraday
  breakout).

## 8. VIX term-structure inversion as the regime filter on the IBS dip  (Score 3)

- **Sources:** an independent check of McMillan's "VX3 < VX1" warning using VIX > VIX3M, 2016-2025: inverted on 191 of 2,514
  days (57 episodes, avg 4.6 days). SPY's forward return AFTER inverted days was HIGHER at every horizon:
  5 days +0.92% vs +0.26%, 10 days +1.50% vs +0.55%. Win rates were higher too, but drawdowns while inverted were far larger
  (https://agent-jay-ser5.tail14ee01.ts.net/docs/vix-monitors/vx3-vx1-mcmillan.html - a personal research page,
  treat with caution). Background: https://my.tradingview.com/chart/SPX/dk0xiJMy-VIX-VIX3M-Tricks-for-Reading-the-VIX-Part-II ;
  the regime monitor script https://www.tradingview.com/script/lcaTlnXu-VIX-Term-Structure-IV-RV-Regime-Monitor-VolIndex-Lab/
  (contango < 0.95, transition 0.95-1.0, backwardation >= 1.0).
- **Rules to declare:** setup = the lab's IBS < 0.2 at the 16:00 close (or MFI(2) < 10); filter = VIX/VIX3M at the
  close >= 0.95 / >= 1.00 (two versions), vs the lab's VIX-stretch filter, vs no filter. Exit: close > 5-day MA, 10-15 day
  cap, 6xATR emergency stop. VIX3M (VXV) history is from 2007, which covers all of p1-p3.
- **Hold / trades:** 1-10 days. Inversions alone give ~19 days a year, so the filtered set is small (~8-15 trades a year). The
  0.95 version roughly doubles it.
- **Lab overlap:** a real variation of the VIX-stretch near-miss. It uses the SHAPE of the VIX curve (panic now vs
  later) instead of the VIX level against its own average. Report the trades the filter removes, as before.
- **Red flags:** few trades (fails "30 per period" alone, so pool NQ+ES); inversion periods hold the worst tails
  (2008, 2020), so the emergency stop and the worst month matter more than the Sharpe.
- **Why 3:** a cheap, original combination of the user's top two parts with some outside support, limited by sample
  size.

## 9. Williams VIX Fix dip buy (ChrisMoody's CM_Williams_Vix_Fix)  (Score 3)

- **Creators / links:** Larry Williams' "VIX Fix" (Active Trader, 2007); ChrisMoody's TradingView script
  CM_Williams_Vix_Fix is one of the most-used free indicators on TradingView. LuxAlgo explainer
  (https://www.luxalgo.com/library/indicator/williams-vix-fix/); modified strategy versions e.g.
  https://www.tradingview.com/script/IQ5TvpKs/ . Independent: Marketcalls (Nifty futures 2010-2015): the WVF ALONE did not
  work; the real VIX percentile did most of the work; "negative on daily NiftyBEES"
  (https://www.marketcalls.in/amibroker/equity-returns-after-extreme-vix-and-william-vix-fix-readings.html).
- **Exact rules:** WVF = (Highest(Close, 22) - Low) / Highest(Close, 22) x 100. Signal (Moody): WVF >= upper
  Bollinger band (20, 2.0) of WVF OR WVF >= 0.85 x its 50-bar high. Common strategy: buy on the first bar the WVF
  falls back below the band after a signal (the "fade" bar); exit close > 5-day MA or after N bars.
- **Vague parts:** signal vs fade-bar entry; exit; the 22/20/2.0/50/0.85 settings (use Moody's defaults only).
- **Hold / trades:** daily 1-5 days, ~10-20 a year; on 1h bars many more.
- **Lab overlap:** a price-only cousin of the VIX-stretch filter. Its value is that it works on ANY market and
  ANY timeframe (the user's Pine requirement), including crypto and 15m-1h MNQ.
- **Red flags:** outside evidence says the real VIX beats it. Test it head-to-head with the VIX-stretch filter, and on
  1h bars as an intraday dip (not a daily one).
- **Why 3:** hugely popular and portable, with mixed evidence. The 1h version is the original part.

## 10. Craig Percoco "9:30 open FVG scalp" on Nasdaq (TSB-tested)  (Score 2)

- **Links:** video "My SIMPLE '9:30AM Open' Scalping Strategy [300 Trade Backtest]"
  (https://www.youtube.com/watch?v=SrV2ALXeglM); TSB test
  (https://traderssecondbrain.com/strategies/9-30-open-fair-value-gap-scalp-nasdaq). Percoco has ~1M+ YouTube/IG
  followers.
- **TSB result (3 yrs, MNQ):** +64.1%, 698 trades, win 31%, PF 1.19, -15.3% drop, positive in all 3 years
  (+25.5k / +21.7k / +16.9k). Held up on 5 of 34 markets (Alphabet, Nasdaq, Nvidia, Amazon, Russell); LOST on the
  S&P and the Dow. A 4R target change added a lot, but it was picked on 2 years (overfit risk).
- **Rules:** 5-min bars from 09:30; a 3-candle FVG forms after a change of character in the prior 20 candles;
  1h close above its 50 EMA (longs; shorts mirrored); limit at the gap midpoint; stop beyond the displacement
  candle (the page also gives "beyond the first candle"); 4R target; one trade a day; flat 15:55.
- **Vague parts:** the "change of character" definition; which candle the stop goes beyond (two versions on the same page).
- **Hold / trades:** intraday; ~230 a year.
- **Lab overlap:** high. The Daily FVG (failed 2013-21), Silver Bullet (dead), and "limit entry at a level" (always
  failed). The difference: the 9:30 timing plus the 1h trend filter.
- **Red flags:** works on tech single stocks but not on the S&P = a Nasdaq-beta signature. Two stop rules on
  one page. The lab has already killed three FVG variants.
- **Why 2:** good outside numbers, but the lab's prior on FVG entries is poor. Test only if a slot is free.

## 11. Trend-day pullback: IRB / 50-EMA touch only after the open has declared a trend day  (Score 3)

- **Sources (parts):** Rob Hoffman IRB (lab near-miss, "good to use"); Ezekiel Chew 50 EMA + engulfing (lab near-miss,
  "works better on smaller timeframes"); Al Brooks' "trend from the open" (first pullback after a strong open); the
  QuantConnect finding that opening breakouts pay only on wide-range days (section 0); TSB: plain 9/20-EMA intraday
  pullbacks all lost (-35.7% TraderTV, -98.4% Wieland, -86.7% 2nd Skies), so a pullback needs a trend filter that
  actually selects trend days.
- **Rules to declare:** day qualifies as a trend day if by 10:30 NY (a) price has closed outside the noise band
  (lab's noise-area definition) or the 15-min opening range, AND (b) the 15-min close is on the same side of VWAP/
  TWAP. Then on 5m/15m bars take the lab's IRB (or the Chew two-touch + engulfing on the 20/50 EMA) in that direction
  only, from 10:30 to 14:30; stop 2 ATR or below the pullback low; target 1-2R or an EMA trail; flat 16:00.
- **Hold / trades:** intraday (a 1-2 day hold version exits on the 16:00 close of the next day); ~60-120 a year.
- **Lab overlap:** a combination of two near-misses. Per MEMORY, a filter must remove losers in p2+p3 too. Report the
  pullbacks taken on non-trend days.
- **Red flags:** two near-misses combined can just stack the luck. Count every version in TRIALS.csv.
- **Why 3:** exactly the "original combination" the brief asks for, built only from parts the user already liked. It is
  not 4 because there is no outside test of the combination.

## 12. Zarattini-Aziz "VWAP trend" (the "Holy Grail for day trading")  (Score 2)

- **Links:** paper (SSRN 4631351; PDF https://concretumgroup.com/wp-content/uploads/2026/02/Volume-Weighted-Average-Price.pdf);
  summary https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/ ;
  QuantConnect challenge thread "Bear Bull Traders' paper: not so fast"
  (https://www.quantconnect.com/forum/discussion/16706/). Andrew Aziz runs Bear Bull Traders (big YouTube audience).
- **Claimed:** QQQ 2018-Sep 2023, $25k to $192,656 net of commissions (671%), Sharpe 2.1, max drop 9.4%; TQQQ
  8,242%. Hit rate ~17%. **Costs:** $0.0005/share commission, **zero slippage** (the paper says higher commissions
  "can affect the strategy's effectiveness"). A QuantConnect reproduction matches the in-sample figures across four engines,
  also with zero spread or slippage.
- **Exact rules:** at 09:31 enter long if the 1-min close is above the session VWAP, short if below; exit (and
  reverse) when a 1-min candle CLOSES on the other side of VWAP; flat at 16:00; 100% of equity, no leverage. Many
  trades a day on choppy days (the paper's example day had 8 trades).
- **Lab version worth a slot (real variation):** 5-min or 15-min checks (the paper says 5-min also works); require
  ES and NQ to agree on their side of VWAP (cross-market confirmation, as in the "Opening Range Scalp - NQ with ES
  VWAP filter" script, https://www.tradingview.com/script/alOnu5WR/); allow only N flips a day; real MNQ costs.
- **Hold / trades:** minutes-hours; 1-min version ~1,000+ a year (cost-killer at MNQ prices before 2020); 15-min with
  a flip cap ~300.
- **Lab overlap:** the noise area already uses VWAP as its trailing stop. The rolling VWAP + MACD 4h failed on MNQ.
  Needs real volume (section 0.4).
- **Red flags:** zero slippage, in-sample only, one 5-year window, a 17% hit rate (fragile to the best 1% of trades).
- **Why 2:** popular, but the evidence is in-sample with no slippage, and the cost load is huge.

## 13. Initial-balance break with IB-size percentile and IB-midpoint direction ("NQ Stats")  (Score 2)

- **Links:** NQ Stats (nqstats.com, very popular on IG/TikTok/X futures accounts); TradingView ports
  "Initial Balance Breaks [NQ stats x CantoLab]" (https://in.tradingview.com/script/mtbb3Y9x-Initial-Balance-Breaks-NQ-stats-x-CantoLab/),
  "Initial Balance Statistical Mapping" (https://www.tradingview.com/script/2iuvi66N-Initial-Balance-Statistical-Mapping/),
  "NQ IB Odds" (https://in.tradingview.com/script/SCdiy4ty-NQ-IB-Odds/), MES IB strategy with min/max IB filter
  (https://www.tradingview.com/script/MyjxUMGt-Initial-Balance-Breakout-Strategy/).
- **Claimed stats (descriptive, not a backtest):** the IB (09:30-10:30) breaks before noon 83%, before 16:00 96%; close
  in the upper half -> high breaks 82%, lower half -> low breaks 76%; "bullish IB + low first + close above mid ->
  bullish session close 76.7% (1,281 cases)", 2013-2025 NQ. One mapper reports that IB DIRECTION added nothing out of
  sample once size, break time and location were known.
- **Rules to declare:** at 10:30, if the IB closed in its upper half, buy stop at IB high (lower half -> sell stop at
  the low); skip IBs outside the 20th-80th percentile of the last 50 days; stop at the IB midpoint or the other side;
  target the median extension (+0.31% high side / -0.38% low side) or hold to 16:00.
- **Hold / trades:** intraday; ~150-200 a year.
- **Lab overlap:** high. "First-hour range break/fade" failed the p1 screen and costs. New here: only the midpoint-
  direction rule and the size filter.
- **Red flags:** "83% breaks" is close to what a random walk gives (as with gap fills); the stats are descriptive;
  break probabilities are not profits.
- **Why 2:** popular, but the core was already dead in the lab. Run it only as one declared version of card 5.

## 14. Gap fade by gap size (TradingView gap-fill engines, edgeful, prop-firm blogs)  (Score 1 - don't test alone)

- **Links:** https://www.tradingview.com/script/7BvtpuGK-Gap-Fill-Engine-ES-NQ/ ,
  https://www.tradingview.com/script/32pGGSWx-Gap-Fill-Probability-Statistics-ES-NQ/ ,
  https://www.tradingview.com/script/J1U1NNgx-SP500-Session-Gap-Fade-Strategy/ (no results published),
  https://www.edgeful.com/blog/posts/half-gaps-vs-full-gaps .
- **Independent:** the best write-up (https://thortradecopier.com/blog/do-gaps-always-fill, TradingStats NQ 2015-2025,
  2,791 days) shows NQ fill rates by gap size (77.8% / 42.0% / 25.6% / 8.2%) sitting at or near a RANDOM-WALK base
  (81.3% / 43.3% / 14.0% / 1.6%). A fade bracket has zero expectancy by chance and loses after a tick of cost. It cites MPM
  Markets: "none of eight gap implementations on six futures markets produced a reliable edge after costs".
- **Lab overlap:** "Oops gap reversal" failed; gaps were in the round 1-4 search.
- **Why 1:** a popular "statistic" that the best independent check reduces to chance. Use gap size only as a regime
  input (e.g. a large gap = a high-volatility day for card 2), not as a strategy.

---------------------------------------------------------------------------------------------------------------------

## Also looked at (not worth a slot now)

- **Anchored VWAP reclaim (Brian Shannon):** still no quantified test anywhere (only descriptive "hit rate" scripts,
  e.g. https://www.tradingview.com/script/4pOzXkCi/). Round 3 scored it 2. Unchanged.
- **VWAP 2-sigma band fade:** no independent ES/NQ test; NexusFi says it "fails more than it succeeds on trend days"
  (https://nexusfi.com/a/indicators/vwap-standard-deviation-bands). If tried, only as a non-trend-day complement to card 2. Score 1.
- **Tom Hougaard "School Run" (2nd 15-min bar breakout, DAX):** no DAX/NQ independent test; one Nifty-100 stock test
  shows a 38% win rate (https://tomsrs-ars.pages.dev/). Close to the dead First Candle / ORB5. Score 1.
- **UT Bot Alerts (QuantNomad / LuxAlgo port):** an ATR-trail flip, effectively the Supertrend the lab already passed;
  no independent NQ test (https://www.luxalgo.com/library/indicator/R9nsvSZR-ut-bot-alerts-strategy/). Score 1 (duplicate).
- **TradingView "NQ HMA Midday" (pjZmjlZB):** author-reported PF 1.53 on 2025-26 only, parameters re-optimised by
  regime. Score 1. **"MNQ ORB - VWAP + Bias" (khcR5SPp), "Opening Range Scalp NQ+ES VWAP" (alOnu5WR):** no tester
  results published; the 0.5R target / 45-min time stop needs a high win rate. Only the ES-VWAP cross filter is worth
  reusing (card 12).
- **Project Kintoun regime-filtered ORB (break-retest + VWAP slope/band):** Sharpe 2.28, PF 1.47 on 2022-2025, but
  no slippage and a published config that cannot produce the stated method (https://mrjerm.github.io/project_kintoun.html). Score 1.
- **Alpha Algo NQ daily "Bollinger + fractal, 2-day hold":** parameters and code paywalled; not reproducible.
- **Connors "Multiple Days Down" on ES/NQ (outside test PF 2.6/3.3):** already tested in the lab (failed p2/p3). Its
  outside losing years (2008, 2011, 2019, 2022) match the lab's finding.
- **PyneSys "Myth Busting" series (TradingView):** honest but tiny samples (16-30 trades); nothing to take.

## Rules of thumb from this sweep (for the declarations)

1. Intraday Nasdaq setups that "work" in outside tests almost all (a) win only on Nasdaq + mega-cap tech, (b) lose
   in the earliest test year, (c) have PF 1.08-1.19. Expect p1 (2013-2021) to decide them, and demand the S&P check.
2. Day-type filters known before the trade (volatility regime, NR4/ID, yesterday's range, overnight range) are the
   one change outside testers keep finding helpful. Declare them, and report the removed days.
3. For dips, the trigger and entry matter more than the oversold measure: VIX spike/term structure, a reversal
   buy stop, or a limit below the close. The lab already owns the oversold measures (IBS, RSI(2), MFI(2)).
4. Before-bed orderability ranking: cards 1, 3, 4, 8, 9 (act at the 16:00 close or rest overnight) > card 6 (if
   anchored to the prior close) > all intraday cards (need automation).

## Suggested order for round 6 testers

1. Card 4 (limit entry on IBS/MFI dips) and card 1 (VIX RSI) - one shared daily engine, cheap.
2. Card 3 (Smash Day, longs/shorts split) and card 8 (VIX/VIX3M filter on IBS).
3. Card 2 (noise area + volatility regime + one entry) - the best intraday bet.
4. Card 5 (15-min ORB with filters, plus the card 13 midpoint rule as one version) and card 6 (stretch + NR4/ID).
5. Card 11 (trend-day IRB/EMA pullback), then card 7 (Momentum Pinball), card 9 (VIX Fix on 1h).
6. Cards 10 and 12 only if slots are left.
