# Round 8 Scout P - papers and quant research (written 2026-12-23, web research only, no lab data read)

Brief: round8/BRIEF.md (+ round7, round6 briefs), MARKETS_GOLD_ASX.md, ontology/MEMORY.md. Day trades first, up to 3
holds of a few days; gold and the ASX 200 get real weight; large average trade vs cost; structural reasons.
Checked against MEMORY.md, round6/round7 scout_papers.md and the round-8 designer's file (round8/scout_designs.md,
written the same day). Where an idea overlaps a designer idea, it says so and suggests ONE declared family, so the
trials are counted once.

Scores (1-5): 5 = peer-reviewed, replicated, survives costs out of sample; 3 = a real source and a sound reason, but the
evidence is old, in-sample, small or not on this exact rule; 1 = thin, or the cost arithmetic says it probably dies.
Numbers quoted are the sources' own claims (several papers were readable as abstracts only - marked "abstract") and
must NOT be shown to the user as lab results. 2026 figures quoted below come from outside the lab window; they are
independent context only and must not be used to pick anything.

## Shared rules, costs and the Sydney clock
Use "Rules every design shares" in round8/scout_designs.md (data to 31 Dec 2025, periods, sessions, cost table, extra
cost runs, reports, luck tests, Pine rules, Sydney clock table). Not repeated here. Cost yardsticks in basis points:
- Gold MGC 0.324 pt a round trip = 2.6 bp at $1,250 (2014-2018), 1.8 bp at $1,800, 1.25 bp at $2,600, 0.9 bp at $3,500
  (2025). The hard years are 2013-2019. A gold idea needs about 8-10 bp gross per trade to be comfortable in p1.
- SPI AP 2.24 pts = 4.5 bp at 5,000 (2013-2016), 3.3 bp at 6,800, 2.5 bp at 8,800 (2025); mini SPI 3.2 pts = 6.4 / 3.6 bp.
  An ASX idea needs about 12-15 bp gross per trade in p1.
- MES 0.75 pt = 4.5 bp at 1,650 (2013) and 1.2 bp at 6,000; MNQ 1.12 pt (round 7 yardstick).
- Session facts used below: COMEX gold day 08:20-13:30 NY, settlement window 13:29-13:30 NY; Globex gold 18:00-17:00 NY;
  London open 08:00 London; LBMA Gold Price auctions 10:30 and 15:00 London (electronic ICE auction since 20 Mar 2015;
  before that the bank "fixing"); Tokyo opens 09:00 Tokyo (11:00 Sydney summer / 10:00 winter); Shanghai Gold Exchange
  day session 09:00-15:30 Beijing. ASX cash market: pre-open to 10:00, open 10:00 (staggered alphabetical open
  10:00-~10:09 until 20 Jun 2025; one simultaneous randomised open from 23 Jun 2025, ASX SR15), pre-close 16:00,
  closing auction 16:10. SPI futures day session 09:50-16:30 Sydney plus a night session (about 17:10-07:00/08:00).
  RBA decision 14:30 Sydney (11 meetings a year to 2023, 8 from 2024 with a 15:30 press conference).

## The honest picture from the literature (read this first)
- **US index futures are nearly mined out.** Every big published intraday effect is already in the lab (see round 7's
  list). New searches (2025-2026 SSRN/arXiv) found nothing new with a large average trade for single-market MNQ/MES
  day trades. The one new US item here is a HOLD: the post-FOMC "monetary momentum" drift (H1), which is signed by the
  bond market's reaction and is not the dead pre-FOMC drift or the dead FOMC even-week cycle.
