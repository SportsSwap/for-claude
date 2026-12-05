# Strategy search (rounds 1-7), December 2026

Asked for by the user after a "find trading strategies" video: try many strategies on Nasdaq-100 and S&P 500
(no crypto), keep only what survives fees, a robust settings zone, shuffle tests and the later years. Every
round's rules were written down before it ran (DECLARATION*.md). Code: scripts/strategy_search/
(run from pa_lab with LAB_UNLOCK=final_test; bars.py builds the bar cache first).

| Round | What | Result |
|---|---|---|
| 1 | 11 families: EMA cross, Donchian, momentum, RSI, Bollinger, ORB, intraday momentum, overnight/month-end, gaps, NQ-ES pairs (98 picks) | 20 held up, all long only; 0 passed the shuffle test |
| 2 | Dip in uptrend, down streaks, futures night session, trend filter, short-term reversal (36 picks) | 12 held up, 7 beat buy-and-hold; 0 passed |
| 3 | FOMC, NFP/CPI, pre-holiday (8 picks, placebo dates) | 0 held up |
| 4 | Frozen picks, later years shuffled, Bonferroni over 11 | 0 passed (best: S&P buy after 3 down days, p 0.0068 vs 0.0045) |
| 5 | 12 indicators with ATR stops and targets, day trading 5m/15m and swing 1h-1D (168 picks, ~31,000 versions) | 19 held up, 10 beat buy-and-hold; the in-day shuffle could not judge day trading (it keeps each day's move) |
| 6 | Time-of-day slot shuffle for the 4 day-trading candidates | 3 passed at 0.05/4 |
| 7 | Same, max over all 48 day-trading picks (family-wise) | 1 survivor: Supertrend NQ 15m, p 0.027 |

Survivor: Supertrend (ATR 10 x 3) flip at a 15-minute close, with the 200 EMA (buy above / sell below), stop
1 x ATR(14), exit on the opposite signal or 16:00, entries 09:30-13:45, Nasdaq-100 regular hours. Sharpe 1.12 /
1.49 / 1.24 (2013-21 / 2021-24 / 2024-26), ~79 trades a year, 36% winners. On 5-minute bars the same rule was much
weaker (0.18 / 0.78 / 0.44). Pine: tradingview/palab_supertrend_day.pine. Caveats: CFD index prices, not MNQ
fills; one pass after a very large search is promising, not proof; paper trade first.
