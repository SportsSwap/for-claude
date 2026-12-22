# Round 7 - Scout C ("designer"): 12 original strategy designs, 8 of them day trades (2026-12-22)

Written from the lab's own notes only (CLAUDE.md, round7/BRIEF.md, round6/BRIEF.md, round6/scout_combos.md, the four
round-6 SCOREBOARD.md files, bot_a/bot_b IDEAS + SCOREBOARD, round6/scout_papers.md, ontology/MEMORY.md and
MEMORY_DETAILS.md). NO market data was read. Nothing here is a result: each design is an idea for a tester to
DECLARE and test under the standing rules. Round-6 scout_combos ideas are not repeated.

## What the lab already taught us, and how these designs use it

1. The biggest, most reliable edge the lab has is short-term index reversal after a weak close (IBS, about $120 /
   60 NQ points per trade on 1 MNQ) - it is paid by forced and mechanical sellers at the close. -> D1, D2, D7, S2
   turn it into shorter holds (one night) or a different horizon (weekly).
2. During the day the Nasdaq trends (noise area real, slot shuffle p 0.001-0.004; its mirror, the fade, lost in every
   period). So: follow inside the session, reverse only across the close. Every intraday design here FOLLOWS; none
   fades a move from the open (that is already dead).
3. Intraday edges die on the fixed ~1.12-point cost, mostly in 2013-2020 when NQ was 2,700-9,000. -> every intraday
   design trades only a minority of days where the move should be big (wide first hour, release days, expansion
   bars), one trade a day, and holds to the close rather than scalping.