- **Gold has one strong, old, repeated fact: gold rises in Asian/overnight hours and falls in Western day hours.**
  Peer-reviewed for COMEX futures 1985-2012 (Blose & Gondhalekar 2014), extended to the London fix, GLD, miners and
  funds (Blose, Gondhalekar & Kort 2018: "economically important even with transaction costs"; "gold priced too high
  at the open"), a CBS thesis (2019: "hat-shaped", up in Eastern hours, down the rest of the day), a 54-year AM-fix
  vs PM-fix series (buy the AM fix / sell the PM fix: $100 -> $6.97, 1970-2024; buy PM / sell next AM: large gains),
  and - outside the lab window - 2026 session splits (Asia +3.4%, Europe -0.9%, US hours -28.1% across 2026, FOREX.com;
  Caixin: Asian hours +13% vs US hours -15% in H1 2026). Monday day sessions are the weakest (Blose & Gondhalekar
  2011/2013). Caveats: Quantpedia found the GLD overnight drift partly an artefact of opening prints (lab minutes avoid
  this); the London-fix part weakened after the 2015 auction (Aspris). G1, G2 and the designer's D5 are this family.
- **Gold intraday momentum exists but is small.** Baltussen, Da, Lammers & Martens (JFE 2021): COMEX gold 1984-2020,
  rest-of-day return predicts the last half hour, beta 1.09 (t 2.95), out-of-sample R2 0.08%. Commodity timing strategy
  Sharpe 1.42 before costs, but only ~4.3% a year from ~250 trades = ~1.7 bp a trade gross - below gold's 2.6 bp cost
  in 2014-2018 (G7 shows the arithmetic). Batten et al. (JIFMIM 2018, 5-min spot gold from 2008): standard moving-average
  rules "no predictive power", some in gold with other settings. So gold momentum ideas need a big-move gate (D6 does).
- **The ASX has little intraday momentum.** Ho, Lv & Schultz (PBFJ 2021): first-half-hour -> last-half-hour "no
  statistically significant results" in Australia. Baltussen et al. Table B1: SPI 200 (2001-2020) is the weakest of 17
  index futures (beta 1.05, t 1.73, R2OOS -0.13%). What the ASX does have is a **hand-over from the US**: Asian index
  futures reverse intraday after extreme US moves, profitable after costs (Fung, Lam & Lam, JEF 2010, abstract);
  large Australian stocks rebound intraday after very bad overnight news, "with a short delay during the first part
  of the trading day", positive nights mixed (Todorova, Economic Modelling 2017, abstract). Warning: in Korea the same
  overreaction disappeared once KOSPI night futures started (Han, Hwang & Ryu 2016) - the SPI has a night session, so
  the edge may already be priced. G3 and the designer's D3 are this family.
- **Central banks other than the Fed show no pre-announcement drift** (Lucca & Moench slides: BuBa/ECB, BoE, BoJ none),
  so a pre-RBA drift is not recommended. The RBA reaction itself is small (RBA RDP 2021-04: a 100 bp surprise moves the
  ASX 200 about 3%; surprises are rare). The designer's D8 covers the RBA fade.
- **No rigorous study was found** for: ASX opening-gap fills, SPI expiry/rebalance days post-2002, gold COMEX options
  expiry / first-notice weakness, gold around NFP/CPI beyond small journalistic samples, gold vs real-yield lead-lag.

---------------------------------------------------------------------------------------------------------------------

## Summary table

| # | Idea | Market | Bars / hold | Trades/yr (est.) | Avg move (est.) vs cost | Sydney fit | Closest past / round-8 test | Score |
|---|------|--------|-------------|------------------|--------------------------|------------|-----------------------------|-------|
| G1 | "New York sells what Asia bought": short gold's Western session after an Asia run-up | gold | 1m / 5-10 h | 35-100 | 10-25 bp vs 2.6 | London-open entry by hand 19:00/17:00; COMEX entry + settle exit automated | none; mirror of D5 | **3** |
| G2 | Gold night hold: COMEX settle / Globex reopen -> London open or AM auction | gold | 1m / 9-17 h | ~250 | 4-8 bp vs 2.6 | **[manual OK]** buy 10:00, sell 19:00 Sydney (summer) | D5 baseline | **3** (generic-rule caveat) |
| G3 | ASX bad-US-night rebound, flat by midday or the close | ASX | 1m / 2-6 h | 15-35 | 15-35 bp vs 4.5 | **[manual OK]** 10:10-16:05 Sydney | D3 Sydney Relay (same family) | **3** |
| G4 | Gold US-data morning (NFP/CPI 08:30) follow-through to the COMEX settle | gold | 1m / 3-5 h | ~24 | 20-40 bp vs 2.6 | winter by hand 22:30-03:30; summer automated | NQ CPI/NFP morning (dead) | 2 |
| G5 | ASX "early bird": buy the first half hour, sell the last half hour | ASX | 1m / ~5.5 h | ~250 | 1-5 bp vs 4.5 | **[manual OK]** | none (baseline for D3/D7) | 2 |
| G6 | Gold London fixing-window short (30 min before each LBMA auction) | gold | 1m / 30 min | ~500 | ~4 bp (pre-2015) vs 2.6 | AM window by hand 21:00-21:30 (summer); PM asleep | designer dropped it | 1 |
| G7 | Gold settlement-window momentum (rest-of-day -> 13:00-13:30 NY) | gold | 1m / 30 min | 60-250 | ~2 bp vs 2.6 | automated (05:00 Sydney) | NQ last-30-min momentum (dead) | 1 |
| H1 | Post-FOMC monetary momentum: hold 5-15 days in the direction the 2-year yield moved | MES, MNQ, gold, SPI | daily / 5-15 days | ~8 | 50-150 bp vs 1-5 | **[manual OK]** at the NY close 07:00-08:00 | pre-FOMC drift (dead), FOMC even weeks (dead), FOMC reversal (1 night) | **3** |
| H2 | Gold safe-haven follow-through after a US equity shock day | gold | daily / 1-10 days | 6-12 | 50-150 bp vs 2.6 | **[manual OK]** | designer S1 (opposite leg) | 2 |
| H3 | Gold cultural-holiday drift (Christmas, Lunar New Year, Eid al-Fitr, Diwali) | gold | daily / 3-4 days | 4 | 30-60 bp vs 2.6 | **[manual OK]** | none | 2 |

Suggested order: **H1, G3 (with D3), G1, G2 (with D5)**, then G4, H2, H3; G5, G6, G7 only as cheap 4-6 version checks
(G5 is useful mainly as the ASX day-session baseline that D3/D7 must beat).

---------------------------------------------------------------------------------------------------------------------

# Part A - day trades (flat by the close, or at most one night)

## G1. "New York sells what Asia bought": short gold's Western session after an Asian run-up - score 3

**Sources:** Blose & Gondhalekar, "Overnight gold returns", Applied Economics Letters 21(18), 2014 (COMEX front month
1985-2012: overnight returns significantly positive, day returns significantly negative; abstract). Blose, Gondhalekar
& Kort, "Overnight versus day returns in gold and gold related assets", J. Economics & Finance 42(3), 2018 (same in the
London fix, GLD and other funds, miners; up and down markets; "economically important even with transaction costs";
"gold priced too high at the open"; abstract). Donati & Jung, "Gold Price Dynamics Around the Clock", CBS MSc thesis
2019 (hat shape; average drops in the half hour before the AM and PM fixes). Sprott Money "London bias 1970-2024"
(AM-fix to PM-fix daily: $100 -> $6.97). Blose & Gondhalekar 2011/2013 (Monday day returns lowest of the week).
Independent, out-of-window: FOREX.com/StoneX "Asia buys the dip, US hammers the rip" (Nov 2026: gold 2026 by session
Asia +3.4%, Europe -0.9%, US 08:00-17:00 NY -28.1%; hourly gold-dollar correlation -0.57 in US hours vs -0.32 elsewhere).
**Sample / result:** 1970-2024 (fix series), 1985-2012 (futures), 2005-2016 (funds); 2026 confirms the sign.
**Why it should work:** two different crowds. Asian hours carry physical, jewellery, ETF and official buying (Shanghai,
India, central banks) that pays up; Western hours carry futures, ETF and macro (dollar, real-yield) traders who sell
strength and price gold off US data. Blose et al. read it as the opening price being set too high. The bigger the
Asian bid, the more there is for New York to undo - the gate makes the average trade bigger than the plain daily drift.
**Not a past test:** the lab never traded gold intraday. It is the mirror of the designer's D5 (buy a WEAK COMEX
session at the Asian reopen); both should report the same decomposition so the results join up.
**Rules (gold minutes, XAUUSD 24h; New York times unless stated):**
- Run-up R = (P(entry - 1 min) - P(13:29 NY previous COMEX day)) / ATR14 (24h gold days, completed days only).
- Gate R >= r, r in {0 (every day = the plain drift), 0.5, 1.0}.
- Entry E1: sell at the 08:20 bar close (first COMEX minute closed). E2: sell at the 03:00 NY bar close (London open,
  08:00 London), R measured at 02:59.
