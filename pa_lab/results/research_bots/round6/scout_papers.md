# Round 6 Scout P - papers and quant sites (written 2026-12-20, web research only, no lab data read)

Brief: round6/BRIEF.md ("more like the ones I kept"). Every idea below was checked against
ontology/MEMORY.md and research_bots/TRIALS.csv. Nothing is an unchanged re-run. Where an idea is close to
something already tested, the overlap and the real difference are spelled out.

How to read the scores (1-5): 5 = peer-reviewed, replicated, survives costs out of sample; 3 = a real source
plus a sound reason, but the evidence is in-sample or from a vendor; 1 = thin. "User fit" is noted separately.
Sources marked **(abstract only)** or **(vendor, paywalled)** were not fully read. Their numbers are the
source's own claims and should be spot-checked before they are quoted to the user.

Cost yardstick used throughout: MNQ round trip about 1.12 Nasdaq points (the CLAUDE.md figure). Counting
$1.24 commission each side on top, that is about 2.4 points ($4.7) a round trip on 1 MNQ. Nasdaq-100 levels
for scale: about 2,700-3,600 in 2013, 4,500 in 2016, 9,000-12,000 in 2020, 20,000-25,000 in 2025. So 1.12 points
is about 3.5 bp of the index in 2013 and about 0.5 bp in 2025. That is why fixed costs "bite harder when the
index was lower" (MEMORY pattern). Ideas whose average move is under about 10 bp are flagged as cost-fragile in
p1.

Data notes for the testers: VIX and VXN dailies (Yahoo/CBOE) go back past 2001. VIX3M (formerly VXV) has CBOE
history from Dec 2007, which covers all of p1. Real volume is available for QQQ/SPY daily (Yahoo) but not in the
Dukascopy CFD minutes (tick counts only). Every idea uses data only to 31 Dec 2025.

---------------------------------------------------------------------------------------------------------------------

## Summary table

| # | Idea | Bars / hold | Trades/yr (est.) | Avg move vs 1.12 pt cost | Closest past lab test | Score |
|---|------|-------------|------------------|--------------------------|-----------------------|-------|
| P1 | Noise-area momentum only on "trend-prone" days (NR4/triangle, low RSI(5), high VXN) | 1-5m signals at :00/:30 / intraday | 60-110 days | 2x the unconditional edge (22 vs 12 bp) | Noise-area near-miss (failed p1 + MNQ cost) | **4** |
| P2 | Noise-area + "fast alpha" pullback entry (wait for a counter-streak) | 5m / intraday | 150-200 days | saves part of entry slippage; edge +~2%/yr in source | Noise-area near-miss | 3 |
| P3 | VIX term-structure (VIX/VIX3M) gated close-location dip | daily close / 1-5 days | 10-20 | large (40-100 bp) | Vol filter on the dip (F1/F2 used VIX level/stretch, not the curve) | **4** |
| P4 | VIX-reversal confirmed dip (CVR3 / Connors VIX RSI / Concretum VIX burst + scale-in) | daily close / 1-5 days | 6-15 | large (50-130 bp) | Vol filter F2 (stretch only, no reversal candle) | 3 |
| P5 | Lower band + IBS (Quantitativo "2.11 Sharpe") with VXN option | daily close / 1-5 days | 12-25 | large (50-80 bp) | Rubber band (no IBS), IBS (no band) | 3 |
| P6 | Volume-confirmed dip (high-volume weak close, QQQ volume) | daily close / 1-5 days | 10-20 | large | IBS, MFI(2) (MFI uses volume, no relative-volume test) | 3 |
| P7 | Opening-gap fade under stress / gap-and-go in calm (RTH gap, VXN change) | 1-5m / 30-120 min | 25-60 | 10-30 bp; cost-fragile in 2013-15 | Oops, gap fade to prior close (both daily); not intraday | 3 |
| P8 | Raschke Momentum Pinball (daily LBR/RSI + first-hour breakout) | daily + 60m / same day to next morning | 30-50 | 30-60 bp | none direct (dip family + ORB family both tested apart) | 2 |
| P9 | Long-gamma intraday fade (mirror of the noise area when RSI(5) is high and VXN is low) | 5-30m / intraday | 40-70 | 10-20 bp; cost-fragile | Noise-area (opposite side) | 2 |
| P10 | 1-hour %b / RSI(2) pullback inside a daily uptrend, VXN stretch gate | 60m / hours to 3 days | 20-40 | 30-60 bp | Chew 50 EMA / Hoffman IRB (trend pullbacks, different trigger) | 2 |
| P11 | Raschke 80-20 reclaim with an IBS pre-filter | daily + 1-5m / same day | 15-25 | 30-50 bp | Oops, Turtle Soup (both failed) | 2 |
| P12 | OPEX / quad-witching week as a filter only | calendar filter | - | - | none (round 3 A5 listed, untested) | 1 |
| P13 | NQ-vs-ES spread intraday mean reversion | 5-60m / hours | 50-150 | small; 4 cost legs | strategy_search "pairs" family (failed) | 1 |

Recommended order for round 6 testers: **P3, P1, P4, P5, P6** (the dip family plus the noise area, which the
user liked most), then **P7, P2, P8**. P9-P11 are cheap one-family checks. P12 and P13 are not recommended
(reasons given).

---------------------------------------------------------------------------------------------------------------------

## P1. Noise-area intraday momentum, traded only on "trend-prone" days - score 4

