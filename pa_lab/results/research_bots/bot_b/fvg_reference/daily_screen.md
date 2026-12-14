# fvg_reference: daily screen

Generated 2026-12-14 by scripts/research_bots/bot_b/screen_daily.py. Rules: DECLARATION.md and ../COMMON_RULES.md. Yahoo daily bars to 2012-11-30; pnl % per trade net of cost, Sharpe from daily pnl (all days), drawdown additive in %. Fills: 'path' mode (addendum 2026-12-14 in COMMON_RULES.md).

**Verdict: DIES at the daily screen (main version loses on QQQ, SPY; only 0 of 1 versions positive on QQQ).** Main version v=lab; versions positive on QQQ at 0.02%: 0 of 1.

## Main version at 0.02% a round trip

| market | trades | per_year | win | avg_R | sum_pct | sharpe | dd_pct | buys_n | buys_sum_pct | sells_n | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | 369 | 26.906 | 0.339 | 0.035 | -0.325 | -0.002 | 42.198 | 204 | 31.233 | 165 | -31.557 |
| SPY | 550 | 27.731 | 0.291 | -0.111 | -44.321 | -0.324 | 45.761 | 300 | -10.913 | 250 | -33.408 |

## All versions at 0.02% (and avg R gross of costs)

| market | version | trades | win | avg_R_gross | avg_R | sum_pct | sharpe | dd_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | v=lab | 369 | 0.339 | 0.058 | 0.035 | -0.325 | -0.002 | 42.198 | 31.233 | -31.557 |
| SPY | v=lab | 550 | 0.291 | -0.076 | -0.111 | -44.321 | -0.324 | 45.761 | -10.913 | -33.408 |

## All versions at 0.005%

| market | version | trades | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|
| QQQ | v=lab | 369 | 0.053 | 5.210 | 0.032 |
| SPY | v=lab | 550 | -0.085 | -36.071 | -0.264 |

## All versions at 0.02%, fully pessimistic fills (the stop counts on the entry day even if the low came before the entry; shown only, not judged: on random walks it costs up to ~0.5R a trade)

| market | version | trades | avg_R_gross | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|---|
| QQQ | v=lab | 369 | 0.045 | 0.022 | -4.269 | -0.026 |
| SPY | v=lab | 550 | -0.076 | -0.111 | -44.321 | -0.324 |