- Exit X1 market at 13:29 bar close (COMEX settle); X2 at 16:59 (Globex close, flat before the break); X3 buy-back limit
  at the previous 13:29 price (the run-up fully undone, traded-through fills), else X1.
- Stop {none, entry + 1.0 x ATR14} (wide - the lab's "no tight stops on reversion" lesson).
- Mirror (long the Western session after an Asian DROP, R <= -r) reported and counted, not picked.
**Grid:** r 3 x entry 2 x exit 3 x stop 2 = 36 (+6 mirror rows).
**Report extra:** the r = 0 rows by YEAR (does the plain day drift exist 2013-2025 at all, or only before 2013?);
Mondays vs other days; US-data days (08:30 NFP/CPI inside the trade) vs not; gold-trend years 2019-2025 (shorting
fights a bull market - also show "flat in Western hours" as the long-only alternative, which is G2).
**Average move vs cost:** the 54-year AM->PM average is about -2 bp a day (below cost); the gate should lift it to
roughly 10-25 bp on r = 1.0 days ($1.25-3 at $1,250 = $12-30 per MGC vs $3.24). Thin in 2014-2018; fine from 2020.
**Trades / hold:** r 0.5 ~80-100 a year, r 1.0 ~35-50; hold 5 h (E1-X1) or 10.5 h (E2-X1).
**From Sydney:** E2 is by hand at 19:00 (summer) / 17:00 (winter); put a resting buy-back limit (X3) and the wide stop
as a bracket, and an automated time exit at 13:29 NY (05:29 / 03:29 Sydney). E1 (00:20 summer / 22:20 winter) is by
hand in winter only. Pine: New York / London clock inputs, gold Market hours Auto.
**How it could fail:** a published effect that faded (the 2015 auction change; heavy Western ETF buying 2024-2025 may
have flipped it), gold's 2019-2025 bull run, the hat shape being driven by a few crisis years.
**Score 3:** several independent sources over decades, a clear crowd-based reason, a large gated move; the gated
rule itself is untested and costs are thin in the cheap-gold years.

## G2. Gold night hold: buy at the COMEX settle or the Globex reopen, sell at the London open or the AM auction - score 3

**Sources:** as G1 (Blose 2014/2018; CBS 2019; Sprott: buying the PM fix and selling the next AM fix turned $1,000
(1999) into ~$112,000 (Nov 2024) before costs while gold rose ~10x - the night captured far more than buy-and-hold).
Quantpedia's GLD test: close-to-open made almost all of GLD's gain (~11.4% a year vs 11.8% buy-and-hold), open-to-close
flat - with the warning that open prints flatter it.
**Why it should work:** the same crowd split as G1, taken on the long side, which also follows gold's long-run uptrend.
**Overlap:** this is the designer's D5 BASELINE (D5 asks for "average gold return 18:05 -> 03:00 NY on ALL days").
Declare G2 inside D5's family: run it once, report it, and pick it only if it clearly beats both D5 and buy-and-hold
gold. The designer calls the plain version a generic time rule (the user dislikes those) - that is fair; G2 is listed
because it is the cleanest test of the evidence and the easiest rule for the user to place by hand.
**Rules:** entry E1 at the 13:29 NY bar close (settle) or E2 at the 18:05 NY bar close (after the daily break);
exit X1 at 02:59 NY (London open), X2 at 05:29 NY (LBMA AM auction, 10:30 London), X3 at 08:19 NY (before the
COMEX open). No stop, or 1.5 x ATR14. Skip nights before a US/UK holiday with no London session.
**Grid:** entry 2 x exit 3 x stop 2 = 12.
**Report extra:** per year; vs buy-and-hold gold (Sharpe and $); the "day" leg (X -> next entry) as its mirror.
**Average move vs cost:** if the day leg is ~0 to -3 bp and gold made ~7% a year 2013-2025, the night leg is ~4-8 bp a
night vs 2.6 bp (2014-2018) - thin then, better at 2025 prices (0.9 bp). ~250 trades a year, so $ a year can be real.
**From Sydney (fully by hand):** buy 10:00-10:05 Sydney (summer) / 08:05 (winter) at the Globex reopen; sell 19:00 /
17:00 at the London open, or 21:30 / 19:30 at the AM auction.
**How it could fail:** costs in 2014-2018; the CFD's Asian-hours spread is wider than the futures' 1 tick; the effect
may be a pre-2013 artefact.
**Score 3** (evidence) with the generic-rule caveat; treat as a baseline first.

## G3. ASX bad-US-night rebound: buy the SPI after a big US-driven drop overnight, flat by midday or the close - score 3

**Sources:** Fung, Lam & Lam, "Do the prices of stock index futures in Asia overreact to U.S. market returns?", J.
Empirical Finance 17(3), 2010 (intraday reversals in Asian index futures after extreme US moves; profitable after costs;
not explained by risk, liquidity or spreads; stronger in the later sample; abstract). Todorova, "The intraday
directional predictability of large Australian stocks: a cross-quantilogram analysis", Economic Modelling 64, 2017
(very bad overnight news -> intraday rebound "with a short delay during the first part of the trading day"; very good
news mixed; abstract). Durham WP on East Asian markets 1996-2003 (the reversal scales with the US return). Against:
Han, Hwang & Ryu 2016 (the KOSPI 200 overreaction to the S&P disappeared once night futures began in 2009).
**Why it should work:** the ASX's overnight gap is set by US and SPI-night traders; local holders (super funds, retail,
local desks) did not take part in that selling and absorb it during the Sydney day.
**Overlap:** the designer's D3 (Sydney Relay) is the same family: D3 uses a US weak-close condition (ES/NQ IBS) and
the SPI gap measured at 10:10. Two papers point to differences worth adding INSIDE D3's declared family (not a separate
family): (a) the signal is the size of the overnight move itself (extreme US moves), not the US close location, and
(b) Todorova's rebound comes early, so a midday exit may keep most of it with less exposure to the China-data hour.
**Rules (ASX day d; SPI or AUSIDXAUD minutes; ES minutes for the US leg):**
- Night move N = (SPI P(10:09) - SPI day-session close 16:29 of the previous ASX day) / ATR14 (SPI day sessions).
  Alternative signal N_US = ES return from 16:29 Sydney (previous ASX day) to 09:59 Sydney / sigma20 of that window.
  Need N <= -Z, Z in {1.0, 1.5, 2.0}.
