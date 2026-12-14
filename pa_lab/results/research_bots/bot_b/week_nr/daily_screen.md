# week_nr: daily screen

Generated 2026-12-14 by scripts/research_bots/bot_b/screen_daily.py. Rules: DECLARATION.md and ../COMMON_RULES.md. Yahoo daily bars to 2012-11-30; pnl % per trade net of cost, Sharpe from daily pnl (all days), drawdown additive in %. Fills: 'path' mode (addendum 2026-12-14 in COMMON_RULES.md).

**Verdict: DIES at the daily screen (main version loses on QQQ, SPY).** Main version setup=NR4w,stop=opp,exit=fri; versions positive on QQQ at 0.02%: 4 of 8.

## Main version at 0.02% a round trip

| market | trades | per_year | win | avg_R | sum_pct | sharpe | dd_pct | buys_n | buys_sum_pct | sells_n | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | 186 | 13.562 | 0.511 | 0.047 | -21.496 | -0.134 | 75.831 | 104 | -0.750 | 82 | -20.746 |
| SPY | 260 | 13.109 | 0.462 | -0.044 | -52.649 | -0.368 | 68.937 | 162 | -14.187 | 98 | -38.462 |

## All versions at 0.02% (and avg R gross of costs)

| market | version | trades | win | avg_R_gross | avg_R | sum_pct | sharpe | dd_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | setup=NR4w,stop=opp,exit=fri | 186 | 0.511 | 0.054 | 0.047 | -21.496 | -0.134 | 75.831 | -0.750 | -20.746 |
| QQQ | setup=NR4w,stop=opp,exit=t2 | 186 | 0.505 | 0.045 | 0.038 | -29.601 | -0.189 | 83.992 | 0.881 | -30.483 |
| QQQ | setup=NR4w,stop=mid,exit=fri | 186 | 0.403 | 0.009 | -0.004 | -61.395 | -0.440 | 79.825 | -34.906 | -26.489 |
| QQQ | setup=NR4w,stop=mid,exit=t2 | 186 | 0.403 | -0.045 | -0.058 | -64.486 | -0.481 | 87.908 | -38.052 | -26.434 |
| QQQ | setup=inside,stop=opp,exit=fri | 54 | 0.537 | 0.084 | 0.078 | 20.076 | 0.219 | 17.582 | 9.482 | 10.595 |
| QQQ | setup=inside,stop=opp,exit=t2 | 54 | 0.537 | 0.084 | 0.078 | 20.076 | 0.219 | 17.582 | 9.482 | 10.595 |
| QQQ | setup=inside,stop=mid,exit=fri | 54 | 0.500 | 0.183 | 0.172 | 24.334 | 0.305 | 13.300 | 6.582 | 17.752 |
| QQQ | setup=inside,stop=mid,exit=t2 | 54 | 0.519 | 0.254 | 0.243 | 36.085 | 0.445 | 7.080 | 4.009 | 32.076 |
| SPY | setup=NR4w,stop=opp,exit=fri | 260 | 0.462 | -0.033 | -0.044 | -52.649 | -0.368 | 68.937 | -14.187 | -38.462 |
| SPY | setup=NR4w,stop=opp,exit=t2 | 260 | 0.462 | -0.032 | -0.042 | -55.053 | -0.389 | 74.517 | -12.210 | -42.843 |
| SPY | setup=NR4w,stop=mid,exit=fri | 260 | 0.346 | -0.135 | -0.157 | -58.634 | -0.475 | 63.361 | -20.939 | -37.695 |
| SPY | setup=NR4w,stop=mid,exit=t2 | 260 | 0.362 | -0.119 | -0.140 | -59.634 | -0.505 | 65.519 | -21.707 | -37.926 |
| SPY | setup=inside,stop=opp,exit=fri | 96 | 0.438 | -0.077 | -0.087 | -13.791 | -0.167 | 14.985 | -3.812 | -9.979 |
| SPY | setup=inside,stop=opp,exit=t2 | 96 | 0.438 | -0.053 | -0.063 | -5.414 | -0.059 | 15.994 | -3.812 | -1.602 |
| SPY | setup=inside,stop=mid,exit=fri | 96 | 0.365 | -0.161 | -0.181 | -9.473 | -0.129 | 12.228 | -4.360 | -5.113 |
| SPY | setup=inside,stop=mid,exit=t2 | 96 | 0.365 | -0.172 | -0.192 | -11.958 | -0.178 | 13.478 | -6.131 | -5.827 |

