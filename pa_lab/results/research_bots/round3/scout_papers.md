# Scout 1 - research papers (round 3, 2026-12-15)

Web research only. No lab market data was read. Every number below is **as published** (in-sample unless said
otherwise). Under the lab rule, expect about 1/3 less after publication; McLean & Pontiff (2016) measured about 26% less
out of sample and 58% less after publication, averaged over 97 anomalies.

Cost yardstick used throughout: one MNQ round trip costs about 1.12 NQ points and one MES round trip about 0.75 ES points.
**In percent this cost changes a lot over the lab window.** 1.12 points is 0.041% at NQ 2,700 (Dec 2012), 0.016% at
NQ 7,000 (2019) and 0.0056% at NQ 20,000 (2025). An idea whose average trade is about 0.05% can look fine in p3 and still
be dead in early p1. Testers should report cost-to-average-trade per period.

Timing for the user: "at the close" below means the 16:00 New York cash close, which is about 07:00-08:00 Sydney, so the
user can act then. CME index futures keep trading until 17:00 ET, so a coder can enter on the 15:59 or 16:00 bar close.

Contents
- Part A: swing / multi-day ideas (8)
- Part B: intraday ideas (2)
- Part C: looked at and not recommended
- Part D: rules that make strategies perform better (with evidence)
- Part E: trading mindset and discipline rules (with evidence)
- Summary table

---------------------------------------------------------------------------------------------------------------------

## Part A - swing / multi-day ideas

### A1. Front-running pension "60/40" rebalancing at month-end (plus the dash-for-cash window)  - score 4

**Source**
- Campbell R. Harvey, Michele Mazzoleni, Alessandro Melone (2025), "The Unintended Consequences of Rebalancing",
  NBER WP 33554 / SSRN 5122748. https://www.nber.org/papers/w33554 ;
  draft PDF: https://www.edhec.edu/sites/default/files/2026-03/Scientific%20paper.%20ssrn-5122748.pdf
- Supporting paper: Etula, Rinne, Suominen, Vaittinen (2020), "Dash for Cash: Monthly Market Impact of Institutional
  Liquidity Needs", Review of Financial Studies 33(1):75-111. https://academic.oup.com/rfs/article/33/1/75/5494694

**Sample and markets.** S&P 500 and 10-year T-note futures, daily, 10 Sep 1997 - 17 Mar 2023. Also checked on
international equity indices, with similar coefficients.

**Reported result**
- A one-standard-deviation rise in the "Calendar" signal lowers next-day S&P 500 returns by about 17 bp. The figure for
  the "Threshold" signal is about 16 bp. Bonds move the other way by 2-4 bp.
- The Calendar effect is concentrated in the **last ~4-5 trading days of the month**. It peaks about 4 days before
  month-end, and funds avoid the very last day.
- The front-running strategy, long S&P / short T-note or the reverse, makes about 10% a year with **Sharpe above 1**, and
  "close to 1" net of costs. Alpha t-stats are above 4.
- Excluding Sep 2008 - Mar 2009 and Mar 2020 gives Sharpe 0.90.
- Skewness is +5.2, so a large share of the profit comes from crisis months.
- The predictability only became significant in the early 2000s. The authors tie that to pension allocations and to the
  2006 target-date-fund legislation.
- **No post-publication evidence yet**: the paper is from 2025.

**Economic reason (who pays us).** Pension funds, target-date funds and balanced funds rebalance back to fixed weights
on a schedule or when a band is hit. Their trades are huge, predictable and price-insensitive. They keep doing it because
policy documents require it, and because some mature funds must raise cash at month-end to pay benefits. Etula et al. add
the settlement point: to have cash on the last day, a fund has to sell equities a settlement cycle earlier. That pushes
prices down just before month-end, and they bounce at the turn of the month.

**Exact rules: equity-only leg for MNQ/MES (the paper trades the stock-bond spread; this is a declared simplification)**
1. Daily data are needed: S&P 500 (or NQ) close, and 10-year T-note futures or an IEF/TLT close. Yahoo daily works for the
   bond leg.
2. Simulate a 60/40 portfolio that is reset to 60/40 at the close of the last business day of each month and drifts with
   returns in between. Calendar signal(t) = equity weight(t) - 60%.
3. **Calendar rule.** In the last 5 trading days of the month ("week 4"), hold position = sign(-Calendar signal):
   - equities outperformed bonds month-to-date: SHORT;
   - bonds outperformed: LONG.

   Enter at the close of day T-5 (5 trading days before month-end) and exit at the close of the last trading day.
4. **Reversal day.** On the first trading day of the new month, the position = sign(Calendar signal measured 4 days
   before month-end). That is the opposite of step 3: the paper's "reversal" leg. Hold close to close.
5. **Threshold rule (optional version, any day).** Simulate 60/40 portfolios that rebalance only when the equity weight
   is more than delta away from 60%, for delta from 0% to 2.5% in small steps. Average their drifts to get the Threshold
   signal. Position = -Threshold / 1.5%, capped at ±1 contract-unit.

   The predictive power peaks around delta = 2 percentage points. The paper averages over 0-2.5% to avoid picking delta.
   The exact step size is in the paper's Appendix B.
6. No stop in the paper. For the lab, report with no stop, and add an optional catastrophe stop at 3x ATR(14) (daily)
   as a declared version.

