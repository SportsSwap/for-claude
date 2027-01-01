# "VWAP vs Gamma Flip: Range Trap" - research notes (desk research, 2027-01-01)

Reading only: no market data was opened, nothing was tested, no code was written. Every number below is the
SOURCE'S OWN and has not been checked by the lab. "Read" = the page or paper itself was opened (for long papers, the abstract
and the sections and tables used here, not every page); anything only seen
second-hand is marked. Some of these sources sell gamma data; they are marked (vendor).

**Words used.** Dealers = the firms on the other side of options trades, who keep buying and selling futures to
stay protected (hedging). Positive ("long") gamma = their hedging goes against the move (the brake). Negative
("short") gamma = it goes with the move (the gas pedal). Gamma flip = the price where the estimate changes from one
to the other. GEX = gamma exposure, the estimate. bp = 0.01%. At Nasdaq 20,000, 1 bp is 2 points.

## 1. Does dealer gamma change how the day trades?

**Short version.** Yes for how BIG the moves are (strong evidence). Yes, but tiny, for whether moves REVERSE or
CONTINUE. The one continuation effect with a proper history is the last half hour, not the morning or midday.

### 1a. Baltussen, Da, Lammers, Martens (J. Financial Economics 2021) - read
https://www3.nd.edu/~zda/intramom.pdf
- Claim: the day's move up to 15:30 predicts the last 30 minutes. 60+ futures (shares, bonds, commodities,
  currencies), 1974-2020. The gamma part is S&P 500 futures only, January 1996 - May 2020.
- Table 7, split by the sign of YESTERDAY's estimated gamma: negative days slope 6.63 (t 4.78, R2 3.58%); positive
  days 0.82 (t 1.03, R2 0.05%, nothing). The slopes are multiplied by 100: a 1% move by 15:30 is followed by about
  6.6 bp more in the last half hour on negative days.
- So negative gamma = continuation (into the close). Positive gamma = NO continuation. It did not find reversal.
- Costs: the main tables have none. The authors say many investors might not be able to exploit it; they say the S&P
  futures version keeps a positive Sharpe if the cost is one tick.
- The move "reverts over the next days".
- **Lab note:** the lab already tested last-half-hour momentum and it failed (bot_a/late_day_momentum); its late
  sample tended to reverse instead.

### 1b. Adams, Dim, Eraker, Fontaine, Ornthanalai, Vilkov (draft of 15 July 2026) - read. The best source here.
https://www.jean-sebastienfontaine.com/papers/0dte-options-volatility.pdf
It replaces the two older papers "0DTEs: Trading, Gamma Risk and Volatility Propagation" (Dim, Eraker, Vilkov) and
"The Market for 0DTE options" (Adams, Fontaine, Ornthanalai), so they should not be counted separately.
- Uses REAL market-maker positions from Cboe (bought/sold records), every 10 minutes, E-mini S&P futures, 9:30-16:00,
  January 2018 - December 2024. No guess about who holds what.
- Real dealer gamma is positive in 88% of all 10-minute slots. The true "gas pedal" state is rare.
- Days with same-day options expiring had LOWER 10-minute volatility: 0.61 annualised volatility points, about 7%.
- More gamma predicts calmer trading and stronger order-flow reversal. It fades within about an hour.
- Table 7, the authors' "momentum return" in bp, lowest-gamma quarter vs highest quarter. Plus = tends to continue,
  minus = tends to reverse:

  | Horizon | Lowest gamma | Highest gamma | Difference |
  |---|---|---|---|
  | 10 min | +0.005 | -0.114 | -0.119 (not significant) |
  | 30 min | +0.449 | -0.606 | -1.055 |
  | 60 min | +0.633 | -1.144 | -1.777 |
  | 120 min | +0.730 | -2.158 | -2.888 |

- **Caution:** their measure is the next move MINUS the previous move, compared within the same day and week. It is not
  the profit of a follow-the-move trade. The gas-pedal side alone is weak (only the 60-minute figure is marked, at the
  10% level); the brake side is firmer at 60 and 120 minutes.
