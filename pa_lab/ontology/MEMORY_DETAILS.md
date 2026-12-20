# PA Lab memory (2026-12-20 13:11)

Full details behind MEMORY.md (the short index). Built by pa_lab/scripts/make_ontology.py from pa_lab/ontology/curated.yaml. Sharpe = p1 / p2 / p3 at real MNQ cost unless noted; $ = 1 MNQ a year. File paths are under pa_lab/.

## Notes from the user

- The user trades MNQ from Sydney (GMT+11), is not a programmer, and wants plain words.
- Do NOT treat 'small bars (1-5 minute) fail' as a rule. The user disagrees (2026-12-16). Judge every idea on its own test with real costs, whatever the bar size; CE50 (1-3 minute) and the noise band (1-5 minute) are near-misses.
- The user trusts TradingView results (real CME futures) and wants them as a cross-check next to the lab's long-history tests.
- Before testing a new idea, check this file: has it (or something close) been tested, and what did it fail?
- New strategies are tested only up to 31 Dec 2025. All of 2026 is kept unseen for the user's own TradingView test (the user, 2026-12-16).
- Failing only the luck test does not mean scrap: keep it as 'PASSED all but luck test' with a candidate script (the user, 2026-12-16).
- Testing before PA Lab page: https://claude.ai/artifact/EsUamHYoxRN6iwz9LWSYJB (built by scripts/make_testing_page.py). New lab scripts (survivors, 'passed all but the luck test', near-misses) go there first, ranked best to worst, for the user's TradingView test; they move to PA Lab only when the user says so.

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

- **ATR stop** (exit): Stop a set number of ATRs from the entry. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: QQQ noise band (intraday momentum), Supertrend Day Trade on 20m bars, Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Vortex + MACD 4h (crypto), Turtle System 1 / 2 on BTC + ETH; also in 15 failed (Daily Fair Value Gap (1h), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, ...)
- **Wide emergency stop only** (exit): A far-away disaster stop (e.g. 6 x ATR); the real exit is something else. Used by: NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal; also in 1 failed (Combined dip signal (NQ+ES))
- **Tight / setup-bar stop** (exit): Stop just beyond the signal bar or a small fraction of ATR. Used by: no passed or near-miss yet; also in 7 failed (15-minute level breakout, First Candle Rule, Wickless candles (88% win-rate claim), ...)
- **Stop beyond the sweep extreme** (exit): Stop placed past the high/low that was swept. Used by: no passed or near-miss yet; also in 1 failed (ICT Silver Bullet)
- **Fixed R target (1-4R)** (exit): Take profit at a multiple of the risk. Used by: NEAR-MISS: Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2; also in 17 failed (15-minute level breakout, Daily Fair Value Gap (1h), First Candle Rule, ...)
- **No target / let it run** (exit): Exit only on a stop, signal or time. Used by: no passed or near-miss yet; also in 1 failed (5-minute opening range breakout (control))
- **Exit on strength** (exit): Out when the close is above the 5-day average / prior high / RSI recovers. Used by: NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal, QQQ 2-day MFI below 10; also in 8 failed (Double 7s, RSI-25 with a second unit / TPS, Turnaround Tuesday (+IBS), ...)
- **Time stop** (exit): Out after N bars or days if nothing happened. Used by: NEAR-MISS: Chew 50 EMA two-touch + engulfing, QQQ 2-day MFI below 10; also in 4 failed (15-minute level breakout, Daily Fair Value Gap (1h), Raschke Anti, ...)
- **Out by the close (day trade)** (exit): Flat at 16:00 New York. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Supertrend Day Trade on 20m bars, Noise-area intraday momentum (MNQ, :00/:30 checks); also in 6 failed (First Candle Rule, Supertrend Day Trade on 5m bars, Late-day momentum, ...)
- **Break-even stop** (exit): Move the stop to the entry after 1R. Used by: NEAR-MISS: Chew 50 EMA two-touch + engulfing, Al Brooks High 2 / Low 2; also in 5 failed (2 Breaks 1 Tap, Raschke Holy Grail, Trader DNA 10/30 EMA + Heikin-Ashi, ...)
- **Trailing stop** (exit): Stop follows price (EMA, ATR or swing). Used by: NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends); also in 5 failed (Raschke Holy Grail, Trader DNA CCI sister, Raschke Anti, ...)
- **Exit on opposite signal** (exit): Close (and maybe reverse) on the opposite signal. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: Vortex + MACD 4h (crypto); also in 2 failed (EMA 34/55/200 4h (crypto), 3 green candles 8h (crypto))
- **Trend filter (EMA / SMA)** (filter): Only buy above (sell below) a long moving average. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: Faber GTAA 10-month MA, Supertrend Day Trade on 20m bars, Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2, Vortex + MACD 4h (crypto), Multi-horizon trend 1/3/12 months (Nasdaq-100), BTC above SMA(50), else cash; also in 15 failed (Wickless candles (88% win-rate claim), Chart and calendar rules (search rounds 1-4), 12 indicators with ATR stops (search round 5), ...)
- **Higher-timeframe agreement** (filter): The bigger chart must point the same way. Used by: NEAR-MISS: Hoffman Inventory Retracement Bar; also in 5 failed (2 Breaks 1 Tap, Trader DNA 10/30 EMA + Heikin-Ashi, TTM Squeeze swing, ...)
- **Volatility filter** (filter): Trade only when volatility (VIX / range) is high or low. Used by: NEAR-MISS: Volatility filter on the dip signal, Pension 60/40 month-end rebalancing; also in 6 failed (Late-day momentum, MAC(5) 4-day index reversal, TTM Squeeze swing, ...)
- **Time-of-day window** (filter): Only take trades in set hours (e.g. 09:30-13:45 New York). Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Noise-area intraday momentum (MNQ, :00/:30 checks); also in 4 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, ...)
- **Skip news days** (filter): No trades on CPI / jobs / FOMC days. Used by: no passed or near-miss yet; also in 1 failed (Daily Fair Value Gap (1h))
- **Close location (IBS)** (filter): Where the bar closed inside its range. Used by: NEAR-MISS: IBS (close near the day's low); also in 1 failed (Turnaround Tuesday (+IBS))
- **Liquidity sweep first** (filter): Price must first run a prior high/low. Used by: no passed or near-miss yet; also in 3 failed (Turtle Soup Plus One, Oops gap reversal, ICT Silver Bullet)
- **Stop entry (price must resume)** (entry): Enter on a buy/sell stop beyond the trigger bar. Used by: NEAR-MISS: Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2, Turtle System 1 / 2 on BTC + ETH; also in 9 failed (Turtle Soup Plus One, NR7 / inside-day bracket, Oops gap reversal, ...)
- **Limit entry at a level** (entry): Resting limit order at a level (FVG edge, wickless open, yesterday's high). Used by: no passed or near-miss yet; also in 4 failed (Daily Fair Value Gap (1h), Wickless candles (88% win-rate claim), Fade yesterday's high/low, ...)
- **Enter at the bar's close** (entry): Enter at the close of the signal bar. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: CE50 opening range (Nasdaq), Supertrend Day Trade on 20m bars, IBS (close near the day's low), IWM end of June, Vortex + MACD 4h (crypto), QQQ 2-day MFI below 10, Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); also in 14 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, ...)
- **Long only** (entry): Buys only, no sells. Used by: NEAR-MISS: Volatility-managed QQQ, Faber GTAA 10-month MA, IBS (close near the day's low), Volatility filter on the dip signal, IWM end of June, Vortex + MACD 4h (crypto), QQQ 2-day MFI below 10, Multi-horizon trend 1/3/12 months (Nasdaq-100), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); also in 20 failed (Chart and calendar rules (search rounds 1-4), Antonacci Dual Momentum (GEM), 12-month time-series momentum, ...)
- **Size by volatility** (sizing): Exposure shrinks when recent volatility is high. Used by: NEAR-MISS: Volatility-managed QQQ, Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends); also in 2 failed (Turtle System 1 / 2 on MNQ, Supertrend Day Trade with filters)
- **Scale in (second unit)** (sizing): Add a unit if the dip deepens. Used by: NEAR-MISS: Turtle System 1 / 2 on BTC + ETH; also in 2 failed (RSI-25 with a second unit / TPS, Turtle System 1 / 2 on MNQ)
- **Calendar window** (entry): Trade only on set calendar days (turn of the month, late June). Used by: NEAR-MISS: IWM end of June; also in 1 failed (Turn of the month (SPY, video rule))
- **Oversold oscillator trigger** (entry): Buy when a short oscillator is very low (RSI(2), MFI(2), close far below recent highs). Used by: NEAR-MISS: QQQ 2-day MFI below 10; also in 3 failed (Rubber band (SPY daily), Connors RSI(2) (Nasdaq-100), XLP weekly RSI(2))
- **Indicator cross trigger** (entry): Enter when indicators cross (MACD, Vortex, RSI vs its average, EMA 34/55). Used by: NEAR-MISS: Vortex + MACD 4h (crypto); also in 3 failed (EMA 34/55/200 4h (crypto), RSI vs its EMA9 4h (crypto), Rolling VWAP + MACD 4h (crypto))
- **Volume above average** (filter): Trade only when volume is above its 20-bar average. Used by: NEAR-MISS: Vortex + MACD 4h (crypto); also in 1 failed (Rolling VWAP + MACD 4h (crypto))
- **Channel breakout (new N-day high / low)** (entry): Enter when price makes a new N-day high (Donchian / Turtle); exit on a shorter channel or its midpoint. Used by: NEAR-MISS: Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends); also in 1 failed (Turtle System 1 / 2 on MNQ)