- Entry at the 10:10 bar close (after the open auction; from 23 Jun 2025 the open is simultaneous - report 2025 apart).
- Exit X1 at 12:00, X2 at 14:00, X3 at 16:05 (before the 16:10 closing auction).
- Stop {none, entry - 1.0 x ATR14}.
- Up-night mirror (short after N >= +Z) reported and counted, not picked (Todorova: positive nights are mixed).
**Grid:** signal {N, N_US} x Z 3 x exit 3 x stop 2 = 36 (+18 mirror). If folded into D3, count D3's 72 + these 36.
**Report extra:** how much of the trade is just ES moving during the Sydney day (regress on ES 10:10->exit); the plain
ASX day-session return on all days (G5) - the signal must beat it; 2013-2016 (cheap index, 4.5 bp cost) apart.
**Average move vs cost:** a Z = 1.5 night is about -1% (60-80 SPI points); a 20-40% rebound is 12-30 points vs 2.24
(AP) / 3.2 (mini) - comfortable on AP, fair on the mini.
**Trades / hold:** Z 1.0 ~25-35 a year, Z 2.0 ~5-10; hold 2-6 hours.
**From Sydney (fully by hand):** check the US close and the SPI over breakfast, buy at 10:10, exit at 12:00 / 14:00 /
16:05. Pine: Market hours Auto (ASX SPI), US reference symbol input (default CME_MINI:ES1!).
**How it could fail:** the SPI night session already absorbs the overreaction (the Korean lesson); the round-7
overnight weak-close bounce died on the S&P; ES keeps falling in Asian hours on crisis days.
**Score 3:** two peer-reviewed papers with the right sign plus a clear reason, but both are pre-2015 or stock-level,
and a direct counter-example exists.

## G4. Gold US-data morning: follow the 08:30 NFP/CPI reaction to the COMEX settle - score 2

**Sources:** Elder, Miao & Ramchander, J. Banking & Finance 2012 (metal futures react to US macro news within minutes;
gold most to payrolls; abstract recalled from the literature, not re-read). FXStreet's NFP series (2021-2025, ~30
releases each): gold up ~$4 on weak prints, down ~$2.5 on strong ones in the first 15 minutes; one study found the link
fading by 4 hours (profit-taking into the London fix), a 2024 one found it barely fading (r -0.52 at 15 min, -0.51 at
1 h, -0.48 at 4 h). Awartani, Hussain & Virk (IRFA 2024): gold keeps adjusting for longer than 5 minutes after FOMC
shocks, more for dovish ones.
**Why it should work (and why it may differ from the dead NQ version):** gold re-prices on the dollar and real yields,
which re-price on the data; the bond market keeps adjusting through the New York morning (FOREX.com 2026: US 2-year
yields moved +67.7 bp in NY mornings vs -9.9 bp in NY afternoons since September). The lab's NQ CPI/NFP morning follow
was "no better than random days" - gold must beat its own placebo days.
**Rules:** event days = NFP (first Friday) and CPI (lab calendar), 08:30 NY. m = P(08:30 + E) / P(08:29) - 1,
E in {5, 15} minutes. Gate |m| >= c x sigma(m) over the prior 12 events, c in {0, 1.0}. Enter in the direction of m at
the 08:30+E bar close. Exit X1 11:30 NY (London close), X2 13:29 NY (COMEX settle). Stop {none, back through the 08:29
price}. Fade mirror reported, not picked.
**Grid:** E 2 x c 2 x exit 2 x stop 2 = 16 (+8 fade).
**Report extra:** placebo = the same clock rule on 24 random non-event days a year (family-wise); NFP vs CPI apart.
**Average move vs cost:** gold's NFP reaction is often 0.5-1%; a 20-40 bp continuation = $2.5-5 at $1,250 vs $0.32.
**Trades / hold:** ~24 a year (p3 only ~33 events); hold 3-5 hours.
**From Sydney:** 08:35 NY = 22:35 Sydney in winter (by hand, exit by a bracket + automated time exit); 00:35 in summer
(automation).
**How it could fail:** too few events to pass; the 15-minute reaction is the whole move; the lab's NQ result repeats.
**Score 2.**

## G5. ASX "early bird": buy the SPI in the first half hour, sell in the last half hour - score 2