- So the reel's DIRECTION is supported on S&P futures, but the size is 1-3 bp. The authors write that it "does not
  translate into a feasible trading strategy since the market makers' net gamma is not observable to other investors".
- Rough scale only: the lab's MNQ cost is about 1.12 points a round trip, about 0.5-0.6 bp at Nasdaq 20,000, and about 1.1 bp
  at 10,000. The effect is only one to a few times the cost, before any error in
  guessing gamma.

### 1c. Other papers
- **Barbon and Buraschi, "Gamma Fragility" (draft March 2021) - read.**
  http://www.abarbon.com/assets/Barbon_Buraschi_2021_Gamma_Fragility.pdf . 3,491 US stocks plus 4 indices (S&P 500,
  Dow, Nasdaq 100, Russell 2000), January 2010 - May 2020. Negative gamma goes with intraday momentum, positive with
  reversal, strongest in the LEAST liquid stocks (index futures are the most liquid). One standard deviation more
  gamma: 5-25 bp smaller daily move in stocks, over 20 bp in indices. No trading rule or cost test seen.
- **Ni, Pearson, Poteshman, White (Review of Financial Studies 2021).** Abstract of the published version read:
  https://econpapers.repec.org/RePEc:oup:rfinst:v:34:y:2021:i:4:p:1952-1986. . Dealer hedging affects how volatile
  single stocks are and how often big moves happen. A 2006 preliminary draft (marked "do not quote", so treat the
  figures as rough) put it at about 12% of the average daily move:
  https://ou.edu/dam/price/Finance/CFS/paper/pdf/pearsonPoteshmanWhite.pdf . Daily size of move, not direction.
- **SqueezeMetrics, "Gamma Exposure" (2016, revised 2017) - read (vendor).**
  https://squeezemetrics.com/monitor/download/pdf/white_paper.pdf . S&P 500. Next-day standard deviation 0.55% after
  the highest quarter of GEX vs 0.85% after the second highest. About size of move only; no day-trading test.
- **Cboe (2023) - read (exchange that sells these options).**
  https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options .
  Average dealer gamma in same-day options was $170-670 million, 0.04-0.17% of daily S&P futures trading; no change
  found in intraday volatility.
- **Brogaard, Han, Won** reach the opposite sign: more same-day option trading, more volatility. Seen only as described
  in the Adams et al. paper, which explains the two measure different things. Not read.
- **Amaya, Garcia-Ares, Pearson, Vasquez, "0DTE Index Options and Market Volatility" - read in part.** Real dealer
  positions, S&P 500, July 2020 - June 2023: https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf .
  Gamma is usually positive but "often negative". Typical (median) effect on daily volatility: 0.08 points LOWER.
  Largest: 3.3 points higher for a day, 6.4 for a half hour. Their 2026 follow-up (introduction read) says it plainly:
  hedging during the day changes VOLATILITY; what moves price in a DIRECTION is dealers closing out hedges in the
  last 30 minutes: https://algoseek.com/wp-content/uploads/2026/10/ssrn-7330098.pdf
- **Princeton thesis (abstract read)**: the dealer-hedging channel "does not add meaningful predictive power" for
  intraday variance forecasts.
  https://theses-dissertations.princeton.edu/entities/publication/61115cd1-cb09-4a8b-9230-ff488fc2a386

## 2. The gamma flip line: how it is made, and can it be trusted?

**How.** Take every option's open interest and gamma, ASSUME dealers bought all the calls and sold all the puts, add
it up, then find the price where the total would be zero. SqueezeMetrics lists four assumptions (paper above): every
option is held by a dealer who hedges; calls are sold by investors; puts are bought by investors; dealers hedge
exactly. Concretum (24 Nov 2026) calls the calls/puts assumption "strong and fragile", because open interest "does not
tell us which side dealers are on": https://concretumgroup.substack.com/p/can-gamma-exposure-gex-improve-intraday
(free part read; the RESULTS are behind a paywall and were not seen).

