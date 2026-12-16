# PA Lab memory (2026-12-16 09:38)

Full details behind MEMORY.md (the short index). Built by pa_lab/scripts/make_ontology.py from pa_lab/ontology/curated.yaml. Sharpe = p1 / p2 / p3 at real MNQ cost unless noted; $ = 1 MNQ a year.

## Notes from the user

- The user trades MNQ from Sydney (GMT+11), is not a programmer, and wants plain words.
- Do NOT treat 'small bars (1-5 minute) fail' as a rule. The user disagrees (2026-12-16). Judge every idea on its own test with real costs, whatever the bar size; CE50 (1-3 minute) and the noise band (1-5 minute) are near-misses.
- The user trusts TradingView results (real CME futures) and wants them as a cross-check next to the lab's long-history tests.
- Before testing a new idea, check this file: has it (or something close) been tested, and what did it fail?

## What the user likes / doesn't like

- Likes: The Supertrend Day Trade and the Daily Fair Value Gap - the research bots were asked to find more like these two.
- Likes: Results checked on TradingView (real CME futures) next to the lab's long-history tests.
- Likes: Rules whose orders can be placed before bed (brackets, limits) or that act near the New York close (about 07:00-08:00 Sydney); the user is asleep 00:30-07:00 Sydney, during the New York open.
- Likes: Ideas from videos, Instagram posts, papers and strategy websites, tested honestly; original ideas made by combining parts of past strategies.
- Likes: Plain words, dollars per 1 MNQ contract.
- Likes: Pine scripts that work on any timeframe and any stock or future (asked for CE50, 13 Dec).
- Likes: Futures (MNQ) over stocks / ETFs that tie up a lot of money.
- Likes: Swing setups on 15m / 30m / 45m / 1h / 2h / 4h as well as day trades.
- Likes: Risk-to-reward, stop and exit settings optimised in every backtest.
- Likes: Tested scripts replacing untested ones on PA Lab, each card dated.
- Doesn't like: Writing off an idea because of its bar size (no 'small bars fail' rule).
- Doesn't like: Treating the map or past patterns as a rulebook - it is a guide used alongside judgement; every idea gets its own fair test.
- Doesn't like: Changes to PA Lab code or the scripts page without asking first.
- Doesn't like: Generic one-indicator strategies - wants more complex, combined strategies that actually work.

## Reusable building blocks (parts of past strategies that can be combined into new ideas)

Each block with the strategies that used it, best first (PASSED / NEAR-MISS / FAILED). A guide, not a rule: a block that failed in one strategy can still help in another.

