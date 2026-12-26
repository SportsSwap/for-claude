# Momentum threshold cross: desk research notes

Written 2026-12-26. Desk research only: no market data was read and no backtest was run for these notes.
Every figure below is **the source's own claim**, not something the lab has checked. Where a page could not be
opened, that is said; nothing is filled in from memory.

The rule being tested (from DECLARATION.md): M = close now / close k bars ago - 1. Buy when M crosses above
+theta, sell when it crosses below -theta. The lab sets theta = z x the standard deviation of M over the last
200 bars, on MNQ 15m / 1h / 4h / daily bars, k = 10, 20, 50.

---

## 1. Who EA ForexLab are, and what they say about this rule

- **Website.** ea-forexlab.com calls itself "Independent Forex EA Testing & Research". The home page names no
  person or company, only the author "eaforexlab". It mostly posts reviews and backtests of other people's
  MetaTrader robots (EAs), has a "Free Expert Advisors" section, and a footer saying "All information provided on
  this site is for informational purposes only."
  Source: https://ea-forexlab.com/
- **How they make money.** The only paid service on the pages read is "ForexLAB Rebate", a cashback service
  "funded by partner commission paid by brokers" (IC Markets, Tickmill, RoboForex, IC Trading, Fusion Markets,
  FP Markets). So they earn when people trade through their broker links. No page read says they sell their own
  EA. Source: https://rebate.ea-forexlab.com/
- **Their testing rules.** Their methodology page says they test MT4/MT5 robots on tick data with variable spread
  and commission, and that "High-quality tick data improves the accuracy of the simulation. It does not, by
  itself, demonstrate that a strategy is robust." Source: https://ea-forexlab.com/principles_testing_algorithms/
- **The momentum reel.** No page found shows this rule with values for k or theta, or any backtest of it.
  Searches for the reel's title and for "momentum" on their site found nothing. The Instagram page
  (instagram.com/ea_forexlab) refused the request (error 429), so its text was not read. The reel itself says
  "Illustrative signals, not backtested results" (from the user's recording, per DECLARATION.md).
- **Bottom line:** the reel is a teaching graphic from a broker-rebate / EA-review site. There is no published
  result to compare the lab's numbers with. The lab's choices of k and z are the lab's own, not the reel's.

---

## 2. Published evidence on this kind of rule

### 2a. The big academic studies (monthly, many markets)

**Moskowitz, Ooi and Pedersen (2012), "Time series momentum", Journal of Financial Economics 104(2).**
Read from the PDF at https://fairmodel.econ.yale.edu/ec439/jpde.pdf (index page:
https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250).
- Rule: "whether the excess return over the past k months is positive or negative and go long the contract if
  positive and short if negative, holding the position for h months." This is the reel's rule with theta = 0, on
  MONTHLY data. Their main version is k = 12 months, hold 1 month.
- Markets: 58 futures from 1965 (results reported from 1985): 24 commodities, 12 currency pairs, 9 developed
  equity indexes (S&P 500, FTSE 100, DAX, CAC, IBEX, FTSE/MIB, TOPIX, AEX, ASX SPI 200; **no Nasdaq**), 13 bonds.
- Sizing: every position (long or short) is sized to 40% yearly volatility, i.e. 40% / recent volatility, with
  volatility from exponentially weighted past squared daily returns.
- Equity-index results (Table 2, Panel C, t-statistics of alpha by look-back x holding period; their claim):
  look-back 1 month / hold 1 month t = 1.05 (not significant); 3 months / 1 month t = 1.48; 6 months t = 3.50;
  9 months t = 4.21; 12 months t = 3.77. Long look-backs (36-48 months) fade toward zero.
  So for stock indexes the SHORTEST look-back they tested was the WEAKEST.
- Pattern over horizons: "strong return continuation for the first year and weaker reversals for the next 4
  years."
- Against always-long: "If we regress the TSMOM strategy for each security on the strategy of always being long
  ... we get a positive alpha in 90% of the cases (of which 26% are statistically significant)" (all 58 markets,
  not equities alone).
- Diversified portfolio: Sharpe "greater than one on an annual basis". It earns most in extreme markets (like an
  option straddle), and "suffers sharp losses when the crisis ends in March, April, and May" 2009: "a sharp trend
  reversal that generates losses on a trend following strategy".

