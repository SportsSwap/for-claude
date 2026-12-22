# Round 7 Scout P - papers and quant research (written 2026-12-22, web research only, no lab data read)

Brief: round7/BRIEF.md (day trades first, a few holds of some days, large average trade vs cost, few moving parts).
Every idea was checked against ontology/MEMORY.md, research_bots/TRIALS.csv, round3/round6 scout_papers.md and the
strategy_search round-3 event grid (scripts/strategy_search/run_r3.py). Nothing below is an unchanged re-run; where an
idea is close to a past test, the overlap and the real difference are spelled out.

Scores (1-5): 5 = peer-reviewed, replicated, survives costs out of sample; 3 = a real source and a sound reason, but the
evidence is in-sample, small or from a vendor; 1 = thin. Sydney fit is given separately. Numbers quoted are the sources'
own claims (marked "abstract/slides only" where the full paper was not read) and must not be shown to the user as lab
results.

## Cost yardstick (round 7 rules)
- MNQ: $0.62/side + 1 tick (0.25 pt = $0.50)/side = $2.24 a round trip = **1.12 Nasdaq points**. 2x cost = 2.24 pts.
  "Bad fills" (+2 ticks a side on stops and market orders) adds about 1.0 pt more on those exits/entries.
- Scale: Nasdaq-100 about 2,800-3,600 in 2013, 4,500 in 2016, 9,000-12,000 in 2020, 20,000-25,000 in 2025.
  1.12 pts = ~3.5 bp in 2013 but ~0.5 bp in 2025. An idea needs an average gross move of **at least ~10 bp** to be
  comfortable in p1 (Dec 2012 - Sep 2021). Every idea below states its expected move in bp.
- NNQ (0.5-pt tick, $0.20/pt): one tick of slippage is 0.5 pt a side, twice MNQ's in points, and the commission per
  contract is a bigger share of a small contract. Expect NNQ costs of roughly 2-2.5 pts a round trip. That is another
  reason to favour the large-move ideas. Scripts must still run on NNQ/NES (History symbol Auto = MNQ1!/MES1!).
- Data to 31 Dec 2025 only. p1 = Dec 2012 - Sep 2021 (pick), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - Dec 2025.

## The honest picture from the literature (read this first)
- The big published intraday index effects are already in the lab: intraday/noise-area momentum (near-miss), first
  half-hour -> last half-hour (dead), last-30-minute momentum (dead), opening range breakout (control, ~0),
  overnight/EU-open drift (dead at cost), gap fades, Silver Bullet, first-hour range (dead), FOMC/NFP/CPI follow/fade
  at 09:35 and 14:05-14:30 (strategy_search round 3, 0 held up), pre-FOMC (dead), pre-holiday (dead).
- Two careful independent MNQ studies are a warning. **arXiv 2605.04004** (Mesfin 2026: 14 OHLCV intraday
  momentum families, MNQ 5-minute bars 2021-2025, walk-forward, 2-pt friction) found NO survivor; gross edges were
  0.07-1.50 pts a trade. The **moise744/MNQ-Futures-trading** repo pre-registered ~450 hypotheses and found "no
  deployable edge". Its only cost-surviving result is opening-move continuation (below, D3).
- What is left with a LARGE average trade: (1) **event windows** (FOMC press conference), (2) **predictable
  institutional flows** (pension 60/40 rebalancing, month-end cash needs, end-of-day flows), and (3) **next-day /
  one-night versions of the user's kept dip rules**, using resting limit orders the user can place before bed. Most
  candidates below come from these three. There are fewer trades a year, but each moves 15-60 bp, which beats MNQ
  costs even in 2013.
- Several of the day trades need automation (the user sleeps through the New York morning). Each idea says so. The
  ones the user can run by hand are marked **[manual OK]**.

---------------------------------------------------------------------------------------------------------------------

## Summary table

| # | Idea | Bars / hold | Trades/yr (est.) | Avg move (est.) vs 1.12 pt | Sydney fit | Closest past test | Score |
|---|------|-------------|------------------|----------------------------|------------|-------------------|-------|
| D1 | FOMC press-conference reversal, held one night | 1-5m / ~25 h | 4 (2013-18), 8 (2019+) | 20-60 bp: large | entry 04:50-06:50 Syd (alarm/auto); exit at NY close **OK** | SS-R3 H2 FOMC follow/fade to 16:00 (same day) | **3** |
| D2 | Weak-close next-day limit, flat by the close (IBS limit day trade, both sides) | daily signal + 1m fills / hours | 15-35 | 20-50 bp | **[manual OK]** place limit before bed, exit 16:00 = 07:00-08:00 Syd | IBS / stretch-limit (multi-day holds) | **3** |
| D3 | Opening-drive continuation after an unusually big first 5 minutes (Concretum ATR stop) | 1m / to 16:00 | 25-45 | 10-25 bp | needs automation | ORB5 control, First Candle, CE50 | 2 |
| D4 | Last-hour fade into the next session | 5m + daily / ~1 night | 15-30 | 15-40 bp | **[manual OK]** enter at NY close; exit next close | IBS (partly), round-3 A7 (untested) | 2 |
| D5 | Noise-area momentum on CPI / NFP / FOMC days only | 1-30m / intraday | ~30 days | 15-30 bp | needs automation | Noise-area near-miss; SS-R3 H3 | 2 |
| D6 | Noise-area momentum only in the direction of predictable rebalancing flows | 1-30m / intraday | 40-80 days | 15-30 bp | needs automation | Noise area; Pension 60/40 month-end | 3 |
| D7 | Narrow first hour (compressed initial balance) breakout, hold to close | 1m / 10:30-16:00 | 40-70 | 15-30 bp | needs automation | First-hour range (dead, unconditional); NR4 ORB | 2 |
| D8 | High-fear overnight: hold only the 23:30-03:30 ET "EU-open" window when VIX is high | 1m / 4 h | 40-60 | 10-25 bp | **[manual OK]** 15:30-19:30 Sydney (AEDT) | Bot A EU-open drift (dead at cost, unconditional) | 2 |
| D9 | Month-end last-hour pension flow (last trading day, 15:00-16:00) | 1m / 1 h | 6-10 | 15-35 bp | **[manual OK-ish]** 15:00 ET = 05:00-07:00 Syd | Pension 60/40 month-end (daily near-miss) | 2 |
| S1 | Threshold-rebalancing front-run (60/40 drift, any day of the month) | daily / 1-10 days | 15-30 | 30-60 bp | **[manual OK]** at the NY close | Pension 60/40 month-end (calendar part only) | **4** |
| S2 | Dash-for-cash turn of month, moved with the settlement rule (T+3 -> T+2 -> T+1) | daily / 2-6 days | 6-10 | 40-80 bp | **[manual OK]** | Turn of month (dead vs B&H), month-flow dip | 3 |
| S3 | IBS dip only when pension flows are due to BUY equities | daily / 1-5 days | 10-20 | 40-80 bp | **[manual OK]** | IBS near-miss | 3 |

