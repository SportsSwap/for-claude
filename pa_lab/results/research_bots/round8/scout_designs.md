# Round 8 - Scout C ("designer"): 11 original designs, 8 of them day trades, across MNQ/MES, gold and the ASX 200 (2026-12-23)

Written from the lab's notes only (CLAUDE.md, round8/round7/round6 BRIEF.md, MARKETS_GOLD_ASX.md, round7/scout_designs.md,
round6/scout_combos.md, every round-6 and round-7 SCOREBOARD.md, round7/t1/dip_limit_day results, ontology/MEMORY.md and
MEMORY_DETAILS.md). NO market data was read. Nothing here is a result: each design is an idea for a tester to DECLARE
and test under the standing rules. Round-6 combos and round-7 designs are not repeated (where a design re-uses a
part, it says which part and what is new). All numbers for trades a year and average move are EXPECTATIONS, not data.

## What the lab taught, and how these designs use it

1. The best edge is the weak close (IBS / dip + VIX stretch), paid by mechanical sellers at the US close. As a day
   trade (round-7 dip limit) it held in every period (1.22 / 1.25 / 1.24, 82% winners) but only ~8 trades a year, and
   the limit MISSED the best bounces (unfilled signal days rose +1.6% next session). -> D1 multiplies the trades by
   running the same rule on four markets with sizing instead of a filter; D2 adds a second, resting leg that catches
   the bounces the limit misses.
2. Sizing beats filtering (pension-flow 2nd contract; stretch as a size, not a gate). -> D1, S1, S3 use a ranking
   signal for a 2nd contract, never to skip trades.
3. Weekly IBS adds trades that daily IBS does not take (73-76% new). -> S2 spreads it over four markets.
4. Intraday: FOLLOW moves inside a session (noise area, opening drive), never fade them (noise fade, implied-move fade,
   gap fade all lost). Reverse only ACROSS a close or across a change of market (who is trading). -> D3, D4, D5
   reverse only across a hand-over (US close -> ASX open, ASX close -> next ASX open, New York -> Asia); D6, D7 follow.
5. Event and flow edges are real but rare (FOMC reversal, dash for cash). -> D8 pools central-bank days over markets
   instead of re-picking the FOMC rule; S3 uses an Australian flow only as a size.
6. Large average trade vs the fixed cost; few parameters; small grids (~390 versions + ~26 mirror rows in all 11 designs).
7. New for round 8: the user's Sydney day. Six designs (D3, D4, D5, D6, D8-RBA, S3) are placed fully BY HAND while the
   user is awake; D1, D2, S1, S2 have a hand-placed version.

## Rules every design shares (not repeated below)

- Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 ONLY (2026 is the user's TradingView test): NQ, ES, XAUUSD, AUSIDXAUD
  (check round8/DATA.md for the exact AUS200 hours - if the CFD has no SPI night session, every ASX rule below still
  works: it only needs the day session plus US data). Daily-rule designs: Yahoo old-years gate first (^NDX/^GSPC
  1993-2012, GC=F 2001-2012, ^AXJO 1993-2012). Close any position before a data gap > 5 days (Feb-May 2013 hole on NQ/ES;
  tester checks gold/ASX for their own holes in DATA.md).
- Periods: p1 Dec 2012 - Sep 2021 (pick here only, robust neighbour score), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025.
- Sessions (match MARKETS_GOLD_ASX.md so the Pine "Market hours: Auto" does the same thing):
  US = 09:30-16:00 New York (close = 15:59 bar close). GOLD = COMEX day 08:20-13:30 New York (close = 13:29 bar close),
  except where a design says "gold 24h day" = 18:00-17:00 New York (close = 16:59 bar; the daily candle TradingView
  shows on OANDA:XAUUSD). ASX = SPI day session 09:50-16:30 Sydney (close = 16:29 bar), "cash open" = 10:10 (the
  staggered ASX open ends ~10:09), "cash close" = 16:10 closing auction.
- Indicators from completed sessions only: IBS, ATR14 (session true range), sigma20 (20 prior session returns), SMA(n).
  Stretch gate (the round-3 F2) = vol index prior close >= 1.05 x SMA10 of its prior closes: VXN/VIX for NQ, VIX for ES,
  GVZ for gold (Yahoo ^GVZ from 2008), XVI for the ASX if DATA.md has a clean daily history, otherwise the prior US VIX
  close (known before the ASX day session; say which was used).
- Costs (round trip, per 1 contract) and the extra cost runs (2x cost, "bad fills" = +2 ticks a side on every stop and
  market order, 0.005% and 0.02%):
  | market | contract | $/point | real round trip | in points |
  |---|---|---|---|---|
  | Nasdaq | MNQ | $2 | $0.62/side + 1 tick/side | 1.12 pts |
  | S&P 500 | MES | $5 | $0.62/side + 1 tick/side | 0.75 pts |
  | Gold | MGC | $10 | $0.62/side + 1 tick (0.10)/side | 0.324 pts (GC: report too) |
  | ASX 200 | SPI mini (AM) / SPI (AP) | A$5 / A$25 | A$3/side + 1 tick (1 pt)/side | 3.2 pts mini / 2.24 pts AP |
  ASX dollars are reported in A$ (no currency conversion). Limits / targets fill only when traded THROUGH (touch
  variant reported); stops on a touch or at a gap-through open; entries at a bar close happen at that close.
- Report (every pick): $ a year, average $ a trade, worst month, worst drop, longest losing streak, without the best 1%,
  buys vs sells, per year, versions positive per period, filtered-out trades (CLAUDE.md item 6), hold times.
- Luck: day-shift placebo + family-wise day shuffle for close-to-close / signal designs (D1-D5, S1-S3); slot shuffle for
  the intraday followers (D6, D7); placebo dates for D8; Bonferroni t-test and deflated Sharpe over ALL TRIALS.csv
  rows; random-walk run; 10,000 trade-order reshuffles. Failing ONLY the luck test = keep with a labelled script.
- Pine: everything in MARKETS_GOLD_ASX.md plus round6/round7 rules (margin 0, Position size, NNQ/NES history symbol,
  title < 120 characters with the lab status, UTC for time_tradingday). Designs that use London / Asian clock windows
  add inputs in London or New York time (never Nasdaq points: every threshold is ATR- or sigma-scaled).
- Sydney clock (the user sleeps ~00:30-07:00 Sydney). NY = Sydney - 16 h (early Nov - mid Mar), - 14 h (early Apr -
  early Oct), - 15 h in the shoulder weeks. London = Sydney - 11 h (Nov-Mar), - 9 h (Apr-Sep), - 10 h shoulders.

  | event | NY / London time | Sydney summer | Sydney winter |
  |---|---|---|---|
  | London open | 08:00 London (03:00 NY) | 19:00 | 17:00 |
  | LBMA PM auction | 15:00 London (10:00 NY) | 02:00 - asleep | 00:00 |
  | COMEX open / settle | 08:20 / 13:30 NY | 00:20 / 05:30 - asleep | 22:20 / 03:30 |
  | US close | 16:00 NY | 08:00 | 06:00 |
  | gold daily candle close | 17:00 NY | 09:00 | 07:00 |
  | Globex reopen | 18:00 NY | 10:00 | 08:00 |
  | FOMC statement | 14:00 NY | 06:00 | 04:00 |
  | SPI day session / cash close | - | 09:50-16:30 / 16:10 | same |
  | RBA decision | - | 14:30 | 14:30 |

---------------------------------------------------------------------------------------------------------------------

## D1. Four-Market Dip-Limit Book, sized by stretch (NQ + ES + gold + ASX)  - DAY TRADE - score 4

**Why it should work (who pays us):** the round-7 dip limit is paid by the next session's early flush after a weak close
(late sellers, margin calls, stops) and is out on the snap-back to the prior close. It held in every period but was
rare (~8 a year). Rarity came from the stretch GATE; the lab later learned that a ranking signal is better used as a
SIZE. So: take every weak close on four markets with 1 contract, and a 2nd contract when the vol index is stretched.
Gold and the ASX add days that are NOT US dip days (gold is mostly uncorrelated with stocks; ASX weak closes include
local selling the US never sees).
**Not a past test:** round 7 ran it on NQ/ES with the gate only; G0 (no gate) was in its grid but never as a book, never
with stretch as a size, never on gold or the ASX.
**Rules (each market m on its own session, decided at its close C_t):**
- Signal: IBS_t < 0.25.  Size: 1 contract; mode C adds a 2nd contract when the stretch gate is on.
- Order for session t+1 (that market's next session): buy LIMIT at C_t - k x ATR14 (through-fill), live from the
  session open to 5 minutes before its close. Unfilled = cancelled.
- Exit: X2 resting target at C_t (the prior close), else market 1 minute before the session close; or X1 = the session
  close only. No stop (lab: no tight stops on mean reversion), plus the disaster check below.
- Book: 1 MNQ + 1 MES + 1 MGC + 1 mini SPI (roughly equal $ per ATR at 2025 prices: MNQ ~$480, MES ~$300, MGC ~$480,
  mini SPI ~A$400). Also report an ATR-equalised book (risk weights fixed from prior-year ATRs; a size, not a filter).
**Grid:** mode {A = gate only (the round-7 rule), B = all dips 1 contract, C = all dips + 2nd on stretch} x k {0.25, 0.5}
x exit {X1, X2} = 12 per market; book {NQ + gold + ASX, NQ + ES + gold + ASX} = 24 book versions (48 market runs).
Gold variant (reported, not picked): the gold 24h day (signal 17:00 NY, limit live 18:00-16:55 NY).
Pick on the p1 BOOK Sharpe (robust). Pass bar applies to the book; each market reported apart, and each market's
signal days vs random days (does IBS < 0.25 matter on gold and the ASX, or is it the limit doing the work?).
**Report extra:** trades per market per year; % of book trades on days with no US dip (the "new" trades) and their
average; correlation of daily book P&L legs; fill rate and unfilled-day next-session return per market; mode B vs C.
**Trades / hold / move vs cost:** mode A ~8 a year per market; mode B/C ~25-30 fills a year per market (IBS < 0.25 is ~20%
of days, fills ~55-60%) -> ~70-100 book trades a year. Hold 1-4 hours. Expected average per fill: MNQ $30-80 vs $2.24
cost; MGC 0.25 ATR target ~ 0.3% ~ $60-120 vs $3.24; mini SPI ~15-20 pts ~ A$75-100 vs A$16.
**From Sydney:** US legs: see the close at 08:00 Sydney (summer), place limit + target before bed, exit at the next close
by hand at 08:00 (summer) or a broker timed/TAS order (winter). Gold COMEX legs trade 00:20-05:30 Sydney: resting limit
+ target + a timed exit (the gold-24h variant is fully by hand: decide 09:00, exit next 09:00 Sydney summer). ASX legs:
all by hand - decide at 16:29, limit live 09:50-16:25 next day, exit 16:25.
**How it could fail:** gold has no closing-auction flow, so its weak closes may just keep trending (gold trends more
than stock indices); ASX dips are often US dips seen a few hours later (the book doubles the same bet); NQ and ES
dips are nearly the same days (a book with both doubles risk - hence the "one US index" book); the 2nd contract
deepens drops in clustered sell-offs (2020, 2022).

## D2. Dip-Day OCO Long: limit below OR buy-stop above, both placed before bed  - DAY TRADE - score 3

**Why it should work:** after a weak close, the next session does one of two things: flushes first and bounces (the
limit catches it) or bounces straight away (the limit never fills: those days rose +1.6% close to close in round 7).
A one-cancels-other pair - a buy limit under the close and a buy stop just above it - is long on BOTH paths, and the
whole order is set before bed. The stop leg is not "buying strength" in general (which lost: Smash Day, thrust,
reclaim); it only buys strength on the morning after a forced-selling close.
**Not a past test:** round 7 = the limit leg only; round 6 "dip reclaim" = a DAILY buy stop at the prior HIGH held for
days, judged inconclusive because daily bars cannot order the fills. This is an intraday OCO on minutes, flat by 16:00.
**Rules (NQ and ES, signal at the 16:00 close t: IBS_t < 0.25; gate G0 off / G1 stretch):**
- Session t+1, 09:30-15:55 NY, OCO: buy LIMIT at C_t - k x ATR14 | buy STOP at C_t + s x ATR14 (a gap open above the
  stop fills at the open, honestly). The first to fill cancels the other.
- Limit leg exit: target at C_t, else 16:00 (the round-7 rule). Stop leg exit: target fill + t x ATR14 {0.5, 1.0} or
  16:00 only; protective stop {none, C_t - 0.5 x ATR14} (below the prior close = the bounce failed).
**Grid:** k {0.25, 0.5} x s {0.10, 0.25} x stop-leg exit {16:00, +0.5 ATR, +1.0 ATR} x stop-leg stop {none, C - 0.5 ATR}
x gate {G0, G1} = 48 per market; pooled NQ + ES pick. Reported, not picked: limit leg alone, stop leg alone.
**Report extra:** P&L split by leg; RTH-only return (09:30 -> 16:00) of the days the limit would NOT have filled (if it
is near zero, the +1.6% was all in the overnight gap and the stop leg has nothing to catch); gap-through fills.
**Trades / hold / move:** G1 ~8 signals a year, nearly all filled by one leg; G0 ~45 a year. Hold 1-5 hours. Expected
stop-leg average 0.3-0.6% if the bounce continues (~$80-200 on MNQ at 2025 prices) vs $2.24.
**From Sydney:** fully resting: OCO + attached target placed at 08:00 Sydney (summer) / by 23:00 (winter), exit 16:00 NY
by hand (summer 08:00) or timed order (winter 06:00).
**How it could fail:** the straight-up bounce may be mostly the overnight gap (the stop then fills at a gapped open
with nothing left); the stop leg buys false starts that roll over (the protective stop limits it); G0 trades many
weak dips.

## D3. Sydney Relay: buy the ASX's US-driven gap-down after a weak US close, out by the ASX close  - DAY TRADE - score 3

**Why it should work:** when the US closes weak (IBS low, down day), the ASX opens lower a few hours later, priced off
the US fall and the SPI night session. The ASX's own investors (super funds, retail, local market makers) did not
cause that selling and tend to absorb it during the ASX day, and the lab's strongest finding is that a weak US close
is a moment of forced, over-done selling. Reversing only across a hand-over (US close -> ASX open) follows the lab's
"reverse across a close, never inside a session" rule.
**Not a past test:** no lab test on the ASX; the NQ/ES gap fades (gap fade on stress days, NQ-vs-ES gap pair) faded a
market's OWN gap, inside its own session; here the gap comes from another market's close.
**Rules (ASX day d; the US session that closed at 06:00/08:00 Sydney this morning = US day d-1; Monday uses Friday):**
- US condition U: U1 ES IBS < 0.25 and ES down on the day; U2 the same on NQ; U0 none (every big ASX gap-down).
- ASX gap g = (SPI price at 10:10 - SPI day-session close of the previous ASX day) / ATR14 (SPI day sessions). Need g <= -G.
- Entry E1 market at the 10:10 bar close; E2 buy LIMIT at P(10:10) - 0.25 x ATR14, live 10:10-15:30.
- Exit X1 market at 16:25; X2 target at the previous ASX close (full gap fill), else 16:25; X3 target at half the gap.
- Stop {none, entry - 1.0 x ATR14}. No signal if the US day d-1 was a US holiday or the ASX day is a half day.
**Grid:** U {U0, U1, U2} x G {0.25, 0.5} x entry {E1, E2} x exit {X1, X2, X3} x stop {none, 1 ATR} = 72. Mirror
(sell the gap-down = "gap continues", same grid on U0 only, 12 versions) reported and counted, not picked.
**Report extra:** U1/U2 vs U0 (does the US weak close add anything over any gap-down?); the US next-session return on
the same days (is the ASX just front-running the US bounce?); gaps up after strong US closes (mirror, report only).
**Trades / hold / move:** U1 + G 0.25 ~15-25 a year; U0 ~35-50. Hold 2-6 hours. Gap of 0.5 ATR ~ 0.45% ~ 35 SPI points;
a half fill ~17 points = A$85 mini / A$425 AP vs A$16 / A$56 cost.
**From Sydney:** everything by hand in the Sydney day: check the US close over breakfast, order at 10:10, flat by 16:25.
Pine: Market hours Auto (ASX SPI), US reference symbol input (default CME_MINI:ES1!), works on ASX24:AP1!/AM1!.
**How it could fail:** the round-7 overnight weak-close bounce died on the S&P - the Asian hours do not reliably start the
US bounce, so the ASX may keep falling with ES Globex; the ASX gap may be a fair price for the US news and trend;
the mirror (gap continues) may win, as gaps did on NQ.

## D4. ASX Closing-Auction Flush, one night, US-hedged  - DAY TRADE (1 night) - score 3

**Why it should work:** the ASX's 16:10 closing auction concentrates index-fund, super-fund and margin selling; a close
near the day's low is the ASX's own forced-seller close (the IBS mechanism). The problem with holding the ASX overnight
is that its night IS the US session, so the next ASX open is mostly the US move. Hedge it: sell a beta-matched MES at
the same time, so what is left is the ASX's own snap-back at its next open.
**Not a past test:** the lab's overnight weak-close bounce was US-only and unhedged (died on the S&P at the gate); the
NQ-vs-ES pair traded a relative GAP inside a session. This is a relative close-to-open trade across two different
countries' closes, timed to the ASX's own closing auction.
**Rules (ASX day d):**
- Signal at 16:25 Sydney: ASX IBS_d < q (day-session H/L/C up to 16:25) and the ASX down on the day.
- Entry at 16:25 bar close: buy SPI; HEDGE mode: sell h MES at the same minute, h = beta x (SPI notional / MES notional)
  with beta = OLS slope of the SPI 16:25 -> next 10:15 return on the ES return over the same window, prior 250
  sessions, clipped to [0.3, 1.2] (rounded to whole MES in the dollar report: 1 AP ~ 3-5 MES; 1 mini SPI ~ 1 MES).
- Exit (both legs together): X1 next ASX day 10:15; X2 next ASX day 12:00; X3 next ASX day 16:25.
- Gate {none, stretch on (XVI or VIX)}.
**Grid:** q {0.15, 0.25} x exit {X1, X2, X3} x hedge {off, on} x gate {off, on} = 24.
**Report extra:** hedged vs unhedged by period; how much of the unhedged P&L is just US beta (regress on the ES window
return); fill on the 10:10 staggered open (X1 at 10:15 avoids the auction minutes).
**Trades / hold / move:** IBS < 0.25 + down ~40-50 a year; hold 18 hours (X1) to 24 hours. Expected ASX-only reversal
~0.15-0.3% (~12-25 SPI points) vs a hedged cost of ~3 points + 0.75 MES points per MES (~0.06-0.08% for both legs).
**From Sydney:** fully by hand: enter both legs at 16:25 Sydney (MES trades on Globex then), exit at 10:15 next morning.
**How it could fail:** cost of two legs eats a small residual; the beta is unstable in crises (hedge too big or small);
the ASX weak close may be ASX-specific news (banks, miners after China data) that keeps going.

## D5. Gold Asian Relay: buy a weak COMEX session at the Asian reopen, out at the London open  - DAY TRADE - score 3

**Why it should work:** gold's price-setting flows change by time zone. New York hours carry futures, ETF and macro
(dollar, real-yield) selling; Asian hours carry physical and official buyers (Shanghai, India, central banks) who treat
a lower price as value. Many studies report gold's long-run gains came mostly in Asian/overnight hours and its losses in
London/New York hours. So: after a COMEX session that fell unusually hard, buy at the reopen and sell into London,
where Western selling resumes.
**Not a past test:** no gold test in the lab except monthly Faber GLD; the lab's overnight tests were stock indices.
**Rules (gold, New York times):**
- Signal at 13:29 NY (COMEX settle): z = (C 13:29 - O 08:20) / O 08:20 / sigma20 of that same window <= -Z;
  optional IBS of the 08:20-13:29 range < 0.25.
- Entry E1 market at 18:05 NY (after the 17:00-18:00 break); E2 buy LIMIT at C 13:29 - 0.25 x ATR14 (gold 24h ATR),
  live 18:00-02:55 NY.
- Exit X1 market at 03:00 NY (London open); X2 market at 08:00 NY (before the COMEX open and the 08:30 US data);
  X3 target at the COMEX session midpoint (H+L)/2, else 03:00.
- Stop {none, entry - 1.0 x ATR14}. No trade if the next day is a US/UK holiday with no London session.
**Grid:** Z {1.0, 1.5} x IBS {off, on} x entry {E1, E2} x exit {X1, X2, X3} x stop {none, 1 ATR} = 48. Mirror (short
after a strong COMEX session, Z 1.0, 12 versions) reported and counted, not picked.
**Report extra:** average gold return 18:05 -> 03:00 NY on ALL days (the time-of-day drift alone) vs signal days - the
signal must beat the plain drift, or it is just "long gold in Asia" (a generic time rule); per year (the pattern may
be pre-2013 only).
**Trades / hold / move:** Z 1.0 ~35-40 a year; Z 1.5 + IBS ~12-18. Hold ~9 hours (X1). Expected 0.1-0.2% = $2-6 gold
points at 2,000-3,000 = $20-60 per MGC vs $3.24. Cost-sensitive at the low end; report MGC and GC.
**From Sydney:** fully by hand: see the signal any time before 10:00 Sydney (summer), buy at 10:05 (summer) / 08:05
(winter), sell at 19:00 / 17:00. The Pine script needs New York clock inputs (not the COMEX "Market hours").
**How it could fail:** the published Asia-up pattern was strongest 2001-2013 and may be gone (published effects fade);
gold sell-offs driven by the dollar keep going in Asia; thin hours give wider real spreads than the CFD shows.

## D6. Gold London-Morning Drive (noise area anchored at the London open, flat before the COMEX open)  - DAY TRADE - score 3

**Why it should work:** London is gold's main price-discovery session (LBMA OTC market, the 10:30 AM auction). When
gold moves well beyond its normal range for the time of day after the London open, it tends to be real order flow
(macro funds, hedgers, stop cascades) that keeps going - the same "follow, don't fade" logic that is the lab's only
live intraday edge on the Nasdaq (noise area, slot shuffle p 0.001-0.004).
**Not a past test:** the noise area was run only on NQ/ES from the 09:30 NY open; gold never; a London anchor never.
**Rules (gold minutes, London times):**
- Anchor O = price at 08:00 London. For each minute tau after 08:00: move(tau) = mean over the prior N days of
  |P(tau)/O - 1|. Bands = O x (1 +/- m x move(tau)).
- Checks at :00 and :30 from 08:30 to 12:30 London: price above the upper band -> long; below the lower band -> short
  (one position at a time; flip at a check if the other band is broken).
- Exit: E1 at a check where price is back inside the band on the position's side (the original noise-area exit), or
  E2 hold to the session end; session end T {13:00 London (before the COMEX open and 08:30 NY data), 11:00 NY}.
**Grid:** m {1.0, 1.5} x N {14, 20} x exit {E1, E2} x T {13:00 London, 11:00 NY} x side {both, long only} = 32.
**Report extra:** average trade in gold points vs the 0.324-point cost by period (2013-2019 gold ~$1,250 is the hard
test); buys vs sells; days with the 10:30 AM auction inside the trade vs not.
**Trades / hold / move:** ~0.6-0.8 trades a day (~150-200 a year); hold 1-4 hours. Expected 0.1-0.2% = $1.5-3 at
$1,300 -> $15-30 per MGC vs $3.24 (10-20% of the gross - must be checked in the older years).
**From Sydney:** by hand while awake: 19:00-00:00 Sydney (summer) / 17:00-22:00 (winter) with TradingView alerts at the
:00/:30 checks; flat before bed. Pine: a "London anchor" input (08:00 Europe/London) and a session-end input.
**How it could fail:** gold's London morning may mean-revert around the AM auction (dealers pin it); the move per trade
in the cheap-gold years may not clear costs; a noise area that only works on the Nasdaq (it failed on the S&P too).

## D7. ASX Day-Session Noise Area (SPI, anchored at the 10:10 cash open, flat before the closing auction)  - DAY TRADE - score 2

**Why it should work:** the same intraday-momentum logic as the Nasdaq noise area, in the market the user can watch all
day. ASX index futures get extra trend flow on days the overnight US move or China data (11:30 / 12:00 Sydney) forces
local re-pricing, and big superannuation and index desks work orders through the day.
**Not a past test:** never run on the ASX; the 10:10 anchor (after the staggered alphabetical open) is ASX-specific.
**Rules:** anchor O = SPI price at 10:10 Sydney; bands as D6 with N-day averages of |P(tau)/O - 1|; checks at :00 and
:30 from 10:30 to 15:30; long above / short below; exit at a check back inside, else flat at T.
**Grid:** m {1.0, 1.5} x N {14, 20} x T {16:05 (before the 16:10 auction), 16:25} x side {both, with the overnight gap
only (report: a filter, its removed trades shown)} = 16.
**Report extra:** average trade in SPI points vs 2.24 (AP) / 3.2 (mini); minutes 11:30-12:30 (China data) vs the rest.
**Trades / hold / move:** ~150 a year; hold 1-4 hours. Expected 0.1-0.15% = 7-12 points vs 2.24 / 3.2 cost - thin.
**From Sydney:** by hand, 10:30-16:05, with alerts at the checks.
**How it could fail:** the ASX has smaller intraday trends than the Nasdaq and a coarse 1-point tick; the round-7
two-index and S&P runs showed the noise area does not travel well; costs on the mini contract are heavy.

## D8. Central-Bank Overshoot Fade: FOMC on gold (new leg) + RBA on the ASX, pooled with the fixed round-7 FOMC rule  - DAY TRADE - score 2

**Why it should work:** the round-7 FOMC press-conference reversal showed a real day effect over 13 years (placebo p
0.015) but was too rare to pass. The reason (first-reaction order imbalance while liquidity providers step back,
Boguth-Gregoire-Martineau) applies to any market that re-prices on the same statement (gold re-prices on rates and the
dollar) and to the Reserve Bank of Australia's 14:30 Sydney decision. Pooling events is the only way to get enough trades.
**Not a past test:** the FOMC rule ran on NQ/ES only; gold and the RBA were never tested. The NQ/ES leg is NOT re-picked:
it stays at the round-7 pick (fade 14:10 -> 14:30, out next day 10:00), so only the new legs are new trials.
**Rules:**
- Gold FOMC leg (press-conference days): m = price(14:00 + E) / price(14:10) - 1, E {30, 60} min; if |m| >= c x sigma20 of that
  window on prior FOMC-free days, c {0, 0.5}, enter AGAINST m at price(14:00 + E); exit {17:00 NY, next 03:00 NY London open}.
  Disaster stop as round 7 (the move's extreme +/- 0.5 x its range). 8 versions.
- RBA leg (scheduled decision days, 11 a year to 2023, 8 from 2024): m = SPI price(14:30 + E) / price(14:29) - 1, E {15,
  30} min; fade it if |m| >= {0, 0.5} x sigma; exit {16:25 same day, next day 10:15}; same disaster stop. Variant from
  Feb 2024: measure across the 15:30 press conference (15:30 -> 16:00), report only. 8 versions (+ 2 reported).
- Book: round-7 NQ/ES leg fixed + gold leg + RBA leg, equal 1-contract legs.
**Grid:** 16 new versions (+2 reported). Pick the gold and RBA legs on p1; judge the pooled book.
**Report extra:** placebo dates (the same clock rules on random non-event days, same count a year, family-wise); gold
leg alone; RBA leg alone; per-year event count.
**Trades / hold / move:** ~8 FOMC (x3 markets) + 8-11 RBA = ~16-19 events a year; holds 2-19 hours. Expected average
like round 7 ($70-90 a trade on MNQ; gold ~0.3% = $60-90 per MGC; RBA ~10-20 SPI points).
**From Sydney:** RBA by hand (14:30-16:25 Sydney). FOMC legs fall at 06:00-06:30 Sydney (summer, just awake: by hand
on a 06:30 alarm) / 04:00 (winter: automation).
**How it could fail:** still rare (p3 ~20-25 events); gold's FOMC move may follow the dollar rather than reverse; the
RBA moves the ASX far less than the Fed moves the Nasdaq (the ASX reacts more to the Fed overnight).

---------------------------------------------------------------------------------------------------------------------

## S1. Gold Dip Book: buy gold weak closes in a gold uptrend, 2nd contract on equity margin-call days  - SWING, <= 10 days - score 3

**Why it should work:** two sellers who do not care about gold's value: (1) short-term traders and trend funds trimming
in an uptrend (gold's dips in an uptrend tend to be bought by physical and official buyers); (2) on big stock
sell-off days, leveraged funds sell gold because it is liquid, to meet equity margin calls (Oct 2008, Mar 2020) -
forced selling that reverses once the margin calls are met. The first is the base trade; the second ranks the trades,
so it is a SIZE (2nd contract), not a filter (the lab's pension-flow lesson).
**Not a past test:** gold never tested daily; the cross-market "stocks crash, gold sold too" signal never used.
**Rules (gold 24h day: decided at the 17:00 NY daily close = 09:00 Sydney summer / 07:00 winter):**
- Trend T: T1 close > SMA100; T2 63-day return > 0; T0 none.
- Dip D: D1 IBS < 0.2; D2 RSI(2) < 10.
- Entry at the 16:59 NY bar close. Size 1 MGC; SIZE2 mode: 2 MGC when ES's same-day RTH return <= -1.5 x ES sigma20
  AND gold also fell that day (a "margin-call day").
- Exit X1 first close above the prior day's high; X2 first close above SMA5; max 10 closes. Stop {none, 2.5 x ATR14}.
**Grid:** T {T0, T1, T2} x D {D1, D2} x exit {X1, X2} x stop {none, 2.5 ATR} x size {1, SIZE2} = 48.
**Report extra:** margin-call-day trades alone (count and average) vs other dips; trades removed by the trend filter (and
their result - must be losers after the pick too); GVZ stretch as a further 2nd-contract signal (report only).
**Trades / hold / move:** ~20-30 a year (margin-call days ~3-6 a year); hold 2-5 days. Expected 0.4-0.8% a trade ($8-30
gold points -> $80-300 per MGC) vs $3.24.
**From Sydney:** fully by hand: decide and enter at 09:00 Sydney (summer) / 07:00 (winter); exit the same way.
**How it could fail:** gold's short-term reversal is weaker than stocks' (gold trends, so dips can extend); the trend
filter picked on 2013-2021 (a long gold bear 2013-2015) may behave differently in the 2022-2025 bull; margin-call days
are few.

## S2. Four-Market Weekly Flush, sized by breadth (+ the US flush bought on the ASX on Monday)  - SWING, <= 2 weeks - score 3

**Why it should work:** the weekly IBS dip (a week that closed near its low) adds trades the daily dip does not take, at
~$162 a trade on 1 MNQ - but it fell one trade short of the 30-a-period count. More markets give more trades; when
several markets flush in the same week, it is a broad de-risking week (funds selling everything), which is the
strongest forced-selling case - a reason to size up, not to filter.
**Not a past test:** round 7 ran Weekly Flush on NQ/ES only. Gold, the ASX, the breadth size and the US->ASX relay are new.
**Rules:** each market's week ends at its own Friday close (US 16:00 NY; gold 17:00 NY; ASX 16:29 Sydney). Weekly IBS < 0.25
-> buy at that close (round-7 pick: exit at the first daily close above SMA5, or the 10th close; no stop).
- Breadth size: B = number of the 4 markets flushing this week (ASX's Friday counts with the same calendar week).
  {off, 2 contracts per signal when B >= 2, 2 when B >= 3}.
- Relay variant R: when the US (ES) flushes, also buy SPI at Monday 10:10 Sydney (the user's own morning), same exit rule.
**Grid:** breadth {off, B>=2, B>=3} x gold {in, out} x relay {off, on} = 12 (per-market rule fixed at the round-7 pick).
**Report extra:** per-market Weekly Flush unchanged (the brief's "run passing US ideas on gold/ASX" for this near-miss);
trades per period (the 30-trade check); overlap with daily IBS per market.
**Trades / hold / move:** ~10 a year per market -> ~35-45 a year in the book; hold 3-10 days. Large average trade vs cost.
**From Sydney:** ASX legs by hand on Friday 16:25 and Monday 10:10; US/gold legs Saturday 07:00-09:00 Sydney is too late
(markets shut) - they need a broker close order on Friday (placed Friday evening Sydney) or a TradingView alert.
**How it could fail:** the four markets flush in the same weeks (2020, 2022) so the book is one bet four times; gold's
weekly IBS may not revert; breadth weeks are the crash weeks where the 2nd contract hurts most.

## S3. ASX Dip + Super-Inflow 2nd Contract  - SWING, <= 10 days - score 3

**Why it should work:** the ASX's version of the lab's pension-flow lesson. Australian employers must pay the
superannuation guarantee for each quarter by the 28th of the next month (28 Jan, 28 Apr, 28 Jul, 28 Oct), and much is
paid with monthly payroll; funds invest the cash over the following days - a predictable, price-insensitive buyer of
Australian shares. A weak ASX close inside an inflow window should bounce better, so those dips get a 2nd contract
(the other dips stay at 1: the lab found filtering them out cost dollars and Sharpe).
**Not a past test:** no ASX test in the lab; no Australian flow calendar has been used. The base (ASX daily IBS) is the
port of the user's #1 strategy that the brief asks for; the new part is the flow size.
**Rules (ASX day session, decided at 16:25 Sydney):**
- Base: IBS < 0.2 -> buy SPI at the 16:25 bar close; exit at the first close above the prior day's high or above SMA5
  (grid), max 10 closes; no stop (the IBS pick) or 2.5 x ATR14.
- Inflow window W: W1 the 10 ASX trading days starting on the quarterly SG due date (28th, or the next trading day);
  W2 the last 2 + first 3 trading days of every month; W3 either.
- SIZE2: 2 contracts when the signal day is inside W; else 1.
**Grid:** W {W1, W2, W3} x exit {pdh, SMA5} x stop {none, 2.5 ATR} x size {1 always, SIZE2} = 24 (size-1 rows are the
plain ASX IBS port).
**Report extra:** average a trade inside vs outside W, per period (does W rank the dips after the pick too?); the June
tax-loss month and July (Australian tax-year turn) reported as a seasonal note, not traded; ^AXJO 1993-2012 gate.
**Trades / hold / move:** ~35-45 a year; inside W ~30-40% of them; hold 2-4 days. Expected 0.4-0.7% (~30-55 SPI points
= A$150-275 mini / A$750-1,400 AP) vs A$16 / A$56.
**From Sydney:** fully by hand at 16:25 Sydney; the exit check is also at 16:25. Pine: Market hours Auto (ASX), the flow
calendar computed from the date (28th rule + month turn), no external data.
**How it could fail:** the overnight US session dominates every ASX night, so a 2-4 day hold is mostly US risk; the SG
flows are spread over weeks and may be too diffuse to see; much of the money goes to overseas shares, not the ASX.

---------------------------------------------------------------------------------------------------------------------

## Ideas looked at and NOT designed (so nobody spends trials on them)

- **Hourly-bar intraday dips (buy an hour that closed near its low, inside the session):** the dip edge belongs to the
  CLOSE (forced sellers, closing auction); inside the session the Nasdaq trends and every intraday fade lost (noise
  fade, implied-move band fade, gap fade, first-hour narrow fade). The only hourly version with a reason - the LAST hour
  - is the round-7 last-hour fade (tested). More dip trades come from more markets (D1), the missed-bounce leg (D2) and
  the weekly horizon (S2) instead.
- **Gold PM-fix drift (gold falling into the 15:00 London fix):** documented for 2001-2013 and tied to the old bank-run
  fix; the 2015 move to an electronic auction and the publicity likely removed it, and it is pre-p1.
- **ASX opening drive (follow the first 5 minutes):** the US version's edge sat in the first minute after entry; the ASX's
  staggered 10:00-10:10 open makes the index stale for ten minutes, so any "first 5 minutes" signal there is mechanical.
- **Plain "long gold in Asian hours" every day:** a generic time-of-day rule (the user dislikes those); D5 uses it only as
  the baseline its signal must beat.
- **ASX quarterly index rebalance / SPI expiry days:** 4 a year - too rare even pooled.
- **China-open (12:30 Sydney) momentum on the ASX:** no China data in the lab; D7 reports the China-data minutes instead.

## Ranking and suggested order for testers

| # | Design | Market | Type | Hold | Trades a year (expected) | Placed from Sydney | Grid | Score |
|---|---|---|---|---|---|---|---|---|
| D1 | Four-Market Dip-Limit Book, sized by stretch | NQ+ES+gold+ASX | day | 1-4 h | 70-100 (book) | ASX by hand; US/gold resting + timed exit | 24 book (48 runs) | 4 |
| D2 | Dip-Day OCO Long (limit or stop) | NQ, ES | day | 1-5 h | 8 (G1) / 45 (G0) | resting OCO before bed | 48 | 3 |
| D3 | Sydney Relay (ASX gap-down after weak US close) | ASX | day | 2-6 h | 15-50 | fully by hand 10:10-16:25 | 72 + 12 | 3 |
| D4 | ASX Closing-Auction Flush, US-hedged | ASX (+MES hedge) | 1 night | 18-24 h | 40-50 | fully by hand 16:25 / 10:15 | 24 | 3 |
| D5 | Gold Asian Relay | gold | day (night) | ~9 h | 12-40 | fully by hand 10:05 / 19:00 | 48 + 12 | 3 |
| D6 | Gold London-Morning Drive | gold | day | 1-4 h | 150-200 | by hand 19:00-00:00 with alerts | 32 | 3 |
| D7 | ASX Day-Session Noise Area | ASX | day | 1-4 h | ~150 | by hand with alerts | 16 | 2 |
| D8 | Central-Bank Overshoot Fade (gold FOMC + RBA) | gold, ASX (+ fixed NQ/ES) | day / 1 night | 2-19 h | 16-19 events | RBA by hand; FOMC 06:00 alarm / automation | 16 (+2) | 2 |
| S1 | Gold Dip Book + margin-call 2nd contract | gold | swing | 2-5 days | 20-30 | fully by hand 09:00 | 48 | 3 |
| S2 | Four-Market Weekly Flush, breadth-sized (+ US->ASX relay) | all four | swing | 3-10 days | 35-45 | ASX by hand; US/gold close order | 12 | 3 |
| S3 | ASX Dip + Super-Inflow 2nd contract | ASX | swing | 2-4 days | 35-45 | fully by hand 16:25 | 24 | 3 |

About 390 declared versions in all (+ ~26 mirror/report-only rows, all counted in the luck tests and TRIALS.csv).

Suggested tester grouping (one engine and one luck family each):
- **Dip-limit family (D1, D2):** reuse the round-7 r7t1 engine; add gold/ASX sessions. Start here - D1 answers the
  coordinator's question "can the dip edge be made more frequent?" directly. Baselines: round-7 dip limit, plain IBS.
- **Sydney family (D3, D4, S3):** one ASX engine on Sydney-time sessions + US reference data; day-shift placebo; ^AXJO gate
  for S3. Baselines: ASX plain IBS, any-gap-down (U0), unhedged D4.
- **Gold family (D5, D6, S1):** gold engine with New York / London clocks; slot shuffle for D6, day-shift for D5/S1;
  baselines: the plain Asian-hours drift (D5), random-direction entries (D6), plain gold IBS (S1).
- **Pooled extras (D8, S2, D7):** D8 needs the RBA calendar (rba.gov.au, prior-known scheduled dates only) and the
  existing FOMC calendar; S2 reuses the round-7 Weekly Flush engine; D7 reuses the noise-area engine with an ASX anchor.