- **ATR stop** (exit): Stop a set number of ATRs from the entry. Used by: Supertrend Day Trade (NQ 15m) (PASSED), QQQ noise band (intraday momentum) (NEAR-MISS), Supertrend Day Trade on 20m bars (NEAR-MISS), Chew 50 EMA two-touch + engulfing (NEAR-MISS), Hoffman Inventory Retracement Bar (NEAR-MISS); also in 10 failed (Daily Fair Value Gap (1h), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, Turtle Soup Plus One, ...)
- **Wide emergency stop only** (exit): A far-away disaster stop (e.g. 6 x ATR); the real exit is something else. Used by: IBS (close near the day's low) (NEAR-MISS), Volatility filter on the dip signal (NEAR-MISS); also in 1 failed (Combined dip signal (NQ+ES))
- **Tight / setup-bar stop** (exit): Stop just beyond the signal bar or a small fraction of ATR. Used by: no passed or near-miss yet; also in 6 failed (15-minute level breakout, First Candle Rule, Wickless candles (88% win-rate claim), 2 Breaks 1 Tap, ...)
- **Stop beyond the sweep extreme** (exit): Stop placed past the high/low that was swept. Used by: no passed or near-miss yet; also in 1 failed (ICT Silver Bullet)
- **Fixed R target (1-4R)** (exit): Take profit at a multiple of the risk. Used by: Chew 50 EMA two-touch + engulfing (NEAR-MISS), Hoffman Inventory Retracement Bar (NEAR-MISS), Al Brooks High 2 / Low 2 (NEAR-MISS); also in 17 failed (15-minute level breakout, Daily Fair Value Gap (1h), First Candle Rule, Wickless candles (88% win-rate claim), ...)
- **Exit on strength** (exit): Out when the close is above the 5-day average / prior high / RSI recovers. Used by: IBS (close near the day's low) (NEAR-MISS), Volatility filter on the dip signal (NEAR-MISS); also in 5 failed (Double 7s, RSI-25 with a second unit / TPS, Turnaround Tuesday (+IBS), NR7 long swing, ...)
- **Time stop** (exit): Out after N bars or days if nothing happened. Used by: Chew 50 EMA two-touch + engulfing (NEAR-MISS); also in 4 failed (15-minute level breakout, Daily Fair Value Gap (1h), Raschke Anti, ICT Silver Bullet)
- **Out by the close (day trade)** (exit): Flat at 16:00 New York. Used by: Supertrend Day Trade (NQ 15m) (PASSED), QQQ noise band (intraday momentum) (NEAR-MISS), CE50 opening range (Nasdaq) (NEAR-MISS), Supertrend Day Trade on 20m bars (NEAR-MISS); also in 4 failed (First Candle Rule, Supertrend Day Trade on 5m bars, Late-day momentum, Overnight range break/fade)
- **Break-even stop** (exit): Move the stop to the entry after 1R. Used by: Chew 50 EMA two-touch + engulfing (NEAR-MISS), Al Brooks High 2 / Low 2 (NEAR-MISS); also in 5 failed (2 Breaks 1 Tap, Raschke Holy Grail, Trader DNA 10/30 EMA + Heikin-Ashi, Trader DNA CCI sister, ...)
- **Trailing stop** (exit): Stop follows price (EMA, ATR or swing). Used by: QQQ noise band (intraday momentum) (NEAR-MISS), CE50 opening range (Nasdaq) (NEAR-MISS), Chew 50 EMA two-touch + engulfing (NEAR-MISS), Hoffman Inventory Retracement Bar (NEAR-MISS); also in 4 failed (Raschke Holy Grail, Trader DNA CCI sister, Raschke Anti, ICT Silver Bullet)
- **Exit on opposite signal** (exit): Close (and maybe reverse) on the opposite signal. Used by: Supertrend Day Trade (NQ 15m) (PASSED)
- **Trend filter (EMA / SMA)** (filter): Only buy above (sell below) a long moving average. Used by: Supertrend Day Trade (NQ 15m) (PASSED), Faber GTAA 10-month MA (NEAR-MISS), Supertrend Day Trade on 20m bars (NEAR-MISS), Chew 50 EMA two-touch + engulfing (NEAR-MISS), Hoffman Inventory Retracement Bar (NEAR-MISS), Al Brooks High 2 / Low 2 (NEAR-MISS); also in 7 failed (Wickless candles (88% win-rate claim), Chart and calendar rules (search rounds 1-4), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, ...)
- **Higher-timeframe agreement** (filter): The bigger chart must point the same way. Used by: Hoffman Inventory Retracement Bar (NEAR-MISS); also in 4 failed (2 Breaks 1 Tap, Trader DNA 10/30 EMA + Heikin-Ashi, TTM Squeeze swing, Supertrend Day Trade with filters)
- **Volatility filter** (filter): Trade only when volatility (VIX / range) is high or low. Used by: Volatility filter on the dip signal (NEAR-MISS), Pension 60/40 month-end rebalancing (NEAR-MISS); also in 4 failed (Late-day momentum, MAC(5) 4-day index reversal, TTM Squeeze swing, Supertrend Day Trade with filters)
- **Time-of-day window** (filter): Only take trades in set hours (e.g. 09:30-13:45 New York). Used by: Supertrend Day Trade (NQ 15m) (PASSED), QQQ noise band (intraday momentum) (NEAR-MISS), CE50 opening range (Nasdaq) (NEAR-MISS), Chew 50 EMA two-touch + engulfing (NEAR-MISS), Hoffman Inventory Retracement Bar (NEAR-MISS); also in 4 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, ICT Silver Bullet)
- **Skip news days** (filter): No trades on CPI / jobs / FOMC days. Used by: no passed or near-miss yet; also in 1 failed (Daily Fair Value Gap (1h))
- **Close location (IBS)** (filter): Where the bar closed inside its range. Used by: IBS (close near the day's low) (NEAR-MISS); also in 1 failed (Turnaround Tuesday (+IBS))
- **Liquidity sweep first** (filter): Price must first run a prior high/low. Used by: no passed or near-miss yet; also in 3 failed (Turtle Soup Plus One, Oops gap reversal, ICT Silver Bullet)
- **Stop entry (price must resume)** (entry): Enter on a buy/sell stop beyond the trigger bar. Used by: Hoffman Inventory Retracement Bar (NEAR-MISS), Al Brooks High 2 / Low 2 (NEAR-MISS); also in 8 failed (Turtle Soup Plus One, NR7 / inside-day bracket, Oops gap reversal, Break yesterday's high/low, ...)
- **Limit entry at a level** (entry): Resting limit order at a level (FVG edge, wickless open, yesterday's high). Used by: no passed or near-miss yet; also in 4 failed (Daily Fair Value Gap (1h), Wickless candles (88% win-rate claim), Fade yesterday's high/low, Daily FVG on 1993-2012)
- **Enter at the bar's close** (entry): Enter at the close of the signal bar. Used by: Supertrend Day Trade (NQ 15m) (PASSED), CE50 opening range (Nasdaq) (NEAR-MISS), Supertrend Day Trade on 20m bars (NEAR-MISS), IBS (close near the day's low) (NEAR-MISS); also in 4 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, Supertrend Day Trade on 5m bars)
- **Long only** (entry): Buys only, no sells. Used by: Volatility-managed QQQ (NEAR-MISS), Faber GTAA 10-month MA (NEAR-MISS), IBS (close near the day's low) (NEAR-MISS), Volatility filter on the dip signal (NEAR-MISS); also in 11 failed (Chart and calendar rules (search rounds 1-4), Antonacci Dual Momentum (GEM), 12-month time-series momentum, Double 7s, ...)
- **Size by volatility** (sizing): Exposure shrinks when recent volatility is high. Used by: Volatility-managed QQQ (NEAR-MISS); also in 1 failed (Supertrend Day Trade with filters)
- **Scale in (second unit)** (sizing): Add a unit if the dip deepens. Used by: no passed or near-miss yet; also in 1 failed (RSI-25 with a second unit / TPS)

## PASSED (1)

- **Supertrend Day Trade (NQ 15m)** - PASSED · 15 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 0.93 / 1.41 / 1.12 · $1,565/yr · failed: Confirmation markets (2 of 3), Works on the S&P 500 too · from: "How to find trading strategies" video
  Passed every test of the strategy search and the independent audit matched, but it did NOT confirm on DAX, Nikkei or Russell (0 of 3) - a check added on 14 Dec. Treat as the lab's best candidate, paper trade first. Supertrend(10, 3) flip at a 15-minute close, buy above / sell below the 200 EMA, stop 1 x ATR(14), exit on the opposite signal or 16:00, entries 09:30-13:45. ~79 trades a year, 36% winners, family-wise shu...
  File: pa_lab/results/strategy_search/README.md

## NEAR-MISS (11)

- **QQQ noise band (intraday momentum)** - NEAR-MISS · 1 minute, 5 minutes · QQQ (ETF), Nasdaq-100 (MNQ / NQ), SPY (ETF) · failed: Works on the S&P 500 too · from: QQQ noise-band options rules (screenshots)
  Breakout of a 20-day noise band around the open, checked every 10 minutes. The direction call is real on QQQ (beats random directions every test): as written +7.7% / +36.7% / +12.6%, best from 2013-21 +30.4% / +21.0% / +8.7%, worst drop 8.4%. But buying 1-3 day options on it lost in most years, and on SPY it was flat or losing. Results are % sums on QQQ shares, not Sharpe.
  File: pa_lab/tradingview/README.md
- **CE50 opening range (Nasdaq)** - NEAR-MISS · 1 minute, 3 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.52 / 0.55 / 1.42 · $1,670/yr · failed: Survives real MNQ costs, Works on the S&P 500 too, Sharpe 0.5 in p2 · from: CE50 opening-range reel
  08:30-09:30 range and its middle; the 09:30-09:33 candle's close decides buy/sell; stop past the range, trailed behind 15m swings; out 16:00. Passed at lab costs (luck test p 0.023), all 36 versions positive, but at REAL MNQ cost about +$23,400 over 2013-26 with $20,100 of it in 2023-26; 2013-22 only +$2,200. Without the best 1% of trades it loses. S&P failed. No-filter version at 0.005% lab cost. With the video's ou...
  File: pa_lab/results/ce50/DECLARATION.md
- **Volatility-managed QQQ** - NEAR-MISS · Monthly (hold months) · QQQ (ETF), SPY (ETF) · failed: Luck test (shuffled market), Works on the S&P 500 too · from: Moreira & Muir 2017 - Volatility-Managed Portfolios
  Monthly exposure = c / last month's variance (cap 2x). QQQ 2016-2026 +20.4% a year, Sharpe 0.83, worst drop -24% vs holding +18.2%, 0.76, -35%. Better on all three but bootstrap p 0.31; on SPY it did not beat holding.
  File: pa_lab/results/paper_strategies/README.md
- **Faber GTAA 10-month MA** - NEAR-MISS · Monthly (hold months) · 5 asset-class ETFs (SPY EFA IEF VNQ DBC) · failed: Beats holding the index, Luck test (shuffled market) · from: Faber 2007 - Tactical Asset Allocation (GTAA)
  2008-2026: 4.9% a year, Sharpe 0.47, worst drop -15% vs holding 6.0%, 0.38, -46%. Far smaller drops, bootstrap p 0.26.
  File: pa_lab/results/paper_strategies/README.md
- **Supertrend Day Trade on 20m bars** - NEAR-MISS · 10 minutes, 20 minutes, 30 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.76 / 1.80 / 0.44 · $1,250/yr · failed: Sharpe 0.5 in p3 · from: "How to find trading strategies" video
  Robust pick across 10/20/30m was 20m; p3 Sharpe 0.44 just below 0.5. 1 MNQ +$17,496 over 2013-26. Shows the 15m rule holds on bigger bars (20m, 30m) but not smaller (10m p1 0.18).
  File: pa_lab/results/research_bots/bot_a/supertrend_bar_sizes/RESULTS.md
- **IBS (close near the day's low)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 1.84 / 1.03 / 1.83 · $3,307/yr · failed: Luck test (shuffled market), Deflated Sharpe · from: Pagonidis 2013 - The IBS effect, Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS)
  Buy at the close when it is in the bottom 20% of the day's range; out at the first close above the 5-day average or after 15 days; 6 x ATR emergency stop. Best of all round 3. Profitable on Nikkei and Russell unchanged (DAX flat). Fails the day-shuffle family-wise test (p 0.77) and deflated Sharpe (0.76): part of it is just the market's upward drift.
  File: pa_lab/results/research_bots/round3/d1_dip/ibs/RESULTS.md
- **Volatility filter on the dip signal** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.24 / 1.57 / 1.94 · $2,048/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe · from: Bollerslev et al. 2009 - Variance risk premia, Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS)
  Kept the better half of the combined dip trades, very strong 2021-26, worst drop only $2,217 - but ~70 trades a period cannot be told apart from luck (shuffle p 0.20).
  File: pa_lab/results/research_bots/round3/d1_dip/vol_filter/RESULTS.md
- **Pension 60/40 month-end rebalancing** - NEAR-MISS · Daily (hold days) · S&P 500 (MES / ES), Nasdaq-100 (MNQ / NQ) · Sharpe 0.85 / 0.76 / 0.31 · $815/yr · failed: Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Beats holding the index · from: Harvey
  Trade the stocks-vs-bonds month-to-date gap that pension funds must rebalance. Best near-miss of D2 on MES: +$901 / +$1,032 / +$507 a year, shuffle p 0.745. MES (S&P) pick; on MNQ the pick had too few trades.
  File: pa_lab/results/research_bots/round3/d2_flows/pension_rebalance/RESULTS.md
- **Chew 50 EMA two-touch + engulfing** - NEAR-MISS · 1 hour · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.90 / 0.68 / 1.12 · $1,238/yr · failed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe · from: Chew 50 EMA two-touch + engulfing
  Good on Nasdaq in all three periods but long-biased (buys $13,251 / sells $3,993) and a reshuffled market's best version does as well (re-pick p 0.16). The cash-hours filter removed losers in p1 but winners after 2021 (p1 luck).
  File: pa_lab/results/research_bots/round3/s1_pullbacks/chew_50ema/RESULTS.md
- **Hoffman Inventory Retracement Bar** - NEAR-MISS · 30 minutes, 2 hours · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.90 / 0.72 / 1.42 · $923/yr · failed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe, t-test with allowance · from: Hoffman Inventory Retracement Bar
  30m bars, steep EMA slope, 2h trend agrees, cash hours, 1R, 2 ATR stop, EMA trail. Balanced buys/sells ($6,320 / $6,537); its filters removed losers in BOTH p1 and p2+p3. Still, luck re-pick p 0.075 (needs 0.05); S&P p3 flat. Best near-miss of S1.
  File: pa_lab/results/research_bots/round3/s1_pullbacks/hoffman_irb/RESULTS.md
- **Al Brooks High 2 / Low 2** - NEAR-MISS · 2 hours · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.81 / -0.70 / 1.04 · $339/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Works on the S&P 500 too, Luck test (shuffled market) · from: Al Brooks High 2 / Low 2
  Second entry beats first entry in every period (Brooks was right about that) but not enough to pay; p2 lost.
  File: pa_lab/results/research_bots/round3/s2_setups/brooks_h2/RESULTS.md

## FAILED (42)

- **15-minute level breakout** - FAILED · 15 minutes · Sharpe 0.17 / 1.27 / 0.72 · failed: Backward check 2013-2021, Works on the S&P 500 too · from: Price-action rulebook (the lab's first project)
  Close through a level of 3 swing points; stop beyond the swing; 1R target; out after 96 bars. Great 2022-2026 on the sealed final test (NQ +$112k on 9...
  File: pa_lab/tradingview/README.md
- **Daily Fair Value Gap (1h)** - FAILED · 1 hour, Daily (hold days) · Sharpe 0.09 / 1.13 / 1.01 · failed: Backward check 2013-2021, Old-years gate (Yahoo 1993-2012) · from: Price-action rulebook (the lab's first project)
  Limit order at the near edge of a 3-day fair value gap, stop past the far edge, 3R target, 96 hourly bars. Strong 2022-2026, about break-even 2013-202...
  File: pa_lab/tradingview/README.md
- **Funnel and walk-forward on TQQQ** - FAILED · 15 minutes, 1 hour · failed: Profitable in p2 and p3 · from: Price-action rulebook (the lab's first project)
  12,916 funnel versions and 5,216 walk-forward versions on rebuilt TQQQ: nothing carried over (D44-D45).
  File: pa_lab/decisions.md
- **First Candle Rule** - FAILED · 1 minute, 5 minutes · $-1,550/yr · failed: Sharpe 0.5 in p3, Beats random directions, Works on the S&P 500 too, Profitable in p2 and p3 · from: First Candle Rule video
  09:30-09:35 range, FVG on the break, retest, engulfing candle, 3R. One NQ contract: -$25,327 (2013-Sep 21, 19% winners) / +$8,033 / -$4,385; random di...
  File: pa_lab/results/first_candle_rule/declaration.md
- **Wickless candles (88% win-rate claim)** - FAILED · 1 minute, 5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days) · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Survives real MNQ costs · from: "88%+ winrate entry model" (wickless candles)
  Limit order at a wickless candle's open in the trend. The video's version won 45-60% of trades, not 88% (about 89% of levels get tapped within 50 bars...
  File: pa_lab/results/wickless/declaration.md
- **2 Breaks 1 Tap** - FAILED · 1 minute, 5 minutes, 15 minutes, 30 minutes, 1 hour, 4 hours · Sharpe 0.24 / 0.68 / 0.70 · failed: Luck test (shuffled market), Deflated Sharpe, Sharpe 0.5 in p2, Survives real MNQ costs · from: "2 Breaks 1 Tap" video (+224R in 5 weeks)
  Break of structure, dip back into the zone, enter on the second break; 4h FVG direction. The video's settings never made money with real exits (its '+...
  File: pa_lab/results/two_breaks/DECLARATION.md
- **Chart and calendar rules (search rounds 1-4)** - FAILED · Daily (hold days), 1 hour, 5 minutes · failed: Luck test (shuffled market), Beats holding the index · from: "How to find trading strategies" video
  11+5 families (EMA cross, Donchian, momentum, RSI, Bollinger, ORB, intraday momentum, gaps, pairs, dips, down streaks, FOMC/NFP/CPI, pre-holiday), ~5,...
  File: pa_lab/results/strategy_search/README.md
- **12 indicators with ATR stops (search round 5)** - FAILED · 5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days) · failed: Luck test (shuffled market) · from: "How to find trading strategies" video
  ~31,000 versions, 168 picks, 19 held up, 10 beat buy-and-hold; then the slot shuffle (rounds 6-7) left one survivor: the Supertrend Day Trade.
  File: pa_lab/results/strategy_search/README.md
- **Supertrend Day Trade on 5m bars** - FAILED · 5 minutes · Sharpe -0.39 / 0.74 / 0.39 · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs · from: "How to find trading strategies" video
  Same rule on 5-minute bars: about 186 trades a year and costs eat it.
  File: pa_lab/results/research_bots/bot_a/supertrend_bar_sizes/RESULTS.md
- **Antonacci Dual Momentum (GEM)** - FAILED · Monthly (hold months) · failed: Beats holding the index · from: Antonacci 2012 - Dual Momentum (GEM)
  2013-2026: 8.0%, Sharpe 0.47 vs SPY 14.1%, 0.77.
  File: pa_lab/results/paper_strategies/README.md
- **12-month time-series momentum** - FAILED · Monthly (hold months) · failed: Beats holding the index · from: Moskowitz
  SPY 10.2% / 0.60 vs 14.1% / 0.77; QQQ 16.7% / 0.81 vs 18.8% / 0.84.
  File: pa_lab/results/paper_strategies/README.md
- **Overnight-only holding** - FAILED · Overnight hold · failed: Survives real MNQ costs, Beats holding the index · from: Cliff
  Loses after 0.05% costs; even near zero cost below holding.
  File: pa_lab/results/paper_strategies/README.md
- **Pre-FOMC drift** - FAILED · Daily (hold days) · failed: Profitable in p2 and p3 · from: Lucca & Moench 2011/15 - Pre-FOMC drift
  2013-2026: SPY -0.3% / Sharpe -0.65; QQQ 0.8% / -0.22. Did not survive publication.
  File: pa_lab/results/paper_strategies/README.md
- **Turn of the month** - FAILED · Daily (hold days) · failed: Beats holding the index · from: McConnell & Xu 2008 - Turn of the month
  2009-2026: SPY 2.2% / 0.15; QQQ 4.0% / 0.33.
  File: pa_lab/results/paper_strategies/README.md
- **Halloween (Nov-Apr)** - FAILED · Monthly (hold months) · failed: Beats holding the index · from: Bouman & Jacobsen 2002 - Halloween indicator
  2003-2026: SPY 6.0% / 0.38; QQQ 6.4% / 0.37.
  File: pa_lab/results/paper_strategies/README.md
- **Late-day momentum** - FAILED · 30 minutes · Sharpe 0.11 / - / - · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs · from: Baltussen et al. 2021 - Hedging demand and intraday momentum
  First half hour predicts the last half hour. Too weak after costs in 2013-21; every version lost in 2024-26 (the last hour now tends to reverse).
  File: pa_lab/results/research_bots/bot_a/late_day_momentum/RESULTS.md
- **Overnight drift at the European open** - FAILED · Overnight hold · Sharpe -0.42 / - / - · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs · from: Boyarchenko et al. 2023 - Overnight drift
  Real before costs in 2013-21 (Sharpe 1.28) but ~1.5 bp a night is less than the ~4 bp MNQ round trip; gone after 2020 even before costs.
  File: pa_lab/results/research_bots/bot_a/overnight_drift/RESULTS.md
- **Supertrend Day Trade on DAX / Nikkei / Russell** - FAILED · 15 minutes · failed: Confirmation markets (2 of 3) · from: "How to find trading strategies" video
  Unchanged rule: DAX -16.3% (Sharpe -0.26), Nikkei -13.6% (-0.30), Russell -25.5% (-0.60). 0 of 3. Two independent codes agree.
  File: pa_lab/results/confirmation_markets/TRIALS.md
- **Turtle Soup Plus One** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012) · from: Turtle Soup Plus One (Street Smarts, 1995)
  Failed break of a 20-day low/high. QQQ 1999-2012 Sharpe -0.44, SPY -0.27; 0/1 of 12 versions positive.
  File: pa_lab/results/research_bots/bot_b/turtle_soup/daily_screen.md
- **NR7 / inside-day bracket** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012) · from: NR7 / narrow-range day (Crabel 1990)
  OCO bracket after the narrowest day of 7. QQQ Sharpe -0.17, SPY -0.14.
  File: pa_lab/results/research_bots/bot_b/nr7_bracket/daily_screen.md
- **Oops gap reversal** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012), Works on the S&P 500 too · from: "Oops" gap reversal
  Gap beyond yesterday's extreme that comes back. QQQ Sharpe 0.34 but SPY -0.55.
  File: pa_lab/results/research_bots/bot_b/oops/daily_screen.md
- **Fade yesterday's high/low** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Limit orders at yesterday's high/low. Sharpe -4.48 (QQQ), -3.70 (SPY): loses even before costs.
  File: pa_lab/results/research_bots/bot_b/pdhl_fade/daily_screen.md
- **Break yesterday's high/low** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Stop orders through yesterday's high/low. Sharpe -0.75 / -0.67. Neither fading nor breaking yesterday's extremes pays.
  File: pa_lab/results/research_bots/bot_b/pdhl_break/daily_screen.md
- **Narrow week bracket** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Bracket the next week after a narrow week. QQQ -0.13, SPY -0.37.
  File: pa_lab/results/research_bots/bot_b/week_nr/daily_screen.md
- **Daily FVG on 1993-2012** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012) · from: Price-action rulebook (the lab's first project)
  Reference run of the lab's Daily FVG on never-used years: QQQ 1999-2012 Sharpe -0.00, SPY 1993-2012 -0.32. Its strong 2024-26 looks like the odd perio...
  File: pa_lab/results/research_bots/bot_b/fvg_reference/daily_screen.md
- **Overnight range break/fade** - FAILED · 1 minute, Daily (hold days) · Sharpe 0.12 / - / - · $548/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Orders at 08:00 on the 18:00-07:59 range. Earns a little before costs (0.46 at 0.005%); real MNQ costs take it.
  File: pa_lab/results/research_bots/bot_b/on_range/p1_screen.md
- **First-hour range break/fade** - FAILED · 1 minute · Sharpe -0.12 / - / - · $27/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Break of the first-hour range at 10:30: 0.51 at 0.005% cost but -0.12 at real cost.
  File: pa_lab/results/research_bots/bot_b/ib_range/p1_screen.md
- **Weekend gap at the Sunday reopen** - FAILED · 1 minute · Sharpe 0.23 / - / - · $259/yr · failed: First screen (p1 Sharpe 0.3)
  Follow a gap of at least 0.1 ATR, out Monday 16:00. p1 0.23 < 0.3.
  File: pa_lab/results/research_bots/bot_b/weekend_gap/p1_screen.md
- **Double 7s** - FAILED · Daily (hold days) · Sharpe 1.43 / 0.06 / 1.07 · $3,046/yr · failed: Sharpe 0.5 in p2, Luck test (shuffled market), Deflated Sharpe, t-test with allowance · from: Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS)
  Buy a 7-day low, sell a 7-day high. Worst drop $12,868 on 1 MNQ.
  File: pa_lab/results/research_bots/round3/d1_dip/double7/RESULTS.md
- **3-Day High/Low and Multiple Days Down** - FAILED · Daily (hold days) · Sharpe 1.27 / 0.11 / 0.19 · $1,175/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Beats holding the index · from: Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS)
  File: pa_lab/results/research_bots/round3/d1_dip/three_day_hl/RESULTS.md
