# Round 3 brief (2026-12-15)

The user (Australian, trades MNQ micro futures, small account, not a programmer) asked: find more strategies from the
internet - Instagram, YouTube, research papers and strategy websites, including well-known ones - with a focus on
SWING trades on 15m/30m/45m/1h/2h/4h bars (held for hours to days, so the trading cost matters less), plus any
high-quality day trades. Focus on high-quality rules that make a strategy perform better (filters, exits, regime
rules, position sizing) and, where found, trading-mindset / discipline rules.

## Step 1 - scouts (web research only, no lab data). Each writes results/research_bots/round3/scout_<x>.md.
## Step 2 - the lab assistant picks 10-12 ideas, declares them, testers run them under CLAUDE.md + ../BRIEF.md rules.

## Already tested in this lab (do NOT bring back unchanged; a real variation with a reason is fine)
- Round 1-7 strategy search: EMA cross, Donchian, momentum, RSI, Bollinger, opening-range breakout, intraday momentum,
  overnight/month-end, gaps, NQ-ES pairs, dip-in-uptrend, down streaks, futures night session, short-term reversal,
  FOMC/NFP/CPI/pre-holiday, 12 indicators (incl. Supertrend, MACD, Keltner, etc.) with ATR stops/targets on 5m-1D.
  Survivor: Supertrend day trade NQ 15m. Best swing near-miss: S&P buy after 3 down days.
- Papers: Faber 10-month MA, dual momentum, volatility-managed QQQ/SPY, 12m time-series momentum, overnight-only,
  pre-FOMC drift, turn of month, Halloween.
- Social/video: CE50 opening range, 2 Breaks 1 Tap (FVG), Daily Fair Value Gap, noise-band momentum, wickless candles,
  first-candle rule, late-day momentum, European-open overnight drift, prior-day/overnight/first-hour ranges, weekend gap.

## Addendum 2026-12-15 (user request, before any round-3 data was read)
- Take MANY ideas forward, not just one or two: aim for 12-20 ideas from the three scouts.
- For every idea, also search the exits and risk: risk-to-reward targets (e.g. 1R, 1.5R, 2R, 3R, 4R, no target),
  stop placement (structure / ATR multiples), break-even moves, trailing exits and time stops, and session/trend
  filters the source leaves vague. Grids may be larger than the round-1/2 limit of 50 versions per idea, but each
  idea's grid is declared before its data is read, the pick is made on p1 only by the robust (neighbour-averaged)
  score, every version is logged in ../TRIALS.csv, and the luck tests (family-wise slot shuffle, deflated Sharpe,
  Bonferroni) count every version tried. The pass bar does not change.
