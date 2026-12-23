# Round 8 Scout S - YouTube / Instagram / TradingView / forums / independent testers (2026-12-23)

This is web research only. No lab market data was read, and every number below comes from a creator or a third party,
not from the lab. "Independent" means someone other than the creator coded the rules and published the results. None
of these outside tests is as strict as the lab's: none has the p1/p2/p3 split, the slot shuffle or the family-wise
count, and most cover only 2015-2026 or less.

Read first: CLAUDE.md, round8/BRIEF.md, round7/BRIEF.md, MARKETS_GOLD_ASX.md, ontology/MEMORY.md, and the round3,
round6 and round7 scout_social.md files. I also read round7/t2/i12_asia_range (the NQ Asian-range test, dead) and
round8/scout_designs.md (Scout C), so that each overlap is named. No earlier scout card is repeated unchanged.

---------------------------------------------------------------------------------------------------------------------

## 0. Read this first

### 0.1 What outside testers say about gold and the ASX (it sets the priors)
1. **Most retail gold day trades lose after costs when someone else codes them.**
   - Trader's Second Brain (TSB) gold tests: Silver Bullet on gold **-96.4%**, Brad Goh BOS + engulfing **-88.6%**, Umar
     Punjabi Asia sweep then BOS **-44.3%**, 5-minute US-session pin-bar scalp **-45.4%** (PF 0.67, 0 of 27 variants
     positive). **The one gold winner is René Balke's time-range breakout** (+128%, PF 1.40, 793 trades, 50 of 51
     variants positive; the same rules on platinum lost $88k). https://traderssecondbrain.com/strategies
   - MQL5 "1,321 gold strategies, 5 years of prop-firm data" (vendor author, real per-minute spread, no commission;
     a bar that touched both stop and target counted as a loss): only 14% of the frequent variants were profitable
     after spread, and the median lost -0.057 R. Out of sample (picked on 2022-24, scored on 2025-26), **the breakout
     families held up and the bounce families failed**: M15 Donchian +72R -> +37.8R; Asian-range breakout +31.6R ->
     +18.7R; London 30-min breakout +16.4R -> +14.7R; NY 30-min breakout +60.7R -> **-8.4R**; RSI and Bollinger
     bounces collapsed (M5/M1 RSI bounce -62R). https://www.mql5.com/en/blogs/post/782288
   - MQL5 "400+ variants on gold" (t >= 3.3 bar in both 2016-21 and 2022-26, real spread + $0.07/oz + stop slippage):
     **nothing passed**. Unger hourly breakout 0.000 R (random entries did better), Larry Williams volatility breakout
     lost in every 2016-21 variant, SMC first candle -0.20 R (same as a coin flip), and the Asian box +0.035 R ("real
     but too small"). "Many gold breakouts lost in 2016-2021 and only worked in 2022-2026."
     https://www.mql5.com/en/blogs/post/777404
   - Krueger Algorithms (about 134 studies, Dukascopy minutes + real ticks, 2015-2026): all 18 Asia-session breakout
     configurations lose (gold, Australia, Hong Kong, Japan; -0.007 to -0.093 R); LBMA gold fix best cell +0.69 bp
     gross against ~1.15 bp cost; gold NFP/CPI trades are a minute-bar fill artefact; gold long before CPI +15.7 bp in
     the search period and **-5.7 bp in the holdout**; Crabel NR7 on gold flips negative in the holdout; round numbers
     on gold repel price *less* often than placebo levels; daily gold trend rules are "long beta".
     https://kruegeralgorithms.com/en/research
2. **The one gold pattern with a structural story is WHEN it rises.** Gold has gained in Asian hours and lost or gone
   nowhere in New York hours: COMEX gold since 2020 Asia +51%, London +2%, New York +5% (fx_Vladi on TradingView);
   2026 to 18 Nov, overnight +8% vs New York -23%; WGC H1 2026: Asia +13%, Europe -1.3%, US -15%. A Copenhagen thesis
   (Donati & Jung 2019) found the same "hat shape" over a longer window, with Sharpe up to 1.61 before costs. The
   catch: an MQL5 tournament of 49,448 rules found the 18:00-03:00 New York gold long only **from about 2019**
   (2011-mid 2020: +0.07 bp a trade, t 0.06). That is the lab's p1. See card 2.
3. **The ASX has almost no published independent tests.** No outside study of an SPI or ASX 200 day trade after
   costs turned up. The nearest are: (a) Krueger's Australia 15-minute opening-candle breakout loses (-0.05 to -0.09 R
   on ticks; random market the same); (b) a pre-registered GitHub study (vazxanana/macro-dashboard PR #913) on Tokyo
   and Hong Kong found that trading the US session's direction from the Asian cash open loses (-0.041 R, t -5.3 on
   2,679 days; worse than random signs). "The lead is already in the opening gap... the Asian session then slightly
   reverses." The reverse trade's gross return was about the size of costs (0.04% a round trip); (c) Krueger's index
   event day: Australia +12.6 bp in the search period, -3.5 bp in the holdout. So the ASX cards below are
   mechanism-led. The lab would be the first honest test of them.