**Hurst, Ooi and Pedersen (2017), "A Century of Evidence on Trend-Following Investing", Journal of Portfolio
Management.** Read from https://fairmodel.econ.yale.edu/ec439/hurst.pdf (AQR page:
https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing).
- 67 markets (11 equity indices), 1880-2016. Equal mix of 1-month, 3-month and 12-month signals, long-short, sized
  to a 10% yearly volatility target, with estimated trading costs and 2-and-20 fees taken off.
- Claims: positive returns in every decade for each of the 1-, 3- and 12-month signals; "positive average returns
  in each market, with an average Sharpe ratio of approximately 0.4" (gross); best in big up or down years for
  stocks (the "smile").
- Delay matters: when the signal is traded one month late, "the performance naturally deteriorates with the
  lagging, especially for the shorter-term signals." Short signals are the fragile ones.

**Kim, Tse and Wald (2016), "Time series momentum and volatility scaling", Journal of Financial Markets 30.**
Abstract read at https://ideas.repec.org/a/eee/finmar/v30y2016icp103-124.html.
- Claim: the Moskowitz results are "largely driven by volatility-scaling returns". Without volatility scaling,
  time series momentum and buy-and-hold "offer similar cumulative returns", with alphas not significantly
  different. This matters directly here: the lab trades a fixed 1 contract (no volatility sizing).

**Levine and Pedersen (2016), "Which Trend Is Your Friend?", Financial Analysts Journal 72(3).**
Abstract at https://ideas.repec.org/a/taf/ufajxx/v72y2016i3p51-66.html.
- Claim: time-series momentum and moving-average crossovers are, in their general forms, "equivalent
  representations"; the page quotes "both strategies perform similarly for all horizons." So the reel's rule is
  a member of the ordinary trend-following family; there is no reason to expect it to behave very differently
  from a moving-average crossover with similar speed.

**Harvey et al. (2018), "The Impact of Volatility Targeting", Journal of Portfolio Management.**
Read from https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf.
- Claim: for US equities 1927-2017, "The Sharpe ratio improves from 0.40 (unscaled) to between 0.48 and 0.51
  (volatility scaled)". They tie this to the "leverage effect" (volatility rises after falls), which they say
  "introduces some momentum". For bonds, currencies and commodities the effect on Sharpe is negligible.

**Backtest overfitting: Bailey, Borwein, Lopez de Prado and Zhu (2014), Notices of the AMS.**
Abstract at https://scholarworks.wmich.edu/math_pubs/40/.
- Claim: high backtest performance "is easily achievable after backtesting a relatively small number of
  alternative strategy configurations", and overfit picks can have negative, not just zero, results afterwards.
  Relevant because the lab is trying 144 versions.

### 2b. Intraday momentum on stock indexes (the bar sizes the lab is testing)

**Gao, Han, Li and Zhou (2018), "Market intraday momentum", Journal of Financial Economics 129(2).**
Abstract at https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414.
- Claim (SPY, 1993-2013): the first half-hour return (from the previous close) predicts the LAST half-hour return.
  Stronger on volatile, high-volume, recession and big-news days. Found in ten other ETFs too.
  Note: this is one specific half-hour window, not "any k bars".

**Baltussen, Da, Lammers and Martens (2021), "Hedging demand and market intraday momentum", JFE 142.**
Abstract at https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403.
- Claim (60+ futures incl. equity indexes, 1974-2020): the return up to the last 30 minutes predicts the last
  30 minutes; they link it to option dealers and leveraged ETFs hedging. Important detail: the effect "reverts
  over the next days". A rule that buys late-day strength and holds overnight could be on the wrong side of that.

**Li, Sakkas and Urquhart (2022), "Intraday time series momentum: Global evidence and links to market
characteristics", Journal of Financial Markets 57.** Abstract at
https://ideas.repec.org/a/eee/finmar/v57y2022ics138641812100001x.html.
- Claim (16 developed markets): intraday time series momentum is "economically sizable and statistically
  significant" in most countries in and out of sample; stronger when liquidity is low and volatility is high.
  Again the first-half-hour / last-half-hour pattern, not a k-bar rate-of-change rule.

