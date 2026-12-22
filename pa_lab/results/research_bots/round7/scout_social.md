# Round 7 Scout S - YouTube / Instagram / TradingView / forums / independent testers (2026-12-22)

Web research only. No lab market data was read. Every number below comes from a creator or a third party, not
from the lab. "Independent" means someone other than the creator coded the rules and published the results.
None of these outside tests is as strict as the lab's: none has the p1/p2/p3 split, the slot shuffle or the
family-wise count.

Checked against CLAUDE.md, round6/BRIEF.md, round7/BRIEF.md, ontology/MEMORY.md (+ MEMORY_DETAILS.md where it
pointed), TRIALS.csv family names, round3/scout_social.md and round6/scout_social.md. Nothing below repeats an
earlier scout card unchanged. Where a card is close to a lab test, the overlap and the actual difference are both
stated.

---------------------------------------------------------------------------------------------------------------------

## 0. Read this first

### 0.1 What the outside testers found in 2025-26 (this changes the priors)
1. **Krueger Algorithms (kruegeralgorithms.com/en/research, about 130 pre-registered studies on index CFDs: NQ,
   SPX, Dow, DAX and FTSE, 2015-2026, with spread and slippage).** This is the most careful independent tester
   found, and nearly all of its intraday results are negative after costs:
   - Zarattini-Aziz 5-min ORB: gross +0.131 R on NQ (paper reproduced), **net +0.002 R**. Negative in 2015-17 everywhere.
     (https://www.mql5.com/en/blogs/post/776235)
   - Gao-style intraday momentum (first half hour predicts the last): gross slope zero or negative on Nasdaq,
     S&P and Dow. Removing the overnight gap takes every slope to zero; the trade loses 1-3 bp a day net.
   - None of 963 time-of-day/calendar windows is positive net. ML intraday: none of 79 reaches net t > 2.
     Intraday climax fade: -4.4 bp. EMA(9) x VWAP: +1.35 bp net (t 1.1). TWAP pullback on trend days: -0.12 R.
     "Liquidity zones as magnets": reached first 49.6% vs 49.8-50.2% on a random market. Two midday breakouts:
     negative. **Second break of a range: negative in every setup.** Closing and opening auction imbalances: no edge.
   - **Their own backtest chain booked up to +0.51 R a trade on a RANDOM market** (corrected Sep-Oct 2026). After
     the fix, none of 25 breakout rule/market pairs beat a random market (mean -0.08 R net). Lesson for the lab:
     the random-walk check (CLAUDE.md 7d) is essential, not a formality.
   - Their one positive US-index result is daily: **RSI(2) dip buying on index CFDs, +48 bp a trade net in the
     2019-2026 holdout (t 3.6)** (/en/research/rsi2-dip-buying-index-cfds-holdout). That agrees with the lab's
     IBS / dip findings. Buying weakness near the close is still the most durable edge on offer.
2. **Trader's Second Brain (TSB), now 70 tests.** Nine are positive; seven of the nine are Nasdaq setups from 2023-26
   (already covered in rounds 3 and 6). New this round: **René Balke's gold "time-range breakout" (+128%, PF 1.40, 793
   trades, 54% wins, 50 of 51 variants positive)**. It is the one TSB winner with an Asian-session range and resting
   stop orders, and it has not been tried on NQ (card 4). The forex London-breakout tests all lose (-6.5%, -38%,
   -92.5%, -26.8%). Candle Range Theory loses -82.9% and the Lewis Kelly 5-rule SMC loses -40.8%.