4. **Costs per trade, as a share of price (state these in each declaration):**
   | Market | Contract | Round trip used here | About this much of price |
   |---|---|---|---|
   | Nasdaq | MNQ | $0.62/side + 1 tick/side = ~1.12 pts | ~0.005% at 21,000 |
   | Gold | MGC ($10/pt) | $0.62/side + 1 tick (0.10)/side = 0.324 pts ($3.24) | ~0.012% at 2,700; 0.008% at 4,000 |
   | ASX 200 | SPI AP ($25/pt) / mini AM ($5/pt) | A$3/side + 1 pt/side = 2.24 pts AP / 3.2 pts mini | ~0.026% AP, ~0.037% mini at 8,600 |
   **An SPI day trade costs about 5 times as much as an MNQ day trade, as a share of price** (the mini about 7 times).
   ASX day trades need an average move well above 0.1% a trade. Gold costs about 2 times MNQ.

### 0.2 Sydney clock for these markets (AEDT = UTC+11 early Oct to early Apr; AEST = UTC+10 otherwise)
| Event | New York | Sydney, Nov-Mar | Sydney, Apr-Sep |
|---|---|---|---|
| Gold Globex reopen | 18:00 | 10:00 | 08:00 |
| Shanghai Gold Exchange open (01:00 UTC) | 20:00 / 21:00 | 12:00 | 11:00 |
| London open 08:00 London | 03:00 | 19:00 | 17:00 |
| Late London morning | 05:00-07:00 | 21:00-23:00 | 19:00-21:00 |
| COMEX pit open / close | 08:20 / 13:30 | 00:20 / 05:30 | 22:20 / 03:30 |
| Gold daily close (OANDA/CME day) | 17:00 | 09:00 | 07:00 |
| SPI day session / ASX cash open / ASX close auction | - | 09:50-16:30 / 10:00-10:10 / 16:10 | same |
(The weeks around the March/April and October DST changes shift by an hour. Simulators must use real time zones.)

---------------------------------------------------------------------------------------------------------------------

## Ranked list

| # | Strategy | Market | Hold | Trades/yr | Placed from Sydney | Score |
|---|---|---|---|---|---|---|
| 1 | Asian-range -> London breakout, resting OCO, flat by the NY afternoon (Balke / MQL5) | Gold | 2-12 h | 190-260 | By hand ~15:00-17:00 Syd; exit by bracket/alert | 4 |
| 2 | Asia-hours gold long: buy 18:00 NY, sell 03:00 NY, Mon-Thu | Gold | 9 h | ~195 | Fully by hand (10:00 -> 19:00 Syd in summer) | 3 |
| 3 | Gold month-end: long the last 2 trading days of the month | Gold | 2 days | 12 | By hand at the 09:00 Syd close | 3 |
| 4 | SPI day session fades the Wall Street gap (and the night-only mirror) | ASX | 6 h | 60-250 | Fully by hand 10:10 -> 16:10 Syd | 3 |
| 5 | London first-30-minute breakout | Gold | 1-10 h | ~200 | OCO by hand 19:30 Syd (summer) | 2 |
| 6 | Late-London 15-min reference candle, first break only (Krueger) | Gold | 1-10 h | ~200 | OCO by hand ~21:15-23:15 Syd | 2 |
| 7 | 15-30 min Donchian breakout, both sides, flat at the day end | Gold | hours | 150-250 | Needs automation | 2 |
| 8 | ASX index event day: short into the closing auction | ASX | 30-60 min | ~8 | By hand 15:10-16:12 Syd | 2 |
| 9 | Quad-witching Friday: fade the settlement open (NQ/ES) | NQ/ES | 6.5 h | 4 (12 with monthly OPEX) | Needs automation, or by hand Apr-Sep | 2 |
| 10 | ASX end of financial year: buy late June, sell mid-July | ASX | ~2 weeks | 1 | By hand | 1 |
| 11 | Gold short into COMEX options expiry | Gold | ~5 days | 12 | By hand | 1 |

The brief asked for new NQ/ES ideas too. Only card 9 is new and honestly defensible. Every other NQ/ES idea found this
round is already in MEMORY (as dead or as a near-miss) or was refuted outside the lab (section "Also looked at").

---------------------------------------------------------------------------------------------------------------------

## 1. Gold Asian-range -> London breakout with resting OCO stops, flat by the NY afternoon  (Score 4)
- **Creators / links:** René Balke (YouTube, EA coder) "time-range breakout", tested independently by TSB:
  https://traderssecondbrain.com/strategies/gold-time-range-breakout . A separate MQL5 EA author's "London Breakout on
  Gold": https://www.mql5.com/en/blogs/post/777540 . Asian-range family result in the 1,321-strategy study:
  https://www.mql5.com/en/blogs/post/782288 . Open TradingView versions: "London BreakOut Classic"
  (https://in.tradingview.com/script/Fh42LHOM-London-BreakOut-Classic) and "SuperBreak Elite ORB Gold London & NY".
- **Popularity:** probably the most-coded gold rule in the EA and prop crowd.
- **Claimed vs independent:**
  - TSB (independent of Balke), 3 years: 793 trades, 54% wins, PF 1.40, +128% at 1% risk, worst drop -13.5%, every year
    positive (+17.8k, +38.1k, +72.6k), 50 of 51 one-rule variants positive. Platinum lost every year.
  - The MQL5 EA author (settings chosen on 2023-25): PF 1.38 and 1.37 on two brokers' real ticks (715 trades, ~49%
    wins, worst drop 17-19% at 1% risk); 2026 out-of-sample PF 1.61 on 157 trades. Costs are not stated.
  - The 1,321-strategy study: Asian-range breakout +31.6R in 2022-24, then +18.7R in 2025-26 out of sample.
  - **Against:** Krueger's Asia/gold breakouts lose on real ticks (but they used a tiny 15-min candle with a trailing
    stop, not a 3-5 hour range held to the afternoon); the 400-variant tester found the Asian box only +0.035 R; and
    "gold breakouts lost in 2016-2021". Every positive test covers 2021-2026, a strong gold bull market.