## PASSED (1)

- **Supertrend Day Trade (NQ 15m)** - PASSED · 15 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 0.93 / 1.41 / 1.12 · $1,565/yr · failed: Confirmation markets (2 of 3), Works on the S&P 500 too · from: "How to find trading strategies" video
  Passed every test of the strategy search and the independent audit matched, but it did NOT confirm on DAX, Nikkei or Russell (0 of 3) - a check added on 14 Dec. Treat as the lab's best candidate, paper trade first. Supertrend(10, 3) flip at a 15-minute close, buy above / sell below the 200 EMA, stop 1 x ATR(14), exit on the opposite signal or 16:00, entries 09:30-13:45. ~79 trades a year, 36% winners, family-wise shu...
  File: results/strategy_search/README.md

## NEAR-MISS (19)

- **QQQ noise band (intraday momentum)** - NEAR-MISS · 1 minute, 5 minutes · QQQ (ETF), Nasdaq-100 (MNQ / NQ), SPY (ETF) · failed: Works on the S&P 500 too
  Breakout of a 20-day noise band around the open, checked every 10 minutes. The direction call is real on QQQ (beats random directions every test): as written +7.7% / +36.7% / +12.6%, best from 2013-21 +30.4% / +21.0% / +8.7%, worst drop 8.4%. But buying 1-3 day options on it lost in most years, and on SPY it was flat or losing. Results are % sums on QQQ shares, not Sharpe.
  File: tradingview/README.md
- **CE50 opening range (Nasdaq)** - NEAR-MISS · 1 minute, 3 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.52 / 0.55 / 1.42 · $1,670/yr · failed: Survives real MNQ costs, Works on the S&P 500 too, Sharpe 0.5 in p2
  08:30-09:30 range and its middle; the 09:30-09:33 candle's close decides buy/sell; stop past the range, trailed behind 15m swings; out 16:00. Passed at lab costs (luck test p 0.023), all 36 versions positive, but at REAL MNQ cost about +$23,400 over 2013-26 with $20,100 of it in 2023-26; 2013-22 only +$2,200. Without the best 1% of trades it loses. S&P failed. No-filter version at 0.005% lab cost. With the video's ou...
  File: results/ce50/DECLARATION.md
- **Volatility-managed QQQ** - NEAR-MISS · Monthly (hold months) · QQQ (ETF), SPY (ETF) · failed: Luck test (shuffled market), Works on the S&P 500 too
  Monthly exposure = c / last month's variance (cap 2x). QQQ 2016-2026 +20.4% a year, Sharpe 0.83, worst drop -24% vs holding +18.2%, 0.76, -35%. Better on all three but bootstrap p 0.31; on SPY it did not beat holding.
  File: results/paper_strategies/README.md
- **Faber GTAA 10-month MA** - NEAR-MISS · Monthly (hold months) · 5 asset-class ETFs (SPY EFA IEF VNQ DBC) · failed: Beats holding the index, Luck test (shuffled market)
  2008-2026: 4.9% a year, Sharpe 0.47, worst drop -15% vs holding 6.0%, 0.38, -46%. Far smaller drops, bootstrap p 0.26.
  File: results/paper_strategies/README.md
- **Supertrend Day Trade on 20m bars** - NEAR-MISS · 10 minutes, 20 minutes, 30 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.76 / 1.80 / 0.44 · $1,250/yr · failed: Sharpe 0.5 in p3
  Robust pick across 10/20/30m was 20m; p3 Sharpe 0.44 just below 0.5. 1 MNQ +$17,496 over 2013-26. Shows the 15m rule holds on bigger bars (20m, 30m) but not smaller (10m p1 0.18).
  File: results/research_bots/bot_a/supertrend_bar_sizes/RESULTS.md
