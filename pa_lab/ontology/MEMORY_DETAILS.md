# PA Lab memory (2027-01-02 02:04)

Full details behind MEMORY.md (the short index). Built by pa_lab/scripts/make_ontology.py from pa_lab/ontology/curated.yaml. Sharpe = p1 / p2 / p3 at real MNQ cost unless noted; $ = 1 MNQ a year. File paths are under pa_lab/.

## Notes from the user

- The user trades MNQ from Sydney (GMT+11), is not a programmer, and wants plain words.
- Do NOT treat 'small bars (1-5 minute) fail' as a rule. The user disagrees (2026-12-16). Judge every idea on its own test with real costs, whatever the bar size; CE50 (1-3 minute) and the noise band (1-5 minute) are near-misses.
- The user trusts TradingView results (real CME futures) and wants them as a cross-check next to the lab's long-history tests.
- Before testing a new idea, check this file: has it (or something close) been tested, and what did it fail?
- New strategies are tested only up to 31 Dec 2025. All of 2026 is kept unseen for the user's own TradingView test (the user, 2026-12-16).
- Failing only the luck test does not mean scrap: keep it as 'PASSED all but luck test' with a candidate script (the user, 2026-12-16).
- Testing before PA Lab page: https://claude.ai/artifact/EsUamHYoxRN6iwz9LWSYJB (built by scripts/make_testing_page.py). New lab scripts (survivors, 'passed all but the luck test', near-misses) go there first, ranked best to worst, for the user's TradingView test; they move to PA Lab only when the user says so.
- Holding time (the user, 2026-12-20): from intraday up to about 2 weeks is fine; move AWAY from long holds (weeks to months, e.g. multi-horizon trend, Turtle, BTC SMA50) - only use one if it is clearly excellent. Prefer intraday to a few days.
- Data hole (found 2026-12-21, results/research_bots/DATA_HOLE_NOTE.md): Dukascopy minute data (Nasdaq and S&P) has no data from about 22 Feb to 22 May 2013, so a position held over it books one fake trade (Nasdaq rose ~260-290 points). Simulators must close any position at the last close before a gap longer than 5 days. Affected (p1 slightly flattered, no verdict changes): IBS (+258 pts, 2.0% of p1), dip + VIX stretch (+287, 5.7%), dip ensemble, Double 7s, RSI-25, round-6 stretch-limit, noise-band washout, three-index vote, volume dip on MES. Hoffman IRB and Chew 50 EMA are clean.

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

- **ATR stop** (exit): Stop a set number of ATRs from the entry. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: QQQ noise band (intraday momentum), Supertrend Day Trade on 20m bars, Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Vortex + MACD 4h (crypto), Turtle System 1 / 2 on BTC + ETH, Noise-band washout dip (big open-to-close drop, close near the low), Williams VIX Fix dip, Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only), Last-hour fade (buy a weak last hour), FOMC press-conference reversal, Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Quad-witching open fade, Open + ATR extension; also in 22 failed (Daily Fair Value Gap (1h), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, ...)
- **Wide emergency stop only** (exit): A far-away disaster stop (e.g. 6 x ATR); the real exit is something else. Used by: NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal, Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Lower band + IBS (Quantitativo), Volume-confirmed dip (weak close on high volume), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), Dash-for-cash month-end dip buy, IBS dip + pension-flow 2nd contract; also in 2 failed (Combined dip signal (NQ+ES), 1h %b / RSI(2) pullback in a daily uptrend (VXN gate))
- **Tight / setup-bar stop** (exit): Stop just beyond the signal bar or a small fraction of ATR. Used by: PASSED: Opening drive after a big first 5 minutes; NEAR-MISS: 5-minute opening range + 09:25 check; also in 11 failed (15-minute level breakout, First Candle Rule, Wickless candles (88% win-rate claim), ...)
- **Stop beyond the sweep extreme** (exit): Stop placed past the high/low that was swept. Used by: no passed or near-miss yet; also in 1 failed (ICT Silver Bullet)
- **Fixed R target (1-4R)** (exit): Take profit at a multiple of the risk. Used by: PASSED: Opening drive after a big first 5 minutes; NEAR-MISS: Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2, 15m opening range + 5m close + 1h EMA50, after NR4 days, Gap-and-go on calm trend days, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only), CPI / jobs-report morning trades, 5-minute opening range + 09:25 check; also in 25 failed (15-minute level breakout, Daily Fair Value Gap (1h), First Candle Rule, ...)
- **No target / let it run** (exit): Exit only on a stop, signal or time. Used by: PASSED: Gold Asian-range London breakout; NEAR-MISS: Momentum threshold cross (4h, buys only), AHL sigmoid (M07), Cubic trend (M06), t-stat trend (M03), Breakout (Carver) (M02), KAMA system (M11), 52-week-high anchor (M12), New high + wide trail (M08), EWMAC (Carver) (M01), Dynamic speed (M04), Trend Core (M14), Trend Intensity (M10), Straddle score (M05), Quality momentum (M13), Clenow momentum (M09); also in 1 failed (5-minute opening range breakout (control))
- **Exit on strength** (exit): Out when the close is above the 5-day average / prior high / RSI recovers. Used by: NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal, QQQ 2-day MFI below 10, Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Lower band + IBS (Quantitativo), MFI-2 guarded (regime filter + failed-bounce stop), Williams VIX Fix dip, Volume-confirmed dip (weak close on high volume), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), IBS dip + 15m engulfing add-on (second contract), IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip), Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days); also in 11 failed (Double 7s, RSI-25 with a second unit / TPS, Turnaround Tuesday (+IBS), ...)
- **Time stop** (exit): Out after N bars or days if nothing happened. Used by: NEAR-MISS: Chew 50 EMA two-touch + engulfing, QQQ 2-day MFI below 10, MFI-2 guarded (regime filter + failed-bounce stop), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Crabel stretch breakout after NR4 days, Last-hour fade (buy a weak last hour), Two weak opening half-hours + IBS, Pre-holiday close, High-VIX night window, Closing-pressure overnight fade, FOMC press-conference reversal, Dash-for-cash month-end dip buy, 60/40 threshold-rebalancing front-run, Weekly Flush (weekly IBS dip), Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Gold Asian relay: buy limit after a weak COMEX day, Fed day 2-year yield drift (3-week hold), Central-bank overshoot fade (Fed US + gold, RBA); also in 11 failed (15-minute level breakout, Daily Fair Value Gap (1h), Raschke Anti, ...)
- **Out by the close (day trade)** (exit): Flat at 16:00 New York. Used by: PASSED: Supertrend Day Trade (NQ 15m), Opening drive after a big first 5 minutes, Gold Asian-range London breakout, Early trend + efficiency ratio (09:45-10:00); NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Supertrend Day Trade on 20m bars, Noise-area intraday momentum (MNQ, :00/:30 checks), 15m opening range + 5m close + 1h EMA50, after NR4 days, Noise area on NR4 / low-RSI(5) days only, Momentum Pinball (Raschke / Connors), Gap-and-go on calm trend days, Dip-day limit day trade, Two-index agreement noise area, CPI / jobs-report morning trades, Dip-day OCO long (limit below + stop above), Quad-witching open fade, Gold settle momentum (13:00-13:30 New York), 5-minute opening range + 09:25 check, Abnormal-day momentum (15:00 to the close), Open + ATR extension, Noise area only on low-gamma days, Early trend only on low-gamma days; also in 32 failed (First Candle Rule, Supertrend Day Trade on 5m bars, Late-day momentum, ...)
- **Break-even stop** (exit): Move the stop to the entry after 1R. Used by: NEAR-MISS: Chew 50 EMA two-touch + engulfing, Al Brooks High 2 / Low 2; also in 5 failed (2 Breaks 1 Tap, Raschke Holy Grail, Trader DNA 10/30 EMA + Heikin-Ashi, ...)
- **Trailing stop** (exit): Stop follows price (EMA, ATR or swing). Used by: PASSED: Early trend + efficiency ratio (09:45-10:00); NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends), Noise area on NR4 / low-RSI(5) days only, Two-index agreement noise area, New high + wide trail (M08), Early trend only on low-gamma days; also in 8 failed (Raschke Holy Grail, Trader DNA CCI sister, Raschke Anti, ...)
- **Exit on opposite signal** (exit): Close (and maybe reverse) on the opposite signal. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: Vortex + MACD 4h (crypto), Momentum threshold cross (4h, buys only), Momentum cross for short charts (15m, daily trend, long); also in 2 failed (EMA 34/55/200 4h (crypto), 3 green candles 8h (crypto))
- **Trend filter (EMA / SMA)** (filter): Only buy above (sell below) a long moving average. Used by: PASSED: Supertrend Day Trade (NQ 15m), Early trend + efficiency ratio (09:45-10:00); NEAR-MISS: Faber GTAA 10-month MA, Supertrend Day Trade on 20m bars, Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2, Vortex + MACD 4h (crypto), Multi-horizon trend 1/3/12 months (Nasdaq-100), BTC above SMA(50), else cash, MFI-2 guarded (regime filter + failed-bounce stop), Connors VIX RSI dip (2a), 15m opening range + 5m close + 1h EMA50, after NR4 days, IBS dip + 15m engulfing add-on (second contract), Momentum Pinball (Raschke / Connors), Gap-and-go on calm trend days, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only), Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Momentum cross for short charts (15m, daily trend, long), t-stat trend (M03), 52-week-high anchor (M12); also in 20 failed (Wickless candles (88% win-rate claim), Chart and calendar rules (search rounds 1-4), 12 indicators with ATR stops (search round 5), ...)
- **Higher-timeframe agreement** (filter): The bigger chart must point the same way. Used by: NEAR-MISS: Hoffman Inventory Retracement Bar, 15m opening range + 5m close + 1h EMA50, after NR4 days, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only); also in 5 failed (2 Breaks 1 Tap, Trader DNA 10/30 EMA + Heikin-Ashi, TTM Squeeze swing, ...)
- **Volatility filter** (filter): Trade only when volatility (VIX / range) is high or low. Used by: NEAR-MISS: Volatility filter on the dip signal, Pension 60/40 month-end rebalancing, Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), MFI-2 guarded (regime filter + failed-bounce stop), Williams VIX Fix dip, Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Crabel stretch breakout after NR4 days, Noise area on NR4 / low-RSI(5) days only, Gap-and-go on calm trend days, Dip-day limit day trade, High-VIX night window, Gold Asian relay: buy limit after a weak COMEX day, Momentum threshold cross (4h, buys only), Momentum cross for short charts (15m, daily trend, long), Noise area only on low-gamma days, Early trend only on low-gamma days; also in 14 failed (Late-day momentum, MAC(5) 4-day index reversal, TTM Squeeze swing, ...)
- **Time-of-day window** (filter): Only take trades in set hours (e.g. 09:30-13:45 New York). Used by: PASSED: Supertrend Day Trade (NQ 15m), Opening drive after a big first 5 minutes, Gold Asian-range London breakout, Early trend + efficiency ratio (09:45-10:00); NEAR-MISS: QQQ noise band (intraday momentum), CE50 opening range (Nasdaq), Chew 50 EMA two-touch + engulfing, Hoffman Inventory Retracement Bar, Noise-area intraday momentum (MNQ, :00/:30 checks), 15m opening range + 5m close + 1h EMA50, after NR4 days, Noise area on NR4 / low-RSI(5) days only, Momentum Pinball (Raschke / Connors), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), High-VIX night window, Two-index agreement noise area, Central-bank overshoot fade (Fed US + gold, RBA), Quad-witching open fade, Gold settle momentum (13:00-13:30 New York), 5-minute opening range + 09:25 check, Abnormal-day momentum (15:00 to the close), Noise area only on low-gamma days, Early trend only on low-gamma days; also in 23 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, ...)
- **Skip news days** (filter): No trades on CPI / jobs / FOMC days. Used by: no passed or near-miss yet; also in 1 failed (Daily Fair Value Gap (1h))
- **Close location (IBS)** (filter): Where the bar closed inside its range. Used by: NEAR-MISS: IBS (close near the day's low), Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Lower band + IBS (Quantitativo), Williams VIX Fix dip, Volume-confirmed dip (weak close on high volume), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), IBS dip + 15m engulfing add-on (second contract), EMA 34/55/200 ribbon pullback (1h, long only), Dip-day limit day trade, Two weak opening half-hours + IBS, IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip), Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Dip-day OCO long (limit below + stop above), Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Gold Asian relay: buy limit after a weak COMEX day; also in 8 failed (Turnaround Tuesday (+IBS), Dip reclaim buy-stop, Overnight weak-close bounce, ...)
- **Liquidity sweep first** (filter): Price must first run a prior high/low. Used by: no passed or near-miss yet; also in 3 failed (Turtle Soup Plus One, Oops gap reversal, ICT Silver Bullet)
- **Stop entry (price must resume)** (entry): Enter on a buy/sell stop beyond the trigger bar. Used by: PASSED: Gold Asian-range London breakout; NEAR-MISS: Hoffman Inventory Retracement Bar, Al Brooks High 2 / Low 2, Turtle System 1 / 2 on BTC + ETH, Larry Williams Smash Day (long), 15m opening range + 5m close + 1h EMA50, after NR4 days, Crabel stretch breakout after NR4 days, Momentum Pinball (Raschke / Connors), Gap-and-go on calm trend days, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), CPI / jobs-report morning trades, Dip-day OCO long (limit below + stop above); also in 17 failed (Turtle Soup Plus One, NR7 / inside-day bracket, Oops gap reversal, ...)
- **Limit entry at a level** (entry): Resting limit order at a level (FVG edge, wickless open, yesterday's high). Used by: NEAR-MISS: Dip + VIX stretch with a deeper limit entry, Dip-day limit day trade, Dip-day OCO long (limit below + stop above), Gold Asian relay: buy limit after a weak COMEX day; also in 10 failed (Daily Fair Value Gap (1h), Wickless candles (88% win-rate claim), Fade yesterday's high/low, ...)
- **Enter at the bar's close** (entry): Enter at the close of the signal bar. Used by: PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: CE50 opening range (Nasdaq), Supertrend Day Trade on 20m bars, IBS (close near the day's low), IWM end of June, Vortex + MACD 4h (crypto), QQQ 2-day MFI below 10, Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends), Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Lower band + IBS (Quantitativo), MFI-2 guarded (regime filter + failed-bounce stop), Williams VIX Fix dip, Volume-confirmed dip (weak close on high volume), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), IBS dip + 15m engulfing add-on (second contract), Noise area on NR4 / low-RSI(5) days only, EMA 34/55/200 ribbon pullback (1h, long only), Last-hour fade (buy a weak last hour), Two weak opening half-hours + IBS, Pre-holiday close, Closing-pressure overnight fade, Dash-for-cash month-end dip buy, 60/40 threshold-rebalancing front-run, IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip), Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Fed day 2-year yield drift (3-week hold); also in 22 failed (15-minute level breakout, First Candle Rule, 2 Breaks 1 Tap, ...)
- **Long only** (entry): Buys only, no sells. Used by: NEAR-MISS: Volatility-managed QQQ, Faber GTAA 10-month MA, IBS (close near the day's low), Volatility filter on the dip signal, IWM end of June, Vortex + MACD 4h (crypto), QQQ 2-day MFI below 10, Multi-horizon trend 1/3/12 months (Nasdaq-100), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends), Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Lower band + IBS (Quantitativo), MFI-2 guarded (regime filter + failed-bounce stop), Williams VIX Fix dip, Volume-confirmed dip (weak close on high volume), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), IBS dip + 15m engulfing add-on (second contract), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only), Dip-day limit day trade, Last-hour fade (buy a weak last hour), Two weak opening half-hours + IBS, Pre-holiday close, High-VIX night window, Dash-for-cash month-end dip buy, 60/40 threshold-rebalancing front-run, IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip), Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Dip-day OCO long (limit below + stop above), Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Gold Asian relay: buy limit after a weak COMEX day, Fed day 2-year yield drift (3-week hold), Momentum threshold cross (4h, buys only), Momentum cross for short charts (15m, daily trend, long), AHL sigmoid (M07), Cubic trend (M06), t-stat trend (M03), Breakout (Carver) (M02), KAMA system (M11), 52-week-high anchor (M12), New high + wide trail (M08), EWMAC (Carver) (M01), Dynamic speed (M04), Trend Core (M14), Trend Intensity (M10), Straddle score (M05), Quality momentum (M13), Clenow momentum (M09); also in 32 failed (Chart and calendar rules (search rounds 1-4), Antonacci Dual Momentum (GEM), 12-month time-series momentum, ...)
- **Size by volatility** (sizing): Exposure shrinks when recent volatility is high. Used by: NEAR-MISS: Volatility-managed QQQ, Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends), AHL sigmoid (M07), Cubic trend (M06), t-stat trend (M03), Breakout (Carver) (M02), KAMA system (M11), 52-week-high anchor (M12), New high + wide trail (M08), EWMAC (Carver) (M01), Dynamic speed (M04), Trend Core (M14), Trend Intensity (M10), Straddle score (M05), Quality momentum (M13), Clenow momentum (M09); also in 2 failed (Turtle System 1 / 2 on MNQ, Supertrend Day Trade with filters)
- **Scale in (second unit)** (sizing): Add a unit if the dip deepens. Used by: NEAR-MISS: Turtle System 1 / 2 on BTC + ETH, Dip + VIX stretch with a deeper limit entry, IBS dip + 15m engulfing add-on (second contract), IBS dip + pension-flow 2nd contract, Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days); also in 3 failed (RSI-25 with a second unit / TPS, Turtle System 1 / 2 on MNQ, ASX dip + super-inflow 2nd contract)
- **Calendar window** (entry): Trade only on set calendar days (turn of the month, late June). Used by: NEAR-MISS: IWM end of June, Month-end flow dip (looser IBS at the turn of the month), Pre-holiday close, FOMC press-conference reversal, Dash-for-cash month-end dip buy, CPI / jobs-report morning trades, Fed day 2-year yield drift (3-week hold), Central-bank overshoot fade (Fed US + gold, RBA), Quad-witching open fade; also in 8 failed (Turn of the month (SPY, video rule), Month-end last-hour pension flow, Gold NFP/CPI reaction, follow to the settle, ...)
- **Oversold oscillator trigger** (entry): Buy when a short oscillator is very low (RSI(2), MFI(2), close far below recent highs). Used by: NEAR-MISS: QQQ 2-day MFI below 10, Three-index washout vote (daily dip), MFI-2 guarded (regime filter + failed-bounce stop), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Momentum Pinball (Raschke / Connors); also in 5 failed (Rubber band (SPY daily), Connors RSI(2) (Nasdaq-100), XLP weekly RSI(2), ...)
- **Indicator cross trigger** (entry): Enter when indicators cross (MACD, Vortex, RSI vs its average, EMA 34/55). Used by: NEAR-MISS: Vortex + MACD 4h (crypto), Momentum threshold cross (4h, buys only), Momentum cross for short charts (15m, daily trend, long), AHL sigmoid (M07), Cubic trend (M06), KAMA system (M11), EWMAC (Carver) (M01), Dynamic speed (M04), Trend Core (M14), Trend Intensity (M10), Straddle score (M05), Quality momentum (M13), Clenow momentum (M09); also in 4 failed (EMA 34/55/200 4h (crypto), RSI vs its EMA9 4h (crypto), Rolling VWAP + MACD 4h (crypto), ...)
- **Volume above average** (filter): Trade only when volume is above its 20-bar average. Used by: NEAR-MISS: Vortex + MACD 4h (crypto), Volume-confirmed dip (weak close on high volume); also in 2 failed (Rolling VWAP + MACD 4h (crypto), Value-zone MACD turn below rolling VWAP (1h))
- **Channel breakout (new N-day high / low)** (entry): Enter when price makes a new N-day high (Donchian / Turtle); exit on a shorter channel or its midpoint. Used by: NEAR-MISS: Turtle System 1 / 2 on BTC + ETH, Donchian ensemble on top coins (Catching Crypto Trends), Breakout (Carver) (M02), New high + wide trail (M08); also in 1 failed (Turtle System 1 / 2 on MNQ)
- **Several indices / signals vote** (filter): Count how many markets or oscillators agree (e.g. Nasdaq, S&P and Russell all closed near the low) and trade on enough votes. Used by: NEAR-MISS: Three-index washout vote (daily dip), Two-index agreement noise area, Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay

## PASSED (4)

- **Supertrend Day Trade (NQ 15m)** - PASSED · 15 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 0.93 / 1.41 / 1.12 · $1,565/yr · failed: Confirmation markets (2 of 3), Works on the S&P 500 too · from: "How to find trading strategies" video
  Passed every test of the strategy search and the independent audit matched, but it did NOT confirm on DAX, Nikkei or Russell (0 of 3) - a check added on 14 Dec. Treat as the lab's best candidate, paper trade first. Supertrend(10, 3) flip at a 15-minute close, buy above / sell below the 200 EMA, stop 1 x ATR(14), exit on the opposite signal or 16:00, entries 09:30-13:45. ~79 trades a year, 36% winners, family-wise shu...
  File: results/strategy_search/README.md
- **Opening drive after a big first 5 minutes** - PASSED · 1 minute, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), DAX (confirmation market), Nikkei 225 (confirmation market), Russell 2000 (confirmation market) · Sharpe 0.68 / 0.70 / 2.10 · $495/yr · failed: Works on the S&P 500 too, t-test with allowance, Deflated Sharpe, Beats holding the index · from: Round-7 scout P: papers and quant research (day trades first)
  PASSED the lab bar (Sharpe >= 0.5 in p2 and p3, positive at 0.02% and 2x cost, slot shuffle family-wise p 0.018) but FRAGILE: entering one minute late (09:36) removes the 2013-2021 edge, it fails on the S&P, and the t-test over all 245 versions (p 0.12) and the deflated Sharpe. An independent re-check (VERIFY.md) found no look-ahead or timestamp error. Needs an automatic entry at exactly 09:35 New York. Results stop ...
  File: results/research_bots/round7/t2/i11_open_drive/RESULTS.md
- **Gold Asian-range London breakout** - PASSED · 1 minute, 5 minutes · Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD) · Sharpe 1.20 / 0.68 / 0.91 · $2,240/yr · failed: Deflated Sharpe · from: Round-8 scout S: creators and independent testers (gold breakouts, Krueger, ASX), Round-8 scout C: designs for the dip edge, gold sessions and Sydney hours
  PASSED the lab bar (Sharpe >= 0.5 in p2 and p3, positive at 0.02% cost, t-test p 0.005, slot shuffle p 0.050 on p2+p3 - exactly at the bar) but FRAGILE: $8 a trade on 1 MGC; one extra tick of slippage a side puts p2 under 0.5; without the best 1% of trades $6,213 in 13 years; sells lost in p3. Independent rebuild matched every trade. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Range = hig...
  File: results/research_bots/round8/t2/i08_london_breakout/RESULTS.md
- **Early trend + efficiency ratio (09:45-10:00)** - PASSED · 5 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.84 / 1.49 / 1.02 · $1,098/yr · failed: Deflated Sharpe · from: Intraday research run (25 strategies on MNQ 2019-2025)
  PASSED the declared bar (family-wise p 0.006-0.008 over 82), rebuilt independently. But the clean years as sent are only Sharpe 0.35, it leans on 2021/22/24, ER 0.6 kills p3, and it is a close cousin of the noise area (69% same day and side). Joins a clean early trend, 2 ATR stop, 5 ATR trail. Worst drop $1,153, 50 trades a year. With the noise area, 1 contract each: Sharpe 0.99, $2,389 a year.
  File: results/research_bots/intraday11/I24/RESULTS.md

