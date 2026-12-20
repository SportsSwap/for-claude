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
    dict(id="faber", name="Faber monthly trend (SPY, GLD, TLT)", status="fail", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea6_faber_spy_gld_tlt/candidate.pine",
         chart="SPY, then GLD, then TLT (one run each = a third of the lab portfolio) on a monthly, daily or intraday chart (1 hour gives the most months). Also runs on MNQ1!/MES1!. Uses the close of the month's last trading day (16:00 on intraday charts).",
         result="Thirds of SPY/GLD/TLT: Sharpe 0.87 / 0.79 / 1.78 (lab pick), worst drop 14% vs 23% holding. No MNQ dollars (not a Nasdaq rule).",
         failed="Equal-thirds buy-and-hold did better in 2023-25 (Sharpe 1.70 vs 1.52). Lowers drops, not returns.",
         settings="Hold an asset next month if its 2-month average is above its 8-month average (Faber's 3 vs 10 are inputs), else cash."),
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
    dict(id="bbsq", name="Bollinger squeeze breakout (4h/8h, crypto)", status="fail", note="Not good - do not use.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea9_bb_squeeze/candidate.pine",
         chart="4-hour chart of a major coin (video: 8-hour). Long only. On MNQ1!/MES1! keep 'ROC(10) rule' on Auto: the 4% rule is scaled to the market, since 4% almost never happens there (not lab-tested).",
         result="8 coins, video rule: Sharpe 1.21 then 1.05 in 2023-25, 29 of 30 versions positive. MNQ: lost (about -$126 a year on 1 MNQ, 24 trades in 13 years).",
         failed="Just below holding the coins (1.08) and the 8h MACD (1.24); dead on MNQ.",
         settings="Recent squeeze (band width in its lowest quarter), close above the upper band, ROC(10) > 4%, above EMA200; out below the middle band; stop 3 x ATR, 3R target (video: 8h, stop 2, no target)."),
    dict(id="connors", name="Connors RSI(2) (any timeframe)", status="fail", info="It's fine - nothing crazy though.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea1_connors_rsi2/candidate.pine",
         chart="QQQ, SPY, MNQ1! or MES1! on any intraday chart (1-30 minutes best) or a daily chart. Decides at the 16:00 close and buys at the next day's 09:30 open (for MNQ: RSI below 5 with a 2 x ATR stop).",
         result="MNQ video rule, real costs: Sharpe 0.55 / 0.54 / 0.94, about $810 a year on 1 MNQ, worst drop about $2,700. All 15 versions made money.",
         failed="Far below holding QQQ/MNQ. The 200-day filter removed the better trades.",
         settings="Above the 200-day average, below the 5-day average and RSI(2) < 15 -> buy next open; sell at the first close above the 5-day average."),
    dict(id="anti", name="Raschke Anti (4-hour)", status="fail", note="Bad - do not use.", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/s1_pullbacks/raschke_anti/candidate.pine",
         chart="4-hour MNQ1! or NQ1! chart. Buys and sells, New York hours.",
         result="Real MNQ costs: Sharpe 0.94 / 0.95 / 0.02, about $320 a year on 1 MNQ, worst drop about $1,760.",
         failed="Flat in Aug 2024 - Nov 2026 (and negative at the stress cost) and the luck tests (p 1.00).",
         settings="Stochastic hook back toward a rising %D, daily trend agrees; buy stop above the hook bar; stop below it, 1.5R target, ATR trail, out after 4 bars."),
    dict(id="rsiema9", name="RSI vs its EMA9 (4h/8h, crypto)", status="fail", info="Nothing crazy.", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea10_rsi_ema9/candidate.pine",
         chart="8-hour chart of a major coin (video: 4-hour, stop 1.5). Long only.",
         result="8 coins, video rule: Sharpe 1.19 then 0.94 in 2023-25, very deep drops. MNQ video rule: about $1,015 / -$91 / $3,840 a year on 1 MNQ.",
         failed="Below holding the coins; only 12 of 30 versions positive in 2023-25; lost on MNQ in 2021-24.",
         settings="Above EMA200 and RSI crosses up through its EMA9 (above 50) or pulls back into 44-55; out when EMA20 < EMA50; stop 2 x ATR."),
    dict(id="holygrail", name="Raschke Holy Grail (4-hour)", status="fail", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/s1_pullbacks/holy_grail/candidate.pine",
         chart="4-hour MNQ1! or NQ1! chart. Buys and sells.",
         result="Real MNQ costs: Sharpe 0.71 / 0.11 / 0.70, about $450 a year on 1 MNQ, worst drop about $2,100. Sells made most of it.",
         failed="Weak in Oct 2021 - Jul 2024 (Sharpe 0.11) and the luck tests (p 1.00).",
         settings="ADX > 30 and the trend's DI on top, first bar back to the 20 EMA; buy stop above it for 3 bars; stop 2 x ATR, 1R target, break-even, EMA trail."),
    dict(id="green3", name="3 green candles (8-hour, crypto)", status="fail", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/idea13_three_green/candidate.pine",
         chart="8-hour chart of a major coin. Long only.",
         result="8 coins: Sharpe 1.47 before 2023, 0.75 in 2023-25 (holding 1.08). MNQ: about $580 / -$44 / $1,800 a year on 1 MNQ.",
         failed="Much weaker since 2023 and below holding; on MNQ it loses without its best 1% of trades.",
         settings="Three green bars in a row above a rising EMA200; out when RVGI(10) < 0; no stop."),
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
    dict(id="xlp", name="XLP weekly RSI(2)", status="fail", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea7_xlp_weekly_rsi2/candidate.pine",
         chart="XLP on a weekly, daily or intraday chart (1 hour gives the most weeks); also runs on MNQ1!/MES1!/QQQ/SPY. The weekly close = the last trading day's 16:00 close on intraday charts.",
         result="XLP: Sharpe 1.15 / 0.89 / 0.13 (lab pick), -0.07 in 2023-25 vs holding 0.41. No MNQ version.",
         failed="Stopped working after 2021: negative in 2023-25.",
         settings="Buy at the weekly close when 2-week RSI < 10; sell when it is above 50 (video 15 / 20)."),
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
        cards.append({k: (str(v) if k != "file" else str(s["file"].relative_to(LAB))) for k, v in s.items()} | {"code": code, "label": LABEL[s["status"]], "tested": tested(s)})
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
document.getElementById('cards').innerHTML = S.map((s, i) => `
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
