"""Build the 'Testing before PA Lab' page: lab candidate Pine scripts the user can copy and test on TradingView.

Nothing here touches pa_lab/tradingview or the PA Lab scripts page. Run: python3 pa_lab/scripts/make_testing_page.py
"""
import html
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RB = LAB / "results" / "research_bots"
OUT = LAB / "testing_lab" / "testing_page.html"

# status: keep = passed all but the luck test; near = near-miss; fail = failed more than the luck test
SCRIPTS = [  # first 6 best to worst; then the 16 Dec additions: top 3, then the rest, each best to worst
    dict(id="ibs", name="IBS dip buy (MNQ, MES, QQQ, SPY - any timeframe)", status="keep", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/d1_dip/ibs/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 minutes best) or a daily chart. It builds the 09:30-16:00 day itself and trades at the 16:00 close, like the lab - about 8 am Sydney.",
         result="Real costs, Sharpe 2013-21 / 2021-24 / 2024-26: Nasdaq 1.84 / 1.03 / 1.83, about $3,300 a year on 1 MNQ (worst drop about $4,000); S&P 500 0.63 / 1.05 / 2.38, about $1,440 a year on 1 MES (worst drop about $3,100). Profitable unchanged on DAX (barely), Nikkei and Russell. Beat holding Nasdaq.",
         failed="Only the luck tests: shuffle across all 3,820 dip versions (p 0.77) and deflated Sharpe. Its t-test passed.",
         settings="Buy when IBS < 0.20; sell at the first close above the 5-day average or after 15 days; emergency stop 6 x ATR."),
    dict(id="turtle", name="Turtle System 1 / 2 (daily, BTC + ETH)", status="keep", added="17 Dec 2026", round="Round 5",
         file=RB / "round5/crypto/idea6_turtle_candidate.pine",
         chart="Daily chart of BTCUSDT or ETHUSDT (System 1 = 20/10, System 2 = 55/20 in the settings). Long only. Orders are stop orders, so they can be set ahead. Also runs on MNQ1!/MES1! (at least 1 contract per unit).",
         result="BTC + ETH, Sep 2018 - Dec 2025, 0.1% a side: System 1 Sharpe 1.13 train / 1.49 test 2023-25, 1.02 and 1.03 in the lab's later periods, 1.44 at double cost. About 38% a year, worst drop 25% (holding BTC: 77%). All 30 Turtle versions made money in both train and test.",
         failed="Only the luck test, by a hair (family-wise 0.056, needs 0.05). The deflated Sharpe passed. On MNQ the same Turtle rules failed (round 5).",
         settings="Buy stop at the 20-day high, out at the 10-day low or a 2N stop, add a unit every 0.5N up to 4, 1% risk per unit, System 1 skip rule on."),
    dict(id="vortex", name="Vortex + MACD (4-hour, crypto)", status="keep", note="Needs to be reviewed or removed.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/candidate.pine",
         chart="4-hour chart of BTCUSDT, ETHUSDT or another major coin. Long only.",
         result="8 Binance coins, test years 2023-2025: Sharpe 1.46 vs 1.08 for holding the coins and 0.92 for MACD 12/144/9. Worst drop 17% vs 54% holding. On MNQ: about $1,250 a year on 1 MNQ but not better than holding.",
         failed="Luck test after allowing for all 12 judged versions (p 0.38). Half its profit came in 2021.",
         settings="Stop 2 x ATR (the video uses 1.5 - change it in the settings), volume filter on, Vortex 14."),
    dict(id="multitrend", name="Multi-horizon trend 1/3/12 months (MNQ, MES, QQQ, SPY - any timeframe)", status="keep", added="17 Dec 2026", round="Round 5",
         file=RB / "round5/mnq/i3_multi_trend/candidate.pine",
         chart="MNQ1!, MES1!, NQ1!, ES1!, QQQ or SPY on any chart: intraday (15m/30m/1h give the most history) or daily. It builds the 09:30-16:00 day and decides at the 16:00 close each Friday. Needs about 13 months of history before the first trade. Buys only.",
         result="Nasdaq to 31 Dec 2025 at $1.50/side + 1 tick: Sharpe 0.84 / 0.92 / 0.77 (and 0.65 in 1986-2012), about $3,100 a year on 1 MNQ, worst drop $2,127. In 2022 it lost $2,127 vs -$10,761 for holding 1 MNQ.",
         failed="Only the luck test (day-shift placebo p 0.25). It does not beat simply holding at the same risk (0.84 vs 0.93) - its value is sitting out bear markets.",
         settings="Score = average of up/down over the last 1, 3 and 12 months; hold long while the score is above 0, re-checked weekly; 1 contract (or the paper's volatility sizing)."),
    dict(id="btcsma", name="BTC above its 50-day average, else cash", status="keep", added="17 Dec 2026", round="Round 5",
         file=RB / "round5/crypto/idea5_sma_filter_candidate.pine",
         chart="Daily chart of BTCUSDT (works on any chart; a filter market can be added in the settings).",
         result="BTC, Sep 2018 - Dec 2025, 0.1% a side: Sharpe 1.16 train / 1.57 test (holding BTC 1.42), 0.82 and 0.86 in the lab's later periods. About $5,600 a year per $10,000.",
         failed="Only the luck test (family-wise 0.096). Worst drop is still 58% (27% in 2023-25).",
         settings="Hold while the daily close is above the 50-day average; sell at the first close below it."),
    dict(id="irb", name="Hoffman IRB (30-minute)", status="near", good="Good to use.", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/s1_pullbacks/hoffman_irb/candidate.pine",
         chart="30-minute MNQ1! or NQ1! chart. Trades New York hours, buys and sells.",
         result="Real MNQ costs: Sharpe 0.90 / 0.72 / 1.42, about $920 a year on 1 MNQ, worst drop about $1,800.",
         failed="Luck test (family-wise p 1.00; re-pick p 0.075) and not confirmed on the S&P 500.",
         settings="Pullback bar with open and close in the bottom 55%, steep 20 EMA, 2-hour trend agrees; stop 2 x ATR, 1R target, EMA trail, out after 10 sessions."),
    dict(id="noisearea", name="Noise-area intraday momentum (:00/:30)", status="near", good="Very good to use.", added="17 Dec 2026", round="Round 5",
         file=RB / "round5/mnq/i1_noise_area/candidate.pine",
         chart="1 to 30-minute MNQ1! or NQ1! chart, New York hours (needs automation - trades while you sleep).",
         result="Before costs the direction call is real (passed the luck test, p 0.001). At MNQ cost: Sharpe -0.07 / 1.31 / 1.13 - about $1,070 a year overall, almost all since 2018.",
         failed="2013-2021 at real MNQ cost (the fixed $4 round trip was a big share of the small moves when Nasdaq was low), the S&P 500, and it loses without its best 1% of trades.",
         settings="Bands = open x (1 +/- 1.5 x 20-day average move from the open at that time); checked every 30 min; stop at the tighter of band and VWAP; flat at the close."),
    dict(id="iwm", name="IWM end of June", status="keep", info="Good, but will not be used.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea5_iwm_june/candidate.pine",
         chart="IWM daily chart (lab-tested). Also runs on MNQ1!, MES1!, QQQ or SPY on any intraday chart (up to 1 hour) or daily: it finds each New York day and trades at the 16:00 close (13:00 on half-days).",
         result="Beat buy-and-hold and MACD in 2023-2025; positive in every period; about +1.5% of capital a year (about $69 a year on 1 micro Russell).",
         failed="t-test and deflated Sharpe of the luck tests; only 26 trades ever, 3 in 2023-2025.",
         settings="Buy at the close of the first trading day after 23 June, sell at the close of the first trading day of July."),
    dict(id="donchian", name="Donchian ensemble (daily, one coin)", status="near", info="Alright on MNQ and MES.", added="17 Dec 2026", round="Round 5",
         file=RB / "round5/crypto/idea4_donchian_ensemble_candidate.pine",
         chart="Daily chart of BTCUSDT (set bars per year to 252 for stocks). On MNQ1!/MES1! the weight becomes 0, 1 or 2 contracts (setting).",
         result="BTC alone: Sharpe 1.26 train / 1.06 test, worst drop 20%, about 18% a year. The paper's 20-coin portfolio did much worse than it claimed (Sharpe 0.90, 7% a year, mostly in cash).",
         failed="Weak Aug 2024 - Dec 2025 (Sharpe 0.40), the luck test (0.30), and it does not beat holding BTC except on drops.",
         settings="9 Donchian breakouts (5 to 360 days), each exits at its channel middle; size = 25% volatility target per model, capped at 2x."),
    dict(id="pension", name="60/40 month-end rebalancing (MES)", status="fail", info="Nothing crazy - probably not.", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/d2_flows/pension_rebalance/candidate.pine",
         chart="MES1!, ES1! or SPY (also MNQ/QQQ) on any chart: 1-30 minutes, 1 hour or daily. Its 12-month history comes from daily data, so it can trade from the first month-end even on short intraday charts. Trades only around each month-end (green/red background while in a trade).",
         result="MES about $900 a year 2013-21, $1,030 a year 2021-24, $510 a year 2024-26. Buys made the money; sells lost.",
         failed="2024-26 Sharpe 0.31 (needs 0.5), too few trades then (28), and the luck test (p 0.745).",
         settings="5 trading days before month-end: bonds ahead month-to-date -> buy, stocks ahead -> sell; only big months; opposite position on the 1st day of the new month."),
    dict(id="brooks", name="Al Brooks High 2 / Low 2 (2-hour)", status="fail", info="Alright, but nothing crazy.", added="15 Dec 2026", round="Round 3",
         file=RB / "round3/s2_setups/brooks_h2/candidate.pine",
         chart="2-hour MNQ1! or NQ1! chart.",
         result="Real MNQ costs: Sharpe 0.81 / -0.70 / 1.04, about $340 a year on 1 MNQ.",
         failed="Lost money Oct 2021 - Jul 2024, the luck tests, and the S&P 500.",
         settings="Second pullback entry that touched the 20 EMA, strong signal bar, stop past the second leg, 1R target, break-even after 1R."),
    # ---- added 16 Dec 2026, group A (top 3), best to worst
    dict(id="vixdip", name="Dip buy + VIX stretch (any timeframe)", status="keep", good="Very, very good - this could be the method.", note="But watch out for backtesting errors - the lab backtested this up to 6 Nov 2026 (only 7 Nov 2026 onwards is unseen).", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/d1_dip/vol_filter/candidate.pine",
         chart="MNQ1!, NQ1!, QQQ (with CBOE:VXN) or MES1!, ES1!, SPY (set the volatility symbol to CBOE:VIX) on any intraday chart (1-30 minutes best) or a daily chart. It builds the 09:30-16:00 day and trades at the 16:00 close - about 8 am Sydney.",
         result="Nasdaq + S&P, real costs: Sharpe 1.24 / 1.57 / 1.94 (2013-21 / 2021-24 / 2024-26), about $2,050 a year on 1 MNQ (and $1,000 on 1 MES), worst drop about $2,200. Beat holding Nasdaq. Profitable at the stress cost.",
         failed="Only the luck tests: t-test after allowing for all versions (p 0.09), deflated Sharpe, and the shuffle over all 3,820 dip versions (p 0.21; it passes over the 8 dip picks, p 0.02). Other markets not checked.",
         settings="Buy at the close when any dip sign shows (IBS < 0.2, lowest close of 7 days, 3 down days, RSI(4) < 25) AND yesterday's VXN/VIX is 5% above its 10-day average; sell at the first close above the 5-day average or after 15 days; emergency stop 6 x ATR."),
    dict(id="mfi2", name="QQQ 2-day MFI (any timeframe)", status="near", good="Pretty good.", note="I would look at the risk profile for this - it loses a lot when it loses.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea4_mfi2/candidate.pine",
         chart="QQQ, SPY, MNQ1! or MES1! on any intraday chart (1-30 minutes best) or a daily chart; trades at the 16:00 close. For MNQ1!/NQ1! set the signal symbol to NASDAQ:QQQ (MES1!/ES1!: AMEX:SPY) - the lab traded MNQ on QQQ's volume.",
         result="MNQ, real costs: Sharpe 0.97 / 0.85 / 0.55, about $2,070 a year on 1 MNQ ($4,375 a year in 2023-25), worst drop about $4,500, 75% winners. All 15 versions made money.",
         failed="Did not beat simply holding the Nasdaq in 2023-25 (Sharpe 1.08 vs 1.52) and just missed MACD (1.12), so the luck tests were not run.",
         settings="Buy at the close when MFI(2) < 10; sell at the first close above the prior day's high or after 10 days; no stop."),
    dict(id="chew", name="Chew 50 EMA two-touch + engulfing (1-hour)", status="near", info="Works better on smaller timeframes than on the bigger ones.", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/s1_pullbacks/chew_50ema/candidate.pine",
         chart="1-hour MNQ1! or NQ1! chart. Signals in New York hours, buys and sells.",
         result="Real MNQ costs: Sharpe 0.90 / 0.68 / 1.12, about $1,240 a year on 1 MNQ, worst drop about $1,850. Buys made most of it.",
         failed="Luck tests (shuffle p 1.00 over 103,680 versions; re-pick p 0.16) and it lost money on the S&P 500.",
         settings="Engulfing bar after 2 touches of the 50 EMA in the last 5 bars, bar ends 09:45-16:00 NY; stop 2 x ATR, 2R target, break-even at 1R, ATR trail, out after 20 bars."),
    # ---- group B, best to worst
    dict(id="rubber", name="Rubber band (any timeframe)", status="fail", info="Works fine, but it holds trades a long time - usually 1-2 weeks.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea3_rubber_band/candidate.pine",
         chart="SPY, QQQ, MNQ1! or MES1! on any intraday chart (1-30 minutes best) or a daily chart; trades at the 16:00 close (for MNQ: 3.0 stretch and a 3 x ATR stop).",
         result="MNQ, real costs: Sharpe 0.47 / 0.65 / 1.14, about $1,430 a year on 1 MNQ, worst drop about $5,900. SPY: 77% winners, positive in every period.",
         failed="Far below holding in 2023-25 (SPY 0.74 vs 1.43).",
         settings="Buy at the close when price is 2.0 x the 5-day range below the 5-day high; sell at the first close above the prior day's high."),
    dict(id="ema3455", name="EMA 34/55/200 (4-hour, crypto)", status="fail", info="Has potential - worked well on the 1-hour chart.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea12_ema_34_55_200/candidate.pine",
         chart="4-hour chart of BTCUSDT, ETHUSDT or another major coin. Buys and sells.",
         result="8 coins, 2023-25: Sharpe 1.00 (holding 1.08), worst drop 80%+. MNQ video rule: about $510 / $1,310 / -$3,250 a year on 1 MNQ (2013-21 / 2021-24 / 2024-25).",
         failed="Just below holding the coins; huge drops; lost money on MNQ in 2024-25.",
         settings="EMA34 crosses EMA55 with price on the same side of EMA55 and EMA200; out on the cross back; stop 3 x ATR (video 2)."),
    dict(id="connors", name="Connors RSI(2) (any timeframe)", status="fail", info="It's fine - nothing crazy though.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea1_connors_rsi2/candidate.pine",
         chart="QQQ, SPY, MNQ1! or MES1! on any intraday chart (1-30 minutes best) or a daily chart. Decides at the 16:00 close and buys at the next day's 09:30 open (for MNQ: RSI below 5 with a 2 x ATR stop).",
         result="MNQ video rule, real costs: Sharpe 0.55 / 0.54 / 0.94, about $810 a year on 1 MNQ, worst drop about $2,700. All 15 versions made money.",
         failed="Far below holding QQQ/MNQ. The 200-day filter removed the better trades.",
         settings="Above the 200-day average, below the 5-day average and RSI(2) < 15 -> buy next open; sell at the first close above the 5-day average."),
    dict(id="rsiema9", name="RSI vs its EMA9 (4h/8h, crypto)", status="fail", info="Nothing crazy.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea10_rsi_ema9/candidate.pine",
         chart="8-hour chart of a major coin (video: 4-hour, stop 1.5). Long only.",
         result="8 coins, video rule: Sharpe 1.19 then 0.94 in 2023-25, very deep drops. MNQ video rule: about $1,015 / -$91 / $3,840 a year on 1 MNQ.",
         failed="Below holding the coins; only 12 of 30 versions positive in 2023-25; lost on MNQ in 2021-24.",
         settings="Above EMA200 and RSI crosses up through its EMA9 (above 50) or pulls back into 44-55; out when EMA20 < EMA50; stop 2 x ATR."),
    dict(id="tom", name="Turn of the month (any timeframe)", status="fail", info="Alright.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea2_turn_of_month/candidate.pine",
         chart="SPY, QQQ, MNQ1! or MES1! on any intraday chart (up to 1 hour) or a daily chart; trades at the 16:00 close (for MNQ: 4th-last day in, 4th day out, no stop).",
         result="MNQ video rule, real costs: Sharpe 0.88 / 0.71 / -0.17, about $1,430 a year on 1 MNQ but lost in 2024-25; worst drop about $7,000.",
         failed="Lost money Aug 2024 - Dec 2025 and below holding in 2023-25. The effect has faded.",
         settings="Buy at the close of the 5th-last trading day of the month, sell at the close of the 3rd trading day of the next; stop 2 x ATR."),
    dict(id="vwapmacd", name="Rolling VWAP + MACD (4-hour, crypto)", status="fail", good="Pretty good.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea11_vwap_macd/candidate.pine",
         chart="4-hour chart of a major coin. Buys and sells. Worth a look on MNQ1! with real volume.",
         result="8 coins: Sharpe 0.76 then 0.69 (video), the tuned version fell to 0.06 in 2023-25. MNQ video rule lost (about -$800 a year in 2021-24).",
         failed="Weakest of the six crypto ideas: below holding, tuned version collapsed, lost on MNQ.",
         settings="Close crosses the 7-day rolling VWAP with a fresh MACD cross, rising histogram, RSI > 50, high volume, above EMA200; stop 3 x ATR, 3R target."),
    dict(id="r6vote", name="Three-index washout vote", status="keep", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/vote3/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 3 days (max 7).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 1.23 / 1.12 / 1.47, about $2,678 a year on 1 MNQ; S&P about $1,496 a year on 1 MES. Steadiest of round 6. Worst drop $3,552.",
         failed="Only the luck tests. Plain IBS (#1) still did better overall.",
         settings="Buy at the close when 3+ of 6 washout votes agree (Nasdaq, S&P and Russell IBS < 0.25, QQQ/SPY 2-day MFI < 20, RSI(3) < 20, VXN/VIX stretched); sell above the 5-day average or after 7 days; 6 ATR emergency stop."),
    dict(id="r6fear", name="Fear-curve dip (VIX / VIX3M)", status="keep", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1a/fear_curve/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold 3 days (max 10).",
         result="Nasdaq + S&P pooled Sharpe 1.03 / 1.04 / 0.65; about $1,550 a year on 1 MNQ, $953 on 1 MES. Worst drop $4,848.",
         failed="Only the luck tests. Did not beat dip + VIX (#12) on the same days.",
         settings="Buy at the close when yesterday's VIX / VIX3M >= 0.90 (fear curve flat or inverted) and RSI(2) < 15; sell at a close above the prior day's high or after 10 days; 3 ATR stop."),
    dict(id="r6month", name="Month-end flow dip", status="keep", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/month_flow/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 2 days (max 5).",
         result="Nasdaq Sharpe 1.65 / 1.06 / 0.50 (2024-25 right on the bar), about $2,094 a year on 1 MNQ; S&P weaker ($987).",
         failed="Only the luck tests, but 2024-25 is borderline (S&P 0.28).",
         settings="In the last 3 / first 2 trading days of a month buy when IBS < 0.5; outside that only when IBS < 0.2 and VXN/VIX is stretched; sell above the 5-day average or after 5 days."),
    dict(id="r6nwash", name="Noise-band washout", status="keep", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/noise_wash/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 3 days (max 5).",
         result="Nasdaq Sharpe 1.32 / 0.53 / 0.96, about $1,573 a year on 1 MNQ; S&P about $1,082 on 1 MES.",
         failed="Only the luck tests; 2021-24 borderline, and its extra trades beyond plain IBS lost money.",
         settings="Buy at the close after an unusually big 09:30-16:00 drop (2 x its 14-day average) that closes near the low (IBS < 0.35); sell above the 5-day average or after 5 days; 3 ATR stop."),
    dict(id="r6stretch", name="VIX-stretch dip + optional second limit buy", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1a/stretch_limit/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 3 days (max 7).",
         result="Pooled Sharpe 1.14 / 1.67 / 1.28, about $1,813 a year on 1 MNQ (about $3,100 with the 'close + second limit' 2-contract mode). Close to the user's dip + VIX (#12).",
         failed="Too few trades in 2024-25 (25) and the luck tests. Limit-only entries missed the best bounces.",
         settings="Dip (IBS < 0.2, 7-day low, 3 lower days or RSI(4) < 25) + VXN/VIX 8% above its 10-day average; buy at the close (optional 2nd contract on a limit 0.5 ATR lower); sell above the 5-day average or after 7 days."),
    dict(id="r6band", name="Lower band + IBS", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/band_ibs/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold 3 days (max 10).",
         result="Nasdaq Sharpe 1.26 / 1.30 / 0.28, about $2,071 a year on 1 MNQ; S&P $1,091.",
         failed="Weak 2024-25 and the luck tests.",
         settings="Buy at the close below (10-day high - 2 x average range) with IBS < 0.25; sell at a close with IBS > 0.8 or after 10 days."),
    dict(id="r6compass", name="Compass IRB (30-minute, long only)", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t3/compass_irb/candidate.pine",
         chart="30-minute MNQ1! chart (15m and 1h also ran). Trades New York hours - needs automation. Hold median 16 hours (max about 5 days).",
         result="Sharpe 1.17 / 1.20 / 0.37, about $640 a year on 1 MNQ, worst drop $1,446. All 72 versions profitable in every period; beat random entries (p 0.001).",
         failed="Weak 2024-25 and the family-wise luck test; little on MES.",
         settings="Your Hoffman IRB (#6), but only when the daily 1/3/12-month trend compass points up (2 of 3); stop 2 ATR, target 1.5R."),
    dict(id="r6orb", name="15-min opening range after narrow days", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i18_orb15_crabel/candidate_orb15.pine",
         chart="1 or 5-minute MNQ1! chart. Trades 09:50-15:55 New York - needs automation. Hold about 4 hours, flat by 15:55.",
         result="Sharpe 0.68 / 0.95 / 0.19, about $714 a year on 1 MNQ; profitable every year since 2016. Passed the luck test within its own versions (p 0.028).",
         failed="Weak 2024-25 and the round-wide luck test; little on MES.",
         settings="Only after an NR4 day; break of the 09:30-09:45 range on a 5-minute close with the 1-hour EMA50 agreeing; stop the other side, target 2R."),
    dict(id="r6vixfix", name="Williams VIX Fix dip", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/vix_fix/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold 3 days (max 9).",
         result="Nasdaq Sharpe 0.95 / 0.44 / 0.97, about $1,296 a year on 1 MNQ; S&P steadier (1.01 / 0.92 / 1.02, $1,116 on 1 MES).",
         failed="Weak 2021-24 on Nasdaq and the luck tests.",
         settings="Buy at the close on a VIX Fix spike day with IBS < 0.3; sell at a close above the prior day's high or after 10 days; 3 ATR stop."),
    dict(id="r6addon", name="IBS dip + 15-min engulfing add-on", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i19_dip_addon/candidate.pine",
         chart="1, 3, 5 or 15-minute MNQ1! chart. The dip buy is at the close; the add-on trades 10:00-15:00 New York - needs automation.",
         result="The add-on alone made about $358 a year on 1 MNQ on top of the IBS dip, and only works after dip days (random days lose, p 0.002).",
         failed="Add-on Sharpe just under the bar (0.47 / 0.40) and the luck tests; adds money, not quality.",
         settings="Your IBS dip (#1) plus a 2nd contract on a 15-minute bullish engulfing above the 15-minute EMA50 in the next 2 sessions; the add-on leaves below VWAP."),
    dict(id="r6vixrev", name="VIX reversal dip", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1a/vix_rsi/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 3 days (max 10).",
         result="Pooled Sharpe 1.06 / 1.21 / 0.62, about $948 a year on 1 MNQ; 82% winners.",
         failed="Too few trades (about 3-4 a year) and the luck tests.",
         settings="VIX 15% above its 10-day average, RSI(2) < 30, and today the VIX opened lower (fear turning); sell when RSI(2) > 65 or after 10 days. Mode 2a = Connors VIX RSI (weaker)."),
    dict(id="r6smash", name="Larry Williams Smash Day", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1a/smash_day/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 2 days (max 11). The buy stop can be set before bed.",
         result="Nasdaq Sharpe 0.83 / 1.48 / 0.79, about $892 a year on 1 MNQ; 94% winners.",
         failed="Too few trades and the luck tests. Buying the same days at the close earned about 3x more.",
         settings="After a day that closes below the 5-day low (or up but near its low), buy stop above its high; sell at the first profitable close or after 10 days."),
    dict(id="r6mfig", name="MFI-2 guarded", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/mfi_guard/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold 3 days (max 10).",
         result="Nasdaq Sharpe 1.31 / 1.26 / -0.04, about $1,615 a year on 1 MNQ.",
         failed="Lost money in 2024-25, and the guard did NOT fix the big losses (same worst trade as #13).",
         settings="Your QQQ MFI (#13) skipping days below the 200-day average with very high volatility."),
    dict(id="r6vold", name="Volume-confirmed dip", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t1b/vol_dip/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold 3 days (max 10).",
         result="Nasdaq Sharpe 1.18 / 0.00 / 0.84, about $1,054 a year on 1 MNQ.",
         failed="Flat 2021-24 - after 2021 the volume filter removed the winning dips.",
         settings="Down close with IBS < 0.2 on QQQ/SPY volume >= 1.2 x its 20-day average."),
    dict(id="r6crabel", name="Crabel stretch breakout after narrow days", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i18_orb15_crabel/candidate_crabel.pine",
         chart="1-30 minute MNQ1! chart. Orders 09:31-15:30 New York - needs automation (or brackets at the open). Hours to one night.",
         result="Sharpe 0.59 / 0.80 / -0.24, about $860 a year on 1 MNQ, but worst drop $5,653.",
         failed="Lost in 2024-25; the NR4 filter was no better than random.",
         settings="After an NR4 day, buy/sell stops at the open +/- the 10-day stretch; out at the next 09:30 open."),
    dict(id="r6stnoise", name="Noise area on narrow / low-RSI days", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i13_stretched_noise/candidate.pine",
         chart="1-30 minute MNQ1! chart. Trades 10:00-16:00 New York - needs automation. About 2 hours.",
         result="Sharpe 0.45 / 0.88 / 0.19, about $255 a year on 1 MNQ (few days qualify).",
         failed="The day filter made it WORSE - plain noise area (#7) on all days made about 4x more.",
         settings="Your noise area (#7), only after a compression day with daily RSI(5) < 50; first entry of the day only."),
    dict(id="r6pinball", name="Momentum Pinball", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i17_pinball/candidate.pine",
         chart="1-30 minute MNQ1! chart. Orders 10:30-15:30 New York - needs automation. Same day or one night.",
         result="Sharpe 0.81 / 0.10 / -0.91, about $321 a year on 1 MNQ. Good until 2021, then broke down.",
         failed="Weak 2021-24, lost 2024-25, S&P and the luck tests.",
         settings="Raschke LBR/RSI buy/sell day + first-hour range breakout; winners held one night."),
    dict(id="r6ribbon", name="EMA 34/55/200 ribbon pullback (1-hour)", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t3/ribbon_3455/candidate.pine",
         chart="1-hour MNQ1! chart. Trades New York hours - needs automation. Hold median 21 hours (max 4 days).",
         result="Sharpe 0.36 / 0.40 / 0.30, about $450 a year on 1 MNQ; lost on MES.",
         failed="Weak in every period; random entries in the same uptrend did about as well.",
         settings="Stacked EMA 34 > 55 > 200 uptrend, pullback to the 34 EMA closing in the top 40% of the bar; stop below EMA55 - 1 ATR, target 2R."),
    dict(id="r6gapgo", name="Gap-and-go on calm trend days", status="near", added="21 Dec 2026", round="Round 6", section="Round 6 - new, ranked best to worst",
         file=RB / "round6/t2/i16_gap_vxn/candidate_go.pine",
         chart="1, 3, 5 or 15-minute MNQ1! chart. Entry at 09:45 New York - needs automation. About 3 hours.",
         result="Sharpe 0.42 / 1.10 / -0.78, about $206 a year on 1 MNQ.",
         failed="Lost 2024-25, lost on MES, and the calm filter was no better than random.",
         settings="Gap of 0.25 ATR+ in the 50-day trend's direction on calm days; enter at 09:45 if still going; stop the 09:30-09:45 range, target 3R."),
    dict(id="r7ibsflow", name="IBS dip + pension-flow 2nd contract", status="keep", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         info="Same per contract as plain IBS (#1) - it just trades 2 contracts on pension-flow buy days. On NNQ (only trades since Aug 2026) the 2-contract days need a few months to settle - test it on MNQ1!.",
         file=RB / "round7/t4/ibs_pension/candidate.pine",
         chart="MNQ1!, MES1!, QQQ or SPY (NNQ1!/NES1! too) on any intraday chart (1-30 min best) or daily. Builds the 09:30-16:00 day and trades at the 16:00 close (about 8 am Sydney). Hold about 2-3 days (max 12).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 1.69 / 1.11 / 1.26 (Nasdaq + S&P pooled 1.42 / 1.18 / 1.98). About $4,973 a year on MNQ (1 or 2 contracts), $168 a position = $127 a contract; S&P about $1,933 a year (1-2 MES). About 30 trades a year, all buys. Worst drop $7,103.",
         failed="Only the luck tests: day-shift placebo (family-wise p 0.12) and deflated Sharpe. The t-test passed (p 0.002). Plain IBS (#1) is still the better rule on quality (pooled 1.59 / 1.11 / 2.62).",
         settings="Your IBS dip (#1): buy at the close when IBS < 0.20, sell above the 5-day average or after 15 days, 6 ATR stop - but buy 2 contracts when the 60/40 pension-flow signal (SPY/IEF) is at or below 0."),
    dict(id="r7diplimit", name="Dip-day limit day trade", status="near", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         good="A real day trade (about 2 hours); buy limit can be set before bed.",
         file=RB / "round7/t1/dip_limit_day/candidate.pine",
         chart="1-15 minute MNQ1! chart with extended hours ON (on regular hours it makes no trades on futures) (MES1!, NNQ1! work too). Signal at the 16:00 close; the buy limit and target rest for the next New York session; flat by 16:00 (needs a timed close or alert Apr-Sep). Hold about 2 hours (median 48 minutes).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 1.22 / 1.25 / 1.24. About $612 a year on 1 MNQ, $79 a trade, 82% winners, worst drop $1,292; S&P about $181 a year on 1 MES. About 8 trades a year. Passed the day-shift luck test (family-wise p 0.011).",
         failed="Too few trades (29 in 2021-24, 8 in 2024-25; 30 needed), S&P lost in 2013-21 (-0.03), deflated Sharpe. The limit misses the best bounces (unfilled signal days rose +1.6%).",
         settings="Day closes with IBS < 0.25 and yesterday's VXN/VIX 5%+ above its 10-day average: buy limit at the close - 0.25 x ATR(14) for the next session; target = the signal day's close; else out at 16:00. No stop."),
    dict(id="r7wflush", name="Weekly Flush (weekly IBS dip)", status="near", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         info="Trades only at Friday's close (Saturday morning in Sydney); 73% of its trades are on days IBS does not trade.",
         file=RB / "round7/t4/weekly_flush/candidate.pine",
         chart="MNQ1! or MES1! on any intraday chart (1-30 min best) or daily. Buys at Friday's 16:00 close (Saturday about 8 am Sydney). Hold about 3 days (max 10).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 0.96 / 0.97 / 1.65. About $1,711 a year on 1 MNQ, $162 a trade, worst drop $2,542; S&P about $1,035 a year on 1 MES. About 10 trades a year, all buys. Lost only in 2018.",
         failed="The luck tests (day-shift family-wise p 0.41, deflated Sharpe, t-test after allowance p 0.24) and 29 trades in 2024-25 (30 needed).",
         settings="At the week's last close, buy when the week's IBS (where it closed in its 09:30-16:00 high-low range) is below 0.25; sell at the first close above the 5-day average or after 10 days; no stop."),
    dict(id="r7opendrive", name="Opening drive after a big first 5 minutes", status="keep", label="Passed the lab tests (fragile)", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         note="Fragile: needs an automatic entry at exactly 09:35 New York - one minute late and it stops working. Check the fill against the 09:35 open.",
         info="An independent re-check found no backtest error.",
         file=RB / "round7/t2/i11_open_drive/candidate.pine",
         chart="1-minute MNQ1! chart (5-minute works). Entry at 09:35 New York (01:35 Sydney Nov-Mar) - must be automated (alert to a broker bridge). About 23 minutes (median 10), flat by 16:00.",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 0.68 / 0.70 / 2.10. About $495 a year on 1 MNQ, $8.59 a trade (only $3.57 in 2013-21), worst drop $979; about 58 trades a year, buys and shorts both made money. Does NOT work on the S&P (about -$12 a year on 1 MES). NNQ about $0.6 a trade.",
         failed="Passed the lab bar including the shuffled-market luck test (family-wise p 0.018). But: fails on the S&P, the t-test over all 245 versions (p 0.12) and deflated Sharpe; at 2x costs 2013-21 is near zero (0.13); entering at 09:36 removes the 2013-21 edge.",
         settings="If the 09:30-09:35 move is at least 1.5 x its 20-day average, at 09:35 go with it (buy or short); stop 0.10 x ATR(14), target 3 x the stop, else out at 16:00. One trade a day."),
    dict(id="r7lasthour", name="Last-hour fade (buy a weak last hour)", status="near", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         file=RB / "round7/t1/last_hour_fade/candidate.pine",
         chart="1-15 minute MNQ1! chart (MES1!, NNQ1! work too). Buy at the 16:00 close (8 am Sydney Nov-Mar), sell at the next 16:00 close; stop rests. Hold 1 night (about 24 hours).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 0.53 / 0.62 / 0.85. About $709 a year on 1 MNQ, $80 a trade, worst drop $1,875; S&P about $331 a year on 1 MES. About 9 trades a year, all buys. 74% of trades are also IBS < 0.2 days.",
         failed="Too few trades (25 in 2021-24, 11 in 2024-25), below simply holding the index, and the luck tests (family-wise p 0.92).",
         settings="If the last hour (15:00-16:00) fell by 1.5+ x its 60-day standard deviation, buy the close; sell at the next 16:00 close; stop 1 x ATR(14). Buys only."),
    dict(id="r7dash", name="Dash-for-cash month-end dip buy", status="near", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         file=RB / "round7/t3/i16_dash_for_cash/candidate.pine",
         chart="MES1! or MNQ1! (NNQ1!/NES1!, SPY, QQQ too) on any intraday chart (1-30 min best) or daily. Trades at the 16:00 close (about 8 am Sydney), 2 orders a month at most. Hold about 8 calendar days (max 12).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 0.70 / 1.35 / -1.15. About $791 a year on 1 MNQ, $188 a trade, worst drop $4,362; S&P about $690 a year on 1 MES ($146 a trade). About 4-5 trades a year, all buys. Lost in 2024 and 2025.",
         failed="Lost money Aug 2024 - Dec 2025 (only 11 trades) and the luck test (moving the calendar 20-60 days did about as well, p 0.17). No better than holding the index.",
         settings="If the market fell over the 5 days before the month-end 'dash day' (1 trading day before month-end since May 2024), buy the close the day before it; sell at the close of the 3rd trading day of the new month; 3 ATR emergency stop."),
    dict(id="r7fomc", name="FOMC press-conference reversal, 1 night", status="near", added="22 Dec 2026", round="Round 7", section="Round 7 - new, ranked best to worst",
         file=RB / "round7/t3/i17_fomc_afternoon/candidate.pine",
         chart="1, 2, 5 or 10-minute MNQ1! or MES1! chart. Fed press-conference days only (about 8 a year). Entry 14:30 New York (06:30 Sydney Nov-Mar), out at 10:00 next day - needs an alarm or automation. Hold one night (about 19.5 hours).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 0.57 / 1.19 / -0.51. About $365 a year on 1 MNQ, $88 a trade, worst drop $1,429; S&P about $246 a year on 1 MES. About 4 trades a year; buys and shorts both made money.",
         failed="Lost money Aug 2024 - Dec 2025 (9 trades) and the declared luck test (random days p 0.32 on 2021-25; 0.015 over 2013-25).",
         settings="On Fed press-conference days, if the 14:10-14:30 move is 0.10% or more, trade against it at 14:30; stop beyond the 14:00-14:30 extreme plus half that range; out at 10:00 the next day. No target."),
    dict(id="r8goldlondon", name="Gold Asian-range London breakout (day trade)", status="keep", label="Passed the lab tests (fragile)", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         note="Fragile: it makes only about $8 a trade on 1 MGC, so bad fills hurt it (1 extra tick of slippage a side and 2021-24 falls under the bar). A few big trend days make most of the profit.",
         info="An independent re-check rebuilt it from the rules and got exactly the same trades - no backtest error found. The verifier also tried 25 nearby range windows and exit times: all made money in every period.",
         file=RB / "round8/t2/i08_london_breakout/candidate.pine",
         chart="1 or 5-minute COMEX:MGC1! (GC1!, 1OZ1!, OANDA:XAUUSD) chart with extended hours ON. Set the two stop orders at 04:05 London = 15:05 Sydney (Nov-Mar) / 13:05 (Jun-Aug); out at 19:00 London = 06:00 / 04:00 Sydney (needs a broker time exit or alert). Hold about 13 hours (median).",
         result="Real MGC cost, data to 31 Dec 2025 (2026 unseen): Sharpe 1.20 / 0.68 / 0.91 (TradingView-way fills the same). About $2,240 a year on 1 MGC (GC about $22,000), $8 a trade, about 280 trades a year, 50% winners. Worst month -$1,272, worst drop -$4,592. Buys and sells both made money. Lost in 2019 and 2023.",
         failed="Passed the lab bar, the t-test (p 0.005) and the shuffled-market luck test - but only just (p 0.050, the limit is 0.05). Deflated Sharpe fails (as for every lab strategy). Without the best 1% of trades it made only $6,213 in 13 years; with +2 ticks a side slippage $1,117 a year.",
         settings="Range = high and low of 01:05-04:05 London; skip if wider than 1% of price. Buy stop at the range high and sell stop at the low (one cancels the other; the other side comes back after a stop-out); 1% protective stop; no target; everything out at 19:00 London."),
    dict(id="r8wflush4", name="Weekly Flush book: Nasdaq + S&P + ASX, with a Monday ASX buy", status="keep", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         info="An independent re-check rebuilt it and got the same result (book Sharpe 1.09 / 0.78 / 1.95) with no timing error. The Monday ASX buy is not a few lucky trades: 77% winners, 11 of 13 years up. It builds on round 7's Weekly Flush (#42): same rule, now on 3 markets with 2 contracts when 2+ markets flushed.",
         file=RB / "round8/t1/weekly_flush4/candidate.pine",
         chart="Intraday chart, 1-30 minutes: MNQ1!/MES1! for the US legs (buy at the Friday 16:00 New York close = Saturday 8 am Sydney Nov-Mar), ASX24:AP1! or AM1! for the ASX legs (Friday 16:25 Sydney, and the Monday buy at 10:10 Sydney - both by hand). Hold about 3 days (max 10).",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): book Sharpe 1.07 / 0.78 / 1.95 (holding the same 3 markets 1.00 / 0.61 / 1.05). About $3,311 a year on MNQ ($309 a trade), $1,898 on MES; the Monday ASX buy about A$7,500 a year on 1 SPI (A$1,460 on the mini), A$862 a trade. All 12 versions made money in every period. All buys.",
         failed="Only the luck tests: day-shift family-wise p 0.18, Bonferroni and deflated Sharpe. Buying random weeks in rising markets also does well. The ASX's own Friday leg is weak (Sharpe 0.23).",
         settings="At each market's last close of the week, buy when the week's IBS (where it closed in its high-low range) is below 0.25; 2 contracts when 2+ markets flushed and had already closed; sell at the first close above the 5-day average or the 10th close; no stop. Monday ASX buy: after a S&P flush week, buy SPI at 10:10 Sydney, same exit. Gold is left out."),
    dict(id="r8dipoco", name="Dip-day OCO long (limit below + stop above)", status="near", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         good="A real day trade (about 5 hours); both orders can be set before bed.",
         file=RB / "round8/t1/dip_oco/candidate.pine",
         chart="1-15 minute MNQ1! chart with extended hours ON (on regular hours it makes no trades on futures) (MES1!, NNQ1! work too). Signal at the 16:00 close (8 am Sydney Nov-Mar); the two orders rest for the next New York session; out at 16:00. Hold about 5 hours.",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): Nasdaq Sharpe 1.12 / 0.67 / 1.18 (Nasdaq + S&P pooled 0.73 / 0.58 / 1.19; TradingView-way Nasdaq 1.14 / 0.67 / 1.18). About $1,505 a year on 1 MNQ, $30 a trade, about 51 trades a year, worst drop $3,895; S&P about $434 a year on 1 MES. All 48 versions made money.",
         failed="Not better than holding the index (pooled 0.75 vs 0.91-0.95), and the Bonferroni / deflated-Sharpe luck tests (it passed the day-shift test, p 0.018). Buying the next open after the same weak close did about as well. Lost on gold and the ASX.",
         settings="If the day closed in the bottom 25% of its range (IBS < 0.25), for the next session place a buy limit at the close - 0.5 x ATR(14) and a buy stop at the close + 0.25 x ATR(14), one cancels the other. Limit leg: target the signal day's close; else out at 16:00."),
    dict(id="r8goldnight", name="Gold Asian relay: buy limit after a weak COMEX day", status="near", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         good="Fits Sydney hours: set it at the 10 am Sydney reopen (summer), out by 7 pm Sydney.",
         file=RB / "round8/t2/i06_night_hold/candidate.pine",
         chart="1 to 5-minute COMEX:MGC1! (GC1!, OANDA:XAUUSD) chart, extended hours ON. Buy limit from the 18:00 New York reopen (10:00 Sydney summer / 08:00 winter) to 02:55; out at 03:00 New York (19:00 / 17:00 Sydney). Hold about 6.5 hours.",
         result="Real MGC cost, data to 31 Dec 2025 (2026 unseen): Sharpe 0.64 / 0.48 / 1.66 (TradingView-way 0.68 / 0.48 / 1.66). About $284 a year on 1 MGC (GC about $2,900), $29 a trade, about 10 trades a year, 63% winners, worst drop $285. Still positive at 2x cost and bad fills.",
         failed="2021-24 Sharpe 0.48 (needs 0.5), too few trades (28 in 2021-24, 12 in 2024-25) and the luck test (placebo p 0.15). The weak-COMEX-day filter does the work: the same order on other nights made about $2.70 a trade.",
         settings="If the COMEX 08:20-13:30 session fell 1+ standard deviation and settled in its bottom quarter, that evening place a buy limit at the settle - 0.25 x ATR(14); target the COMEX session midpoint, else sell at 03:00 New York. No stop."),
    dict(id="r8golddip", name="Gold dip book (uptrend IBS dip, 2 on US sell-off days)", status="near", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         file=RB / "round8/t1/gold_dip/candidate.pine",
         chart="Intraday chart, 1-30 minutes: COMEX:MGC1! (GC1!, OANDA:XAUUSD). Trades at the 17:00 New York close = 09:00 Sydney (Nov-Mar) / 07:00 (Apr-Oct), by hand. Hold about 3 days (max 10).",
         result="Real MGC cost, data to 31 Dec 2025 (2026 unseen): Sharpe 0.56 / 1.08 / -0.32. About $559 a year on 1 MGC, $32 a trade, about 18 trades a year, all buys, worst drop $4,182.",
         failed="Lost Aug 2024 - Dec 2025 (27 trades), the luck tests (family-wise p 0.97), and no better than holding gold. The plain gold IBS dip is about zero.",
         settings="At the 17:00 New York close, if gold is above its 100-day average and closed in the bottom 20% of its day (IBS < 0.2), buy (2 contracts if the S&P fell hard that day); 2.5 x ATR(14) stop; sell above the 5-day average or after 10 days."),
    dict(id="r8quad", name="Quad-witching open fade (4 days a year)", status="near", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         file=RB / "round8/t4/i18_quad_witching/candidate.pine",
         chart="1 or 5-minute MNQ1! or MES1! chart (other sizes have no candle ending 15:55, so it leaves at 16:00). 3rd Friday of Mar/Jun/Sep/Dec only: entry 10:00 New York (02:00 Sydney Nov-Mar - automation; midnight Apr-Sep by hand), out 15:55. Hold about 6 hours.",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): MNQ Sharpe 0.53 / 0.20 / 1.32, about $241 a year on 1 MNQ, $62 a trade, worst drop $644; MES about $129 a year. 4 trades a year. (No targets or limits, so TradingView-way fills are the same.)",
         failed="The declared luck test (2021-25 placebo p 0.40) and too few trades. The same rule on ordinary Fridays loses, so the effect belongs to expiry days - there are just very few of them.",
         settings="On quad-witching days, at the 10:00 New York candle close trade against the overnight move (gap up -> short, gap down -> buy); stop 1 x ATR(14); out at 15:55."),
    dict(id="r8fed2y", name="Fed day 2-year yield drift (3-week hold)", status="near", added="24 Dec 2026", round="Round 8", section="Round 8 - new, ranked best to worst",
         file=RB / "round8/t4/i16_fomc_2y_drift/candidate.pine",
         chart="MNQ1! or MES1! on any intraday chart or daily. Fed days only (Wednesdays): buy at the 16:00 New York close (Thursday 8 am Sydney Nov-Mar) if the 2-year yield fell that day, sell 15 trading days later. By hand. Hold about 3 weeks.",
         result="Real costs, data to 31 Dec 2025 (2026 unseen): MNQ Sharpe 0.81 / 0.89 / -0.01, about $1,285 a year on 1 MNQ, $343 a trade; MES about $732 a year. About 4 trades a year, 67% winners. On gold and the ASX (report only): gold about $130 a year, SPI about A$3,578 a year but lost A$12,632 in 2025.",
         failed="Only 2 trades Aug 2024 - Dec 2025 (Sharpe -0.03) and the luck test: random non-Fed days did about as well (it is mostly 'long the index for 3 weeks').",
         settings="On each scheduled Fed statement day, if the US 2-year yield (TVC:US02Y) fell that day, buy at the 16:00 close and sell at the close 15 trading days later. No stop."),
    dict(id="momxcross", name="Momentum threshold cross (EA ForexLab reel) - 4h MNQ, buys only", status="keep", added="26 Dec 2026", round="Momentum reel", section="From your momentum reel (26 Dec 2026)",
         note="Not better than simply holding MNQ: about $2,400 a year vs $3,400 for holding. Its one real plus is about half the worst drop ($5,950 vs $11,770). Most of the profit is from about 10 big rebound trades.",
         info="An independent re-check rebuilt it and got exactly the same 135 trades. Holds days to weeks (median 17 days, longest 79) - longer than your usual 2 weeks. The reel's buy-AND-sell version lost on the sells ($13,000). On QQQ/stocks use the header note: 4h candles there are a different look-back.",
         file=RB / "momentum_cross/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 4-hour chart, extended hours on. Orders at 4-hour candle closes - about half fall 00:00-07:00 Sydney, so use a TradingView alert to a broker. About 10 trades a year, in a trade ~63% of the time.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.86 / 0.74 / 1.00 (holding MNQ 1.03 / 0.52 / 0.95). About $2,400 a year on 1 MNQ, $233 a trade, worst month -$1,890, worst drop $5,950, 6 losses in a row at most. Losing years 2015, 2016, 2018, 2022. 2020 crash -$600 (holding -$5,400). 68 of 144 versions made money in every period; 57 of the 72 buys-only versions did. Costs barely matter (2x cost: 0.83).",
         failed="The luck tests (shuffle p 0.87; random buys with the same hold lengths did as well 22-47% of the time) and 'beats holding the index'. The edge is mostly being long a rising Nasdaq, with smaller drops.",
         settings="Momentum M = close / close 50 bars ago - 1. Lines = 0.5 x the spread (standard deviation) of M over the last 200 completed bars. Buy at the close when M crosses above the top line; sell to flat when it crosses below the bottom line. No stop, no target."),
    dict(id="momxshort", name="Momentum cross for short charts (15m and 5m MNQ, buys only)", status="near", added="26 Dec 2026", round="Momentum reel", section="From your momentum reel (26 Dec 2026)",
         note="Not a day trade: it holds about 2 days. Being flat by the New York close made it worse. The 5-minute result was only noticed by looking at the later years, so it could be luck.",
         info="An independent re-check matched all 162 versions and every trade of the 15-minute pick. It survives 2 extra ticks of slippage a side and entering one candle late.",
         file=RB / "momentum_intraday/candidate_intraday.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 15-minute chart, extended hours on; the same settings also ran on 5 minutes. Not for 1 minute: costs (1.12 points) are bigger than a typical trade. About half the orders fall 00:00-07:00 Sydney, so use a TradingView alert to a broker.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). 15-minute (the lab's pick): Sharpe 0.95 / 0.94 / 0.43, about $1,760 a year on 1 MNQ, $42 a trade, 42 trades a year, worst drop $4,750, held about 2 days. Made about $900 in 2022 when holding lost $10,800. 5-minute, same settings: 0.87 / 0.61 / 1.31, about $1,860 a year, 120 trades a year. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 was too weak on 15 minutes (0.43, needs 0.50), and the luck test (shuffle p 0.35 over 162 versions). Since Aug 2024 about 65% of random entries did as well.",
         settings="Momentum M = close / close 50 bars ago - 1. Lines = 1.5 x the spread of M over the last 200 completed bars. Buy at the close when M crosses above the top line, only if yesterday's daily close is above the close 20 days before; sell to flat when M crosses below the bottom line. Holds overnight. No stop, no target."),
    dict(id="momm07", name="AHL sigmoid (M07)", status="keep", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="The best of the 15, but think of it as a way to own the Nasdaq that stepped back in 2022, not a proven edge.",
         info="An independent rebuild matched the numbers. Every reasonable change tested still made money (Sharpe 0.92-1.17).",
         file=RB / "momentum4/M07/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 1.01 / 0.89 / 1.06. About $3,750 a year, worst drop $8,700. In the market 61% of days, contracts change about 9 times a year. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The luck tests (shuffle p 0.79 over the versions tried). Its lead over holding is NOT proven: it is within what luck produces and comes mostly from 2022.",
         settings="Three pairs of moving averages (16/48, 32/96, 64/192 days); each gap is scaled, and very stretched trends get less size. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm06", name="Cubic trend (M06)", status="keep", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Needs a very long price history: on TradingView leave History symbol on Auto (it reads NQ1!). With less history the results were weaker.",
         info="An independent rebuild matched the numbers.",
         file=RB / "momentum4/M06/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.91 / 1.09 / 0.92. About $4,470 a year, worst drop $8,700. Holds 1.25 MNQ on average, so its dollars are not a straight comparison with holding 1. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The luck tests (shuffle p 0.91 over the versions tried). Its lead over holding is NOT proven and comes mostly from 2022.",
         settings="Five trend filters (32 to 512 days). More trend = bigger position up to a point, then smaller, and none once a trend is extreme. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm03", name="t-stat trend (M03)", status="keep", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Only 18 trades in 13 years, each usually held about 5 months. Too few to prove much, and far longer than your usual holds.",
         file=RB / "momentum4/M03/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.75 / 1.04 / 0.59. About $2,450 a year, worst drop $5,500. Flat for almost all of 2022. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The luck tests (shuffle p 0.99 over the versions tried), and it does not beat holding.",
         settings="Fits a straight line through the last 63 and 126 days; each votes buy when the slope is clearly up (t above 2). Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm02", name="Breakout (M02)", status="keep", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Only just passes: 2024-25 is 0.505 against the 0.50 needed, and with a shorter starting history it would miss.",
         file=RB / "momentum4/M02/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.74 / 0.69 / 0.505. About $3,100 a year, worst drop $10,200. Contracts change about 7 times a year. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The luck tests (shuffle p 1.00 over the versions tried), and it does not beat holding.",
         settings="Where the close sits inside its 80, 160 and 320-day range; near the top = buy. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm11", name="KAMA system (M11)", status="keep", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Only just passes (0.52 in 2024-25), and earns well under holding.",
         file=RB / "momentum4/M11/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 4-hour chart, extended hours on. About half the orders fall 00:00-07:00 Sydney, so use a TradingView alert to a broker.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.74 / 0.60 / 0.52. About $1,970 a year, worst drop $8,600. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The luck tests (shuffle p 0.99 over the versions tried). Worse than holding and worse than #54.",
         settings="KAMA (20, 4, 60): an average that moves fast in clean trends and nearly stops in chop. Buy when it turns up by more than its usual wobble, out when it turns down. A 6 x ATR(40) stop checked on closes never triggered. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm12", name="52-week-high anchor (M12)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         info="Worth trying on the DAILY chart with scale 1 too (the rule as sent): 0.76 / 0.88 / 1.02, about $3,000 a year, worst drop $7,500, one look a day. That is hindsight from the later years, so test it on 2026.",
         file=RB / "momentum4/M12/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 4-hour chart, extended hours on. About half the orders fall 00:00-07:00 Sydney, so use a TradingView alert to a broker.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.84 / 1.19 / 0.20. About $2,200 a year, worst drop $7,100. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 (0.20, needs 0.50) and the luck tests (shuffle p 0.85).",
         settings="Lab pick is scale 0.5: buy when the 4-hour close is above its close 126 bars ago and above its 100-bar average. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm08", name="New high + wide trail (M08)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Nearly the same as buying and holding, with less money.",
         file=RB / "momentum4/M08/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.90 / 0.25 / 0.86. About $2,900 a year, worst drop $11,100. Only 6 trades in 13 years; in the market 90% of days. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Oct 2021 - Jul 2024 (0.25, needs 0.50) and the luck tests (shuffle p 0.99).",
         settings="Buy when the close is the highest close of the last 252 days; out when a close is more than 10 x ATR(10) below the best close since the buy. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm01", name="EWMAC (M01)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Its worst drop was bigger than just holding 1 MNQ.",
         file=RB / "momentum4/M01/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.85 / 0.78 / 0.09. About $2,930 a year, worst drop $13,300. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 (0.09, needs 0.50) and the luck tests (shuffle p 0.74).",
         settings="Four pairs of moving averages (16/64 up to 128/512 days), each gap scaled by how jumpy the market is, then averaged. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm04", name="Dynamic speed (M04)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="The research chat's favourite, but it did not hold up on MNQ.",
         file=RB / "momentum4/M04/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.87 / 0.34 / 0.43. About $2,490 a year, worst drop $11,200. In the market 87% of days. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Both later periods (0.34 and 0.43, needs 0.50 in each) and the luck tests (shuffle p 1.00).",
         settings="Compares the close with 315 and 21 days ago. Both up = full size, dip in an uptrend = 0.8, bounce in a downtrend = 0.2, both down = out. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm14", name="Trend Core (M14)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="The blend did no better than its simpler parts, and its worst drop was bigger than holding.",
         file=RB / "momentum4/M14/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.76 / 0.82 / 0.23. About $2,860 a year, worst drop $12,200. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 (0.23, needs 0.50) and the luck tests (shuffle p 0.92).",
         settings="A blend of EWMAC (M01), Breakout (M02) and Straddle score (M05), leaning on the slow signals in a pull-back and the fast ones in a bounce. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm10", name="Trend Intensity (M10)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="It missed the 2025 recovery (-$1,300 that year; holding made $8,400).",
         file=RB / "momentum4/M10/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.72 / 0.84 / 0.15. About $2,300 a year, worst drop $10,400. Only 8 trades in 13 years. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 (0.15, needs 0.50) and the luck tests (shuffle p 1.00).",
         settings="How much price stayed above its 120-day average over the last 60 days (0-100). Buy above 80, out below 50. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm05", name="Straddle score (M05)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         file=RB / "momentum4/M05/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 4-hour chart, extended hours on. About half the orders fall 00:00-07:00 Sydney, so use a TradingView alert to a broker.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.74 / 1.00 / -0.48. About $1,200 a year, worst drop $7,000. About 22 trades a year, 30% winners. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Lost money Aug 2024 - 2025 (-0.48; 2025 lost $4,300) and the luck tests (shuffle p 0.93).",
         settings="How far the close is above the lowest and below the highest close of several look-backs (20-120 and 500-1,000 bars), measured in normal moves. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm13", name="Quality momentum (M13)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Same drops as holding for less money; it lost $4,700 in 2023 when holding made $11,700.",
         file=RB / "momentum4/M13/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) DAILY chart. The day closes 7-9 am Sydney and the order fills at the reopen an hour later, so you can place it by hand.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.73 / 0.17 / 0.40. About $2,250 a year, worst drop $11,300. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Both later periods (0.17 and 0.40, needs 0.50 in each) and the luck tests (shuffle p 0.99).",
         settings="Trend votes over 126 and 504 days, bigger when the rise was smooth and speeding up, halved when it bends up too fast. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm09", name="Clenow momentum (M09)", status="near", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Weaker than #54 on money and Sharpe, with the same worst drop.",
         file=RB / "momentum4/M09/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 4-hour chart, extended hours on. About half the orders fall 00:00-07:00 Sydney, so use a TradingView alert to a broker.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.52 / 0.63 / 0.49. About $1,390 a year, worst drop $5,900. In the market 41% of days, 33% winners. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="Aug 2024 - 2025 by a hair (0.49, needs 0.50) and the luck tests (shuffle p 1.00).",
         settings="Fits a line to the last 180 bars; buy when it slopes up, price is above its 200-bar average and there was no huge candle. Smaller size when the fit is loose. Holds 0, 1 or 2 MNQ: the signal x (20% / how jumpy the market is), rounded. Decided at the candle's close, filled at the next open. Buys only (shorts are an option; they lost in the lab). No stop, no target."),
    dict(id="momm15", name="Close momentum, last 30 minutes (M15)", status="fail", added="26 Dec 2026", round="Momentum 15", section="15 momentum rules from your research chat (26 Dec 2026), ranked best to worst",
         note="Failed: here for a look only, not worth trading.",
         file=RB / "momentum4/M15/candidate.pine",
         chart="MNQ1! 5-minute chart. In at 15:30 New York, out at 16:00 (07:30-08:00 Sydney Nov-Mar, 05:30-06:00 Apr-Oct). About 147 trades a year.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen): Sharpe 0.01 / 0.33 / -1.93. Loses about $200 a year, $1.34 a trade, worst drop $7,600. 2025 alone lost $4,400. Holding 1 MNQ over the same years: 1.05 / 0.53 / 0.94, $3,400 a year, worst drop $11,800. On a back-adjusted futures chart expect somewhat less from long holds, this rule and holding alike: the lab's prices leave out the cost of carrying futures (not measured).",
         failed="The first screen, and it lost money over 2013-2025. The third last-hour idea to fail in the lab.",
         settings="At 15:30, trade in the direction of the move since yesterday's 16:00 close, only when the market has been jumpier than usual (volatility rank above 1/3); out at 16:00. Buys and sells."),
    dict(id="i11i24", name="Early trend + efficiency ratio (day trade)", status="keep", label="Passed the lab tests (needs 2026 proof)", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="Not proven: it leans on 2021, 2022 and 2024, without its best 5% of trades it loses, and an efficiency ratio of 0.6 instead of 0.5 made 2024-25 about zero.",
         info="An independent re-check rebuilt it and could not break it: no peeking ahead, still fine one candle late or with 2 extra ticks a side. It is a close cousin of your noise area (#7): 69% of trades are the same day and side, but it usually gets in first.",
         file=RB / "intraday11/I24/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Entry 09:45-10:00 New York = 01:45 Sydney (Nov-Mar) / 23:45 (Apr-Sep), so it mostly needs automation. Held about 3 hours, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.84 / 1.49 / 1.02. About $1,100 a year on 1 MNQ, $22 a trade, 50 trades a year, worst drop $1,150. Buys and sells both made money. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.35 (about $120 a year) - too small to tell from luck, though all 9 settings made money there. With your noise area (#7), 1 contract each: Sharpe 0.99, $2,390 a year, worst drop $2,230. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="Nothing on the lab's list, including the luck test (p 0.006-0.008 counting all 82 versions of these 11 rules). Not passed: the extra-strict deflated Sharpe over every trial the lab ever ran.",
         settings="On 5-minute candles closing 09:45-10:00: buy when the 16-bar average is rising, the close is above the last 8 highs, the move is clean (efficiency ratio above 0.5) and price is further from the open than usual for that time. Mirror for sells. Stop 2 x ATR, then a 5 x ATR trailing stop; out at 16:00."),
    dict(id="i11i17", name="5-minute opening range + 09:25 check (day trade)", status="keep", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="Fragile: only 24% of trades win, the best 1% make 84% of the profit, and starting the first candle 2-4 minutes later loses most of the edge.",
         file=RB / "intraday11/I17/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Extended hours must be ON (it needs prices before 09:30). Entry 09:35 New York = 01:35 Sydney (Nov-Mar) / 23:35 (Apr-Sep), so it needs automation. Held about 28 minutes, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.49 / 0.76 / 1.35. About $1,280 a year on 1 MNQ, $11 a trade, 118 trades a year, worst drop $2,500, up to 24 losses in a row. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.02 - about nothing. The lab's version without the 200-day average: 0.30. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The luck test over all 82 versions of these rules (p 0.09), and the t-test.",
         settings="If the 09:25-09:30 candle and the 09:30-09:35 candle go the same way, trade that way at 09:35. Stop just beyond the first candle, target 10 x the risk, else out at 16:00. The research chat's 200-day average filter is an option; it made results worse."),
    dict(id="i11i09", name="Abnormal-day momentum (day trade)", status="near", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         info="A rebuild matched its numbers. Mostly the same bet as your noise area (#7), entered later. In summer 07:00 Sydney is a time you could trade by hand.",
         file=RB / "intraday11/I09/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Entry 15:00 New York = 07:00 Sydney (Nov-Mar) / 05:00 (Apr-Sep), held 1 hour, flat by 16:00. Needs about 120 days of history: set History symbol to NASDAQ:QQQ if the chart is too short.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.78 / 0.67 / 1.16. About $430 a year on 1 MNQ, $41 a trade, 10 trades a year, worst drop $700. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.57 ($240 a year), the best of the 11. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="Too few trades to judge (27 in 2021-24, 18 in 2024-25; 30 needed) and the t-test. It passed the shuffled-market luck test.",
         settings="At 15:00, if the day's move since the open is more than 2 standard deviations from its usual open-to-close move, trade in that direction to the close. Stop half a daily ATR. As sent: 14:00 and 1.5."),
    dict(id="i11i21", name="Open + ATR extension (day trade)", status="near", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         file=RB / "intraday11/I21/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Entry any time from 09:35 to 15:55 New York, so it needs automation. Held about 1 hour 45 minutes, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Lab pick: Sharpe 0.23 / 1.02 / -0.77, about $260 a year on 1 MNQ, $2.50 a trade, 104 trades a year, worst drop $3,200. As sent it did better: 0.42 / 1.47 / -0.23, $660 a year. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.24. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="Lost money Aug 2024 - 2025 either way. A trade makes only $2.50-$5.40, so 2 extra ticks wipe it out.",
         settings="When a 5-minute candle closes more than 8 small ATRs from the 09:30 open, go with it. Stop 3 small ATRs, target half a daily ATR, else out at 16:00. As sent: 6 up / 8.5 down, target 0.35."),
    dict(id="i11m01", name="Pre-open box breakout + 09:25 check (the research chat's #1)", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="Very good since mid-2021, nothing before. Either the market changed or it was picked for those years: only 2026 can tell. It also hangs on one candle: using 09:20 or 09:30 for the check loses most of it.",
         info="Failed the lab, but worth testing on 2026. A possible reason for the change: on 17 May 2021 Nasdaq began sending out its opening-auction data from 09:25 instead of 09:28 New York. Sharpe was about zero before that date and about 2 after. That was noticed after seeing the results, so it is a lead, not proof. An independent re-check matched the numbers and found no data fault.",
         file=RB / "intraday11/M01/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 15-minute chart for the lab pick, 5-minute as sent. Extended hours must be ON (it needs prices before 09:30). First break after 09:30 New York, so it needs automation. Held about 2.7 hours, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Lab pick: Sharpe 0.22 / 2.00 / 1.88, about $2,240 a year on 1 MNQ, $18 a trade, 127 trades a year, worst drop $3,800. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.06 - about nothing. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen: too weak in 2013-21. 94% of its money came in 2022-2025.",
         settings="Mark the 09:00-09:30 high and low. Trade the first candle that closes outside, only if the 09:25-09:30 candle went the same way. Stop at the other side of the box, target 5 x the risk (3 x as sent), else out at 16:00."),
    dict(id="i11i16", name="Pre-open box breakout, no check (day trade)", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="Same story as the version with the 09:25 check: all of the money came after 2022.",
         file=RB / "intraday11/I16/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Extended hours must be ON (it needs prices before 09:30). First break after 09:30 New York, so it needs automation. Held about 69 minutes, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.01 / 1.66 / 1.58. About $2,310 a year on 1 MNQ, $10 a trade, 237 trades a year, worst drop $4,300. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe -0.03; none of its 6 settings had a positive Sharpe there. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen (nothing in 2013-21) and the luck test.",
         settings="Mark the 09:00-09:30 high and low. Trade the first 5-minute candle that closes outside. Stop at the other side of the box, target 5 x the risk (3 x as sent), else out at 16:00."),
    dict(id="i11i18", name="Momentum Pinball, day trade version", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         info="A day-trade cousin of #37, which can hold one night.",
         file=RB / "intraday11/I18/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart (1-minute, or the bar magnifier, gives truer fills for its stop orders). Orders go in at 10:00 New York (10:30 as sent), so it needs automation. Held about 5 hours, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.34 / 0.13 / 1.58. About $510 a year on 1 MNQ, $15 a trade, 33 trades a year, worst drop $1,730. Over half the profit came from 47 trades since Aug 2024. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.25. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen, by a hair (0.2996, needs 0.30), 2021-24 (0.13) and the luck test.",
         settings="If yesterday's 3-day RSI of the daily change was below 30, buy a break of the first 30 minutes' high; if above 70, sell a break of the low. Stop at the other side, out at 16:00. As sent: first 60 minutes."),
    dict(id="i11i11", name="Turn of the month, day session only", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         file=RB / "intraday11/I11/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart. Buy at 09:31 New York, sell at 16:00: 01:31-08:00 Sydney (Nov-Mar), 23:31-06:00 (Apr-Sep). Needs automation.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Sharpe 0.06 / 0.58 / 0.96. About $600 a year on 1 MNQ, $13 a trade, 45 trades a year, worst drop $5,400. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: Sharpe 0.02 - about nothing. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen (nothing in 2013-21) and the luck test. The third turn-of-the-month idea to miss in the lab.",
         settings="On the last trading day and first 3 trading days of each month, buy at 09:31 and sell at 16:00. No stop. Buys only."),
    dict(id="i11i01", name="Friday opening-range breakout", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         info="Friday was the only weekday that made money on 2013 to early 2019 - a hint, not proof.",
         file=RB / "intraday11/I01/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart (1-minute, or the bar magnifier, gives truer fills for its stop orders). Fridays only. Orders go in at 10:30 New York (10:00 as sent), so it needs automation. Held about 5 hours, flat by 16:00.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Lab pick: Sharpe 0.21 / 0.91 / -0.37, about $280 a year on 1 MNQ, 46 trades a year, worst drop $3,600. As sent it was steadier: 0.09 / 1.14 / 1.07, $810 a year. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.23. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen, Aug 2024 - 2025 and the luck test.",
         settings="On Fridays, buy a break above or sell a break below the 09:30-10:30 range (09:30-10:00 as sent). Stop 1.5 x the range (1 x as sent), out at 16:00."),
    dict(id="i11i10", name="Fed day long, 13:55", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="It buys 5 minutes BEFORE the Fed statement, so it is a bet through the news. Real fills there can be much worse than any backtest shows.",
         file=RB / "intraday11/I10/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 5-minute chart, Fed days only (about 8 a year). Buy 13:55 New York = 05:55 Sydney (Nov-Mar) / 03:55 (Apr-Sep), out within the hour.",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Lab pick: Sharpe 0.51 / -0.31 / -0.67, about $0 a year. As sent (every Fed day, out 14:55): 0.32 / 0.69 / 0.03, about $190 a year, $25 a trade. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.26. Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The lab pick lost money after 2021. As sent it was near zero in 2024-25.",
         settings="Buy at 13:55 on Fed statement days, sell at 14:25 (14:55 as sent). Stop half a daily ATR."),
    dict(id="i11i22", name="08:00-open reversion (day trade)", status="fail", added="28 Dec 2026", round="Intraday 11", section="11 day trades from your intraday research chat (28 Dec 2026), ranked best to worst - all flat by 16:00 New York",
         note="TradingView loads too few 1-minute candles for this: a normal chart will show almost no trades.",
         file=RB / "intraday11/I22/candidate.pine",
         chart="MNQ1! (NQ1!, NNQ1!) 1-minute chart. Extended hours must be ON (it needs prices before 09:30). Entry 09:31 New York, so it needs automation. Held about 6 minutes, out by 11:00 (12:00 as sent).",
         result="Real MNQ costs, data to 31 Dec 2025 (2026 unseen). Lab pick: Sharpe 0.15 / 0.75 / -0.75, about $50 a year on 1 MNQ, 4 trades a year. As sent: about $90 a year. The research chat chose this on 2019-2025, so its fair test is Dec 2012 - Apr 2019: as sent, Sharpe 0.20 ($34 a year). Holding 1 MNQ over the same years: Sharpe 0.90, $3,400 a year, worst drop $11,800.",
         failed="The first screen, Aug 2024 - 2025, the luck test, and far too few trades. Only 2022 made real money.",
         settings="At 09:31, if price is 0.75 daily standard deviations from the 08:00 open (0.5 as sent), trade back toward it. Target the 08:00 open, stop at 1 standard deviation."),
    dict(id="gammareel", name="VWAP vs gamma flip (your Instagram reel), any timeframe", status="fail", added="2 Jan 2027", round="Gamma reel", section="From your gamma flip reel (2 Jan 2027)",
         note="Failed in the lab: here to look at and test, not to trade. Gamma here is a stand-in made from the VIX and the S&P, because TradingView has no gamma history. You can type in today's real flip price, but it only works on the current day.",
         info="UPDATED 2 Jan 2027: now runs on any chart from 1 minute up (the first version only traded on 5 minutes, so copy this code again). Your first TradingView test, 5 minutes, 29 Nov to 31 Dec 2026: +$758 in about 7 trades, too few to judge. One part is still open: 'absorption' needs real volume, which the lab does not have. TradingView does, so your test is the first fair look at it. To see more trades, set Settings to Custom and switch absorption off (the lab tested that: about break-even before costs, a loss after).",
         file=RB / "gamma_vwap/reel/candidate.pine",
         chart="5 minutes is the version the lab fully tested. Up to 30 minutes it is a day trade, flat by 16:00 New York (signals about 02:05-07:00 Sydney Nov-Mar / 00:05-05:00 Apr-Sep). Above 30 minutes it is a swing trade: held overnight, 24 candles at most. MNQ1!, MES1!, NNQ1!, QQQ, SPY, or stocks and coins with volume (stocks were not tested).",
         result="Real costs, data to 31 Dec 2025 (2026 on is unseen), with the stand-in the script uses. As the reel says it: MNQ Sharpe -0.66 / 0.10 / -0.28, loses about $90 a year on 1 MNQ, $7 a trade, 12 trades a year, worst drop $1,960; MES loses about $40 a year. Best settings on 2013-21: 0.15 / 0.77 / 0.29, about $270 a year on MNQ, but most of it came in 2022 and it lost on MES. Other timeframes, MNQ, as the reel says it, a year: 1 min -$104, 3 min -$85, 15 min -$27, 30 min +$87, 1 hour -$343, 4 hours -$270, daily +$131 (about 1 trade a year). It lost on 12 of 16 timeframes; the full table is at the top of the code.",
         failed="The first screen, the luck test (p 0.81 and 0.99), and gamma itself: real gamma did not beat trading every day, the VIX and shuffled gamma days together. Buying the range low on high-gamma days made 0.0 points a trade before costs over 2,487 trades. Filtering #7 and #71 by gamma made both worse.",
         settings="High-gamma days: buy when price keeps hitting the last hour's low on heavy volume, closes back above it and is above VWAP; stop under the low, target the range high. Low-gamma days: after 6 closes below VWAP, sell when price touches VWAP and turns down; stop above it, target the day's low. At most 2 trades a day each way."),
]