**Versions to declare**
- (a) Calendar only, week-4 window of 3, 4 or 5 days.
- (b) Calendar plus day-1 reversal.
- (c) Threshold only.
- (d) Average of both, as in the paper.
- (e) "Dash for cash" window shift, from Etula et al. The selling day moves with the settlement cycle:
  - US equities settled T+3 until 5 Sep 2017, T+2 until 28 May 2024, and T+1 since then.
  - Version: go long at the close of day T-(settlement+1) before month-end and hold to day +3.
  - Only report it alongside the turn-of-month result the lab already has. The new part is the settlement-dated entry.
- (f) Magnitude filter: trade only when |Calendar signal| is above its trailing 1-year median. Bigger drift means bigger
  flows.

**Holding time and trades per year.** About 5 days, 12 times a year, plus 12 one-day reversal trades. The Threshold
version trades on any day, with an estimated 20-40 position changes a year.

**Cost sensitivity.** Good. Using the paper's 17 bp/day for a 1-sd signal, a ~5-day week-4 trade should average several
tenths of a percent (estimate). That is many times the 0.005-0.04% cost.

**Overlap with tested work.** The lab tested **unconditional** month-end / turn-of-month. This idea is different:
- the **direction** depends on whether stocks beat bonds that month, so it can be short;
- the window is the last 4-5 days, not the turn itself;
- the equity-minus-bond spread is the paper's version and would need a bond leg the user cannot trade with MNQ alone.

**Score 4/5.** A recent, well-identified flow with a clear payer and a t-stat above 4. It loses a point because there is
no post-publication data yet, the equity-only leg is noisier than the published spread trade, and returns are
crisis-skewed.

---------------------------------------------------------------------------------------------------------------------

### A2. IBS (Internal Bar Strength) next-day mean reversion  - score 3

**Source**
- Alexander Pagonidis (2013/14), "The IBS Effect: Mean Reversion in Equity ETFs" (NAAIM Wagner Award paper, not
  peer-reviewed). Summary with numbers: Jonathan Kinlay, https://jonathankinlay.com/?p=2199
- Post-publication test on country ETFs: Pandey & Joshi (2023), arXiv 2306.12434, https://arxiv.org/abs/2306.12434v1
- Practitioner backtest: QuantifiedStrategies, https://quantifiedstrategies.substack.com/p/the-internal-bar-strength-ibs-indicator

**Sample and markets.** US and international equity-index ETFs from inception (early 1990s) to May 2013.
Pandey & Joshi cover country ETFs 2009-2019.

**Reported result**
- Days with IBS < 0.2 were followed by +0.35% the next day on average; days with IBS > 0.8 by -0.13%.
- The effect is stronger after **high-range** days, and in the US only on **high-volume** days.
- It is stronger in the direction of the 200-day trend, strongest Monday close to Tuesday close and weakest on Fridays.
- Next-day skew after low-IBS days is +0.65.

**Post-publication evidence (mixed)**
- Kinlay found the SPY IBS curve fell below its 95% Monte Carlo band in 2015-16, though still inside the 99% band. He
  called that possibly normal variation.
- His own QQQ test with costs was "distinctly less encouraging", with about 55% walk-forward efficiency.
- Pandey & Joshi (2009-2019, country ETFs) say the effect is still there but lasts only one day.
- QuantifiedStrategies reports SPY 1993-present: 919 trades averaging +0.41%, but long-only in a rising market. That is
  not peer-reviewed.

**Economic reason.** A close near the day's low means sellers pushed into the close: end-of-day liquidation, stop runs,
MOC sell imbalances. The buyer at the close is paid for supplying liquidity. Campbell, Grossman & Wang (1993, QJE) show
that index moves on high volume reverse more, which fits the "volume" condition.

**Exact rules (daily bars; for NQ use the 09:30-16:00 ET cash session for H/L/C, and also declare the full Globex day)**
- IBS = (Close - Low) / (High - Low). If High = Low, skip the day.
- **Long:** at the close, if IBS < 0.2 (versions 0.15 / 0.2 / 0.25), buy at that close. Exit at the next close
  (published: 1 day).
  - Exit versions: first close with IBS > 0.8, or the first close above the prior day's high, with a time stop of 5 days.
- **Short (version):** at the close, if IBS > 0.8 (0.75 / 0.8 / 0.85), sell. Exit at the next close. Pagonidis finds
  shorts work mainly when the 200-day trend is down.
- **Filters from the paper (each a declared version, and report trades removed per CLAUDE.md item 6):**
  - day range > its 20-day average (high-range);
  - volume > its 20-day average (needs futures volume; Dukascopy CFD volume is tick volume, so declare that);
  - close above the 200-day SMA for longs.
- No stop in the published rule. Kaminski & Lo (2014) suggest stops hurt mean reversion (see Part D). Declare a
  catastrophe-only stop at 2x ATR(14) as a version.

**Holding time and trades per year.** 1-3 days. About 40-60 signals a year unfiltered, 20-35 with filters.

**Cost sensitivity.** Excellent if anything is left. The +0.35% average next-day move is about 9x cost at NQ 2,700 and
60x at NQ 20,000.

**Overlap.** The lab tested RSI, dip-in-uptrend, down streaks and short-term reversal. IBS conditions on **where in the
day's range the close sits**, not on close-to-close change. A down day that closes off its lows is not a signal; an up day
closing at its low is. Test whether IBS adds anything beyond the lab's "3 down days" near-miss: report IBS trades that are
also down-streak trades versus those that are not.

**Score 3/5.** A big average trade and a plausible liquidity reason, but the source is not peer-reviewed, there are signs
of decay after 2013, and it is close to ideas already tested.

---------------------------------------------------------------------------------------------------------------------