**Source:** Jayawardena, Omura & Li, "The early bird and the late bird: which catches more worms in Australia?",
Int. J. Managerial Finance 15(4), 2019 (S&P/ASX 200 in 30-minute blocks 10:00-16:00; buying in the first 30 minutes
and selling in the last 30 minutes beat the other 66 day-trading combinations, controlling for overnight volatility;
abstract; sample years and return sizes not visible). Mian & Adam 2001: ASX volatility is L-shaped through the day.
**Why it might work:** the local day session absorbs the US-driven open (G3's mechanism, unconditional), and the
closing auction draws index and super-fund buying.
**Why it is mostly a baseline:** a plain time rule; the US "intraday only" leg loses money, and the expected average is
small. Its main use is as the ASX day-session baseline that D3, D7 and G3 must beat.
**Rules:** buy at the 10:10 (E1) or 10:30 (E2) bar close; sell at 15:30 (X1), 16:05 (X2), 16:29 (X3). No stop.
**Grid:** 2 x 3 = 6.
**Average move vs cost:** probably 1-5 bp vs 4.5 bp (2013-2016) - likely negative after costs unless the paper's
effect is large. ~250 trades a year. **From Sydney:** fully by hand.
**Score 2** (a real paper, a weak expected edge).

## G6. Gold London fixing-window short (the 30 minutes before each LBMA auction) - score 1

**Sources:** Caminschi & Heaney, "Fixing a leaky fixing", J. Futures Markets 34(11), 2014 (GC and GLD react at the
START of the PM fixing, before the price is published - information leakage; 2004-2013: large fix-window moves were
downward at least two-thirds of the time in six years; nothing at the AM fix). CBS thesis 2019 (average drops in the
half hour before the AM and PM fixes in the "manipulation years"). Against: Aspris (after the 2015 move to the ICE
auction, "a reduction in the adjusted returns and volatility as well as a lower level of anticipation" in futures);
Fertig (LBMA Alchemist): liquidity, not manipulation.
**Rules:** short at 10:00 London, cover at 10:35; short at 14:30 London, cover at 15:05; windows {AM, PM, both};
exit {at the auction start, 5 minutes after}. 6 versions. No stop.
**Average move vs cost:** a few bp per window vs 2.6 bp - fails in 2014-2018 unless the effect survived 2015.
**From Sydney:** the AM window is 21:00-21:35 (summer) / 19:00-19:35 (winter) by hand; the PM window is 01:30 / 23:30.
**Score 1:** a cheap check of whether any fix effect is left; the designer dropped it for the same reasons.

## G7. Gold settlement-window momentum: rest-of-day return -> the last half hour into the 13:30 settle - score 1

**Source:** Baltussen, Da, Lammers & Martens, "Hedging demand and market intraday momentum", JFE 142(1), 2021. COMEX
gold 1984-2020 (9,044 days, session 08:20-13:30): r(rest of day: previous 13:30 -> 13:00) predicts r(13:00-13:30),
beta 1.09 (t 2.95), R2OOS 0.08%; metals pooled beta 1.19 (t 4.50). Commodity 1/N timing strategy: 4.34% a year, Sharpe
1.42, no costs. Reason: short-gamma hedgers (option dealers, leveraged products) trade with the day's move into the
settle.
**The cost arithmetic (why score 1):** 4.34% a year over ~250 trades is ~1.7 bp a trade gross for the commodity
basket; for gold alone beta x a 1% day = ~1.1 bp. MGC costs 2.6 bp in 2014-2018. Only big days could pay:
**Rules:** at 13:00 NY, s = P(13:00) / P(previous 13:29) - 1; trade only if |s| >= c x sigma20(s), c in {1.0, 1.5};
enter in the sign of s at the 13:00 bar close; exit at 13:29. 2 versions (+ c 0 reported).
**From Sydney:** 05:00 summer / 03:00 winter - automation. Note the lab's NQ last-30-minute momentum was ~0 even
before costs.
**Score 1** (strong paper, but the edge per trade is below the cost; run only if the gold minute loader is built anyway).

---------------------------------------------------------------------------------------------------------------------

# Part B - holds of a few days (3)

## H1. Post-FOMC monetary momentum: hold 5-15 days in the direction the 2-year yield moved on FOMC day - score 3

**Sources:** Neuhierl & Weber, "Monetary Momentum", NBER WP 24748 (2018; later versions to 2024): stock returns drift
for ~25 days before and ~15 days after FOMC decisions in the direction of the policy surprise (fed funds futures,
Kuttner surprises); the expansionary-minus-contractionary gap is ~2.5% by the decision day and >4.5% 15 days after;
contractionary announcements are followed by negative or zero returns for ~20 days; not spanned by standard factors or
time-series momentum; also present in international equity markets, the US dollar and Treasuries; present before the
zero-lower-bound (1994-2009) AND after the Dec 2015 lift-off (later version). NBER Digest: adding a 15-day short after
contractionary surprises lifted buy-and-hold's Sharpe from 0.31 to 0.46. Ma & Zhang, "Post-FOMC Drift", Quarterly J.
Finance 13(3), 2023: after "bad news" FOMC events (the market reads the Fed as signalling a weaker economy, identified
by sign restrictions on high-frequency stock and yield moves), stocks earn significantly positive returns over the next
20 days; buy-after-bad-news: 2.5% a year excess, Sharpe 0.43.
**Why it should work:** investors and analysts update slowly to what a policy change means for the path of rates and
the economy (the papers' reading); the drift also shows in the dollar and Treasuries, so gold should move with it
(dovish -> weaker dollar, lower real yields -> gold up).
**Not a past test:** the lab's pre-FOMC drift (24 h before) died in p2/p3; the FOMC even-week cycle died; the round-7
FOMC press-conference reversal is a 1-night trade AGAINST the first move. H1 is a multi-day trade signed by the bond
market's verdict on the day. The calendar overlaps the even-week test (weeks 0-2), so the luck test must use placebo
signs as well as placebo dates.
**Rules (scheduled FOMC days only, lab FOMC calendar 2013-2025; signal known at the 16:00 NY close):**
- Surprise s = 2-year Treasury yield change on the FOMC day (FRED DGS2, day t minus t-1; TradingView TVC:US02Y in Pine).
  Scale: z = s / sigma of daily DGS2 changes over the prior 250 days.
- Version A (Neuhierl-Weber): z <= -T -> LONG equity (and gold); z >= +T -> SHORT equity (and gold) or flat;
  T in {0, 0.5}.
- Version B (Ma-Zhang "bad news"): ES return 13:55 -> 15:59 on FOMC day < 0 AND s < 0 -> LONG equity; else flat.
- Entry at the 15:59 bar close (gold: 16:59 bar close) on FOMC day. Hold H in {5, 10, 15} US trading days (15 days is
  three weeks - slightly over the user's limit; report it but prefer 10). Exit at the close of day H.
- Stop {none, 3 x ATR14 from entry} (wide stops beat tight ones in the lab).
- Short side {on, off} (Version A only).
**Grid:** A: T 2 x H 3 x short 2 x stop 2 = 24; B: H 3 x stop 2 = 6. Total 30 per market. Pick on MES (the papers'
market), report MNQ, gold (sign of gold trade = sign of equity trade, i.e. long gold when yields fell) and SPI unchanged
(SPI entry at the next ASX 10:10, exit after H ASX days).
**Report extra:** by-period counts (p1 ~70 events incl. the 2013-2015 near-zero-rate years where the 2-year barely
moved; p2 ~23; p3 ~12); |z| quintiles (bigger surprise -> bigger drift?); long vs short legs; equity drawdown inside the
hold. Luck: placebo signs (random signs on the true dates) AND placebo dates (same rule on random non-FOMC days),
family-wise; Bonferroni over all H1 rows.
**Average move vs cost:** the papers imply about +-1% over 10-15 days on the signed side (40-60 S&P points = $200-300
per MES at 2025 levels; ~16-25 points = $80-125 in 2013) vs $3.74 a round trip: cost is negligible here.
**Trades / hold:** ~8 a year (fewer with T 0.5); hold 1-3 weeks.
**From Sydney (fully by hand):** the signal and the entry are at the NY close, 07:00-08:00 Sydney; the exit is another
NY close. Pine: FOMC dates as a list input (as the round-7 FOMC script), US02Y via request.security (daily), on gold and
ASX charts the trade direction stays tied to the US signal (header says so).
**How it could fail:** few trades (fails "30 per period" in p2/p3); the 2013-2015 zero-rate years blunt the signal;
daily DGS2 includes non-Fed news that day; published in 2018 (expect a third to a half less after publication).
**Score 3:** two peer-reviewed/NBER sources, a large move per trade vs cost, fully placeable by hand; held back by the
trade count and a shared calendar with a dead test.

## H2. Gold safe-haven follow-through after a US equity shock day - score 2

**Sources:** Baur & Lucey, "Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold", Financial Review
45(2), 2010 (gold is a safe haven in extreme stock market conditions, but only for ~15 trading days after the shock;
holding it longer loses; 1995-2005). Baur & McDermott, J. Banking & Finance 2010 (safe-haven role in most developed
markets 1979-2009, heterogeneous across countries). Against: dash-for-cash days (Mar 2020, late 2008, Oct 2022) when gold
is sold with stocks to meet margin calls (this is the designer's S1 second-contract logic).
**Why it should work:** after an equity shock, safe-haven buying (Western funds, then Asian buyers next morning) keeps
coming for days; the reverse happens when the shock is a liquidity crunch, so the rule splits the two.
**Rules (daily; ES RTH day d):** shock = ES 09:30-16:00 return <= -k x sigma20 (prior 20 RTH returns), k in {2.0, 2.5}.
Confirm C in {gold up on day d (haven day), none}. Buy gold at the 16:59 NY bar close of day d (or E2 at the 18:05
reopen); hold H in {1 night (exit 02:59 NY London open), 5, 10 gold days}. Stop {none, 2.5 x ATR14}.
Report the C = "gold DOWN on the shock day" rows separately (the dash-for-cash split; ties to S1).
**Grid:** k 2 x C 2 x H 3 x stop 2 = 24.
**Average move vs cost:** 50-150 bp over 5-10 days ($6-19 at $1,250) vs $0.32. **Trades:** 6-12 a year (bunched in
crises). **From Sydney:** by hand at 09:00 (summer) / 07:00 (winter) after the US close.
**How it could fail:** too few, bunched trades; the haven link changed after 2022 (central-bank buying, the dollar);
old evidence. **Score 2.**

## H3. Gold cultural-holiday drift - score 2

**Source:** Quantpedia, "Cultural Calendars and the Gold Drift: Are Holidays Moving GLD ETF?" (2025; GLD Jan 2005 -
Jul 2025): long GLD from the close of D-2 to the close of D+2 (final version D-1 to D+2) around Christmas, Eid al-Fitr,
Diwali and Lunar New Year; aggregated strategy Sharpe 0.71 (no costs; no out-of-sample; tables not readable). Baur 2013
(monthly gold seasonality only in September and November) supports demand-calendar effects.
**Why it should work:** gift and wealth buying (jewellery, bars) clusters around these festivals, mostly in Asia and
India, with dealers restocking ahead of them.
**Rules (gold 24h days; dates in exchange-calendar trading days):** buy at the 16:59 NY close of D-2 (or D-1); sell at
the 16:59 close of D+2. Festivals {all four, Asian three only (Lunar New Year, Diwali, Eid)}. No stop. Holiday dates
(verify against timeanddate.com before testing): Lunar New Year 2013-02-10, 2014-01-31, 2015-02-19, 2016-02-08,
2017-01-28, 2018-02-16, 2019-02-05, 2020-01-25, 2021-02-12, 2022-02-01, 2023-01-22, 2024-02-10, 2025-01-29; Diwali
2013-11-03, 2014-10-23, 2015-11-11, 2016-10-30, 2017-10-19, 2018-11-07, 2019-10-27, 2020-11-14, 2021-11-04, 2022-10-24,
2023-11-12, 2024-10-31, 2025-10-20; Eid al-Fitr 2013-08-08, 2014-07-28, 2015-07-17, 2016-07-06, 2017-06-25, 2018-06-15,
2019-06-04, 2020-05-24, 2021-05-13, 2022-05-02, 2023-04-21, 2024-04-10, 2025-03-30; Christmas 25 Dec.
**Grid:** start {D-2, D-1} x festivals 2 = 4.
**Average move vs cost:** 30-60 bp a window (guess; the source gives no per-trade figure) vs 2.6 bp.
**Trades:** 4 a year (p1 ~35, p2 ~11, p3 ~6) - will fail "30 per period". **From Sydney:** by hand at 09:00 / 07:00.
**How it could fail:** one vendor study, data-mined holiday choice (it dropped Easter, Eid al-Adha, Akshaya Tritiya and
Mid-Autumn), too few trades. **Score 2:** a cheap 4-version check; useful mainly as a seasonal note for the user.

---------------------------------------------------------------------------------------------------------------------

## Looked at and NOT recommended (so nobody spends trials on them)

- **Pre-RBA drift (an ASX Lucca-Moench).** Other central banks show no pre-announcement drift (Lucca & Moench: BuBa/ECB,
  BoE, BoJ none); the RBA's equity effect is small (RDP 2021-04). D8 already covers the RBA reaction.
- **ASX day session before the FOMC (the pre-FOMC window falls in the Sydney day).** Lucca & Moench found pre-FOMC
  returns in most foreign markets since 1994, but the US drift faded after 2015 and the lab's US version died in p2/p3.
- **SPI quarterly expiry (Special Opening Quotation) / S&P/ASX rebalance days.** The only SPI expiry study is from 1997
  (All Ordinaries SPI); the index-change effect is stock-level (UTS WP 2016; Morgan Stanley via Market Index: weaker
  since 2022); 4 events a year.
- **ASX June tax-loss selling / July rebound.** Broker statistics only (MST: 72% since 2000; Market Index: ASX 200 up in
  July 10 of 10 years to 2023); one trade a year.
- **ASX opening-gap fills.** No SPI study; the US gap studies (NQ 60% fill 2015-2025) are about hit rates, not money,
  and the lab's gap fades lost.
- **ASX intraday momentum (first half hour -> last half hour).** No significance in Australia (Ho, Lv & Schultz 2021;
  Baltussen et al. SPI row). D7 is the only form with a reason (band breaks); expect it to be weak.
- **Gold COMEX options-expiry / first-notice-day weakness.** Only bullion-commentator anecdotes (GoldMoney, Gold
  Investor Research); no sample study found.
- **Gold vs real yields / dollar lead-lag.** No predictive (lagged) evidence; the gold-real-yield link broke after 2022
  (Janus Henderson). Contemporaneous only.
- **Gold daily trend models (arXiv 2511.08571 "Forecast-to-Fill", 2015-2025).** Sharpe 0.94 at its own baseline cost and
  -0.03 at 1.5x cost (its Table 3), 30-day holds; cost-fragile and long.
- **Gold opening-range breakouts (08:20 COMEX or 08:45 NY).** Vendor tests only: Forex Tester XAUUSD 2024-2026, 208
  trades, 35% winners, 49.9% drawdown; Pineify's "62% win rate over 50 days" is promotional.
- **Gold Monday short as its own rule.** Blose & Gondhalekar's Monday weakness is reported inside G1 (Monday split), not
  traded alone - a day-of-week rule the lab's luck tests usually kill.
- **Mega-cap after-hours earnings moves in NQ (continue or fade next day).** Only news coverage and Schwab commentary;
  no study.
- **Volatility-target fund de-leveraging flows.** Sell-side estimates only (Barclays 2018, JPMorgan 2026, ECB FSR 2020
  "hard to quantify"); the round-7 threshold-rebalancing front-run covers the testable flow.
- **Gold-Shanghai premium / SGE fix signals.** No SGE data in the lab.

## Context for the testers (evidence about the families, not new rules)
- G1, G2 and D5 are one family (gold's night/day split). Run the plain decomposition (night leg and day leg by year,
  2013-2025) ONCE first and log it; then each gated rule must beat its own plain leg. Count all of them together in the
  family-wise luck test.
- G3 and D3 are one family (the US -> ASX hand-over). Declare G3's 36 rows as an addendum to D3's declaration (dated),
  not as a new strategy, so the Bonferroni allowance is honest.
- The gold night/day split has been strongly visible in 2026 (outside the lab window). If the lab finds it in 2013-2025
  too, the user can check it on their own 2026 TradingView data - say so in the script header, and do not use 2026 to pick.
- H1 is the only new US idea. It is also a natural "run on gold and the ASX unchanged" case (the papers report the
  drift in the dollar, Treasuries and foreign equity markets).
- Sydney placement: G2, G3, G5, H1, H2, H3 are fully by hand; G1 (London entry) and G4 (winter) are by hand at entry
  with an automated time exit; G6 is half by hand; G7 needs automation.
- McLean & Pontiff (2016): expect a third to a half less after publication (Blose 2014/2018, Neuhierl-Weber 2018,
  Fung 2010 are all inside or before the lab window).

## Sources (all accessed 2026-12-23)
- Blose & Gondhalekar 2014, Overnight gold returns: https://ideas.repec.org/a/taf/apeclt/v21y2014i18p1269-1272.html
- Blose, Gondhalekar & Kort 2018: https://ideas.repec.org/a/spr/jecfin/v42y2018i3d10.1007_s12197-017-9403-0.html
- Blose & Gondhalekar 2013, Weekend gold returns: https://ideas.repec.org/a/bla/acctfi/v53y2013i3p609-622.html ; 2011 WP https://scholarworks.gvsu.edu/fsdg/200
- Donati & Jung 2019 (CBS thesis): https://research.cbs.dk/en/studentProjects/gold-price-dynamics-around-the-clock/
- Sprott Money, London bias 1970-2024: https://www.sprottmoney.com/blog/gold-manipulation-london-bias-1970-2024
- FOREX.com/StoneX, Asia buys the dip, US hammers the rip (Nov 2026): https://www.forex.com/en-us/news-and-analysis/gold-outlook-asia-buys-the-dip-us-hammers-the-rip/
- Caixin, gold tug of war (Jul 2026): https://www.caixinglobal.com/2026-07-03/analysis-gold-caught-in-a-tug-of-war-between-asian-bulls-and-a-hawkish-fed-102460438.html
- Quantified Strategies, gold overnight: https://quantifiedstrategies.substack.com/p/a-quantitative-look-at-the-gold-overnight
- Quantpedia gold tag (GLD/GDX overnight and open-print warning): https://quantpedia.com/tag/gold/
- Quantpedia, Cultural calendars and the gold drift: https://quantpedia.com/cultural-calendars-and-the-gold-drift-are-holidays-moving-gld-etf/
- Caminschi & Heaney 2014: https://ideas.repec.org/a/wly/jfutmk/v34y2014i11p1003-1039.html ; LBMA critique https://www.lbma.org.uk/alchemist/issue-73/has-there-been-a-decade-of-london-pm-gold-fixing-manipulation
- Aspris, Towards a new fix: https://acfr.aut.ac.nz/__data/assets/pdf_file/0011/29792/A-Aspris-Towards-a-New-Fix-Version-005-Submit.pdf
- Baltussen, Da, Lammers & Martens, JFE 2021: https://academicweb.nd.edu/~zda/intramom.pdf
- Batten, Lucey, McGroarty, Peat & Urquhart 2018: https://ideas.repec.org/a/eee/intfin/v52y2018icp102-113.html
- Chinese gold/silver night effect, GFJ 2025: https://ideas.repec.org/a/eee/glofin/v64y2025ics1044028325000110.html
- Forecast-to-Fill (gold daily trend): https://arxiv.org/html/2511.08571v1 ; Trends and reversion: https://arxiv.org/html/2501.16772v2
- Awartani, Hussain & Virk (gold and FOMC shocks), via: https://e-space.mmu.ac.uk/635429
- FXStreet NFP-gold series, e.g.: https://www.fxstreet.com/analysis/us-june-nonfarm-payrolls-preview-analyzing-gold-price-reaction-to-nfp-surprises-202407041028
- Baur & Lucey 2010: https://econpapers.repec.org/RePEc:bla:finrev:v:45:y:2010:i:2:p:217-229 ; WP https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp198.pdf
- Fung, Lam & Lam 2010: https://ideas.repec.org/a/eee/empfin/v17y2010i3p428-440.html
- Todorova 2017: https://research-repository.griffith.edu.au/items/2cda32ed-2c4d-50d5-8edb-a67c05d039a8
- Han, Hwang & Ryu 2016 (Korea): https://dro.dur.ac.uk/15895 ; East Asia WP https://durham-repository.worktribe.com/OutputFile/1402814
- Ho, Lv & Schultz 2021: https://ideas.repec.org/a/eee/pacfin/v65y2021ics0927538x21000068.html
- Li, Sakkas & Urquhart 2022: https://reading-9.eprints-hosting.org/95566/1/Accepted-Version.pdf
- Jayawardena, Omura & Li 2019: https://ideas.repec.org/a/eme/ijmfpp/ijmf-06-2018-0184.html
- ASX SR15 post-implementation report (Nov 2025): https://www.asx.com.au/content/dam/asx/markets/trade-our-cash-market/equity-markets-working-groups/asx-sr15-post-implementation-report-november-2025.pdf ; go-live notice https://www.asxonline.com/public/notices/2025/may/0473.25.05.html
- RBA RDP 2021-04: https://www.rba.gov.au/publications/rdp/2021/2021-04/full.html
- ASX index changes (UTS 2016): https://ideas.repec.org/p/uts/ppaper/2016-2.html ; Market Index rebalance note https://www.marketindex.com.au/news/asx-200-september-rebalance-joining-the-asx-200-used-to-be-good-news-since-2022-it-hasnt-been
- SPI expiry 1997: https://ideas.repec.org/a/sae/ausman/v22y1997i2p139-174.html
- Neuhierl & Weber, Monetary Momentum: https://www.nber.org/papers/w24748 ; digest https://www.nber.org/digest/sep18/market-anticipation-fomc-policy-shocks ; Alpha Architect https://alphaarchitect.com/2017/11/16/monetary-momentum/
- Ma & Zhang 2023, Post-FOMC Drift: https://xjtlu.globalimpact.cn/en/publications/post-fomc-drift
- Lucca & Moench slides: https://www.bostonfed.org/economic/conf/Macro-Finance-2012/presentations/lucca.pdf ; NY Fed update https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence.html
- Janus Henderson, gold vs real yields: https://www.janushenderson.com/en-us/investor/article/chart-to-watch-whats-behind-the-divergence-between-gold-and-real-treasury-yields/
- Forex Tester gold ORB: https://forextester.com/gold-orb-research/
- GoldMoney, end-month markdowns: https://www.goldmoney.com/research/end-month-markdowns
- Tax-loss / July: https://www.sharecafe.com.au/2026/06/17/tax-loss-selling-strategy-disrupted-by-rebound/ ; https://www.marketindex.com.au/news/can-the-asx-200-bounce-in-july
- NY Fed SR 917 (overnight drift, 2-3 am ES Sharpe 1.1 pre-cost, -0.5 after spreads): https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf
