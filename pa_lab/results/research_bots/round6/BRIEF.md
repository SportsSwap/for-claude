# Round 6 brief (2026-12-20) - "more like the ones I kept"

The user's words, summarised: do the whole search again and find strategies like the ones now on the
"Testing before PA Lab" page (the ones they liked); follow every earlier instruction and addition; holding longer
than a day is fine but nothing much over ~2 weeks, and move away from the long-hold ones (unless something is
clearly excellent); deep research, use any skill and agents; aim for at least ~20 new candidates (about as many as
the page had); resume after usage limits.

## What the user liked (their own notes from testing on TradingView, 2026-12-20)
Very good / good: Dip buy + VIX stretch ("very, very good - this could be the method", but watch for backtest
errors), noise-area intraday momentum ("very good to use"), Hoffman IRB 30m ("good to use"), QQQ 2-day MFI
("pretty good", but loses a lot when it loses - check risk), rolling VWAP + MACD ("pretty good"), IBS dip buy (#1),
EMA 34/55/200 ("potential - worked well on 1-hour"), Chew 50 EMA ("works better on smaller timeframes").
OK / nothing crazy: Donchian ensemble ("alright on MNQ and MES"), Connors RSI(2), turn of the month, RSI vs EMA9,
Brooks H2/L2, 60/40 month-end, rubber band ("fine, but holds 1-2 weeks").
Removed by the user: XLP weekly, 3 green candles, Holy Grail, Raschke Anti, BB squeeze, Faber monthly.
Lab "passed all but the luck test": Turtle (crypto), BTC SMA50, multi-horizon trend (long holds - lower priority now).

## Direction for round 6
- Markets: MNQ first, MES second (also QQQ/SPY). Crypto only as a side market.
- Holding: same day up to about 2 weeks. Prefer intraday to a few days. Long-hold (weeks-months) ideas only if
  clearly excellent.
- Build on what worked: buying short-term weakness in index futures (IBS / close location, short RSI, MFI) with a
  volatility (VIX/VXN stretch) or regime filter and exits on strength; intraday momentum from the open (noise
  area); pullback-in-strong-trend entries on 15m-1h (IRB, 50 EMA touch + engulfing); volume-confirmed crosses
  (VWAP + MACD). Original COMBINATIONS of these parts are wanted (the user dislikes generic one-indicator rules).
- Avoid re-running anything already tested unchanged (pa_lab/ontology/MEMORY.md); real variations are fine.

## Every standing rule still applies (CLAUDE.md + earlier briefs)
Declare first; honest fills; real MNQ/MES costs and dollars per contract (worst month/drop, streak, no top 1%,
buys vs sells); data ONLY to 31 Dec 2025 (2026 is the user's fresh TradingView test); p1 Dec 2012-Sep 2021 pick,
p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025; risk-to-reward / stop / exit grids (the user's standing request),
picked on p1 only by the robust neighbour score; luck tests matched to the strategy (slot shuffle intraday,
day-shift placebo for long-only/trend, family-wise and deflated Sharpe counting ALL rows of TRIALS.csv,
Bonferroni t-test, random-walk check); failing ONLY the luck test = keep with a labelled script; never write off
a bar size; log every version in results/research_bots/TRIALS.csv; nothing into pa_lab/tradingview.

## Pine scripts (lessons from the user's TradingView testing - all required)
- Work on MNQ1!, MES1!, NQ1!, ES1!, QQQ, SPY on ANY chart timeframe that makes sense (1m-1h intraday and daily).
  Daily-rule strategies build the 09:30-16:00 New York day from the chart's candles and act at the 16:00 candle
  close (see round3/d1_dip/ibs/candidate.pine and round5/mnq/i3_multi_trend/candidate.pine as templates).
- margin_long = 0, margin_short = 0 (a $10k test account must be able to trade 1 contract).
- "Position size" input (Auto = 1 contract on futures, % of equity otherwise; sizes use syminfo.pointvalue).
- Costs 0.003% a side + 1 tick by default, with a header note to set MNQ $0.62/contract/side + 1 tick.
- Daily-chart dates from time_tradingday must be read in "UTC" (NY time gives the evening before).
- Thresholds that only make sense on one market (e.g. "4% ROC") must scale to the market (volatility-relative).
- Long warm-ups must not stop intraday charts from trading (take history from daily data if needed).
- Title states the lab status; header gives the lab result, data range (to 31 Dec 2025), chart advice.
</content>
</invoke>
<invoke name="Bash">
<parameter name="command">cd /home/user/for-claude/pa_lab; git add results/research_bots/round6/BRIEF.md && git commit -qm "Round 6 brief: more strategies like the ones the user kept

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01SWbRqu2MzCW1ANRMbWMw6R" && git push -q origin claude/bold-clarke-1ww74v 2>&1|tail -2; echo ok