### A3. Index-level negative serial dependence, MAC(5) contrarian (with volatility conditioning)  - score 3

**Source**
- Guido Baltussen, Sjoerd van Bekkum, Zhi Da (2019), "Indexing and stock market serial dependence around the world",
  Journal of Financial Economics 132(1):26-48. https://www3.nd.edu/~zda/Indexing.pdf
- Conditioning evidence:
  - LeBaron (1992), "Some relations between volatility and serial correlations in stock market returns", Journal of
    Business 65(2). https://ideas.repec.org/a/ucp/jnlbus/v65y1992i2p199-219.html
  - Nagel (2012), "Evaporating Liquidity", RFS 25(7). https://www.nber.org/papers/w17653
  - Campbell, Grossman & Wang (1993), QJE.

**Sample and markets.** 20 major indexes in 15 countries. US data run to about 2016.

**Reported result**
- Index serial dependence switched from positive to **negative** around 2000, and the authors tie the switch to the
  growth of index products (ETFs, futures) and the arbitrage between them and the stocks.
- The trading rule below ("trade against MAC(5)") earns an annualized **Sharpe of 0.67 on the S&P 500 alone after 2 March
  1999**, 0.63 across all indexes, with similar figures for futures and ETFs.
- **Before costs.** The authors warn it needs daily rebalancing and may not survive costs for many investors.
- Supporting evidence on when reversal pays most:
  - LeBaron: autocorrelation is lower or more negative when volatility is high, though not in every later study.
  - Nagel: profits from supplying liquidity rise with the VIX, but this is shown for the cross-section of stocks.
  - Campbell-Grossman-Wang: moves on high volume reverse more.
- No independent post-2016 replication found.

**Economic reason.** Index-product flows (ETF creations and redemptions, futures arbitrage, leveraged and inverse ETF
rebalancing, vol-target funds) push the whole index together. That pressure is temporary, and whoever supplies liquidity
earns the bounce. Index funds keep trading this way because their mandates make them trade regardless of price.

**Exact rules (daily closes)**
- r_t = close-to-close return. Signal at the close of day t: S_t = -(4·r_t + 3·r_{t-1} + 2·r_{t-2} + 1·r_{t-3}).
  This is the paper's MAC(5) position, sign flipped to trade against it.
- **Published form:** hold position proportional to S_t over the next day, rebalancing every close.
- **Discrete version for 1 MNQ:**
  - long 1 if S_t / σ_20 > +k, short 1 if < -k, otherwise flat, where σ_20 is the 20-day standard deviation of daily
    returns;
  - k from {0.5, 1.0, 1.5}, to be picked on p1 only;
  - exit at the next close unless the signal still holds.
- **Volatility-conditioned versions** (the LeBaron / Nagel idea; these are not tested trading rules from a paper):
  - trade only when 20-day realized vol > its 252-day median, or VIX > its 252-day median;
  - trade only when the trailing-252-day MAC(5) of the index is negative (a "reversal regime is on" switch).
- Long-only version: take only the long signals, because the index drifts up.
- No stop. Time stop of 1 day, or 3 days in a version.

**Holding time and trades per year.** About 1 day. The discrete k=1 version is estimated at 60-100 trades a year.

**Cost sensitivity.** Medium. Gross Sharpe 0.67 with daily turnover; the average daily gross return is small.

**Overlap.** Heavy overlap with the tested "short-term reversal", "down streaks" and "dip-in-uptrend". The differences:
- a published, weighted 4-day signal that can also go short;
- the regime switch (trailing MAC negative) and the volatility condition, which are reasons-first filters rather than
  rescues.

If short-term reversal was already tested as close-to-close N-day, rank this below A1/A2.

**Score 3/5.** Strong journal, clear mechanism and a real post-1999 Sharpe, but gross of costs and a near-relative of
ideas already tested.

---------------------------------------------------------------------------------------------------------------------

### A4. Stock returns over the FOMC cycle: hold only in "even weeks"  - score 3

**Source.** Anna Cieslak, Adair Morse, Annette Vissing-Jorgensen (2019), "Stock Returns over the FOMC Cycle", Journal of
Finance 74(5):2201-2248. https://papers.ssrn.com/abstract=2687614 ; PDF:
https://stern.nyu.edu/sites/default/files/assets/documents/cycle_paper_cieslak_morse_vissingjorgensen.pdf
Decay evidence for week 0: Kurov, Wolfe & Gilbert (2021), "The disappearing pre-FOMC announcement drift", Finance
Research Letters 40. https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html

**Sample and markets.** US stocks 1994-2013 (later extended to 2016), plus international markets.

**Reported result**

| FOMC-cycle week | Days (relative to day 0) | Avg 5-day excess return |
|---|---|---|
| week 0 | -1 to +3 | +0.57% |
| week 2 | 9-13 | +0.30% |
| week 4 | 19-23 | +0.42% |
| week 6 | 29-33 | +0.61% |
| week -1 | -6 to -2 | ~0 |
| week 1 | 4-8 | -0.17% |
| week 3 | 14-18 | -0.17% |
| week 5 | 24-28 | -0.12% |

- Day 0 is the scheduled FOMC announcement day (the 2nd day of a two-day meeting); days are trading days.
- Daily returns are 13.6 bp higher in week 0 and 10 bp higher in weeks 2/4/6 than in odd weeks (both at the 1% level).
- Holding only in even weeks: Sharpe 0.92 versus 0.45 for buy-and-hold. One summary gives 11.8% versus 8.3% excess
  return a year (1994-2015).
- **Out of sample:** the authors report the pattern held in 2014-2016, after their first draft.
- **No later replication found.** Week 0 includes the pre-FOMC drift, which Kurov et al. show **weakened a lot after
  2016**. The lab already tested the pre-FOMC drift.

**Economic reason.** The authors link even weeks to the Fed's informal communication: board meetings, leaks, and
fed-funds volatility peaking in even weeks. The "Fed put" news flow lowers the risk premium in bursts. Who loses: anyone
holding hedges or underweight through those weeks. This is a **risk-premium timing** idea, not a transfer from one
identifiable loser, which is weaker.

**Exact rules**
- Calendar: list scheduled FOMC announcement dates. They are known in advance and published by the Fed. Day 0 is the
  announcement day; count trading days from it.
- **Long 1 contract** from the close of day -2 to the close of day +3 (week 0). Then from the close of day 8 to the close
  of day 13 (week 2), close of day 18 to day 23 (week 4), and close of day 28 to day 33 (week 6), but only while day 33
  falls before the next meeting's day -6. Otherwise flat.
- Versions:
  - (a) all even weeks;
  - (b) **weeks 2/4/6 only**, excluding week 0. This is the cleanest test of what is new versus the lab's pre-FOMC test;
  - (c) even weeks long plus odd weeks short;
  - (d) (a) with a 200-day SMA trend filter.
- No stop in the paper. Catastrophe stop 3x ATR(14) daily as a version.

**Holding time and trades per year.** 5-day holds, about 3 per FOMC cycle, so about 24 a year, in the market about 50% of
days.

**Cost sensitivity.** Excellent: about 0.3-0.6% per 5-day hold against at most 0.04% cost.

**Overlap.** Pre-FOMC drift was tested; that is day -1 to day 0 only. Weeks 2/4/6 are not covered by that test.

**Score 3/5.** Top journal, a holdout to 2016, large average trade. It loses points for no independent post-2016 check,
a fading week-0 part, and a mechanism (Fed communication) that may have changed with forward guidance and press
conferences at every meeting since 2019.

---------------------------------------------------------------------------------------------------------------------

### A5. Option-expiration week long / week-after avoid  - score 2

**Source**
- Chris Stivers & Licheng Sun (2013), "Returns and option activity over the option-expiration week for S&P 100 stocks",
  Journal of Banking & Finance 37(11):4226-4240. https://ideas.repec.org/a/eee/jbfina/v37y2013i11p4226-4240.html
- Quantpedia summary: https://quantpedia.com/strategies/option-expiration-week-effect
- Index-level summary: CXO Advisory, https://cxoadvisory.com/calendar-effects/option-expiration-week-stock-return-drill-down

**Sample and markets.** S&P 100 stocks 1996-2008 for the main test, 1988-2010 per Quantpedia. S&P 500 index evidence
covers 1983-2008.

**Reported result**
- High returns in the week ending on the 3rd Friday, especially for stocks with high option open interest. The
  high-option-activity portfolio earns about 68-71 bp more in both halves of the sample.
- Quantpedia's indicative Sharpe is 0.61 for long-only-in-OPEX-week. That is Quantpedia's own estimate, not the paper's.
- For the S&P 500 index, OPEX weeks were high from 1983 to 2008, but not before 1983.
- The week after OPEX averaged -0.03% (large-cap stocks, 1996-2008).
- **Post-publication:**
  - QuantifiedStrategies (SPY 1993-2025): OPEX week about +0.2% per week, not clearly better than an average week, and
    "deteriorated over the last four years". OPEX Friday alone is negative.
  - The week-after-OPEX weakness shows up mainly in blog studies (StockCharts), not peer-reviewed work.

**Economic reason.** Dealer delta-hedge unwinds as options expire, and implied volatility falls through the week
(vanna/charm flows). Option buyers overpay for protection that decays.

