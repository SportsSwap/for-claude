# Round 6 - Scout C ("combiner"): 12 combined strategy designs (2026-12-20)

Written from the lab's own notes only (CLAUDE.md, round6/BRIEF.md, ontology/MEMORY.md + MEMORY_DETAILS.md, and the
RESULTS / DECLARATION / candidate.pine files of the strategies on the "Testing before PA Lab" page). NO market data
was read. Nothing here is a result: each design is an idea for a tester to DECLARE and test under the standing rules.

## Rules every design below shares (so they are not repeated)

- Markets: Nasdaq-100 (1 MNQ) first, S&P 500 (1 MES) second, judged pooled where a design says so. Data to
  31 Dec 2025 only. p1 Dec 2012 - Sep 2021 (pick here only, robust neighbour score), p2 Oct 2021 - Jul 2024,
  p3 Aug 2024 - Dec 2025. Per-year table, buys vs sells, without the best 1%, worst month / drop / losing streak,
  0.005% / 0.02% / real MNQ-MES dollars (about 1.12 Nasdaq points a round trip).
- Daily bars = the 09:30-16:00 New York session built from Dukascopy minutes (as round 3 D1). "Close" = 15:59 bar
  close. Entries "at the close" fill AT that close. VIX / VXN / VIX3M: Yahoo daily, PRIOR day's close only (VIX
  settles 16:15 NY, after our 16:00 decision). VXN for Nasdaq (VIX before VXN exists), VIX for S&P.
- Volume: the CFD minutes have NO real volume. Daily volume comes from Yahoo QQQ / SPY / IWM (as the MFI test did);
  intraday "volume" can only be Dukascopy tick counts. A volume design is judged on that proxy in the lab and the
  user cross-checks it on TradingView with real CME volume.
- Fills: stops on a touch (or the open if gapped through); limits / targets only if price trades THROUGH by a tick,
  with the touch variant reported. Higher-timeframe values from completed bars only.
- Stops: dip designs keep the lab's lesson "no tight stops on mean reversion" - the default is a wide 6 x ATR14
  emergency stop; tighter stops are grid options, not defaults. Pullback designs keep "wide stops beat tight".
- Grids are deliberately SMALL (12-96 versions each). The IRB and Chew picks died in the shuffle partly because of
  17,280-103,680 versions; a small grid is the cheapest way to give a good idea a fair luck test. Every version
  goes in results/research_bots/TRIALS.csv.