## NEAR-MISS (81)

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
- **Three-index washout vote (daily dip)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.23 / 1.12 / 1.47 · $2,678/yr · failed: Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  PASSED all but the luck test (the user's 2026-12-16 rule: that is not a scrap). Ties the user's Dip buy + VIX stretch on Sharpe but does not beat plain IBS. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. At the 16:00 close, 6 votes: Nasdaq IBS < 0.25, S&P IBS < 0.25, Russell (IWM) IBS < 0.25, QQQ MFI(2) < 20, RSI(3) < 20, VXN 5% above its 10-day average; buy when 3 or more agree; out at the ...
  File: results/research_bots/round6/t1b/vote3/RESULTS.md
- **Month-end flow dip (looser IBS at the turn of the month)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.65 / 1.06 / 0.50 · $2,094/yr · failed: 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  PASSED all but the luck test, but only just in Aug 2024-Dec 2025 (Sharpe 0.50; MES 0.28). Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. In the last 3 and first 2 trading days of the month buy a close with IBS < 0.5; outside that window only IBS < 0.2 with the VIX stretch; out at the first close above the 5-day average (cap 5 days); 6 ATR stop. All 24 versions positive in p1 and p2, 15 of 24...
  File: results/research_bots/round6/t1b/month_flow/RESULTS.md
- **Noise-band washout dip (big open-to-close drop, close near the low)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.32 / 0.53 / 0.96 · $1,573/yr · failed: 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  PASSED all but the luck test (p2 only just: 0.53). Adds nothing over plain IBS. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Buy the close when the 09:30-16:00 move is at least 2 x its 14-day average size down AND IBS < 0.35; out at the first close above the 5-day average (cap 5 days); 3 ATR stop. All 48 versions positive in every period. 1 MNQ $1,573 a year (181 trades), worst month -$1,6...
  File: results/research_bots/round6/t1b/noise_wash/RESULTS.md
- **Lower band + IBS (Quantitativo)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.26 / 1.30 / 0.28 · $2,071/yr · failed: Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: Sharpe 0.28 in Aug 2024-Dec 2025 and fails the luck test. Results stop at 31 Dec 2025. Buy the close when it is below (10-day high - 2 x the 20-day average range) AND IBS < 0.25; out at the first close above the prior high (cap 10 days); 6 ATR stop. All 192 versions positive in every period. 1 MNQ $2,071 a year, worst month -$2,605, worst drop -$4,567, worst trade -$3,693. The IBS condition did its job (ba...
  File: results/research_bots/round6/t1b/band_ibs/RESULTS.md
- **MFI-2 guarded (regime filter + failed-bounce stop)** - NEAR-MISS · Daily (hold days) · QQQ (ETF), Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.31 / 1.26 / -0.04 · $1,615/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: lost money Aug 2024-Dec 2025 and did NOT fix the user's worry that the MFI dip loses a lot when it loses. Results stop at 31 Dec 2025. QQQ MFI(2) < 10 at the close, skip when below the 200-day average with high volatility (R2), out at the close above the prior high (cap 10 days), no stop (the failed-bounce and ATR stops scored worse in p1). Same worst trade (-$2,840) and worst drop ($3,884) as the round-4 ...
  File: results/research_bots/round6/t1b/mfi_guard/RESULTS.md
- **Williams VIX Fix dip** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.95 / 0.44 / 0.97 · $1,296/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: Sharpe 0.44 in Oct 2021-Jul 2024; a price-only copy of the VIX, weaker than the real VIX stretch. Results stop at 31 Dec 2025. Buy the close of a VIX Fix spike day (ChrisMoody defaults: 22-day, Bollinger 20/2 or 85% of the 50-day high) with IBS < 0.3; out at the close above the prior high (cap 10 days); 3 ATR stop. 1 MNQ $1,296 a year (112 trades), worst month -$1,772, worst drop -$3,287; 1 MES $1,116. Tra...
  File: results/research_bots/round6/t1b/vix_fix/RESULTS.md
- **Volume-confirmed dip (weak close on high volume)** - NEAR-MISS · Daily (hold days) · QQQ (ETF), SPY (ETF), Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.18 / 0.00 / 0.84 · $1,054/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Works on the S&P 500 too, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: Sharpe 0.00 in Oct 2021-Jul 2024; after 2021 the volume condition removed the winners. Results stop at 31 Dec 2025. Down day with IBS < 0.2 on QQQ / SPY volume at least 1.2 x its 20-day average; out at the first close above the 5-day average (cap 10 days); 6 ATR stop. 1 MNQ $1,054 a year, worst month -$3,416, worst drop -$4,457. After 2021 the loud dips it kept averaged +$1.50 while the dips it removed ave...
  File: results/research_bots/round6/t1b/vol_dip/RESULTS.md
- **Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.03 / 1.04 / 0.65 · $1,550/yr · failed: Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  PASSED all but the luck test (the user's 2026-12-16 rule: that is not a scrap). Weaker than the user's Dip buy + VIX stretch on the same days. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Buy a close with RSI(2) < 15 only when yesterday's VIX / VIX3M is 0.90 or more (the fear curve flat or inverted); sell at the first close above the prior day's high (cap 10 days); 3 ATR stop. The curve fi...
  File: results/research_bots/round6/t1a/fear_curve/RESULTS.md
- **Dip + VIX stretch with a deeper limit entry** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.14 / 1.67 / 1.28 · $1,813/yr · failed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: too few trades in Aug 2024-Dec 2025 (25 pooled) and fails the luck test. The pick is the plain close entry - the deeper limit did not improve the user's favourite. Results stop at 31 Dec 2025. The round-3 dip + VIX stretch signal (VXN/VIX 8% above its 10-day average), bought at the close (E0), or only by a next-day limit below the close (E1), or close + a second-unit limit (E2); out at the first close abov...
  File: results/research_bots/round6/t1a/stretch_limit/RESULTS.md
- **VIX reversal dip (stretch + VIX opens lower, 2b)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.06 / 1.21 / 0.62 · $948/yr · failed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: good in every period but only 3-4 trades a year per market (12 pooled in Aug 2024-Dec 2025); fails the luck test. Results stop at 31 Dec 2025. Yesterday's VIX at least 15% above its 10-day average, index RSI(2) < 30, and TODAY the VIX opened below yesterday's close (fear starting to turn); buy at the close, out at the first close with RSI(2) > 65 (cap 10); 6 ATR stop. The turn is a real filter: stretch day...
  File: results/research_bots/round6/t1a/vix_rsi/RESULTS.md
- **Connors VIX RSI dip (2a)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.85 / -0.02 / 0.85 · $246/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: lost money Oct 2021-Jul 2024 and traded once in Aug 2024-Dec 2025. Results stop at 31 Dec 2025. Yesterday's VIX RSI(2) > 85, VIX opened higher today, IBS < 0.2, above the 200-day average; out at the first close above the 5-day average (cap 10); 6 ATR stop. Connors' 'VIX opened up' condition does not help on the Nasdaq (trades it removes did as well: 0.77% vs 0.69% a trade). 1 MNQ $246 a year (33 trades), w...
  File: results/research_bots/round6/t1a/vix_rsi/RESULTS.md
- **Larry Williams Smash Day (long)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.83 / 1.48 / 0.79 · $892/yr · failed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: too few trades (26 and 17 on the Nasdaq in p2 / p3), fails the luck test; the buy-stop confirmation costs money vs buying the same setups at the close. Results stop at 31 Dec 2025. Smash day = a close below the lowest low of the 5 days before, or an up close in the bottom 25% of the range; buy stop 1 tick above its high, good to the next close; out at the first close above the fill (cap 10); 3 ATR stop. 94...
  File: results/research_bots/round6/t1a/smash_day/RESULTS.md
- **15m opening range + 5m close + 1h EMA50, after NR4 days** - NEAR-MISS · 15 minutes, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.68 / 0.95 / 0.19 · $714/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
  NEAR-MISS: thin in Aug 2024-Dec 2025 (Sharpe 0.19) and fails the declared luck test. Trades during the NY session (needs automation). Results stop at 31 Dec 2025. Only after an NR4 day (narrowest range of 4): trade a 5-minute close outside the 15-minute opening range in the 1-hour EMA50 direction, entries to 11:30, re-arm up to 3 trades, 2R target, flat by 15:55. 1 MNQ $714 a year, positive every year from 2016; wors...
  File: results/research_bots/round6/t2/i18_orb15_crabel/RESULTS.md
- **IBS dip + 15m engulfing add-on (second contract)** - NEAR-MISS · Daily (hold days), 15 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.79 / 0.47 / 0.40 · $358/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
  NEAR-MISS: the add-on alone just misses Sharpe 0.5 in p2 / p3 (0.47 / 0.40) and fails the luck test. Adding it to the IBS dip raises dollars, not Sharpe. Results stop at 31 Dec 2025. Leg 1 = the IBS dip buy at the close. Leg 2 = one more contract in the next 2 sessions on a 15-minute bullish engulfing above its EMA50, VWAP stop that day, then it rides with leg 1. All 12 add-on versions positive in p1. Add-on alone $3...
  File: results/research_bots/round6/t2/i19_dip_addon/RESULTS.md
- **Crabel stretch breakout after NR4 days** - NEAR-MISS · 5 minutes, Overnight hold · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.59 / 0.80 / -0.24 · $860/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
  NEAR-MISS: lost money Aug 2024-Dec 2025 and fails the luck test. Results stop at 31 Dec 2025. After an NR4 day, buy / sell stops 1.0 x the usual 'stretch' (open-to-nearer-extreme distance) from the open; out at the next 09:30 open. 1 MNQ $860 a year but worst month -$2,200, worst drop -$5,653, 2025 -$1,996. The NR4 filter did not beat random filters (p 0.18) and the days it removed made money in every period. Holds h...
  File: results/research_bots/round6/t2/i18_orb15_crabel/RESULTS.md
- **Noise area on NR4 / low-RSI(5) days only** - NEAR-MISS · 30 minutes, 1 minute · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.45 / 0.88 / 0.19 · $255/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
  NEAR-MISS: the day filter made the user's noise-area rule WORSE (it removed money-making days). Needs automation (NY session). Results stop at 31 Dec 2025. The round-5 noise-area day trade (band 1.0, 14 days, first entry only) but only after an NR4 / triangle day with RSI(5) < 50. Only ~11 trades a year; 1 MNQ $255 a year, worst drop -$925, 12 losses in a row. The same rule on all days made $14,656 (Sharpe 0.66) vs $...
  File: results/research_bots/round6/t2/i13_stretched_noise/RESULTS.md
- **Momentum Pinball (Raschke / Connors)** - NEAR-MISS · Daily (hold days), 1 hour · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.81 / 0.10 / -0.91 · $321/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), t-test with allowance, Works on the S&P 500 too
  NEAR-MISS: broke down after 2021 (Sharpe 0.10 then -0.91). Results stop at 31 Dec 2025. RSI(3) of the 2-day change below 30 / above 70, 200-day trend filter, trade the break of the first hour (09:30-10:30), skip wide first hours, winners held one night to 10:00. Great 2020-21 (+$4,500), then 2022 -$1,127, 2024 -$1,767, 2025 -$735. Worst drop -$3,395, 17 losses in a row; buys +$5,123, sells -$940. Slot shuffle 0.45 wi...
  File: results/research_bots/round6/t2/i17_pinball/RESULTS.md
- **Gap-and-go on calm trend days** - NEAR-MISS · 15 minutes, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.42 / 1.10 / -0.78 · $206/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
  NEAR-MISS: lost in Aug 2024-Dec 2025 and on the S&P; fails the luck test. Results stop at 31 Dec 2025. Gap of at least 0.25 ATR in the trend's direction on a calm (low VXN) day: enter 09:45, stop at the 09:30-09:45 extreme, 3R target, else out at 16:00. 1 MNQ $206 a year (2022 +$1,634, 2023 +$1,088, 2025 -$1,117), worst drop -$1,497. The calm filter did not beat random filters (placebo 0.33). Holds about 2.7 hours; n...
  File: results/research_bots/round6/t2/i16_gap_vxn/RESULTS.md
- **Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score)** - NEAR-MISS · 30 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.17 / 1.20 / 0.37 · $637/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe, Works on the S&P 500 too
  NEAR-MISS: Sharpe 0.37 in Aug 2024-Dec 2025 and fails the family-wise luck test; below the round-3 Hoffman IRB in p3. Results stop at 31 Dec 2025. 30m IRB (wick at least 45% of the bar, EMA20 rising 0.5 ATR over 5 bars), buy stop above it, longs only when the daily 1/3/12-month trend score is at least 1/3; 2 ATR stop, 1.5R target, out after 10 sessions. All 72 versions positive in every period. 1 MNQ $637 a year (402...
  File: results/research_bots/round6/t3/compass_irb/RESULTS.md
- **EMA 34/55/200 ribbon pullback (1h, long only)** - NEAR-MISS · 1 hour · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.36 / 0.40 / 0.30 · $454/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe, Works on the S&P 500 too
  NEAR-MISS: Sharpe under 0.5 in p2 and p3; no better than random long entries. Results stop at 31 Dec 2025. EMA34 > EMA55 > EMA200 with EMA55 rising and the daily close above SMA50; buy the 1h close of a bar that touched EMA34, closed above EMA55 and in its top 40%; stop under the low / EMA55 - 1 ATR, 2R target, out on a close below EMA55. 1 MNQ $454 a year (687 trades), worst drop -$2,048, 11 losses in a row, only $1...
  File: results/research_bots/round6/t3/ribbon_3455/RESULTS.md
- **Dip-day limit day trade** - NEAR-MISS · Daily (hold days), 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.22 / 1.25 / 1.24 · $612/yr · failed: 30 trades per period, Works on the S&P 500 too, Deflated Sharpe
  NEAR-MISS: too few trades (29 in p2, 8 in p3) and the S&P lost in p1 (-0.03). It is the only round-7 T1 idea that passed its family-wise luck test (day-shift p 0.011). A real day trade whose orders can be placed before bed. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. At the 16:00 close, if IBS < 0.25 and yesterday's VXN (VIX for the S&P) is 5%+ above its 10-day average, place a buy limit ...
  File: results/research_bots/round7/t1/dip_limit_day/RESULTS_long.md
- **Last-hour fade (buy a weak last hour)** - NEAR-MISS · Overnight hold, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.53 / 0.62 / 0.85 · $709/yr · failed: 30 trades per period, Beats holding the index, Luck test (day-shift placebo), Deflated Sharpe
  NEAR-MISS: too few trades (25 in p2, 11 in p3), below simply holding the index, and the luck test (family-wise p 0.92). Results stop at 31 Dec 2025. If the last hour (15:00-16:00) fell by at least 1.5 x its 60-day standard deviation, buy the 16:00 close and sell at the next 16:00 close; 1 x ATR stop; buys only. 115 trades (~9 a year), 59% winners, $80 a trade, worst drop -$1,875; 1 MES $331 a year. 74% of its trades ...
  File: results/research_bots/round7/t1/last_hour_fade/RESULTS.md
- **Two weak opening half-hours + IBS** - NEAR-MISS · Overnight hold, 30 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.55 / -0.45 / 0.84 · $347/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Beats holding the index, Luck test (day-shift placebo)
  NEAR-MISS: lost money in p2 (Sharpe -0.45). Results stop at 31 Dec 2025. After two weak opening half-hours (09:30-10:30 both down) and a close with IBS < 0.5, buy the 16:00 close, out at the next 16:00 close. 304 trades, $15 a trade, worst drop -$6,056, 9 losses in a row; -$18 without the best 1%. 1 MES $386 a year. Holds one night. Nasdaq, real MNQ cost. S&P 0.18 / 0.54 / 0.86.
  File: results/research_bots/round7/t1/weak_mornings/RESULTS.md
- **Pre-holiday close** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.73 / -0.90 / 1.14 · $203/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, 30 trades per period, Works on the S&P 500 too, Luck test (day-shift placebo)
  NEAR-MISS: lost money in p2 (pooled -1.05; Nasdaq -0.90), and the S&P is weak. Results stop at 31 Dec 2025. Buy the 16:00 close before a market holiday, sell 2 closes later. 116 trades, $23 a trade, worst drop -$5,631; 1 MES -$80 a year. Holds 2-5 days (long weekends). Calendar effect that did not hold in 2021-2024. Nasdaq, real MNQ cost. Judged pooled NQ + ES: 0.59 / -1.05 / 1.04. 0 of 6 versions positive in p2.
  File: results/research_bots/round7/t1/pre_holiday/RESULTS.md
- **High-VIX night window** - NEAR-MISS · Overnight hold, 1 minute · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.75 / -0.25 / 0.14 · $317/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Survives 0.02% cost, Works on the S&P 500 too, Luck test (day-shift placebo)
  NEAR-MISS (weak): lost in p2, p3 only 0.14, fails at 2x cost and on the S&P. Fully by hand from Sydney (15:30-19:30 summer). Results stop at 31 Dec 2025. When the VIX is at or above the 70th percentile of 252 days, hold long only 23:30-03:30 New York. 661 trades, about 3 points ($6) a trade: cost-sensitive. Worst drop -$3,312. 1 MES $119 a year. Holds 4 hours. Nasdaq, real MNQ cost; 2x cost p3 -0.05. S&P 0.69 / -0.68...
  File: results/research_bots/round7/t1/fear_night/RESULTS.md
- **Closing-pressure overnight fade** - NEAR-MISS · Overnight hold, 30 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.54 / 0.12 / -0.37 · $303/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo)
  NEAR-MISS (weak): p2 0.12 and lost in p3 (-0.37). Results stop at 31 Dec 2025. After a day that moved 2+ standard deviations with the last 30 minutes pushing the same way, fade it at the 16:00 close (both sides), out at 10:00 the next day. 138 trades, $28 a trade, worst drop -$3,563; 1 MES $320 a year. Holds one night (median 18 hours). Nasdaq, real MNQ cost. S&P 0.59 / -0.14 / 0.13. Only 1 of 36 versions positive in...
  File: results/research_bots/round7/t1/close_pressure_fade/RESULTS.md
- **Two-index agreement noise area** - NEAR-MISS · 30 minutes, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.50 / 1.19 / 0.66 · $1,018/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
  The IDEA failed: the S&P-agreement filter made the noise area worse in all 8 matched settings, so the p1 pick was the control (plain noise area, band 1.5 x 14-day noise) - which passed all but the luck test (shuffle 0.079 over all 245 versions). The candidate script is that plain noise area. Results stop at 31 Dec 2025. Noise-area day trade (round 5) on the Nasdaq, optionally only when the S&P is also outside its own...
  File: results/research_bots/round7/t2/i9_two_index_noise/RESULTS.md
- **FOMC press-conference reversal** - NEAR-MISS · Overnight hold, 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.57 / 1.19 / -0.51 · $365/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS: lost in p3 (-0.55 pooled, 9 trades) and the declared luck test on 2021-2025 (placebo dates p 0.32) - but over all of 2013-2025 the real FOMC days beat the best of 28 versions on random days (p 0.015), the clearest sign of a real effect in this group. Only 4-8 trades a year. Results stop at 31 Dec 2025. On Fed days with a press conference: if 14:10-14:30 moved 0.10%+, trade against it at 14:30; stop beyond ...
  File: results/research_bots/round7/t3/i17_fomc_afternoon/RESULTS.md
- **Dash-for-cash month-end dip buy** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.70 / 1.35 / -1.15 · $791/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), Beats holding the index
  NEAR-MISS: lost in p3 (11 trades) and the day-shift luck test (p 0.17); no better than holding the index. Results stop at 31 Dec 2025. Funds sell for month-end cash on the last day that still settles in time (3 / 2 / 1 days before month-end as the settlement rule changed). If the market fell over the 5 days before that dash day, buy the close the day before it and sell at the close of the 3rd trading day of the new m...
  File: results/research_bots/round7/t3/i16_dash_for_cash/RESULTS.md