R3_END = "6 Nov 2026 - the lab already saw most of 2026; only 7 Nov 2026 onwards is unseen"
NEW_END = "31 Dec 2025 - all of 2026 is unseen (your fresh test)"
STARTS = {'ibs': 'Dec 2012', 'irb': 'Dec 2012', 'pension': 'Dec 2012', 'brooks': 'Dec 2012', 'vixdip': 'Dec 2012', 'chew': 'Dec 2012', 'holygrail': 'Dec 2012', 'anti': 'Dec 2012', 'turtle': 'Sep 2018', 'btcsma': 'Sep 2018', 'donchian': 'Sep 2018', 'vortex': '2017 (each coin from its Binance listing)', 'multitrend': 'Dec 2012 (plus Nasdaq daily 1986-2012)', 'noisearea': 'Dec 2012', 'iwm': '2000', 'mfi2': '1999 on QQQ, Dec 2012 on MNQ', 'ema3455': '2017 (each coin from its Binance listing), Dec 2012 on MNQ', 'bbsq': '2017 (each coin from its Binance listing), Dec 2012 on MNQ', 'rsiema9': '2017 (each coin from its Binance listing), Dec 2012 on MNQ', 'green3': '2017 (each coin from its Binance listing), Dec 2012 on MNQ', 'vwapmacd': '2017 (each coin from its Binance listing), Dec 2012 on MNQ', 'faber': '2004 (when GLD started)', 'rubber': '1993 on SPY, Dec 2012 on MNQ', 'connors': '1999 on QQQ, Dec 2012 on MNQ', 'tom': '1993 on SPY, Dec 2012 on MNQ', 'xlp': '1998 (when XLP started)'}