- **IBS (close near the day's low)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 1.84 / 1.03 / 1.83 · $3,307/yr · failed: Luck test (shuffled market), Deflated Sharpe
  Buy at the close when it is in the bottom 20% of the day's range; out at the first close above the 5-day average or after 15 days; 6 x ATR emergency stop. Best of all round 3. Profitable on Nikkei and Russell unchanged (DAX flat). Fails the day-shuffle family-wise test (p 0.77) and deflated Sharpe (0.76): part of it is just the market's upward drift.
  File: results/research_bots/round3/d1_dip/ibs/RESULTS.md
- **Volatility filter on the dip signal** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.24 / 1.57 / 1.94 · $2,048/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe
  Kept the better half of the combined dip trades, very strong 2021-26, worst drop only $2,217 - but ~70 trades a period cannot be told apart from luck (shuffle p 0.20).
  File: results/research_bots/round3/d1_dip/vol_filter/RESULTS.md
- **Pension 60/40 month-end rebalancing** - NEAR-MISS · Daily (hold days) · S&P 500 (MES / ES), Nasdaq-100 (MNQ / NQ) · Sharpe 0.85 / 0.76 / 0.31 · $815/yr · failed: Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Beats holding the index
  Trade the stocks-vs-bonds month-to-date gap that pension funds must rebalance. Best near-miss of D2 on MES: +$901 / +$1,032 / +$507 a year, shuffle p 0.745. MES (S&P) pick; on MNQ the pick had too few trades.
  File: results/research_bots/round3/d2_flows/pension_rebalance/RESULTS.md
- **Chew 50 EMA two-touch + engulfing** - NEAR-MISS · 1 hour · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.90 / 0.68 / 1.12 · $1,238/yr · failed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe
  Good on Nasdaq in all three periods but long-biased (buys $13,251 / sells $3,993) and a reshuffled market's best version does as well (re-pick p 0.16). The cash-hours filter removed losers in p1 but winners after 2021 (p1 luck).
  File: results/research_bots/round3/s1_pullbacks/chew_50ema/RESULTS.md
- **Hoffman Inventory Retracement Bar** - NEAR-MISS · 30 minutes, 2 hours · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.90 / 0.72 / 1.42 · $923/yr · failed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe, t-test with allowance
  30m bars, steep EMA slope, 2h trend agrees, cash hours, 1R, 2 ATR stop, EMA trail. Balanced buys/sells ($6,320 / $6,537); its filters removed losers in BOTH p1 and p2+p3. Still, luck re-pick p 0.075 (needs 0.05); S&P p3 flat. Best near-miss of S1.
  File: results/research_bots/round3/s1_pullbacks/hoffman_irb/RESULTS.md
- **Al Brooks High 2 / Low 2** - NEAR-MISS · 2 hours · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.81 / -0.70 / 1.04 · $339/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Works on the S&P 500 too, Luck test (shuffled market)
  Second entry beats first entry in every period (Brooks was right about that) but not enough to pay; p2 lost.
  File: results/research_bots/round3/s2_setups/brooks_h2/RESULTS.md
- **IWM end of June** - NEAR-MISS · Daily (hold days) · IWM (Russell 2000 ETF; M2K micro future) · Sharpe 0.49 / 0.26 / 0.61 · failed: t-test with allowance, Deflated Sharpe
  PASSED all but the luck test (the user's 2026-12-16 rule: that is not a scrap). Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Buy at the close of the first trading day after 23 June, sell at the close of the first trading day of July. Positive in every period and at the stress cost, and the only ETF idea that beat both baselines. But only 26 trades (3 in the test years); t-test with allowan...
  File: results/research_bots/round4/etf/idea5_iwm_june/RESULTS.md
- **Vortex + MACD 4h (crypto)** - NEAR-MISS · 4 hours · 8 crypto coins (Binance majors), Nasdaq-100 (MNQ / NQ) · Sharpe 0.79 / 0.29 / 0.60 · $1,250/yr · failed: Luck test (shuffled market)
  PASSED all but the luck test on crypto (the user's 2026-12-16 rule: that is not a scrap). On MNQ it makes money but below holding. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Close above EMA200, Vortex VI+ above VI-, a Vortex or MACD bull cross in the last 3 bars, volume above its 20-bar average; out when VI- stays above VI+ for 2 bars or close below EMA200; 1.5 ATR stop. The only crypto ...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **QQQ 2-day MFI below 10** - NEAR-MISS · Daily (hold days) · QQQ (ETF), Nasdaq-100 (MNQ / NQ) · Sharpe 0.97 / 0.85 / 0.55 · $2,073/yr · failed: Beats holding the index, Beats MACD(12
  Best MNQ money of round 4 but just under the baselines in 2023-25. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. MFI(2) below 10 at the close, buy at that close; out at the close above the prior day's high or after 10 days. All 15 versions positive; 1 MNQ $4,375 a year in 2023-25, worst drop $4,474, worst month -$1,851, 4 losses in a row; still $20,012 of $27,104 without the best 1% of trad...
  File: results/research_bots/round4/etf/idea4_mfi2/RESULTS.md
- **Multi-horizon trend 1/3/12 months (Nasdaq-100)** - NEAR-MISS · Daily (hold days), Weekly (hold weeks) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.84 / 0.92 / 0.77 · $3,100/yr · failed: Luck test (day-shift placebo), Beats holding the index, Deflated Sharpe
  PASSED all but the luck test (the user's 2026-12-16 rule: that is not a scrap), but it does NOT beat holding at the same risk; its value is sitting out bear markets. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. At the close, average the signs of the 1, 3 and 12-month Nasdaq-100 returns; hold in proportion (long-only pick, weekly rebalance, 20-day vol, sized to ~15% a year). All 12 versions...
  File: results/research_bots/round5/mnq/i3_multi_trend/RESULTS.md
- **Noise-area intraday momentum (MNQ, :00/:30 checks)** - NEAR-MISS · 30 minutes, 1 minute · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe -0.07 / 1.31 / 1.13 · $1,070/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Works on the S&P 500 too, t-test with allowance, Deflated Sharpe
  NEAR-MISS: the pattern is real before costs (slot-shuffle p 0.001), but it failed 2013-2021 at MNQ cost and loses on the S&P. Trades during the NY session (would need automation). Results stop at 31 Dec 2025. Bands round the open from the usual move-from-open by that time of day (pick: 1.5x, 20 days); at :00 / :30 buy above the top band, sell below the bottom; out back through the band or VWAP; flat at 16:00. 18 vers...
  File: results/research_bots/round5/mnq/i1_noise_area/RESULTS.md
- **Turtle System 1 / 2 on BTC + ETH** - NEAR-MISS · Daily (hold days), 1 hour · Bitcoin (BTC; Binance spot / perps), Ether (ETH; Binance spot / perps) · Sharpe - / 1.02 / 1.03 · failed: Luck test (day-shift placebo), t-test with allowance, Beats holding the index
  PASSED all but the luck test (family-wise 0.056, the narrowest miss; the user's 2026-12-16 rule: not a scrap). Did not beat holding BTC by a proven margin - the gain is much smaller drops. Results stop at 31 Dec 2025. Long-only spot Turtle, 1% of equity per N, orders worked through 1-hour bars. All 30 versions positive in train AND test. S1: 38% a year, worst drop 25% vs 77% holding BTC; per year 2018 -7%, 2020 +145%...
  File: results/research_bots/round5/crypto/RESULTS.md
- **BTC above SMA(50), else cash** - NEAR-MISS · Daily (hold days) · Bitcoin (BTC; Binance spot / perps) · Sharpe - / 0.82 / 0.86 · failed: Luck test (day-shift placebo), t-test with allowance, Beats holding the index, Deflated Sharpe
  PASSED all but the luck test (family-wise 0.096). Not proven better than holding BTC. Results stop at 31 Dec 2025. Hold BTC while its close is above the 50-day average. All 28 BTC versions positive. 60% a year, worst drop 58% (27% in the test) vs 77% holding; per year 2020 +314%, 2022 -50%, 2025 +4%; 24% winners, 11 losses in a row; 710% -> 296% without the best 1% of trades. Placebo p 0.004 alone, 0.096 family-wise;...
  File: results/research_bots/round5/crypto/RESULTS.md
- **Donchian ensemble on top coins (Catching Crypto Trends)** - NEAR-MISS · Daily (hold days) · Top-20 crypto coins (point-in-time), Bitcoin (BTC; Binance spot / perps), Ether (ETH; Binance spot / perps) · Sharpe - / 0.40 / 0.69 · failed: Sharpe 0.5 in p2, Luck test (day-shift placebo), Deflated Sharpe, Beats holding the index
  NEAR-MISS: positive in every test, but the paper's claim (Sharpe 1.57) was not reproduced (0.92 here) and it clearly fails the luck test (family-wise 0.61). Results stop at 31 Dec 2025. Enter on a close at a new N-day high, trail at the channel midpoint, 25% vol target per coin, 2x cap; averaged over many lookbacks. All 72 versions positive in train and test, but 7% a year with 13% worst drop: the per-coin vol target...
  File: results/research_bots/round5/crypto/RESULTS.md

## FAILED (56)

- **15-minute level breakout** - FAILED · 15 minutes · Sharpe 0.17 / 1.27 / 0.72 · failed: Backward check 2013-2021, Works on the S&P 500 too
  Close through a level of 3 swing points; stop beyond the swing; 1R target; out after 96 bars. Great 2022-2026 on the sealed final ...
  File: tradingview/README.md
- **Daily Fair Value Gap (1h)** - FAILED · 1 hour, Daily (hold days) · Sharpe 0.09 / 1.13 / 1.01 · failed: Backward check 2013-2021, Old-years gate (Yahoo 1993-2012)
  Limit order at the near edge of a 3-day fair value gap, stop past the far edge, 3R target, 96 hourly bars. Strong 2022-2026, about...
  File: tradingview/README.md
- **Funnel and walk-forward on TQQQ** - FAILED · 15 minutes, 1 hour · failed: Profitable in p2 and p3
  12,916 funnel versions and 5,216 walk-forward versions on rebuilt TQQQ: nothing carried over (D44-D45).
  File: decisions.md
- **First Candle Rule** - FAILED · 1 minute, 5 minutes · $-1,550/yr · failed: Sharpe 0.5 in p3, Beats random directions, Works on the S&P 500 too, Profitable in p2 and p3
  09:30-09:35 range, FVG on the break, retest, engulfing candle, 3R. One NQ contract: -$25,327 (2013-Sep 21, 19% winners) / +$8,033 ...
  File: results/first_candle_rule/declaration.md
- **Wickless candles (88% win-rate claim)** - FAILED · 1 minute, 5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days) · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Survives real MNQ costs
  Limit order at a wickless candle's open in the trend. The video's version won 45-60% of trades, not 88% (about 89% of levels get t...
  File: results/wickless/declaration.md
- **2 Breaks 1 Tap** - FAILED · 1 minute, 5 minutes, 15 minutes, 30 minutes, 1 hour, 4 hours · Sharpe 0.24 / 0.68 / 0.70 · failed: Luck test (shuffled market), Deflated Sharpe, Sharpe 0.5 in p2, Survives real MNQ costs
  Break of structure, dip back into the zone, enter on the second break; 4h FVG direction. The video's settings never made money wit...
  File: results/two_breaks/DECLARATION.md
- **Chart and calendar rules (search rounds 1-4)** - FAILED · Daily (hold days), 1 hour, 5 minutes · failed: Luck test (shuffled market), Beats holding the index
  11+5 families (EMA cross, Donchian, momentum, RSI, Bollinger, ORB, intraday momentum, gaps, pairs, dips, down streaks, FOMC/NFP/CP...
  File: results/strategy_search/README.md
- **12 indicators with ATR stops (search round 5)** - FAILED · 5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days) · failed: Luck test (shuffled market)
  ~31,000 versions, 168 picks, 19 held up, 10 beat buy-and-hold; then the slot shuffle (rounds 6-7) left one survivor: the Supertren...
  File: results/strategy_search/README.md
- **Supertrend Day Trade on 5m bars** - FAILED · 5 minutes · Sharpe -0.39 / 0.74 / 0.39 · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Same rule on 5-minute bars: about 186 trades a year and costs eat it.
  File: results/research_bots/bot_a/supertrend_bar_sizes/RESULTS.md
- **Antonacci Dual Momentum (GEM)** - FAILED · Monthly (hold months) · failed: Beats holding the index
  2013-2026: 8.0%, Sharpe 0.47 vs SPY 14.1%, 0.77.
  File: results/paper_strategies/README.md
- **12-month time-series momentum** - FAILED · Monthly (hold months) · failed: Beats holding the index
  SPY 10.2% / 0.60 vs 14.1% / 0.77; QQQ 16.7% / 0.81 vs 18.8% / 0.84.
  File: results/paper_strategies/README.md
- **Overnight-only holding** - FAILED · Overnight hold · failed: Survives real MNQ costs, Beats holding the index
  Loses after 0.05% costs; even near zero cost below holding.
  File: results/paper_strategies/README.md
- **Pre-FOMC drift** - FAILED · Daily (hold days) · failed: Profitable in p2 and p3
  2013-2026: SPY -0.3% / Sharpe -0.65; QQQ 0.8% / -0.22. Did not survive publication.
  File: results/paper_strategies/README.md
- **Turn of the month** - FAILED · Daily (hold days) · failed: Beats holding the index
  2009-2026: SPY 2.2% / 0.15; QQQ 4.0% / 0.33.
  File: results/paper_strategies/README.md
- **Halloween (Nov-Apr)** - FAILED · Monthly (hold months) · failed: Beats holding the index
  2003-2026: SPY 6.0% / 0.38; QQQ 6.4% / 0.37.
  File: results/paper_strategies/README.md
- **Late-day momentum** - FAILED · 30 minutes · Sharpe 0.11 / - / - · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  First half hour predicts the last half hour. Too weak after costs in 2013-21; every version lost in 2024-26 (the last hour now ten...
  File: results/research_bots/bot_a/late_day_momentum/RESULTS.md
- **Overnight drift at the European open** - FAILED · Overnight hold · Sharpe -0.42 / - / - · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Real before costs in 2013-21 (Sharpe 1.28) but ~1.5 bp a night is less than the ~4 bp MNQ round trip; gone after 2020 even before ...
  File: results/research_bots/bot_a/overnight_drift/RESULTS.md
- **Supertrend Day Trade on DAX / Nikkei / Russell** - FAILED · 15 minutes · failed: Confirmation markets (2 of 3)
  Unchanged rule: DAX -16.3% (Sharpe -0.26), Nikkei -13.6% (-0.30), Russell -25.5% (-0.60). 0 of 3. Two independent codes agree.
  File: results/confirmation_markets/TRIALS.md
- **Turtle Soup Plus One** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Failed break of a 20-day low/high. QQQ 1999-2012 Sharpe -0.44, SPY -0.27; 0/1 of 12 versions positive.
  File: results/research_bots/bot_b/turtle_soup/daily_screen.md
- **NR7 / inside-day bracket** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  OCO bracket after the narrowest day of 7. QQQ Sharpe -0.17, SPY -0.14.
  File: results/research_bots/bot_b/nr7_bracket/daily_screen.md
- **Oops gap reversal** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012), Works on the S&P 500 too
  Gap beyond yesterday's extreme that comes back. QQQ Sharpe 0.34 but SPY -0.55.
  File: results/research_bots/bot_b/oops/daily_screen.md
- **Fade yesterday's high/low** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Limit orders at yesterday's high/low. Sharpe -4.48 (QQQ), -3.70 (SPY): loses even before costs.
  File: results/research_bots/bot_b/pdhl_fade/daily_screen.md
- **Break yesterday's high/low** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Stop orders through yesterday's high/low. Sharpe -0.75 / -0.67. Neither fading nor breaking yesterday's extremes pays.
  File: results/research_bots/bot_b/pdhl_break/daily_screen.md
- **Narrow week bracket** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Bracket the next week after a narrow week. QQQ -0.13, SPY -0.37.
  File: results/research_bots/bot_b/week_nr/daily_screen.md
- **Daily FVG on 1993-2012** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  Reference run of the lab's Daily FVG on never-used years: QQQ 1999-2012 Sharpe -0.00, SPY 1993-2012 -0.32. Its strong 2024-26 look...
  File: results/research_bots/bot_b/fvg_reference/daily_screen.md
- **Overnight range break/fade** - FAILED · 1 minute, Daily (hold days) · Sharpe 0.12 / - / - · $548/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Orders at 08:00 on the 18:00-07:59 range. Earns a little before costs (0.46 at 0.005%); real MNQ costs take it.
  File: results/research_bots/bot_b/on_range/p1_screen.md
- **First-hour range break/fade** - FAILED · 1 minute · Sharpe -0.12 / - / - · $27/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Break of the first-hour range at 10:30: 0.51 at 0.005% cost but -0.12 at real cost.
  File: results/research_bots/bot_b/ib_range/p1_screen.md
- **Weekend gap at the Sunday reopen** - FAILED · 1 minute · Sharpe 0.23 / - / - · $259/yr · failed: First screen (p1 Sharpe 0.3)
  Follow a gap of at least 0.1 ATR, out Monday 16:00. p1 0.23 < 0.3.
  File: results/research_bots/bot_b/weekend_gap/p1_screen.md
- **Double 7s** - FAILED · Daily (hold days) · Sharpe 1.43 / 0.06 / 1.07 · $3,046/yr · failed: Sharpe 0.5 in p2, Luck test (shuffled market), Deflated Sharpe, t-test with allowance
  Buy a 7-day low, sell a 7-day high. Worst drop $12,868 on 1 MNQ.
  File: results/research_bots/round3/d1_dip/double7/RESULTS.md
- **3-Day High/Low and Multiple Days Down** - FAILED · Daily (hold days) · Sharpe 1.27 / 0.11 / 0.19 · $1,175/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Beats holding the index
  File: results/research_bots/round3/d1_dip/three_day_hl/RESULTS.md
- **RSI-25 with a second unit / TPS** - FAILED · Daily (hold days) · Sharpe 0.94 / 0.31 / 0.98 · $1,413/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Luck test (shuffled market), Beats holding the index
  File: results/research_bots/round3/d1_dip/rsi25_tps/RESULTS.md
- **Turnaround Tuesday (+IBS)** - FAILED · Daily (hold days) · Sharpe 1.28 / 1.57 / -0.71 · $809/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (shuffled market)
  Only 2 trades in p3.
  File: results/research_bots/round3/d1_dip/turnaround_tue/RESULTS.md
- **NR7 long swing** - FAILED · Daily (hold days) · Sharpe 1.38 / -0.32 / 0.25 · $866/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (shuffled market), Beats holding the index
  File: results/research_bots/round3/d1_dip/nr7/RESULTS.md
- **Combined dip signal (NQ+ES)** - FAILED · Daily (hold days) · Sharpe 1.30 / 0.84 / 0.31 · $1,862/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe
  File: results/research_bots/round3/d1_dip/dip_ensemble/RESULTS.md
- **FOMC even weeks 2/4/6** - FAILED · Daily (hold days) · Sharpe 1.02 / 0.18 / -0.08 · $400/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market)
  Real in 1993-2012 and 2013-21, faded after 2021 (placebo dates did as well).
  File: results/research_bots/round3/d2_flows/fomc_cycle/RESULTS.md
- **MAC(5) 4-day index reversal** - FAILED · Daily (hold days) · Sharpe 1.08 / -0.37 / -0.31 · $-137/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market)
  Weighted 4-day contrarian rule. MNQ +$1,890 / -$1,211 / -$1,091 a year.
  File: results/research_bots/round3/d2_flows/mac_reversal/RESULTS.md
- **Raschke Holy Grail** - FAILED · 4 hours · Sharpe 0.71 / 0.11 / 0.70 · $446/yr · failed: Sharpe 0.5 in p2, Works on the S&P 500 too, Luck test (shuffled market)
  ADX > 30, first pullback to the 20 EMA, buy stop. 4h pick; S&P lost in p2 and p3.
  File: results/research_bots/round3/s1_pullbacks/holy_grail/RESULTS.md
- **Trader DNA 10/30 EMA + Heikin-Ashi** - FAILED · 4 hours · Sharpe 0.45 / -0.17 / -0.69 · $95/yr · failed: Profitable in p2 and p3, Luck test (shuffled market)
  File: results/research_bots/round3/s1_pullbacks/dna_ema_ha/RESULTS.md
- **Trader DNA CCI sister** - FAILED · 4 hours · Sharpe 0.84 / -0.22 / 0.45 · $214/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (shuffled market)
  File: results/research_bots/round3/s1_pullbacks/dna_cci/RESULTS.md
- **Raschke Anti** - FAILED · 4 hours · Sharpe 0.94 / 0.95 / 0.02 · $320/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market)
  File: results/research_bots/round3/s1_pullbacks/raschke_anti/RESULTS.md
- **TTM Squeeze swing** - FAILED · 1 hour, 2 hours, 4 hours · Sharpe 0.71 / -0.19 / -0.55 · $144/yr · failed: Profitable in p2 and p3, Luck test (shuffled market), t-test with allowance
  2h pick: +$550/yr 2013-21, -$1,550/yr Aug 2024-Nov 2026.
  File: results/research_bots/round3/s2_setups/ttm_squeeze/RESULTS.md
- **ICT Silver Bullet** - FAILED · 1 minute, 5 minutes · Sharpe 0.27 / 0.60 / -0.55 · $20/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Overnight sweep, then the first gap after 10:00 NY. Dead at the first screen. The sweep helped a little in 2013-21, not reliably a...
  File: results/research_bots/round3/s2_setups/silver_bullet/RESULTS.md
- **Faber SPY / GLD / TLT 3 vs 10 months** - FAILED · Monthly (hold months) · Sharpe 0.73 / 0.40 / 1.61 · failed: Beats holding the index
  Hold each third if its 3-month average is above its 10-month average, else cash. Worst drop 14% vs 23% holding, but holding the th...
  File: results/research_bots/round4/etf/idea6_faber_spy_gld_tlt/RESULTS.md
- **Rubber band (SPY daily)** - FAILED · Daily (hold days) · Sharpe 0.47 / 0.65 / 1.14 · $1,433/yr · failed: Beats holding the index, Beats MACD(12
  Buy at the close when it is 2.5 x the 5-day average range below the 5-day high; out at a close above the prior high. Positive in e...
  File: results/research_bots/round4/etf/idea3_rubber_band/RESULTS.md
- **Connors RSI(2) (Nasdaq-100)** - FAILED · Daily (hold days) · Sharpe 0.55 / 0.54 / 0.94 · $811/yr · failed: Beats holding the index, Beats MACD(12
  Close above SMA200 and below SMA5, RSI(2) under 10, buy next open; out at a close above SMA5. All 15 versions positive, but the SM...
  File: results/research_bots/round4/etf/idea1_connors_rsi2/RESULTS.md
- **Turn of the month (SPY, video rule)** - FAILED · Daily (hold days) · Sharpe 0.88 / 0.71 / -0.17 · $1,429/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, Beats holding the index, Beats MACD(12
  Buy the close of the 5th-last trading day, sell the close of the 3rd trading day. Fine until 2024, then lost. Matches the lab's ea...
  File: results/research_bots/round4/etf/idea2_turn_of_month/RESULTS.md
- **XLP weekly RSI(2)** - FAILED · Weekly (hold weeks) · Sharpe 1.14 / 0.77 / -0.27 · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, Beats holding the index, Beats MACD(12
  2-week RSI(2) under 15, buy the weekly close; out when it is above 20. Strong 2013-2021, then lost money. Data to 31 Dec 2025; 202...
  File: results/research_bots/round4/etf/idea7_xlp_weekly_rsi2/RESULTS.md
- **EMA 34/55/200 4h (crypto)** - FAILED · 4 hours · Sharpe 0.25 / 0.22 / -0.59 · $275/yr · failed: Beats holding the index, First screen (p1 Sharpe 0.3), Sharpe 0.5 in p3, Profitable in p2 and p3
  Long/short on the 34/55 EMA cross with price on the same side of EMA200 and EMA55, out on the cross back, 2 ATR stop. Data to 31 D...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **Bollinger squeeze 8h (crypto)** - FAILED · 8 hours · Sharpe -0.32 / -1.01 / -0.07 · $-343/yr · failed: Beats holding the index, Beats MACD(12, First screen (p1 Sharpe 0.3), Survives real MNQ costs
  Close above EMA200 and the upper band after a squeeze, ROC(10) above 4%; out below the middle band; 2 ATR stop. Steady on crypto, ...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **RSI vs its EMA9 4h (crypto)** - FAILED · 4 hours · Sharpe 0.69 / -0.00 / 0.80 · $1,083/yr · failed: Beats holding the index, Sharpe 0.5 in p2, Profitable in p2 and p3
  Above EMA200, RSI(14) crosses its EMA9 with the EMA9 above 50 (or RSI above 56 then back to 44-55); out when EMA20 falls below EMA...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **3 green candles 8h (crypto)** - FAILED · 8 hours · Sharpe 0.37 / -0.09 / 0.34 · $576/yr · failed: Beats holding the index, Beats MACD(12, Sharpe 0.5 in p2, Profitable in p2 and p3
  Three green 8h candles above a rising EMA200; out when RVGI(10) goes below 0. Data to 31 Dec 2025; 2026 kept for the user's Tradin...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **Rolling VWAP + MACD 4h (crypto)** - FAILED · 4 hours · Sharpe 0.03 / -0.15 / -0.16 · $-81/yr · failed: Beats holding the index, First screen (p1 Sharpe 0.3), Profitable in p2 and p3
  Long/short when the close crosses a rolling VWAP with a recent MACD cross, rising histogram, RSI above 50, high volume and the EMA...
  File: results/research_bots/round4/crypto4h/RESULTS.md
- **5-minute opening range breakout (control)** - FAILED · 5 minutes · Sharpe -0.18 / 0.39 / 0.89 · $800/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Luck test (shuffled market), Works on the S&P 500 too
  Trade the first 5-minute candle's direction at 09:35, stop at the other end, hold to 16:00. 24 versions, none positive in p1; prof...
  File: results/research_bots/round5/mnq/i7_orb5/RESULTS.md
- **Turtle System 1 / 2 on MNQ** - FAILED · Daily (hold days) · Sharpe -0.04 / 0.34 / 0.39 · $970/yr · failed: First screen (p1 Sharpe 0.3), Luck test (day-shift placebo)
  Donchian 20/10 (S1) and 55/20 (S2) breakouts with an N (ATR) stop. 18 versions, all a little positive 1986-2012 but only 7 positiv...
  File: results/research_bots/round5/mnq/i6_turtle/RESULTS.md
- **Last-30-minute momentum (MNQ)** - FAILED · 30 minutes · Sharpe -0.88 / 0.01 / -0.67 · $-445/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
  Sign of the prior close -> 15:30 move sets the 15:30-16:00 trade. 12 versions; pick (1-sigma days only, no stop) -$445 a year, wor...
  File: results/research_bots/round5/mnq/i2_last30/RESULTS.md
- **Alt coins while BTC is above SMA(50)** - FAILED · Daily (hold days) · Sharpe - / 0.22 / 0.02 · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Beats holding the index
  Hold the top-20 alts while BTC is above its 50-day average. Worst drop 63%. The own-SMA filter did remove the weak part (0.02%/day...
  File: results/research_bots/round5/crypto/RESULTS.md

## NOT TESTED (4)

- **Supertrend Day Trade with filters** - NOT TESTED · 15 minutes · Nasdaq-100 (MNQ / NQ) · from: Gao et al. 2018 - Market intraday momentum, Baltussen et al. 2021 - Hedging demand and intraday momentum
  The survivor plus a busy-day filter, a first-half-hour direction filter and risk sizing. Waiting for round 8.
- **Same-half-hour periodicity** - NOT TESTED · 30 minutes · Nasdaq-100 (MNQ / NQ)
  Not tested: the reason fails at the index level (negative in Baltussen et al. Table 4).
- **VWAP trend** - NOT TESTED · 5 minutes · Nasdaq-100 (MNQ / NQ)
  Not tested: no real volume in the CFD data.
- **Round numbers** - NOT TESTED · 5 minutes · Nasdaq-100 (MNQ / NQ)
  Not run: contested for indices, and limit fades already lost.
  File: results/research_bots/bot_b/IDEAS.md

## Patterns seen across tests (evidence, not laws)

- **Wide stops beat tight stops**: 2 x ATR stops beat 1 x ATR; stops smaller than ~1 ATR did worse (wickless); tight setup-bar stops with 3-4R targets were rarely near the top. (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Wickless candles (88% win-rate claim), ICT Silver Bullet, TTM Squeeze swing)
- **No tight stops on mean reversion**: Dip-buying works better with an exit on strength (close above the 5-day average) and only a wide emergency stop. A stop takes you out right before the bounce. (for: IBS (close near the day's low), Volatility filter on the dip signal, Combined dip signal (NQ+ES))
- **Targets - modest in pullbacks, wide in breakouts**: Pullback picks kept choosing a 1-2R target with a trail; the S2 grid found bigger targets (3R, 4R or none) better on average. Above about 5R the target stops mattering (Daily FVG study). (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Raschke Holy Grail, TTM Squeeze swing, Daily Fair Value Gap (1h))
- **Break-even does nothing; 1R trails and time stops hurt (intraday setups)**: In all three S2 ideas: break-even at 1R had no measurable effect; trailing by 1R and time stops hurt. (In the S1 pullbacks an EMA/ATR trail did recur in the picks.) (for: TTM Squeeze swing, Al Brooks High 2 / Low 2, ICT Silver Bullet; against: Hoffman Inventory Retracement Bar)
- **A filter must remove losers after the pick too**: Filters chosen on 2013-2021 often removed losers then and winners later. Check the removed trades in p2+p3, not just p1. (for: Chew 50 EMA two-touch + engulfing, Pension 60/40 month-end rebalancing, CE50 opening range (Nasdaq), Connors RSI(2) (Nasdaq-100); against: Hoffman Inventory Retracement Bar, Vortex + MACD 4h (crypto))
- **Long-only results are often just the market going up**: Dip and calendar rules on US indices made money in almost every version, but a shuffled market that keeps the upward drift does nearly as well. Always split buys vs sells and compare with holding the index. (for: IBS (close near the day's low), Combined dip signal (NQ+ES), Chart and calendar rules (search rounds 1-4), Chew 50 EMA two-touch + engulfing, FOMC even weeks 2/4/6, 12-month time-series momentum, RSI-25 with a second unit / TPS, Connors RSI(2) (Nasdaq-100), Rubber band (SPY daily), QQQ 2-day MFI below 10, Vortex + MACD 4h (crypto), Multi-horizon trend 1/3/12 months (Nasdaq-100))
- **Published effects fade after publication**: Paper effects were real in the papers' years and faded after 2021 or after publication (expect ~1/3 to ~58% less). (for: FOMC even weeks 2/4/6, Pension 60/40 month-end rebalancing, MAC(5) 4-day index reversal, Pre-FOMC drift, Turn of the month, Overnight drift at the European open, Late-day momentum, Halloween (Nov-Apr), Turn of the month (SPY, video rule), XLP weekly RSI(2), 3 green candles 8h (crypto), Last-30-minute momentum (MNQ), Donchian ensemble on top coins (Catching Crypto Trends))
- **Try enough versions and luck looks like skill**: With 100,000+ versions, a reshuffled patternless market produces picks just as good (S1: best shuffled p2+p3 Sharpe 1.06-2.06). Random-walk picks still passed the p1 screen with Sharpes 0.36-0.90. (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Al Brooks High 2 / Low 2, 2 Breaks 1 Tap, IBS (close near the day's low), Volatility filter on the dip signal, Vortex + MACD 4h (crypto), IWM end of June, Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash)
- **Video claims overstate**: '88% win rate' was 45-60%; '+224R in 5 weeks' counted each trade at its best price; JadeCap '70%' tested at 41%. Only ~10 of 70 creator strategies made money when someone else coded them. (for: Wickless candles (88% win-rate claim), 2 Breaks 1 Tap, ICT Silver Bullet, First Candle Rule, CE50 opening range (Nasdaq))
- **The older years are the real test**: Rules that shone in 2022-2026 (Breakout 15m, Daily FVG) lost in 2013-2021 or 1993-2012. The 2023-26 Nasdaq boom flatters almost everything. (for: 15-minute level breakout, Daily Fair Value Gap (1h), Daily FVG on 1993-2012, CE50 opening range (Nasdaq), 2 Breaks 1 Tap)
- **Where the bar closes matters more than the pattern**: IBS (close near the low) was the only dip rule whose extra edge survived the t-test after a 275,000-trial allowance, and it held on Nikkei and Russell. (for: IBS (close near the day's low), Turnaround Tuesday (+IBS))
- **Second entries beat first entries**: Brooks' H2 beat H1 in every period - real, but not big enough to pay after costs. (for: Al Brooks High 2 / Low 2)
- **Liquidity sweep and stop beyond it help a little**: In the Silver Bullet the sweep-first rule helped in 2013-21 and the stop beyond the sweep was the best stop; neither was reliable after 2021. (for: ICT Silver Bullet, Turtle Soup Plus One, Oops gap reversal)
- **Sizing by volatility smooths, does not create, an edge**: Volatility-managed QQQ had smaller drops and a slightly better Sharpe than holding, but could be luck; the papers warn many vol-managed versions fail out of sample. (for: Volatility-managed QQQ, Volatility filter on the dip signal, Noise-area intraday momentum (MNQ, :00/:30 checks), Multi-horizon trend 1/3/12 months (Nasdaq-100))
- **Yesterday's high/low is not a level that pays**: Both fading and breaking yesterday's high/low lost before costs on 1993-2012 QQQ/SPY. (for: Fade yesterday's high/low, Break yesterday's high/low, Narrow week bracket, NR7 / inside-day bracket)
- **One market is not enough**: The lab's best rule (Supertrend NQ 15m) lost on DAX, Nikkei and Russell; most S1/S2 picks fell apart on the S&P. IBS was the exception. (for: Supertrend Day Trade on DAX / Nikkei / Russell, Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Vortex + MACD 4h (crypto), Bollinger squeeze 8h (crypto), EMA 34/55/200 4h (crypto), Turtle System 1 / 2 on BTC + ETH, Turtle System 1 / 2 on MNQ, Noise-area intraday momentum (MNQ, :00/:30 checks); against: IBS (close near the day's low))
- **Fixed costs bite harder when the index was lower**: MNQ costs are a fixed few dollars a trade, so they were 0.07-0.15% of the Nasdaq in 2013-2020 but only ~0.01-0.02% at today's prices. An intraday edge can look fine since 2021 and still be dead in the older years - test the older years at real dollar costs. (for: Noise-area intraday momentum (MNQ, :00/:30 checks), CE50 opening range (Nasdaq), 5-minute opening range breakout (control), Overnight drift at the European open)
- **Smaller drops are not an edge - beat the baselines**: Most round-4 rules made money with far smaller drops (6-24% vs 36-83%) but sat in cash, so in 2023-25 holding beat all but one. Compare with buy-and-hold and MACD(12,144,9). (for: QQQ 2-day MFI below 10, Rubber band (SPY daily), Connors RSI(2) (Nasdaq-100), Faber SPY / GLD / TLT 3 vs 10 months, Faber GTAA 10-month MA, Volatility-managed QQQ, Multi-horizon trend 1/3/12 months (Nasdaq-100), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); against: IWM end of June)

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

- "2 Breaks 1 Tap" video (+224R in 5 weeks) -> FAILED: 2 Breaks 1 Tap
- CE50 opening-range reel -> NEAR-MISS: CE50 opening range (Nasdaq)
- First Candle Rule video -> FAILED: First Candle Rule
- "88%+ winrate entry model" (wickless candles) -> FAILED: Wickless candles (88% win-rate claim)
- "How to find trading strategies" video -> PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: Supertrend Day Trade on 20m bars; FAILED: Chart and calendar rules (search rounds 1-4), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, Supertrend Day Trade on DAX / Nikkei / Russell
- QQQ noise-band options rules (screenshots) -> NEAR-MISS: QQQ noise band (intraday momentum)
- Price-action rulebook (the lab's first project) -> FAILED: 15-minute level breakout, Daily Fair Value Gap (1h), Funnel and walk-forward on TQQQ, Daily FVG on 1993-2012
- YouTube: Connors RSI(2) on the Nasdaq-100 -> FAILED: Connors RSI(2) (Nasdaq-100)
- YouTube: turn of the month on SPY -> FAILED: Turn of the month (SPY, video rule)
- YouTube: rubber band (SPY daily) -> FAILED: Rubber band (SPY daily)
- YouTube: QQQ 2-day MFI below 10 -> NEAR-MISS: QQQ 2-day MFI below 10
- YouTube: IWM end of June -> NEAR-MISS: IWM end of June
- YouTube: Faber monthly SPY / GLD / TLT -> FAILED: Faber SPY / GLD / TLT 3 vs 10 months
- YouTube: XLP weekly RSI(2) -> FAILED: XLP weekly RSI(2)
- YouTube: Vortex + MACD 4h crypto -> NEAR-MISS: Vortex + MACD 4h (crypto)
- YouTube: Bollinger squeeze 8h crypto -> FAILED: Bollinger squeeze 8h (crypto)
- YouTube: RSI vs its EMA9, 4h crypto -> FAILED: RSI vs its EMA9 4h (crypto)
- YouTube: rolling VWAP + MACD 4h crypto -> FAILED: Rolling VWAP + MACD 4h (crypto)
- YouTube: EMA 34/55/200 4h crypto -> FAILED: EMA 34/55/200 4h (crypto)
- YouTube: 3 green candles 8h crypto -> FAILED: 3 green candles 8h (crypto)
- "Trading strategy research for bots" report (round 5) -> NEAR-MISS: Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); FAILED: 5-minute opening range breakout (control), Turtle System 1 / 2 on MNQ, Last-30-minute momentum (MNQ), Alt coins while BTC is above SMA(50)
- Zarattini, Aziz & Barbon 2024 - Beat the Market (noise-area intraday momentum) -> NEAR-MISS: Noise-area intraday momentum (MNQ, :00/:30 checks)
- Zarattini, Pagani & Barbon 2025 - Catching Crypto Trends (SSRN 5209907) -> NEAR-MISS: Donchian ensemble on top coins (Catching Crypto Trends)
- Turtle Trading rules (System 1 20/10, System 2 55/20, 2N stop) -> NEAR-MISS: Turtle System 1 / 2 on BTC + ETH; FAILED: Turtle System 1 / 2 on MNQ
- Holy Grail (Street Smarts, 1995) -> FAILED: Raschke Holy Grail
- Raschke "Anti" setup -> FAILED: Raschke Anti
- Turtle Soup Plus One (Street Smarts, 1995) -> FAILED: Turtle Soup Plus One
- Al Brooks High 2 / Low 2 -> NEAR-MISS: Al Brooks High 2 / Low 2
- Hoffman Inventory Retracement Bar -> NEAR-MISS: Hoffman Inventory Retracement Bar
- Trader DNA 10/30 EMA + Heikin-Ashi -> FAILED: Trader DNA 10/30 EMA + Heikin-Ashi, Trader DNA CCI sister
- Chew 50 EMA two-touch + engulfing -> NEAR-MISS: Chew 50 EMA two-touch + engulfing
- TTM Squeeze -> FAILED: TTM Squeeze swing
- ICT Silver Bullet (JadeCap version) -> FAILED: ICT Silver Bullet
- NR7 / narrow-range day (Crabel 1990) -> FAILED: NR7 / inside-day bracket, NR7 long swing
- "Oops" gap reversal -> FAILED: Oops gap reversal
- Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS) -> NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal; FAILED: Double 7s, 3-Day High/Low and Multiple Days Down, RSI-25 with a second unit / TPS, Combined dip signal (NQ+ES)
- Turnaround Tuesday with IBS -> FAILED: Turnaround Tuesday (+IBS)
- Trader's Second Brain: 70 creator strategies coded and tested
- Quantpedia multi-asset pullback study -> FAILED: Combined dip signal (NQ+ES)
- Davey Strategy Factory interviews
- Unger interviews
- Trading in the Zone
- Basso coin-flip test
- Faber 2007 - Tactical Asset Allocation (GTAA) -> NEAR-MISS: Faber GTAA 10-month MA
- Antonacci 2012 - Dual Momentum (GEM) -> FAILED: Antonacci Dual Momentum (GEM)
- Moreira & Muir 2017 - Volatility-Managed Portfolios -> NEAR-MISS: Volatility-managed QQQ
- Moskowitz -> NEAR-MISS: Multi-horizon trend 1/3/12 months (Nasdaq-100); FAILED: 12-month time-series momentum
- Cliff -> FAILED: Overnight-only holding
- Lucca & Moench 2011/15 - Pre-FOMC drift -> FAILED: Pre-FOMC drift
- McConnell & Xu 2008 - Turn of the month -> FAILED: Turn of the month
- Bouman & Jacobsen 2002 - Halloween indicator -> FAILED: Halloween (Nov-Apr)
- Baltussen et al. 2021 - Hedging demand and intraday momentum -> FAILED: Late-day momentum, Last-30-minute momentum (MNQ); NOT TESTED: Supertrend Day Trade with filters
- Gao et al. 2018 - Market intraday momentum -> NOT TESTED: Supertrend Day Trade with filters
- Boyarchenko et al. 2023 - Overnight drift -> FAILED: Overnight drift at the European open
- Harvey -> NEAR-MISS: Pension 60/40 month-end rebalancing
- Pagonidis 2013 - The IBS effect -> NEAR-MISS: IBS (close near the day's low)
- Baltussen -> FAILED: MAC(5) 4-day index reversal
- Cieslak et al. 2019 - Stock returns over the FOMC cycle -> FAILED: FOMC even weeks 2/4/6
- Bollerslev et al. 2009 - Variance risk premia -> NEAR-MISS: Volatility filter on the dip signal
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