- **RSI-25 with a second unit / TPS** - FAILED · Daily (hold days) · Sharpe 0.94 / 0.31 / 0.98 · $1,413/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Luck test (shuffled market), Beats holding the index · from: Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS)
  File: pa_lab/results/research_bots/round3/d1_dip/rsi25_tps/RESULTS.md
- **Turnaround Tuesday (+IBS)** - FAILED · Daily (hold days) · Sharpe 1.28 / 1.57 / -0.71 · $809/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (shuffled market) · from: Turnaround Tuesday with IBS
  Only 2 trades in p3.
  File: pa_lab/results/research_bots/round3/d1_dip/turnaround_tue/RESULTS.md
- **NR7 long swing** - FAILED · Daily (hold days) · Sharpe 1.38 / -0.32 / 0.25 · $866/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (shuffled market), Beats holding the index · from: NR7 / narrow-range day (Crabel 1990)
  File: pa_lab/results/research_bots/round3/d1_dip/nr7/RESULTS.md
- **Combined dip signal (NQ+ES)** - FAILED · Daily (hold days) · Sharpe 1.30 / 0.84 / 0.31 · $1,862/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe · from: Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS), Quantpedia multi-asset pullback study
  File: pa_lab/results/research_bots/round3/d1_dip/dip_ensemble/RESULTS.md