4. Wide stops and bigger targets (or no target, out at 16:00) beat 1R and trails on intraday bars. -> defaults.
5. Day filters known before the open (NR4, VIX, RSI(5)) did not help the noise area. -> D4 uses a filter known at the
   SAME moment (the S&P's own band), not a day filter.
6. Most edges faded after 2021, and the late-day pattern flipped to reversal after 2022 (0DTE). Bot A refused to
   design around that because it is only visible after 2022; so do we (no design uses a post-2022 effect as its
   main reason, and D2 states plainly that its reason may be stronger in recent years).
7. Small grids (4-40 versions) so a good idea gets a fair luck test; ~220 versions in all 12 designs.

## Rules every design shares (not repeated below)

- Markets: Nasdaq-100 (1 MNQ) first, S&P 500 (1 MES) second (pooled where noted). Dukascopy minutes Dec 2012 -
  31 Dec 2025 ONLY (2026 is the user's fresh TradingView test). Daily-rule designs: Yahoo 1993-2012 gate first.
  p1 Dec 2012 - Sep 2021 (pick here only, robust neighbour score), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025.
- Session day = 09:30-15:59 New York built from minutes; "close" = 15:59 bar close. ATR14 / sigma20 from completed
  days only. VIX/VXN: prior day's Yahoo close (VIX settles after 16:00). Close any position before a data gap > 5
  days (Feb-May 2013 hole).
- Costs: MNQ $0.62/side + 1 tick/side (1.12 pts round trip); 2x cost; "bad fills" (+2 ticks a side on every stop and
  market order); 0.005% and 0.02%. Limits / targets fill only if traded THROUGH (touch variant reported). Report
  average $ per trade, $ a year, worst month, worst drop, longest losing streak, without the best 1%, buys vs sells.
- Luck tests matched to the design: intraday = slot shuffle (family-wise over all versions); overnight / daily =
  day-shift placebo + family-wise day shuffle; event / calendar designs = placebo dates (same count of random days
  per year, same rules). Bonferroni t-test and deflated Sharpe over ALL TRIALS.csv rows; random-walk run; 10,000
  trade-order reshuffles. Failing ONLY the luck test = keep with a labelled script. Log every version in TRIALS.csv.
- Pine: works on MNQ1!/MES1!/NQ1!/ES1!/QQQ/SPY AND NNQ/NES (History symbol input: Auto = CME_MINI:MNQ1! on NNQ,
  CME_MINI:MES1! on NES for any lookback longer than a few weeks - sigma20, ATR14, 40-day slot medians all count);
  margin 0; Position size input; title < 120 characters with the lab status; daily rules build the 09:30-16:00 day
  from the chart's candles; UTC for time_tradingday dates.
- Sydney clock (the user sleeps about 00:30-07:00 Sydney):

  | NY time | Sydney summer (Nov-Mar, NY = Sydney - 16 h) | Sydney winter (Apr-Oct, NY = Sydney - 14 h) |
  |---|---|---|
  | 08:25 / 08:30 | 00:25 / 00:30 - just before bed | 22:25 / 22:30 - awake |
  | 09:30 open | 01:30 - asleep | 23:30 - awake |
  | 10:30 | 02:30 - asleep | 00:30 - just before bed |
  | 15:00 | 07:00 - just awake | 05:00 - asleep |
  | 16:00 close | 08:00 - awake | 06:00 - asleep |

  So: last-hour and close orders are hand-placeable in Sydney summer; first-hour orders in Sydney winter. Each design
  says which, and what needs automation (TradingView alert to a broker bridge, or a broker timed/OCO order).

---------------------------------------------------------------------------------------------------------------------

## D1. Late-Flush Overnight Bounce (the IBS dip as a one-night trade)  - DAY TRADE (1 night) - score 4

**Who pays us:** the same forced sellers as the user's IBS dip: leveraged-ETF rebalancing, vol-target funds and
margin selling all have to sell INTO the close on a big down day, regardless of price; liquidity providers who buy
that close are paid when the pressure stops, and much of the payment should arrive overnight and in the next
morning (closing price pressure reverses overnight: Bogousslavsky & Muravyev 2023; LETF rebalancing pressure
reverses next day: Barbon, Beckmeyer, Buraschi & Moerke). The IBS hold (to a close above the 5-day average, ~3 days)
keeps the risk for days; this asks how much of the edge is in the FIRST night, per hour at risk.
**Not a copy:** every lab dip rule held to a close-based exit (SMA5 / prior high, 2-15 days). No lab test exits a dip
by the next morning or by a resting limit placed at the close. (The noise-area "noise exit" in round 6 was an exit
option on a multi-day dip, not a one-night trade.)
**Rules (decided from the 09:30-15:59 session):**
- Setup: session IBS = (C - L) / (H - L) < theta AND close-to-close return <= -z x sigma20 (sigma20 = st. dev. of the
  last 20 completed daily close-to-close returns; z = 0 switches the size test off).
- Entry E (grid): E1 buy 1 at the 15:59 close. E2 buy at the 15:00 bar close when the session so far (09:30-15:00)
  has IBS < theta and the return so far <= -z x sigma20 (placeable by hand at 07:00 Sydney summer).
- Exit X (grid, all at most one night): X1 next 08:25 NY bar close (before the 08:30 data; the user can close by hand
  at 00:25 Sydney summer); X2 next 09:30 open; X3 next 10:30 close; X4 resting sell limit at entry + 0.5 x ATR14
  placed at entry, good until the next 15:59, else out at that close; X5 resting sell limit at the signal day's
  midpoint (H + L) / 2, else out at the next 15:59.
- Emergency stop: resting, entry - 2.5 x ATR14 (wide - no tight stops on mean reversion).
**Grid:** theta {0.1, 0.2} x z {0, 1.0} x E {1, 2} x X {1..5} = 40. Long only.
**Report extra:** (a) the same signal days run with the full IBS exit (close > SMA5): share of the multi-day profit
earned by the first night, and $ per hour held; (b) bounce nights after gap-down vs gap-up opens; (c) X4/X5 fill
rates. Baseline: plain IBS < 0.2 on the same days (does the shorter hold keep most of the edge with less risk?).
**Trades / hold / size:** ~35-45 a year with z = 0, ~15-20 with z = 1; hold 9-24 hours. Expect roughly 0.15-0.3% per
trade (about 4-8 points in 2013, 30-60 in 2025) vs 1.12 cost - big enough even in the early years.
**Sydney:** summer fully hand-placeable (entry 07:00-08:00, X4/X5 limit + stop rest overnight, exit at the next
close = 08:00 next morning; X1 by hand before bed). Winter (close = 06:00 Sydney) needs an alert/automation for the
entry; the exits can rest. X2/X3 need a timed order or automation.
**How it could fail:** the bounce may need 2-3 days (the first night may be the smallest part); crash nights (Mar
2020, Aug 2024, Apr 2025) gap through the stop; E2 buys before the final 15:00-16:00 flush (LETF flow is heaviest
in the last 30 minutes) - that is exactly what the test should show.
**Score 4** - the lab's strongest edge, shorter hold, placeable, few parameters.

---------------------------------------------------------------------------------------------------------------------

## D2. Closing-Pressure Overnight Fade (both sides, out before the 08:30 data)  - DAY TRADE (1 night) - score 3

**Who pays us:** leveraged and inverse ETFs must buy after up days and sell after down days at the close, in size
proportional to the day's move (Cheng & Madhavan 2009); index funds and vol-target funds also trade the close
regardless of price. That demand pushes the close past fair value and it gives back overnight (Bot A idea 10, never
tested). The pressure is set by the CLOSE-TO-CLOSE move (that is what LETFs rebalance on) and should show in the
last 30 minutes.
**Not a copy:** Bot A's late-day momentum traded INTO the close (15:30 -> 16:00) and died; this trades the reversal
AFTER the close. D1 is long-only and keyed on close location; D2 is keyed on the size of the day's move, takes both
sides, and is always out by 08:25 the next morning (before CPI/jobs releases). The tester reports the overlap with D1.
**Rules (at the 15:59 close):**
- R = close / prior close - 1; L30 = close / 15:29 close - 1.
- Signal: |R| >= z x sigma20, AND (filter version F on) L30 has the same sign as R (pressure visible into the close).
- Trade: fade - buy 1 if R < 0, sell 1 if R > 0, at the 15:59 close.
- Exit X (grid): X1 next 08:25 NY close; X2 next 09:30 open; X3 next 10:00 close.
- Stop: resting, entry -/+ 1.5 x ATR14.
**Grid:** z {1.0, 1.5, 2.0} x F {off, on} x X {1, 2, 3} x sides {both, long only} = 36. Shorts reported alone too.
**Report extra:** per-year table split before/after 2018 (LETF assets grew a lot - say plainly if the edge is only
recent); results on FOMC/CPI eves vs other days.
**Trades / hold / size:** z = 1.5 is about 30 a year both sides; hold ~16 hours (overnight only). Expect 0.1-0.25% a
trade (3-7 points in 2013) - cost-tight in 2013-2016, fine later.
**Sydney:** summer: entry by hand at 08:00 Sydney, X1 exit by hand at 00:25 Sydney before bed - fully manual.
Winter: entry at 06:00 Sydney needs automation; X1 at 22:25 Sydney by hand.
**How it could fail:** big days are often news days whose move continues overnight (2020, 2022); shorts fight the
equity "overnight drift" (most equity returns arrive overnight); the reason may only bite in recent years (fitted to
the period the pick cannot see). The lab's overnight-only holding died on cost - this keeps only big-move nights.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## D3. First-Hour Width Switch (wide first hour = follow the break, narrow = fade the edges)  - DAY TRADE - score 3

**Who pays us:** a first hour much WIDER than usual means information arrived and dealers are likely short gamma:
hedging flows push the same way for the rest of the day (the noise-area mechanism), so a break of that wide range
should run far - far enough to beat cost. A first hour much NARROWER than usual is a balance day where dealers are
long gamma and range edges hold; stretched pokes beyond it are sold/bought back.
**Not a copy:** Bot B's first-hour range break/fade at 10:30 traded EVERY day (0.51 at 0.005%, -0.12 at real cost);
NQ Stats' IB rule kept middle-sized first hours. Here the first hour's size relative to its own 20-day normal picks
WHICH rule runs, and medium days trade nothing. The narrow-day fade is the risky half (the lab's fades died) - it is
declared so the switch is tested as asked, and reported separately so it can be dropped honestly.
**Rules (1-minute data; orders live 10:30-15:30, flat 15:59, one trade a day):**
- FH = 09:30-10:29 high - low; W = FH / average FH of the last 20 sessions.
- Wide (W >= w_hi): at 10:30 an OCO pair: buy stop FH high + 1 tick, sell stop FH low - 1 tick. Stop-loss at the FH
  midpoint. Exit (grid): 15:59 close (no target), or resting target at entry +/- 1.0 x FH (traded through).
- Narrow (W <= w_lo, arm on/off): at 10:30 an OCO pair: sell limit FH high + 0.25 x FH, buy limit FH low - 0.25 x FH.
  Stop 0.75 x FH beyond the entry; target the FH midpoint (traded through); else out 15:59.
- Medium days: no trade (report what the wide-day break rule would have done on them = the removed trades).
- Control: Bot B's all-days break (1 version, for comparison only).
**Grid:** w_hi {1.3, 1.6} x wide exit {15:59, 1 x FH} x w_lo {0.6, 0.75} x narrow arm {on, off} = 16 (+1 control).
**Trades / hold / size:** wide days ~15-20% of sessions (~40-50 a year, ~85% trigger), narrow fills ~20-30 a year;
hold 1-5 hours. Wide-day FH is ~1-1.5% of price, so a half-FH follow-through is 15-25 points in 2013 - large vs cost.
**Sydney:** winter: the bracket goes in at 10:30 NY = 00:30 Sydney, just before bed (stop and target rest; the 15:59
close needs a timed order). Summer: automation.
**How it could fail:** wide first hours on CPI/FOMC weeks often whip back (one-sided news spike then reversal); the
narrow fade is the lab's losing mirror in a new coat; W thresholds are a mild fit. Removed-trade report decides it.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## D4. Two-Index Agreement Noise Area (NQ trades only when the S&P breaks out too)  - DAY TRADE - score 3

**Who pays us:** the noise-area edge is paid by index hedgers and short-gamma dealers chasing moves away from the
open. Those flows are index-wide (macro news, futures hedging, CTA/vol-target flows), so they move NQ AND ES. A
Nasdaq-only break is usually a mega-cap stock story; single-stock market makers absorb it and it partly reverses
inside the day. Requiring the S&P to break its own band keeps the days where the payer is present. This is also the
lab's version of "NQ vs ES divergence": instead of trading the spread (pairs family dead; four cost legs), the
divergence decides when NOT to follow.
**Not a copy:** round 5/6 noise-area tests filtered by DAY type known before the open (NR4, VIX, RSI(5) - all
hurt). This is a same-moment cross-market check at each :00/:30 decision.
**Rules (1-minute data; checks at the 10:00, 10:30 ... 15:30 closes; flat 15:59):**
- Bands (round-5 engine, unchanged): upper = max(open, prior close) x (1 + VM x sigma_k), lower = min(...) x (1 -
  VM x sigma_k), sigma_k = mean |price at minute k / open - 1| over the last 14 sessions; computed for NQ and ES.
- NQ long when NQ > its upper band AND agreement A holds; short mirrored.
- A (grid): A0 none (control = the round-5 near-miss); A1 ES beyond ITS band the same way; A2 ES beyond half its band
  the same way (looser).
- Exit (grid): round-5 (stop = band/VWAP, judged at checks); or "hold": stop at the opposite band, out 15:59.
- Entries (grid): first only / all (flips allowed as round 5).
**Grid:** VM {1.0, 1.5} x A {0, 1, 2} x exit {round-5, hold} x entries {first, all} = 24. Also run on ES with NQ as the
confirmer (expected weaker; the S&P never carried the noise area).
**Report extra:** the trades A1 removes (NQ broke, ES did not) per period - they must lose AFTER 2021 too; their
mirror (fading those trades) as a report-only line. Slot shuffle must shuffle NQ and ES slots together (same
permutation) so their link survives in the null.
**Trades / hold / size:** plain noise area ~150-200 a year; A1 keeps maybe 55-70%; hold 1-4 hours. Average trade is
the open question: it has to rise by ~1 point to fix the p1 cost problem.
**Sydney:** needs automation (NY session).
**How it could fail:** NQ and ES agree most of the time (correlation ~0.9), so A1 may remove few trades and change
nothing; the removed NQ-only days may be the big tech-led trend days (2023-2024 AI rally) - the filter would then
remove winners after 2021.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## D5. News-Morning Drive (CPI and jobs-report days: a bracket set before bed, or a 09:45 follow)  - DAY TRADE - score 3

**Who pays us:** CPI and the jobs report (08:30 NY) are the biggest scheduled shocks to index futures. Futures react
in seconds, but the cash stock market only opens at 09:30, and the slow money - mutual funds, pensions, vol-target
and risk-parity funds - re-hedges over the following hours, so the day keeps drifting in the direction of the
surprise (intraday momentum is stronger on macro-news days: Gao, Han, Li & Zhou 2018). The days are known weeks
ahead (BLS calendar), so no look-ahead.
**Not a copy:** no lab test singled out release days (gap-and-go used calm trend days; "skip news days" was only a
filter in the Daily FVG). Mode A is the first lab design built around a resting bracket the user places at bedtime.
**Days:** set "core" = CPI + Employment Situation release days (~24 a year), from the BLS archive; set "wide" = core +
PPI + retail sales + GDP advance (~55 a year). Half-days and days with no 08:30 release excluded.
**Mode A - bedtime bracket (08:25 NY = 00:25 Sydney summer):**
- At the 08:25 close P0: M = median |P(08:45) - P(08:25)| over the last 12 release days of the same set (prior only).
- OCO: buy stop P0 + k x M, sell stop P0 - k x M, live 08:30-11:00. Stop-loss at P0 (the pre-release price).
- Exit (grid): 11:00 close, or 15:59 close. No target.
**Mode B - confirmation (09:45 NY = 23:45 Sydney winter):**
- At the 09:45 close: if price is beyond the prior 15:59 close by >= g x ATR14 AND beyond the 09:30 open the same way
  -> enter that way. Stop at the opposite 09:30-09:44 extreme. Exit (grid): 15:59, or resting 2R target.
**Grid:** Mode A: k {1.0, 1.5} x exit {11:00, 15:59} = 4; Mode B: g {0.25, 0.5} x exit {15:59, 2R} = 4; x day set
{core, wide} = 16. Placebo: the same rules on random non-release days, same count per year.
**Report extra:** a news-slippage stress for Mode A (+4 ticks a side on the stop entry - stop orders on releases slip
more than the CFD minute bars show); both-sides-filled whipsaws counted (OCO should cancel the second leg).
**Trades / hold / size:** core ~24 a year (Mode A fills ~70-85%), wide ~55; hold 2-7 hours. Release-day ranges are
~1.3-1.5x normal: 0.3-0.6% moves - large vs cost. p3 has only ~33 core days: the 30-trade rule is tight.
**Sydney:** Mode A fully hand-placeable in summer at 00:25 before bed (stop + 11:00 exit needs a timed order, or use
the 15:59 version and close at waking 07:00 = 15:00 NY). Mode B hand-placeable in winter at 23:45.
**How it could fail:** CPI spikes often reverse ("the first move is the wrong move"); stop-entry slippage on news is
large and the CFD data under-states it; few trades a year. The placebo-day test is the decider.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## D6. FOMC Afternoon Follow (trade the post-press-conference direction into the close)  - DAY TRADE - score 2

**Who pays us:** at 14:00 the statement hits and algorithms react to headlines; by 15:00 the press conference
(14:30) has given the real message. Funds that re-hedge after the meeting do it over the last hour and the next
morning, so the 14:00-15:00 direction should carry on.
**Not a copy:** the lab tested the pre-FOMC drift (died after publication) and the FOMC even-week cycle (faded); the
announcement afternoon itself was never tested.
**Rules:** scheduled FOMC statement days only (8 a year; from the Fed calendar). D = close(15:00) - close(13:55). If
|D| >= m x ATR14, enter the direction of D at the 15:00 close. Stop at the opposite 14:00-15:00 extreme. Exit (grid):
15:59 close, or next day 10:00 close (one night).
**Grid:** m {0.25, 0.5} x exit {15:59, next 10:00} = 4 (+4 report-only mirror = fade, for honesty). Pooled NQ + ES.
Placebo: same rules at 15:00 on random non-FOMC days.
**Trades / hold / size:** ~6-8 a year (some days fail the m test); 1 hour or 1 night; FOMC afternoons move 0.5-1.5%.
**Sydney:** summer: 15:00 NY = 07:00 Sydney - the user is just awake; fully by hand. Winter: automation.
**How it could fail:** ~100 trades in 13 years and ~11 in p3 (fails the 30-trade rule by design); the press
conference often reverses again in the last hour. Judge on pooled t and the placebo; keep it small.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## D7. Pre-Holiday Close (buy the last close before a market holiday or half-day)  - DAY TRADE (1 night) - score 2

**Who pays us:** before a market closure, short sellers and hedgers do not want to carry risk they cannot trade
(the closure is a gap they cannot manage), so they cover into the last close; thin volume lets that buying move
price (Ariel 1990; Lakonishok & Smidt 1988; Kim & Park 1994 found it in many countries).
**Not a copy:** turn-of-month and month-end calendars were tested; holidays never.
**Rules:** buy at the 15:59 close of the last session before each NYSE full holiday and before each half-day
(day after Thanksgiving, Christmas Eve, July 3 where it applies). Exit (grid): next session's 09:30 open; next
session's close (13:00 on half-days); 2 closes later. Condition (grid): all such days / only if that day's IBS < 0.5.
Resting stop 2 x ATR14.
**Grid:** exit {3} x condition {2} = 6. Yahoo 1993-2012 gate first (long history, ~230 events).
**Trades / hold / size:** ~10-12 a year; hold 1 night to 2 days; pre-holiday returns in old studies ~0.2-0.3% a day
(5-8 points in 2013) vs 1.12 cost.
**Sydney:** fully hand-placeable (close-based, exits at the close).
**How it could fail:** a published 1990 anomaly - may have been arbitraged away (pre-FOMC and turn-of-month went
that way); ~15 trades in p3, too few for the 30-trade rule. Holding the index is a hard baseline on these days.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## D8. Time-of-Day Expansion Bar (follow a bar that is huge FOR ITS TIME OF DAY)  - DAY TRADE - score 3

**Who pays us:** big institutions split large orders and work them for hours; a bar far bigger than that half hour
usually is shows a large order (or news) starting, and the rest of the order keeps pushing (order-splitting and
square-root impact: the meta-order's later pieces arrive after its first). Normalising by the time of day matters:
the 09:30 and 15:30 bars are always big (the U-shape), so raw "big bar" rules mostly catch routine opens; a big
12:30 bar is rare and informative.
**Not a copy:** the noise area measures the cumulative distance from the open; Supertrend, ORB and Crabel use ATR or
the opening range; the lab's TTM/Bollinger tests used volatility contraction. No lab test has compared a bar with
the same slot on earlier days.
**Rules (30-minute bars 09:30-16:00; version on 15-minute bars):**
- For each slot s, TR_s = median range of slot s over the last 40 sessions (prior days only).
- Expansion bar: a bar ending 10:30-14:30 (not the first bar) with range >= e x TR_s that closes in its top quarter
  (long) or bottom quarter (short).
- Entry at that bar's close in its direction; one trade a day (the first expansion bar).
- Stop: the far end of the expansion bar (wide), resting. Exit (grid): 15:59 close, or resting 2R target.
- Trend option (grid): none / only in the direction of the prior daily close vs its SMA50.
**Grid:** e {2.0, 2.5} x exit {15:59, 2R} x trend {none, SMA50} x bar size {15m, 30m} = 16.
**Report extra:** the opening bar included as a report-only line (shows why the time-of-day normalising matters);
bars on 08:30-release and FOMC days vs other days.
**Trades / hold / size:** ~40-70 a year at e = 2.0; hold 1.5-5 hours; expect 0.15-0.3% a trade if follow-through is
real (4-8 points in 2013) vs 1.12 cost; risk per trade is one bar's range, so R-multiples stay modest.
**Sydney:** needs automation (NY session). TradingView alert on the bar close.
**How it could fail:** big mid-day bars are often climaxes (stop runs) that reverse, more so in the long-gamma years
after 2022; the stop at the bar's far end can be a full 0.5-1% of price.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## S1. Washout Thrust (buy the first big strong-close up day after a capitulation)  - SWING, <= 10 days - score 3

**Who pays us:** after a washout, vol-target and trend (CTA) funds have cut exposure; when realised volatility
starts falling they must buy back mechanically over the next 1-2 weeks, and short sellers cover. A broad, strong
up day right after the low (Zweig's breadth thrust / Desmond's 90% up-day idea, here with index prices) marks the
switch from forced sellers to forced buyers. This buys STRENGTH after the low, not the weak close.
**Not a copy:** every lab dip rule buys weakness at the close; Smash Day and the dip reclaim bought a stop the NEXT
day above a weak day (reclaim died). Here the entry is the close of a big up day within days of a 20-day low, held
on the re-leveraging, with a failure exit under the thrust day.
**Rules (daily session bars, at the 15:59 close):**
- Washout: a close at the lowest close of 20 days occurred within the last N sessions (N {5, 10}).
- Thrust day (today): close-to-close return >= z x sigma20 (z {1.5, 2.0}) AND IBS >= 0.7.
- Buy 1 at the close. Exit: first close below the thrust day's low (stop S1) or a resting stop at thrust low -
  0.5 x ATR14 (S2); else time exit after H closes (H {5, 10}).
- Version (report only): require ES to pass the same thrust test the same day (breadth).
**Grid:** N {5, 10} x z {1.5, 2.0} x H {5, 10} x stop {S1, S2} = 16. Gate: Yahoo 1993-2012 (2000-2003 and 2008 bear
rallies are the hard test). Pooled NQ + ES.
**Trades / hold / size:** ~6-10 a year (clustered in corrections); hold 3-10 days; moves of 1-4% a trade - cost is
negligible.
**Sydney:** fully hand-placeable (close entry at 08:00 Sydney summer; stop rests).
**How it could fail:** bear-market rallies (2000-02, 2008, 2022) throw many thrusts that fail; too few trades per
period; long-only and partly "the market went up" - must beat random entries after 20-day lows (placebo).
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## S2. Weekly Flush (weekly IBS: buy a week that closed near its low)  - SWING, <= 2 weeks - score 3

**Who pays us:** the user's IBS edge at the next horizon up. Funds that de-risk on a bad week do it into Friday's
close (nobody wants to hold unhedged risk over a weekend after a weak week), and weekly-rebalanced products and
weekly-option hedgers add to it; that selling is mechanical and gives back over the following days.
**Not a copy:** the daily IBS and its cousins use daily bars; the XLP weekly RSI(2) was a staples ETF (removed by the
user); the narrow-week bracket was a breakout. Weekly close location on NQ/ES is new and has ~10x fewer trades than
daily IBS, so a cleaner luck test.
**Rules:** weekly bar = Monday 09:30 - last session's 15:59 of the week. At the week's last close: weekly IBS <
theta AND (z on) weekly return <= -z x st. dev. of the last 26 weekly returns. Buy 1 at that close. Exit (grid):
first daily close above the week's midpoint (H + L) / 2, or first daily close above the daily SMA5; time cap 10
sessions. Stop (grid): resting 3 x ATR14 below entry, or none (time cap only).
**Grid:** theta {0.15, 0.25} x z {0, 1.0} x exit {midpoint, SMA5} x stop {3 ATR, none} = 16. Yahoo gate first.
**Report extra:** overlap with daily IBS on the same Fridays - trades only the weekly rule takes vs trades both take
(does the weekly view add anything over the user's daily rule?).
**Trades / hold / size:** ~8-12 a year; hold 2-10 days; ~1-2% a trade.
**Sydney:** fully hand-placeable (Friday close = Saturday 08:00 Sydney summer; stop rests).
**How it could fail:** index weekly returns were historically slightly trending (positively autocorrelated), not
reversing; few trades; may just be daily IBS on Fridays.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## S3. Bear-Rally Fade (short a short-covering spike below the 200-day average)  - SWING, <= 5 days - score 2

**Who pays us:** in a downtrend with high fear, sharp up days are mostly short covering and dealer re-hedging,
while vol-target funds (whose allowed exposure is low when realised volatility is high) and de-risking institutions
sell into strength. Shorting those spikes is paid by the forced buyers (short coverers).
**Not a copy:** the lab's dip family is long-only; the round-6 combos 2 short leg was a CALM-regime honesty check
(VIX/VIX3M < 0.85). This is the stress-regime mirror, as a diversifier for 2018 Q4 / 2020 / 2022-type years.
**Rules (at the 15:59 close):** regime R: close < SMA200 (R1), or close < SMA200 AND VXN (VIX for ES) prior close >
its 1-year median (R2). Signal: IBS >= q AND close-to-close return >= +1.0 x sigma20. Sell 1 at the close. Exit
(grid): first close below the SMA5, or after 2 closes; cap 5. Stop: resting 2 x ATR14 above entry.
**Grid:** R {1, 2} x q {0.8, 0.9} x exit {SMA5, 2 closes} = 8. Yahoo gate (2000-02, 2008 are its home ground).
**Trades / hold / size:** ~5-10 a year, clustered; hold 1-5 days; 1-3% moves.
**Sydney:** fully hand-placeable.
**How it could fail:** V-shaped recoveries (Jan 2019, Apr 2020, Jan 2023, Apr-May 2025) start with exactly these
spikes; shorting the index fights its long drift (lab shorts usually lost). Value is as a hedge, not a standalone.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## S4. Weekly Opening Range, trend side only (Monday's range, bracket for Tue-Fri)  - SWING, <= 4 days - score 2

**Who pays us:** Monday's session sets where the week's buyers and sellers meet; a break beyond it later in the week
pulls in weekly-option hedgers and trend funds that act on weekly levels. Taking only the break in the direction of
the 1/3/12-month trend score (the "compass" that made every Compass IRB version positive by sitting out
downtrends) avoids most counter-trend false breaks.
**Not a copy:** the narrow-week bracket (died) bracketed the week after a narrow week, both sides; yesterday's
high/low breaks died. This uses Monday's range, one side only, held to Friday.
**Rules:** after Monday's 15:59 close: compass = average of sign(1-month, 3-month, 12-month return) at that close.
If compass > 0: buy stop at Monday high + 0.1 x ATR14 (if < 0: sell stop at Monday low - 0.1 x ATR14; compass 0 = no
trade), live Tue-Fri. Stop: Monday midpoint (M1) or Monday's other extreme (M2). Exit (grid): Friday 15:59, or
resting target entry +/- 1.5 x Monday range. If Monday was a holiday, use the first session of the week.
**Grid:** stop {M1, M2} x exit {Friday, 1.5 x range} x sides {trend side, both sides (control)} = 8. Yahoo gate.
**Trades / hold / size:** ~30-40 a year (fills); hold 1-4 days; 1-2% moves.
**Sydney:** fully placeable - the order goes in Tuesday 08:00 Sydney (summer) and rests all week.
**How it could fail:** weekly levels may be no better than daily ones (which lost both ways); the compass part may
simply be "long the market in up-trends", so it must beat random-entry longs held the same days.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## Ideas looked at and NOT designed (so nobody spends trials on them)

- **Calm-day fade / storm-day follow of moves away from the open:** the calm-day fade is the round-6 noise fade, which
  lost in every period even before costs; the storm-day follow is the VIX/VXN-gated noise area (round-6 idea 13,
  its day filters VXN-median, VXN-stretch, wide prior range), which did not beat the plain rule. Both halves are already answered.
- **NQ vs ES spread trading:** pairs family died in round 1; four cost legs; tech-beta trend in the ratio. Used
  instead as a "don't follow" check inside D4.
- **Close-to-open gap + first 30 minutes:** gap-and-go on calm days, gap fade on stress days, Oops, weekend gap and
  round-1 gap rules all died; a new gap rule would be a cousin. D5 Mode B is the only gap-like part and is limited
  to release days.
- **Late-day reversal in the 0DTE era:** visible only after 2022, so it cannot be picked on p1 (Bot A's call).
- **Lunch-range break into the afternoon:** the last hour now tends to reverse the day (Bot A), which works against
  it, and the noise area already holds those trends.

## Ranking and suggested order for testers

| # | Design | Type | Hold | Trades a year | Placeable from Sydney | Grid | Score |
|---|---|---|---|---|---|---|---|
| D1 | Late-Flush Overnight Bounce | day (1 night) | 9-24 h | 15-45 | summer yes; winter entry needs alert | 40 | 4 |
| D2 | Closing-Pressure Overnight Fade | day (1 night) | ~16 h | ~30 | summer yes; winter entry needs alert | 36 | 3 |
| D3 | First-Hour Width Switch | day | 1-5 h | 60-80 | winter bracket at 00:30; summer automation | 17 | 3 |
| D4 | Two-Index Agreement Noise Area | day | 1-4 h | 90-130 | automation | 24 | 3 |
| D5 | News-Morning Drive (CPI / jobs) | day | 2-7 h | 20-55 | summer bracket at 00:25; winter 23:45 | 16 | 3 |
| D8 | Time-of-Day Expansion Bar | day | 1.5-5 h | 40-70 | automation | 16 | 3 |
| D6 | FOMC Afternoon Follow | day / 1 night | 1 h-1 night | 6-8 | summer by hand at 07:00 | 4 | 2 |
| D7 | Pre-Holiday Close | day (1 night) | 1 night-2 days | 10-12 | yes | 6 | 2 |
| S1 | Washout Thrust | swing | 3-10 days | 6-10 | yes | 16 | 3 |
| S2 | Weekly Flush (weekly IBS) | swing | 2-10 days | 8-12 | yes | 16 | 3 |
| S3 | Bear-Rally Fade (short) | swing | 1-5 days | 5-10 | yes | 8 | 2 |
| S4 | Weekly Opening Range, trend side | swing | 1-4 days | 30-40 | yes (Tuesday 08:00) | 8 | 2 |

Suggested tester grouping (one shared harness each, one luck family each):
- **Close-to-morning family (D1, D2, D7)** - one daily/overnight engine on minutes; day-shift placebo + family-wise
  day shuffle. Start here: D1 is the best day-trade candidate in this file and the most "before bed" friendly.
- **NY-session family (D3, D4, D8)** - minute engine, slot shuffle (D4 shuffles NQ and ES together).
- **Event days (D5, D6)** - needs the BLS and Fed calendars (prior-known dates only); placebo-date test.
- **Swing family (S1, S2, S3, S4)** - daily engine with the Yahoo 1993-2012 gate first.
Baselines every long design must beat on the same days: plain IBS < 0.2 and the round-3 Dip buy + VIX stretch (D1,
D7, S1, S2); the plain round-5 noise area (D3, D4, D8); random-day placebos (D5, D6, D7); holding the index at the
same exposure (all long-only designs).