## All versions at 0.005%

| market | version | trades | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|
| QQQ | setup=NR4w,stop=opp,exit=fri | 186 | 0.052 | -18.706 | -0.116 |
| QQQ | setup=NR4w,stop=opp,exit=t2 | 186 | 0.043 | -26.811 | -0.172 |
| QQQ | setup=NR4w,stop=mid,exit=fri | 186 | 0.006 | -58.605 | -0.420 |
| QQQ | setup=NR4w,stop=mid,exit=t2 | 186 | -0.048 | -61.696 | -0.460 |
| QQQ | setup=inside,stop=opp,exit=fri | 54 | 0.082 | 20.886 | 0.228 |
| QQQ | setup=inside,stop=opp,exit=t2 | 54 | 0.082 | 20.886 | 0.228 |
| QQQ | setup=inside,stop=mid,exit=fri | 54 | 0.180 | 25.144 | 0.314 |
| QQQ | setup=inside,stop=mid,exit=t2 | 54 | 0.252 | 36.895 | 0.454 |
| SPY | setup=NR4w,stop=opp,exit=fri | 260 | -0.036 | -48.749 | -0.341 |
| SPY | setup=NR4w,stop=opp,exit=t2 | 260 | -0.034 | -51.153 | -0.362 |
| SPY | setup=NR4w,stop=mid,exit=fri | 260 | -0.141 | -54.734 | -0.444 |
| SPY | setup=NR4w,stop=mid,exit=t2 | 260 | -0.124 | -55.734 | -0.472 |
| SPY | setup=inside,stop=opp,exit=fri | 96 | -0.080 | -12.351 | -0.150 |
| SPY | setup=inside,stop=opp,exit=t2 | 96 | -0.055 | -3.974 | -0.044 |
| SPY | setup=inside,stop=mid,exit=fri | 96 | -0.166 | -8.033 | -0.110 |
| SPY | setup=inside,stop=mid,exit=t2 | 96 | -0.177 | -10.518 | -0.157 |

## All versions at 0.02%, fully pessimistic fills (the stop counts on the entry day even if the low came before the entry; shown only, not judged: on random walks it costs up to ~0.5R a trade)

| market | version | trades | avg_R_gross | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|---|
| QQQ | setup=NR4w,stop=opp,exit=fri | 186 | 0.054 | 0.047 | -21.496 | -0.134 |
| QQQ | setup=NR4w,stop=opp,exit=t2 | 186 | 0.045 | 0.038 | -29.601 | -0.189 |
| QQQ | setup=NR4w,stop=mid,exit=fri | 186 | -0.124 | -0.137 | -93.490 | -0.686 |
| QQQ | setup=NR4w,stop=mid,exit=t2 | 186 | -0.177 | -0.191 | -95.552 | -0.724 |
| QQQ | setup=inside,stop=opp,exit=fri | 54 | 0.084 | 0.078 | 20.076 | 0.219 |
| QQQ | setup=inside,stop=opp,exit=t2 | 54 | 0.084 | 0.078 | 20.076 | 0.219 |
| QQQ | setup=inside,stop=mid,exit=fri | 54 | 0.033 | 0.022 | 5.141 | 0.065 |
| QQQ | setup=inside,stop=mid,exit=t2 | 54 | 0.123 | 0.111 | 18.355 | 0.224 |
| SPY | setup=NR4w,stop=opp,exit=fri | 260 | -0.033 | -0.044 | -52.557 | -0.368 |
| SPY | setup=NR4w,stop=opp,exit=t2 | 260 | -0.032 | -0.042 | -54.962 | -0.389 |
| SPY | setup=NR4w,stop=mid,exit=fri | 260 | -0.324 | -0.346 | -105.379 | -0.900 |
| SPY | setup=NR4w,stop=mid,exit=t2 | 260 | -0.323 | -0.345 | -106.469 | -0.924 |
| SPY | setup=inside,stop=opp,exit=fri | 96 | -0.077 | -0.087 | -13.791 | -0.167 |
| SPY | setup=inside,stop=opp,exit=t2 | 96 | -0.053 | -0.063 | -5.414 | -0.059 |
| SPY | setup=inside,stop=mid,exit=fri | 96 | -0.279 | -0.299 | -22.344 | -0.328 |
| SPY | setup=inside,stop=mid,exit=t2 | 96 | -0.259 | -0.279 | -21.526 | -0.329 |