- **Exact rules (two declared versions plus a small grid):**
  - Range A (Balke/TSB): the high/low of 36 five-minute candles, 01:05-04:05 London time (the TSB text says "01:05 London";
    its checklist says 03:05-06:05 EA server time, the same thing on a GMT+2/+3 server).
  - Range B (MQL5): the high/low of 03:00-08:00 server time = 01:00-06:00 London.
  - Orders, placed when the range ends: buy stop at the range high, sell stop at the range low (B adds "a small
    buffer": use 1 tick). A: one buy and one sell a day at most, one position at a time. B: one trade a day and OCO
    (the fill cancels the other order).
  - Stop: A = 1% of price from entry (skip the day if the range is already wider than 1%). B = the other side of the
    range, capped at 0.6% of price; skip if the range is < 0.30% or > 1.60% of price.
  - Target: A = none (TSB used 10R, i.e. effectively none); B = 2.5R, with the stop moved to break-even at 1.5R.
  - Exit: A = 16:55 London (TSB) or 18:55 (video). B = 21:00 server = 19:00 London. Declare 16:55 and 19:00 London.
  - Vague parts: TSB's "first candle closing beyond" vs a touch of the stop. Declare both, as in round 7 i12 ("touch"
    and "close5"). Report the touch-fill variant for B's target.
  - Suggested grid: range {A, B} x entry {touch, close5} x stop {A-1%, B-far-capped} x target {none, 2.5R+BE} x exit
    {16:55, 19:00 London} = 32 versions.
- **Hold:** 2-12 hours. **Trades a year:** ~190 (B) to ~260 (A).
- **Placed from Sydney:** the range ends 04:05 London = 15:05 Sydney (summer) or 17:05 (B = 17:00 summer / 16:00
  winter), so the OCO is set by hand in the afternoon. The exit falls at 03:55-06:00 Sydney (asleep): use a bracket
  (A's 1% stop; B's 2.5R target) and a TradingView alert-to-broker or broker time-exit for the flat-at-time rule. On
  MGC the user's broker must allow stop orders overnight (CME Globex does).
- **Overlap with lab tests:** the same mechanics were tested on NQ in round 7 (i12, DEAD: p1 Sharpe 0.12, the S&P lost).
  This card is the market it was built for, with the creator's own windows (London-anchored, not Tokyo 20:05 NY).
  Scout C's D6 (London-morning noise-area drive) is a different trigger in a nearby window. Report the correlation.
- **Cost check:** gold's average daily range is ~1.2-1.5%. At 2,700 a 0.6% stop is ~16 pts = $160 of risk on 1 MGC
  against a $3.24 round-trip cost (2% of the risk). Cost is not the problem here; the regime is.