- **FOMC even weeks 2/4/6** - FAILED · Daily (hold days) · Sharpe 1.02 / 0.18 / -0.08 · $400/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market) · from: Cieslak et al. 2019 - Stock returns over the FOMC cycle
  Real in 1993-2012 and 2013-21, faded after 2021 (placebo dates did as well).
  File: pa_lab/results/research_bots/round3/d2_flows/fomc_cycle/RESULTS.md
- **MAC(5) 4-day index reversal** - FAILED · Daily (hold days) · Sharpe 1.08 / -0.37 / -0.31 · $-137/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market) · from: Baltussen
  Weighted 4-day contrarian rule. MNQ +$1,890 / -$1,211 / -$1,091 a year.
  File: pa_lab/results/research_bots/round3/d2_flows/mac_reversal/RESULTS.md
- **Raschke Holy Grail** - FAILED · 4 hours · Sharpe 0.71 / 0.11 / 0.70 · $446/yr · failed: Sharpe 0.5 in p2, Works on the S&P 500 too, Luck test (shuffled market) · from: Holy Grail (Street Smarts, 1995)
  ADX > 30, first pullback to the 20 EMA, buy stop. 4h pick; S&P lost in p2 and p3.
  File: pa_lab/results/research_bots/round3/s1_pullbacks/holy_grail/RESULTS.md