- **CPI / jobs-report morning trades** - NEAR-MISS · 5 minutes, 1 minute · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.76 / -0.06 / 1.77 · $354/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: the 09:45 follow passed the first screen but lost in p2, and random non-news days do about as well (placebo p 0.79). Results stop at 31 Dec 2025. On CPI and jobs-report days at 09:45: if the market is 0.25 ATR beyond yesterday's close AND beyond the 09:30 open, follow it; stop the other end of the 09:30-09:45 range, 2R target, else out 16:00. 111 trades, $42 a trade. The bedtime 08:25 bracket and the relea...
  File: results/research_bots/round7/t3/i18_news_morning/RESULTS.md
- **60/40 threshold-rebalancing front-run** - NEAR-MISS · Daily (hold days) · S&P 500 (MES / ES), Nasdaq-100 (MNQ / NQ) · Sharpe 0.84 / 0.60 / -1.15 · $304/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), Deflated Sharpe
  NEAR-MISS (weak): passes the first screen on MES but only 2 trades in p3 (lost) and luck p 1.00. The drift does predict the next day a little in every period, but the p1 pick trades too rarely. Results stop at 31 Dec 2025. Four make-believe SPY/IEF 60/40 funds rebalance at 0.5-2% drift; when their average drift is -1% or lower (they must buy stocks), buy the close, out when the drift is mostly gone or after 3 days; l...
  File: results/research_bots/round7/t3/i15_threshold_rebal/RESULTS.md
- **IBS dip + pension-flow 2nd contract** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.69 / 1.11 / 1.26 · $4,973/yr · failed: Luck test (day-shift placebo), Deflated Sharpe
  PASSED all but the luck test (day-shift family-wise p 0.12, deflated Sharpe; the Bonferroni t-test passed, p 0.002). Does NOT beat plain IBS on quality - same per contract, it just trades 2 contracts on pension-flow buy days. Results stop at 31 Dec 2025. The user's IBS dip (IBS < 0.2 at the close, out above the 5-day average or after 15 days, 6 ATR stop) with 2 contracts instead of 1 when the 60/40 rebalancing signal...
  File: results/research_bots/round7/t4/ibs_pension/RESULTS.md
- **Weekly Flush (weekly IBS dip)** - NEAR-MISS · Weekly (hold weeks), Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.96 / 0.97 / 1.65 · $1,711/yr · failed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: failed the luck tests (day-shift family-wise p 0.41, deflated Sharpe, t-test p 0.24 after allowance) and had 29 pooled trades in p3 (30 needed). The most NEW idea of round 7: 73% of its MNQ trades are on days the daily IBS does not trade. Results stop at 31 Dec 2025. At the week's last 16:00 close (normally Friday), buy when the week's IBS (where it closed in its regular-hours high-low range) is below 0.25...
  File: results/research_bots/round7/t4/weekly_flush/RESULTS.md
- **Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay** - NEAR-MISS · Weekly (hold weeks), Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), ASX 200 (SPI 200 AP / mini AM; lab data Dukascopy AUSIDXAUD) · Sharpe 1.07 / 0.78 / 1.95 · $3,311/yr · failed: Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  PASSED all but the luck test (day-shift family-wise p 0.18; Bonferroni and deflated Sharpe). Only slightly better than holding the same three markets (1.00 / 0.61 / 1.05). Independent rebuild matched (1.09 / 0.78 / 1.95) with no look-ahead after the tester's own breadth-timing fix. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. At each market's last close of the week buy when weekly IBS < 0....
  File: results/research_bots/round8/t1/weekly_flush4/RESULTS.md
- **Dip-day OCO long (limit below + stop above)** - NEAR-MISS · Daily (hold days), 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 1.12 / 0.67 / 1.18 · $1,505/yr · failed: Beats holding the index, t-test with allowance, Deflated Sharpe
  NEAR-MISS: not better than holding the index (pooled 0.75 vs 0.91-0.95) and the Bonferroni / deflated-Sharpe tests; passed the day-shift placebo (p 0.018). Buying the next open after the same weak close did as well. Lost on gold and the ASX. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. After an IBS < 0.25 close, next session: buy limit at the close - 0.5 ATR and buy stop at the close + 0.2...
  File: results/research_bots/round8/t1/dip_oco/RESULTS.md
- **Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days)** - NEAR-MISS · Daily (hold days) · Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD) · Sharpe 0.56 / 1.08 / -0.32 · $559/yr · failed: Sharpe 0.5 in p3, 30 trades per period, Beats holding the index, Luck test (day-shift placebo), Deflated Sharpe
  NEAR-MISS: lost in p3 (27 trades) and the luck tests (family-wise p 0.97); no better than holding gold. The plain gold IBS dip is about zero (0.16). Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. At the 17:00 New York close, above the 100-day average with IBS < 0.2: buy (2 contracts on US margin-call days); 2.5 ATR stop; exit above the 5-day average or the 10th close. ~18 trades a year, $32 ...
  File: results/research_bots/round8/t1/gold_dip/RESULTS.md
- **Gold Asian relay: buy limit after a weak COMEX day** - NEAR-MISS · Overnight hold, 5 minutes · Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD) · Sharpe 0.64 / 0.48 / 1.66 · $284/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  NEAR-MISS: p2 Sharpe 0.48 (< 0.5), too few trades (28 in p2, 12 in p3) and the luck test (placebo p 0.15). The weak-COMEX-day filter does the work: the same limit on other nights made ~$2.70 a trade. The every-night baseline was a 2024-25 rally effect (placebo clock windows p 0.69). Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. After a COMEX session down 1+ sd that settled in its bottom qua...
  File: results/research_bots/round8/t2/i06_night_hold/RESULTS.md
- **Fed day 2-year yield drift (3-week hold)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD), ASX 200 (SPI 200 AP / mini AM; lab data Dukascopy AUSIDXAUD) · Sharpe 0.81 / 0.89 / -0.01 · $1,285/yr · failed: Sharpe 0.5 in p3, 30 trades per period, Luck test (day-shift placebo), Deflated Sharpe
  NEAR-MISS: only 2 trades in p3 (Sharpe -0.03) and the luck test - random non-Fed days did about as well (family-wise 0.39). Mostly 'long the index for 3 weeks'. Gold and SPI legs (report only) were not better than holding. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. On Fed statement days, if the 2-year yield fell, buy the 16:00 close, sell 15 trading days later. ~4 trades a year, $343 a t...
  File: results/research_bots/round8/t4/i16_fomc_2y_drift/RESULTS.md
- **Central-bank overshoot fade (Fed US + gold, RBA)** - NEAR-MISS · 5 minutes, Overnight hold · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES), Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD), ASX 200 (SPI 200 AP / mini AM; lab data Dukascopy AUSIDXAUD) · Sharpe 0.38 / 1.14 / -0.36 · failed: Sharpe 0.5 in p3, t-test with allowance, Deflated Sharpe
  NEAR-MISS: the book passes the first screen only because of the round-7 US leg; the gold and RBA legs had 0 of 8 versions positive in p1; failed p3. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Fade the 14:10-14:30 Fed move (gold: out 03:00 NY next day) and the 14:30-14:45 Sydney RBA move (out 16:25). Book placebo p 0.027 comes from the US leg only. 4-leg book; gold leg -0.38 / 0.80 / -0.2...
  File: results/research_bots/round8/t4/i17_cb_overshoot/RESULTS.md
- **Quad-witching open fade** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.53 / 0.20 / 1.32 · $241/yr · failed: Sharpe 0.5 in p2, 30 trades per period, Luck test (day-shift placebo)
  NEAR-MISS: the declared luck test (2021-25 placebo p 0.40) and only 4 trades a year. The same rule on ordinary Fridays loses, so the effect belongs to expiry days. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. On quad-witching days, at 10:00 New York trade against the overnight move; 1 ATR stop; out 15:55. $62 a trade on MNQ. MNQ, real cost; MES 0.45 / 0.14 / 1.15.
  File: results/research_bots/round8/t4/i18_quad_witching/RESULTS.md
- **Gold settle momentum (13:00-13:30 New York)** - NEAR-MISS · 5 minutes · Gold (MGC / GC / 1OZ; lab data Dukascopy XAUUSD) · Sharpe 0.41 / -0.79 / -0.01 · $14/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market)
  NEAR-MISS (weak): the pattern is real before costs (real minutes beat all 200 slot shuffles over 2013-2025) but the average move (0.024%) is about the cost (0.021%); declared luck test p 0.63; lost in p2. Results stop at 31 Dec 2025; 2026 is the user's unseen TradingView test. Follow a 1.5 sd move into the 13:30 settle; 30-minute hold; 3 versions. Real MGC cost.
  File: results/research_bots/round8/t4/i20_gold_settle_momentum/RESULTS.md
- **Momentum threshold cross (4h, buys only)** - NEAR-MISS · 4 hours · Nasdaq-100 (MNQ / NQ) · Sharpe 0.86 / 0.74 / 1.00 · $2,409/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index, 30 trades per period
  PASSED all but the luck test (slot shuffle family-wise p 0.87; Bonferroni; deflated Sharpe) and NOT better than holding MNQ (whole span 0.84 vs 0.90). The edge is mostly being long a rising Nasdaq ~2/3 of the time with smaller drops; random entries with the same hold lengths matched it 22-47% of the time. About 10 trades made 93% of the profit. Results stop at 31 Dec 2025. M = close / close 50 bars ago - 1; lines = 0...
  File: results/research_bots/momentum_cross/RESULTS.md
- **Momentum cross for short charts (15m, daily trend, long)** - NEAR-MISS · 15 minutes, 5 minutes, 1 minute · Nasdaq-100 (MNQ / NQ) · Sharpe 0.95 / 0.94 / 0.43 · $1,764/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS: p3 0.43 and the shuffle (family-wise p 0.35). Swing trade (about 2 days), not a day trade. Since Aug 2024 about 65% of random entries did as well. 162 versions: positive in all periods 1m 2/54, 5m 29/54, 15m 37/54. $42 a trade, worst drop $4,750, +$914 in 2022. The daily filter does not remove losers (blocked trades averaged +5.8 points, kept +25.6). Shorts lose. 5m with the same settings 0.87 / 0.61 / 1.3...
  File: results/research_bots/momentum_intraday/RESULTS.md
- **AHL sigmoid (M07)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 1.01 / 0.89 / 1.06 · $3,749/yr · failed: Luck test (shuffled market), t-test with allowance
  PASSED all but luck (shuffle p 0.79). Best of the 15; lead over holding (0.99 vs 0.90) is not proven and comes from 2022. EMA pairs 16/48, 32/96, 64/192 through a sigmoid that fades very stretched trends. Worst drop $8,658. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/RESULTS.md