**Zarattini, Aziz and Barbon (2024/2025), "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF
(SPY)".** Read from the PDF at
https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content
(listing: https://ideas.repec.org/p/chf/rpseri/rp2497.html).
- Rule: a "Noise Area" band around the open from the average move at that time of day over the last 14 days; long
  above it, short below it, checked only every half hour, flat by the close (no overnight). Costs: $0.0035/share
  commission and $0.001/share slippage.
- Their claims, 2007 to early 2024: the basic version (opposite band as stop, no sizing) made 178% total, 6.2% a
  year, Sharpe 0.61, max drop 21%, versus SPY buy-and-hold 227%, 7.2% a year, Sharpe 0.45, and had "worst daily
  return of -10.33%" and negative skew. Adding a VWAP / band trailing stop: Sharpe 1.24. Adding volatility-based
  sizing: 1,985% total, 19.6% a year, Sharpe 1.33, max drop 25%.
- Long vs short (their Q5): "Both the long and short legs of the strategy have contributed positively", the long
  leg "slightly more". Their Q21: only shorting in bear markets (below 100/150/200-day averages) gave up "a
  substantial portion of overall profitability".
- Look-back for the band barely changes Sharpe (1.23-1.50 across 5 to 90 days).
- Takeaway: their best intraday momentum result needed (1) a time-of-day-aware band, (2) a tight intraday exit,
  (3) volatility sizing and (4) no overnight holding. The reel's rule has none of these.
- Quantified Strategies' write-up of the same idea says it did not run its own tests and warns "slippage is not
  accounted for" (this conflicts with the paper's stated $0.001/share slippage).
  Source: https://quantifiedstrategies.substack.com/p/systematic-intraday-trend-following

**Mesfin (2026), "Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic
Falsification Study", arXiv 2605.04004.** Abstract at https://arxiv.org/abs/2605.04004.
- Claim: 14 intraday momentum signal families on MNQ, 5-minute bars, 2021-2025, walk-forward. "None passed all
  five" tests. Eleven families made only 0.07 to 1.50 points gross per trade, below a 2.0-point cost floor.
  The signal formulas are not on the abstract page, so it is not known whether a rate-of-change cross was one.
  Directly relevant warning: on MNQ, small intraday edges are easily eaten by costs (the lab uses 1.12 points).

**Opening-range breakout replication on NQ (MQL5 blog, 25 Sep 2026).** https://www.mql5.com/en/blogs/post/776235
- Not the same rule, but an independent check of a Zarattini/Aziz intraday paper on NQ CFDs, 2015-2026: gross
  +0.131 R per trade (matching the paper), net of spread/slippage +0.002 R. Their summary: "right about the
  pattern and wrong about the trade". Another example of an intraday NQ edge roughly equal to costs.

### 2c. Independent testers of rate-of-change / momentum rules on NQ / indexes

- **TradesViz shared backtest, NQ futures, daily bars, ROC(21) zero-line cross, long and short, 2022-10-11 to
  2025-10-10** (with 2 ATR stop, 3R target, 3 ATR trailing stop; $2.50/side + 1 tick):
  46 trades, profit factor 0.84, net -$26,285 on 1 contract, versus buy-and-hold +119.61%.
  **Longs: +$59,775 (profit factor 2.00). Shorts: -$86,060 (profit factor 0.14).** Small sample, different
  exits, short period; but the long/short split is striking.
  Source: https://www.tradesviz.com/shared/backtests/3cff12fd-9bef-4ee6-803e-7941ae1b48b9/
- **TradingView community "Momentum Strategy" (two momentum lines crossing zero).** The page gives rules but "no
  numeric backtest results"; the author tells users to "enter commission and slippage".
  Source: https://www.tradingview.com/script/XhCZbT4b-Momentum-Strategy
- **Not found:** no Kevin Davey, Quantified Strategies or Robot Wealth test of a rate-of-change threshold rule on
  NQ/ES/QQQ turned up in searches. (Liberated Stock Trader's ROC page returned "403 Forbidden" and was not read.)

---

## 3. Do shorts on stock indexes tend to lose?

- **Finominal / HedgeNordic (Rabener, 2023)**, US stocks 1927-2023 plus 5 other markets, monthly, no costs:
  "none of the four trend following strategies outperformed the US stock market"; long-only came close;
  short-term (1-month) long-short "performed worst"; internationally "long-short trend following strategies
  generated significantly lower Sharpe ratios than long-only". Their reason: stock bull markets are long and bear
  markets short, so trend shorts are hard to profit from.
  Source: https://hedgenordic.com/2023/06/trend-following-in-equities/
- **Robot Wealth (Dual Momentum review)**, opinion not a test: "a long only Dual Momentum strategy seems to perform
  better when applied to equities ... given the long-term upward bias".
  Source: https://robotwealth.com/dual-momentum-review/
- **TradesViz NQ ROC(21) daily** (above): shorts profit factor 0.14 versus longs 2.00.
- **Against that:** Moskowitz et al. and Hurst et al. use long-short and report positive results on nearly all
  equity index futures, with the biggest gains in crashes (2008). Zarattini et al. say their intraday short leg
  also made money (but their trades are same-day only).
- Plain reading: for slow (monthly) trend and for overnight-holding rules on stock indexes, the short side is
  usually the weak side outside of crashes. Same-day intraday shorts are the exception claimed in one paper.

---

## 4. Known pitfalls of this rule

1. **Choppy markets cause whipsaw.** Moskowitz et al. describe losses at sharp turning points (spring 2009).
   Robot Wealth's Hurst-exponent post on SPY (daily prices 1993-2016) found SPY "moderately mean reverting over
   short time periods" (lags up to about 20) and trending only at long lags (300-400).
   Source: https://robotwealth.com/demystifying-the-hurst-exponent-part-2/
   The lab's k = 10-50 bars on 15m-4h (hours to about a week) and daily k = 10/20 sit in that short zone.
2. **Most of the gain may just be "being long in a bull market".** Kim, Tse and Wald: without volatility
   scaling, time series momentum is about the same as buy-and-hold. The Finominal study: no version beat simply
   holding US stocks. So the result needs comparing with buy-and-hold and with "always long" over the same days,
   and longs and shorts need to be shown separately (the declaration already asks for this).
3. **Volatility-scaling choices.** The published edge comes partly from sizing positions by recent volatility
   (Moskowitz 40%/vol; Hurst 10% target; Harvey: Sharpe 0.40 -> 0.48-0.51 for equities). The lab scales the
   THRESHOLD by the standard deviation of M, but trades a FIXED 1 contract. That is a different thing: it controls
   how often signals fire, not how much risk each trade carries. A 1-contract test will not get the
   volatility-sizing benefit the papers report. Baltas and Kosowski's abstract (data 1974-2013) says "more
   efficient volatility estimation and price trend detection significantly reduce portfolio turnover", which
   lowers costs (no figure on the abstract page). Source: https://spiral.imperial.ac.uk/handle/10044/1/41472
4. **Look-back length matters, and short is weakest for equities.** In Moskowitz Panel C the 1-month look-back
   (t = 1.05) is the weakest for equity indexes; 6-12 months are strongest. Hurst et al.: shorter signals suffer
   most from delay. The lab's daily k = 50 (about 2.5 months) is the only version near the published horizons.
5. **Intraday momentum is a specific time-of-day effect.** The papers find the last half-hour predicted by earlier
   returns, and Baltussen et al. say it "reverts over the next days". A plain k-bar rule that holds overnight does
   not target that window and may hold through the reversal.
6. **Costs on MNQ.** Two independent NQ/MNQ checks (arXiv 2605.04004; the MQL5 ORB replication) found gross
   intraday edges roughly the size of costs. Fast versions (15m) will trade most and be hit hardest.
7. **Trying many versions.** 144 versions is many; Bailey et al. warn that the best of many backtests is often
   overfit. The neighbour-averaged pick and the family-wise luck tests in the declaration are the right defence.

---

## 5. What this suggests for judging the lab's result

- There is **no published test of the reel's exact rule** to match. Any positive result is the lab's own finding.
- The strongest outside evidence is for **slow** trend (months), long-short across many markets, **with volatility
  sizing**. The lab's version is fast, single-market and fixed-size, which is the part of the family with the
  weakest evidence. A weak or negative result on 15m/1h would match the literature, not contradict it.
- If anything passes, expect it to be the **daily (or slow 4h) long-only** version, and check that it beats simply
  holding MNQ over the same days (the declaration already includes buy-and-hold and theta = 0 baselines).
- Expect **shorts to lose** outside crash periods (2020, 2022). If the long-short version only works because of one
  crash year, the "without the best 1% of trades" and per-year tables should show it.
- A pass only on fast bars with small per-trade gains (a few points) should be treated with suspicion given the
  MNQ cost studies.