- **Trader DNA 10/30 EMA + Heikin-Ashi** - FAILED · 4 hours · Sharpe 0.45 / -0.17 / -0.69 · $95/yr · failed: Profitable in p2 and p3, Luck test (shuffled market) · from: Trader DNA 10/30 EMA + Heikin-Ashi
  File: pa_lab/results/research_bots/round3/s1_pullbacks/dna_ema_ha/RESULTS.md
- **Trader DNA CCI sister** - FAILED · 4 hours · Sharpe 0.84 / -0.22 / 0.45 · $214/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (shuffled market) · from: Trader DNA 10/30 EMA + Heikin-Ashi
  File: pa_lab/results/research_bots/round3/s1_pullbacks/dna_cci/RESULTS.md
- **Raschke Anti** - FAILED · 4 hours · Sharpe 0.94 / 0.95 / 0.02 · $320/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market) · from: Raschke "Anti" setup
  File: pa_lab/results/research_bots/round3/s1_pullbacks/raschke_anti/RESULTS.md
- **TTM Squeeze swing** - FAILED · 1 hour, 2 hours, 4 hours · Sharpe 0.71 / -0.19 / -0.55 · $144/yr · failed: Profitable in p2 and p3, Luck test (shuffled market), t-test with allowance · from: TTM Squeeze
  2h pick: +$550/yr 2013-21, -$1,550/yr Aug 2024-Nov 2026.
  File: pa_lab/results/research_bots/round3/s2_setups/ttm_squeeze/RESULTS.md