- Luck tests matched to the design: slot-shuffle for intraday designs; day-shift placebo + family-wise shuffle
  for long-only daily designs; Bonferroni t-test and deflated Sharpe over ALL TRIALS.csv rows; random-walk check.
  Failing only the luck test = keep, with a labelled script (the user's 2026-12-16 rule).
- Baselines a long-only dip design must beat: the round-3 "Dip buy + VIX stretch" pick and plain IBS < 0.2 on the
  SAME days (the new part must ADD something), plus holding the index at the same risk.
- Sydney timing: 16:00 NY = 08:00 Sydney (Nov-Mar), 06:00 Sydney (Apr-Oct, user asleep until 07:00), 07:00 in the
  shoulder weeks. The user sleeps about 00:30-07:00 Sydney = 08:30-15:00 NY in Sydney summer. "Placeable" below
  means: orders can be entered at or just after the NY close and then rest (limits / stops / brackets).

---

## 1. Stretch Dip with a Deeper-Flush Limit  (score 4)

**Combines:** Dip buy + VIX stretch (the user's favourite) + IBS + prior-day-high exit (MFI / rubber band) +
resting limit orders the user can place before bed.
**Why it should work (who pays us):** on VIX-stretch dip days the next session often opens lower or flushes
again before the bounce (forced sellers - margin calls, vol-target funds cutting exposure - finish overnight and at
the open). Buying part of the position with a resting limit BELOW the signal close buys from those forced sellers
at a better price. The lab only ever tested buying at the close; this asks whether patience on the entry raises
the average trade (which also helps fixed MNQ costs).
**Not a copy:** round 3 bought every dip at the 16:00 close; RSI-25/TPS added a second unit at a later close.
Here the second unit is a resting intraday/overnight limit sized off ATR, and the exit can be a resting limit too.

**Rules (daily, decided at the 16:00 close):**
- Setup day: VXN (VIX) prior close >= (1 + s) x SMA10 of its prior closes, AND IBS = (C-L)/(H-L) < 0.25.
- Entry mode E (grid): E0 = buy 1 at the close (control = round-3 pick, for comparison only);
  E1 = no buy at close; rest a buy limit at close - f x ATR14, good until the next 16:00 close, else cancel;
  E2 = buy 1 at the close AND rest a second buy limit at close - f x ATR14 (2 contracts max).
- Exit (all units together): first 16:00 close above SMA5 ("ma5") or first close above the prior day's high
  ("pdh"); time cap 7 closes. Exit variant X2: also rest a sell limit at the PRIOR DAY'S HIGH from the morning
  after entry (fills only if traded through) - placeable, so the exit can happen while the user sleeps.
- Emergency stop: average entry - k x ATR14, resting.
**Grid (declare all):** s {0.03, 0.05, 0.08} x f {0.25, 0.5, 0.75} x E {1, 2} x exit {ma5, pdh, pdh-limit X2}
x k {6, 3} = 108; plus E0 x exits x k (6) as controls. Pooled NQ + ES.
**Report extra:** limit fill rate; average trade of filled vs unfilled setups (do the missed ones carry the edge?);
what E2's second unit adds on its own.
**Hold / trades:** 1-5 days. About 8-15 setups a year per market, limit fills maybe half.
**Sydney:** fully placeable - at 08:00 Sydney the user sees the close, enters the market-on-close (or next-open)
buy, the limit and the stop; the X2 exit limit is set the next morning.
**Risks:** the best bounces start straight from the close (V-shapes) and the limit never fills - E1 may just keep
the worst trades. Few trades (luck test will be weak). Sydney-winter closes at 06:00 need an alert/automation.

---

## 2. Backwardation Bounce (VIX term structure + "fear rolling over")  (score 4)

**Combines:** VIX filter (moved from "stretch" to the TERM STRUCTURE, which round 3 listed but never ran) +
short-term dip signals (IBS / RSI(3)) + exit on strength + wide emergency stop.
**Who pays us:** when spot VIX trades above 3-month VIX (backwardation) hedgers are paying panic prices for
near-term protection and dealers are short gamma, so selling is forced and overdone (Johnson 2017, JFQA: the VIX
slope predicts variance-risk-premium returns). Buying the very first day fear STOPS rising (VIX closes down from a
backwardated peak) gets paid by the last forced sellers and by hedgers unwinding protection.
**Not a copy:** round-3 vol filter used VIX vs its own 10-day average (F2), its 1-year median (F1) or realised
vol. Term structure, the "rolling over" trigger and the cooling exit are new.

**Rules (daily, at the 16:00 close; T = VIX / VIX3M using prior-day closes):**
- Regime: T(prior) >= t0 (backwardation or close to it).
- Trigger (grid): G1 "dip" = IBS < 0.3 or RSI(3) < 15 on the index; G2 "roll-over" = VIX prior close below its
  own previous close AND below its 3-day max by >= 5% while T(prior) >= t0 (fear peaked yesterday) - buy whatever
  the IBS; G3 = G1 AND G2.
- Exit (grid): ma5 / pdh as above, OR "cooling" = first close after T(prior) falls below 0.95 (fear has gone);
  time cap 10 closes.
- Emergency stop: entry - k x ATR14. Size 1 contract (version: 2 contracts when T >= 1.10, the deepest panic -
  reported separately so the user can see the risk of the extra unit).
- Optional short leg (separate, reported alone): when T(prior) < 0.85 (deep calm) AND IBS > 0.9 AND close < SMA200,
  sell 1 at the close; out at a close below SMA5; stop 3 x ATR. Expectation: weak - included as an honesty check.
**Grid:** t0 {0.95, 1.00, 1.05} x G {1, 2, 3} x exit {ma5, pdh, cooling} x k {6, 3} = 54 (+ 2 size versions).
**Hold / trades:** 2-7 days. Backwardation is rare and clustered (2015, 2018, 2020, 2022, 2025): perhaps 5-12
trades a year, several years with none. p2 (2022) is a real test - backwardation lasted for weeks in a bear.
**Sydney:** placeable (close-based; stop rests).
**Risks:** clustering - in 2008-style crashes backwardation persists and dips keep failing (2022 will show it);
VIX3M exists only from ~2007, fine for p1 but the Yahoo gate (1993-2012) can only use VIX vs realised vol as a
stand-in. Too few trades per period is the likely failure.

---

## 3. Noise-Band Washout (normalised cash-session sell-off, bought at the close)  (score 3)

**Combines:** the noise-area band math (how far price usually travels from the 09:30 open by that time) used as a
DIP measure + IBS + VIX stretch + exit on strength.
**Who pays us:** a down day measured from the 09:30 open (not from yesterday's close) isolates selling that
happened DURING the cash session. Much of that late-day selling is mechanical - leveraged / inverse ETF rebalancing
and short-gamma hedging into the close (Cheng & Madhavan 2009; later studies find the effect smaller but present)
- and mechanical, non-news selling tends to give back overnight and the next day. IBS alone counts tiny-range days
and overnight-gap days the same; this keeps only real, unusually large cash-session sell-offs.
**Not a copy:** IBS / 7-day-low / RSI rules ignore the size of the open-to-close move; the noise band was only
ever used for intraday momentum.

**Rules (at the 16:00 close):**
- m_t = C_1559 / O_0930 - 1; band = average of |m| over the previous N sessions (no today).
- Signal: m_t <= -z x band AND IBS < 0.35 (closed near the low, not a recovery). Filter version: VIX stretch on/off.
- Exit: first close above SMA5, or "noise exit" = the next session's first :00/:30 check (10:00-15:30) where price
  is above the session VWAP and above the prior close (automation), else the close; time cap 5 closes.
- Emergency stop k x ATR14.
**Grid:** N {14, 20} x z {1.0, 1.5, 2.0} x VIX filter {off, on s=0.05} x exit {ma5, noise exit} x k {6, 3} = 48.
**Report extra:** trades it shares with plain IBS < 0.2 vs trades only it takes (does the size-normalised part add
anything?).
**Hold / trades:** 1-4 days; z = 1.5 is about 15-25 a year per market (less with the VIX filter).
**Sydney:** ma5 version fully placeable; "noise exit" needs automation.
**Risks:** big open-to-close drops include real news days (Fed, CPI) that keep going; overlaps heavily with
IBS - may add nothing. Score held at 3 until the "only-it" trades are shown to pay.

---

## 4. MFI-2 Guarded (the user's MFI dip with its big losses fixed)  (score 3)

**Combines:** QQQ 2-day MFI (user: "pretty good, but loses a lot when it loses") + a regime filter from the VIX
term structure / 200-day trend + a "failed bounce" time-and-price stop + prior-day-high exit.
**Who pays us:** same as MFI (short-term liquidity providers paid after volume-heavy selling). The fix targets
the known failure: MFI's big losses come from dips that are the START of a bear leg (2018 Q4, 2022). Those happen
when the index is below its 200-day average AND fear is in backwardation, or when the bounce never arrives in the
first 2 days.
**Not a copy:** round 4 ran the video rule (15 versions: threshold x stop x target), no regime filter and no
failed-bounce exit.

**Rules (daily, QQQ volume for the MFI; trade MNQ / MES at the 16:00 close):**
- Entry: MFI(2) of QQQ (SPY for MES) < x at the close.
- Regime filter R (grid): R0 none (control = round-4 rule); R1 skip if close < SMA200 AND VIX/VIX3M(prior) >= 1.0;
  R2 skip if close < SMA200 AND the 20-day realised vol is above its 1-year 80th percentile.
- Exit: first close above the prior day's high; time cap 10 (round-4 rule) or 5 closes.
- Failed-bounce stop F (grid): F0 none; F1 at the 2nd close after entry, if close < entry AND close < the entry
  day's low, sell at that close; F2 resting stop at entry - k x ATR14 with k {2.5, 4}.
**Grid:** x {5, 10, 15} x R {0, 1, 2} x cap {5, 10} x F {F0, F1, F2 k2.5, F2 k4} = 72.
**Pass bar addition:** worst trade, worst month and worst drop must improve on the round-4 pick by at least 30%
with the average trade no more than 20% lower (that is what the user asked for).
**Hold / trades:** 1-5 days, about 20-25 a year.
**Sydney:** placeable (all at the close; F2 stop rests). On TradingView set the signal symbol to QQQ/SPY.
**Risks:** filters picked on p1 that remove losers there and winners after (lab pattern); F1 may cut trades that
later recover - report what each filter removes in p2+p3.

---

## 5. Dip Reclaim Buy-Stop (confirmation entry placed before bed)  (score 4)

**Combines:** IBS / 7-day-low dip + VIX stretch (optional) + a STOP entry that needs price to resume (Hoffman /
Turtle block) + a stop under the dip day's low (sweep-style stop beyond the extreme) + exit on strength.
**Who pays us:** buying a dip at the close is paid by forced sellers, but its losers are dips that keep falling.
Requiring the next session to trade back ABOVE the dip day's close plus a little proves the sellers are done; the
cost is a slightly worse price. The stop sits under the dip day's low, where a genuine failure shows.
**Not a copy:** every lab dip bought at the close; stop entries were only used on intraday trend setups.

**Rules:**
- Setup at the 16:00 close: IBS < 0.2 OR the close is the lowest close of 7 days (version: AND VIX stretch s = 0.05).
- Order (placed right after the close, rests through the overnight and next cash session until the next 16:00):
  buy stop at C + b x ATR14. If not filled by the next 16:00 close: re-check the setup at that close (a new setup
  sets a new order) else cancel.
- Protective stop at fill: min(dip-day low, the low since the setup) - 0.25 x ATR14, capped at fill - 3 x ATR14.
- Exit: first close above SMA5, or first close above the prior day's high; time cap 5; R-target versions: resting
  limit at fill + R x (fill - stop) with R {1, 1.5}.
**Grid:** b {0, 0.25, 0.5} x VIX filter {off, on} x exit {ma5, pdh, 1R, 1.5R} x setup {IBS, 7-day low, either} = 72.
**Report extra:** setups that never filled - what would buying them at the close have earned? (If the unfilled
ones were the big winners, the confirmation is costing money.)
**Hold / trades:** 1-5 days, about 20-35 trades a year per market (10-15 with VIX on).
**Sydney:** fully placeable - this is the most "before bed" friendly design here (stop order, bracket attached).
**Risks:** overnight gaps above the stop give worse fills (the fill rule handles it honestly); the best bounces
gap up and the entry is far from the low, cutting the reward. b = 0 is close to buying the next session's first
uptick, which may behave like the close entry with extra cost.

---

## 6. Noise Area on Stretched Days (volatility-gated intraday momentum)  (score 4)

**Combines:** noise-area momentum (user: "very good to use") + the VIX stretch filter (from the dip strategy) +
a realised-vol day filter + VWAP stop.
**Who pays us:** the noise-area edge is real before costs (slot shuffle p 0.001) and comes from trend-followers
and short-gamma dealers chasing moves from the open. Dealers are shortest gamma, and moves from the open run
furthest, on high-vol days. The test FAILED only because a fixed ~$4 round trip was too large next to the small
moves of 2013-2020. Trading only on stretched days should keep the edge and make each trade bigger relative to
cost - a direct fix for the cause of failure, not a fishing filter.
**Not a copy:** round 5 ran 18 versions (band multiple, lookback, stop timing) on every day, no day filter.

**Rules (1-minute data, decisions at :00/:30 from 10:00 to 15:30 NY; flat at 15:59):**
- Bands as round 5: open x (1 +/- m x average over N days of |price/open - 1| at that minute); upper band also
  >= prior close-based band (round-5 definition, unchanged).
- Day filter D (grid): D0 none (control); D1 VXN/VIX prior close >= (1 + s) x its SMA10; D2 prior day's true range
  >= 1.2 x ATR20; D3 D1 or D2.
- Long above the upper band, short below the lower band at a check; stop = the tighter of the band and the
  session VWAP (judged at the checks, round-5 pick) ; flat at 15:59.
- Direction option: both sides / longs only above the daily SMA50 and shorts only below it.
**Grid:** m {1.0, 1.5} x N {14, 20} x D {0, 1(s 0.03), 1(s 0.05), 2, 3} x direction {both, SMA50} = 40.
**Report extra:** average trade in points vs the 1.12-point cost per period; the filtered-out days' results (they
should be near zero after cost, not positive).
**Hold / trades:** minutes to hours, flat daily. Maybe 60-120 trades a year (stretched days are ~30% of days).
**Sydney:** NOT placeable by hand (trades 10:00-15:30 NY while the user sleeps) - needs TradingView alerts to a
broker bridge or another automation; the day filter is known at the close before, so the user knows by 08:00
Sydney whether tomorrow is an "on" day.
**Risks:** the edge may live on calm days too and the filter just cuts trades; few p1 stretched days in 2013-2017
(calm years); still fails on the S&P (the S&P failure is a market property, not a cost one).

---

## 7. Dip + Morning Add-On (close-entry dip with an intraday momentum second leg)  (score 3)

**Combines:** IBS dip (best lab rule) + noise-area breakout as a CONFIRMATION add-on + VWAP stop for the add-on.
**Who pays us:** leg 1 is paid by the forced dip sellers. When the next session also breaks ABOVE its noise band,
shorts from the dip day are covering into strength and trend-followers join - momentum on top of a reversal. The
add-on only risks money once the bounce is proven, the opposite of averaging down.
**Not a copy:** no lab test has pyramided or combined a daily rule with an intraday trigger.

**Rules:**
- Leg 1 (daily): IBS < 0.2 at the close -> buy 1 at the close; exit first close above SMA5, cap 15, stop 6 x ATR14
  (the round-3 IBS rule, unchanged).
- Leg 2 (intraday, only on the first A sessions while leg 1 is open): at a :00/:30 check 10:00-15:00 NY, if price >
  the upper noise band (m 1.5, N 20) AND > session VWAP -> buy 1 more. Leg-2 exit L (grid): L1 at a check below
  max(VWAP, upper band) or 15:59 (pure day trade); L2 stop at VWAP of the entry session, then rides with leg 1's
  exit (turns into a swing).
- Control: leg 2's rules on all days WITHOUT a leg-1 position (does the dip context add anything?).
**Grid:** A {1, 2} x L {1, 2} x m {1.0, 1.5} x trigger {noise band, Chew 15m engulfing above EMA50} = 16 for leg 2.
**Hold / trades:** leg 1 1-5 days (~45 a year); leg 2 hours (L1) or days (L2), ~15-20 a year.
**Sydney:** leg 1 placeable at the close; leg 2 needs automation (or alerts in Sydney summer when the NY afternoon
is 07:00-08:00 Sydney - only 15:00 checks).
**Risks:** the add-on doubles risk exactly when a bounce is extended and may give back the leg-1 profit; small
sample for leg 2.

---

## 8. Compass IRB (30-minute IRB steered by the daily multi-horizon trend)  (score 3)

**Combines:** Hoffman IRB 30m (user: "good to use") + the multi-horizon 1/3/12-month trend score (passed all but
luck, but holds for months - here it is used only as a COMPASS, so holds stay intraday-to-days) + VIX state for
shorts.
**Who pays us:** IRB pays when counter-trend inventory selling inside a trend is absorbed. The daily trend score is
a slow, robust "which side is the trend" read (time-series momentum is the best-documented trend effect); taking
only IRBs on that side removes the counter-trend trades that a 2-hour EMA cross lets through. Index shorts pay
mainly when fear is rising, so IRB shorts are taken only with a stretched VIX.
**Not a copy:** round-3 IRB used a 2-hour EMA10/30 bias; the daily 1/3/12-month score was never combined with it.

**Rules (30-minute bars, New York cash hours; setups from bar ends 10:00-15:00, orders live 3 bars):**
- IRB long bar: high - max(open, close) >= 0.45 x range; steep EMA20: EMA20 - EMA20[5] >= 0.5 x ATR14 (round-3
  "A on"). Buy stop 1 tick above the bar high; cancelled if price trades below its low first. Shorts mirror.
- Compass (from the PRIOR daily close): score = average of sign(1-month), sign(3-month), sign(12-month) return.
  Longs only if score >= c; shorts only if score <= -c AND (version) VXN prior close >= its SMA10.
- Stop 2 x ATR14(30m) from entry; exits per grid; out after 10 sessions at most.
**Grid:** c {1/3, 1} x shorts {off, on with VIX, on without VIX} x target {1R, 1.5R, 2R} x trail {EMA20, none}
x stop {1.5, 2} ATR = 72. Timeframe 30m main; 15m and 1h reported for the user's "works on smaller frames" interest
with the 30m pick's settings (not re-picked).
**Hold / trades:** hours to 2 days; about 30-45 a year (fewer shorts than round 3).
**Sydney:** stop entries can rest, but setups form during the NY session - needs alerts / automation, except
setups on the 15:00-15:30 bars (Sydney 07:00-07:30 in summer).
**Risks:** the round-3 IRB was balanced (buys and sells both paid); cutting shorts may make it just "long in a
bull market" (luck test: day-shift placebo as well as slot shuffle). S&P failure may persist.

---

## 9. EMA 34/55 Ribbon Pullback (1-hour, stacked trend, close-location trigger)  (score 3)

**Combines:** EMA 34/55/200 (user: "worked well on the 1-hour chart") + Chew's "touch then strong candle" + the
lab's best-documented bar fact ("where the bar closes matters more than the pattern") + wide ATR stop + daily
trend agreement.
**Who pays us:** in a stacked trend (34 > 55 > 200 and all rising) pullbacks into the 34-55 zone are where
short-term traders take profits and late sellers enter; a bar that dips into the zone but CLOSES in its top 30%
shows buyers absorbing them. Entering on the close of that bar rather than on a fresh EMA cross avoids the
late, whipsaw-prone cross entries that lost on MNQ in 2024-25.
**Not a copy:** round 4 tested the EMA 34/55 CROSS (video rule); Chew used the 50 EMA and engulfing patterns.

**Rules (1-hour bars, bars ending 10:30-16:00 NY, both sides mirrored):**
- Trend: EMA34 > EMA55 > EMA200 on 1h, EMA55 rising over 5 bars, AND the prior daily close > daily SMA50.
- Trigger bar: low <= EMA34 (touched the zone) AND close > EMA55 AND close location (C-L)/(H-L) >= q.
  Enter at the trigger bar's close. Only the first trigger after each fresh touch (no re-entry until a bar closes
  fully above EMA34 again).
- Stop: min(trigger low, EMA55) - j x ATR14(1h). Exit: target R x risk, or a 1h close below EMA55 (trend broken),
  or 20 bars. Shorts only in version "both" (mirror, daily close < SMA50).
**Grid:** q {0.6, 0.7} x j {0.5, 1.0} x R {1.5, 2, 3, none} x sides {long, both} x timeframe {1h main; 30m} = 64.
**Hold / trades:** hours to 3 days; about 40-60 a year.
**Sydney:** stop and target rest after entry, but entries are at 1-hour closes during NY hours - needs alerts or
automation (the 15:00 and 16:00 bars are within Sydney morning in summer).
**Risks:** close to Chew in spirit (luck-test family should count Chew's versions as related); "worked well on 1h"
came from the crypto video rule, not a lab result on MNQ.

---

## 10. Value-Zone MACD Turn (rolling VWAP + MACD, volume-confirmed, 1-hour)  (score 2)

**Combines:** rolling VWAP + MACD (user: "pretty good") turned around: instead of buying a cross ABOVE value
(chasing), buy a MACD turn while price is BELOW the rolling VWAP in a daily uptrend (a pullback into value) +
volume confirmation + exit at the upper VWAP band.
**Who pays us:** in an uptrend, price below the 5-day volume-weighted average means recent buyers are under water
and selling; a MACD turn up on rising volume shows the selling is absorbed. Selling at the upper band
(+1 deviation) takes the reversion back through value.
**Not a copy:** round 4's rule bought crosses above VWAP with a fresh MACD cross and lost on MNQ.

**Rules (1-hour bars, NY cash hours):**
- Rolling VWAP = 5-session volume-weighted price (lab: Dukascopy tick counts as weights; TradingView: real CME
  volume). Deviation band = volume-weighted std over the same window.
- Long: daily close (prior) > daily SMA50; 1h close < VWAP; MACD(12,26,9) histogram turns up (h > h[1] after
  h[1] <= h[2]) while below zero; the bar's volume >= v x its 20-bar average. Enter at that close.
- Exit: limit at VWAP + d x deviation (through-fill), or MACD line crosses below signal, or 15 bars. Stop 2 x ATR14.
- Shorts: mirror, version only.
**Grid:** v {1.0, 1.3} x d {0, 1} x stop {1.5, 2.5} ATR x sides {long, both} x window {3, 5} sessions = 32.
**Hold / trades:** hours to 2 days; 25-40 a year.
**Sydney:** needs automation.
**Risks:** the lab cannot see real volume, so the volume part is a proxy (tick counts) - results may differ on
TradingView; the user should judge it there as the main check. Lowest confidence here.

---

## 11. Three-Index Washout Vote (cross-market dip breadth + fear, size by votes)  (score 3)

**Combines:** IBS + MFI + RSI dip signals (ensemble) across THREE indices + VIX stretch as an extra vote + sizing by
votes (1 or 2 contracts) + exit on strength.
**Who pays us:** when the Nasdaq, S&P AND Russell all close near their lows on volume-heavy selling, the selling is
broad de-risking (ETF redemptions, futures hedges, vol-targeting) rather than tech-specific news, and broad,
forced selling is the kind liquidity providers are paid most for. Breadth is a different dimension from stacking
more signals on one market.
**Not a copy:** round 3's combined dip counted 4 signals on ONE market (and failed p3 at 0.31). Here the votes are
mostly ACROSS markets, VIX is a vote, and size scales with the vote.

**Rules (16:00 close; trade MNQ, version MES):**
- Votes (each 0/1): v1 NQ IBS < 0.25; v2 ES IBS < 0.25; v3 IWM (Yahoo daily) or Russell IBS < 0.25; v4 QQQ MFI(2)
  < 20; v5 NQ RSI(3) < 20; v6 VXN prior close >= 1.05 x its SMA10.
- Enter when votes >= V; size 1 contract, or (sizing version) 2 contracts when votes >= V + 2.
- Exit first close above SMA5 (version: prior day high); cap 7; emergency stop k x ATR14.
**Grid:** V {3, 4, 5} x sizing {flat, by votes} x exit {ma5, pdh} x k {6, 3} = 24.
**Report extra:** all-3-markets dips vs Nasdaq-only dips (the breadth test), and v6 on/off.
**Hold / trades:** 1-5 days; V = 3 maybe 25-35 a year, V = 5 under 10.
**Sydney:** placeable (all at the close). On TradingView needs request.security for ES, RTY/IWM, QQQ volume and VXN.
**Risks:** the three indices move together, so the votes are less independent than they look; could just
reproduce IBS with fewer trades.

---

## 12. Month-End Flow Dip (turn-of-month window relaxes the dip bar)  (score 2)

**Combines:** turn of the month (user: "alright", but faded after 2024) + IBS dip + VIX stretch, with the calendar
used as a THRESHOLD switch rather than as the trade itself.
**Who pays us:** in the last 4 and first 3 trading days of a month, pension / 401(k) inflows and index rebalancing
buy whatever is cheap; a dip inside that window has a buyer coming. Outside the window only the strongest dips
(VIX stretch) are taken. The calendar effect alone has faded; as a helper to a dip rule it may still add.
**Not a copy:** TOM was tested as a calendar hold; dips were tested with no calendar.

**Rules (16:00 close):** in window W (last w1 and first w2 trading days of the month): buy if IBS < a_in;
outside: buy only if IBS < 0.2 AND VIX stretch (s = 0.05). Exit first close above SMA5, cap 5; stop 6 x ATR14.
**Grid:** (w1, w2) {(4,3), (3,2)} x a_in {0.3, 0.4, 0.5} x exit {ma5, pdh} x k {6, 3} = 24.
**Hold / trades:** 1-5 days; about 20-30 a year.
**Sydney:** placeable.
**Risks:** two faded or weak effects added together rarely make a strong one; the lab found TOM lost in p3.

---

## Ranking and suggested order for testers

| # | design | score | style | hold | placeable from Sydney |
|---|---|---|---|---|---|
| 1 | Stretch Dip, Deeper-Flush Limit | 4 | daily dip | 1-5 d | yes (limits / stops) |
| 2 | Backwardation Bounce | 4 | daily dip, fear regime | 2-7 d | yes |
| 5 | Dip Reclaim Buy-Stop | 4 | daily dip, stop entry | 1-5 d | yes (best fit) |
| 6 | Noise Area on Stretched Days | 4 | intraday momentum | same day | no (automation) |
| 4 | MFI-2 Guarded | 3 | daily dip, risk fix | 1-5 d | yes |
| 3 | Noise-Band Washout | 3 | daily dip | 1-4 d | yes (ma5 exit) |
| 7 | Dip + Morning Add-On | 3 | daily + intraday | 1-5 d | leg 1 only |
| 8 | Compass IRB | 3 | 30m trend pullback | hours-2 d | mostly no |
| 9 | EMA 34/55 Ribbon Pullback | 3 | 1h trend pullback | hours-3 d | mostly no |
| 11 | Three-Index Washout Vote | 3 | daily dip ensemble | 1-5 d | yes |
| 10 | Value-Zone MACD Turn | 2 | 1h volume / VWAP | hours-2 d | no |
| 12 | Month-End Flow Dip | 2 | daily dip + calendar | 1-5 d | yes |

Notes for whoever declares these:
- Designs 1, 2, 3, 4, 5, 11, 12 share the long-only daily dip family: test them on ONE shared data/exit harness
  (round-3 D1 code) and count their versions together for the family-wise luck test; each must show it beats the
  round-3 VIX-stretch pick and plain IBS on the same days, not just holding.
- Design 6 is the cleanest "fix the known cause of failure" test in this list and the best intraday candidate.
- Designs 7-10 trade during NY hours: tell the user plainly they need alerts/automation (memory: the user prefers
  orders placed before bed or near the NY close).
- Every Pine script must follow the round-6 Pine rules (any timeframe, builds the 09:30-16:00 day for daily rules,
  margin 0, position-size input, costs 0.003% + 1 tick, UTC dates on daily charts, volatility-scaled thresholds).
