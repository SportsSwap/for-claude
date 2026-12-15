# Scout 2 - YouTube / Instagram / TikTok / trading creators (round 3, 2026-12-15)

Web research only. No lab market data was read or run. Every number below is the creator's or a third party's claim,
not a lab result. "Independent test" means someone other than the creator coded the rules and reported results;
none of these is as strict as the lab's CLAUDE.md checks (most use 3 years of data, no p1/p2/p3 split, no shuffle null).

## 0. The one big finding first: how creator strategies do when someone else codes them

Trader's Second Brain (TSB, https://traderssecondbrain.com/strategies) codes the rules from YouTube videos and replays
them on 3 years of minute data with fees and slippage, 1% risk per trade. Of its 70 tests, **only about 10 made money,
and nearly every winner was on the Nasdaq** (the 2023-2026 Nasdaq bull run). Examples of losers on NQ/ES:
TJR 5-min break-of-structure + FVG: -90.5% (4,713 trades, PF 0.88); Rayner Teo inside-bar breakout 15m: -90.2%
(PF 0.91, lost on all 34 markets, 0 of 74 variations profitable); Trading Rush MACD+200 EMA: -79%; Casper first-5-min
candle: -28% to -35%; Data Trader first-4h-candle false break: -97%; Simplify-ICT Silver Bullet all three windows: -93%.

Lessons for the lab:
- Low-timeframe (1-5 min) creator setups almost all die on costs. Swing timeframes (1h-4h) are where the user's idea
  (cost matters less) is right; the few positive TSB results were 15m-1h trend pullbacks on NQ.
- The positive ones held up on "1 or 2 of 34 markets" (Nasdaq, sometimes Dow) and often lost in year 1 of 3. That is
  the signature of a long-biased system riding the 2023-2026 Nasdaq trend. The lab's p1 (2012-2021), buys-vs-sells
  split and S&P cross-check will tell whether there is more to it.
- Video titles routinely overstate: JadeCap "70% win rate" -> 41% tested; Trading Rush "62%" -> loses on NQ.

Cost yardstick used below: ~1.12 NQ points a round trip (MNQ ~$2.24). NQ 1-hour bar range is roughly 0.3-0.4% of
price (about 9-12 points in 2013 when NQ was ~3,000; 60-90 points at ~22,000-25,000). So on 1h-4h bars a stop of one
bar range costs ~1-2% of risk in recent years but ~10% in 2013-2016. The 2013-2022 period is where CE50 died; expect
the same squeeze for anything with targets under ~20 points in p1.

---------------------------------------------------------------------------------------------------------------------

## 1. Linda Raschke "Holy Grail" (ADX > 30, first pullback to the 20 EMA)  -- SWING, 1h/2h/4h/daily