- **Cubic trend (M06)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.91 / 1.09 / 0.92 · $4,467/yr · failed: Luck test (shuffled market), t-test with allowance
  PASSED all but luck (shuffle p 0.91). Lead over holding not proven; needs a very long price history. Five trend filters 32-512 days; phi - phi^3 so extreme trends get no size. Worst drop $8,661, 1.25 MNQ on average. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/RESULTS.md
- **t-stat trend (M03)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.75 / 1.04 / 0.59 · $2,450/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  PASSED all but luck (shuffle p 0.99). 18 holds in 13 years. Newey-West t-stat of the 63 and 126-day slope, vote above 2. Flat almost all of 2022; worst drop $5,500. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M03/RESULTS.md
- **Breakout (Carver) (M02)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.74 / 0.69 / 0.51 · $3,115/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  PASSED all but luck, on the line (p3 0.505; 0.39 with a shorter warm-up). Close position in its 80/160/320-day range. Worst drop $10,186. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/RESULTS.md
- **KAMA system (M11)** - NEAR-MISS · 4 hours · Nasdaq-100 (MNQ / NQ) · Sharpe 0.74 / 0.60 / 0.52 · $1,966/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  PASSED all but luck (shuffle p 0.99), worse than holding and #54. KAMA turn by more than its usual wobble; the 6 ATR stop never triggered. Worst drop $8,575. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M11/RESULTS.md
- **52-week-high anchor (M12)** - NEAR-MISS · 4 hours · Nasdaq-100 (MNQ / NQ) · Sharpe 0.84 / 1.19 / 0.20 · $2,205/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p3 0.20). The daily version as sent did 0.76 / 0.88 / 1.02 (hindsight) - fair to test on 2026. Two trend votes; the high-distance cut never changed the size. Worst drop $7,105. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M12/RESULTS.md
- **New high + wide trail (M08)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.90 / 0.25 / 0.86 · $2,903/yr · failed: Sharpe 0.5 in p2, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p2 0.25). Nearly buy and hold: in 90% of days, 6 holds. 252-day-high close in, 10 ATR trail on the close out. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M08/RESULTS.md
- **EWMAC (Carver) (M01)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.85 / 0.78 / 0.09 · $2,926/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p3 0.09). Bigger worst drop than holding ($13,295). Four EMA gap speeds scaled by volatility. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M01/RESULTS.md
- **Dynamic speed (M04)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.87 / 0.34 / 0.43 · $2,488/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p2 0.34, p3 0.43). The thread's favourite; did not hold up on MNQ. Slow 315 and fast 21-day return signs. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/RESULTS.md
- **Trend Core (M14)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.76 / 0.82 / 0.23 · $2,860/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p3 0.23). The blend did no better than its parts. EWMAC + breakout + straddle merge with a fast/slow tilt. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M14/RESULTS.md
- **Trend Intensity (M10)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.72 / 0.84 / 0.15 · $2,297/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p3 0.15). Does better on shuffled markets than the real one. TII above 80 in, below 50 out. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M10/RESULTS.md
- **Straddle score (M05)** - NEAR-MISS · 4 hours · Nasdaq-100 (MNQ / NQ) · Sharpe 0.74 / 1.00 / -0.48 · $1,197/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, Survives 0.02% cost, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (lost in p3). Distance to the n-bar low and high in normal moves, short and long sets. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M05/RESULTS.md
- **Quality momentum (M13)** - NEAR-MISS · Daily (hold days) · Nasdaq-100 (MNQ / NQ) · Sharpe 0.73 / 0.17 / 0.40 · $2,255/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p2 0.17, p3 0.40). Its extra multipliers lowered the plain votes' Sharpe. Trend votes scaled by path smoothness, acceleration and convexity. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M13/RESULTS.md
- **Clenow momentum (M09)** - NEAR-MISS · 4 hours · Nasdaq-100 (MNQ / NQ) · Sharpe 0.52 / 0.63 / 0.49 · $1,385/yr · failed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  NEAR-MISS (p3 0.49). The big-move filter removed no losers. Regression slope x R2 above the 200-bar average. Real MNQ cost, 0-2 MNQ. Holding 1 MNQ 1.05 / 0.53 / 0.94.
  File: results/research_bots/momentum4/M09/RESULTS.md
- **5-minute opening range + 09:25 check** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.49 / 0.76 / 1.35 · $1,283/yr · failed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe
  PASSED all but luck (p 0.09 over 82). As sent (200-day filter) nothing on the clean years. Fragile: 24% winners, best 1% make 84% of the profit, a 2-minute shift removes most of it. First 5-minute candle and the 09:25 candle agree: go, 10R target.
  File: results/research_bots/intraday11/I17/RESULTS.md
- **Abnormal-day momentum (15:00 to the close)** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.78 / 0.67 / 1.16 · $426/yr · failed: 30 trades per period, t-test with allowance, Deflated Sharpe
  NEAR-MISS: too few trades (27 / 18). Best clean-years result of the 11 as sent (0.57). Mostly the noise-area bet, entered later. Rides a day beyond 2 sd of its usual open-to-close move from 15:00. $41 a trade, 10 a year.
  File: results/research_bots/intraday11/I09/RESULTS.md
- **Open + ATR extension** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ) · Sharpe 0.23 / 1.02 / -0.77 · $262/yr · failed: Sharpe 0.5 in p3, Profitable in p2 and p3, t-test with allowance, Deflated Sharpe
  NEAR-MISS: lost in p3; as sent 0.42 / 1.47 / -0.23. $2.50-$5.40 a trade, so slippage decides it. Close 8 small ATRs from the open: go with it to half a daily ATR.
  File: results/research_bots/intraday11/I21/RESULTS.md
- **Noise area only on low-gamma days** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.22 / -0.10 / 0.89 · $365/yr · failed: Sharpe 0.5 in p2, Luck test (shuffled market)
  The filter made it worse: $1,291 a year without it. Removed trades made +$12,109. #7 in the lowest gamma quarter.
  File: results/research_bots/gamma_vwap/best/RESULTS.md
- **Early trend only on low-gamma days** - NEAR-MISS · 5 minutes · Nasdaq-100 (MNQ / NQ), S&P 500 (MES / ES) · Sharpe 0.44 / 0.62 / 0.63 · $353/yr · failed: 30 trades per period, Luck test (shuffled market)
  The filter made it worse: $1,098 a year without it. Removed trades made +$9,734. #71 in the lowest gamma quarter.
  File: results/research_bots/gamma_vwap/best/RESULTS.md

## FAILED (97)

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
- **Dip reclaim buy-stop** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  After a dip close (IBS < 0.2 or a 7-day-low close) a buy stop a little above the close for the next day, stop under the dip day's ...
  File: results/research_bots/round6/t1a/reclaim_stop/RESULTS.md
- **Noise area with a pullback entry** - FAILED · 30 minutes, 5 minutes · Sharpe 0.28 / 1.23 / 0.98 · $1,039/yr · failed: First screen (p1 Sharpe 0.3), Works on the S&P 500 too, Luck test (shuffled market)
  The noise-area signal (band 1.5, 20 days) but wait for 1 red 5-minute candle (else buy at market after 30 minutes). Gives away a l...
  File: results/research_bots/round6/t2/i14_noise_pullback/RESULTS.md
- **Opening gap fade on stress days** - FAILED · 5 minutes · Sharpe 0.24 / -0.22 / 1.08 · $112/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market)
  Gap of at least 0.75 ATR on a stress day (VXN above its 20-day 80th percentile): fade at 09:35, half-gap target, 1-gap stop, out b...
  File: results/research_bots/round6/t2/i16_gap_vxn/RESULTS.md
- **Noise fade on calm high-RSI days** - FAILED · 30 minutes · Sharpe -0.85 / -0.28 / -0.46 · $-174/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Profitable in p2 and p3, Luck test (shuffled market)
  On calm, high-RSI(5) days sell breaks above the noise band and buy breaks below, aiming back at the open. 32 versions, none positi...
  File: results/research_bots/round6/t2/i15_noise_fade/RESULTS.md
- **Trend-day pullback (IRB / 50 EMA touch on days the open broke out)** - FAILED · 15 minutes, 5 minutes · Sharpe 0.15 / 1.19 / 0.84 · $637/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market)
  Day direction fixed at 10:30 from the noise band (move from the open bigger than usual, close beyond TWAP); then a 15m IRB in that...
  File: results/research_bots/round6/t3/trendday_pullback/RESULTS.md
- **1h %b / RSI(2) pullback in a daily uptrend (VXN gate)** - FAILED · 1 hour · Sharpe 0.27 / 1.09 / 0.07 · $240/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p3, 30 trades per period
  Prior daily close above SMA200 and SMA50; two 1h closes in a row below the lower Bollinger band, VXN 5% above its 10-day average; ...
  File: results/research_bots/round6/t3/pctb_rsi2_1h/RESULTS.md
- **Chew 50 EMA on 5-15m with a day-type filter** - FAILED · 15 minutes, 10 minutes, 5 minutes · Sharpe 0.21 / 0.36 / 0.46 · $243/yr · failed: First screen (p1 Sharpe 0.3), Works on the S&P 500 too, Luck test (shuffled market)
  Chew A rule (2 of the last 5 bars touched EMA50, engulfing bar, close beyond EMA50) on 15m after an NR4 day; 1.5 ATR stop, 2R targ...
  File: results/research_bots/round6/t3/chew_daytype/RESULTS.md
- **Value-zone MACD turn below rolling VWAP (1h)** - FAILED · 1 hour · Sharpe 0.14 / -0.04 / 0.61 · $63/yr · failed: First screen (p1 Sharpe 0.3), Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
  Above the daily SMA50, a 1h close below the 5-day rolling VWAP where the MACD histogram turns up below zero on above-average volum...
  File: results/research_bots/round6/t3/vzone_macd/RESULTS.md
- **Overnight weak-close bounce** - FAILED · Overnight hold · failed: Old-years gate (Yahoo 1993-2012), Works on the S&P 500 too
  The first night of the IBS dip alone. 448 versions: 203 of 224 positive on the Nasdaq, only 68 of 224 on the S&P (Yahoo S&P opens ...
  File: results/research_bots/round7/t1/weak_close_night/RESULTS.md
- **Time-of-day expansion bar** - FAILED · 30 minutes · Sharpe 0.16 / 0.38 / 0.70 · $504/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market), Works on the S&P 500 too
  A 30-minute bar at least 2.5 x its 40-day median for that time slot, closing in its outer quarter: follow it, stop at the bar's fa...
  File: results/research_bots/round7/t2/i10_tod_expansion/RESULTS.md
- **Asian 3-hour range breakout** - FAILED · 1 minute · Sharpe 0.12 / 0.22 / 0.73 · $531/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market), Works on the S&P 500 too
  The quiet Asian range is not a level New York respects. Tokyo (20:05-23:04 NY) range, OCO stop orders at its edges, 1 ATR stop, 2R...
  File: results/research_bots/round7/t2/i12_asia_range/RESULTS.md
- **First-hour width switch** - FAILED · 5 minutes · Sharpe -0.05 / 0.83 / -0.50 · $47/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market), Works on the S&P 500 too
  The width switch removed days that did as well or better, and the narrow-day fade hurt every time. Break the first hour on wide-fi...
  File: results/research_bots/round7/t2/i8_fh_width/RESULTS.md