**The sign itself depends on who you ask.** Share of time gamma was negative:

| Source | Method | Negative |
|---|---|---|
| Adams et al. 2026 | real dealer positions, 2018-24, 10-min slots | 12% or less (positive in 88%) |
| [Build Alpha](https://www.buildalpha.com/gamma-exposure-gex/) (vendor) | S&P GEX, 2004-2026 | 346 of 5,596 days = 6% |
| Baltussen et al. | assumed positions, 1996-2020 | 2,930 of 6,088 days = 48% |
| [Intrinsic Investor](https://theintrinsicinvestor.com/research/0dte-gamma-trap/) | same-day options only, 2022-25 | 47% of 887 days |

Different years and options, so not like for like, but "negative gamma day" clearly has no single meaning.

**Providers disagree at the same minute (vendor test, read).** SPY, 11 November 2026, before the open: one source
said -45.5 million (negative), another +3.94 billion (positive). Flip levels were 1.95 points apart and the price sat
BETWEEN them. On SPX two sources agreed on sign but their flips were 30.5 points apart.
https://flashalpha.com/articles/why-gex-numbers-differ-vendor-methodologies-compared

**The line can jump around.** The same vendor reports one same-day-expiry session where an unfiltered flip crossed
price five times in 13 minutes while the index moved 0.03%; worst near the close.
https://flashalpha.com/articles/gamma-flip-stability-why-levels-disappear-near-close

**Does the LINE have tested value?** One direct test found (vendor, read; only 62 days, May-August 2026):
https://tradeecho.com/research/spx-gex-report
- 382 crossings of the flip. 30 minutes later price was still on the new side 47% of the time: a coin flip.
- Crossing did not start bigger moves: the 30-minute range was 22.3 bp before and 20.7 bp after.
- Being below the line was livelier: typical 1-minute move 1.84 bp vs 1.19 bp above (about 55% more).
- So it says something about how wild the market is, not when to trade. No paper testing the line itself was found.

## 3. Where can we get past gamma data?

| Source | What | From | Terms / cost |
|---|---|---|---|
| **SqueezeMetrics DIX.csv** (best free one) | S&P 500 only. One row a day: date, price, dix, gex. **Total gamma only, NO flip level** | Start date not stated on their pages, and the file was NOT opened. A third-party listing says 2011 (search summary only; that site refused access) | Free, no account. Written permission to download, keep, automate and use in own research. Credit and link if publishing excerpts. May NOT re-publish the whole file |
| FinzData (vendor claim) | Gamma flip, walls, net gamma by date for stocks, ETFs, "major indexes" | 2010 | $79 one-off (sale price) or from $29 a ticker; free key = 30 days only. Quality not checked |
| FlashAlpha (vendor claim) | Minute-by-minute, SPY and QQQ | Jan 2017 | Paid; full archive advertised from $1,199 a month |
| Build Alpha (vendor) | Daily S&P gamma inside its software | 2002 | Paid software |

Links: https://squeezemetrics.com/monitor/dix , https://squeezemetrics.com/monitor/docs ,
https://squeezemetrics.com/monitor/terms , https://finzdata.com/gamma-exposure-history-download ,
https://flashalpha.com/articles/backtesting-futures-gamma-es-nq-historical-gex ,
https://flashalpha.com/articles/gex-dex-vex-chex-8-year-backtest-spy-vix-control

- **No free multi-year Nasdaq-100 gamma history was found.** For MNQ the free choice is S&P gamma as a stand-in.
- Baltussen et al. checked SqueezeMetrics against their own 2002-2017 calculation: "virtually identical".
- **Traps.** (1) The row appears after about 18:10 New York, sometimes later, so only YESTERDAY'S value may be used for
  today. (2) SqueezeMetrics says old rows can be corrected, so the file may not show what was known that day; save the
  download date and a copy. (3) The file will contain 2026 rows: cut them at 31 Dec 2025 when loading, unseen.
- **TradingView.** No built-in gamma flip was found. One script's author writes that TradingView "does not provide open
  interest for options" and uses 10 days of option volume as a stand-in, still assuming dealers are long calls and
  short puts: https://www.tradingview.com/script/YQeOaBBA-GEX-Dashboard/ . Another says plainly it is a model that does
  not read option data: https://www.tradingview.com/script/3zOH5bFC-GEX-Dealer-Heatmap/ . These are script authors'
  statements; no official TradingView page was found either way. Two people running "gamma flip" scripts may see
  different lines.

## 4. Stand-ins for gamma that need no option data

No source gives a clean "this proxy gets the gamma sign right X% of the time". What exists:

| Stand-in | Evidence | How good |
|---|---|---|
| **VIX level (plus at-the-money option volatility)** | FlashAlpha, 1,972 SPY days 2018-2026: gamma vs next-day size of move, rank correlation -0.36; after allowing for VIX and option volatility -0.03 (p 0.18), i.e. nothing left. 11 of 11 later windows agree on the raw link; the extra part was noise | Best tested. Covers nearly all of what gamma says about SIZE of move |
| **Recent daily ranges** | gex-levels.com (vendor), 2,514 SPY days 2016-25: next-day range 1.96% after low gamma vs 0.74% after high. Allowing for the current day's range removes about two thirds of the slope. Adding gamma to a price-only forecast cut the error by only 1.96% | Nearly as good, needs only price |
| **5-day RSI of SPY at yesterday's close** | Zarattini, Aziz, Barbon (SPY 2007-24): their intraday TREND strategy earned 3.25 bp a day less per RSI point (p 0.001). They call RSI a guess at gamma and never check it against real gamma | The only one tied to trend vs reversal. Same paper: Sharpe about 1.5 over all days, 3.5 when VIX opened above 40 |
| **Options expiring today (calendar)** | Adams et al.: dealers' stabilising hedging is higher on expiry days; volatility about 7% lower. Only varies before May 2022 (Mon/Wed/Fri from 2016); every weekday since | Clean but small, and now a constant |
| **Price vs its recent average** | Logical (the flip is usually below a rising market) but no test found against gamma | Untested |
| **VIX vs VIX3M; VIX vs realised volatility** | No study linking either to dealer gamma was found | Untested |

Links: https://flashalpha.com/articles/walk-forward-validation-options-signals-purging-embargo ,
https://gex-levels.com/research-001 , https://gex-levels.com/research-002 (both say independent review is pending),
https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content

- **A disagreement to keep.** Build Alpha (vendor, S&P futures, 5,596 days, 2004-Sep 2026) still finds a link of -0.20
  after dividing by the last 20 days' range (-0.52 raw). So "gamma adds nothing" is not settled; "adds little" is fair.
- **Warning on using VIX for DIRECTION.** S&P futures 1993-2001 (abstract read): under 20 minutes, PREDICTABLE volatility
  goes with more reversal; only SURPRISE volatility goes the other way
  (https://econpapers.repec.org/RePEc:taf:quantf:v:9:y:2009:i:4:p:465-475). Another paper (abstract read) finds daily
  S&P moves REVERSE when VIX-type readings are high (https://sjpyun.github.io/Rev.pdf). "High VIX = trend day" is not
  a safe swap for "negative gamma = trend day".

## 5. Evidence on the trading rules themselves

### 5a. VWAP
- **Zarattini and Aziz 2023, QQQ, long above / short below VWAP.** The claim (671%, Sharpe 2.1, 2018 - Sep 2023) as
  quoted by Telonics, whose re-run got Sharpe 1.91 with no slippage and **0.10 with one cent of slippage a fill**.
  October 2023 - September 2026: Sharpe 0.63 before slippage. Resting a limit order at VWAP lost 46% even with no
  costs. https://telonicstrading.com/research-vwap.html (they sell strategies). A separate TradingView rebuild says the
  same: +604% became -3% at one cent a side.
  https://www.tradingview.com/script/eW0WEBJw-KICHGDS-VWAP-Grail-Zarattini-Aziz-intraday-VWAP-trend/
- **Telonics, "Does VWAP actually work?", 21,541 touches, 8 markets, 2019-2026 - read. The most useful test here.**
  https://telonicstrading.com/research-vwap-tested.html
  - Price bounced off VWAP 50.2% of the time. NQ 51.0%, ES 50.8%. A coin flip.
  - Being above VWAP does lean slightly up over the next hour, but the edge is **0.28 of the trading cost on NQ** and
    0.07 on ES. A plain average of the day's price, or a VWAP with shuffled volume, works just as well.
  - Used as a FILTER on another strategy, side-of-VWAP made it worse.
- **Pullbacks.** BacktestingMax, MNQ and MES, 2020-25, with costs: waiting for a pullback to the 9 EMA on the right side
  of VWAP made money in 2 of 6 tests in 2020-23 and 1 of 6 in 2024-25. Without the pullback: 5 of 6, then 0 of 6.
  https://www.backtestingmax.com/backtests/vwap-9-ema . (Its pullback is to the EMA, not to VWAP itself.)
- **VWAP reclaim.** SPY and QQQ 2024-26: 0 of 6 versions made money, at a heavy 0.15% a round trip.
  https://getalphacharts.com/backtest/vwap-strategy

### 5b. Fading range edges
- No independent, after-cost test of buying the day's range low on ES or NQ was found.
- First-hour range facts, before costs (2,686 ES days, 2015-25): price breaks the first-hour range on 97.8% of ES and
  96.2% of NQ days. After a poke out at 10:30-11:00 that closes back inside, only about 38% of days finish inside.
  So a range edge nearly always gives way at some point. https://tradingstats.net/initial-balance-breakout-statistics/
- The opposite trade, the first-hour BREAKOUT, is only slightly better. ES 2020-26 after costs: -$1, +$11 and +$4 a
  trade, no better than random days. The same rules on NQ beat random days in 2 of 3 versions but failed that site's
  full checks. https://ripbacktest.com/posts/initial-balance-breakout-es-futures/
- **The lab's own results point the same way:** fading moves away from the open on "long-gamma" (high RSI, calm) days
  lost in every period, 0 of 32 versions positive in p1 (round6/t2/i15_noise_fade); the first-hour width switch between
  breaking and fading had 0 of 16 positive in p1, and the fade half hurt every time (round7/t2/i8_fh_width).

### 5c. Absorption ("sellers keep hitting but price won't drop")
- Order flow explains price at the SAME moment very well: R2 about 65% at 10 seconds or so, 50 US stocks (Cont, Kukanov,
  Stoikov, https://arxiv.org/pdf/1011.6402). That is explaining, not predicting.
- In S&P futures, 2008-2013, flow shocks "dissipate almost entirely within a second" (Takahashi 2025,
  https://arxiv.org/pdf/2508.06788). No study was found where absorption predicts the next 30-60 minutes.
- Telonics looked at every trade around 2,608 VWAP touches on NQ and ES: sellers and buyers pushed THROUGH the line; there
  was no sign of absorption.
- One tiny check, seen only in a search summary (the site refused access, so not read): heavy selling that stalled at the
  low turned up 9 of 20 times, versus 64% for stalls after ordinary bars. Far too small to use.
- **From ordinary bars?** Only roughly. In S&P futures, guessing buy/sell volume from bars was worse than simply using
  each trade's direction, and the popular signal built on it flipped sign with correct data (Andersen and Bondarenko,
  https://repec.econ.au.dk/repec/creates/rp/13/rp13_43.pdf). "High volume, small move" is a guess at absorption.
- Closest slow cousin: falls on high-volume DAYS reverse more (Campbell, Grossman, Wang 1993, abstract read,
  https://econpapers.repec.org/RePEc:oup:qjecon:v:108:y:1993:i:4:p:905-939.). Daily, not intraday.
- **Lab limit:** the Dukascopy data has tick counts, not real volume, so the lab cannot test absorption properly.

## 6. Evidence against the whole idea
1. **Size.** With real dealer positions, the trend/reversal gap is 1-3 bp over 30-120 minutes (1b), and its authors say
   it cannot be traded from outside. Public gamma is a guess at that.
2. **The regime is mostly volatility.** Once VIX or recent range is known, little of gamma's forecast is left (section 4).
3. **The flip line.** Providers disagree on sign and level; crossings held 47% of the time (section 2).
4. **VWAP** adds nothing over a plain average, and its edge is below cost (5a).
5. **"Both agree" is not two votes.** A day that has fallen is below VWAP AND nearer or under the flip. Both mostly say
   "price has dropped". No test of the pair together was found.
6. **Concretum's test is unread.** It asks almost exactly our question (does a 30-minute move continue when GEX is
   negative? does a trend strategy improve?) on nearly 15 years of SPX options, before costs. The answer is paywalled.
   Worth buying before building anything big.
7. **No independent, after-cost test of gamma-based day trading on ES or NQ was found, for or against.** Searches returned
   vendor pages that state the rule without results.

## What this says to build (strongest evidence first)

| # | Choice | Evidence | Suggestion for the declaration |
|---|---|---|---|
| 1 | **Regime measure** | Strong for size of move; weak for direction | Yesterday's SqueezeMetrics GEX as a rank against the previous 252 days (low / middle / high), not just above or below zero. Always run the SAME rule with yesterday's VIX rank. If gamma does not beat VIX, drop gamma |
| 2 | **Low-gamma days: follow, don't fade** | Moderate. Best history is 15:30 to 16:00 after negative gamma (1996-2020) | Enter 15:30 with the day's move, out 16:00. The lab's version failed without a gamma split, so this is one fair re-test of the split only |
| 3 | **Holding time** | Moderate: the effect lives 30-120 minutes, gone in about an hour for order flow | Test a 60 and a 120 minute time exit beside the reel's range-high target. Flat by 16:00 |
| 4 | **High-gamma days: fade the edge** | Weak: right direction, 1-2 bp, and the lab's fades lost | Only on the top quarter of gamma. Skip ranges where the target is not many times the cost |
| 5 | **Range definition** | Weak; nothing shows one is better | First hour, 9:30-10:30 New York, entries after 10:30. Fixed, testable, and has published base rates |
| 6 | **VWAP** | Weak to none as a level; tiny as a lean | Keep it because the reel uses it, but run a plain average of the day beside it. Expect no difference |

**Checks that matter most here:** (a) shuffle the gamma labels between days; (b) match by VIX; (c) show the removed trades
(fades on low-gamma days must be clearly worse than on high-gamma days, or the "trap" story fails); (d) S&P as well as
Nasdaq, since all the gamma evidence is S&P; (e) real MNQ cost from the start.

**Parts of the reel with no supporting evidence found**
- The gamma flip as a price LINE to trade from, or as part of a stop ("stop above both").
- Needing VWAP and the flip to agree.
- "Price won't drop, that's absorption, so buy" as a forecast lasting long enough to reach the range high.
- Selling VWAP pullbacks "once sellers return" (the closest tests mostly lost).
- The range high and the day's low as targets, and a stop just under the low: no test found.

**Parts that hold up:** moves are bigger when gamma is low; dealers lean against moves when gamma is positive and with them
when negative; fading is riskier in the low-gamma state. True, but small, and mostly visible from VIX.

**Honest expectation:** the full reel most likely fails after MNQ costs. The fair, cheap test is whether splitting days by
yesterday's gamma separates good fades from bad ones better than VIX does.

## Not read, or read only in part
Concretum results (paywall); FlashAlpha's regime tables (need an account); Brogaard-Han-Won; the published text of Ni et al.;
the original Zarattini-Aziz VWAP paper (figures via Telonics); sites that refused access: AlgoStorm, NexusFi, Medium,
ResearchGate. The gamma test pages are mostly by sellers of gamma data. Several of those results cut AGAINST what they
sell, which helps, but none was independently checked.
