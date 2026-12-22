# PA Lab memory - short index (2026-12-22 10:38)

A guide, not a rulebook: use it with judgement, and give every new idea its own fair test. Full details for any line: pa_lab/ontology/MEMORY_DETAILS.md (or the map's graph.json).

## Notes

- The user trades MNQ from Sydney (GMT+11), is not a programmer, and wants plain words.
- Do NOT treat 'small bars (1-5 minute) fail' as a rule. The user disagrees (2026-12-16). Judge every idea on its own test with real costs, whatever the bar size; CE50 (1-3 minute) and the noise band (1-5 minute) are near-misses.
- The user trusts TradingView results (real CME futures) and wants them as a cross-check next to the lab's long-history tests.
- Before testing a new idea, check this file: has it (or something close) been tested, and what did it fail?
- New strategies are tested only up to 31 Dec 2025. All of 2026 is kept unseen for the user's own TradingView test (the user, 2026-12-16).
- Failing only the luck test does not mean scrap: keep it as 'PASSED all but luck test' with a candidate script (the user, 2026-12-16).
- Testing before PA Lab page: https://claude.ai/artifact/EsUamHYoxRN6iwz9LWSYJB (built by scripts/make_testing_page.py). New lab scripts (survivors, 'passed all but the luck test', near-misses) go there first, ranked best to worst, for the user's TradingView test; they move to PA Lab only when the user says so.
- Holding time (the user, 2026-12-20): from intraday up to about 2 weeks is fine; move AWAY from long holds (weeks to months, e.g. multi-horizon trend, Turtle, BTC SMA50) - only use one if it is clearly excellent. Prefer intraday to a few days.
- Data hole (found 2026-12-21, results/research_bots/DATA_HOLE_NOTE.md): Dukascopy minute data (Nasdaq and S&P) has no data from about 22 Feb to 22 May 2013, so a position held over it books one fake trade (Nasdaq rose ~260-290 points). Simulators must close any position at the last close before a gap longer than 5 days. Affected (p1 slightly flattered, no verdict changes): IBS (+258 pts, 2.0% of p1), dip + VIX stretch (+287, 5.7%), dip ensemble, Double 7s, RSI-25, round-6 stretch-limit, noise-band washout, three-index vote, volume dip on MES. Hoffman IRB and Chew 50 EMA are clean.

## The user likes / doesn't like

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

## Best so far (passed / near-miss)

- Opening drive after a big first 5 minutes: PASSED · 1 minute, 5 minutes · Sharpe 0.68/0.70/2.10 · $495/yr · missed: Works on the S&P 500 too, t-test with allowance, Deflated Sharpe, Beats holding the index
- Supertrend Day Trade (NQ 15m): PASSED · 15 minutes · Sharpe 0.93/1.41/1.12 · $1,565/yr · missed: Confirmation markets (2 of 3), Works on the S&P 500 too
- Volatility filter on the dip signal: NEAR-MISS · Daily (hold days) · Sharpe 1.24/1.57/1.94 · $2,048/yr · missed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe
- IBS (close near the day's low): NEAR-MISS · Daily (hold days) · Sharpe 1.84/1.03/1.83 · $3,307/yr · missed: Luck test (shuffled market), Deflated Sharpe
- CPI / jobs-report morning trades: NEAR-MISS · 5 minutes, 1 minute · Sharpe 0.76/-0.06/1.77 · $354/yr · missed: Sharpe 0.5 in p2, Profitable in p2 and p3, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Weekly Flush (weekly IBS dip): NEAR-MISS · Weekly (hold weeks), Daily (hold days) · Sharpe 0.96/0.97/1.65 · $1,711/yr · missed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Three-index washout vote (daily dip): NEAR-MISS · Daily (hold days) · Sharpe 1.23/1.12/1.47 · $2,678/yr · missed: Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- CE50 opening range (Nasdaq): NEAR-MISS · 1 minute, 3 minutes · Sharpe 0.52/0.55/1.42 · $1,670/yr · missed: Survives real MNQ costs, Works on the S&P 500 too, Sharpe 0.5 in p2
- Hoffman Inventory Retracement Bar: NEAR-MISS · 30 minutes, 2 hours · Sharpe 0.90/0.72/1.42 · $923/yr · missed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe, t-test with allowance
- Dip + VIX stretch with a deeper limit entry: NEAR-MISS · Daily (hold days) · Sharpe 1.14/1.67/1.28 · $1,813/yr · missed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- IBS dip + pension-flow 2nd contract: NEAR-MISS · Daily (hold days) · Sharpe 1.69/1.11/1.26 · $4,973/yr · missed: Luck test (day-shift placebo), Deflated Sharpe
- Dip-day limit day trade: NEAR-MISS · Daily (hold days), 5 minutes · Sharpe 1.22/1.25/1.24 · $612/yr · missed: 30 trades per period, Works on the S&P 500 too, Deflated Sharpe
- Pre-holiday close: NEAR-MISS · Daily (hold days) · Sharpe 0.73/-0.90/1.14 · $203/yr · missed: Sharpe 0.5 in p2, Profitable in p2 and p3, 30 trades per period, Works on the S&P 500 too, Luck test (day-shift placebo)
- Noise-area intraday momentum (MNQ, :00/:30 checks): NEAR-MISS · 30 minutes, 1 minute · Sharpe -0.07/1.31/1.13 · $1,070/yr · missed: First screen (p1 Sharpe 0.3), Survives real MNQ costs, Works on the S&P 500 too, t-test with allowance, Deflated Sharpe
- Chew 50 EMA two-touch + engulfing: NEAR-MISS · 1 hour · Sharpe 0.90/0.68/1.12 · $1,238/yr · missed: Luck test (shuffled market), Works on the S&P 500 too, Deflated Sharpe
- Al Brooks High 2 / Low 2: NEAR-MISS · 2 hours · Sharpe 0.81/-0.70/1.04 · $339/yr · missed: Sharpe 0.5 in p2, Profitable in p2 and p3, Works on the S&P 500 too, Luck test (shuffled market)
- Turtle System 1 / 2 on BTC + ETH: NEAR-MISS · Daily (hold days), 1 hour · Sharpe -/1.02/1.03 · missed: Luck test (day-shift placebo), t-test with allowance, Beats holding the index
- Williams VIX Fix dip: NEAR-MISS · Daily (hold days) · Sharpe 0.95/0.44/0.97 · $1,296/yr · missed: Sharpe 0.5 in p2, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Noise-band washout dip (big open-to-close drop, close near the low): NEAR-MISS · Daily (hold days) · Sharpe 1.32/0.53/0.96 · $1,573/yr · missed: 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- BTC above SMA(50), else cash: NEAR-MISS · Daily (hold days) · Sharpe -/0.82/0.86 · missed: Luck test (day-shift placebo), t-test with allowance, Beats holding the index, Deflated Sharpe
- Connors VIX RSI dip (2a): NEAR-MISS · Daily (hold days) · Sharpe 0.85/-0.02/0.85 · $246/yr · missed: Sharpe 0.5 in p2, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Last-hour fade (buy a weak last hour): NEAR-MISS · Overnight hold, 5 minutes · Sharpe 0.53/0.62/0.85 · $709/yr · missed: 30 trades per period, Beats holding the index, Luck test (day-shift placebo), Deflated Sharpe
- Volume-confirmed dip (weak close on high volume): NEAR-MISS · Daily (hold days) · Sharpe 1.18/0.00/0.84 · $1,054/yr · missed: Sharpe 0.5 in p2, 30 trades per period, Works on the S&P 500 too, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Two weak opening half-hours + IBS: NEAR-MISS · Overnight hold, 30 minutes · Sharpe 0.55/-0.45/0.84 · $347/yr · missed: Sharpe 0.5 in p2, Profitable in p2 and p3, Beats holding the index, Luck test (day-shift placebo)
- Larry Williams Smash Day (long): NEAR-MISS · Daily (hold days) · Sharpe 0.83/1.48/0.79 · $892/yr · missed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Multi-horizon trend 1/3/12 months (Nasdaq-100): NEAR-MISS · Daily (hold days), Weekly (hold weeks) · Sharpe 0.84/0.92/0.77 · $3,100/yr · missed: Luck test (day-shift placebo), Beats holding the index, Deflated Sharpe
- Donchian ensemble on top coins (Catching Crypto Trends): NEAR-MISS · Daily (hold days) · Sharpe -/0.40/0.69 · missed: Sharpe 0.5 in p2, Luck test (day-shift placebo), Deflated Sharpe, Beats holding the index
- Two-index agreement noise area: NEAR-MISS · 30 minutes, 5 minutes · Sharpe 0.50/1.19/0.66 · $1,018/yr · missed: Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
- Fear-curve dip (VIX/VIX3M flat or inverted + RSI(2) < 15): NEAR-MISS · Daily (hold days) · Sharpe 1.03/1.04/0.65 · $1,550/yr · missed: Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- VIX reversal dip (stretch + VIX opens lower, 2b): NEAR-MISS · Daily (hold days) · Sharpe 1.06/1.21/0.62 · $948/yr · missed: 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- IWM end of June: NEAR-MISS · Daily (hold days) · Sharpe 0.49/0.26/0.61 · missed: t-test with allowance, Deflated Sharpe
- Vortex + MACD 4h (crypto): NEAR-MISS · 4 hours · Sharpe 0.79/0.29/0.60 · $1,250/yr · missed: Luck test (shuffled market)
- QQQ 2-day MFI below 10: NEAR-MISS · Daily (hold days) · Sharpe 0.97/0.85/0.55 · $2,073/yr · missed: Beats holding the index, Beats MACD(12
- Month-end flow dip (looser IBS at the turn of the month): NEAR-MISS · Daily (hold days) · Sharpe 1.65/1.06/0.50 · $2,094/yr · missed: 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Supertrend Day Trade on 20m bars: NEAR-MISS · 10 minutes, 20 minutes, 30 minutes · Sharpe 0.76/1.80/0.44 · $1,250/yr · missed: Sharpe 0.5 in p3
- IBS dip + 15m engulfing add-on (second contract): NEAR-MISS · Daily (hold days), 15 minutes · Sharpe 0.79/0.47/0.40 · $358/yr · missed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
- Compass IRB (30m Hoffman IRB with the 1/3/12-month trend score): NEAR-MISS · 30 minutes · Sharpe 1.17/1.20/0.37 · $637/yr · missed: Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe, Works on the S&P 500 too
- Pension 60/40 month-end rebalancing: NEAR-MISS · Daily (hold days) · Sharpe 0.85/0.76/0.31 · $815/yr · missed: Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Beats holding the index
- EMA 34/55/200 ribbon pullback (1h, long only): NEAR-MISS · 1 hour · Sharpe 0.36/0.40/0.30 · $454/yr · missed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Luck test (shuffled market), Deflated Sharpe, Works on the S&P 500 too
- Lower band + IBS (Quantitativo): NEAR-MISS · Daily (hold days) · Sharpe 1.26/1.30/0.28 · $2,071/yr · missed: Sharpe 0.5 in p3, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- 15m opening range + 5m close + 1h EMA50, after NR4 days: NEAR-MISS · 15 minutes, 5 minutes · Sharpe 0.68/0.95/0.19 · $714/yr · missed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
- Noise area on NR4 / low-RSI(5) days only: NEAR-MISS · 30 minutes, 1 minute · Sharpe 0.45/0.88/0.19 · $255/yr · missed: Sharpe 0.5 in p3, Luck test (shuffled market), t-test with allowance, Deflated Sharpe, Works on the S&P 500 too
- High-VIX night window: NEAR-MISS · Overnight hold, 1 minute · Sharpe 0.75/-0.25/0.14 · $317/yr · missed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Survives 0.02% cost, Works on the S&P 500 too, Luck test (day-shift placebo)
- MFI-2 guarded (regime filter + failed-bounce stop): NEAR-MISS · Daily (hold days) · Sharpe 1.31/1.26/-0.04 · $1,615/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (shuffled market), Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe
- Crabel stretch breakout after NR4 days: NEAR-MISS · 5 minutes, Overnight hold · Sharpe 0.59/0.80/-0.24 · $860/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
- Closing-pressure overnight fade: NEAR-MISS · Overnight hold, 30 minutes · Sharpe 0.54/0.12/-0.37 · $303/yr · missed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo)
- FOMC press-conference reversal: NEAR-MISS · Overnight hold, 5 minutes · Sharpe 0.57/1.19/-0.51 · $365/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), t-test with allowance, Deflated Sharpe, Beats holding the index
- Gap-and-go on calm trend days: NEAR-MISS · 15 minutes, 5 minutes · Sharpe 0.42/1.10/-0.78 · $206/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), Works on the S&P 500 too
- Momentum Pinball (Raschke / Connors): NEAR-MISS · Daily (hold days), 1 hour · Sharpe 0.81/0.10/-0.91 · $321/yr · missed: Sharpe 0.5 in p2, Sharpe 0.5 in p3, Profitable in p2 and p3, Luck test (shuffled market), t-test with allowance, Works on the S&P 500 too
- Dash-for-cash month-end dip buy: NEAR-MISS · Daily (hold days) · Sharpe 0.70/1.35/-1.15 · $791/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), Beats holding the index
- 60/40 threshold-rebalancing front-run: NEAR-MISS · Daily (hold days) · Sharpe 0.84/0.60/-1.15 · $304/yr · missed: Sharpe 0.5 in p3, Profitable in p2 and p3, 30 trades per period, Luck test (day-shift placebo), Deflated Sharpe
- QQQ noise band (intraday momentum): NEAR-MISS · 1 minute, 5 minutes · missed: Works on the S&P 500 too
- Volatility-managed QQQ: NEAR-MISS · Monthly (hold months) · missed: Luck test (shuffled market), Works on the S&P 500 too
- Faber GTAA 10-month MA: NEAR-MISS · Monthly (hold months) · missed: Beats holding the index, Luck test (shuffled market)