3. **The 83-strategy MNQ/QQQ test (dev.to, Dec 2026).** Two survived the first pass, a 15-min ORB and a 3-down-days
   daily rule. On 16.2 years of real NQ the ORB fell to **t = -0.15 for 2010-2020**. The holdout had been reused 62
   times (https://dev.to/subtleblurr/i-backtested-83-trading-strategies-two-survived-255n).
4. Put together: **day trades from the 09:30 open have now failed in four independent long-history tests**
   (QuantConnect pre-registered ORB, Krueger, dev.to, TSB year-1 losses). This round's cards therefore lean towards
   (a) trades that ENTER at the close and exit the next morning (the dip edge in its shortest form), (b) sessions the
   user is awake for, and (c) a handful of different mechanisms (pair reversal, implied-vol bands, news). The usual
   ORB/IB/ICT ideas get low scores.

### 0.2 When the user is awake (Sydney vs New York; this matters for "place it before bed")
| Period (approx.) | Gap | NY 09:30 open = Sydney | NY 16:00 close = Sydney | Awake for (NY time) |
|---|---|---|---|---|
| early Nov - 2nd Sun Mar | 16 h | 01:30 (asleep) | 08:00 (awake) | 15:00 - 08:30 |
| 2nd Sun Mar - 1st Sun Apr, and Oct | 15 h | 00:30 (just going to bed) | 07:00 (waking up) | 16:00 - 09:30 |
| 1st Sun Apr - 1st Sun Oct | 14 h | 23:30 (awake) | 06:00 (asleep) | 17:00 - 10:30 |

So "act at the 16:00 close" is easy by hand only from October to March. From April to September the close falls at
06:00 Sydney, and the order then needs a Trade-at-Settlement order (available on E-mini NQ/ES; check whether your
broker offers it on micros/nanos) or a TradingView alert sent to the broker. The reverse holds for the 09:30 open:
it can be done by hand from April to September. Every card states this.

### 0.3 Costs on the new nano contract
The NNQ tick is 0.5 Nasdaq points (twice the MNQ tick), so a 1-tick slippage on each side costs **1 point a round
trip in slippage alone** before commission, against about 0.5 for MNQ. Day trades with small targets are hurt about
twice as much on NNQ. The cards below with large average trades (1, 2, 3, 6, 8) are the ones that can stand NNQ costs.

---------------------------------------------------------------------------------------------------------------------

## Ranked list

| # | Strategy | Family | Hold | Trades/yr (est.) | Before-bed orders? | Score |
|---|---|---|---|---|---|---|
| 1 | Overnight dip hold: weak close in, out before 08:30 ET (QuantifiedStrategies) | dip, overnight | 1 night | 20-50 | Entry by hand Oct-Mar; exit by hand 08:25 ET | 4 |
| 2 | Weak-morning-flow reversal: 2 days of weak first 30 min, buy the close (Quantpedia OFI) | order-flow proxy dip | 1 night | 30-60 | Same as 1 | 3 |
| 3 | Dip-day resting limit, flat by the close (limit-entry dip as a day trade) | dip, limit | hours | 15-30 | Limit placed at the prior close | 3 |
| 4 | Asian time-range breakout with resting OCO stops, flat at the NY close (René Balke, TSB) | session breakout | 1-17 h | 150-220 | Yes, placed ~23:05 ET (15:05 Syd) | 3 |
| 5 | NQ-vs-ES overnight-gap reversal pair, open to close (Della Corte et al.; Quant Returns) | relative reversal | 6.5 h | 50-120 | Needs automation Oct-Mar | 3 |
| 6 | Implied expected-move band fade (VXN/VIX x price / sqrt 252), resting limits | implied-vol band | hours | 40-90 | Yes (anchored to prior close) | 2 |
| 7 | 08:30 ET news straddle (CPI / NFP), OCO bracket | event breakout | minutes-hours | 24-36 | Yes, at 08:25 ET = 00:25 Syd | 2 |
| 8 | Initial balance: midpoint side + narrow-IB gate + 0.5x/1x extension target | IB | 1-5 h | 100-150 | Needs automation | 2 |
| 9 | NQ/ES SMT divergence at prior-day or overnight extremes (ICT) | cross-market sweep | hours | 30-60 | Needs automation | 2 |
| 10 | ATR volatility-expansion breakout, 15-30m, ES short-only / NQ with daily filter (Unger contest) | vol breakout | hours | 50-100 | Stop orders possible | 2 |
| 11 | ORB only on high relative-volume opens (QQQ volume) | ORB + volume gate | hours | 40-60 | Needs automation | 2 |
| 12 | Noise area with a streak-based "fast alpha" entry timer (Concretum, Feb 2026) | intraday momentum | hours | ~150 | Needs automation | 2 |
| 13 | NYSE TICK extreme fade on non-trend days | breadth/order-flow | minutes | 300+ | Needs automation | 1 |

---------------------------------------------------------------------------------------------------------------------

## 1. Overnight dip hold - buy a weak close, sell before 08:30 ET (or at the open)  (Score 4)
- **Creator / source:** QuantifiedStrategies (Oddmund Groette), several posts and paid strategies:
  "3 lower closes, buy the close, sell next open"
  (https://quantifiedstrategies.substack.com/p/8-night-strategies-trading-overnight);
  "5-day-low open that closes above its open, sell next open"
  (https://quantifiedstrategies.substack.com/p/the-5-day-low-overnight-trading-strategy-b35); QQQ overnight
  strategies #9, #10 (end of month), #22 (https://www.quantifiedstrategies.com/product/strategy10/ ,
  /product/strategy22/). Related: TradeMachine "overnight drift + mean reversion in an uptrend" on QQQ
  (https://trademachine.substack.com/p/strategy-exploiting-overnight-drift). Price Action Lab found that exiting a
  SPY mean-reversion system at the close instead of the next open added about 3% a year
  (https://priceactionlab.com/Blog/?p=34084), which shows how much of the dip edge is in the first hours.
- **Popularity:** high. QS is the most-read retail quant site, and "overnight edge" posts get re-shared constantly.
- **Claimed:** SPY 3 lower closes, close to open: 643 trades since 1993, +0.13% a trade, 65% wins, worst drop 8%.
  Holding to the next close: +0.24% a trade, 60% wins, worst drop 17%. QQQ end-of-month overnight: 192 trades,
  +0.18%, 61% wins. TradeMachine QQQ (about 2-day holds): 823 trades, PF 1.51, 55.9% wins, worst drop 13%.
- **Independent:** Krueger's RSI(2) index dip (+48 bp net, holdout 2019-26) supports the dip part. The lab's own
  "overnight-only holding" (every night, no condition) failed costs, and Krueger's every-night CFD test is about
  zero. So the **condition** has to carry the edge. No independent test of the conditional close-to-open version found.
- **Exact rules (to declare):**
  - Signal at the 16:00 ET close (from 15:59 data for a by-hand entry): versions (a) 3 lower closes in a row;
    (b) IBS < 0.2 (close in the bottom 20% of the day's range); (c) the day opened at a 5-day low and closed above its
    open; (d) (a) or (b) only in the last 3 days or first 2 days of the month (QS #10). Optional VIX/VXN stretch gate
    (VXN above its 10-day mean), since the user liked dip + VIX.
  - Entry: at the 16:00 close (TAS, or a market order in the last minute).
  - Exit versions: (i) 08:25 ET market (the user is still awake Oct-Mar; nothing at the 08:30 news); (ii) 09:30 open
    (CME futures have no opening auction for micros, so use the 09:30 1-minute open); (iii) 03:00 ET London open;
    (iv) a resting limit at close + k x ATR(10) (k 0.2/0.4) with the time exit as a fallback.
  - No stop (round 6: tight stops hurt mean reversion), or a disaster stop of 2 x ATR(10) as one version.
- **Vague parts:** the QS "variant we trade" (0.35%/trade) is not public. The exit time is the main choice. Declare
  (i)-(iv) as the grid.
- **Hold:** about 16.5 hours (one night, with the 17:00-18:00 ET halt inside it). **Trades a year:** about 20 for (a) and
  about 50 for (b).
- **Before bed:** entry by hand Oct-Mar (08:00 Sydney); Apr-Sep needs TAS or an alert. Exit (i) by hand at 00:25
  Sydney Oct-Mar; exit (iv) is a resting order.
- **Overlap with the lab:** IBS, Double 7s, 3-Day H/L and Multiple Days Down use the same triggers but hold close to close until strength.
  Overnight-only holding is the same exit with no trigger. **New here: trigger plus a fixed night-only exit.** That
  cuts the hold from days to hours, which is the round-7 day-trade ask.
- **Red flags:** SPY, not NQ. 0.13% of a 2013 NQ (~2,700) is ~3.5 points against a 1.12-point cost, so p1 will be tight;
  the Nasdaq's higher volatility may help. Long-only results partly ride the market's overnight drift, so it must beat
  every-night holding and a random-night placebo. The Feb-May 2013 data hole affects any overnight hold.
- **Score 4:** it uses the lab's most durable edge, has a large average trade for its hold, needs few parameters,
  and is easy by hand for half the year.

## 2. Weak-morning-flow reversal - two days of weak opening 30 minutes, buy the close  (Score 3)
- **Source:** Quantpedia, "Can weakening morning order flow predict SPY reversals?" (2026, Algoseek trade-and-quote
  minute data, Apr 2021 - Apr 2026) (https://quantpedia.com/can-weakening-morning-order-flow-predict-spy-reversals/).
- **Claimed:** going long at the 15:59 close after the 09:30-10:00 order-flow imbalance (trades at ask minus trades at
  bid) **fell two days in a row**, then holding overnight or to the next close, beat buy-and-hold and two price
  benchmarks on Sharpe and drawdown. One or three days was weaker. The numbers are only in images, and no costs are
  given. **No independent test.** Five years, one market.
- **Why it is interesting:** it is a real order-flow idea, and Quantpedia also printed a **price-only benchmark the
  lab can test**: "two-day negative opening-30-minute return reversal". Dukascopy has no real volume, so:
  - Version A (testable now): first-30-min return (09:30-10:00) below zero two days in a row -> buy at 16:00.
  - Version B (QQQ/SPY minute volume, if the lab has it): first-30-min signed-volume proxy (volume on up minutes
    minus volume on down minutes, i.e. a tick-rule OFI) falling two days in a row -> buy at 16:00. Label it a "volume
    proxy", not true OFI.
  - Exits as card 1: 08:25 ET / 09:30 open / next 16:00 close. Long only (the paper is long only).
  - Combination version (the user likes original mixes): A **and** today's IBS < 0.5.
- **Hold:** one night (or one day). **Trades a year:** about 60 for A alone and 30 with the IBS gate.
- **Before bed:** like card 1. The signal is known at 10:00 ET; only the 16:00 entry needs the user or TAS.
- **Overlap:** shares card 1's exit engine. The weak-morning trigger is new to the lab (the noise area uses the morning
  for momentum, not as a dip signal).
- **Red flags:** 5-year in-sample with no costs; the "two days" choice was picked; the OFI form cannot be checked on
  CFDs. Expect version A to look like a weaker IBS.

## 3. Dip-day resting limit, flat by the close  (Score 3)
- **Source:** the Alvarez limit-entry idea (round 6 card 4; the lab's "stretch limit" near-miss holds for days).
  Supporting evidence that the first hours carry the edge: Price Action Lab's exit-at-close result (above) and
  Quantifiable Edges' 2013 note that SPY 1%+ gap-downs more often recover intraday
  (https://quantifiableedges.blogspot.com/2013/06). Day-trade framing is this scout's own.
- **Exact rules:** on a dip day (IBS < 0.2 or RSI(2) < 10, optional VXN stretch as in the kept dip + VIX), place a
  **buy limit at today's close - k x ATR(10)** for tomorrow, k in {0.25, 0.5, 0.75}, good from 18:00 ET Globex to the
  next 15:55 ET. Exit versions: the same day's 15:55-16:00 close; a resting target at the entry + 0.5/1.0 ATR; or the
  same-day close OR target, whichever comes first. No stop, or one disaster stop at 1.5 ATR. Limits fill only when
  traded through (CLAUDE.md rule 2); report the touch-only variant.
- **Vague parts:** whether the overnight session counts for the fill. Declare both (Globex+RTH vs RTH only).
- **Hold:** 1-20 hours. **Trades a year:** 15-30 (dips about 40/yr x fill rate).
- **Before bed:** the limit is placed at the prior close (by hand Oct-Mar), and the target rests. Only the "flat at
  close" exit needs TAS or an alert.
- **Overlap:** strong (same dip and limit as stretch-limit). The day-trade exit is the only change. This answers
  round 7's "hold less than a day" for the user's favourite family.
- **Red flags:** few trades; a limit fill on a falling day selects the worst days (adverse selection); a same-day exit
  may give up most of the bounce, which round 6 found usually takes 1-3 days.

## 4. Asian time-range breakout with resting OCO stops, flat at the NY close (René Balke, TSB-tested on gold)  (Score 3)
- **Creator:** René Balke (YouTube, EA coder, prop-firm content). TSB test:
  https://traderssecondbrain.com/strategies/gold-time-range-breakout . NQ cousins without results: "Asian Breakout
  AutoBot (NASDAQ, S&P 500, Gold)" (https://in.tradingview.com/script/slqi9xMe/), "London Session Breakout"
  (https://www.tradingview.com/script/JkVblAXK/).
- **Popularity:** high in the EA and prop crowd. The TSB page is one of its few positive tests.
- **Claimed vs independent:** TSB (independent) on gold, 3 years: 793 trades, 54% wins, PF 1.40, +128% at 1% risk,
  worst drop -13.5%, positive every year (+17.8k, +38.1k, +72.6k), **50 of 51 variants positive**. **Platinum lost
  every year (-88k)**, and TSB did not run it on NQ/ES. The FX London breakouts of the Asian range all lose on TSB.
- **Exact rules (TSB's reading, ported):**
  - Range: 36 five-minute candles from 01:05 London time (= 3 hours). For NQ declare three windows: (a) 20:05-23:05 ET
    (Tokyo morning, the gold window), (b) 18:00-02:00 ET (whole Asia session), (c) 02:30-03:00 ET (pre-London).
  - Orders: buy stop at the range high, sell stop at the range low, **one buy and one sell a day at most, one position at
    a time** (TSB: "first candle closing beyond" also listed; test stop-touch and close-confirmed as two versions).
  - Stop: 1% of price from entry in the gold version. For NQ, versions: the far side of the range; 0.5 / 1.0 x ATR(14) of daily.
  - Target: none (exit at the end of the day), or 2R / 3R versions (TSB says a TP change helped, but that is hindsight).
  - Exit: 16:55 or 18:55 server time in gold; for NQ use 16:00 ET (RTH close) and 11:30 ET as two versions.
  - Skip day: the range is already wider than the stop distance (gold rule) -> skip.
- **Hold:** 1-20 hours. **Trades a year:** about 150-220 (both sides can fire).
- **Before bed:** **the best-placed card for this user.** The range ends 23:05 ET = 15:05 Sydney (summer), so the OCO is
  set by hand in the afternoon. The exit at 16:00 ET = 08:00 Sydney is by hand Oct-Mar (a time-exit or alert Apr-Sep).
- **Overlap:** lab "overnight range break/fade" (on_range, Bot B) used the WHOLE overnight range at the 09:30 open and
  died; "overnight drift at the European open" died. New here: an early-Asia range, trades allowed through Asia/London,
  one position, an all-day hold.
- **Red flags:** gold-specific mechanics (Asia physical flows); only 3 years; platinum failed; London breakouts on FX all
  lose. NQ in Asia hours is thin, so the range is small and costs are a larger share in p1.

## 5. NQ-vs-ES overnight-gap reversal pair, open to close  (Score 3)
- **Source:** Della Corte, Kosowski & Wang, "Market closure and short-term reversal" (2015; futures from 1982,
  summary https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/) and the Quant
  Returns 2026 re-test "Overnight mean-reversion" on ES, YM, NQ, EMD, NKD and RTY, 2007-2025
  (https://quantreturns.substack.com/p/overnight-mean-reversion).
- **Claimed:** Quant Returns says the close-to-open -> open-to-close (CO-OC) reversal "leads on return, significance and
  risk-adjusted performance" among the variants on index futures, but the futures numbers are only in images. For
  stocks the paper's CO-OC Sharpe is very high (24) gross. CXO notes the effect is **much weaker in futures than in
  stocks**. Commissions are included, but slippage is not given.
- **Exact rules (two-leg version for MNQ/MES):** at 09:30 ET compute g = (NQ overnight return) - beta x (ES overnight
  return), with beta from 60-day daily returns. If g > +k x its 60-day std, **short NQ, long ES** (beta-weighted, e.g.
  1 MNQ vs 2-3 MES by dollar volatility); if g < -k, the reverse. Exit at 16:00. k in {0.5, 1.0, 1.5}. Optional third
  leg RTY (M2K) as in the paper. A one-leg version (trade only NQ in the reversal direction when g is extreme) is
  for comparison.
- **Hold:** 6.5 hours. **Trades a year:** 50-120 depending on k.
- **Before bed:** entry at the 09:30 open is by hand Apr-Sep (23:30 Sydney) and needs an alert Oct-Mar; the exit at
  16:00 is the reverse. Both legs can be sent by one TradingView alert.
- **Overlap:** none. The lab has never run a two-market spread. Gap fade on NQ alone (i16) failed, but this is a
  RELATIVE gap, which strips out the market's direction.
- **Red flags:** 4 commissions + slippage per trade; the NQ-ES spread is small, so the cost share is large (needs
  a big k); market-neutral results are naturally lower; lab data must line up the two opens to the minute.

## 6. Implied expected-move band fade (VXN/VIX)  (Score 2)
- **Source:** the 0DTE / options crowd's "daily expected move" (price x VIX / sqrt(252), or VIX1D), very popular on
  X/YouTube. Krueger's descriptive study: **the S&P close lies inside one expected move around the prior close on
  80.8% (2015-22) and 81.9% (2023-26) of days, against 68% if implied vol were fair. VIX overstates the move by about
  0.75x.** VIX1D is closer at 73.8% (https://kruegeralgorithms.com/en/research/expected-move-vix1d-vix9d-vix-shorter-maturity-forecasts-better).
  There is no trading test and no costs.
- **Exact rules:** EM = prior close x VXN(prior close) / 100 / sqrt(252) (VIX for ES). Resting **sell limit at prior
  close + k x EM, buy limit at prior close - k x EM**, k in {0.75, 1.0, 1.25}, valid 09:30-15:30. Target: prior close
  or the halfway point. Stop: k + 0.5 EM. Exit: 15:55. Day-type gate as a version: skip when the prior day already
  closed outside its EM (trend continuation risk).
- **Hold:** 1-6 hours. **Trades a year:** 40-90.
- **Before bed:** yes. Every level is known at the prior 16:00 close, so the whole bracket can rest overnight. Only the
  15:55 flatten needs a time-exit/alert.
- **Overlap:** the noise fade (i15) lost in every version, and the previous-day high/low fade died. Both used price-based
  bands. New here: an **implied** band that is known to be too wide on average. This matches the "volatility
  known before the trade" lesson.
- **Red flags:** the 81% is about the CLOSE, not intraday touches, and days that reach the band are disproportionately
  trend days (the noise-area edge is the mirror image). Expect it to lose on exactly the days the noise area wins. Run
  it only with the mirror test reported.

## 7. 08:30 ET news straddle (CPI, NFP)  (Score 2)
- **Source:** prop-firm education (Tradeify, fxnx, NexusFi "trading economic data releases"), TradingView "News
  Straddle" (https://www.tradingview.com/script/5DPF8xfy/). Descriptive stats only: Tradeify, 97 events Jul 2024 -
  Nov 2026, **CPI release-hour range median 38.6 ES points (2.9x a normal hour), 181 NQ points**; the pre-release 2-hour
  direction matched the release-hour direction only 55% of the time (https://tradeify.co/education/news-trading).
- **Claimed vs independent:** no P&L test anywhere. Everyone warns about slippage on the stop entries.
- **Exact rules:** on CPI and NFP days (calendar known ahead), at 08:29:30 ET place an OCO: buy stop at the 08:00-08:29
  high + b, sell stop at the low - b (b = 0.1 x ATR(14) of 5-min). Stop at the other side of the range (or 1R fixed),
  target 2R / 3R or 10:00 ET time exit. Version: "wait for the 08:30 one-minute candle to close, then bracket its range".
- **Hold:** minutes to 1.5 hours. **Trades a year:** 24 (CPI + NFP), 36 with PPI.
- **Before bed:** **yes, ideal timing.** 08:25 ET = 00:25 Sydney in Nov-Mar, right before the user's bedtime.
- **Overlap:** none (the lab has no event-day intraday test; pre-FOMC drift was daily).
- **Red flags:** the lab's minute CFDs cannot model news slippage (1-second spikes, gaps through stops). Use the "bad
  fills" run (+2 ticks) as the MAIN run, and add +4 ticks. Only about 24 events a year, so the luck tests will be weak.
  Good as an add-on, not a main system.

## 8. Initial balance: midpoint side + narrow-IB gate + extension target  (Score 2)
- **Sources:** "NQ Stats" (nqstats.com, scripts https://in.tradingview.com/script/mtbb3Y9x/ , NQ IB Odds
  https://in.tradingview.com/script/SCdiy4ty/), Trevor Trades 10-year IB dashboard
  (https://trevor-trades.vercel.app/initial-balance), edgeful "IB by rejection" (78% claim, vendor).
- **Claimed (descriptive):** ES 10 years: when the 10:30 close is above the IB midpoint the IB high breaks 83.5% of
  the time (base 67%); below the midpoint the IB low breaks 94.9% (base 72%). NQ: 83.3% / 78.2%. Narrow IB (<12 ES points):
  breaks 78-82%; wide IB (>25): 52-58%. 84% of breaks happen within 30 minutes.
- **Exact rules:** at 10:30 ET, if close > IB mid, buy stop at IB high + 1 tick; if below, sell stop at IB low. Only when
  the IB width is in the bottom tercile of its 60-day history (known at 10:30). Stop at IB mid. Target 0.5x or 1.0x IB
  beyond the break, else exit at 15:55. One trade a day.
- **Hold:** 1-5 hours. **Trades a year:** 100-150.
- **Before bed:** needs automation (10:30 ET).
- **Overlap:** heavy. Bot B's ib_range (break/fade, 12 versions) died at the first screen; round 6 card 13 was the
  same family. New parts: the midpoint-side direction and the narrow-IB gate.
- **Red flags:** "break probability" is a touch statistic, and a level close to price is touched often on a random
  walk too (Krueger's magnet result). The midpoint stat is conditional on where the 10:30 close sits, so there is a
  touch bias; a random-walk run is essential. Low score.

## 9. NQ/ES SMT divergence at prior-day or overnight extremes (ICT)  (Score 2)
- **Source:** ICT "SMT divergence", hugely popular with NQ prop traders. Scripts: SMT Engine
  (https://www.tradingview.com/script/wI3S3liZ/), many others. **No published P&L test anywhere** (the SMT Engine author
  says outright that it grades nothing).
- **Exact rules (to make it mechanical):** 09:30-11:30 ET, 5-min bars. Bull SMT: NQ trades below its prior-day low (or
  overnight low) while ES stays above its own (or vice versa), and then NQ closes a 5-min bar back above the swept
  level -> buy at that close. Stop: the sweep low - 1 tick (round 3: "stop beyond the sweep extreme" was the one ICT rule
  that helped). Target: the opposite overnight extreme, 2R, or 15:55. Mirror for shorts. One trade a day.
- **Hold:** 1-5 hours. **Trades a year:** 30-60.
- **Before bed:** needs automation.
- **Overlap:** the Turtle Soup / pdhl fade died (one market). New here: the second-market non-confirmation, an order-flow
  style "who is really selling" check the lab has never used.
- **Red flags:** no evidence at all; the ICT family has a terrible TSB record; Dukascopy NQ and ES timing must line up.

## 10. ATR volatility-expansion breakout on 15-30m (Unger Academy "strategy of the month")  (Score 2)
- **Source:** Unger Academy contest, Nov 2025 winner: **short-only intraday ES 30-min breakout triggered by an ATR
  expansion**, best years 2022 and 2025; runner-up NQ 15-min breakout with a daily data2 filter
  (https://ungeracademy.com/?p=8911). Andrea Unger is a 4-time World Cup trading champion. Code is paywalled, and the
  results are in images (author-reported, coach-reviewed, not independent).
- **Exact rules (a reasonable reading; declare it as the lab's own version):** a 30-min bar whose true range is
  > m x ATR(20 of 30-min bars), m in {1.5, 2.0}, and closes in its bottom quarter -> sell stop at its low; stop at its
  high; target 1.5R / 2R or 15:55 exit; once a day; 10:00-14:30 ET. Long mirror reported separately (Unger's point is
  that the short side works on ES because down-moves are faster).
- **Hold:** 1-5 hours. **Trades a year:** 50-100.
- **Before bed:** the stop order sits under the trigger bar, so it still needs automation.
- **Overlap:** Supertrend Day Trade (passed) and Crabel stretch (near-miss) are both volatility breakouts; the short-only
  ES framing is new.
- **Red flags:** the rules are guessed; contest winners are picked from many entries (survivorship); short-only on a rising
  index needs the buys-vs-sells split and a 2022-only check.

## 11. ORB only on high relative-volume opens  (Score 2)
- **Source:** Zarattini, Barbon & Aziz "stocks in play" (relative volume took the ORB from 29% to 1,637% on single
  stocks). Index ports on TradingView (ORB Volume Confirmation https://www.tradingview.com/script/CEhSfPK2/).
- **Independent:** **negative for the index.** QuantConnect's pre-registered NQ ORB with a volume filter: -0.33 Sharpe out
  of sample, and "futures volume picks other days than QQQ volume" (Sharpe -0.31 with futures volume)
  (https://www.quantconnect.com/forum/discussion/21814/). QuantInsti's QQQ rebuild: "take out that one Monday and the
  classic version loses money".
- **Rules:** 5- or 15-min ORB; trade only when QQQ first-5-min volume / its 14-day same-time mean > 2.0 (baseline excludes
  today); stop at the other side; exit 15:55.
- **Overlap:** ORB control died; 15m ORB + NR4 is a near-miss. New only the volume gate (QQQ volume, labelled).
- **Red flags:** see Independent above. A cheap add-on to the existing ORB engine; not a slot of its own.

## 12. Noise area with a streak-based "fast alpha" entry timer (Concretum, Feb 2026)  (Score 2)
- **Source:** Pagani & Zarattini, "Improving performance with fast alphas: a tactical overlay for intraday trend trading"
  (https://concretumgroup.com/quantip-improving-performance-with-fast-alphas-a-tactical-overlay-for-intraday-trend-trading/).
  SPY 5-min, 2007-2026. A streak-based 5-min mean-reversion signal (gross 31.9% CAGR, Sharpe > 2, but loses after
  costs) used only to TIME the noise-area trades: wait for a short counter-move before entering. Net Sharpe 0.87 -> 0.99,
  CAGR +2%/yr. Author-reported; the exact streak rule is in the PDF.
- **Rules (to declare after reading the PDF):** noise-area signal as in the lab's near-miss; delay the entry until the
  first 5-min bar against the signal (streak of n = 1/2/3 counter bars), entry at its close; same exits.
- **Overlap: heavy.** Round 6's "noise area with a pullback entry" (i14) failed (p1 0.28 < 0.3; the plain entry was
  better). Only worth it if the streak rule differs clearly from i14's pullback.
- **Red flags:** +0.12 Sharpe from the authors themselves is a small gain; i14 already says no.

## 13. NYSE TICK extreme fade on non-trend days  (Score 1)
- **Source:** decades-old floor-trader method; NexusFi guide (https://nexusfi.com/a/indicators/nyse-tick-index-futures-trading),
  TradingView TICK scripts. Claimed "good for 4-8 ES ticks". Enter after TICK pulls back 300-400 from a +/-1000 print,
  only when the day is not a trend day.
- **Independent:** none with P&L.
- **Red flags:** needs USI:TICK history (not in the lab); targets of 1-2 ES points against 1.12 NQ-point-equivalent
  costs; minute-level timing. Listed because the brief asked for order-flow proxies. Not worth a slot.

---------------------------------------------------------------------------------------------------------------------

## Also looked at (not worth a slot)
- **Opening Drive Continuation NQ (TradingView Z5y0ybw1):** the author's own figures are 39-41% wins, **PF 0.92 over 3 years,
  ~flat last year** (https://in.tradingview.com/script/Z5y0ybw1/). Dead by its own numbers.
- **First-hour momentum (10:30 -> close if the first hour is up; Rogue Quant):** the "69% of up-first-hour days close above
  the open" claim counts the first hour's own move (it is built in); the author says it broke after 2019. Krueger's replication finds no
  edge on Nasdaq. The lab's late-day momentum is dead too (https://roguequant.substack.com/p/i-found-a-one-hour-edge-in-the-s).
- **London-open false-break reversal (TSB):** loses on 11 of 12 FX pairs
  (https://traderssecondbrain.com/strategies/london-breakout-false-break-reversal). Folded into card 4 as a version at most.
- **Candle Range Theory (Smart Risk), Lewis Kelly 5-rule SMC / Asia sweep, Brad Goh sweep + OB:** TSB -82.9%, -40.8%, -80.1%.
- **VWAP standard-deviation band fade, previous-day POC / value area as magnets:** round 6 scored the VWAP fade 1. New
  evidence is negative: Krueger "liquidity zones as magnets" = random; TWAP pullback -0.12 R; the "Overnight Halfback"
  script finds the overnight midpoint is touched about as often as chance (https://www.tradingview.com/script/Voz93BU6/).
  The 80% rule is round 3.
- **NQ Stats hourly sweep probabilities (prior-hour high/low taken):** touch statistics with no P&L; same random-walk problem.
- **Automated Trading Strategies (Substack), Alpha Algo, Algomatic, OnlyQuants:** NQ/ES systems with PF 1.1-1.9, but 1-year
  windows, paywalled rules, or both. Not reproducible.
- **Edgeful reports (gap fill, IB, ORB):** vendor statistics over 6-12 months; marketing.
- **Concretum "should intraday trend followers care about GEX":** paywalled; needs SPX options data. Round 6 already used VIX
  as the volatility gate.
- **Krueger "late breakouts after an early whipsaw" (+0.335 R):** retracted by its author (random-market chain error).

## Rules of thumb from this sweep (for the declarations)
1. **Random-walk check first.** An honest professional tester booked +0.5 R a trade on a random market by mistake. Run
   the lab's random-walk simulator on every new intraday engine before looking at real results (CLAUDE.md 7d).
2. **Touch statistics ("X% of the time price reaches Y") are not edges.** Compare every "level" idea with the same
   distance on a random walk (cards 6, 8, 9).
3. **Enter at the close, exit next morning** is the one day-trade-length form with outside support (the dip edge).
   Cards 1-3 should share one engine, and their exits should be compared with the lab's close-to-close IBS on the same days.
4. **Day-type known before the trade** (VXN, implied expected move, narrow IB, event calendar) is still the only filter
   kind outside testers keep reporting as helpful. Report the removed days.
5. Report results per contract for **MNQ and NNQ** for every intraday card (the NNQ tick doubles slippage in points).

## Suggested order for round-7 testers
1. Cards 1 + 2 + 3 (one shared "dip, out by next morning / by the close" engine; cheap; uses the lab's best edge).
2. Card 4 (Asian range OCO; the best-placed by-hand day trade) and card 6 (implied band fade, with its mirror).
3. Card 5 (NQ-ES pair; new mechanism; needs a two-market simulator).
4. Card 7 as an add-on with heavy fills; cards 8-11 only if slots remain; 12-13 skip unless the PDF/TICK data appear.