- **Red flags:** every positive test is 2021+. Platinum failed. FX London breakouts all lose on TSB. The 400-variant
  tester's "+0.035 R" suggests the true edge is thin. Pick on p1 (2013-2021), where the lab will most likely find
  the weak years. Run the random-walk check (Krueger's own chain once booked +0.5 R on a random market).

## 2. Asia-hours gold long: buy at 18:00 New York, sell at 03:00 New York, Monday-Thursday  (Score 3)
- **Sources:** MQL5 "49,000 rule variants after spread and swap - the one gold timing rule that survived"
  (https://www.mql5.com/en/blogs/post/779464); fx_Vladi on TradingView, "Since 2020, almost all of gold's gains came
  [outside] New York" (https://www.tradingview.com/chart/GC1!/Of97JHNW-Since-2020-Almost-All-of-Gold-s-Gains-Came-While-New-York-Was-A/);
  WGC session split via Sound Money Report / Kitco (https://soundmoneyreport.substack.com/p/asia-bought-the-hour-america-sold);
  Donati & Jung, CBS thesis "Gold price dynamics around the clock"
  (https://research.cbs.dk/en/studentProjects/gold-price-dynamics-around-the-clock/); QuantifiedStrategies GLD
  overnight (https://quantifiedstrategies.substack.com/p/a-quantitative-look-at-the-gold-overnight).
- **Popularity:** a hot topic in 2026 gold commentary ("Asia buys, America sells"). Few people trade it mechanically.
- **Claimed vs independent:** MQL5 (Deriv data, Jan 2011 - Oct 2026, 1.5 x live spread + commission + swap): 2,489
  trades, +2.74 bp a trade, t 2.86. **First 60% (2011 - mid 2020): +0.07 bp (t 0.06); last 40%: +5.49 bp (t 3.57).**
  By weekday: Mon +3.0, Tue +5.6, Wed -1.1, Thu +3.5 bp. The 17:00 and 19:00 entries are near zero. Adding Sunday
  evenings drops it to +1.56 bp. A 2% stop turned it into a loss. fx_Vladi warns that "buying at the open and selling
  at 03:00 does not hold up after costs and slippage" (no figures). The CBS thesis has a longer sample, with Sharpe up
  to 1.61 *before* costs.
- **Exact rules:** Mon-Thu, buy at the 18:00 New York reopen (first minute's open, or the 18:00 bar close; declare
  the 18:05 close as a fill-safe version, because the reopen minute is wide), sell at 03:00 New York. No stop as
  published (declare a 1.0 x daily ATR disaster stop as a version, reported, never picked on). Versions: entry
  {18:00, 18:05}, exit {02:00, 03:00, 08:00 New York}, days {Mon-Thu, Mon-Fri incl. Sunday}. That is 12. Also report
  the mirror (short 08:30-17:00 New York, the "US hours fall" leg) as information only.
- **Hold:** 9 hours. **Trades a year:** ~195.
- **Placed from Sydney:** perfect for this user. Summer: buy 10:00, sell 19:00 Sydney. Winter: 08:00 -> 17:00. Both by
  hand, or a resting order with a time exit. MGC Globex reopens at 18:00 New York (17:00 Chicago).
- **Overlap:** the lab's "overnight-only holding" (NQ) and "overnight drift at the European open" (NQ) are dead, but
  those were stock-index nights. Scout C's D5 (Gold Asian Relay) is the same window, *conditioned on a weak COMEX day*.
  The outside evidence says the condition adds nothing: a pre-registered GitHub study found the New York move does not
  predict gold's Asian session either way (correlation -0.004 since 2016; fade, follow and big-day fade all 0 of 3,
  inside the placebo band; https://github.com/vazxanana/macro-dashboard/pull/923). **Run this unconditional version
  next to D5** so the lab can see whether D5's filter removes losers.
- **Cost check:** the MQL5 gross +4.4 bp against ~1.2 bp MGC cost (at 2,700) leaves ~3 bp, about $8 a trade on 1 MGC.
  It is thin, so report 2x cost and "bad fills" (+2 ticks a side = +0.4 pts) carefully.
- **Red flags:** **it was flat for 2011-2020, which is almost exactly the lab's p1.** It will most likely fail the p1
  screen, and that would be the honest answer: a 2019+ regime (Asian central-bank and Chinese buying), not a
  permanent edge. Wednesday negative = noise. Worth one cheap run because it is the best-placed rule this round, and the
  per-year table answers the user's question "is it regime or edge?". Do not rescue it with filters.

## 3. Gold month-end: long the last two trading days of each month  (Score 3)
- **Source:** Seasonax via Interactive Brokers Traders' Insight, "How does gold perform around the turn of the month"
  (https://www.interactivebrokers.com/campus/traders-insight/securities/commodities/how-does-gold-perform-around-the-turn-of-the-month/).
  Calendar background: Gulseven (arXiv 2003.11027), January strong / July weak for gold.
- **Claimed:** 1998-2023, gold "rises particularly strongly in the two days before the start of the month",
  ~32% annualised on those days vs < 8% for gold overall. The effect appears only since 2006, and the author says "the
  effect is there, but it's not strong". **Independent:** none found. (Krueger's "month-end effect" on indices: no edge,
  but bigger moves on month-end days.)
- **Exact rules:** buy at the gold daily close (17:00 New York) of the 3rd-last trading day of the month; sell at the
  17:00 close of the last trading day (2 days held). Versions: hold {last 2, last 3, last 2 + first 1 of the new month}
  x entry {17:00 close, 13:30 COMEX settlement} = 6. Use gold's own trading calendar (CME holidays).
- **Hold:** 2 days. **Trades a year:** 12 (about 156 over 2013-2025; that meets the 30-per-period bar in p1 only).
- **Placed from Sydney:** by hand at 09:00 Sydney (summer) / 07:00 (winter), the 17:00 New York close. Easy.
- **Overlap:** the lab's turn-of-the-month tests were on stock indices (dead / beaten by holding). Not tested on gold.
  The lab's month-end dash-for-cash is a stock dip rule.
- **Cost check:** if the claim is right, ~0.2% a trade against 0.012% cost. That is a large average trade.
- **Red flags:** a single vendor statistic; "since 2006" means a regime; it is long-only in a market that rose ~4x since
  2015, so it must beat a random 2-day long on gold (report the random-days baseline, like the round 7 CPI test).
  Possible reasons: month-end ETF/fund rebalancing or physical-demand timing. Neither is established.

## 4. SPI day session fades the Wall Street gap, with the night-only mirror  (Score 3)
- **Sources / evidence:** Lou, Polk & Skouras, "A tug of war: overnight versus intraday expected returns" ("day
  destroys the night": intraday returns revert past overnight returns; https://personal.lse.ac.uk/polk/research/TugOfWar.pdf);
  Knuteson, "Strikingly suspicious overnight and intraday returns" (arXiv 2010.01727: the S&P/ASX 200 ETF shows a large
  overnight gain and a large intraday loss, ~1990-2020); the GitHub study above on Tokyo/Hong Kong (following the US
  direction from the Asian open loses, t -5.3; the reversal is gross ~= costs; https://github.com/vazxanana/macro-dashboard/pull/913);
  a Southampton PhD thesis (opening reversal significant mainly after *negative* overnight returns;
  https://eprints.soton.ac.uk/452387/1/PhD_thesis.pdf). Aussie retail framing: "the ASX opens with the gap already
  priced in by the SPI overnight" (forex.com, npfinancials, Motley Fool morning notes).
- **Popularity:** "follow Wall Street" is the most common Australian morning-note frame. Fading it is the contrarian
  version, but it is the one with evidence.
- **Claimed vs independent:** no ASX test after costs exists. The nearest (JP/HK, 0.04% cost) says follow loses and
  fade is about break-even. The SPI round trip (~0.026% AP) is cheaper than that 0.04%, which is the only reason this
  is not a 2.
- **Exact rules:**
  - Gap = SPI price at 10:10 Sydney (after the staggered ASX open ends) minus the previous SPI day-session close at
    16:30 (or minus the 16:10 auction-time price; declare one). Scale it by the SPI's 20-day ATR (completed days).
  - Fade: if gap >= +k x ATR, sell at the 10:10 bar close; if gap <= -k x ATR, buy. Exit at the 16:10 bar close (before
    the closing-auction flow), or at 16:29 as a version. k in {0.25, 0.5, 1.0}; sides {both, buy gap-downs only}.
    Disaster stop {none, 1 x ATR}. That is 3 x 2 x 2 x 2 = 24 versions.
  - Mirror leg (information only, not picked): hold SPI long from the 16:29 close to the next 09:55 (the "night" that
    Knuteson's ASX ETF panel shows as positive). It must be compared with buy-and-hold.
- **Hold:** ~6 hours. **Trades a year:** ~250 at k=0.25 both sides; ~60-80 at k=1.0.
- **Placed from Sydney:** fully by hand while awake (10:10 entry, 16:10 exit). A resting stop can be placed at entry.
- **Overlap:** Scout C's D3 "Sydney Relay" (buy the US-driven gap-down after a weak US close, out by the ASX close) is
  the buy-gap-downs-only version conditioned on the US close. **This card supplies D3's outside evidence and its
  unconditioned, both-sides baseline.** Run them side by side so D3's US-close condition is judged on what it removes.
  The lab's NQ "opening gap fade on stress days" died (p1 0.24), but that was a US open with US news. This is a change
  of who is trading across the hand-over (US -> Australia), which is exactly where the lab's notes say reversals live.
- **Cost check:** the ASX 200's average intraday range is ~0.8-1.0%. A gap fade needs ~0.1%+ a trade to clear 0.026%
  (AP) or 0.037% (mini). Report AP and mini separately.
- **Red flags:** the data. Check round8/DATA.md: AUSIDXAUD is a CFD that may quote the SPI night session thinly or with
  odd hours; the 10:10 "cash open" must exist in the minute data. The ASX opens staggered by ticker (10:00-10:09), so
  10:00-10:09 prints are stale. Do not anchor on them. The index dropped on ex-dividend days (Feb/Mar, Aug/Sep). The
  SPI price is adjusted for that by the market, but a price CFD might not be, so a "gap-down" on a big ex-dividend
  morning is fake. Exclude or flag those days.

## 5. Gold London first-30-minute breakout  (Score 2)
- **Source:** the "London 30-minute breakout" family in the MQL5 1,321-strategy study (+16.4R in 2022-24, +14.7R in
  2025-26 out of sample; https://www.mql5.com/en/blogs/post/782288). Popular YouTube "London open gold" setups (many
  creators; most add discretionary FVG/retest parts that TSB shows lose).
- **Against:** MQL5 "Should you chase the London open on gold?" (HFM M5, Jun 2018 - Nov 2026, 2,158 days, no costs):
  following the 08:00-09:00 London hour's direction was a coin flip (49.1% further at 13:00, *below* baseline); the
  stop-and-close version made +$0.13 (buys) / +$0.48 (sells) a trade before a $0.20 median spread; large first hours
  slightly *reverse* (46.6%) (https://www.mql5.com/en/blogs/post/780305). London-to-NY follow-through: 51.3%, inside
  chance (https://www.mql5.com/en/blogs/post/784160). The NY 30-minute breakout went from +60.7R to -8.4R.
- **Exact rules (vague in the source; declared here):** range = 08:00-08:30 London. Buy stop at its high, sell stop at
  its low, OCO, one trade a day. Stop = the other side of the range (version 0.5 x ATR14). Target {none, 2R}. Exit
  {12:55 London, i.e. before the 13:20 London = 08:20 NY COMEX open; 16:00 London}. Skip if the range > 0.5 x ATR14.
  2 x 2 x 2 = 8 versions.
- **Hold:** 1-8 hours. **Trades a year:** ~200.
- **Placed from Sydney:** OCO at 08:30 London = 19:30 Sydney (summer) / 17:30 (winter). Awake. The exit at 12:55 London
  = 23:55 Sydney: by hand most nights, or a time exit.
- **Overlap:** a near neighbour of card 1 (same London-open break, much smaller range), so the two are correlated.
  Report the correlation. Scout C's D6 follows the London morning with a noise band. Pick only one of the three for the
  book.
- **Red flags:** small range = cost and whipsaw sensitive (the MQL5 "real-tick" author: tight-stop gold breakouts get
  "repeatedly punished"). The chase study already says the first-hour direction carries nothing. Score 2 because the
  only positive evidence is one vendor's family-level number.

## 6. Gold late-London 15-minute reference candle, first break only  (Score 2)
- **Source:** Krueger Algorithms "Reference candles on FX and gold" (https://kruegeralgorithms.com/en/research/fx-gold-reference-candle-scan).
- **Claimed (independent, but flagged by its own author):** gold's 05:00-07:00 New York (late London morning) cell:
  **+0.26 R a trade net (t 11.5), positive in both 2015-2020 and 2021-2026**; first break only (+688R) vs both breaks
  (-709R). Exit at 16:00 New York changes little (+0.234 R). The Shanghai-open candle loses (-0.10 R). **But** these R
  levels come from the older backtest chain that booked positive R on a random market. On the corrected chain, none of
  25 breakout setups beat a random market (mean -0.08 R). Verdict on the page: "No edge" (not proven).
- **Exact rules:** reference candle = one 15-minute candle in the 05:00-07:00 New York window (declare 05:00, 05:45 and
  06:30 starts). After it closes: buy stop at its high, sell stop at its low, first break of the day only, no entry after
  3 hours. Stop = the other side of the candle. Exit: Krueger trails (break-even at 0.5R, trail 1.0R, step 0.5) to
  local midnight. Since the lab found trails and break-even do nothing or hurt intraday, declare {trail as published,
  no trail + 16:00 NY exit, 2R target + 16:00 exit}. 3 x 3 = 9 versions.
- **Hold:** 1-10 hours. **Trades a year:** ~200.
- **Placed from Sydney:** the candle closes 21:15-23:45 Sydney (summer) / 19:15-21:45 (winter), so the OCO is set by
  hand in the evening. The 16:00 NY exit = 08:00 Sydney summer (by hand) / 06:00 winter (time exit). The trailing
  version needs automation.
- **Overlap:** none in the lab (no gold tests yet). It is a cousin of card 5 (later in the same London session).
- **Why still listed:** it is the only gold intraday cell positive in both of Krueger's halves, and the lab's own
  simulator plus random-walk check (7d) can settle whether it is the chain artefact. **The random-walk run is the key
  check for this card.**
- **Red flags:** chain artefact risk (above); 30 cells were scanned, so treat it as a best-of-30 pick (Bonferroni 30).

## 7. Gold 15-30 minute Donchian breakout, both sides, flat at the end of the day  (Score 2)
- **Sources:** MQL5 1,321-strategy study: M15 Donchian was the best family (+72R in 2022-24, +37.8R out of sample).
  Alpha Algo Trading Research "A robust gold strategy" (GC 30-minute, stop entry at a breakout level after a
  trend-strength filter, ATR stop, flat at 15:00 exchange time; 1,709 trades since 2002, PF 1.51, 45% wins; the author
  calls 2002-07 out of sample; parameters paywalled; https://algotr.substack.com/p/from-the-lab-a-robust-gold-strategy).
- **Against:** Krueger "gold trend followers are long beta" (daily) and the corrected-chain breakout re-run; the
  400-variant tester: Unger hourly breakout on gold 0.000 R (random entries did better); "free gold breakout EA +0.21 R,
  but random bars with the same exits +0.14 R".
- **Exact rules (declared, since neither source gives lengths):** 15-min or 30-min bars; buy stop at the highest high of
  the last N bars, sell stop at the lowest low; N in {20, 40}; stop = 1.5 x ATR(14 bars) or the opposite N/2 channel;
  flat at 16:55 New York (gold day end) or 13:30 (COMEX close); one position at a time; no new entries after 15:00 New
  York. 2 x 2 x 2 x 2 = 16 versions. Report longs and shorts separately (the bull market risk).
- **Hold:** 1-10 hours. **Trades a year:** 150-250.
- **Placed from Sydney:** stop levels move every bar, so it needs automation (TradingView strategy alerts to the broker).
  Not hand-placeable.
- **Overlap:** the lab's "12 indicators with ATR stops" (round 5) and "Late-day momentum" (NQ) are dead. Not tried on
  gold, which trends intraday more than stock indices (the reason the MQL5 breakouts beat the bounces).
- **Red flags:** most of the profit is likely the long side in 2022-26. It must beat a random-entry baseline with the
  same exits (the 400-variant tester's lesson). Generic one-indicator rules are what the user dislikes; listed because
  gold is a new market and it was the best outside family.

## 8. ASX index event day: short into the closing auction  (Score 2)
- **Source:** Krueger Algorithms "Index rebalancing closing auction"
  (https://kruegeralgorithms.com/en/research/index-rebalancing-closing-auction). It is the only finding of ~134 that
  passed their holdout and global correction, and it was on the FTSE 100.
- **Claimed (independent):** FTSE 100 event days (quarterly FTSE/STOXX reviews on the 3rd Friday of Mar/Jun/Sep/Dec,
  plus MSCI review days): short in the last cash hour, cover after the auction print. Search 2015-22 +8.3 bp (t 2.3),
  holdout 2023-26 +11.5 bp (t 3.9), placebo days 0.0. About two-thirds of it arrives with the print. **Australia: search
  +12.6 bp (t 3.4), holdout -3.5 bp (-3.3 on ticks), so not confirmed.**
- **Mechanism:** index funds must trade the changes at the close. On the ASX, S&P/ASX quarterly rebalances take effect
  after the close on the 3rd Friday of Mar/Jun/Sep/Dec, and MSCI semi-annual/quarterly reviews also take effect at a
  close. The closing single price auction is at ~16:10 Sydney.
- **Exact rules:** event days = 3rd Friday of Mar/Jun/Sep/Dec (S&P/ASX) + MSCI effective dates (from MSCI releases).
  Sell SPI at {15:10, 15:40} Sydney; buy back at 16:12 (just after the auction print; the SPI trades to 16:30). Placebo:
  all other Fridays. 2 versions only.
- **Hold:** 30-60 minutes. **Trades a year:** ~8 (~100 over 2013-2025). It will fail "30 trades per period".
- **Placed from Sydney:** fully by hand, mid-afternoon.
- **Overlap:** Scout C's D4 ("ASX closing-auction flush, one night") uses the ASX close on *weak* days, not event days.
  It is different, but it shares the 16:10 auction-time problem below.
- **Cost check:** +10 bp vs ~2.6 bp (AP). That works on AP, and is marginal on the mini (3.7 bp).
- **Red flags:** the Australian holdout already failed. The Dukascopy CFD may not show the auction print at 16:10 (the
  CFD follows the SPI, which does not have an auction), so the lab may only measure the run-up into 16:10, which
  Krueger says is a third of the effect. Too rare to pass. Listed because it is the one confirmed independent "flow"
  edge, and the ASX version costs little to check.

## 9. Quad-witching Friday: fade the settlement open on NQ/ES  (Score 2)
- **Sources:** Stoll & Whaley (1987) expiration-day effects in the last/first hour; a CFA/FAJ review "Expiration-day
  effects: what has changed" (https://rpc.cfainstitute.org/research/financial-analysts-journal/1991/expiration-day-effects-what-has-changed);
  a CESifo working paper reporting a witching-day return anomaly "strongest for the Nasdaq"
  (https://cesifo.org/DocDL/cesifo1_wp9360.pdf; could not be read in full); a study cited in search results finding the
  S&P special opening quotation (SOQ) above the index close by ~18 bp on average, with a "tent-shaped" reversal around the
  third Friday. Volume: >30% of the day's shares trade in the close on index rebalance days (Nasdaq.com).
- **Claimed vs independent:** no tradable test after costs found. Round 6 scored OPEX week as a filter-only idea (score 1).
  This card is the intraday version, which has a mechanism: index options and futures settle on the Friday OPENING prints,
  so hedges are unwound into the open and the price is pushed then released.
- **Exact rules:** event days = 3rd Friday of Mar/Jun/Sep/Dec (quad witching). Version 2 adds the other monthly OPEX
  Fridays. Direction is declared from the SOQ literature: if the 09:30-09:35 move or the overnight move into the open is
  up, short at 09:35 and cover at 15:55; if down, buy. Versions: entry {09:35, 10:00}, days {quarterly, monthly}. That is 4.
  Run on NQ and ES (both must agree, or it is luck).
- **Hold:** ~6.5 hours. **Trades a year:** 4 (quarterly) or 12 (monthly).
- **Placed from Sydney:** 09:35 NY = 01:35 Sydney (Nov-Mar, asleep: automation) or 23:35 (Apr-Sep, awake, by hand).
  The exit near the close = 07:55 / 05:55 Sydney (by hand in summer, time exit in winter).
- **Overlap:** none (the lab never isolated expiry days). It could later be a day flag on the opening drive.
- **Red flags:** tiny sample (~52 quad witchings in 13 years). The 1990s effect may have been arbitraged away since the
  SOQ rules changed. It will fail "30 trades per period" at quarterly frequency. Listed as the one honestly new NQ/ES
  mechanism, not as a likely survivor.

## 10. ASX end of financial year: buy the last days of June, sell mid-July  (Score 1)
- **Sources:** Brown, Keim, Kleidon & Marsh (1983), Australian tax-year seasonals (July-August premium,
  https://repository.upenn.edu/handle/20.500.14332/34411); Brown, Ferguson & Sherry (2010), tax-loss selling in June,
  1994-2007; AMP/ASX blog: July averaged +2% since 1985 but "average gains in April, July and December have fallen in the
  more recent period" (https://asx.com.au/blog/investor-update/2024/the--best--and-the--worst--months-for-shares).
- **Exact rules:** buy SPI at the 16:29 close of the 3rd-last ASX trading day of June; sell at the 16:29 close of the
  10th trading day of July. Versions: entry {3rd-last, last day of June} x exit {5th, 10th July day} = 4.
- **Hold:** ~2 weeks (the top of the user's range). **Trades a year:** 1 (13 in the lab window: no luck test can pass).
- **Placed from Sydney:** by hand, trivially.
- **Red flags:** 13 trades; mostly a small-cap effect, weaker in the ASX 200; fading since the 2000s. Listed only
  because it is the best-known Australian calendar rule and the user asked for ASX ideas. It costs nothing to run as part
  of a calendar sweep.

## 11. Gold short into COMEX options expiry  (Score 1)
- **Sources:** gold newsletter and forum lore ("gold gets hit into options expiry and first notice day"; Gold Investor
  Research, goldseek, Goldmoney market reports). Anecdotes both ways (Mar 2025 hit, Dec 2024 rally into expiry).
- **Exact rules:** COMEX gold monthly options (OG) expire 4 business days before the end of the month before the
  delivery month. Short MGC at the 17:00 NY close 5 trading days before expiry; cover at the expiry-day close. Versions:
  {all months, active delivery months only (Feb/Apr/Jun/Aug/Oct/Dec)} = 2. Baseline: random 5-day gold shorts.
- **Hold:** 5 days. **Trades a year:** 12 (or 6).
- **Placed from Sydney:** by hand at 09:00 Sydney.
- **Red flags:** no systematic study found; a short in a long bull market; likely to be noise. Low priority. It is in
  the list because the user asked for gold reactions and it is popular folklore that can be settled cheaply. It overlaps
  card 3's dates near month-end, so the two must not both be read as edges if they share days.

---------------------------------------------------------------------------------------------------------------------

## Also looked at (not worth a slot; most are refuted outside the lab)
- **Gold US-data reactions (NFP/CPI straddles, fade the spike, CPI pre-drift):** Krueger: the minute-bar +0.40 R on news
  days equals a random market; real ticks leave +0.27 R (t 1.1, 49 trades); second-level rules are negative before costs;
  gold long before CPI +15.7 bp search / -5.7 bp holdout. TSB 5-min US-session gold scalp -45%. The lab's own CPI/NFP
  mornings were "no better than random days". Skip.
- **Gold NY-open 30-min ORB / Silver Bullet on gold / COMEX 08:20 opening range:** MQL5 OOS -8.4R; TSB MS Trading
  Silver Bullet on gold -96.4% (15% wins). Dead.
- **Gold session high/low sweeps (Asia sweep -> London reversal, ICT Judas):** TSB Umar Punjabi -44.3%, Brad Goh -88.6%,
  Lewis Kelly Asia sweep SMC -40.8% (round 7). Krueger "liquidity zones as magnets" = random.
- **Gold round numbers ($10/$50/$100 "quarters theory"):** Krueger: round numbers repel price less often than placebo
  levels on gold and FX (43.8% vs 47.5%). Dead.
- **London PM / AM gold fix fade:** Caminschi & Heaney (2014) show the fix leaks direction in the first minutes (useful
  only inside the fix). Krueger's best fix cell is +0.69 bp gross vs 1.15 bp cost. The CBS thesis finds the pre-fix drop
  mainly in the "alleged manipulation" years (before the 2015 auction reform). Skip.
- **Gold dip buys (RSI(2)/IBS/Bollinger bounce on gold):** MQL5: every bounce family collapsed out of sample; "buy a $20
  hourly drop" reached +10 before -10 only 48% of the time; 324 turn-confirmation entries, none profitable in 5 of 6 years.
  Krueger RSI(2) on 15 markets: 0 of 23 passed the holdout. QuantifiedStrategies: IBS works "less so on other asset
  classes". Scout C's D1 already runs the lab's dip-limit on gold. Let that run answer it; no separate card.
- **Gold first-hour / London-push "New York follows":** coin flips with a random control (MQL5 785549, 784160, 785114:
  the hour of the day's high/low mostly reflects volatility, except a 4.6-point excess of Asian lows that matches the up
  drift).
- **Gold "always bounces" scalps, high-win-rate gold EAs, FVG gold EAs, AI gold EAs:** vendor products; the independent
  retests above found them negative or equal to random bars.
- **SPI / ASX 200 first-15-minute or first-hour breakout:** Krueger Australia early/later candle: all negative on ticks
  (-0.051 to -0.093 R), holdout -0.09 R equal to the random market. The lab's US ORB family is dead too. Skip, unless the
  lab's opening-drive passer is run on the ASX unchanged (the brief already asks for that).
- **"Follow Wall Street" on the ASX (trade the US direction from the ASX open):** the GitHub JP/HK test lost with t -5.3
  (worse than random signs), and the lead is already in the gap. It is card 4's opposite; report it as card 4's mirror
  row, not as a strategy.
- **RBA-day trades:** RBA RDP 2021-04 measures the surprise response (100 bp surprise = -3% ASX 200), with no pre-drift
  study. Only 8 meetings a year since 2024. Scout C's D8 pools it with FOMC; no separate card.
- **SPI quarterly expiry (settles on the opening price of expiry Thursday):** no study; folded into card 8's event-day
  idea at most.
- **ASX overnight-vs-day "night anomaly" as a long-only hold:** kept only as card 4's mirror (it must beat holding).
- **NQ/ES "overnight reversal" CO-OC cross-section (Quant Returns substack):** that is the NQ-ES gap pair from round 7
  (dead: the relative gap continues).
- **Krueger "late breakouts after an early whipsaw", "EU pre-open push filter":** retracted / not proven by the author.
  "Strong pre-open hour -> bigger first hour": width only; direction after costs negative (US -0.045 ATR, t -3.15).
- **Gold Friday / Thursday-Friday anomaly (TradingView "Gold Friday Anomaly", layquant GLD options):** descriptive only,
  one long trade a week in a bull market. Skip.
- **Gold weekly/daily trend following (200-day, Donchian daily):** Krueger: "long beta"; in rising phases no rule beats
  holding. The user is moving away from long holds anyway.

---------------------------------------------------------------------------------------------------------------------

## Rules of thumb from this sweep (for the declarations)
1. **Gold's outside evidence is almost all 2021-2026, a strong bull market.** Several testers say gold rules that work
   now "lost in 2016-2021". The lab's p1 (2013-2021) is therefore the real test. Expect most gold cards to die there,
   and report per-year so the user sees regime vs edge.
2. **On gold, breakouts held up better than bounces out of sample.** This is the opposite of stock indices, where the lab's
   live edges are dips and follow-the-open. Do not port index intuitions blindly. Use the random-entry/same-exit baseline
   for every gold breakout (two outside testers found random bars nearly as good).
3. **Time windows: anchor to London/New York clocks with real DST, from Dukascopy UTC.** One Krueger test lost two-thirds
   of its Australian trades to an MT5 time-zone bug. Gold's "day" boundary (17:00 New York) changes daily statistics.
4. **ASX costs are ~5x MNQ as a share of price.** Only ASX rules with a large average move (gap fades on big gaps, event
   days, multi-day holds) can work. Report AP and mini separately, in A$.
5. **Hand-overs, not sessions, are where the reversals are** (US -> Asia gap already priced; the Asian day then slightly
   reverses). This agrees with Scout C's design rule 4. Within a session, follow (lab), and never trade the US direction
   from the ASX open.

## Suggested order for round-8 testers
1. Card 2 (gold Asia-hours long) with Scout C's D5, and card 4 (SPI gap fade) with Scout C's D3. These are cheap, fully
   by hand while awake, and each pair tells whether the extra condition removes losers.
2. Card 1 (gold Asian-range London breakout, 32 versions), then card 6 (Krueger late-London candle, the random-walk
   check is the point). Pick at most one of cards 1/5/6 for any book (they overlap).
3. Card 3 (gold month-end) with a random-2-day baseline.
4. Card 7 only if slots remain; cards 8-11 as a cheap "events and calendar" sweep (each will fail the trade count;
   report them honestly, with no picking).
5. NQ/ES: card 9 only. The rest of this round's NQ/ES finds are dead or already in MEMORY.
