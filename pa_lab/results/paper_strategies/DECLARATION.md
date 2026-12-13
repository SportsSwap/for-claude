# Published (SSRN / journal) strategies, tested as published (declared 2026-12-13, before any data was downloaded)

Asked for by the user: read SSRN and similar sites, take the best published strategy, make it. Rounds 1-7 picked
rules on our own early years. Here the PAPER picked the rules, in the year it was published, so every year after
publication is genuinely out of sample (the authors never saw it). Published anomalies lose about a third of
their return after publication on average (McLean & Pontiff 2016), so the post-publication years are the test.

Data: Yahoo Finance daily prices (adjusted close = total return incl. dividends; open/close for overnight tests),
ETFs from their start (SPY 1993, QQQ 1999, others 2002-2007). Cash = BIL (from 2007) else SHY.
Costs: 0.05% per change of position (ETF spread + commission), also shown at 0.10%.

## Strategies (rules exactly as published; no tuning)
S1 Faber (2007, SSRN 962461), "A Quantitative Approach to Tactical Asset Allocation": 5 asset classes equal weight
   (US stocks SPY, foreign stocks EFA, bonds IEF, real estate VNQ, commodities DBC); at each month end hold a class
   if its price is above its 10-month moving average, else that fifth in cash. Published with data to 2005.
S2 Antonacci (2012, SSRN 2042750), "Risk Premia Harvesting Through Dual Momentum" (Global Equities Momentum):
   month end: if SPY's 12-month return beats cash's, hold whichever of SPY / EFA had the higher 12-month return;
   otherwise hold bonds (AGG). Published 2012.
S3 Moreira & Muir (2017 JF; SSRN 2659431, 2015), "Volatility-Managed Portfolios", applied to the market (SPY):
   each month, exposure = c / last month's realized daily variance. Their c uses the whole sample (look-ahead,
   the point of Cederburg et al.'s critique), so the implementable version is used: c = the median of all
   PAST months' realized variance (expanding), exposure capped at 2x. Published 2015.
S4 Moskowitz, Ooi & Pedersen (2012 JFE), "Time Series Momentum", on SPY and QQQ: month end, hold the index if its
   past 12-month return beats cash's, else cash (long-only sign rule, 1x; the paper's short side and volatility
   scaling are left out for a cash account). Published 2012 (SSRN 2011).
S5 Cliff, Cooper & Gulen (2008, SSRN 1004081), "Return Differences between Trading and Non-trading Hours":
   hold SPY (and QQQ) overnight only, buy the close, sell the next open. Published 2008.
S6 Lucca & Moench (2015 JF; SSRN 1923197, 2011), "The Pre-FOMC Announcement Drift": hold SPY from the close the day
   before a scheduled FOMC announcement to the close of announcement day (daily-data version of their 2pm rule).
   Published 2011.
S7 McConnell & Xu (2008), "Equity Returns at the Turn of the Month": hold SPY from the last trading day of the
   month through the third trading day of the next month. Published 2008.
S8 Bouman & Jacobsen (2002 AER), "The Halloween Indicator": hold SPY November-April, cash May-October. Published 2002.

## Judging (post-publication years only, from the January after the publication year)
For each: post-publication CAGR, Sharpe, max drawdown, time invested, against buy-and-hold of the same asset(s)
(S1: equal-weight of the 5 assets monthly; S2: SPY; S3-S8: SPY / QQQ). A strategy "WORKS AFTER PUBLICATION" if its
post-publication Sharpe is above buy-and-hold's AND its max drawdown is smaller, with a stationary block bootstrap
(5,000 draws, 3-month blocks) p <= 0.10 for the Sharpe difference. Also shown: the in-sample (pre-publication) years,
and the published rule's neighbours (e.g. 8/9/11/12-month averages for S1) to check it is not a lucky setting.
The best one (most robust after publication) gets a Pine script. Intraday papers (Gao et al. 2018 intraday momentum;
Baltussen et al. 2021; Zarattini et al.) wait for the minute data (round 8).