- **Creator:** Linda Bradford Raschke (Market Wizards; book *Street Smarts* with Larry Connors, 1995; still teaches via
  webinars and interviews). Very widely copied: dozens of TradingView scripts
  (https://www.tradingview.com/script/1HQtlUIa/ , https://in.tradingview.com/script/emQdbShi-Linda-Raschke-s-Holy-Grail).
  A 2026 write-up of a recent webinar says she considers most *Street Smarts* setups now weak but the Holy Grail
  still effective (https://www.gate.com/news/detail/18612681 - secondary, no data).
- **Claimed results:** none quantified. Raschke presents it as a high-probability continuation trade.
- **Rules as taught:**
  - Indicators: ADX(14) and 20-period EMA on the SAME chart (she used daily and intraday).
  - Setup (long): ADX > 30 and rising (strong trend), +DI > -DI (price trending up).
  - Wait for the FIRST pullback that touches the 20 EMA (not the 2nd or 3rd).
  - Entry: buy stop above the high of the bar that touched the EMA; if not filled, move it to the next bar's high
    while the setup is still valid.
  - Stop: below the pullback low (the low of the touch bar / swing low).
  - Exit: take profit at the prior swing high (retest of the high), or trail below the 20 EMA. Re-entry on later
    touches allowed by some sources while ADX stays > 30; others say first touch only.
  - Short = mirror.
- **Vague (test as versions):** (a) ADX must be > 30 at the touch, or just before the pullback started (ADX falls
  during the pullback); (b) "rising"; (c) touch = low <= EMA, or within x% / x ATR; (d) how many bars the buy stop
  stays live (1, 3, 5); (e) exit: prior swing high vs 2R vs trail under EMA vs N-bar time stop (pineify spec uses
  5 bars); (f) first touch only vs all touches; (g) SMA vs EMA; (h) timeframe.
- **Independent backtests:** none with numbers found. Pineify's spec page
  (https://pineify.app/tradingview/strategies/holy-grail-trading-strategy) lists the gaps; EBC
  (https://www.ebc.com/forex/holy-grail-trading-setup) notes ADX measures past strength only.
- **Red flags:** none commercial in the setup itself; rules leave order handling open.
- **Holding / frequency:** 1h chart: hours to 2 days; maybe 15-40 signals a year per side on NQ (estimate). 4h: 2-6
  days, ~5-15 a year. Move to prior swing high typically 1-3 ATR, i.e. 30-200+ NQ points at 1h in recent years -
  large vs cost.
- **Overlap with lab:** EMA, ADX-free pullbacks and "dip-in-uptrend" tested; Supertrend 15m survivor is trend-
  following. Difference: this needs an ADX>30 strong-trend regime AND a first pullback to the 20 EMA, with a stop
  entry (needs price to resume). Not tested.
- **Score: 4/5** - clear rules, decades of following, trend-pullback logic fits NQ; no independent numbers yet.

## 2. Raschke "Anti" (stochastic hook in the trend) -- SWING, 60 min and daily

- **Creator:** Raschke (*Street Smarts*; LBR trading manual). Big following among futures traders
  (NexusFi/futures.io threads https://nexusfi.com/thinkorswim/23724-anti-strategy-linda-bradford-rasche-2.html).
- **Rules as taught (book version):** Stochastic with %K period 7, smoothing 4, %D period 10 (LBR manual reportedly
  uses %D 12). Trend = slope of the slow %D line. Long setup: %D rising; %K pulls back (falls) against it, then hooks
  back up in the %D direction. Entry: buy stop above the high of the hook bar. Stop: below the pullback low.
  Exit: Raschke describes a quick 2-4 bar trade (a "1-2-3" thrust); trail or exit on the first stall.
- **Vague:** how far %K must drop (any dip vs below a level); %D slope over how many bars; entry bar validity;
  exact exit (2-4 bars time stop vs target 1x risk). The Right Trader version (https://therighttrader.com/learn/trading-strategies/anti-setup)
  uses 14,3 stochastic + 20 EMA slope + 2R / 8-bar time exit - NOT Raschke's settings (they say so).
- **Independent backtests:** none found.
- **Holding / frequency:** 2-4 bars, so on 1h about 2-4 hours; frequent (100+ a year on 1h). Average move small
  (1-2 bar ranges) - cost matters, especially p1. On 4h/daily holding becomes 1-3 days.
- **Overlap:** stochastic/RSI pullbacks tested as indicators in rounds 1-7 with ATR stops; this differs by using
  the %D slope as trend and a stop-entry on the hook.
- **Score: 3/5** - mechanical once parameters fixed, but sources disagree on parameters and no independent test.

## 3. Raschke/Connors "80-20" and "Turtle Soup" (false break of yesterday's extreme) -- day trade from a daily setup

- **Creator:** Raschke & Connors, *Street Smarts* (1995). Turtle Soup is one of the most-cited "liquidity grab"
  ancestors that ICT/SMC creators re-branded.
- **80-20 rules:** Setup day: opened in its top 20% of range and closed in its bottom 20% (long setup; reverse for
  short). Next day: price must trade below the setup-day low (book: by a market-specific number of ticks), then buy
  stop at the setup-day low (price returns inside). Stop: the low printed so far. Exit: same-day close or trail;
  book claims 80-90% chance of a follow-through the next morning, but Traders.com notes close higher only ~50%
  (https://technical.traders.com/tradersonline/display.asp?art=2414).
- **Turtle Soup:** new 20-day low made at least 3 bars after the previous 20-day low; buy stop at the old low the
  next day; quick exit or N-day time exit. Oxford Strategies tested it on 42 futures 1980-2011 and rated it "D"
  (https://oxfordstrat.com/?p=5614).
- **Vague:** tick offset for the probe; min range of setup day (TRT adds >= 10-day average range); exit (close vs
  next morning vs 1R).
- **Related independent stats:** NQ daily 2016-2026 (Phidias, https://phidiaspropfirm.com/education/liquidity-sweep):
  after a previous-day-high sweep that closes back below, next day closes lower 46.9% vs base 43.6% (+3.3 pts, 631
  cases); after a PDL sweep closing back above, next day up 55.3% vs base 56.4% (worse than base!). Close location of
  the day mattered more than the sweep.
- **Holding / frequency:** intraday to next morning; 80-20 bars are rare (~10-20 a year per side on NQ, estimate).
  Moves are a day's range fraction (50-300 NQ pts now) - OK vs cost.
- **Overlap:** lab tested prior-day ranges and "S&P buy after 3 down days" (near-miss). 80-20 adds the
  open-top/close-bottom bar shape + intraday false break; a real variation but evidence is weak.
- **Score: 3/5** - fully mechanical, old and famous, but the nearest independent data shows ~no edge.

## 4. Al Brooks High 2 / Low 2 (second-entry pullback with the 20 EMA) -- 5m to 1h; try 15m/30m/1h

- **Creator:** Al Brooks (Brooks Trading Course; YouTube ~212K subs / 9.4M views per Social Blade
  https://socialblade.com/youtube/handle/brookstradingcourse/achievements ; 3 Wiley books; course $399).
- **Claimed results:** Brooks says second entries are higher probability than first entries (his material gives
  rough probability estimates, e.g. https://www.slideshare.net/slideshow/brooksprobabilitiesdoc/258643754 )
  - no published tested win rate (https://therighttrader.com/learn/trend-analysis/two-legged-pullback).
- **Rules as taught:**
  - Context: market in a bull trend (price mostly above a rising 20 EMA, higher highs).
  - Pullback in two legs: leg 1 down, a bar goes above the prior bar's high (= High 1), leg 2 down, then the next
    bar whose high exceeds the prior bar's high = High 2.
  - Signal bar: ideally a bull bar closing near its high, near/at the 20 EMA.
  - Entry: buy stop 1 tick above the H2 signal bar. Stop: below the signal bar (or the leg-2 low).
  - Target: prior swing high, or 1-2x risk ("scalp" 1x, "swing" 2x / measured move).
  - L2 short = mirror in a bear trend.
- **Vague (versions):** trend definition (20 EMA slope? price above EMA for N bars?); what counts as a "leg"
  (Brooks' own counting is discretionary); max pullback depth; signal-bar quality; stop at signal bar vs leg low;
  target 1R / 2R / swing high; timeframe (Brooks trades ES 5-min).
- **Independent backtests:** none found. TradingView indicators exist
  (https://www.tradingview.com/script/YUixSlPL-Al-Brooks-Second-Entry/,
  https://cn.tradingview.com/script/W75pyN7b-Al-Brooks-H2-L2-MTF-Pro-Engine/) without stats. A test of Brooks'
  "90-minute" claim on ES (29 days) found only 59% vs the claimed ~90%
  (https://tradingview.com/chart/ES1!/nsWMvqn4-Debunking-Al-Brook-s-90-Minute-Theory-81-Win-Rate-Strategy).
- **Red flags:** heavily discretionary; selling course; "probabilities" are Brooks' estimates, not tests.
- **Holding / frequency:** 5m: minutes-hours, many a day (cost kills - TSB-style). 30m-1h: hours to 1 day,
  ~50-150 a year. 1h move to swing high ~1-3 bar ranges - OK vs cost on 1h; marginal on 15m in p1.
- **Overlap:** not tested. Close cousin of item 1 (pullback with resume trigger), but counts legs instead of ADX.
- **Score: 3/5** - huge following and coherent logic; "leg" counting needs a coded definition (e.g. bar-high
  breaks counted from the swing high), and no independent evidence.

## 5. Rob Hoffman Inventory Retracement Bar (IRB) -- 15m / 1h / daily

- **Creator:** Rob Hoffman (Become A Better Trader; multiple trading-competition wins; very popular indicator -
  many TradingView/NinjaTrader/ThinkorSwim ports, e.g. https://www.tradingview.com/script/khxEdmoy ).
- **Rules (as far as public sources agree):**
  - Trend: market in a trend; ports use a 20-bar EMA slope ("45-degree angle") - the EMA/angle are community
    interpretations, NOT confirmed Hoffman rules (WH SelfInvest summary
    https://www.whselfinvest.de/en/TT_13_rob_hoffman_irb_inventory_retracement_bar.php).
  - IRB (long): a bar in an uptrend whose open AND close are both at least 45% below its high (i.e. a bar that
    retraces against the trend inside itself).
  - Entry: buy stop above the IRB high; if a new IRB forms before triggering, it replaces the old one.
  - Stop/target: not public (Hoffman's paid "stop management"); community uses stop below IRB low, target 1.5-2R.
- **Vague:** trend filter; how long the order stays live; stop; target.
- **Independent backtests:** none found.
- **Holding / frequency:** 1h: hours-1 day, very frequent (several a week). Daily: days.
- **Overlap:** wickless candles (lab) studied candle shape; IRB is a bar-shape pullback trigger in a trend.
- **Score: 3/5** - the IRB itself is crisp and testable; trend/stop/target must be filled in by the lab.

## 6. Trader DNA "10/30 EMA pullback + Heikin-Ashi, with 1h trend" -- 15m entry (try 1h/4h too)

- **Creator:** Trader DNA (YouTube; video "EMA-Heiken Ashi | This is The Trading Strategy The Top 5% Use",
  https://www.youtube.com/watch?v=p7ZYrxZo_38). Subscriber count not found.
- **Rules (as coded by TSB):**
  - Higher timeframe (1h): 10 EMA above 30 EMA for longs (below for shorts).
  - Trading chart (15m): 10 EMA above 30 EMA.
  - Trigger: price dips into the 10 or 30 EMA and the bar closes back beyond it, on the first Heikin-Ashi candle of
    the trend colour.
  - Stop: last swing low. Target 2R (video gives other exit options). Invalidate if 10 EMA crosses back.
- **Independent backtest (TSB, https://traderssecondbrain.com/strategies/ema-heiken-ashi-pullback-trend):**
  MNQ, 3 years, costs included: 1,743 trades (11/week), win 40%, PF 1.11, max DD -31.8%, +114.6% at 1% risk;
  year 1 LOST (-$13k), years 2-3 won. Only 1 of 33 markets (Nasdaq) made money; 73 variants tried.
  Sister test, CCI +/-100 cross on a 10/30 EMA pullback (same creator, https://traderssecondbrain.com/strategies/cci-100-pullback-10-30-ema):
  376 trades, PF 1.20, DD -12.5%, positive every year; but only Nasdaq + Chevron of 34 markets; 5m/1h variants mixed.
- **Vague:** swing-low definition; HA used only for timing (fills must be at real prices, not HA prices - see red
  flags); exit choice.
- **Red flags:** Nasdaq-only, 3-year bull window, many variants (selection bias). HA candles in backtests give
  fake fills if the simulator uses HA prices (warning in https://in.tradingview.com/script/9z16eauD-Heikin-Ashi-Supertrend).
- **Holding / frequency:** 15m: 1-6 hours, ~500/yr (cost-heavy in p1). Swing version on 1h with 4h bias: ~100/yr,
  0.5-2 days.
- **Overlap:** EMA cross was tested; Supertrend 15m NQ survived. This is a pullback-in-trend with HTF filter,
  different from crosses. Worth running as the "swing" version (1h entry / 4h bias) to cut cost share.
- **Score: 4/5** - mechanical, independent positive (if weak, PF 1.1-1.2) on exactly our market; must clear p1.

## 7. Ezekiel Chew (Asia Forex Mentor) "50 EMA two-touch pullback + engulfing" -- 1h, held across days

- **Creator:** Ezekiel Chew, Asia Forex Mentor (large YouTube channel, sells courses). Video:
  https://www.youtube.com/watch?v=-Y26fS3DSB8
- **Rules (TSB coding, https://traderssecondbrain.com/strategies/50-ema-pullback-engulfing):** 1h bars; trend side
  of the 50 EMA; pullback with at least two candles touching the 50 EMA; entry at the close of an opposite-colour
  candle that engulfs the prior body and closes on the trend side; stop beyond the latest swing; target 2R; hold
  overnight until stop/target.
- **Independent result (TSB):** MNQ 3 years: 107 trades (0.7/week), win 37%, PF 1.18, DD -10.9%, +10% total
  (~3%/yr); year 1 lost. Only Nasdaq of 28 markets; 15m and 4h versions: 1 of 2 profitable. TSB verdict "not worth
  the risk".
- **Vague:** "trend" (impulse before pullback not defined); swing definition; how many touches; engulf body vs range.
- **Holding / frequency:** 1-5 days; ~35/yr. Moves large vs cost.
- **Overlap:** EMA pullback family (items 1, 4, 6). Adds a 2-touch "test" rule and an engulfing trigger.
- **Score: 3/5** - true swing, mechanical, independent but thin evidence (107 trades).

## 8. John Carter TTM Squeeze -- 1h / 4h / daily

- **Creator:** John F. Carter (Simpler Trading; *Mastering the Trade*). One of the most-used indicators on
  TradingView/ThinkorSwim; Simpler Trading markets it with "75%+ win rate" (vendor claim, no backtest:
  https://www.simplertrading.com/?p=811028).
- **Rules as taught (standard implementation):** Bollinger(20, 2.0) inside Keltner(20, 1.5 ATR) = squeeze ON (red
  dots). "Fire" = first bar the squeeze turns off after >= N bars on. Momentum = 20-bar linear regression of
  close minus the average of (20-bar midrange, 20 SMA). Long if momentum > 0 (and rising) at the fire; short if < 0.
  Exit: Carter's rule - exit when the histogram has 2 consecutive bars of fading momentum (or color change).
  Stop: beyond the squeeze range (common), or a fixed % / ATR. Carter prefers multi-timeframe agreement (e.g.
  hourly + daily squeeze in the same direction).
- **Vague:** min squeeze length (commonly taught: wait for several dots, e.g. 5-6+); exit (2 fading bars vs zero-cross); stop; whether to
  require HTF agreement; trend filter (50 EMA + ADX version at https://therighttrader.com/learn/indicator-strategies/ttm-squeeze-trading-strategy).
- **Independent backtests:** none rigorous. QuantConnect runs (unclear symbol/timeframe) 52% win / 32.7% DD;
  EliteTrader users report "poor to negative" intraday tests
  (https://www.elitetrader.com/et/threads/ttm-squeeze-indicator-users.118489/).
- **Holding / frequency:** 1h: 4-20 hours, ~40-80 fires a year; 4h: 1-4 days, ~15-25 a year. Moves after a fire
  often 1-3 ATR - OK vs cost.
- **Overlap:** Bollinger and Keltner tested separately with ATR stops; the compression->expansion with momentum
  direction and momentum-fade exit is not tested.
- **Score: 3/5** - fully codable with defaults; famous; no credible independent evidence either way.

## 9. Volatility-contraction breakouts: NR7 / Inside bar / ID-NR4 (Toby Crabel; Rayner Teo inside bar) -- 4h/daily

- **Creators:** Toby Crabel (*Day Trading with Short-Term Price Patterns*, 1990) - NR4/NR7/ID-NR4; popularised on
  YouTube by Rayner Teo (TradingwithRayner, roughly 1-2M YouTube subs - not verified) "Inside Bar Trading Strategy"
  (https://www.youtube.com/watch?v=N23YyEm9Mf4).
- **Rules:** NR7 = narrowest range of last 7 bars; ID-NR4 = inside bar that is also narrowest of 4. Buy stop above
  the bar high / sell stop below the low (often both, OCO), next bar(s) only. Stop at the other side. Exit: close of
  next day (Crabel) or 2R or trail. Rayner: only in a trend (close above 10 SMA), stop order above mother bar high,
  live 3 bars, stop below inside bar, 2R.
- **Independent results:** Rayner inside bar on 15m NQ (TSB, https://traderssecondbrain.com/strategies/inside-bar-breakout-trend):
  4,011 trades, win 34%, PF 0.91, -90%; S&P also -100%. Bulkowski: NR7 hits its measure rule only 43% of the time
  (https://thepatternsite.com/nr7.html). Quantified Strategies says NR7 on SPY daily "works reasonably well" and
  improves with one extra filter (paywalled, https://quantifiedstrategies.substack.com/p/nr7-trading-strategy-the-narrow-range-b35)
  - QS's SPY NR7 versions are usually MEAN-REVERSION longs (buy NR7 close below something), not breakouts.
- **Vague:** OCO both ways vs with-trend only; order life; exit.
- **Holding / frequency:** daily/4h: 1-3 days; NR7 occurs ~1 in 7 bars -> ~35/yr daily, ~100/yr 4h.
- **Overlap:** lab tested Donchian/ORB breakouts and prior-day ranges; NR7 is a contraction filter on a breakout -
  can be run as a filter on an existing breakout test (show inside-vs-outside trades per rule 6).
- **Score: 2/5** - mechanical, but the intraday version is clearly dead and the daily evidence is paywalled/mixed.

## 10. ICT Silver Bullet - JadeCap's version (sweep first, then the first FVG after 10:00 ET) -- 5m day trade

- **Creators:** ICT (Michael Huddleston; very large YouTube following, free 2022 mentorship) and JadeCap (Kyle Ng;
  podcast says ~$4.5M prop-firm payouts, https://chatwithtraders.com/episode/304-kyle-ng). Video "Simple ICT Silver
  Bullet Strategy | 70% Win Rate" (https://www.youtube.com/watch?v=_EQFJ_TLV58).
- **Rules (JadeCap / TSB coding):** 5m NQ. Before the setup, price must have swept a liquidity pool since midnight:
  Asian range (20:00-00:00 ET), London range (02:00-05:00 ET) or the 9:00 candle's high/low. Then take the FIRST
  3-candle FVG that forms 10:00-11:00 ET (or 14:00-15:00 ET), in the direction opposite the sweep (bearish gap needs a
  high taken first). Limit entry at the gap edge; stop beyond the first candle of the gap pattern (also described as
  "beyond the displacement candle"); target 2R; flat 15:55.
- **Independent tests:**
  - TSB (https://traderssecondbrain.com/strategies/ict-silver-bullet-first-fvg-after-10am): MNQ 3y, 1,566 trades,
    win 41% (not 70%), PF 1.16, DD -15.9%, positive all 3 years; held up on 2 of 34 markets (Nasdaq, Dow).
  - Same site, other creators' Silver Bullet versions: Simplify ICT all windows -93%; TTrades previous-hour sweep
    -49.5% (https://traderssecondbrain.com/strategies/ict-silver-bullet-previous-hour-sweep); ICT 3-4 AM -4.3%;
    Mulham -18%.
  - "Claude tested 25,000 ICT Silver Bullet versions" (YouTube, likely AI Pathways; summary
    https://gist.ly/youtube-summarizer/i-backtested-25000-ict-silver-bullet-trades): 16 years of 1-min NQ/ES; 1.7%
    of versions survived costs + luck correction + ES cold run. **Requiring a liquidity sweep was the only rule that
    consistently added edge; the special hours had no edge (10:00 window slightly negative); a simple daily bias
    beat 15m bias / market-structure shift.**
  - TradingView "ICT Silver Bullet Backtest" description (per search summary; the page I could open showed only
    settings): 2011-2026 ES/NQ 1-min with 2 ticks slippage + $4.50: hours not special, not profitable alone; the
    stop beyond the sweep extreme was the one variant that improved both ES and NQ out of sample.
- **Vague:** stop reference; min gap size; which sweep counts; one trade a day or more; bias filter.
- **Red flags:** "70%" title; rule drift between ICT videos; prop-firm affiliate marketing; limit fills on touch
  overstate results (lab's "through, not touch" rule matters here).
- **Holding / frequency:** 5-90 minutes; ~250/yr. Typical 2R target ~20-60 NQ points now, 5-10 in 2013 - cost-
  sensitive in p1.
- **Overlap:** lab tested "2 Breaks 1 Tap (FVG)" and "Daily FVG". New element: the prior-session sweep requirement
  and the 10:00 window. The 25k study says the sweep is the part to test, not the hour.
- **Score: 3/5** - mechanical, the most-tested ICT model; evidence is split and the edge, if any, is the sweep.

## 11. ICT/TJR "liquidity sweep -> market-structure shift -> FVG" (Judas swing / Power of 3 / AMD) -- 5m-1h; swing version on 1h/4h

- **Creators:** ICT; TJR (YouTube ~1.76M subs / 171M views, https://www.nexlev.io/youtube-stats/@tjrtrades);
  many SMC creators (Lewis Kelly, Smart Risk, The Trading Geek).
- **Rules (as taught, TJR/ICT):** Bias from 4h/1h structure and the nearest "draw on liquidity". Mark Asia high/low,
  London high/low, previous-day high/low. Wait for a sweep (wick through the level, preferably body back inside).
  Within a few bars, a break of the most recent opposite swing on 5m (BOS/MSS) with displacement. Enter on the
  retrace into the FVG created by that displacement; stop beyond the sweep extreme; target the opposite liquidity
  (other side of range / PDH-PDL) or 2R. Power-of-3/Judas: the early move from midnight/the open is the fake
  ("manipulation"), the day's real move is the other way.
- **Vague:** what counts as a sweep (wick only vs close back inside within N bars); swing length for BOS; min
  displacement; bias rule; which session's liquidity; time window.
- **Independent tests (mostly negative):**
  - TJR 5m BOS + FVG on MNQ: -90.5%, PF 0.88, 4,713 trades; lost on all 34 markets
    (https://traderssecondbrain.com/strategies/5-minute-break-of-structure-gap-continuation).
  - Power of 3 / Judas on 18 years of Dukascopy gold: coin flip (50.0% of 4,841 days); London break of Asia range
    continued slightly MORE than it reversed (54%) - https://www.mql5.com/en/blogs/post/778873
  - NQ swing-low sweeps vs baseline: 56.9% vs 57.1% - no edge (Tradeify).
  - NQ PDH/PDL sweeps: +3 pts / -1 pt vs base (Phidias, item 3).
  - Vendor: PickMyTrade TJR Asia-sweep on NQ: 348 setups, PF 1.35, win 45.7%
    (https://blog.pickmytrade.trade/tjr-trading-strategy-asia-sweep-backtest/) - vendor marketing.
- **Swing version worth considering:** on 1h/4h, sweep of the previous DAY's (or week's) high/low that closes back
  inside, followed by a close beyond the last opposite 1h swing; hold to the opposite side of the prior day's range or
  2R. Holding hours to 2 days, ~30-60 a year, moves 100+ NQ pts now.
- **Overlap:** lab tested FVG models and prior-day/overnight ranges. A real variation is the 1h/4h swing version
  with a close-back-inside sweep and an MSS confirm; but prior evidence says expect little.
- **Score: 2/5** - very popular, partly codable, but every quantified look finds the sweep alone is ~base rate.

## 12. Market Profile "80% rule" (value-area re-entry) -- day trade, 30-min TPO

- **Creators:** from Jim Dalton / CBOT Market Profile; taught by many futures YouTubers and Discords; dozens of
  TradingView scripts (https://www.tradingview.com/script/obF1eDaW-80-Rule-by-EV/).
- **Rules as taught:** if the session opens OUTSIDE yesterday's value area (70% of TPO/volume) and then two
  consecutive 30-min periods trade (or close) back INSIDE it, go with the re-entry; target the opposite VA edge;
  stop beyond the VA edge you re-entered / the day's extreme.
- **Vague:** "trade inside" vs "close inside"; TPO vs volume VA; RTH only or Globex; stop.
- **Independent stats:** Tradeify (https://tradeify.co/education/market-profile), 589 sessions ES+NQ 2024-2026:
  confirmed setups reached the far edge 25% (ES) / 28% (NQ) vs 27-29% for any outside open (no edge); rerun 551
  sessions: 27% / 26%. A TradingView script reports 41-50% on ES/NQ/YM 30-min (~300 signals each) - still far from
  80%.
- **Holding / frequency:** 1-5 hours; ~10% of days -> ~25/yr. Move = VA width (~0.5-0.65% of price) - OK vs cost.
- **Overlap:** prior-day ranges tested, not VA. Lab data is CFD minute bars - a TPO (time-based) VA is computable
  without real volume.
- **Score: 2/5** - mechanical and famous, but the two independent counts both say the "80%" is ~25-50%.

## 13. Brian Shannon anchored VWAP pullbacks -- SWING, 1h/daily (5-min for timing)

- **Creator:** Brian Shannon CMT (AlphaTrends; "godfather of anchored VWAP"; book *Maximum Trading Gains with
  Anchored VWAP*; large X following - count not verified; regular Yahoo Finance segments,
  https://sg.finance.yahoo.com/video/breaking-down-anchored-vwap-alphatrends-155349084.html).
- **Rules as taught (loosely):** anchor VWAP to meaningful events - swing low/high, earnings/gap day, start of
  year/quarter/week, YTD high. In an uptrend (price above rising 10/20/50 MAs on multiple timeframes, his "stage 2"),
  buy pullbacks that hold above the anchored VWAP from the last swing low and resume; stop on a close below that
  AVWAP; exit when price loses the AVWAP from the most recent high/breakout. One secondary rule: first pullback after
  the push above AVWAP that retraces <= 38.2% and holds (https://takeprofitapp.com/en/learn/anchored-vwap-trading).
- **Vague:** almost everything is discretionary: which anchor, what "holds" means, stop buffer. Codable versions:
  anchor = most recent confirmed swing low (N bars each side); trend = close > rising 50-bar EMA; entry = touch of
  AVWAP then close back above; stop = close below AVWAP - k*ATR; exit = close below the AVWAP anchored at the latest
  swing high, or 2R.
- **Independent tests:** none of AVWAP pullbacks on SPY/QQQ found. Related paper: Zarattini & Aziz session-VWAP trend
  on QQQ 2018-2023 (+126%, Sharpe ~0.7, DD 37% per a summary) - paper, not this setup.
- **Holding / frequency:** 1h: 1-5 days, ~20-40/yr. Large moves vs cost.
- **Overlap:** not tested (noise-band momentum used VWAP-like bands intraday).
- **Score: 2/5** - big name and a real swing idea, but the creator's rules are discretionary; lab must invent them.

## 14. Camarilla pivots (H3/L3 fade, H4/L4 breakout) -- day trade 5-15m

- **Creators:** Nick Stott (1989); heavily promoted by futures YouTubers and pivot-boss style courses (Frank Ochoa
  *Secrets of a Pivot Boss*). NQ idea posts e.g. https://www.tradingview.com/chart/NQ1!/LqM3QTGI-The-power-and-simplicity-of-Camarilla-Pivots/
- **Rules:** levels from prior day H/L/C: H3 = C + 1.1*(H-L)/4, H4 = C + 1.1*(H-L)/2 (L mirrors). Price opens between
  H3 and L3: fade H3 (short) / L3 (long), stop beyond H4/L4, target the opposite side or pivot. Price breaks H4/L4 with
  momentum: go with it, target H5/L5 or a trail, stop back inside H3.
- **Vague:** confirmation (touch vs close back inside); open location filter; time of day; target.
- **Independent tests:** none with numbers found (scripts exist: https://www.tradingview.com/script/MXkclJVM-Camarilla-Pivot-Points-V2-Backtest).
- **Holding / frequency:** 30 min - several hours; most days -> 150-250/yr. Fade targets ~0.3-0.5% - medium vs cost.
- **Overlap:** prior-day ranges tested (H3/H4 are fixed fractions of prior range around the close - a re-scaling of
  that). Low novelty.
- **Score: 2/5** - mechanical but nearly a re-parameterisation of tested prior-day-range rules; no evidence.

---------------------------------------------------------------------------------------------------------------------

## Also-rans (popular, but not worth a slot or already effectively tested)

- **Ichimoku cloud 4h** (Trading Rush and forex channels): no NQ test found; TrendSpider-affiliated test on DJ-30
  stocks: 10% win rate, under buy-and-hold 90% of the time (https://liberatedstocktrader.com/?p=54); QuantConnect
  energy replication failed to beat benchmark. Score 1.
- **RSI / MACD divergence on 1h-4h:** no quantified study found; divergence signals weakening, not reversal. Hard to
  code without look-ahead (pivots confirm late). Score 1-2.
- **Heikin-Ashi colour change systems:** "Secret Mindset" HA colour + RSI>50: -100% in TSB; HA only useful as a
  timing filter (item 6). Watch for HA-price fills. Score 1.
- **Stochastic RSI / stochastic + 200 EMA pullback** (Data Trader): -99.9% in TSB
  (https://traderssecondbrain.com/strategies/stochastic-pullback-200-ema). Score 1.
- **MACD + 200 EMA** (Trading Rush, "tested 100 times"): -79% TSB; lab already tested MACD. Score 1.
- **Data Trader first-4h-candle false break:** -97% TSB, 0 of 52 variations profitable. Score 1.
- **Al Brooks "90-minute rule" breakout:** 29-day ES test, 59% not 90%. Score 1.

---------------------------------------------------------------------------------------------------------------------

## Rules that (per evidence, not just claims) tend to make these work better

1. **Trade slower bars.** TSB's 70 tests: 1-5 min creator setups lost almost uniformly after costs; the survivors
   were 15m-1h pullbacks. Swing (1h/4h) versions of pullback setups are the natural lab test.
2. **Higher-timeframe trend agreement.** Trader DNA's 1h EMA filter for 15m entries, Carter's multi-timeframe squeeze,
   TJR's 4h/1h bias; the 25k Silver Bullet study found a SIMPLE daily bias beat complex structure-based bias.
3. **Require the sweep/false break - and put the stop beyond the sweep extreme.** The only rule that consistently
   added edge across 25,000 Silver Bullet versions; the stop beyond the sweep extreme was the one variant improving
   both ES and NQ out of sample. (But on daily bars a sweep alone is near base rate - it needs a trigger.)
4. **Close location beats the pattern.** Phidias: where the sweep day closed explained most of the "edge" (cf. the
   lab's buy-after-3-down-days near-miss; 80-20's open/close-in-top/bottom-20% rule uses the same idea).
5. **First pullback only, in a strong trend** (Raschke: first touch of the 20 EMA after ADX > 30; later touches
   weaker). Testable as first-touch vs all-touches.
6. **Time stops.** Raschke's Anti/80-20 are 2-4 bar trades; pineify's Holy Grail spec exits after 5 bars; Turtle Soup
   uses an N-day exit. If the trade doesn't work quickly, get out.
7. **Skip trades whose stop is too wide** (e.g. > 2 x ATR) - TRT's standard rule; keeps risk per trade even.
8. **Volatility contraction before breakouts** (squeeze / NR7 / inside bar) - claimed widely; evidence mixed; test as
   a filter on an existing breakout with removed-trade reporting.
9. **Stop-entry (price must resume) rather than limit-at-level** for pullbacks: Holy Grail, H2, IRB, Anti all use a
   buy stop above the trigger bar; limit-at-level fills are the ones that "fill on a touch" and overstate backtests.
10. **Check it is not just a long-only Nasdaq bull ride:** TSB's winners held on 1-2 of 34 markets and often lost in
    year 1. Report buys vs sells and run on ES/MES too.

## Mindset / discipline rules that come up again and again

- **Fixed small risk per trade** (0.25-1% of account; prop creators: risk a fixed $ amount) and **a daily loss limit**
  - stop for the day after 2 losses or after the max loss (JadeCap, TJR, most prop-firm creators).
- **One good trade a day / stop when the target is hit** (TJR, JadeCap): fewer, "A+" trades; walk away after a win.
- **Only trade your session/time window** (ICT kill zones, first 2 hours); do nothing outside it.
- **Wait for the second entry / confirmation; "if in doubt, stay out"** (Al Brooks); don't predict reversals in a
  strong trend (Brooks: "trade with the trend, most reversal attempts fail").
- **Be quick to admit you are wrong** (Raschke: if a trade doesn't work in a few bars, exit; never add to a loser).
- **Think in probabilities / accept losing streaks** (Mark Douglas *Trading in the Zone* is quoted by nearly every
  creator): a 40% win-rate 2R system will have 8-10 losses in a row regularly - the lab's longest-streak number is the
  thing to show the user before going live.
- **Journal every trade and backtest before trading live**; most creators push "backtest 100 trades" (Trading Rush
  style) - 100 trades is far too few (TSB shows how 100-trade "62% win" claims collapse at 1,000+ trades).
- **No revenge trading / no size-up after losses; avoid trading into big news** (CPI, FOMC) unless the plan says so.
- **Process over P&L** (JadeCap's podcast theme): judge days by whether rules were followed.

## Suggested shortlist for the lab (my order)

1. Holy Grail on 1h and 4h (score 4) - versions: first-touch vs all, exit swing-high / 2R / 5-bar time stop.
2. Trader DNA EMA 10/30 pullback with HTF bias, swing version 1h entry + 4h bias, plus 15m/1h as published (score 4).
3. Al Brooks H2/L2 on 30m/1h with a coded leg count (score 3).
4. TTM Squeeze 1h/4h with Carter defaults and 2-fading-bar exit (score 3).
5. Ezekiel Chew 50 EMA 2-touch + engulfing 1h (score 3) - cheap to add to the pullback family.
6. Silver Bullet JadeCap version with sweep requirement, and the 25k-study finding (sweep matters, hour doesn't) as
   declared versions (score 3).
7. Raschke 80-20 / Anti (score 3) if a mean-reversion slot is wanted.
Items 11-14 are worth declaring only as "expected null" checks; their independent evidence is already near base rate.