**Exact rules (daily)**
- OPEX Friday = the 3rd Friday of the month; use Thursday if Friday is a holiday.
- Long at the close of the Friday before OPEX week (or Monday's open in a version). Exit at the close of OPEX Friday.
- Version (b): additionally short, or stay flat, from the OPEX Friday close to the following Friday close.
- Version (c): quarterly OPEX only (Mar/Jun/Sep/Dec "triple witching").
- No stop.

**Holding time and trades per year.** 5 days, 12 a year.

**Cost sensitivity.** Fine per trade. The problem is the edge, not the cost.

**Overlap.** Nothing tested directly. It is a calendar effect like turn-of-month and Halloween, which the lab tested.

**Score 2/5.** Real paper, but on single stocks. The index-level evidence is weak and reported as fading. Worth one cheap
run, mainly as a week-after-OPEX filter for other ideas.

---------------------------------------------------------------------------------------------------------------------

### A6. Variance risk premium / VIX term structure as a regime filter for long exposure  - score 3 as a filter (2 alone)

**Source**
- Bollerslev, Tauchen & Zhou (2009), "Expected stock returns and variance risk premia", RFS 22(11).
  https://www.federalreserve.gov/pubs/feds/2007/200711/index.html
- Bollerslev, Marrone, Xu & Zhou (2014, JFQA; FEDS 2011-52), international and out of sample through the 2008 crisis.
  https://www.federalreserve.gov/Pubs/feds/2011/201152/201152pap.pdf
- Travis Johnson (2017), "Risk premia and the VIX term structure", JFQA 52(6).
  https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/risk-premia-and-the-vix-term-structure/56572D1F060448571BD8F597C732D9C3
- Practitioner note: Cboe, "Is VIX backwardation necessarily a sign of a future down market?",
  https://www.cboe.com/insights/posts/inside-volatility-trading-is-vix-backwardation-necessarily-a-sign-of-a-future-down-market

**Sample and markets.** BTZ: S&P 500, 1990-2005 (later extended). Johnson: 1996-2013.

**Reported result**
- VRP = (VIX²/12) - realized variance over the past month. It explained more than 15% of the variation in **quarterly**
  S&P 500 returns (1990-2005); a high VRP predicts higher returns.
- The predictability is strongest at **2-4 month** horizons, and held across 8 countries and out of sample through the
  2008 crisis.
- A later NBER critique says BTZ's measure is biased and **overstates** predictability, but finds the VRP still predicts.
- VIX term structure:
  - The published Johnson paper is mainly about predicting variance-swap, VIX-futures and straddle returns. The
    working-paper result (next-quarter S&P returns, adjusted R² 5.2%) may not be in the published version.
  - Several studies find an **inverted** VIX curve (backwardation) has historically been a buying opportunity, not a
    sell signal. Cboe: backwardation occurred less than 20% of the time since 2010.
- **Evidence for VIX/VIX3M as a daily on/off switch is practitioner-level, not peer-reviewed.**

**Economic reason.** Option buyers, mostly hedgers, pay a premium for crash insurance. When fear is high relative to
realized volatility, the premium for holding equities is high too, and hedgers are paying anyone who stays long.

**Exact rules (filter, daily, multi-week)**
- Data: ^VIX (Yahoo, from 1990) and realized variance from the lab's own minute data, using 5-minute returns over the
  past 21 trading days, scaled to monthly. ^VIX3M (formerly VXV) is available from about 2007.
- VRP_t = VIX_t² / 12 - RV_t (monthly variance units).
- **Filter A:** allow long trades from other strategies (A2, A3, A4) only when VRP_t is above its trailing 252-day
  median. Version: trade only when VRP > 0.
- **Filter B (contrarian):** when VIX / VIX3M > 1.0 (backwardation), enable dip-buy signals and double the time stop.
- **Standalone version (low priority):** long 1 MES/MNQ while VRP is in the top tercile of its trailing 3-year
  distribution, re-checked monthly; flat otherwise.

**Holding time.** Monthly regime; this is mainly a filter.

**Cost sensitivity.** Negligible as a filter.

**Overlap.** Volatility-managed QQQ/SPY was tested. That **reduces** exposure when realized vol is high. VRP is the
**gap** between implied and realized, so it is a different variable. Report the trades the filter removes (CLAUDE.md item
6).

**Score 3/5 as a filter.** Peer-reviewed and replicated internationally, but at a quarterly horizon. It is too slow on its
own for a swing trader and the effect is probably smaller than first reported.

---------------------------------------------------------------------------------------------------------------------

### A7. Fade the last half hour over the next 1-2 days (intraday-momentum reversal)  - score 2

**Source.** Baltussen, Da, Lammers & Martens (2021), "Hedging demand and market intraday momentum", Journal of Financial
Economics 142(1):377-403. https://www3.nd.edu/~zda/intramom.pdf

**Sample and markets.** More than 60 futures (17 equity-index futures), 1974-2020.

**Reported result**
- The main result: the rest-of-day return predicts the last 30 minutes, with Sharpe 0.87-1.73 by asset class before
  costs. This is the lab's tested "late-day momentum".
- **The new part:** that predictability fades within **2 days** for equity futures. Regressing the next 1-3 days'
  returns on the last-half-hour return gives **negative** coefficients in all four asset classes. For equities the
  t-stats are only around -1.9, so this is weak evidence.

**Economic reason.** Option dealers short gamma, and leveraged ETFs, must buy into rallies and sell into drops near the
close. The paper argues the price pressure is temporary because there was no news, so the move reverts once hedging stops.

**Exact rules (15m or 30m bars, NY time)**
- LH = return from 15:30 to 16:00 ET. Signal at 16:00: if LH > +x·σ_LH, go short; if LH < -x·σ_LH, go long. σ_LH is the
  60-day standard deviation of LH; x from {1.0, 1.5}.
- Exit at the 16:00 close one day later (version: two days later).
- Version: only when the whole day's move (prior close to 15:30) has the same sign as LH, i.e. a strong momentum day.
- No stop, time exit only.

**Holding time and trades per year.** 1-2 days, an estimated 30-60 a year.

**Cost sensitivity.** Uncertain. The reversal size isn't stated as a trading return. Assume a few bp per trade: marginal
in early p1, fine in p3.

**Overlap.** Late-day momentum was tested (riding into the close). This is the **opposite trade on the following days**,
so it is new.

**Score 2/5.** Top journal and a clean mechanism, but the reversal is only borderline significant and nobody published a
tradeable version.

---------------------------------------------------------------------------------------------------------------------

### A8. Variance-ratio / Hurst regime switch between reversal and trend  - score 2

**Source**
- No strong single paper. Closest:
  - Baltussen et al. (2019, A3): the rolling MAC(5) is a variance-ratio-type statistic and the cleanest published
    version.
  - "Optimizing Returns Using the Hurst Exponent and Q Learning on Momentum and Mean Reversion Strategies" (arXiv
    2205.11122), on stocks: switching results landed **between** pure momentum and pure mean reversion, so no gain.
- One review notes regime models tend to work in-sample and fail out of sample (Bailey et al. 2014; Harvey et al. 2016).

**Reported result.** No credible out-of-sample evidence that switching between regimes beats a single strategy on index
futures.

**Economic reason.** Weak. "The market alternates between trending and mean-reverting" is a description, not a payer.

**Exact rules (if tested at all; one version only, to save the trial budget)**
- Compute the trailing 252-day MAC(5) on daily NQ returns.
- If it is < 0, run A3 (reversal). If it is > 0, run a 20-day breakout trend rule; the lab already has Donchian code.
- One fixed parameter set, no grid.

**Score 2/5.** Listed because the brief asked. The evidence is weak and it uses up trials. Use the MAC(5) sign as a
version of A3 rather than as a separate strategy.

---------------------------------------------------------------------------------------------------------------------

## Part B - intraday ideas (flat by 16:00 ET; both need automation or alerts at the NY close, about 07:00-08:00 Sydney)

### B1. Leveraged-ETF / short-gamma rebalancing into the close, only on big-move days  - score 2

**Source**
- Baltussen, Da, Lammers & Martens (2021, JFE; see A7).
- Barbon, Beckmeyer, Buraschi & Moerke (2021/22), "Liquidity provision to leveraged ETFs and equity options rebalancing
  flows: evidence from end-of-day stock prices", SSRN 3925725. https://papers.ssrn.com/abstract=3925725
- Tuzun (2013), Fed FEDS 2013-48: a 1% index move triggers about $1.04bn of leveraged-ETF rebalancing, the same direction
  as the move, at the close. https://www.federalreserve.gov/pubs/feds/2013/201348/

**Reported result**
- Intraday momentum is stronger where leveraged ETFs have a larger market share.
- It is concentrated on **negative net-gamma** days; on positive-gamma days there is no significant momentum.
- Sharpe 0.87-1.73 before costs (asset-class level). The paper says it is still positive in S&P futures at a 1-tick cost.

**Economic reason.** Leveraged and inverse ETFs (TQQQ/SQQQ, SPXL/SPXS, etc.) must trade an amount proportional to the
day's return times L(L-1), always in the direction of the move, near the close. Short-gamma dealers do the same. Both
are forced and price-insensitive, and the flow is biggest on big-move days.

**Exact rules (5m or 15m bars)**
- At 15:30 ET, R = return from the prior 16:00 close to 15:30.
- If |R| > m, trade in the direction of R at the 15:30 bar close and exit at the 16:00 close (versions: 15:59, or the
  16:15 futures settlement). m from {0.5%, 1.0%, 1.5%}, or m = 1x the 20-day σ of daily returns.
- Gamma proxy (version): require VIX > its 1-year median, or VIX up on the day. True dealer gamma needs options data the
  lab does not have, so say so.
- Stop: none, given the 30-minute hold; a version uses a stop at 0.5x ATR(14) on 15m bars.

**Trades per year.** An estimated 40-80 at m = 1%.

**Cost sensitivity.** Borderline in early p1. A last-half-hour move of about 0.1% is 2.5x cost at NQ 2,700 and about
18x at NQ 20,000.

**Overlap.** **Heavy.** The lab tested "late-day momentum" and Bot A used Gao et al. / Baltussen et al. The only new
parts are the big-move threshold and the gamma proxy.

**Score 2/5.** The best-documented intraday effect, but already largely tested. Run it only if the late-day test did not
already split by day size.

### B2. Fade the overnight move intraday when the overnight VIX jump is large (CO-OC reversal)  - score 2

**Source.** Della Corte, Kosowski & Wang (2015/16), "Market Closure and Short-Term Reversal", working paper (CEPR / SSRN).
Summary: https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/
Counterpoint: Boyarchenko, Larsen & Whelan, "The Overnight Drift" (NY Fed SR 917).
https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf

**Reported result**
- Trading against the overnight (close-to-open) return over the next open-to-close beats close-to-close reversal across
  stocks and futures, including index futures, 1982-2014.
- The bigger the overnight VIX change, the stronger the reversal, especially in futures.
- **But** the headline is cross-sectional (long losers, short winners across assets), and its Sharpe numbers are for
  stocks with huge turnover. A single-index time-series version is not reported.
- Boyarchenko et al. argue the open is a distinct effect, not a reversal of the overnight drift.

**Economic reason.** Overnight, liquidity is thin and market makers carry inventory. When fear jumps overnight, the price
overshoots, and day-session liquidity providers are paid to absorb it.

**Exact rules (5m/15m bars)**
- Gap G = 09:30 ET open / prior 16:00 close - 1. dVIX = VIX at the open / prior VIX close - 1. The VIX open value needs
  data; use the first 5-minute VIX bar, or skip this version.
- If |G| > g (g from {0.5%, 1.0%}) AND dVIX moves with fear (gap down with VIX up, or gap up with VIX down, version),
  trade against the gap at the 09:35 or 09:45 bar close.
- Exit at 16:00, or when the gap is fully filled (target touch-through rules apply). Stop at the session extreme
  beyond the open, or 1x ATR(14) on 15m bars.

**Overlap.** **Heavy:** "gaps" and "weekend gap" were tested. The only new part is the VIX-change condition.

**Score 2/5.** The single-index evidence is indirect. It also needs action at 09:30 NY (about 01:30 Sydney), so it must
be automated.

---------------------------------------------------------------------------------------------------------------------

## Part C - looked at and NOT recommended (so nobody spends trials on them)

- **Treasury auction cycle.** Lou, Yan & Zhang document pre-auction dips mainly in **Treasuries**
  (https://www.fmg.ac.uk/sites/default/files/publications/DP684.pdf). The equity-index evidence is thin and two versions
  of a related paper (Phillot) disagree on the sign. No tradable NQ/ES rule.
- **Hourly-bar trend-following with volatility scaling on equity indices.** No peer-reviewed paper was found showing it
  works on 15m-4h bars. Time-series momentum papers (Moskowitz-Ooi-Pedersen; Baltas-Kosowski) use daily-to-monthly
  data with 1-12 month lookbacks. A3 shows equity indices have **negative** 1-5 day autocorrelation since 2000, which
  works against short-horizon trend rules. Intraday, the only well-documented trend is the last half hour (B1).
- **VWAP trend day-trading (Zarattini & Aziz 2023, SSRN 4631351, QQQ 2018-2023, claimed Sharpe 2.1).** Not
  peer-reviewed; a short 5-year sample. Third-party reproductions report much lower numbers, Sharpe decaying to about
  0.7 after Sep 2023, and the edge disappearing at retail costs
  (https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/).
  It is close to the tested noise-band momentum, which is by the same authors.
- **Connors RSI(2) unchanged.** RSI was already tested. No rigorous before/after-2008 study was found. One vendor shows
  S&P CAGR of 1.7% for 2016-2026, and one independent cost-aware out-of-sample test found it gross-positive but
  net-negative. Not worth re-running.
- **Day-of-week (Monday effect, "Turnaround Tuesday").** The classic Monday effect faded after the late 1980s-1990s.
  There is no strong recent peer-reviewed evidence for index futures.
- **Della Corte et al. cross-sectional CO-OC, unchanged.** It needs many assets at once, not a single MNQ.
- **Gamma-exposure (GEX) levels.** Barbon & Buraschi (2020) "Gamma fragility" and Baltussen et al. (2021) support it, but
  it needs option open-interest data the lab does not have.

---------------------------------------------------------------------------------------------------------------------

## Part D - rules that make strategies perform better (evidence-backed)

1. **Scale position size by recent volatility (target a fixed risk per trade or per day).**
   - Evidence: Moreira & Muir (2017, JF); Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert (2018, Journal of
     Portfolio Management, "The impact of volatility targeting").
   - For **equities** vol-targeting raised Sharpe modestly and cut the worst left-tail months; for bonds and commodities
     it did little.
   - Caution: Cederburg, O'Doherty, Wang & Yan (2020, JFE) found that vol-managed versions of many factors **fail out of
     sample**.
   - Practical rule for 1-contract MNQ: risk a fixed dollar amount per trade, with the stop distance in ATR, and skip a
     trade when the 1-contract risk exceeds the cap. Don't expect a big Sharpe gain. Expect smaller worst months.

2. **Use time stops, not tight price stops, on mean-reversion trades; use price stops on trend trades.**
   - Kaminski & Lo (2014, Journal of Financial Markets, https://dspace.mit.edu/handle/1721.1/114876): if returns are a
     random walk, a stop-loss always lowers expected return. Stops add value only when returns have momentum or regime
     shifts. In mean-reverting processes, a stop takes you out right before the bounce.
   - Supporting evidence: reversal effects die within 1-2 days (A2 Pandey & Joshi; A7 Baltussen et al.).
   - Rule: mean-reversion gets an exit after N days (1-5) plus only a wide catastrophe stop. Trend or momentum gets an
     ATR stop.

3. **Cut trend or momentum exposure after high-volatility selloffs.**
   - Daniel & Moskowitz (2016, JFE, "Momentum crashes"): momentum crashes in sharp rebounds after high-vol bear markets.
   - Barroso & Santa-Clara (2015, JFE): scaling momentum by its own volatility roughly doubled its Sharpe and removed most
     crashes.
   - Rule: halve or skip trend entries when 20-day realized vol is in its top decile; mean-reversion entries are
     favoured then (A3 conditioning).

4. **Condition mean-reversion on stress (high volatility, high volume, high range), not on calm.**
   - LeBaron (1992); Campbell, Grossman & Wang (1993); Nagel (2012); Pagonidis IBS (high-range, high-volume days).
   - The evidence is mixed: some later studies, and one practitioner SPY study, find the opposite. Declare it as a
     version, never as a rescue.

5. **Average over parameter neighbours / use several lookbacks instead of one "best" setting.**
   - Hurst, Ooi & Pedersen (2017, "A century of evidence on trend-following") and Baltas & Kosowski use blends of
     lookbacks.
   - Bailey, Borwein, López de Prado & Zhu (2014) show that choosing the best of many backtests inflates Sharpe
     (probability of backtest overfitting).
   - The lab's robust-score rule already does this; keep it.

6. **Demand a higher bar when many things were tried.**
   - Harvey, Liu & Zhu (2016, RFS, "...and the cross-section of expected returns") suggest t > 3 for new factors.
   - McLean & Pontiff (2016, JF): published anomalies earn about 58% less after publication.
   - The lab's Bonferroni/family-wise tests already cover this.

7. **Trade less / use no-trade bands.**
   - Novy-Marx & Velikov (2016, RFS, "A taxonomy of anomalies and their trading costs"): most high-turnover anomalies die
     after costs. Simple fixes (trade only when the signal is strong, keep the position while the signal is weaker but
     same sign) keep most of the gross return at much lower cost.
   - For MNQ: require the signal to exceed a threshold to enter but only fall below a lower one to exit (hysteresis).

8. **Prefer flows with a named, forced counterparty.** Pension rebalancing, leveraged-ETF rebalancing, settlement-cycle
   cash needs and option hedging (A1, B1) have survived better than pure chart patterns, which have the weakest
   post-publication record. This is the lab's own "who loses money to us" rule, and the evidence supports it.

---------------------------------------------------------------------------------------------------------------------

## Part E - trading mindset / discipline rules with evidence

Sources marked (k) are cited from the scout's knowledge and were not re-fetched this session; please spot-check before
quoting to the user.

1. **Day trading for a living almost never works, and practice does not fix it.**
   - Chague, De-Losso & Giovannetti (2019/2020), "Day Trading for a Living?", 19,646 Brazilians who started day trading
     **mini-index futures**, 2013-2015 (SSRN 3423101; summary
     https://quantpedia.com/retail-day-trading-is-an-uphill-battle/):
     - of those who persisted more than 300 days, **97% lost money**;
     - only 1.1% earned more than the minimum wage, and about 0.5% more than a bank teller's starting pay;
     - the authors find **no evidence of learning**.
   - Barber, Lee, Liu & Odean (2014, Journal of Financial Markets) (k): in Taiwan, less than 1% of day traders earned
     predictable, reliable profits net of fees.
   - Rule: treat discretionary intraday trading as the default loser. Keep to tested, mechanical rules and size so that
     a long losing run is survivable.

2. **Do not increase risk after a losing morning (no "getting it back").**
   - Coval & Shumway (2005, JF, "Do behavioral biases affect prices?") (k): CBOT proprietary futures traders who lost in
     the morning took above-average risk in the afternoon, and the prices they set later reversed. In other words, they
     paid for it.
   - Rule: a fixed daily loss limit. After it is hit, no more trades that day.

3. **Do not increase risk after a winning morning either (house money).** Liu, Tsai, Wang & Zhu (2010, Management
   Science 56(4):606-620, https://pubsonline.informs.org/doi/10.1287/mnsc.1090.1131) found that Taiwan futures/options
   market makers took **above-average afternoon risk after morning gains**. Rule: position size comes from the plan, not
   from today's P&L.

4. **Pre-set exits beat in-trade decisions (disposition effect).**
   - Odean (1998, JF) (k): investors sell winners too early and hold losers too long.
   - Locke & Mann (2005, JFE, "Professional trader discipline and trade disposition") (k): even professional futures
     floor traders hold losers longer, and the less successful ones show more of this.
   - Rule: place the bracket (stop and target, or time exit) when entering. Never widen a stop.

5. **Trade less.**
   - Barber & Odean (2000, JF, "Trading is hazardous to your wealth") (k): the most active fifth of households earned
     11.4% a year against 17.9% for the market, mostly from costs.
   - Barber, Lee, Liu & Odean (2020) (k): heavy traders keep going despite losses. They "learn" slowly or not at all.
   - Rule: a strategy has to show its edge per trade after costs. Count trades per month and treat a jump in trade count
     as a warning sign.

6. **Don't make trading decisions when sleep-deprived.** Venkatraman, Huettel, Chuah, Payne & Chee (2011, Journal of
   Neuroscience) (k) found in the lab that a night without sleep shifted people towards gain-seeking, riskier choices. For
   a trader in Sydney whose signals fall at 01:30 (NY open) or 07:00 (NY close), this supports bracket orders placed
   before bed and acting only on the close-based signals after waking. This is moderate, lab-based evidence, not trading
   data.

7. **Stop rule decided in advance.** The lab's rule to stop if live losses exceed the worst backtest drop has no
   specific paper behind it. It is in the spirit of Kaminski & Lo's "stop when the process has changed" and of
   pre-commitment generally. Keep it.

---------------------------------------------------------------------------------------------------------------------

## Summary table

| # | Idea | Bars / hold | Trades/yr | Avg trade vs cost | Overlap with tested | Score |
|---|------|-------------|-----------|-------------------|---------------------|-------|
| A1 | Pension 60/40 rebalancing front-run (month-end, conditional sign) + dash-for-cash window | daily / 1-5 d | ~24 | large | TOM tested unconditional; this is signed & conditional | **4** |
| A2 | IBS < 0.2 buy at close (range/volume/trend filters) | daily / 1-3 d | 20-60 | large (+0.35% pub.) | close to dip/streak tests | 3 |
| A3 | MAC(5) index reversal (Baltussen-van Bekkum-Da), vol-conditioned | daily / 1 d | 60-100 | small, cost-sensitive | short-term reversal tested | 3 |
| A4 | FOMC-cycle even weeks (esp. weeks 2/4/6) | daily / 5 d | ~24 | large | pre-FOMC (week 0 part) tested | 3 |
| A5 | OPEX week long / week-after flat | daily / 5 d | 12 | ok | none direct | 2 |
| A6 | VRP / VIX term-structure regime filter | daily / filter | - | n/a | vol-managed tested (different variable) | 3 (filter) |
| A7 | Fade last-half-hour move for 1-2 days | 15-30m + daily / 1-2 d | 30-60 | unclear | opposite of tested late-day momentum | 2 |
| A8 | Variance-ratio/Hurst regime switch | daily | - | - | - | 2 |
| B1 | Leveraged-ETF/gamma late-day momentum on big days | 5-15m / 30 min | 40-80 | borderline early p1 | late-day momentum tested | 2 |
| B2 | Overnight-gap fade when overnight VIX jumps | 5-15m / intraday | ~30-60 | ok | gaps tested | 2 |

Suggested priority for the lab: **A1, then A4 (weeks 2/4/6 version), A2, A3 (with A6 as a declared filter)**. A5, A7 and
B1 are cheap one-run checks. A8 and B2 are low priority.