Suggested order for the testers: **S1, D2, D1, S2**, then D6, D4, S3, D9, then the cheap single-family checks
D3, D5, D7, D8.

---------------------------------------------------------------------------------------------------------------------

# Part A - day trades (flat by the close, or at most one night)

## D1. FOMC press-conference reversal, held one night - score 3

**Sources.**
- Boguth, Grégoire & Martineau, "Price Pressure and Efficiency on FOMC Announcements" (working paper, Jun 2019;
  https://ies.keio.ac.jp/upload/20190716macro_Martineau_abstract-1.pdf). ES futures, Sep 1997 - Dec 2017; the key
  test uses the meetings with a press conference (2011-2017, 28 events).
- Competing evidence: Gómez-Cram & Grotteria, "Real-time price discovery via verbal communication", JFE 143(3) 2022
  (https://lbsresearch.london.edu/id/eprint/2203/). Apr 2011 - Jan 2020, 41 press conferences.
- The lab's own: strategy_search round 3, family H2_fomcreact (all_versions_r3.csv.gz).

**Reported result.**
- Boguth et al.: the E-mini return from 10 to 50 minutes after the 14:00 statement predicts the return to the
  NEXT day's settlement with slope beyond -2 (R² about 40% at t = 50 min). The mean absolute 10-50 minute move is
  28 bp, so the predicted reversal is about 56 bp. Most of it comes on the next day ("the mispricing survives
  beyond the closing auction"). There is NO reversal on meetings without a press conference (a built-in placebo).
- Gómez-Cram & Grotteria find the opposite inside a shorter window. The statement-window move (−10 to +20 min)
  continues during the press conference: slope 0.41 (t 2.59) for stocks, correlation 44% for SPY. This happens only
  in the Q&A, and only on press-conference days.
- The lab's H2 grid: following the 13:55-14:05/14:15 move to 16:00 lost on NQ. Fading it was small-positive on NQ
  (Sharpe about 0.3-0.55 per period, ~106 trades) and about zero on ES. That grid never held overnight and never
  measured the 14:10-14:50 window.
- So: the move during the press conference tends to continue while the chair talks, then overshoots and reverts by
  the next day's close. The untested part is the **one-night hold**.

**Why it should work.** Order-imbalance price pressure: hedgers, risk-parity/vol-target funds and stop orders all
trade at once after the statement, while liquidity providers step back. Price overshoots and comes back once that
flow is done. This is not news being learned, so it should not be priced away fast. Since 2019 every meeting has a
press conference, so the sample keeps growing.

**Exact rules (1-minute bars; New York time).**
- Days: scheduled FOMC days with a press conference. That is Mar/Jun/Sep/Dec in 2013-2018 and all 8 meetings from
  Jan 2019. Skip unscheduled meetings (e.g. 3 and 15 Mar 2020). Statement time S = 14:00 (the lab's
  data/news/fomc_history.csv).
- Measure m = close(S + E) / close(S + 10 min) − 1, with E ∈ {30, 50, 60} minutes.
- Enter at the close of the S + E bar AGAINST m, if |m| ≥ 0.10% (fixed floor; there is too little history for a
  scaled one).
- Exit: X ∈ {same day 16:00, next day 10:00, next day 16:00 (main)}.
- Optional resting target T ∈ {none, the price at S + 10 (a full retrace)}. Fills only if traded through; also report
  the touch-only result.
- Disaster stop: the 14:00-(S + E) extreme on the move's side + 0.5 × that range (touch, or the open on a gap).
- Grid 3 × 3 × 2 = **18**, plus 2 declared "continuation" versions (Gómez-Cram): follow the S−10 to S+20 move from
  14:30 to 15:30 / 16:00. Count all 20 in the Bonferroni allowance.
- Luck test: placebo dates (the same clock times on non-FOMC days, same count per year, as SS-R3 did) plus the
  non-press-conference meetings of 2013-2018 as a natural placebo (the paper predicts no effect there).

**Size and costs.** About 80 trades 2013-2025 (p1 ~36, p2 ~23, p3 ~11). That is below 30 in p3: pool NQ+ES and say
so. The expected move is 20-60 bp: 40-120 pts at NQ 20,000, and 6-18 pts in 2013, against 1.12 pts of cost. Every
trade carries one overnight, so use the full disaster stop.

**Sydney.** 14:50 ET is 04:50-06:50 Sydney, depending on daylight saving. That is 8 nights a year: an alarm or
automation for the entry. Once in, the target limit and stop are resting orders, and the main exit (next day 16:00
NY = 07:00-08:00 Sydney) is in the user's window.

**Overlap.** SS-R3 H2 (same events, same-day exit, different window). Pre-FOMC drift (dead) is a different effect.

**Score 3.** Two careful papers plus a built-in placebo and a large move per trade. Against it: few events, an
in-sample paper (28 observations), and the lab's own same-day fade was weak.

---------------------------------------------------------------------------------------------------------------------

## D2. Weak-close next-day limit day trade (IBS limit, flat by the close; shorts mirrored) - score 3

**Sources.**
- The lab's IBS near-miss (Sharpe 1.84/1.03/1.83, multi-day hold) and the round-6 "dip + VIX stretch with a deeper
  limit entry" near-miss (1.14/1.67/1.28).
- Connors & Alvarez, *Short Term Trading Strategies That Work* (2008) and *High Probability ETF Trading* (2009):
  limit entries below the close after pullbacks raise the average trade (book evidence, in-sample).
- Alpha Algo Trading on IBS across ES/NQ/YM since 1998 (https://algotr.substack.com/p/the-mean-reversion-portfolio-that,
  vendor).
- The US-morning weakness: CXO "Middle-of-the-Night Stock Market Gains" (8:30-10:00 ET S&P futures about −3.9% a
  year, 1998-2018); Bondarenko & Muravyev, "Market Return Around the Clock" (2020; US hours ~zero).
- Round 3 Part D: index reversal effects mostly happen within 1-2 days.

**Why it should work.** A weak close (forced selling into the close) is often followed by an overnight or
early-morning flush, then a day-session rebound. A resting limit below the close buys only the flush and is out by
the close. That keeps the hold to hours and gives the user an order they can set before bed. The real question is
how much of the IBS edge arrives on day 1. The test answers that, and it is useful to the user either way.

**Exact rules.**
- Daily regular-hours bar (09:30-16:00 NY) built from minutes. ATR14 is on those daily bars.
- Long signal at the 16:00 close of day t: IBS = (C − L)/(H − L) < b, with b ∈ {0.15, 0.25}.
- Short mirror (declared, reported apart): IBS > 1 − b AND close < SMA200. Shorts only in a downtrend, because index
  shorts in uptrends lose.
- Day t+1 order: buy limit at C_t − k × ATR14 (sell limit at C_t + k × ATR14 for shorts), with k ∈ {0, 0.25, 0.5}.
  It works 09:30-15:55 RTH. Fill only if price trades THROUGH the level; also report the touch-only result.
- Exit: E ∈ {16:00 close (MOC-style time exit), resting target at C_t (the prior close) if traded through, else
  16:00}.
- Stop: s ∈ {none, 1.0 × ATR14 from the fill} (touch, or the open on a gap).
- Grid 2 × 3 × 2 × 2 = **24** per side.
- Report: the day-1 share of the matching multi-day IBS trade's profit; what the limit removes (signals with no fill
  vs filled ones); buys vs sells.
- Luck: slot-shuffle within days, plus the day-shift placebo for the long side.

**Size and costs.** Signals ~50-60 a year; fills ~30-60% of them depending on k, so ~15-35 trades a year. The
expected move is 20-50 bp (to be measured): 4-15 pts in 2013 vs 1.12. The limit entry pays no slippage on entry.

**Sydney [manual OK].** Read the 16:00 NY close at 07:00-08:00 Sydney and place the limit + stop bracket for the next
session. The 16:00 exit is the next morning at 07:00-08:00 Sydney (or a time-based exit / MOC where the broker
offers one).

**Overlap.** IBS and stretch-limit (both multi-day). This is a short-hold variant the user asked for, not a re-run.

**Score 3** (the edge is the lab's best family; whether it survives a one-day hold is not known).

---------------------------------------------------------------------------------------------------------------------

## D3. Opening-drive continuation after an unusually big first 5 minutes - score 2

**Sources.**
- moise744/MNQ-Futures-trading (pre-registered, https://github.com/moise744/MNQ-Futures-trading): "ODM1": when
  09:30-09:34 is unusually large, the rest of the session tends to continue. +0.135 R a trade after costs, 2020-25,
  "never confirmed on unseen data", profit concentrated in a few big days.
- Concretum, "Opening Range Breakout on TQQQ: The Last 2 Years" (29 Nov 2026,
  https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the). This is post-publication evidence for
  Zarattini & Aziz (SSRN 4416622). Nov 2024 - Nov 2026, the stop at 5% of the 14-day ATR, no target, out at the close:
  +89% to +106%, Sharpe 0.83-0.91 vs TQQQ 0.48. The H/L-stop version was weaker (0.64-0.76). Slippage was not modelled.
- Gao, Han, Li & Zhou, JFE 2018: the morning move predicts the close.
- Against: arXiv 2605.04004 (no OHLCV momentum survivor on MNQ 2021-25).

**Why it might work.** A very large first 5 minutes signals informed or forced flow (news, a big order working).
That flow keeps coming through the day. The size condition is what the lab's ORB5 control (no size condition,
range stop) lacked.

**Exact rules (1-minute bars).**
- m5 = close(09:34 bar) − open(09:30). z = |m5| / mean(|m5|, prior 20 days).
- If z ≥ Z, with Z ∈ {1.5, 2.0, 2.5}, enter at the open of 09:35 in the sign of m5.
- Stop: {the other end of the 09:30-09:34 range, 0.10 × ATR14 daily from entry}. The Concretum 0.05 × ATR is
  reported as a variant only: in 2013 it is ~1.75 pts, close to the cost itself.
- Exit 16:00; target {none, 3R} (through-fill).
- Grid 3 × 2 × 2 = **12**.
- Report: z < Z days (what the filter removes), the result without the best 1% of trades (the profit is said to sit
  in a few days), buys vs sells.

**Size.** ~25-45 trades a year (Z = 2). Expected move 10-25 bp. The tight stop means ~35-45% winners with fat
right tails. Cost-fragile in 2013-2015.

**Sydney.** 09:35 ET = 01:35 Sydney: needs automation.

**Overlap.** ORB5 control, First Candle Rule (dead), CE50 (near-miss). New: the size condition and the ATR stop.

**Score 2** (one pre-registered but unconfirmed result plus a vendor post-publication run on a 3x ETF).

---------------------------------------------------------------------------------------------------------------------

## D4. Last-hour fade into the next session - score 2 (user fit high)

**Sources.**
- CXO "First and Last Hours of Trading" (SPY 2007-2008): last-hour returns correlate −0.12 to −0.19 with next-day
  returns.
- Baltussen, Da & Soebhag, "End-of-Day Reversal" (2025 working paper, https://www3.nd.edu/~zda/EOD.pdf; 2nd place,
  Quantpedia Awards 2025): stocks reverse in the last 30 minutes; strongest when dealers are long gamma.
- Bogousslavsky & Muravyev, J. Financial Markets 66 (2023): closing price pressure reverses overnight (stocks;
  slides only).
- The lab's own note: last-30-minute momentum is dead and "the last hour now tends to reverse" in 2024-26 (Bot A);
  round-3 A7 was listed but never tested.

**Why it should work.** End-of-day flows (MOC orders, leveraged/inverse ETF rebalancing, index funds) push price
away from value in the last hour. The push is not information, so it reverts once the flow stops.

**Exact rules.**
- LH = close(16:00)/close(15:00) − 1. σ = standard deviation of LH over the prior 60 days (no look-ahead).
- If LH ≤ −k × σ, buy at the 16:00 close. If LH ≥ +k × σ, sell (version: longs only). k ∈ {1.5, 2.0}.
- Exit X ∈ {next day 10:00, 12:00, 16:00}.
- Disaster stop 1.0 × ATR14 daily (touch, overnight included; the open on a gap).
- Grid 2 × 3 × 2 = **12**.
- Report the overlap with IBS < 0.2 days and the result on the non-IBS days alone, to show it is not just IBS again.

**Size.** ~15-30 trades a year; expected 15-40 bp; one night per trade.

**Sydney [manual OK for X = next 16:00].** The entry is at the NY close, 07:00-08:00 Sydney (the user's preferred
time). The 10:00/12:00 exits need a timed exit order or automation.

**Score 2** (the index-level evidence is old and short; the stock-level evidence is strong).

---------------------------------------------------------------------------------------------------------------------

## D5. Noise-area momentum on CPI / NFP / FOMC days only - score 2

**Sources.**
- Gao et al., JFE 2018: intraday momentum is stronger on macro-release days and high-volatility days.
- Li, Sakkas & Urquhart, J. Financial Markets 2022: intraday time-series momentum in 16 markets is stronger when new
  information is "discrete".
- Zarattini, Aziz & Barbon, SSRN 4824172 (noise area).
- The lab: noise area near-miss (−0.07/1.31/1.13, failed p1 at MNQ cost); SS-R3 H3 (follow/fade of the gap at 09:35
  on NFP/CPI days, dead) is a different rule.

**Why.** On release days the order flow is one-way and informed for longer, and days are wider. The average trade
gets bigger relative to the fixed cost, which is exactly where the noise area failed in p1. Round 6 showed day
filters can cut winners, so this test must report the complement (non-event days) to show the filter removes losers.

**Exact rules.**
- The lab's round-5 noise-area day trade unchanged: band 1.0, 14 days, checks at :00/:30, the tighter of band/VWAP
  stop, flat at 16:00, MNQ.
- Trade it ONLY on event days, with event set ∈ {CPI + NFP (08:30), FOMC (statement 14:00), all three}, and first
  check ∈ {10:00, 10:30}.
- Grid 3 × 2 = **6**. Calendars: data/news (BLS, Federal Reserve).

**Size.** ~30 event days a year, 1-2 trades each; expected 15-30 bp. Needs automation.

**Score 2** (the literature supports it, but the lab's noise area is itself only a near-miss and day filters hurt it
before).

---------------------------------------------------------------------------------------------------------------------

## D6. Noise-area momentum only in the direction of predictable rebalancing flows - score 3

**Sources.**
- Concretum, "Can rebalancing flows enhance intraday trend trading?" (SPY/TLT, Jan 2008 - Aug 2026,
  https://concretumgroup.com/can-rebalancing-flows-enhance-intraday-trend-trading/). Paywalled; the visible text says
  expected rebalancing flows "materially influence" intraday trend profitability. No numbers were seen.
- Harvey, Mazzoleni & Melone, "The Unintended Consequences of Rebalancing", NBER w33554 (2025), discussed at AFA
  2026 (slides: https://www.edhec.edu/sites/default/files/2026-03/slides_EDHEC_Michele%20Mazzoleni%20%281%29.pdf).
  Daily ES and 10-year note futures, 1997-2023:
  - The threshold signal predicts next-day S&P returns with slope −0.32 (t ≈ −3.2). The calendar × week-4 signal
    predicts with slope −0.27 (t ≈ −3.5). Both hold with controls (momentum, VIX, MOVE).
  - When stocks are overweight, equity returns fall about 17 bp. The pressure resolves within ~2 weeks and has grown
    over time (CFA Institute blog).
  - A front-running strategy has Sharpe 1.08, strongest when VIX or illiquidity is high.

**Why.** Pension and target-date funds (~$20 trillion) trade on known rules. Their orders are worked during the day
in one direction, so intraday momentum entries that agree with the flow ride it, and entries against it fight it.

**Exact rules.**
- Rebalancing signal (as in the paper). Simulate a 60/40 portfolio from ES (or SPY) and 10-year note (ZN, or IEF
  as a proxy) daily closes known at 16:00: w_t = w_{t−1}(1+R_S)/(w_{t−1}(1+R_S) + (1−w_{t−1})(1+R_B)).
  - Threshold signal: average over δ ∈ {0.5, 1, 1.5, 2%} of (w − 0.60), each copy reset to 0.60 when |w − 0.60| ≥ δ.
  - Calendar signal: w − 0.60, reset at each month-end.
- Flow day t+1 when |threshold signal_t| ≥ s, or (the last 5 trading days of the month and |calendar signal_t| ≥ s).
  Expected flow direction = −sign(signal): stocks overweight means selling.
- On flow days take ONLY the noise-area entries in the expected direction; skip the other side. Non-flow days: no
  trade (main) or normal trading (version).
- Grid: s ∈ {1%, 2%} × signal ∈ {threshold, calendar, both} = **6**, plus the 2 non-flow-day versions.
- Report the trades removed (entries against the flow) so the filter's effect is visible.

**Size.** ~40-80 flow days a year; expected 15-30 bp a trade. Needs automation.

**Score 3** (the flow evidence is strong and recent; the intraday overlay is a paywalled vendor claim).

---------------------------------------------------------------------------------------------------------------------

## D7. Narrow first hour (compressed initial balance) breakout, hold to the close - score 2

**Sources.**
- Crabel, *Day Trading with Short Term Price Patterns and Opening Range Breakout* (1990): opening-range breakouts pay
  more after compression.
- Dalton, *Mind Over Markets*: a narrow initial balance tends to be followed by range extension.
- The lab: first-hour range break/fade DEAD unconditionally (bot_b ib_range: 0 of 12 versions positive at MNQ cost);
  15m ORB after NR4 days near-miss; Crabel stretch after NR4 near-miss.
- New here: compression is measured INSIDE the day (first-hour width vs the daily ATR), not on the prior day, and the
  breakout is held to the close with a wide target.

**Why.** A narrow first hour means two-sided, balanced trade. The breakout from balance often marks the day's
directional move, and "breakouts want wide targets" (MEMORY pattern).

**Exact rules (1-minute bars).**
- IB = the 09:30-10:29 high/low. Condition: IBH − IBL ≤ c × ATR14 (daily RTH), c ∈ {0.25, 0.35}.
- 10:30-14:30: buy stop at IBH + 1 tick, sell stop at IBL − 1 tick (OCO, first touch). A stop touch fills at the
  level, or at the bar open if it gaps.
- Stop: {the opposite IB side, the IB midpoint}.
- Exit 16:00; target {none, 1 × IB width} (through-fill).
- Grid 2 × 2 × 2 = **8**.
- Report wide-IB days (the filter's removed trades), buys vs sells, and the S&P.

**Size.** ~40-70 trades a year; expected 15-30 bp. The bracket is set at 10:30 ET (02:30 Sydney): automation, or a
TradingView alert-to-broker bridge.

**Score 2** (practitioner evidence only; the unconditional version is dead).

---------------------------------------------------------------------------------------------------------------------

## D8. High-fear overnight: hold only the 23:30-03:30 ET window when VIX is high - score 2 (user fit high)

**Sources.**
- Bondarenko & Muravyev, "Market Return Around the Clock: A Puzzle" (NFA 2020 copy,
  https://portal.northernfinanceassociation.org/viewp.php?n=2240010836). E-mini, 2004-2018: the 23:30-03:30 ET
  window earns the whole average return (7.6% a year vs −0.8% for the other 20 hours), with 3.9x lower volatility.
  EU-open returns are "substantially higher when volatility ... is high". A 3-predictor model has in-sample R² 7.9%,
  and its conditional strategy trades 30% of days.
- The lab's Bot A test (02:00-03:00/04:00, every day or after a down day) was DEAD at MNQ cost: ~1.5 bp a night, gone
  after 2020. It never conditioned on VIX.

**Why.** The paper's story is uncertainty resolution: European traders process the Asian-session news. When fear is
high the premium per night is larger, which is the only way this effect can beat a fixed cost.

**Exact rules (1-minute bars, Globex).**
- At the 16:00 close of day t, the condition is VIX_t ≥ its trailing 252-day pth percentile, p ∈ {70, 85}.
- Version: also require that the US session (09:30-16:00) of day t was down (the paper's second predictor).
- Buy at 23:30 ET and sell at 03:30 ET (main), or the paper-core window 02:00-04:00 ET.
- Disaster stop 1.5 × the 20-day average of that window's absolute move.
- Grid 2 × 2 × 2 = **8**. Watch for Dukascopy overnight spread artefacts: also run it at 2x cost.

**Size.** ~40-60 nights a year; expected 10-25 bp in high-VIX years (to be measured; the unconditional average is
1.5 bp). The DST shift moves the Sydney clock time.

**Sydney [manual OK].** 23:30-03:30 ET = 15:30-19:30 Sydney in AEDT/EST (14:30-18:30 or 13:30-17:30 in other DST
combinations): the user is awake.

**Score 2** (strong paper, but the lab killed the base effect on cost; the VIX condition is the only new part).

---------------------------------------------------------------------------------------------------------------------

## D9. Month-end last-hour pension flow - score 2

**Sources.**
- Harvey, Mazzoleni & Melone 2025 (calendar signal × week 4, t ≈ −3.5; see D6).
- Rinne, Suominen & Vaittinen / Etula et al., RFS 2020 (month-end flow timing; see S2).
- The lab's Pension 60/40 month-end (near-miss 0.85/0.76/0.31, daily hold).
- New here: it trades only the final hour of the month, when month-end MOC orders are executed.

**Why.** Calendar rebalancers trade at or into the last close of the month. A large month-to-date stock/bond gap
means a large predictable one-sided order into 16:00.

**Exact rules.**
- On the last trading day T, compute the calendar drift D from the prior month-end close to the T−1 close (both legs
  known).
- If D ≥ +c (stocks overweight): sell MES/MNQ at E. If D ≤ −c: buy. c ∈ {1%, 2%}, E ∈ {14:30, 15:00}.
- Exit at 16:00 (main; MOC prints), or 15:59.
- Disaster stop 0.5 × ATR14.
- Grid 2 × 2 × {all month-ends, quarter-ends only} = **8**.
- Pool MES + MNQ (MES first: pensions hold S&P-type exposure).

**Size.** 12 chances a year, ~6-10 trades after the c filter; expected 15-35 bp (to be measured). Too few per period:
pool both markets and both versions of c.

**Sydney.** 15:00 ET = 07:00 Sydney (EST/AEDT), 05:00-06:00 at other times of year: near the user's waking window; a
time-exit order closes it.

**Score 2** (sound flow logic, few trades, and the lab's daily version was weak in p3).

---------------------------------------------------------------------------------------------------------------------

# Part B - holds of a few days (up to 3, only excellent ones)

## S1. Threshold-rebalancing front-run (60/40 drift, any day of the month) - score 4

**Source.** Harvey, Mazzoleni & Melone, NBER w33554 (2025), "The Unintended Consequences of Rebalancing" (AFA 2026
discussion by Jonathan Parker: the signals "predict returns as they should, with low R² as they should"). Daily ES
and 10-year note futures, Sep 1997 - Mar 2023 (6,223 days). Threshold signal slope −0.32 to −0.33 on next-day S&P
returns (t ≈ 3.2); front-running Sharpe 1.08; pressures resolve within ~2 weeks; stronger in high VIX; stronger over
time. Independent support: the Concretum 2026 SPY/TLT flows note (D6) and the lab's own month-end near-miss.

**Why it should work.** About $20 trillion follows mechanical 60/40-type rules. Threshold rebalancers trade
whenever the drift crosses their band, not only at month-end. Their trades are public knowledge ahead of time, and
price moves before and while they trade. This is a flow effect with a known cause, not a chart pattern.

**Exact rules (daily, act at the 16:00 NY close).**
- Signal as in D6 (threshold signal: average of the δ = 0.5/1/1.5/2% copies; ES and ZN daily closes, or SPY and IEF
  as proxies from 2002). Bond leg alternatives: ZN=F (Yahoo, from 2000) or IEF. Declare which before running.
- Long MES/MNQ at the close when signal ≤ −s (bonds outperformed, so pensions must buy stocks). Short when
  signal ≥ +s (version: long only).
- Exit at the first close where |signal| < s/2, or after N days, whichever first.
- Disaster stop 3 × ATR14.
- Grid: s ∈ {0.5, 1.0, 1.5%} × N ∈ {3, 5, 10} × side ∈ {both, long only} = **18**.
- Markets: MES first (the paper's market), MNQ second. Both must hold up for a "works on both" pass.
- Report: the next-day return alone (the paper's main claim), month-end days vs mid-month days, high vs low VIX.
- Luck: day-shift placebo (move the signal by ±20-60 days) and a sign-flip null on the signal.

**Size.** ~15-30 trades a year; hold 1-10 days; expected 30-60 bp. Costs are minor.

**Sydney [manual OK].** All decisions at the NY close (07:00-08:00 Sydney).

**Overlap.** The lab's Pension 60/40 month-end (calendar part only, near-miss). The threshold signal, the mid-month
trades and the short side are new.

**Score 4** (NBER 2025, a long sample, a clear mechanism, discussed at the AFA; not yet replicated out of sample by
others; the effect is for the S&P, so expect MNQ to be weaker).

---------------------------------------------------------------------------------------------------------------------

## S2. Dash-for-cash turn of month, moved with the settlement rule - score 3

**Sources.**
- Etula, Rinne, Suominen & Vaittinen, "Dash for Cash: Monthly Market Impact of Institutional Liquidity Needs", RFS
  33(1) 2020 (https://academic.oup.com/rfs/article/33/1/75/5494694).
- Working paper: Rinne, Suominen & Vaittinen 2015 (https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf).
- Findings:
  - S&P 500, T−8..T−4: −3.4% annualized; T−3..T+3: +28.6% annualized.
  - Low T−8..T−4 returns predict high T−3..T−1 returns in all 24 markets studied.
  - The effect is stronger where mutual-fund ownership is larger, and has grown over time.
  - Institutions sell on the morning of T−3 and buy in the afternoon.

**Why it should work, and the built-in out-of-sample check.** Funds sell stocks on the last day that still settles
before month-end cash needs. That day is set by the settlement rule, which has changed twice:
- T+3 until 5 Sep 2017 -> dash day ≈ T−3 (sales on T−4/T−3).
- T+2 until 28 May 2024 -> ≈ T−2.
- T+1 since -> ≈ T−1.

If the low-then-high pattern MOVES with the rule, that is strong evidence the cause is real. If it stays at the old
T−3, it is a calendar habit. Nobody seems to have published this check.

**Exact rules (daily, act at the 16:00 close).**
- T = last trading day of the month. Dash day D = T − 3 (to Sep 2017), T − 2 (to May 2024), T − 1 (after).
  Placebo version: D fixed at T − 3 throughout.
- Selling window W = the 5 trading days before D. Condition: return(W) ≤ θ, θ ∈ {0, −0.5 × σ5}, where σ5 = the
  standard deviation of 5-day returns over the prior year.
- Entry: {close of D − 1, 12:00 ET on D (the intraday version: Rinne's morning-sell / afternoon-buy finding)}.
- Exit: {close of T − 1, close of T + 3}.
- Disaster stop 3 × ATR14.
- Grid 2 × 2 × 2 × {adjusted D, fixed placebo D} = **16**. The placebo rows are evidence, not candidates.
- Report each settlement era apart (2013-Aug 2017, Sep 2017-May 2024, Jun 2024-Dec 2025).

**Size.** ≤12 a year, ~6-10 after the condition; hold 2-6 days; expected 40-80 bp. Fewer than 30 trades in p3:
pool NQ+ES and say so.

**Sydney [manual OK]** for the close entries; the 12:00 ET version needs automation.

**Overlap.** Turn of the month (dead vs buy-and-hold: unconditional T−1..T+3), the round-6 month-flow dip (IBS
loosened in the window; passed all but luck, p3 0.50). New: the condition on the selling window and the
settlement-adjusted timing.

**Score 3** (a top-journal paper and a clean mechanism; only ~100 trades in the lab window).

---------------------------------------------------------------------------------------------------------------------

## S3. IBS dip only when pension flows are due to buy equities - score 3

**Sources.** The lab's IBS (near-miss, the user's #1) plus S1's threshold signal (Harvey et al. 2025). Both parts are
evidence-backed, and the combination has one moving part with a clear reason. It is not a filter stacked to rescue
a weak rule: IBS is already strong, and the question is whether flows explain WHICH dips bounce.

**Why.** A weak close is more likely to be bought back when large rebalancers are due to buy equities (bonds have
outperformed). When they are due to sell, the dip may keep going.

**Exact rules.**
- The lab's IBS rule unchanged: buy the close when IBS < 0.2; out at the first close above the 5-day average or after
  15 days; 6 × ATR emergency stop.
- Take a signal only when the S1 threshold signal ≤ −s, s ∈ {0, 0.5%, 1%}. s = 0 means "pensions are not net
  sellers".
- Versions: take all signals but size 2 contracts on flow-supported days (report that one apart).
- Grid **4**.
- Report the IBS trades the filter removes (flow-against days) in p1 AND p2+p3 (pattern: "a filter must remove
  losers after the pick too").

**Size.** ~10-20 trades a year (about half of IBS); expected 40-80 bp. **[manual OK]** at the close.

**Score 3** (a logical combination; the risk is that it halves the trades and fails the luck test the way IBS does).

---------------------------------------------------------------------------------------------------------------------

## Looked at and NOT recommended (so nobody spends trials on them)

- **0DTE pinning to big strikes / afternoon gamma reversals.** Real in practitioner data (JPMorgan, BofA, SpotGamma;
  Adams et al. via Quantpedia: dealer net gamma predicts E-mini order-flow reversal that fades within an hour), and
  Cboe disputes the volatility claims. It needs SPX open interest the lab does not have, and the effect exists only
  after 2022, so it cannot be picked on p1. The same goes for GEX filters (Concretum Nov 2026 note, paywalled; it
  calls standard GEX estimates "fragile").
- **Lunch effect (short 11:00-12:00, long 12:00-14:00).** Quantpedia (SPY 2010-2024) says it is "not documented in
  academic papers"; the sources are anecdotal books. It moves a few bp a day, below MNQ cost in p1.
- **VWAP-deviation reversion at extremes.** No paper or cost-aware ES/NQ backtest was found, only TradingView
  scripts. The CFD data has no real volume either.
- **NQ-ES intraday lead-lag / relative value.** No new evidence since round 6 (four cost legs, a trending ratio).
- **CPI/NFP 08:30 drift or fade.** The NY Fed (SR 917) finds a +3.2 bp return around 08:30 (t 2.3): far too small.
  SS-R3 H3 (follow/fade at 09:35) is dead. There is no post-2015 paper with an intraday continuation/fade split.
  D5 is the only form worth a try.
- **Monday/Friday intraday.** The "Monday effect" sits in the weekend gap, not the Monday session. 2021-2024 Mondays
  were +6.9 bp, not significant. The weekend-gap test is already dead.
- **Holiday half-days.** 2-3 events a year; pre-holiday (daily) is already dead.
- **Closing-auction price reversal as a futures trade.** The evidence is for stock auction prints; ES/NQ do not
  print at the auction. D4 is the testable cousin.
- **VIX9D/VIX term structure as a day-trade timer.** No backtest found; the fear-curve dip (round 6) already covers
  the term structure.
- **Concretum "Englishman (Trading) in New York" (ES intraday momentum by session) and "The Intraday Seasonality of
  Market Trends".** Paywalled. The visible text says the same model makes money in New York hours and loses in
  London hours. That supports keeping noise-area/Supertrend rules RTH-only, nothing new to test.
- **Concretum "Fast alphas" overlay.** Tested in round 6 (noise area + pullback entry), plain entry better.
- **"The Power of Price Action Reading" (Zarattini & Stamatoudis 2024).** Single stocks with a discretionary
  trader; not testable mechanically.
- **Smoothed overnight-return regime (Lou, Polk & Skouras 2026)** and the **"clientele" equity-premium paper**:
  quarterly horizons, too slow for this round.

## Context for the testers (evidence about the families, not new rules)
- Expect the event/flow ideas (D1, D6, D9, S1, S2) to have few trades a period. Pool NQ+ES where the rules allow, and
  use placebo dates (as SS-R3 did) rather than the slot shuffle for dated events.
- The flow ideas are S&P-centred (pensions hold broad equity). Test MES first and expect MNQ to be noisier. "Works on
  the S&P too" is reversed here: it should work on the S&P first.
- Large-move ideas also matter for NNQ, whose cost in points is roughly double MNQ's (0.5-pt tick).
- McLean & Pontiff (2016): expect a third to a half less after publication. Harvey et al. was published in 2025, so
  all of the lab window is pre-publication. Say so to the user.
- Two independent MNQ studies (arXiv 2605.04004, moise744) found that plain OHLCV intraday momentum does not beat
  ~2 pts of friction in 2021-2025. Treat any intraday-momentum result here (D3, D5, D6, D7) that looks strong with
  extra suspicion, and run the random-walk check.

## Sources (all accessed 2026-12-22)
- Boguth, Grégoire & Martineau 2019: https://ies.keio.ac.jp/upload/20190716macro_Martineau_abstract-1.pdf
- Gómez-Cram & Grotteria, JFE 2022: https://lbsresearch.london.edu/id/eprint/2203/ (DOI 10.1016/j.jfineco.2021.12.004)
- Harvey, Mazzoleni & Melone 2025: https://www.nber.org/papers/w33554 ; slides https://www.edhec.edu/sites/default/files/2026-03/slides_EDHEC_Michele%20Mazzoleni%20%281%29.pdf ;
  CFA blog https://rpc.cfainstitute.org/blogs/enterprising-investor/2025/rebalancings-hidden-cost-how-predictable-trades-cost-pension-funds-billions ;
  Parker AFA 2026 discussion https://mitsloan-php.s3.amazonaws.com/wp-faculty/sites/72/2026/01/16194205/Parker-Discussion-Rebalancing-AFA-2026.pdf
- Concretum rebalancing flows note: https://concretumgroup.com/can-rebalancing-flows-enhance-intraday-trend-trading/
- Concretum papers list: https://concretumgroup.com/papers/ ; ORB on TQQQ last 2 years: https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the
- Concretum "Englishman (Trading) in New York": https://concretumgroup.com/englishman-trading-in-new-york/ ; GEX note: https://concretumgroup.com/should-intraday-trend-followers-care-about-gamma-exposure-gex/
- Etula, Rinne, Suominen & Vaittinen, RFS 2020: https://academic.oup.com/rfs/article/33/1/75/5494694 ; WP 2015: https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf
- Bondarenko & Muravyev 2020: https://portal.northernfinanceassociation.org/viewp.php?n=2240010836 (SSRN 3596245)
- Boyarchenko, Larsen & Whelan, NY Fed SR 917: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf
- Baltussen, Da & Soebhag, End-of-Day Reversal: https://www3.nd.edu/~zda/EOD.pdf ; award note https://www.eur.nl/en/news/end-day-reversal-pattern-second-place-quantpedia-awards-2025
- Bogousslavsky & Muravyev, JFM 2023: https://ideas.repec.org/a/eee/finmar/v66y2023ics1386418123000502.html
- CXO intraday/overnight guide (42 articles): https://www.cxoadvisory.com/guides/intraday-overnight/
- Gao, Han, Li & Zhou, JFE 2018: https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- Li, Sakkas & Urquhart, JFM 2022: https://centaur.reading.ac.uk/95566
- Zarattini, Aziz & Barbon (SSRN 4824172): https://www.alexandria.unisg.ch/entities/publication/71ef0a23-34e3-4b37-a8d7-d98285579662
- Mesfin 2026, arXiv 2605.04004: https://arxiv.org/abs/2605.04004v2 ; moise744 repo: https://github.com/moise744/MNQ-Futures-trading
- Quantpedia lunch effect: https://quantpedia.com/lunch-effect-in-the-u-s-stock-market-indices/
- Quantpedia on 0DTE (Adams et al.): https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/ ; Cboe view https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options
- Alpha Algo Trading IBS portfolio: https://algotr.substack.com/p/the-mean-reversion-portfolio-that
- Monday effect recent data: https://ryanoconnellfinance.com/calendar-effects-stock-returns/