- **ICT Silver Bullet** - FAILED · 1 minute, 5 minutes · Sharpe 0.27 / 0.60 / -0.55 · $20/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs · from: ICT Silver Bullet (JadeCap version)
  Overnight sweep, then the first gap after 10:00 NY. Dead at the first screen. The sweep helped a little in 2013-21, not reliably after.
  File: pa_lab/results/research_bots/round3/s2_setups/silver_bullet/RESULTS.md

## NOT TESTED (4)

- **Supertrend Day Trade with filters** - NOT TESTED · 15 minutes · Nasdaq-100 (MNQ / NQ) · from: Gao et al. 2018 - Market intraday momentum, Baltussen et al. 2021 - Hedging demand and intraday momentum
  The survivor plus a busy-day filter, a first-half-hour direction filter and risk sizing. Waiting for round 8.
- **Same-half-hour periodicity** - NOT TESTED · 30 minutes · Nasdaq-100 (MNQ / NQ)
  Not tested: the reason fails at the index level (negative in Baltussen et al. Table 4).
- **VWAP trend** - NOT TESTED · 5 minutes · Nasdaq-100 (MNQ / NQ)
  Not tested: no real volume in the CFD data.
- **Round numbers** - NOT TESTED · 5 minutes · Nasdaq-100 (MNQ / NQ)
  Not run: contested for indices, and limit fades already lost.
  File: pa_lab/results/research_bots/bot_b/IDEAS.md

## Patterns seen across tests (evidence, not laws)