def tested(s):
    start = STARTS.get(s["id"], "Dec 2012 (or the start of its data)")
    end = R3_END if s["round"] == "Round 3" else NEW_END
    return f"{start} to {end}"

LABEL = {"keep": "Passed all but the luck test", "near": "Near-miss", "fail": "Failed (for a look only)"}


def build():
    cards = []
    for s in SCRIPTS:
        code = s["file"].read_text()
        cards.append({k: (str(v) if k != "file" else str(s["file"].relative_to(LAB))) for k, v in s.items()} | {"code": code, "label": s.get("label", LABEL[s["status"]]), "tested": tested(s)})
    data = json.dumps(cards).replace("</", "<\\/")
    page = TEMPLATE.replace("__DATA__", data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)
    return OUT


TEMPLATE = r"""<title>Testing before PA Lab</title>
<meta name="claude:search" content="A page of TradingView Pine scripts from the trading lab that are waiting to be tested by hand before they go onto the main PA Lab scripts page. Each card shows the lab result, what test it failed, which chart to use, and the code with a copy button. Like a staging shelf or test bench for trading strategies.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#1a0f1f;--panel:#241829;--line:#3a2a40;--ink:#fbf8fc;--mute:#b9aec0;--rose:#ff8fa3;--keep:#4fd18b;--near:#f5b942;--fail:#8a7f90}
*{box-sizing:border-box;min-width:0}
html,body{margin:0;background:var(--bg);color:var(--ink)}
body{font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2{font-family:"Inter Tight",Inter,system-ui,sans-serif;line-height:1.08;margin:0}
h1{font-weight:300;font-size:clamp(32px,5vw,52px)}
h2{font-weight:500;font-size:clamp(20px,2.6vw,26px)}
.band{padding-block:clamp(24px,4vw,52px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
header p{color:var(--mute);max-width:70ch;margin:12px 0 0}
.counts{display:flex;flex-wrap:wrap;gap:10px 32px;margin-top:22px}
.counts b{display:block;font:300 40px/1 "Inter Tight",sans-serif}
.counts span{color:var(--mute);font-size:14px}
.nav{display:flex;gap:8px;overflow-x:auto;margin-top:22px;padding-bottom:4px}
.nav a{flex:none;color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-size:14px;min-height:40px;display:inline-flex;align-items:center;gap:8px}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:clamp(16px,2.4vw,26px);margin-top:18px;scroll-margin-top:16px}
.top{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between}
.badge{display:inline-block;border-radius:6px;padding:3px 10px;font-size:13px;font-weight:600;color:#1a0f1f}
.keep{background:var(--keep)}.near{background:var(--near)}.fail{background:var(--fail)}
.meta{color:var(--mute);font-size:14px;margin-top:4px}
.redn{color:#ff5a5f;font-weight:600;margin:8px 0 0}
.sect{margin:40px 0 4px;font-weight:300;font-size:clamp(26px,3.4vw,38px)}
.goodn{color:var(--keep);font-weight:600;margin:8px 0 0}
.infon{color:var(--near);font-weight:600;margin:8px 0 0}
dl{display:grid;grid-template-columns:minmax(0,9em) minmax(0,1fr);gap:6px 16px;margin:16px 0}
dt{color:var(--mute);font-size:14px}dd{margin:0}
@media(max-width:600px){dl{grid-template-columns:minmax(0,1fr)}dt{margin-top:6px}}
.codehead{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:8px}
button{font:inherit;color:#1a0f1f;background:var(--rose);border:0;border-radius:8px;min-height:44px;padding:8px 18px;font-weight:600;cursor:pointer}
button.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);font-weight:500}
:focus-visible{outline:2px solid var(--rose);outline-offset:2px}
pre{overflow-x:auto;background:#130a17;border:1px solid var(--line);border-radius:10px;padding:14px;font:13px/1.5 ui-monospace,Menlo,Consolas,monospace;margin:10px 0 0;max-height:420px}
pre[hidden]{display:none}
.ok{color:var(--keep);font-size:14px}
.warn{border-left:3px solid var(--near);padding:8px 12px;background:#2e2026;border-radius:6px;color:#e6dfe9;font-size:15px}
footer{color:var(--mute);font-size:14px}
</style>
<div class="band"><div class="wrap">
<header>
<h1>Testing before PA Lab</h1>
<p>Ranked best to worst. Scripts from the lab that are waiting for your own TradingView test before anything goes onto the PA Lab page. The lab only used data up to the end of 2025 for new strategies, so testing them on 2026 is a fresh check. None of these is proven: paper trade or use 1 contract.</p>
<div class="counts" id="counts"></div>
<div class="nav" id="nav"></div>
</header>
</div></div>
<div class="band" style="padding-top:0"><div class="wrap" id="cards"></div></div>
<footer class="band"><div class="wrap"><p>Built from the lab's results files by pa_lab/scripts/make_testing_page.py. Tell Claude which ones you want moved onto the PA Lab page after you have tested them.</p></div></footer>
<script>
{
const S = __DATA__;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const col = {keep:'var(--keep)',near:'var(--near)',fail:'var(--fail)'};
const n = k => S.filter(s => s.status === k).length;
document.getElementById('counts').innerHTML = [['keep','passed all but the luck test'],['near','near-misses'],['fail','failed, for a look']].map(([k,t]) => `<div><b style="color:${col[k]}">${n(k)}</b><span>${t}</span></div>`).join('');
document.getElementById('nav').innerHTML = S.map(s => `<a href="#${esc(s.id)}"><span class="dot" style="background:${col[s.status]}"></span>${esc(s.name)}</a>`).join('');
document.getElementById('cards').innerHTML = S.map((s, i) => `${s.section && (i === 0 || S[i-1].section !== s.section) ? `<h2 class="sect">${esc(s.section)}</h2>` : ''}
<article class="card" id="${esc(s.id)}">
 <div class="top"><h2>#${i+1} ${esc(s.name)}</h2><span class="badge ${esc(s.status)}">${esc(s.label)}</span></div>
 <div class="meta">${esc(s.round)} · added ${esc(s.added)}</div>
 ${s.good ? `<p class="goodn">${esc(s.good)}</p>` : ''}
 ${s.info ? `<p class="infon">${esc(s.info)}</p>` : ''}
 ${s.note ? `<p class="redn">${esc(s.note)}</p>` : ''}
 <dl>
  <dt>Chart</dt><dd>${esc(s.chart)}</dd>
  <dt>Lab result</dt><dd>${esc(s.result)}</dd>
  <dt>Failed</dt><dd>${esc(s.failed)}</dd>
  <dt>Settings</dt><dd>${esc(s.settings)}</dd>
 </dl>
 <div class="codehead"><button type="button" data-copy="${esc(s.id)}" id="copy-${esc(s.id)}">Copy code</button><button type="button" class="ghost" data-show="${esc(s.id)}" id="show-${esc(s.id)}">Show code</button></div>
 <span class="ok" id="ok-${esc(s.id)}" aria-live="polite"></span>
 <pre id="code-${esc(s.id)}" hidden><code>${esc(s.code)}</code></pre>
</article>`).join('');
document.addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  const id = b.dataset.copy || b.dataset.show; const s = S.find(x => x.id === id); if (!s) return;
  const pre = document.getElementById('code-' + id), ok = document.getElementById('ok-' + id);
  if (b.dataset.show) { pre.hidden = !pre.hidden; b.textContent = pre.hidden ? 'Show code' : 'Hide code'; return; }
  try { await navigator.clipboard.writeText(s.code); ok.textContent = ' Copied - paste it into the Pine Editor.'; }
  catch { pre.hidden = false; const r = document.createRange(); r.selectNodeContents(pre); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); ok.textContent = ' Copy did not work here: the code is selected, press Ctrl+C / Cmd+C.'; }
});
}
</script>
"""

if __name__ == "__main__":
    print(build())