**Source.** Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF
(SPY)", SSRN 4824172 / Swiss Finance Institute RP 24-97, first version May 2024, revised Feb 2025.
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4824172 (full PDF read via
https://www.alexandria.unisg.ch/entities/publication/71ef0a23-34e3-4b37-a8d7-d98285579662 ).
Sample: SPY 1-minute, May 2007 - Apr 2024.

**What the paper itself reports (read in the PDF, sections 4.1, 4.2 and 4.5, which most readers skip):**
- Unconditional: 2,620 days, average 12 bp a day, t = 5.34, Sharpe 1.7 (in-sample, base version).
- **NR4 days** (yesterday's range the smallest of 4): 660 days, **22 bp a day, t = 5.14**, Sharpe 3.2.
  NR7: 367 days, 16 bp, t = 3.07. Triangle (inside two days): 664 days, 14 bp, t = 3.19. Inside day and outside
  day: not significant. Trend day: -2 bp.
- **VIX at the open**: Sharpe rises with VIX, from about 1.5 (all days) to 3.5 when VIX > 40, falling again
  above that (few days).
- **Gamma proxy**: the regression of the day's strategy return on SPY RSI(5) at the prior close gives beta =
  -3.25 bp per RSI point (p = 0.001). Low RSI (market fell recently, dealers likely short gamma) means stronger
  intraday trends. High RSI means weaker ones.
- Same rules on 33 futures (12 equity indices) 2007 - Sep 2024: average Sharpe 0.60; only 2 markets lost.

**Independent / post-publication evidence.** CXO Advisory rates the evidence "Supported" but flags data
snooping (https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/).
Quantified Strategies' write-up does not re-run it and notes that slippage is ignored
(https://quantifiedstrategies.substack.com/p/systematic-intraday-trend-following). The lab's own MNQ test:
near-miss, p1 Sharpe -0.07, p2 1.31, p3 1.13; it failed the p1 screen and real MNQ costs. Gao, Han, Li & Zhou
(JFE 2018) and Li, Sakkas & Urquhart (J. Financial Markets 2022) both find intraday momentum stronger on
high-volatility and news days, so the volatility condition is not specific to this one paper.

**Why it could work, and why conditioning helps the lab's version.** Short-gamma hedgers and leveraged-ETF
rebalancers push in the direction of the day's move (Baltussen et al., JFE 2021). The lab's noise-area version
died in p1, when NQ was about 3,000. At 12 bp a day that is about 3.6 points gross against 1.12-2.4 points of
cost, and the reversal stops add more round trips. Taking only the days where the paper's own split doubles the
edge (about 22 bp, or 6.6 points in 2013) is a cost fix with an external, pre-registered reason. It is not a
filter mined on lab data.

**Exact rules (declare all versions before reading data).**
- Base engine = the lab's existing noise-area code (results/round5/mnq/i1_noise_area), unchanged: 14-day
  average absolute move from the open per minute-of-day, gap-adjusted bands, checks at :00/:30 only, long above
  the upper band, short below the lower band, stop = the band or VWAP (use the lab's VWAP proxy, or band-only
  since there is no real volume), flat at 16:00 NY.
- Day filter D (computed from completed daily bars, NY 09:30-16:00 sessions), one of:
  - D1: yesterday was NR4. D2: yesterday was NR7. D3: yesterday was a "triangle" (high below the highs of the
    2 prior days and low above their lows).
  - D4: NQ RSI(5) at yesterday's close < 50 (gamma proxy; also try < 40).
  - D5: VXN at the prior close > its 252-day median (VIX before VXN exists, as the lab's F1).
  - D6: D1 or D3 (any compression) AND D4.
  - D0: no filter (the control, which is the lab's known near-miss).
- Sizing: 1 contract; also the paper's volatility-target sizing as a declared version (round to whole MNQ).
- Exit grid (the user's standing request): band stop vs band-or-VWAP stop; optional fixed target of
  1.5/2/3 x the 14-day average 30-minute move; time exit 16:00 or 15:45.
- Versions: 7 day filters x 2 stops x 4 target settings = 56, plus MES on the same picks.

**Hold / count.** Intraday, 1-3 trades on an active day. NR4 occurs on about 25% of days, triangle on about
25%, D4 on about 40%: 60-110 trading days a year per filter.
**Average move vs cost.** About 22 bp a day (source) is 6.6 points in 2013 and 45 points in 2025, against
1.12-2.4 points per round trip. The unconditional base clears costs only after about 2017.
**Overlap.** Same engine as the noise-area near-miss. The difference is the day filter (new), with its reason
taken from the source paper. Report the trades each filter removes (CLAUDE.md item 6). Luck test: the slot
shuffle plus a "random day filter with the same hit rate" placebo. That placebo is the key check here.
**User fit.** High. They called the noise area "very good to use". MES is required (the near-miss failed on S&P).
**Score 4** (strong in-paper split statistics, a solid mechanism and a cost problem that the split directly
addresses; still in-sample on SPY).

---------------------------------------------------------------------------------------------------------------------

## P2. Noise-area momentum with a "fast alpha" pullback entry - score 3

**Source.** Pagani & Zarattini (Concretum Research), "QuanTip: Improving Performance with Fast Alphas; A Tactical
Overlay for Intraday Trend Trading", SSRN 6391638, Feb 2026.
https://concretumgroup.com/quantip-improving-performance-with-fast-alphas-a-tactical-overlay-for-intraday-trend-trading/
Sample: SPY 5-minute, 2007-2026.
**Reported result.** A streak-based 5-minute mean-reversion signal has a gross CAGR of 31.9% and Sharpe > 2
standalone, but loses money after costs (too many trades). Used only to time the entries and exits of their
intraday trend model (the noise-area family), it raised net CAGR by about 2 percentage points and Sharpe from
0.87 to 0.99. **(vendor note; the exact streak rule is in the paywalled PDF, not read.)**
**Post-publication evidence.** None yet (Feb 2026).

**Why it could work.** Very short-term index returns mean-revert (bid-ask bounce, long-gamma dealers;
Adams et al., summarised at https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/, find that
dealer gamma predicts E-mini order-flow reversal that fades within about an hour). Buying the trend signal on a
small counter-move instead of at the breakout price gives a better average fill and tighter real risk to the band
stop, without changing which days are traded.

**Exact rules (lab version; the streak rule is our own declared reading of "streak-based").**
- Signal: noise-area long/short at :00/:30 as in P1 (base D0, plus the P1 pick if P1 is run first).
- Entry: after the signal, do NOT enter at once. Wait until N consecutive 5-minute bars close against the signal
  (N in {1, 2, 3}), then enter at the close of the bar that completes the streak, or at a limit at the signal
  price minus k x (14-day average 5-minute range), k in {0.5, 1}, filled only if traded THROUGH.
- If no pullback comes within W minutes (W in {30, 60}): version A skip; version B enter at market at W.
- Exits: unchanged from the base (band/VWAP stop, 16:00). Exit overlay (declared version): when in profit, exit
  on N up-streak bars (longs) instead of waiting for the stop.
- Versions: 3 N x 2 entry types x 2 W x 2 no-fill rules x 2 exit overlays = 48.

**Hold / count.** Intraday. About 150-200 signal days a year; fewer fills under the "skip" rule.
**Average move vs cost.** It does not add trades. It moves the entry about 0.5-1 average 5-minute ranges in our
favour (about 3-8 points on NQ in 2013), which is the same size as the cost that killed the near-miss.
**Overlap.** Same signal as the noise-area near-miss. The new part is the execution. Report the skipped signals
(winners vs losers), as for a filter.
**Score 3** (sound, cheap to test, but a vendor note with a hidden rule and a modest effect).

---------------------------------------------------------------------------------------------------------------------

## P3. VIX term-structure gated dip buy (fear curve inverted + close near the low) - score 4

**Sources.**
- Fassas & Hourvouliades, "VIX Futures as a Market Timing Indicator", J. Risk & Financial Management 12(3):113,
  2019. https://www.mdpi.com/1911-8074/12/3/113 . Sample: Jan 2010 - Dec 2017, daily. When the VIX futures curve
  slope is negative (backwardation), next-day and next-week S&P 500 returns are significantly higher (1-day
  coefficient -0.169, 1-week -0.508, both p < 0.01). Positive slopes have no significant effect. The lowest-slope
  bucket has positive returns at every horizon. No trading rule was tested.
- Johnson, "Risk Premia and the VIX Term Structure", JFQA 2017 (the slope predicts equity and variance returns).
  https://www.bauer.uh.edu/departments/finance/documents/seminars/Johnson_020712.pdf **(abstract only)**.
- Practitioner support for VIX conditioning of dip buys on ES since 1997: RSI(2) profit factor 2.15 -> 2.99 and
  worst drawdown $19.4k -> $10.1k with a VIX filter (https://algotr.substack.com/p/this-simple-mean-reversion-strategy;
  vendor, the filter's rule is hidden).
- Lab: "Volatility filter on the dip signal" near-miss, Sharpe 1.24/1.57/1.94, $2,048/yr, shuffle p 0.20. The
  user's favourite ("very, very good").

**Why it works.** Backwardation means short-dated insurance is priced above 3-month insurance. Hedgers are paying
up right now and dealers and vol sellers are capacity-constrained. Liquidity providers who buy index futures
then are paid a premium that decays as the curve normalises (variance risk premium; Nagel 2012, "Evaporating
liquidity"). It is a more direct measure of acute stress than the VIX level (F1) or the VIX-over-SMA(10) stretch
(F2) that the lab used, and it is stable across decades (it is a ratio, not a level).

**Exact rules.**
- Data: VIX and VIX3M daily closes (CBOE). For NQ, also VXN / VIX3M as a version. TS = VIX / VIX3M at the
  signal-day close (both indices print at 16:15 ET; use the 16:00 snapshot or the prior-day value to stay
  honest; the main version uses the PRIOR day's TS plus today's VIX close-vs-open if available).
- Entry (long only), at the 16:00 NY close of NQ/ES:
  - Gate G: TS >= g, g in {0.95, 1.00, 1.05} (contango normally ~0.85-0.90).
  - Trigger T (one of): T1 IBS < 0.25; T2 IBS < 0.35 and close < prior close; T3 RSI(2) < 15.
  - Optional trend filter (version): close > SMA(200) vs off. The source rationale says off (backwardation
    mostly happens below the 200-day).
- Exits (grid): E1 close > prior day's high; E2 IBS > 0.8; E3 TS falls back below 0.92 ("curve normalised");
  E4 first close above the 5-day SMA; each with a time cap of 3/5/10 days and the lab's wide emergency stop k = 6
  ATR (no tight stops on mean reversion: Kaminski & Lo 2014, MEMORY pattern).
- Versions: 3 g x 3 T x 2 trend x 4 exits x 3 caps = 216 (log all in TRIALS.csv).
- Report: trades the gate removes (IBS dips in contango vs backwardation), and the overlap with F1/F2 trades.

**Hold / count.** 1-5 days. TS >= 1 occurs on about 10-15% of days, clustered in sell-offs; with T1 about
8-15 trades a year (more with g = 0.95). Few trades, so use pooled NQ+ES for the luck tests, as in round 3 D1.
**Average move vs cost.** IBS dip trades in stress average 0.5-1.0% (15-30 points on NQ in 2013), far above cost.
**Main risk.** It buys into crashes (2020, 2022). The emergency stop and a 1-contract cap matter. Report the
worst month and the worst drop in dollars.
**Overlap.** Close to the lab's vol filter (F1 VIX above median, F2 VIX stretch). The new variable is the curve
shape, and the new exit is curve normalisation. That is a real variation, not a re-run.
**User fit.** Highest: their favourite family with a different fear gauge.
**Score 4** (peer-reviewed predictor at the right horizon, a clear "who pays", and the lab's own family already
works; risk is few trades).

---------------------------------------------------------------------------------------------------------------------

## P4. VIX-reversal confirmed dip: buy when fear is stretched AND starts to turn - score 3

**Sources.**
- Connors & Alvarez, *Short Term Trading Strategies That Work* (2009), "VIX RSI": SPY > SMA(200); VIX RSI(2) > 90;
  today's VIX open > yesterday's VIX close; SPY RSI(2) < 30 -> buy; exit SPY RSI(2) > 65. Summary of the rules and
  an independent run: https://turingtrader-com.web.app/portfolios/connors-vix-rsi . The independent run finds a
  smooth curve but low returns, low exposure, and tail risk the same as SPY. A vendor claims a 79% win rate on 92
  trades (unverified).
- Connors & Landry "CVR3" (StockCharts ChartSchool):
  https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing .
  Buy when VIX's whole bar is above its 10-day MA, VIX closes >= 10% above it, and VIX closes below its open
  (fear fading intraday). Exit when VIX trades below the prior day's 10-day MA, or after 2-4 days. No statistics.
- Concretum Research, "A Profitable Strategy for Short-Term Traders - How to use VIX Index for Mean-Reverting SPY
  Opportunities", 25 Jun 2026 (https://concretumgroup.substack.com/p/a-profitable-strategy-for-short-term ;
  **vendor, paywalled**). SPY 2007 - Jun 2026: a VIX "volatility burst" signal, scaling in while weakness
  persists, an exit on the rebound, MOC execution. 10.8% CAGR net of fees while in the market only 14% of days.

**Why it works.** The same variance-risk-premium payer as P3. The confirmation adds timing: buying when VIX is
stretched but has stopped rising today (VIX closes below its open, or the index closes off its low) avoids the
first leg of a cascade. That is the lab's "where the bar closes matters more than the pattern" pattern, applied
to the fear gauge.

**Exact rules (lab version; acts at the 16:00 NY close, 07:00-08:00 Sydney in NY winter).**
- Stretch S (prior-close-honest, VIX or VXN): S1 VIX close >= 1.10 x SMA(10) and VIX low > SMA(10) (CVR3); S2
  VIX RSI(2) > 90 (Connors); S3 VIX close >= 1.25 x its lowest close of 20 days ("burst", our reading of
  Concretum).
- Turn R: R1 VIX close < VIX open today; R2 none (control, which is the lab's F2 family); R3 NQ IBS > 0.5 today
  (bounce off the low). R1/R3 use the 16:00 snapshot of VIX (VIX prints until 16:15; use the 15:59 value, or
  use yesterday's VIX for R1 to be safe; declare both).
- Index condition: NQ/ES RSI(2) < 30, or IBS < 0.3 (two versions).
- Scale-in (version): add a second contract at the next close if it is lower than the entry (max 2), the Concretum
  idea. The lab's TPS scale-in failed before (RSI-25/TPS), so this is a declared version only, not the main one.
- Exits: X1 RSI(2) > 65; X2 close > prior high; X3 VIX < SMA(10) intraday proxy (VIX close < SMA(10)); time cap
  3/5 days; emergency stop 6 ATR.
- Versions: 3 S x 3 R x 2 index x 2 scale x 3 exits x 2 caps = 216.

**Hold / count.** 1-5 days; about 6-15 trades a year (S2+R1 fewer, S3 more). Pool NQ+ES.
**Average move vs cost.** VIX RSI trades historically average about +1% (30 points in 2013). Cost is negligible.
**Overlap.** F2 (VIX stretch) in round 3 = S1/S3 without the turn condition. R2 reproduces it as the control.
Report the trades the turn removes.
**Score 3** (book rules, a vendor's 2026 update, a consistent mechanism; small samples, so luck tests will be
weak; the user would keep it even if only the luck test fails).

---------------------------------------------------------------------------------------------------------------------

## P5. Lower band + IBS (Quantitativo's "mean reversion with 2.11 Sharpe") with a VXN option - score 3

**Source.** Quantitativo (Carlos, 2024) as summarised and re-implemented by others:
https://ayratmurtazin.beehiiv.com/p/a-mean-reversion-strategy-with-2-11-sharpe ;
QuantConnect replication thread https://www.quantconnect.com/forum/discussion/17868/strategy-mean-reversion/ .
Rules: 25-day mean of (High - Low); lower band = 10-day highest high - 2.5 x that mean; buy at the close when the
close < the lower band AND IBS < 0.3; sell when the close > yesterday's high. Original claim: QQQ/SPY 1999-2024
Sharpe 2.11, 13% a year.
**Independent evidence.** Replications came in well below the claim: a blogger got Sharpe 1.39, 7.1% a year
(1993-2024); one QuantConnect run from 2000 got Sharpe 0.36 with a 35.6% drop. The author's reply (21-day mean,
IBS 0.25 gives Sharpe 1.96) shows sensitivity to the settings, a warning sign. The lab's rubber band (same band
with 5-day settings, no IBS) was positive in every period (0.47/0.65/1.14) but below holding the index.

**Why it works.** The band (price far below the recent high, scaled by recent range) says "an outsized short-term
drop"; IBS < 0.3 says the selling lasted into the close (MOC imbalances, forced sellers). Two independent dip
measures agreeing keeps the trades that the near-miss IBS rule and the band each like.

**Exact rules.**
- Signal at the 16:00 NY close (NQ/ES built from the NY session, as the IBS template does): close < HH(n_h) -
  m x MEAN(H-L, n_r) AND IBS < theta.
- Grid: n_h {5, 10}; n_r {20, 25}; m {2.0, 2.5, 3.0}; theta {0.25, 0.3}; optional VXN gate {off, VXN > SMA(10)
  x 1.05}.
- Exit: close > prior high (source); also IBS > 0.8; cap 5/10 days; emergency stop 6 ATR.
- Versions: 2 x 2 x 3 x 2 x 2 x 2 exits x 2 caps = 192. Robust neighbour score picks on p1.
- Report: trades the IBS condition removes from the plain band rule (it is the rubber band's missing piece).

**Hold / count.** 1-5 days, about 12-25 trades a year.
**Average move vs cost.** About 0.5-0.8% a trade in the replications (15-25 points in 2013).
**Overlap.** Rubber band (band only, failed vs buy-and-hold) and IBS (near-miss). The new part is the
conjunction plus a 25-day range scale. Note to testers: "beats holding" is a hard bar for any long-only dip rule.
Present it as part of a dip portfolio, as the round-4 notes do.
**Score 3.**

---------------------------------------------------------------------------------------------------------------------

## P6. Volume-confirmed dip: a weak close on unusually high volume - score 3

**Sources.**
- Campbell, Grossman & Wang, "Trading Volume and Serial Correlation in Stock Returns", QJE 108(4) 1993.
  https://dash.harvard.edu/bitstream/1/3128710/2/campbell_trading.pdf . For **stock indices** and large stocks,
  daily return autocorrelation falls with volume: a price fall on a high-volume day is more likely to be followed
  by a rebound than a fall on a quiet day (liquidity traders pay market makers). This is peer-reviewed, at the
  index level, and the reason is stated.
- Pagonidis (2013 NAAIM paper on IBS) found the IBS effect stronger on high-range / high-volume days (round 3
  scout_papers A2, Part D4; mixed later evidence).
- Lab: QQQ 2-day MFI below 10, near-miss, $2,073/yr; the user said "pretty good, but loses a lot when it loses".
  The IBS near-miss is the lab's best dip rule.

**Why it works.** A high-volume down close is the footprint of non-informational selling (redemptions,
deleveraging, rebalancing). The rebound is the price of immediacy. Low-volume dips are more often the start of
information-driven moves, and those are the dips that hurt MFI.

**Exact rules.**
- Volume: QQQ (for NQ) and SPY (for ES) daily share volume, Yahoo. Relative volume RV = today's volume / the
  average of the PRIOR 20 days (the signal uses today's full volume, known at the close; in Pine use the chart
  symbol's volume, or request QQQ daily volume).
- Entry at the 16:00 close: down day (close < prior close) AND IBS < theta (0.2 / 0.3) AND RV >= r (1.2 / 1.5 /
  2.0). Version M: MFI(2) < 10 AND RV >= r (MFI plus the volume confirmation).
- Optional gate: VXN > SMA(10) x 1.05 (round 3 F2) as a declared version.
- Exits: close > prior high; IBS > 0.8; cap 3/5/10; emergency stop 6 ATR. Version with **vol-scaled size** (risk a
  fixed $ per trade at 2 x ATR) to answer the user's "loses a lot when it loses" on MFI.
- Opposite check (CLAUDE.md item 6): the same rule with RV < 0.8 (quiet dips) must do worse, or the volume story
  is not supported.
- Versions: 2 theta x 3 r x 2 (IBS/MFI) x 2 gate x 3 exits x 3 caps = 216.

**Hold / count.** 1-5 days, about 10-20 trades a year.
**Average move vs cost.** Large (0.5%+ a trade).
**Overlap.** IBS / MFI near-misses. The new part is relative volume as the selector, with a quiet-dip control
that the lab has never run.
**Score 3** (classic peer-reviewed mechanism, old evidence, never tested as a futures rule).

---------------------------------------------------------------------------------------------------------------------

## P7. Opening-gap fade under stress, gap-and-go in calm (intraday) - score 3

**Sources (they disagree, which is why both sides are declared).**
- Iwanaga & Sakemoto, "Intraday time series reversal" (working paper, 26 Nov 2025; copy at
  https://studylib.net/doc/28584823/5807282 **(abstract/intro only, site rate-limited)**): for U.S. indices the
  overnight return predicts a **reversal in the first half hour**; stronger in market stress; profitable for U.S.
  indices, not international ones.
- Grant, Wolf & Yu, "Intraday price reversals in the US stock index futures market: A 15-year study", J. Banking
  & Finance 29(5) 2005, https://ideas.repec.org/a/eee/jbfina/v29y2005i5p1311-1327.html : S&P futures 1987-2002,
  highly significant intraday reversals after large opening moves (stronger after up-opens), but much weaker after
  bid-ask costs **(abstract only)**.
- Salotra, Katikireddy, Anumolu & Pinsky, Risks 14(4):84, 2026, https://www.mdpi.com/2227-9091/14/4/84/htm : SPY
  1999-2025, "long overnight, daytime reversal of the overnight move" is profitable up to about 4.5 bp a trade.
- Against: Plastun, Sibande, Gupta & Wohar, N. Am. J. Econ & Finance 2020 (1928-2018 DJI/S&P/Nasdaq): on gap days
  prices tend to move in the gap's direction, and gaps are not usually filled
  (https://repository.up.ac.za/server/api/core/bitstreams/f829a6c1-5762-48b1-89eb-a1ef54125843/content).
- Round 3 scout B2 (CO-OC reversal with an overnight VIX jump) was listed but never tested (not in TRIALS.csv).

**Why it could work.** Overnight moves are made by thin liquidity and (per Lou, Polk & Skouras) a different
clientele. At the open, institutions provide liquidity against an overreaction, more so when fear has jumped
overnight (dealer inventory, VRP). In calm markets a gap in the trend's direction is information and tends to run
(Plastun). The volatility state decides which effect wins. That is the testable claim.

**Exact rules (NQ/ES, 1-5 minute bars, NY time; flat by the exit time).**
- Gap G = (09:30 open - prior 16:00 close) / ATR(14, daily NY sessions). Needs |G| >= g, g in {0.25, 0.5, 0.75}.
- Stress state: VXN (VIX) at 09:30, or the prior close if not available honestly, vs the prior 16:00 VXN:
  "stress" if up >= 5% (or VXN > its 20-day 80th percentile, as a version); "calm" otherwise.
- FADE (stress days): at the 09:35 close (or the 10:00 close: version), enter against the gap if price has not
  already filled more than half of it. Target T = the prior 16:00 close (full fill) or half the gap (version),
  filled only if traded THROUGH (also report touch-only). Stop = the opening-range extreme beyond the gap
  (09:30-09:35 high for a gap-up fade) + 0.1 ATR, or 1 x the gap distance beyond entry (version). Time exit
  10:30 / 12:00 / 16:00.
- GO (calm days, gap in the direction of close vs SMA(50)): enter with the gap at the 09:45 close if the first
  15 minutes closed beyond the open in the gap direction; stop = the 09:30-09:45 opposite extreme; exit at 16:00
  or an R target 1.5/2/3.
- Versions: 3 g x 2 stress defs x (fade: 2 entry times x 2 targets x 2 stops x 3 time exits = 24) plus (go:
  3 targets x 2 exits = 6) = 180.

**Hold / count.** 30 minutes to the close. |G| >= 0.5 on about 20-25% of days; the stress or calm split leaves
about 25-60 trades a year per side.
**Average move vs cost.** A 0.5 ATR gap is about 0.6-0.8% of the index; a half-fill target is 0.3-0.4%, which is
10-12 points in 2013 against 1.12-2.4 points of cost. Workable, but the stop size matters: report R.
**Overlap.** "Oops" (gap beyond yesterday's extreme, daily, failed) and "gap fade to yesterday's close"
(daily). This version is intraday, conditioned on overnight fear, and also runs the opposite (go) side. The
user is asleep at 09:30 NY, so it needs automation (Pine strategy alert); say so on the card.
**Score 3** (several independent sources on index reversal at the open; conflicting momentum evidence; costs
bite in the early years).

---------------------------------------------------------------------------------------------------------------------

## P8. Raschke Momentum Pinball: daily oversold/overbought + first-hour breakout - score 2

**Source.** Raschke & Connors, *Street Smarts* (1995). Rules confirmed at
https://www.whselfinvest.de/en-de/trading-platform/free-trading-strategies/tradingsystem/48-momentum-pinball-trading-indicator-raschke-linda-connors-larry
and https://www.mql5.com/en/articles/2825 . LBR/RSI = RSI(3) of the 1-day change (some say the 2-day change).
Close < 30 -> next day place a buy stop above the first hour's high, stop at the first hour's low; > 70 ->
mirror. A losing trade is closed the same day; a winner may be held overnight and closed the next morning; never a
second night. **No published backtest found**, and no independent test (one tiny losing user test on ES, 7
trades).

**Why it could work, and why it is here.** It joins the two families the user kept: buy short-term weakness
(their #1 IBS, MFI, RSI(2)) but only when the next day's first hour shows buyers taking over (intraday momentum
from the open, the noise-area spirit). The first-hour stop gives a defined, small-ish risk, which the plain dip
rules lack.

**Exact rules.**
- Daily (NY session bars): P = RSI(3) of (close - prior close); version with the 2-day change. Long setup P < 30
  (also 20); short setup P > 70 (also 80); trend filter version: longs only above SMA(200), shorts only below.
- Next day: range R = 09:30-10:30 high/low (version 09:30-10:00). Buy stop at R high + 1 tick, valid until 15:30;
  stop at R low. Optional ATR filter: skip if the R range > 0.8 x ATR(14) (risk cap).
- Exit grid: (a) 16:00 if the trade is losing, else next day 10:00 / next day 16:00; (b) target 1/1.5/2 x R range;
  (c) always 16:00 same day.
- Versions: 2 oscillator x 2 thresholds x 2 trend x 2 range windows x 2 ATR filters x 5 exits = 160.

**Hold / count.** Same day to the next morning. Setups on about 15-20% of days each side, fills about half: about
30-50 trades a year.
**Average move vs cost.** The first-hour range is about 0.5-0.8% of NQ (15-25 points in 2013); the risk is about
that size, the cost about 5-10% of R. Acceptable.
**Overlap.** Dip family (daily) and opening-range breakout (CE50, ORB5, first-hour break: failed as standalone).
The combination is new to the lab.
**Score 2** (famous rules, zero published statistics; worth one honest family because it fits the user so well).

---------------------------------------------------------------------------------------------------------------------

## P9. Long-gamma intraday fade (the mirror of the noise area) - score 2

**Sources.** Zarattini et al. (P1) find intraday momentum weaker when RSI(5) is high (dealers likely long gamma;
beta -3.25, p = 0.001). Adams et al. (0DTE paper, summarised by Quantpedia, Feb 2026,
https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/) find higher dealer net gamma predicts
lower intraday volatility and reversal in E-mini order flow, fading after about an hour. Practitioner reports
(Bloomberg 2023 "reversal-ridden market"; https://www.risk.net/markets/7960641/traders-dredge-0dte-data-for-intraday-gamma-insights)
say the same. Bot A's addendum (2026-12-14): the late-day momentum loss in p3 fits a reversal regime.
**Caution.** The 0DTE part exists only after 2022, so the lab cannot pick it on p1. That is why the rule below
uses only the long-history RSI/VIX proxy, which exists in p1.

**Why it could work.** When dealers are long gamma they sell rallies and buy dips to stay hedged, so excursions
beyond the noise band fail more often.

**Exact rules.**
- Regime: NQ RSI(5) at the prior close > 60 (also > 70) AND VXN at the prior close < its 252-day median.
- Signal: at :00/:30 checks between 10:00 and 14:30, if price is beyond the noise-area band (P1 engine), FADE it:
  short above the upper band, long below the lower band.
- Target: back to the day's open, or the band midpoint (two versions), traded through; stop = 1 x the 14-day
  average 30-minute range beyond entry, or the day's extreme + 0.1 ATR; exit 16:00 latest.
- Versions: 2 RSI x 2 VXN gates x 2 targets x 2 stops x 2 time windows = 32.

**Hold / count.** 30 minutes to a few hours; about 40-70 trades a year.
**Average move vs cost.** About 10-20 bp per trade (3-6 points in 2013) against a 1.12-2.4 point cost:
cost-fragile in p1, as the lab's limit fades of yesterday's high/low were.
**Overlap.** Noise area (opposite trade); "fade yesterday's high/low" (failed, a different level).
**Score 2** (logical mirror with in-paper support, but the main 0DTE evidence is post-2022 and the per-trade edge
is small).

---------------------------------------------------------------------------------------------------------------------

## P10. 1-hour Bollinger %b / RSI(2) pullback inside a daily uptrend, with a VXN stretch gate - score 2

**Sources.** Connors' %b strategy (*High Probability ETF Trading*, 2009): close > SMA(200), %b(20,2) < 0.2 for 3
days in a row, buy the close, exit %b > 0.8. Quantified Strategies says it is "very good in QQQ and SPY but very
few fills" and that they could not fully replicate it
(https://quantifiedstrategies.substack.com/p/larry-connors-b-strategy-bollinger-eb7). Intraday RSI(2) tests on ES/NQ
30m bars are small and self-reported (https://www.mql5.com/en/articles/17636 ; TradesViz shares). There is **no
peer-reviewed intraday evidence**; Kaminski & Lo (2014) support time exits over tight stops for mean reversion.

**Why it is here.** The user liked 1-hour pullbacks (EMA 34/55/200 "worked well on 1-hour", Chew 50 EMA
"better on smaller timeframes", Hoffman IRB 30m). This takes the daily %b idea down to the 1-hour chart and keeps
the daily trend and fear conditions that worked in the dip family, so it is a combination rather than a
one-indicator rule.

**Exact rules.**
- Daily filter (completed daily bars): close > SMA(200) AND close > SMA(50).
- 1-hour trigger (NY-session 60m bars, or 23-hour bars as a version): %b(20,2) < 0 (close below the lower band),
  or RSI(2) < 10, on 1 bar (also: 2 bars in a row).
- Optional gate: VXN prior close > SMA(10) x 1.05.
- Entry at the trigger bar's close. Exit: %b > 0.5 (middle band), or close > the prior 1-hour high; time cap
  8/16/24 1-hour bars; emergency stop 3/6 x the 1-hour ATR(14).
- Versions: 2 triggers x 2 streak lengths x 2 gates x 2 exits x 3 caps x 2 stops = 96.

**Hold / count.** Hours to 3 days; about 20-40 trades a year.
**Average move vs cost.** 1-hour band moves are about 0.4-0.8% (12-25 points in 2013).
**Overlap.** Chew 50 EMA / IRB (trend pullbacks with price-pattern triggers). The trigger here is an oscillator
with a daily trend and fear gate. Different enough to test once.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## P11. Raschke 80-20 reclaim with an IBS pre-filter - score 2

**Source.** Raschke & Connors, *Street Smarts* (1995), "80-20s": yesterday opened in the top 20% of its range and
closed in the bottom 20%; today trades 5-15 ticks below yesterday's low, then a buy stop at yesterday's low; stop
at today's low; trail; usually closed the same day. **No independent test found.**
**Why.** The prior day is a strong IBS < 0.2 down bar (the lab's best dip signal), and the reclaim of yesterday's
low shows trapped sellers covering (a sweep-and-reclaim, where the lab found "the sweep helped a little").
**Exact rules.** Daily NY bars: prior-day open location >= 0.8 AND IBS <= 0.2 (also 0.25); today, after 09:30,
price trades below the prior low by >= 0.05 x ATR(14), then the buy stop at the prior low + 1 tick fills before
14:00. Stop = today's low so far - 1 tick (also: 0.5 ATR). Exits: 16:00; 1.5R/2R target; or hold to the next
day's close if IBS > 0.5 at 16:00. Mirror short as a separate family. Versions about 48.
**Hold / count.** Same day; about 15-25 trades a year.
**Overlap.** Strong: Oops and Turtle Soup (both failed the old-years gate). The difference is the IBS-plus-open
pre-filter. Run it only if the testers have spare capacity, and run the 1993-2012 Yahoo gate first.
**Score 2.**

---------------------------------------------------------------------------------------------------------------------

## P12. OPEX / quad-witching week - score 1 (filter only, not recommended as a strategy)

**Evidence.** It has flipped over time. Quantified Strategies finds OPEX week historically above average but
deteriorating in the last four years
(https://quantifiedstrategies.substack.com/p/the-options-expiration-week-effect-aa2). ChartingLens (1990-2026)
finds that in the 2020s OPEX week became the weak week and the week after became one of the best (+0.53%), and
calls it "mostly a normal week" (https://chartinglens.com/blog/options-expiration-week-stock-returns). Yahoo
Finance reports triple-witching weeks since 2021 averaging -0.29%, with 39% up. Garcia-Ares & Muravyev (2025)
place the anomaly in option returns, not index returns.
**Use.** At most a declared filter version inside P3-P6 ("skip entries in quad-witching week"), with the trades
it removes reported. Not worth its own family: the sign changes between decades, the classic sign of noise.

---------------------------------------------------------------------------------------------------------------------

## P13. NQ vs ES spread mean reversion intraday - score 1 (not recommended)

**Evidence.** No published futures backtest was found. QuantConnect has code-only ES/NQ z-score pairs (no
statistics); a NexusFi forum claims the intraday NQ-ES percentage gap rarely exceeds about 1% (anecdote);
QuantStart's SPY/IWM intraday pairs tutorial warns of look-ahead in the hedge ratio. The lab's strategy_search
"pairs" family already failed.
**Why not.** Four cost legs per round trip (MNQ + MES each side), a spread whose typical intraday z = 2 move is
about 0.3-0.5% of one leg, and a structural tech-beta trend in the ratio (NQ/ES rose for most of 2013-2025), which
punishes fading. If the lab ever runs it: 15m bars, z of log(NQ) - beta x log(ES) on a 5-day rolling window,
entry |z| > 2.5, exit z = 0 or 16:00, beta from the prior 60 days only, MNQ:MES dollar-neutral (about 1:2-3).

---------------------------------------------------------------------------------------------------------------------

## Looked at and NOT recommended (so nobody spends trials on them)

- **Late-day reversal in the 0DTE era.** Real (Adams et al. 2026; practitioner reports), but it exists only after
  2022. It cannot be picked on p1, and fitting it on p2/p3 would be data-mined (Bot A's addendum said the same).
- **Turnaround Tuesday / day-of-week + IBS combos.** Already tested (Turnaround Tuesday + IBS failed p3). The
  round-3 scouts found no strong recent peer-reviewed evidence. Alpha Algo Trading shows a Turnaround Tuesday on
  ES since 1997 (https://algotr.substack.com/p/this-simple-1994-strategy-still-wins), but it is a vendor, with no
  out-of-sample.
- **First-half-hour -> last-half-hour momentum (Gao et al. 2018) with a vol filter.** The lab's round 1 found
  Sharpe about 0 on Nasdaq 2013-21. Adding a filter now would rescue a dead idea. P1 is the better home for the
  volatility condition.
- **Smoothed overnight returns (Lou, Polk & Skouras, "The Day Destroys the Night", FMG DP 961, Jul 2026,
  https://www.fmg.ac.uk/sites/default/files/2026-07/DP961.pdf).** Strong (t = -5.4, OOS Sharpe about 0.7), but it
  forecasts QUARTERLY returns. Too slow for this round's hold limit. At most a slow regime filter for later.
- **Cross-sectional CO-OC reversal (Quant Returns substack, 2007-2025,
  https://quantreturns.substack.com/p/overnight-mean-reversion).** Needs a long/short basket of 6 index futures
  traded exactly at the open. Not a single-MNQ rule.
- **Nasdaq-100 futures intraday momentum or reversal (Yu, Rentzler & Wolf, JOIM 2005,
  https://joim.com/article/nasdaq-100-index-futures-intraday-momentum-or-reversal/).** Old sample (pre-2005),
  abstract only. It adds support to P7 (last night's return mostly reverses) but nothing new to test.
- **VIX ETN strategies (Concretum "The Volatility Edge", SSRN 5316487).** They trade VXX, not index futures.

## Context for the testers (evidence about the family, not new rules)

- **Live, post-publication mean reversion is weaker than backtests.** Price Action Lab's published daily
  SPY/QQQ mean-reversion signals since 27 Jun 2023: +37.4% vs SPY +74.1%, Sharpe 0.78 vs 1.11, 186 trades, 69%
  wins; they said mean reversion was "under stress" in late 2025 (https://priceactionlab.com/Blog/daily-mean-reversion-signals).
  Expect the dip family (P3-P6) to lag holding the index in strong bull years. Judge them on risk-adjusted
  terms and as part of a portfolio, and say so plainly to the user.
- **Fear conditioning keeps showing up as the improver.** The VIX filter on ES RSI(2) (Alpha Algo Trading), VIX
  conditioning of noise-area momentum (Zarattini et al.), the Concretum 2026 VIX-burst note, and the lab's own vol
  filter near-miss all point the same way: the dip and momentum families both pay more when fear is high. That
  makes the fear variable worth testing in several ways (level, stretch, curve, turn). It also makes the
  family-wise luck correction essential, because all of these are cousins.
- **McLean & Pontiff (2016):** expect about a third to a half less after publication. That matters most for the
  2024-2026 vendor claims (P2, P4).

## Sources (all accessed 2026-12-20)

- Zarattini, Aziz, Barbon 2024/25, SSRN 4824172; PDF via https://www.alexandria.unisg.ch/entities/publication/71ef0a23-34e3-4b37-a8d7-d98285579662
- Concretum papers list: https://concretumgroup.com/papers/
- Pagani & Zarattini 2026, SSRN 6391638: https://concretumgroup.com/quantip-improving-performance-with-fast-alphas-a-tactical-overlay-for-intraday-trend-trading/
- Concretum VIX mean reversion note, Jun 2026: https://concretumgroup.substack.com/p/a-profitable-strategy-for-short-term
- CXO on Beat the Market: https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/
- Quantified Strategies on Beat the Market: https://quantifiedstrategies.substack.com/p/systematic-intraday-trend-following
- Fassas & Hourvouliades 2019: https://www.mdpi.com/1911-8074/12/3/113
- Fassas 2012 (CXO review): https://cxoadvisory.com/volatility-effects/change-in-vix-futures-term-structure-as-stock-market-return-predictor
- Connors VIX RSI (TuringTrader): https://turingtrader-com.web.app/portfolios/connors-vix-rsi
- CVR3 (StockCharts): https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing
- Quantitativo lower band + IBS: https://ayratmurtazin.beehiiv.com/p/a-mean-reversion-strategy-with-2-11-sharpe ; https://www.quantconnect.com/forum/discussion/17868/strategy-mean-reversion/
- Campbell, Grossman & Wang 1993: https://dash.harvard.edu/bitstream/1/3128710/2/campbell_trading.pdf
- Iwanaga & Sakemoto 2025: https://studylib.net/doc/28584823/5807282
- Grant, Wolf & Yu 2005: https://ideas.repec.org/a/eee/jbfina/v29y2005i5p1311-1327.html
- Salotra et al. 2026: https://www.mdpi.com/2227-9091/14/4/84/htm
- Plastun et al. 2020: https://repository.up.ac.za/server/api/core/bitstreams/f829a6c1-5762-48b1-89eb-a1ef54125843/content
- Momentum Pinball rules: https://www.whselfinvest.de/en-de/trading-platform/free-trading-strategies/tradingsystem/48-momentum-pinball-trading-indicator-raschke-linda-connors-larry
- Adams et al. 0DTE (Quantpedia): https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/
- Connors %b (Quantified Strategies): https://quantifiedstrategies.substack.com/p/larry-connors-b-strategy-bollinger-eb7
- RSI(2) + VIX filter on ES: https://algotr.substack.com/p/this-simple-mean-reversion-strategy
- OPEX: https://quantifiedstrategies.substack.com/p/the-options-expiration-week-effect-aa2 ; https://chartinglens.com/blog/options-expiration-week-stock-returns
- Price Action Lab live signals: https://priceactionlab.com/Blog/daily-mean-reversion-signals
- Lou, Polk & Skouras 2026: https://www.fmg.ac.uk/sites/default/files/2026-07/DP961.pdf