- **Wide stops beat tight stops**: 2 x ATR stops beat 1 x ATR; stops smaller than ~1 ATR did worse (wickless); tight setup-bar stops with 3-4R targets were rarely near the top. (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Wickless candles (88% win-rate claim), ICT Silver Bullet, TTM Squeeze swing)
- **No tight stops on mean reversion**: Dip-buying works better with an exit on strength (close above the 5-day average) and only a wide emergency stop. A stop takes you out right before the bounce. (for: IBS (close near the day's low), Volatility filter on the dip signal, Combined dip signal (NQ+ES))
- **Targets - modest in pullbacks, wide in breakouts**: Pullback picks kept choosing a 1-2R target with a trail; the S2 grid found bigger targets (3R, 4R or none) better on average. Above about 5R the target stops mattering (Daily FVG study). (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Raschke Holy Grail, TTM Squeeze swing, Daily Fair Value Gap (1h))
- **Break-even does nothing; 1R trails and time stops hurt (intraday setups)**: In all three S2 ideas: break-even at 1R had no measurable effect; trailing by 1R and time stops hurt. (In the S1 pullbacks an EMA/ATR trail did recur in the picks.) (for: TTM Squeeze swing, Al Brooks High 2 / Low 2, ICT Silver Bullet; against: Hoffman Inventory Retracement Bar)
- **A filter must remove losers after the pick too**: Filters chosen on 2013-2021 often removed losers then and winners later. Check the removed trades in p2+p3, not just p1. (for: Chew 50 EMA two-touch + engulfing, Pension 60/40 month-end rebalancing, CE50 opening range (Nasdaq); against: Hoffman Inventory Retracement Bar)
- **Long-only results are often just the market going up**: Dip and calendar rules on US indices made money in almost every version, but a shuffled market that keeps the upward drift does nearly as well. Always split buys vs sells and compare with holding the index. (for: IBS (close near the day's low), Combined dip signal (NQ+ES), Chart and calendar rules (search rounds 1-4), Chew 50 EMA two-touch + engulfing, FOMC even weeks 2/4/6, 12-month time-series momentum, RSI-25 with a second unit / TPS)
- **Published effects fade after publication**: Paper effects were real in the papers' years and faded after 2021 or after publication (expect ~1/3 to ~58% less). (for: FOMC even weeks 2/4/6, Pension 60/40 month-end rebalancing, MAC(5) 4-day index reversal, Pre-FOMC drift, Turn of the month, Overnight drift at the European open, Late-day momentum, Halloween (Nov-Apr))
- **Try enough versions and luck looks like skill**: With 100,000+ versions, a reshuffled patternless market produces picks just as good (S1: best shuffled p2+p3 Sharpe 1.06-2.06). Random-walk picks still passed the p1 screen with Sharpes 0.36-0.90. (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Al Brooks High 2 / Low 2, 2 Breaks 1 Tap, IBS (close near the day's low), Volatility filter on the dip signal)
- **Video claims overstate**: '88% win rate' was 45-60%; '+224R in 5 weeks' counted each trade at its best price; JadeCap '70%' tested at 41%. Only ~10 of 70 creator strategies made money when someone else coded them. (for: Wickless candles (88% win-rate claim), 2 Breaks 1 Tap, ICT Silver Bullet, First Candle Rule, CE50 opening range (Nasdaq))
- **The older years are the real test**: Rules that shone in 2022-2026 (Breakout 15m, Daily FVG) lost in 2013-2021 or 1993-2012. The 2023-26 Nasdaq boom flatters almost everything. (for: 15-minute level breakout, Daily Fair Value Gap (1h), Daily FVG on 1993-2012, CE50 opening range (Nasdaq), 2 Breaks 1 Tap)
- **Where the bar closes matters more than the pattern**: IBS (close near the low) was the only dip rule whose extra edge survived the t-test after a 275,000-trial allowance, and it held on Nikkei and Russell. (for: IBS (close near the day's low), Turnaround Tuesday (+IBS))
- **Second entries beat first entries**: Brooks' H2 beat H1 in every period - real, but not big enough to pay after costs. (for: Al Brooks High 2 / Low 2)
- **Liquidity sweep and stop beyond it help a little**: In the Silver Bullet the sweep-first rule helped in 2013-21 and the stop beyond the sweep was the best stop; neither was reliable after 2021. (for: ICT Silver Bullet, Turtle Soup Plus One, Oops gap reversal)
- **Sizing by volatility smooths, does not create, an edge**: Volatility-managed QQQ had smaller drops and a slightly better Sharpe than holding, but could be luck; the papers warn many vol-managed versions fail out of sample. (for: Volatility-managed QQQ, Volatility filter on the dip signal)
- **Yesterday's high/low is not a level that pays**: Both fading and breaking yesterday's high/low lost before costs on 1993-2012 QQQ/SPY. (for: Fade yesterday's high/low, Break yesterday's high/low, Narrow week bracket, NR7 / inside-day bracket)
- **One market is not enough**: The lab's best rule (Supertrend NQ 15m) lost on DAX, Nikkei and Russell; most S1/S2 picks fell apart on the S&P. IBS was the exception. (for: Supertrend Day Trade on DAX / Nikkei / Russell, Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing; against: IBS (close near the day's low))

## Trading and mindset rules from the research

- **Assume discretionary day trading loses**: Of Brazilian mini-index day traders who kept going over 300 days, 97% lost money, with no sign of learning. Keep to tested, mechanical rules. (source: "Day Trading for a Living?" (Chague et al. 2019))
- **Daily loss limit, no getting it back**: Traders who lost in the morning took bigger risks in the afternoon and paid for it. Stop for the day after the max loss (or 2 losses). (source: Coval & Shumway 2005 - afternoon risk after morning losses)
- **No sizing up after wins either**: Size comes from the plan, not today's P&L. (source: Liu et al. 2010 - house-money effect)
- **Place the bracket when you enter; never widen a stop**: Investors and even pro floor traders hold losers too long and sell winners too early. Pre-set exits remove that. (source: Disposition effect and over-trading papers)
- **Trade less**: The most active traders earned 11.4% a year vs 17.9% for the market, mostly from costs. A jump in trade count is a warning sign. (source: Disposition effect and over-trading papers, Novy-Marx & Velikov 2016 - anomalies and trading costs)
- **No decisions when short of sleep - use orders placed before bed**: Sleep loss pushes people to riskier choices. For a Sydney trader, prefer bracket orders before bed and close-based signals after waking (daily-close rules fire about 08:00 Sydney in summer). (source: Venkatraman et al. 2011 - sleep loss and risk)
- **Write the stop rule before going live**: Stop if live losses exceed the worst backtest drop (or 1.5x it). Decide it in advance and follow it without debate. (source: Kaminski & Lo 2014 - When do stop-loss rules stop losses?, Davey Strategy Factory interviews)
- **Paper trade (incubate) before money**: 3 months paper / 1 MNQ before real money (lab rule); Davey incubates 6-12 months. If live is out of line with the test, discard it. (source: Davey Strategy Factory interviews)
- **Test out-of-sample once; never re-tune**: Pick on 2013-2021 only, judge on the later years once. If they disagree, drop it rather than patch it. (source: Davey Strategy Factory interviews, Unger interviews, Bailey et al. 2014 - probability of backtest overfitting)
- **Think in probabilities; expect losing streaks**: A 36%-winner system had 14 losses in a row in the test; know the longest losing streak before going live. (source: Trading in the Zone)
- **The exit and the size matter more than the entry**: Basso's coin-flip test: a random entry with good exits and sizing made money on trending markets. Think of each trade in R. (source: Basso coin-flip test)
- **Start simple and logical; only add rules that make market sense**: Name who loses money to you and why they keep doing it. Avoid blind optimisation. (source: Unger interviews)
- **100 trades is far too few**: 'Backtest 100 trades' claims collapse at 1,000+ trades. TradingView's ~1 month of 1-minute history (about 20 trades) cannot judge CE50. (source: Trader's Second Brain: 70 creator strategies coded and tested)

## Sources already used

- "2 Breaks 1 Tap" video (+224R in 5 weeks) -> 2 Breaks 1 Tap (FAILED)
- CE50 opening-range reel -> CE50 opening range (Nasdaq) (NEAR-MISS)
- First Candle Rule video -> First Candle Rule (FAILED)
- "88%+ winrate entry model" (wickless candles) -> Wickless candles (88% win-rate claim) (FAILED)
- "How to find trading strategies" video -> Chart and calendar rules (search rounds 1-4) (FAILED), 12 indicators with ATR stops (search round 5) (FAILED), Supertrend Day Trade (NQ 15m) (PASSED), Supertrend Day Trade on 5m bars (FAILED), Supertrend Day Trade on 20m bars (NEAR-MISS), Supertrend Day Trade on DAX / Nikkei / Russell (FAILED)
- QQQ noise-band options rules (screenshots) -> QQQ noise band (intraday momentum) (NEAR-MISS)
- Price-action rulebook (the lab's first project) -> 15-minute level breakout (FAILED), Daily Fair Value Gap (1h) (FAILED), Funnel and walk-forward on TQQQ (FAILED), Daily FVG on 1993-2012 (FAILED)
- Holy Grail (Street Smarts, 1995) -> Raschke Holy Grail (FAILED)
- Raschke "Anti" setup -> Raschke Anti (FAILED)
- Turtle Soup Plus One (Street Smarts, 1995) -> Turtle Soup Plus One (FAILED)
- Al Brooks High 2 / Low 2 -> Al Brooks High 2 / Low 2 (NEAR-MISS)
- Hoffman Inventory Retracement Bar -> Hoffman Inventory Retracement Bar (NEAR-MISS)
- Trader DNA 10/30 EMA + Heikin-Ashi -> Trader DNA 10/30 EMA + Heikin-Ashi (FAILED), Trader DNA CCI sister (FAILED)
- Chew 50 EMA two-touch + engulfing -> Chew 50 EMA two-touch + engulfing (NEAR-MISS)
- TTM Squeeze -> TTM Squeeze swing (FAILED)
- ICT Silver Bullet (JadeCap version) -> ICT Silver Bullet (FAILED)
- NR7 / narrow-range day (Crabel 1990) -> NR7 / inside-day bracket (FAILED), NR7 long swing (FAILED)
- "Oops" gap reversal -> Oops gap reversal (FAILED)
- Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS) -> IBS (close near the day's low) (NEAR-MISS), Double 7s (FAILED), 3-Day High/Low and Multiple Days Down (FAILED), RSI-25 with a second unit / TPS (FAILED), Combined dip signal (NQ+ES) (FAILED), Volatility filter on the dip signal (NEAR-MISS)
- Turnaround Tuesday with IBS -> Turnaround Tuesday (+IBS) (FAILED)
- Trader's Second Brain: 70 creator strategies coded and tested
- Quantpedia multi-asset pullback study -> Combined dip signal (NQ+ES) (FAILED)
- Davey Strategy Factory interviews
- Unger interviews
- Trading in the Zone
- Basso coin-flip test
- Faber 2007 - Tactical Asset Allocation (GTAA) -> Faber GTAA 10-month MA (NEAR-MISS)
- Antonacci 2012 - Dual Momentum (GEM) -> Antonacci Dual Momentum (GEM) (FAILED)
- Moreira & Muir 2017 - Volatility-Managed Portfolios -> Volatility-managed QQQ (NEAR-MISS)
- Moskowitz -> 12-month time-series momentum (FAILED)
- Cliff -> Overnight-only holding (FAILED)
- Lucca & Moench 2011/15 - Pre-FOMC drift -> Pre-FOMC drift (FAILED)
- McConnell & Xu 2008 - Turn of the month -> Turn of the month (FAILED)
- Bouman & Jacobsen 2002 - Halloween indicator -> Halloween (Nov-Apr) (FAILED)
- Baltussen et al. 2021 - Hedging demand and intraday momentum -> Supertrend Day Trade with filters (NOT TESTED), Late-day momentum (FAILED)
- Gao et al. 2018 - Market intraday momentum -> Supertrend Day Trade with filters (NOT TESTED)
- Boyarchenko et al. 2023 - Overnight drift -> Overnight drift at the European open (FAILED)
- Harvey -> Pension 60/40 month-end rebalancing (NEAR-MISS)
- Pagonidis 2013 - The IBS effect -> IBS (close near the day's low) (NEAR-MISS)
- Baltussen -> MAC(5) 4-day index reversal (FAILED)
- Cieslak et al. 2019 - Stock returns over the FOMC cycle -> FOMC even weeks 2/4/6 (FAILED)
- Bollerslev et al. 2009 - Variance risk premia -> Volatility filter on the dip signal (NEAR-MISS)
- "Day Trading for a Living?" (Chague et al. 2019)
- Coval & Shumway 2005 - afternoon risk after morning losses
- Liu et al. 2010 - house-money effect
- Disposition effect and over-trading papers
- Venkatraman et al. 2011 - sleep loss and risk
- Kaminski & Lo 2014 - When do stop-loss rules stop losses?
- Harvey-Liu-Zhu 2016 / McLean-Pontiff 2016 - higher bar
- Novy-Marx & Velikov 2016 - anomalies and trading costs
- Bailey et al. 2014 - probability of backtest overfitting
- Momentum crashes papers (2015/2016)