- **VXN/VIX implied-move band fade** - FAILED · 1 minute · Sharpe -0.56 / -0.87 / -0.16 · $-980/yr · failed: First screen (p1 Sharpe 0.3), Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
  Resting limits at the prior close +/- k x the VXN-implied daily move, target the prior close. The claim is true (VXN overstates th...
  File: results/research_bots/round7/t2/i13_em_fade/RESULTS.md
- **NQ-vs-ES overnight-gap reversal pair** - FAILED · 1 minute · Sharpe -0.11 / -0.74 / -1.11 · $-1,010/yr · failed: First screen (p1 Sharpe 0.3), Profitable in p2 and p3, Luck test (shuffled market)
  When the Nasdaq gapped 1.5+ standard deviations more (or less) than the S&P overnight, trade the gap back from 09:31 to the close....
  File: results/research_bots/round7/t2/i14_gap_pair/RESULTS.md
- **Month-end last-hour pension flow** - FAILED · 5 minutes · Sharpe -0.04 / -0.12 / 0.92 · $25/yr · failed: First screen (p1 Sharpe 0.3)
  On the last trading day of the month, if stocks beat bonds by 1-2% month-to-date, sell at 14:30 or 15:00 and buy back at 16:00 (an...
  File: results/research_bots/round7/t3/i19_monthend_lasthour/RESULTS.md
- **Noise area with the rebalancing flow** - FAILED · 30 minutes, 5 minutes · Sharpe -0.18 / 1.55 / 0.07 · failed: First screen (p1 Sharpe 0.3)
  The round-5 noise-area day trade, but on 60/40 flow days only in the flow's direction. MES pick about $428 a year at only $2.90 a ...
  File: results/research_bots/round7/t3/i20_noise_flows/RESULTS.md
- **Bear-rally fade (short hedge)** - FAILED · Daily (hold days) · Sharpe 0.18 / 0.32 / 0.85 · $397/yr · failed: First screen (p1 Sharpe 0.3)
  Made money in 2022 (+$3,019 on 1 MNQ) but over 13 years lowers the combined Sharpe with IBS and deepens the Nasdaq worst drop. Bel...
  File: results/research_bots/round7/t4/bear_rally_fade/RESULTS.md
- **Weekly opening range, trend side** - FAILED · Weekly (hold weeks), Daily (hold days) · Sharpe 0.05 / -0.19 / 0.50 · $283/yr · failed: First screen (p1 Sharpe 0.3), Works on the S&P 500 too
  The trend filter removed losers, but what was left was about zero after costs - weekly levels behaved like the daily-level breakou...
  File: results/research_bots/round7/t4/weekly_or/RESULTS.md
- **Washout thrust** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  The main version lost on both indices at the gate (^NDX -46%): bear-market thrust days after new lows failed within days. Buy the ...
  File: results/research_bots/round7/t4/washout_thrust/RESULTS.md
- **Four-market dip-limit book** - FAILED · Daily (hold days) · failed: Old-years gate (Yahoo 1993-2012)
  DEAD at the old-years gate: the dip-limit day trade lost on gold and the ASX daily data. Results stop at 31 Dec 2025; 2026 is the ...
  File: results/research_bots/round8/t1/dip_book/RESULTS.md
- **ASX dip + super-inflow 2nd contract** - FAILED · Daily (hold days) · Sharpe 0.38 / 1.18 / 0.10 · failed: First screen (p1 Sharpe 0.3)
  DEAD at the first screen (robust p1 0.29 < 0.30). The super-inflow window did rank the dips better (14.7 vs 1.8 points a trade), b...
  File: results/research_bots/round8/t1/asx_super/RESULTS.md
- **Short gold's Western session after an Asian run-up** - FAILED · 5 minutes · Sharpe 0.14 / -0.50 / -1.40 · $-274/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD at the first screen (robust 0.20); no version positive in all periods - the gold bull market ran over the shorts. Results sto...
  File: results/research_bots/round8/t2/i07_west_short/RESULTS.md
- **Gold London-morning drive (noise area)** - FAILED · 5 minutes · Sharpe 0.43 / -0.62 / -0.01 · $204/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD at the first screen (robust -0.02): gold's London moves do not keep going. Results stop at 31 Dec 2025; 2026 is the user's un...
  File: results/research_bots/round8/t2/i09_london_drive/RESULTS.md
- **Krueger late-London 15-minute candle, first break** - FAILED · 15 minutes · Sharpe -1.00 / -1.76 / -0.80 · $-1,059/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD (robust -1.81): about 0 R before costs, the same as a random walk; tiny candles make cost about 0.26 R. Results stop at 31 De...
  File: results/research_bots/round8/t2/i10_late_london_candle/RESULTS.md
- **Gold NFP/CPI reaction, follow to the settle** - FAILED · 5 minutes · Sharpe 0.42 / 0.47 / 0.07 · $113/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD (robust 0.24): no better than random days (family-wise p 0.58), as on the Nasdaq in round 7. Results stop at 31 Dec 2025; 202...
  File: results/research_bots/round8/t2/i11_nfp_cpi/RESULTS.md
- **ASX after the US night (relay / rebound / gap fade)** - FAILED · 5 minutes · Sharpe 0.52 / -1.54 / 1.25 · $1,117/yr · failed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
  FAILED: passed the first screen, then lost every year 2021-2024; three 2020 trades made more than the whole profit; it mostly trac...
  File: results/research_bots/round8/t3/i12_asx_after_us_night/RESULTS.md
- **ASX closing-auction flush, one night (MES hedge)** - FAILED · Overnight hold · Sharpe 0.09 / 0.06 / 0.27 · $392/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD at the first screen: unhedged it is half the US night; hedged, ~6 bp a trade is left, less than the two legs' costs. Results ...
  File: results/research_bots/round8/t3/i13_asx_close_flush/RESULTS.md
- **ASX day-session noise area + early bird** - FAILED · 5 minutes · Sharpe -0.29 / -0.46 / -1.79 · $-2,618/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD: all 16 versions lost in every period - about 1 point a trade before costs against 2.24-3.2 points of SPI cost. Results stop ...
  File: results/research_bots/round8/t3/i14_asx_noise_area/RESULTS.md
- **ASX calendar: index-rebalance close short, end of financial year** - FAILED · 5 minutes, Daily (hold days) · Sharpe 0.55 / 0.38 / -0.16 · $634/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, 30 trades per period, t-test with allowance, Old-years gate (Yahoo 1993-2012)
  FAILED: the rebalance short lost in p3 with ~7 trades a year (event days did beat other Fridays, placebo p 0.002, but Bonferroni p...
  File: results/research_bots/round8/t3/i15_asx_calendar/RESULTS.md
- **Gold calendar sweep (month-end, festivals, options expiry)** - FAILED · Daily (hold days) · Sharpe -0.26 / 1.38 / 1.35 · $529/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD at the first screen: month-end made money only from 2020 (gold's bull run; random 3-day gold longs did nearly as well); festi...
  File: results/research_bots/round8/t4/i19_gold_calendar/RESULTS.md
- **Short gold before the London fixes** - FAILED · 5 minutes · Sharpe -0.69 / -1.09 / 1.51 · $-93/yr · failed: First screen (p1 Sharpe 0.3)
  DEAD: 0 of 6 versions positive in p1. The AM-fix slide was there before 20 Mar 2015 and faded; the PM window is unusual (placebo p...
  File: results/research_bots/round8/t4/i21_gold_fix_short/RESULTS.md
- **Close momentum (last 30 minutes) (M15)** - FAILED · 5 minutes · Sharpe 0.01 / 0.33 / -1.93 · $-198/yr · failed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Beats holding the index
  FAILED: lost over 2013-25. Third last-hour idea to fail; about $3 a trade before costs in p1, reversed in 2024-25. 15:30 to 16:00 ...
  File: results/research_bots/momentum4/M15/RESULTS.md
- **Pre-open box breakout + 09:25 check** - FAILED · 5 minutes, 15 minutes · Sharpe 0.22 / 2.00 / 1.88 · $2,238/yr · failed: First screen (p1 Sharpe 0.3)
  FAILED first screen. The run's #1: Sharpe 0.06 on the clean years, 94% of the money in 2022-2025; hangs on the exact 09:25 candle....
  File: results/research_bots/intraday11/M01/RESULTS.md
- **Pre-open box breakout** - FAILED · 5 minutes · Sharpe 0.01 / 1.66 / 1.58 · $2,308/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market)
  FAILED first screen: nothing before 2022. As M01 without the check; 237 trades a year.
  File: results/research_bots/intraday11/I16/RESULTS.md
- **Momentum Pinball, day trade version** - FAILED · 5 minutes · Sharpe 0.34 / 0.13 / 1.58 · $507/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p2, Luck test (shuffled market)
  FAILED first screen by a hair (0.2996). 3-day RSI extreme yesterday, first-range break today, flat at the close.
  File: results/research_bots/intraday11/I18/RESULTS.md
- **Turn of the month, day session only** - FAILED · Daily (hold days) · Sharpe 0.06 / 0.58 / 0.96 · $596/yr · failed: First screen (p1 Sharpe 0.3), Luck test (shuffled market)
  FAILED first screen: flat in 2013-21. 09:31 to 16:00 on the last 1 and first 3 trading days.
  File: results/research_bots/intraday11/I11/RESULTS.md
- **Friday opening-range breakout** - FAILED · 5 minutes · Sharpe 0.21 / 0.91 / -0.37 · $275/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p3, Survives 0.02% cost, Luck test (shuffled market)
  FAILED first screen. Friday was the only weekday positive on the clean years: a hint, not proof. Break of the first 60 minutes on ...
  File: results/research_bots/intraday11/I01/RESULTS.md
- **Fed day long (13:55)** - FAILED · 5 minutes · Sharpe 0.51 / -0.31 / -0.67 · $-2/yr · failed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (shuffled market)
  FAILED: lost after 2021. Buys before the 14:00 statement - a bet through the news. As sent (every Fed day to 14:55) 0.32 / 0.69 / ...
  File: results/research_bots/intraday11/I10/RESULTS.md
- **08:00-open reversion** - FAILED · 1 minute · Sharpe 0.15 / 0.75 / -0.75 · $46/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market)
  FAILED first screen; 4 trades a year. Fade back to the 08:00 open from 09:31.
  File: results/research_bots/intraday11/I22/RESULTS.md
- **VWAP vs gamma flip, the reel (buy range low / sell VWAP pullback)** - FAILED · 5 minutes · Sharpe -0.66 / 0.10 / -0.28 · $-88/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p2, Sharpe 0.5 in p3, Survives real MNQ costs, Luck test (shuffled market), Works on the S&P 500 too
  FAILED first screen. Absorption needs real volume, which the lab lacks: close to untested. Buying the range low on high-gamma days...
  File: results/research_bots/gamma_vwap/reel/RESULTS.md
- **Last half hour only after negative gamma** - FAILED · 5 minutes · Sharpe 0.13 / 0.43 / 0.55 · $142/yr · failed: First screen (p1 Sharpe 0.3), Sharpe 0.5 in p2, 30 trades per period, Luck test (shuffled market)
  FAILED first screen. The only place gamma leaned the papers' way: every day -$526 a year, low gamma +$142, but shuffled labels did...
  File: results/research_bots/gamma_vwap/best/RESULTS.md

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
- **No tight stops on mean reversion**: Dip-buying works better with an exit on strength (close above the 5-day average) and only a wide emergency stop. A stop takes you out right before the bounce. (for: IBS (close near the day's low), Volatility filter on the dip signal, Combined dip signal (NQ+ES), MFI-2 guarded (regime filter + failed-bounce stop), Larry Williams Smash Day (long), Dip reclaim buy-stop, Dip + VIX stretch with a deeper limit entry)
- **Targets - modest in pullbacks, wide in breakouts**: Pullback picks kept choosing a 1-2R target with a trail; the S2 grid found bigger targets (3R, 4R or none) better on average. Above about 5R the target stops mattering (Daily FVG study). (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Raschke Holy Grail, TTM Squeeze swing, Daily Fair Value Gap (1h))
- **Break-even does nothing; 1R trails and time stops hurt (intraday setups)**: In all three S2 ideas: break-even at 1R had no measurable effect; trailing by 1R and time stops hurt. (In the S1 pullbacks an EMA/ATR trail did recur in the picks.) (for: TTM Squeeze swing, Al Brooks High 2 / Low 2, ICT Silver Bullet; against: Hoffman Inventory Retracement Bar)
- **A filter must remove losers after the pick too**: Filters chosen on 2013-2021 often removed losers then and winners later. Check the removed trades in p2+p3, not just p1. (for: Chew 50 EMA two-touch + engulfing, Pension 60/40 month-end rebalancing, CE50 opening range (Nasdaq), Connors RSI(2) (Nasdaq-100), MFI-2 guarded (regime filter + failed-bounce stop), Noise area on NR4 / low-RSI(5) days only, Volume-confirmed dip (weak close on high volume), 15m opening range + 5m close + 1h EMA50, after NR4 days, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), Crabel stretch breakout after NR4 days, Two-index agreement noise area, Noise area with the rebalancing flow; against: Hoffman Inventory Retracement Bar, Vortex + MACD 4h (crypto), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), VIX reversal dip (stretch + VIX opens lower, 2b), Dip-day limit day trade, Dash-for-cash month-end dip buy)
- **Long-only results are often just the market going up**: Dip and calendar rules on US indices made money in almost every version, but a shuffled market that keeps the upward drift does nearly as well. Always split buys vs sells and compare with holding the index. (for: IBS (close near the day's low), Combined dip signal (NQ+ES), Chart and calendar rules (search rounds 1-4), Chew 50 EMA two-touch + engulfing, FOMC even weeks 2/4/6, 12-month time-series momentum, RSI-25 with a second unit / TPS, Connors RSI(2) (Nasdaq-100), Rubber band (SPY daily), QQQ 2-day MFI below 10, Vortex + MACD 4h (crypto), Multi-horizon trend 1/3/12 months (Nasdaq-100), Three-index washout vote (daily dip), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Lower band + IBS (Quantitativo), Dip + VIX stretch with a deeper limit entry, EMA 34/55/200 ribbon pullback (1h, long only), Dash-for-cash month-end dip buy, Weekly Flush (weekly IBS dip); against: Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score))
- **Published effects fade after publication**: Paper effects were real in the papers' years and faded after 2021 or after publication (expect ~1/3 to ~58% less). (for: FOMC even weeks 2/4/6, Pension 60/40 month-end rebalancing, MAC(5) 4-day index reversal, Pre-FOMC drift, Turn of the month, Overnight drift at the European open, Late-day momentum, Halloween (Nov-Apr), Turn of the month (SPY, video rule), XLP weekly RSI(2), 3 green candles 8h (crypto), Last-30-minute momentum (MNQ), Donchian ensemble on top coins (Catching Crypto Trends), Month-end flow dip (looser IBS at the turn of the month), Momentum Pinball (Raschke / Connors))
- **Try enough versions and luck looks like skill**: With 100,000+ versions, a reshuffled patternless market produces picks just as good (S1: best shuffled p2+p3 Sharpe 1.06-2.06). Random-walk picks still passed the p1 screen with Sharpes 0.36-0.90. (for: Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Al Brooks High 2 / Low 2, 2 Breaks 1 Tap, IBS (close near the day's low), Volatility filter on the dip signal, Vortex + MACD 4h (crypto), IWM end of June, Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, 15m opening range + 5m close + 1h EMA50, after NR4 days, Dip + VIX stretch with a deeper limit entry, IBS dip + 15m engulfing add-on (second contract))
- **Video claims overstate**: '88% win rate' was 45-60%; '+224R in 5 weeks' counted each trade at its best price; JadeCap '70%' tested at 41%. Only ~10 of 70 creator strategies made money when someone else coded them. (for: Wickless candles (88% win-rate claim), 2 Breaks 1 Tap, ICT Silver Bullet, First Candle Rule, CE50 opening range (Nasdaq))
- **The older years are the real test**: Rules that shone in 2022-2026 (Breakout 15m, Daily FVG) lost in 2013-2021 or 1993-2012. The 2023-26 Nasdaq boom flatters almost everything. (for: 15-minute level breakout, Daily Fair Value Gap (1h), Daily FVG on 1993-2012, CE50 opening range (Nasdaq), 2 Breaks 1 Tap, Trend-day pullback (IRB / 50 EMA touch on days the open broke out), 1h %b / RSI(2) pullback in a daily uptrend (VXN gate), Noise area with a pullback entry, Month-end last-hour pension flow, CPI / jobs-report morning trades, Time-of-day expansion bar)
- **Where the bar closes matters more than the pattern**: IBS (close near the low) was the only dip rule whose extra edge survived the t-test after a 275,000-trial allowance, and it held on Nikkei and Russell. (for: IBS (close near the day's low), Turnaround Tuesday (+IBS), Three-index washout vote (daily dip), Lower band + IBS (Quantitativo), Williams VIX Fix dip, Weekly Flush (weekly IBS dip), Washout thrust)
- **Second entries beat first entries**: Brooks' H2 beat H1 in every period - real, but not big enough to pay after costs. (for: Al Brooks High 2 / Low 2)
- **Liquidity sweep and stop beyond it help a little**: In the Silver Bullet the sweep-first rule helped in 2013-21 and the stop beyond the sweep was the best stop; neither was reliable after 2021. (for: ICT Silver Bullet, Turtle Soup Plus One, Oops gap reversal)
- **Sizing by volatility smooths, does not create, an edge**: Volatility-managed QQQ had smaller drops and a slightly better Sharpe than holding, but could be luck; the papers warn many vol-managed versions fail out of sample. (for: Volatility-managed QQQ, Volatility filter on the dip signal, Noise-area intraday momentum (MNQ, :00/:30 checks), Multi-horizon trend 1/3/12 months (Nasdaq-100))
- **Yesterday's high/low is not a level that pays**: Both fading and breaking yesterday's high/low lost before costs on 1993-2012 QQQ/SPY. (for: Fade yesterday's high/low, Break yesterday's high/low, Narrow week bracket, NR7 / inside-day bracket)
- **One market is not enough**: The lab's best rule (Supertrend NQ 15m) lost on DAX, Nikkei and Russell; most S1/S2 picks fell apart on the S&P. IBS was the exception. (for: Supertrend Day Trade on DAX / Nikkei / Russell, Hoffman Inventory Retracement Bar, Chew 50 EMA two-touch + engulfing, Vortex + MACD 4h (crypto), Bollinger squeeze 8h (crypto), EMA 34/55/200 4h (crypto), Turtle System 1 / 2 on BTC + ETH, Turtle System 1 / 2 on MNQ, Noise-area intraday momentum (MNQ, :00/:30 checks), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), 15m opening range + 5m close + 1h EMA50, after NR4 days, EMA 34/55/200 ribbon pullback (1h, long only), Overnight weak-close bounce, Opening drive after a big first 5 minutes; against: IBS (close near the day's low), Noise-band washout dip (big open-to-close drop, close near the low), Three-index washout vote (daily dip))
- **Fixed costs bite harder when the index was lower**: MNQ costs are a fixed few dollars a trade, so they were 0.07-0.15% of the Nasdaq in 2013-2020 but only ~0.01-0.02% at today's prices. An intraday edge can look fine since 2021 and still be dead in the older years - test the older years at real dollar costs. (for: Noise-area intraday momentum (MNQ, :00/:30 checks), CE50 opening range (Nasdaq), 5-minute opening range breakout (control), Overnight drift at the European open, Noise area with a pullback entry, Chew 50 EMA on 5-15m with a day-type filter, Trend-day pullback (IRB / 50 EMA touch on days the open broke out), EMA 34/55/200 ribbon pullback (1h, long only))
- **Smaller drops are not an edge - beat the baselines**: Most round-4 rules made money with far smaller drops (6-24% vs 36-83%) but sat in cash, so in 2023-25 holding beat all but one. Compare with buy-and-hold and MACD(12,144,9). (for: QQQ 2-day MFI below 10, Rubber band (SPY daily), Connors RSI(2) (Nasdaq-100), Faber SPY / GLD / TLT 3 vs 10 months, Faber GTAA 10-month MA, Volatility-managed QQQ, Multi-horizon trend 1/3/12 months (Nasdaq-100), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); against: IWM end of June)
- **None of round 6's 25 variations beat the originals the user kept (plain IBS, dip + VIX)**: Round 6 built 28 variations and combinations of the strategies the user liked. On the same days and costs plain IBS < 0.2 (whole-span Sharpe 1.60, $3,450 a year on 1 MNQ) beat every one; only the month-end dip beat dip + VIX stretch on whole-span Sharpe (1.36 vs 1.21) and it faded in p3. New parts mostly re-sorted the same dip trades (shorter lists, not better); a second contract or add-on raised dollars, not Sharpe; limits and buy stops missed the best bounces. Useful parts: VIX/VIX3M curve and 'VIX opens lower' are real filters; the multi-index vote ties dip + VIX with more trades. Next time try new ideas, not more tweaks of IBS. (for: Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Lower band + IBS (Quantitativo), MFI-2 guarded (regime filter + failed-bounce stop), Williams VIX Fix dip, Volume-confirmed dip (weak close on high volume), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), IBS dip + 15m engulfing add-on (second contract), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), Noise area on NR4 / low-RSI(5) days only, Noise area with a pullback entry, IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip), Dip-day limit day trade)
- **The dip edge as a day trade keeps only a slice**: Round 7 tried to squeeze the weak-close (IBS) edge into less than a day. A buy limit a little under a weak close on VXN-stretched days, out by the next 16:00, worked in every period (Nasdaq 1.22 / 1.25 / 1.24, 82% winners, ~2 hours) but trades only ~8 times a year and keeps about 18% of the multi-day dip's points; the limit misses the best bounces. The first night alone (buy the weak close, sell the next open) died on the S&P at the 1993-2012 gate. Most of the dip edge needs the days after. (for: Dip-day limit day trade, Overnight weak-close bounce, Last-hour fade (buy a weak last hour), Dip + VIX stretch with a deeper limit entry)
- **Round 7 intraday dead ends**: Four intraday ideas lost at the first screen. Switching between breaking and fading the first hour by its width added nothing (0 of 24 positive in p1); fading the VXN-implied move sold exactly the trend days (the claim that VXN overstates the move is true, but the days that reach the band keep going); the Nasdaq-vs-S&P relative gap continues rather than reverses (lost before costs); the quiet Asian range is not a level New York respects (worst drop $23k). Fading intraday moves lost again; following them (noise area, opening drive) is where the intraday edge was. (for: First-hour width switch, VXN/VIX implied-move band fade, NQ-vs-ES overnight-gap reversal pair, Asian 3-hour range breakout, Time-of-day expansion bar; against: Opening drive after a big first 5 minutes)
- **CPI / jobs mornings: no better than random days**: On CPI and jobs-report days, the 09:45 follow, the 08:25 bedtime bracket, the release-candle straddle and the noise area did no better than the same rules on random non-news days (placebo p 0.79); the bracket and the straddle lost in every period. The FOMC press-conference reversal is the exception that showed a real day effect over 13 years (p 0.015), but on too few trades. (for: CPI / jobs-report morning trades; against: FOMC press-conference reversal)
- **Flow and event edges are real but too rare to pass**: The fund-flow front-runs (60/40 rebalancing drift, month-end dash for cash, FOMC press-conference reversal) earn real money per trade ($90-$190 on 1 MNQ, costs hardly matter) and the effects show up in the data, but each has only 2-12 trades a year, so one bad stretch (Aug 2024 - Dec 2025 went against three of them) sinks a period and the luck tests cannot tell them from the market's drift. Use them, if at all, as small add-ons. (for: 60/40 threshold-rebalancing front-run, Dash-for-cash month-end dip buy, FOMC press-conference reversal, Month-end last-hour pension flow)
- **An edge in the first minute after entry is fragile**: The opening drive (go with an unusually big first 5 minutes at 09:35) passed the lab bar, but in 2013-2021 more than half its gain came from 09:35-09:36 and entering at 09:36 removed the 2013-2021 edge; at 2x costs p1 was near zero. An independent rebuild found no look-ahead or timestamp error, so the effect is in the data - but whether real MNQ futures fill like the CFD feed can only be checked on real 1-minute data (the user's 2026 TradingView test) with automated entries. (for: Opening drive after a big first 5 minutes)
- **Pension-flow signal: size with it, do not filter**: On the Nasdaq, IBS dips on days the 60/40 rebalancers must buy stocks paid about double per trade ($148 vs $74 in p1; $193 vs $123 after 2021). But the other dips still made money, so skipping them lowered dollars and Sharpe; trading a 2nd contract on flow days raised dollars ($4,973 vs $3,410 a year) with deeper drops. On the S&P it was mixed. A signal that ranks trades is better used for sizing than as a filter. (for: IBS dip + pension-flow 2nd contract, IBS dip + 15m engulfing add-on (second contract))
- **ASX day trades: the SPI cost is big and the ASX follows the US**: On the ASX 200, a round trip costs 2.24 points on SPI AP (3.2 on the mini) against a 50-80 point day range, so intraday ideas making about 1 point a trade before costs (noise area, early bird) lose in every period. Ideas built on the US night mostly re-trade what ES does during the Sydney day. The part that worked was buying the ASX at 10:10 on Monday after a weak S&P week - a rebound after the gap down, held for days, not hours. (for: ASX day-session noise area + early bird, ASX after the US night (relay / rebound / gap fade); against: Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay)
- **Gold: the London open breaks the Asian range; most other gold timing ideas fail**: Unlike the Nasdaq (round 7: the Asian range is not a level New York respects), gold's 01:05-04:05 London range breaks into a move that keeps going to the US afternoon - a whole plateau of nearby windows worked. But the edge is small per trade ($8 on MGC), so fills decide it. Fading or shorting gold sessions, the London fix, the settle and calendar days all failed in the 2013-2025 bull market. (for: Gold Asian-range London breakout, Short gold's Western session after an Asian run-up, Short gold before the London fixes; against: Asian 3-hour range breakout)
- **Slow momentum on MNQ is mostly being long the Nasdaq**: 16 momentum strategies on MNQ (a reel's cross plus 15 published rules): nearly all make money long only, shorts lose for almost every one, and none passes the luck test - on shuffled years the same rules do about as well. Sharpe gaps to holding are inside luck, and the best two owe their lead to stepping back in 2022. Their real plus is smaller drops. On short bars the cost per trade decides: 1-minute trades make less than the 1.12-point cost. (for: AHL sigmoid (M07), Cubic trend (M06), New high + wide trail (M08), Momentum cross for short charts (15m, daily trend, long), Momentum threshold cross (4h, buys only))
- **Test an outside find on the years it never saw first**: The intraday run's best rule (pre-open box, Sharpe 1.28 on 2019-2025) repeated exactly on those years and made nothing on 2013 to early 2019; 7 of its 11 keepers failed the lab. Picking the best of ~95 versions on one stretch finds what suited that stretch. Check the unseen years as sent before anything else. What survived followed an early strong move (early trend, abnormal day), like the noise area. (for: Pre-open box breakout + 09:25 check, Pre-open box breakout, Early trend + efficiency ratio (09:45-10:00), Abnormal-day momentum (15:00 to the close))
- **Dealer gamma says how big moves are, not which trades to take**: With real S&P gamma (2012-2025) the reel's fade and pullback rules failed on MNQ and MES, and trading only on low-gamma days threw away winners from the noise area and early trend. Papers find the effect is 1-3 hundredths of a percent. The VIX already carries most of what gamma knows. (for: VWAP vs gamma flip, the reel (buy range low / sell VWAP pullback), Noise area only on low-gamma days, Early trend only on low-gamma days, Last half hour only after negative gamma)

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
- 'Momentum Trading: The Logic Behind the Strategy' reel -> NEAR-MISS: Momentum threshold cross (4h, buys only), Momentum cross for short charts (15m, daily trend, long)
- 'VWAP vs Gamma Flip: Range Trap' reel (lesson 44) -> NEAR-MISS: Noise area only on low-gamma days, Early trend only on low-gamma days; FAILED: VWAP vs gamma flip, the reel (buy range low / sell VWAP pullback), Last half hour only after negative gamma
- Momentum research thread (15 published momentum rules) -> NEAR-MISS: AHL sigmoid (M07), Cubic trend (M06), t-stat trend (M03), Breakout (Carver) (M02), KAMA system (M11), 52-week-high anchor (M12), New high + wide trail (M08), EWMAC (Carver) (M01), Dynamic speed (M04), Trend Core (M14), Trend Intensity (M10), Straddle score (M05), Quality momentum (M13), Clenow momentum (M09); FAILED: Close momentum (last 30 minutes) (M15)
- Intraday research run (25 strategies on MNQ 2019-2025) -> PASSED: Early trend + efficiency ratio (09:45-10:00); NEAR-MISS: 5-minute opening range + 09:25 check, Abnormal-day momentum (15:00 to the close), Open + ATR extension; FAILED: Pre-open box breakout + 09:25 check, Pre-open box breakout, Momentum Pinball, day trade version, Turn of the month, day session only, Friday opening-range breakout, Fed day long (13:55), 08:00-open reversion
- CE50 opening-range reel -> NEAR-MISS: CE50 opening range (Nasdaq)
- First Candle Rule video -> FAILED: First Candle Rule
- "88%+ winrate entry model" (wickless candles) -> FAILED: Wickless candles (88% win-rate claim)
- "How to find trading strategies" video -> PASSED: Supertrend Day Trade (NQ 15m); NEAR-MISS: Supertrend Day Trade on 20m bars; FAILED: Chart and calendar rules (search rounds 1-4), 12 indicators with ATR stops (search round 5), Supertrend Day Trade on 5m bars, Supertrend Day Trade on DAX / Nikkei / Russell
- QQQ noise-band options rules (screenshots) -> NEAR-MISS: QQQ noise band (intraday momentum)
- Price-action rulebook (the lab's first project) -> FAILED: 15-minute level breakout, Daily Fair Value Gap (1h), Funnel and walk-forward on TQQQ, Daily FVG on 1993-2012
- YouTube: Connors RSI(2) on the Nasdaq-100 -> FAILED: Connors RSI(2) (Nasdaq-100)
- YouTube: turn of the month on SPY -> FAILED: Turn of the month (SPY, video rule)
- YouTube: rubber band (SPY daily) -> FAILED: Rubber band (SPY daily)
- YouTube: QQQ 2-day MFI below 10 -> NEAR-MISS: QQQ 2-day MFI below 10, MFI-2 guarded (regime filter + failed-bounce stop)
- YouTube: IWM end of June -> NEAR-MISS: IWM end of June
- YouTube: Faber monthly SPY / GLD / TLT -> FAILED: Faber SPY / GLD / TLT 3 vs 10 months
- YouTube: XLP weekly RSI(2) -> FAILED: XLP weekly RSI(2)
- YouTube: Vortex + MACD 4h crypto -> NEAR-MISS: Vortex + MACD 4h (crypto)
- YouTube: Bollinger squeeze 8h crypto -> FAILED: Bollinger squeeze 8h (crypto)
- YouTube: RSI vs its EMA9, 4h crypto -> FAILED: RSI vs its EMA9 4h (crypto)
- YouTube: rolling VWAP + MACD 4h crypto -> FAILED: Rolling VWAP + MACD 4h (crypto), Value-zone MACD turn below rolling VWAP (1h)
- YouTube: EMA 34/55/200 4h crypto -> NEAR-MISS: EMA 34/55/200 ribbon pullback (1h, long only); FAILED: EMA 34/55/200 4h (crypto)
- YouTube: 3 green candles 8h crypto -> FAILED: 3 green candles 8h (crypto)
- "Trading strategy research for bots" report (round 5) -> NEAR-MISS: Multi-horizon trend 1/3/12 months (Nasdaq-100), Noise-area intraday momentum (MNQ, :00/:30 checks), Turtle System 1 / 2 on BTC + ETH, BTC above SMA(50), else cash, Donchian ensemble on top coins (Catching Crypto Trends); FAILED: 5-minute opening range breakout (control), Turtle System 1 / 2 on MNQ, Last-30-minute momentum (MNQ), Alt coins while BTC is above SMA(50)
- Zarattini, Aziz & Barbon 2024 - Beat the Market (noise-area intraday momentum) -> NEAR-MISS: Noise-area intraday momentum (MNQ, :00/:30 checks), Noise-band washout dip (big open-to-close drop, close near the low), Noise area on NR4 / low-RSI(5) days only, Two-index agreement noise area; FAILED: Noise area with a pullback entry, Noise area with the rebalancing flow
- Zarattini, Pagani & Barbon 2025 - Catching Crypto Trends (SSRN 5209907) -> NEAR-MISS: Donchian ensemble on top coins (Catching Crypto Trends)
- Turtle Trading rules (System 1 20/10, System 2 55/20, 2N stop) -> NEAR-MISS: Turtle System 1 / 2 on BTC + ETH; FAILED: Turtle System 1 / 2 on MNQ
- Round-6 scout C: 12 combined designs from the strategies the user kept -> NEAR-MISS: Three-index washout vote (daily dip), Month-end flow dip (looser IBS at the turn of the month), Noise-band washout dip (big open-to-close drop, close near the low), MFI-2 guarded (regime filter + failed-bounce stop), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, IBS dip + 15m engulfing add-on (second contract), Noise area on NR4 / low-RSI(5) days only, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score), EMA 34/55/200 ribbon pullback (1h, long only); FAILED: Dip reclaim buy-stop, Value-zone MACD turn below rolling VWAP (1h)
- Round-6 scout P: papers and quant sites -> NEAR-MISS: Lower band + IBS (Quantitativo), Volume-confirmed dip (weak close on high volume), Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), VIX reversal dip (stretch + VIX opens lower, 2b), Noise area on NR4 / low-RSI(5) days only, Momentum Pinball (Raschke / Connors), Gap-and-go on calm trend days; FAILED: Noise area with a pullback entry, Opening gap fade on stress days, Noise fade on calm high-RSI days, 1h %b / RSI(2) pullback in a daily uptrend (VXN gate)
- Round-6 scout S: YouTube / Instagram / TradingView / forums -> NEAR-MISS: Williams VIX Fix dip, Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15), Dip + VIX stretch with a deeper limit entry, VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a), Larry Williams Smash Day (long), 15m opening range + 5m close + 1h EMA50, after NR4 days, Crabel stretch breakout after NR4 days, Noise area on NR4 / low-RSI(5) days only, Momentum Pinball (Raschke / Connors); FAILED: Trend-day pullback (IRB / 50 EMA touch on days the open broke out), Chew 50 EMA on 5-15m with a day-type filter
- Larry Williams Smash Day reversal -> NEAR-MISS: Larry Williams Smash Day (long)
- Momentum Pinball (Street Smarts, 1995) -> NEAR-MISS: Momentum Pinball (Raschke / Connors)
- Williams VIX Fix (CM_Williams_Vix_Fix on TradingView) -> NEAR-MISS: Williams VIX Fix dip
- Quantitativo: lower band + IBS mean reversion ('2.11 Sharpe') -> NEAR-MISS: Lower band + IBS (Quantitativo)
- Connors VIX RSI / VIX reversal dip -> NEAR-MISS: VIX reversal dip (stretch + VIX opens lower, 2b), Connors VIX RSI dip (2a)
- Round-7 scout C: 12 original designs, 8 of them day trades -> NEAR-MISS: Pre-holiday close, Closing-pressure overnight fade, Two-index agreement noise area, FOMC press-conference reversal, CPI / jobs-report morning trades, Weekly Flush (weekly IBS dip); FAILED: Overnight weak-close bounce, Time-of-day expansion bar, First-hour width switch, Bear-rally fade (short hedge), Weekly opening range, trend side, Washout thrust
- Round-7 scout P: papers and quant research (day trades first) -> PASSED: Opening drive after a big first 5 minutes; NEAR-MISS: Dip-day limit day trade, Last-hour fade (buy a weak last hour), High-VIX night window, FOMC press-conference reversal, Dash-for-cash month-end dip buy, CPI / jobs-report morning trades, 60/40 threshold-rebalancing front-run, IBS dip + pension-flow 2nd contract; FAILED: First-hour width switch, Month-end last-hour pension flow, Noise area with the rebalancing flow
- Round-7 scout S: YouTube / Instagram / TradingView / forums / independent testers -> NEAR-MISS: Dip-day limit day trade, Two weak opening half-hours + IBS, CPI / jobs-report morning trades; FAILED: Overnight weak-close bounce, Asian 3-hour range breakout, VXN/VIX implied-move band fade, NQ-vs-ES overnight-gap reversal pair
- Round-8 scout C: designs for the dip edge, gold sessions and Sydney hours -> PASSED: Gold Asian-range London breakout; NEAR-MISS: Weekly Flush book: Nasdaq + S&P + ASX + Monday ASX relay, Dip-day OCO long (limit below + stop above), Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Gold Asian relay: buy limit after a weak COMEX day, Central-bank overshoot fade (Fed US + gold, RBA); FAILED: Four-market dip-limit book, ASX dip + super-inflow 2nd contract, Gold London-morning drive (noise area), ASX after the US night (relay / rebound / gap fade), ASX closing-auction flush, one night (MES hedge), ASX day-session noise area + early bird, ASX calendar: index-rebalance close short, end of financial year
- Round-8 scout P: papers on gold sessions, the ASX and event drifts -> NEAR-MISS: Gold dip book (uptrend IBS dip, 2 contracts on US sell-off days), Gold Asian relay: buy limit after a weak COMEX day, Fed day 2-year yield drift (3-week hold), Gold settle momentum (13:00-13:30 New York); FAILED: Short gold's Western session after an Asian run-up, Gold NFP/CPI reaction, follow to the settle, ASX after the US night (relay / rebound / gap fade), ASX closing-auction flush, one night (MES hedge), ASX day-session noise area + early bird, ASX calendar: index-rebalance close short, end of financial year, Gold calendar sweep (month-end, festivals, options expiry), Short gold before the London fixes
- Round-8 scout S: creators and independent testers (gold breakouts, Krueger, ASX) -> PASSED: Gold Asian-range London breakout; NEAR-MISS: Gold Asian relay: buy limit after a weak COMEX day, Quad-witching open fade; FAILED: Krueger late-London 15-minute candle, first break, ASX after the US night (relay / rebound / gap fade), ASX closing-auction flush, one night (MES hedge), ASX day-session noise area + early bird, ASX calendar: index-rebalance close short, end of financial year, Gold calendar sweep (month-end, festivals, options expiry)
- Boguth, Gregoire & Martineau 2019 - FOMC press conferences and the first-half-hour overshoot -> NEAR-MISS: FOMC press-conference reversal
- Etula, Rinne, Suominen & Vaittinen 2020 - Dash for Cash (RFS) -> NEAR-MISS: Dash-for-cash month-end dip buy
- Holy Grail (Street Smarts, 1995) -> FAILED: Raschke Holy Grail
- Raschke "Anti" setup -> FAILED: Raschke Anti
- Turtle Soup Plus One (Street Smarts, 1995) -> FAILED: Turtle Soup Plus One
- Al Brooks High 2 / Low 2 -> NEAR-MISS: Al Brooks High 2 / Low 2
- Hoffman Inventory Retracement Bar -> NEAR-MISS: Hoffman Inventory Retracement Bar, Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score)
- Trader DNA 10/30 EMA + Heikin-Ashi -> FAILED: Trader DNA 10/30 EMA + Heikin-Ashi, Trader DNA CCI sister
- Chew 50 EMA two-touch + engulfing -> NEAR-MISS: Chew 50 EMA two-touch + engulfing, EMA 34/55/200 ribbon pullback (1h, long only); FAILED: Chew 50 EMA on 5-15m with a day-type filter
- TTM Squeeze -> FAILED: TTM Squeeze swing
- ICT Silver Bullet (JadeCap version) -> FAILED: ICT Silver Bullet
- NR7 / narrow-range day (Crabel 1990) -> NEAR-MISS: 15m opening range + 5m close + 1h EMA50, after NR4 days, Crabel stretch breakout after NR4 days; FAILED: NR7 / inside-day bracket, NR7 long swing
- "Oops" gap reversal -> FAILED: Oops gap reversal
- Connors & Alvarez dip rules (Double 7s, 3-Day High/Low, RSI-25, TPS) -> NEAR-MISS: IBS (close near the day's low), Volatility filter on the dip signal, Dip + VIX stretch with a deeper limit entry; FAILED: Double 7s, 3-Day High/Low and Multiple Days Down, RSI-25 with a second unit / TPS, Combined dip signal (NQ+ES)
- Turnaround Tuesday with IBS -> FAILED: Turnaround Tuesday (+IBS)
- Trader's Second Brain: 70 creator strategies coded and tested -> NEAR-MISS: 15m opening range + 5m close + 1h EMA50, after NR4 days
- Quantpedia multi-asset pullback study -> FAILED: Combined dip signal (NQ+ES)
- Davey Strategy Factory interviews
- Unger interviews
- Trading in the Zone
- Basso coin-flip test
- Faber 2007 - Tactical Asset Allocation (GTAA) -> NEAR-MISS: Faber GTAA 10-month MA
- Antonacci 2012 - Dual Momentum (GEM) -> FAILED: Antonacci Dual Momentum (GEM)
- Moreira & Muir 2017 - Volatility-Managed Portfolios -> NEAR-MISS: Volatility-managed QQQ
- Moskowitz -> NEAR-MISS: Multi-horizon trend 1/3/12 months (Nasdaq-100), Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score); FAILED: 12-month time-series momentum
- Cliff -> FAILED: Overnight-only holding
- Lucca & Moench 2011/15 - Pre-FOMC drift -> FAILED: Pre-FOMC drift
- McConnell & Xu 2008 - Turn of the month -> NEAR-MISS: Month-end flow dip (looser IBS at the turn of the month); FAILED: Turn of the month
- Bouman & Jacobsen 2002 - Halloween indicator -> FAILED: Halloween (Nov-Apr)
- Baltussen et al. 2021 - Hedging demand and intraday momentum -> FAILED: Late-day momentum, Last-30-minute momentum (MNQ); NOT TESTED: Supertrend Day Trade with filters
- Gao et al. 2018 - Market intraday momentum -> NOT TESTED: Supertrend Day Trade with filters
- Boyarchenko et al. 2023 - Overnight drift -> FAILED: Overnight drift at the European open
- Harvey -> NEAR-MISS: Pension 60/40 month-end rebalancing, 60/40 threshold-rebalancing front-run, IBS dip + pension-flow 2nd contract; FAILED: Month-end last-hour pension flow, Noise area with the rebalancing flow
- Pagonidis 2013 - The IBS effect -> NEAR-MISS: IBS (close near the day's low), IBS dip + pension-flow 2nd contract, Weekly Flush (weekly IBS dip)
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