## Tried - doesn't work as tested (don't re-run unchanged; parts may still be reused)

- 15-minute level breakout (15 minutes): Backward check 2013-2021, Works on the S&P 500 too
- Daily Fair Value Gap (1h) (1 hour, Daily (hold days)): Backward check 2013-2021, Old-years gate (Yahoo 1993-2012)
- Funnel and walk-forward on TQQQ (15 minutes, 1 hour): Profitable in p2 and p3
- First Candle Rule (1 minute, 5 minutes): Sharpe 0.5 in p3, Beats random directions
- Wickless candles (88% win-rate claim) (1 minute, 5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days)): Sharpe 0.5 in p2, Sharpe 0.5 in p3
- 2 Breaks 1 Tap (1 minute, 5 minutes, 15 minutes, 30 minutes, 1 hour, 4 hours): Luck test (shuffled market), Deflated Sharpe
- Chart and calendar rules (search rounds 1-4) (Daily (hold days), 1 hour, 5 minutes): Luck test (shuffled market), Beats holding the index
- 12 indicators with ATR stops (search round 5) (5 minutes, 15 minutes, 1 hour, 4 hours, Daily (hold days)): Luck test (shuffled market)
- Supertrend Day Trade on 5m bars (5 minutes): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- Antonacci Dual Momentum (GEM) (Monthly (hold months)): Beats holding the index
- 12-month time-series momentum (Monthly (hold months)): Beats holding the index
- Overnight-only holding (Overnight hold): Survives real MNQ costs, Beats holding the index
- Pre-FOMC drift (Daily (hold days)): Profitable in p2 and p3
- Turn of the month (Daily (hold days)): Beats holding the index
- Halloween (Nov-Apr) (Monthly (hold months)): Beats holding the index
- Late-day momentum (30 minutes): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- Overnight drift at the European open (Overnight hold): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- Supertrend Day Trade on DAX / Nikkei / Russell (15 minutes): Confirmation markets (2 of 3)
- Turtle Soup Plus One (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- NR7 / inside-day bracket (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- Oops gap reversal (Daily (hold days)): Old-years gate (Yahoo 1993-2012), Works on the S&P 500 too
- Fade yesterday's high/low (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- Break yesterday's high/low (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- Narrow week bracket (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- Daily FVG on 1993-2012 (Daily (hold days)): Old-years gate (Yahoo 1993-2012)
- Overnight range break/fade (1 minute, Daily (hold days)): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- First-hour range break/fade (1 minute): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- Weekend gap at the Sunday reopen (1 minute): First screen (p1 Sharpe 0.3)
- Double 7s (Daily (hold days)): Sharpe 0.5 in p2, Luck test (shuffled market)
- 3-Day High/Low and Multiple Days Down (Daily (hold days)): Sharpe 0.5 in p2, Sharpe 0.5 in p3
- RSI-25 with a second unit / TPS (Daily (hold days)): Sharpe 0.5 in p2, 30 trades per period
- Turnaround Tuesday (+IBS) (Daily (hold days)): Sharpe 0.5 in p3, Profitable in p2 and p3
- NR7 long swing (Daily (hold days)): Sharpe 0.5 in p2, Profitable in p2 and p3
- Combined dip signal (NQ+ES) (Daily (hold days)): Sharpe 0.5 in p3, Luck test (shuffled market)
- FOMC even weeks 2/4/6 (Daily (hold days)): Sharpe 0.5 in p2, Sharpe 0.5 in p3
- MAC(5) 4-day index reversal (Daily (hold days)): Sharpe 0.5 in p2, Sharpe 0.5 in p3
- Raschke Holy Grail (4 hours): Sharpe 0.5 in p2, Works on the S&P 500 too
- Trader DNA 10/30 EMA + Heikin-Ashi (4 hours): Profitable in p2 and p3, Luck test (shuffled market)
- Trader DNA CCI sister (4 hours): Sharpe 0.5 in p2, Profitable in p2 and p3
- Raschke Anti (4 hours): Sharpe 0.5 in p3, Luck test (shuffled market)
- TTM Squeeze swing (1 hour, 2 hours, 4 hours): Profitable in p2 and p3, Luck test (shuffled market)
- ICT Silver Bullet (1 minute, 5 minutes): First screen (p1 Sharpe 0.3), Survives real MNQ costs
- Faber SPY / GLD / TLT 3 vs 10 months (Monthly (hold months)): equal-thirds buy-and-hold did better in 2023-25 (1.35 vs 1.70)
- Rubber band (SPY daily) (Daily (hold days)): well below holding in 2023-25 (SPY 0.74 vs 1.43)
- Connors RSI(2) (Nasdaq-100) (Daily (hold days)): far below holding QQQ / MNQ in 2023-25
- Turn of the month (SPY, video rule) (Daily (hold days)): lost money from Aug 2024 (p3 SPY -0.49, MNQ -0.17)
- XLP weekly RSI(2) (Weekly (hold weeks)): good before 2021, lost in 2023-25 (test -0.42)
- EMA 34/55/200 4h (crypto) (4 hours): crypto just under holding (1.02 vs 1.08); MNQ lost from Aug 2024
- Bollinger squeeze 8h (crypto) (8 hours): crypto just under holding and the 8h MACD; loses on MNQ
- RSI vs its EMA9 4h (crypto) (4 hours): crypto below holding with very deep drops; MNQ lost in p2
- 3 green candles 8h (crypto) (8 hours): strong before 2023, weak since; MNQ p2 negative
- Rolling VWAP + MACD 4h (crypto) (4 hours): weakest crypto idea (test 0.69); MNQ video version loses
- 5-minute opening range breakout (control) (5 minutes): control - about zero after costs, as two replications found (confirms the fill/cost model)
- Turtle System 1 / 2 on MNQ (Daily (hold days)): dead at the first screen (no p1 pick reached 0.3); the shorts lose; the same rules worked on crypto
- Last-30-minute momentum (MNQ) (30 minutes): no version positive in any period at MNQ cost; about zero even before costs (as Bot A found)
- Alt coins while BTC is above SMA(50) (Daily (hold days)): test 2023-25 Sharpe 0.47, p3 0.02; alts far behind BTC
- Dip reclaim buy-stop (Daily (hold days)): dead at the 1993-2012 gate (Nasdaq -138% summed, 12 of 72 versions positive); daily bars could not tell stop-before-fill, so inconclusive
- Noise area with a pullback entry (30 minutes, 5 minutes): p1 0.28 < 0.3 at real cost; the plain immediate entry is better (0.31 / 1.44 / 1.19)
- Opening gap fade on stress days (5 minutes): p1 0.24 < 0.3; slot shuffle 0.82
- Noise fade on calm high-RSI days (30 minutes): no version positive in any period, even before costs - the mirror of the noise area loses, more evidence the noise-area momentum is real
- Trend-day pullback (IRB / 50 EMA touch on days the open broke out) (15 minutes, 5 minutes): p1 0.15 < 0.3 at real cost (0.35 at 0.005%); strong 2021-2025 only
- 1h %b / RSI(2) pullback in a daily uptrend (VXN gate) (1 hour): p1 0.27 < 0.3 on only 86 trades; strong only in 2021-2024
- Chew 50 EMA on 5-15m with a day-type filter (15 minutes, 10 minutes, 5 minutes): p1 0.21 < 0.3 at real cost (0.46 at 0.005%); 5 of 72 versions positive in all periods; S&P loses
- Value-zone MACD turn below rolling VWAP (1h) (1 hour): p1 0.14 < 0.3; it only looked like it passed (0.35) before the Feb-May 2013 data-hole fix
- Overnight weak-close bounce (Overnight hold): dead at the 1993-2012 gate: lost on the S&P (Nasdaq fine)
- Time-of-day expansion bar (30 minutes): p1 0.16 < 0.3; a few big short days made it
- Asian 3-hour range breakout (1 minute): p1 0.12 < 0.3; lost on the S&P; worst drop $23k
- First-hour width switch (5 minutes): 0 of 24 versions positive in p1
- VXN/VIX implied-move band fade (1 minute): 0 of 12 positive; band days keep trending
- NQ-vs-ES overnight-gap reversal pair (1 minute): 0 of 12 positive; the relative gap continues
- Month-end last-hour pension flow (5 minutes): 0 of 8 positive in p1 (7 of 8 in p2 and p3)
- Noise area with the rebalancing flow (30 minutes, 5 minutes): MES pick p1 -0.18 (MNQ, info only, 0.40 / 1.80 / 0.60)
- Bear-rally fade (short hedge) (Daily (hold days)): p1 0.15 < 0.3; helped 2022 but hurts the IBS mix
- Weekly opening range, trend side (Weekly (hold weeks), Daily (hold days)): p1 0.05 < 0.3; about zero after costs
- Washout thrust (Daily (hold days)): dead at the 1993-2012 gate (lost on both indices)

## Listed, not tested yet

- Supertrend Day Trade with filters: The survivor plus a busy-day filter, a first-half-hour direction filter and risk sizing. Waiting for round 8.
- Same-half-hour periodicity: Not tested: the reason fails at the index level (negative in Baltussen et al. Table 4).
- VWAP trend: Not tested: no real volume in the CFD data.
- Round numbers: Not run: contested for indices, and limit fades already lost.

## Patterns seen (details in MEMORY_DETAILS.md)

- Wide stops beat tight stops
- No tight stops on mean reversion
- Targets - modest in pullbacks, wide in breakouts
- Break-even does nothing; 1R trails and time stops hurt (intraday setups)
- A filter must remove losers after the pick too
- Long-only results are often just the market going up
- Published effects fade after publication
- Try enough versions and luck looks like skill
- Video claims overstate
- The older years are the real test
- Where the bar closes matters more than the pattern
- Second entries beat first entries
- Liquidity sweep and stop beyond it help a little
- Sizing by volatility smooths, does not create, an edge
- Yesterday's high/low is not a level that pays
- One market is not enough
- Fixed costs bite harder when the index was lower
- Smaller drops are not an edge - beat the baselines
- None of round 6's 25 variations beat the originals the user kept (plain IBS, dip + VIX)
- The dip edge as a day trade keeps only a slice
- Round 7 intraday dead ends
- CPI / jobs mornings: no better than random days
- Flow and event edges are real but too rare to pass
- An edge in the first minute after entry is fragile
- Pension-flow signal: size with it, do not filter
