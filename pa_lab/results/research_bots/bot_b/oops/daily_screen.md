# oops: daily screen

Generated 2026-12-14 by scripts/research_bots/bot_b/screen_daily.py. Rules: DECLARATION.md and ../COMMON_RULES.md. Yahoo daily bars to 2012-11-30; pnl % per trade net of cost, Sharpe from daily pnl (all days), drawdown additive in %. Fills: 'path' mode (addendum 2026-12-14 in COMMON_RULES.md).

**Verdict: DIES at the daily screen (main version loses on SPY).** Main version g=0.0,k=1.0,exit=close; versions positive on QQQ at 0.02%: 4 of 8.

## Main version at 0.02% a round trip

| market | trades | per_year | win | avg_R | sum_pct | sharpe | dd_pct | buys_n | buys_sum_pct | sells_n | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | 765 | 55.781 | 0.499 | 0.011 | 61.959 | 0.337 | 20.211 | 332 | 8.273 | 433 | 53.686 |
| SPY | 1231 | 62.067 | 0.464 | -0.034 | -89.806 | -0.547 | 121.314 | 493 | -65.622 | 738 | -24.184 |

## All versions at 0.02% (and avg R gross of costs)

| market | version | trades | win | avg_R_gross | avg_R | sum_pct | sharpe | dd_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | g=0.0,k=0.5,exit=close | 765 | 0.481 | 0.083 | 0.063 | 87.045 | 0.504 | 22.624 | 32.282 | 54.764 |
| QQQ | g=0.0,k=0.5,exit=fill | 765 | 0.624 | -0.089 | -0.110 | -114.091 | -1.115 | 116.552 | -76.742 | -37.349 |
| QQQ | g=0.0,k=1.0,exit=close | 765 | 0.499 | 0.021 | 0.011 | 61.959 | 0.337 | 20.211 | 8.273 | 53.686 |
| QQQ | g=0.0,k=1.0,exit=fill | 765 | 0.720 | -0.017 | -0.027 | -44.508 | -0.407 | 46.828 | -52.626 | 8.118 |
| QQQ | g=0.25,k=0.5,exit=close | 188 | 0.521 | 0.097 | 0.077 | 27.017 | 0.361 | 17.886 | 6.021 | 20.995 |
| QQQ | g=0.25,k=0.5,exit=fill | 188 | 0.649 | -0.061 | -0.081 | -24.660 | -0.536 | 25.447 | -21.131 | -3.528 |
| QQQ | g=0.25,k=1.0,exit=close | 188 | 0.521 | -0.005 | -0.015 | 0.537 | 0.006 | 28.051 | -15.407 | 15.944 |
| QQQ | g=0.25,k=1.0,exit=fill | 188 | 0.707 | -0.030 | -0.040 | -24.432 | -0.413 | 26.267 | -30.251 | 5.819 |
| SPY | g=0.0,k=0.5,exit=close | 1231 | 0.452 | 0.044 | 0.012 | -6.491 | -0.047 | 52.009 | -11.343 | 4.852 |
| SPY | g=0.0,k=0.5,exit=fill | 1231 | 0.593 | -0.099 | -0.130 | -133.372 | -1.395 | 136.948 | -69.503 | -63.868 |
| SPY | g=0.0,k=1.0,exit=close | 1231 | 0.464 | -0.018 | -0.034 | -89.806 | -0.547 | 121.314 | -65.622 | -24.184 |
| SPY | g=0.0,k=1.0,exit=fill | 1231 | 0.673 | -0.043 | -0.059 | -119.290 | -0.979 | 120.818 | -82.944 | -36.346 |
| SPY | g=0.25,k=0.5,exit=close | 341 | 0.425 | -0.035 | -0.067 | -23.684 | -0.306 | 46.671 | -9.019 | -14.664 |
| SPY | g=0.25,k=0.5,exit=fill | 341 | 0.569 | -0.135 | -0.167 | -50.924 | -0.967 | 52.406 | -27.343 | -23.580 |
| SPY | g=0.25,k=1.0,exit=close | 341 | 0.425 | -0.098 | -0.114 | -73.438 | -0.750 | 84.010 | -43.405 | -30.033 |
| SPY | g=0.25,k=1.0,exit=fill | 341 | 0.616 | -0.111 | -0.127 | -81.256 | -1.050 | 82.833 | -51.693 | -29.563 |

## All versions at 0.005%

| market | version | trades | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|
| QQQ | g=0.0,k=0.5,exit=close | 765 | 0.078 | 98.520 | 0.570 |
| QQQ | g=0.0,k=0.5,exit=fill | 765 | -0.094 | -102.616 | -1.005 |
| QQQ | g=0.0,k=1.0,exit=close | 765 | 0.018 | 73.434 | 0.399 |
| QQQ | g=0.0,k=1.0,exit=fill | 765 | -0.019 | -33.033 | -0.302 |
| QQQ | g=0.25,k=0.5,exit=close | 188 | 0.092 | 29.837 | 0.399 |
| QQQ | g=0.25,k=0.5,exit=fill | 188 | -0.066 | -21.840 | -0.476 |
| QQQ | g=0.25,k=1.0,exit=close | 188 | -0.008 | 3.357 | 0.038 |
| QQQ | g=0.25,k=1.0,exit=fill | 188 | -0.032 | -21.612 | -0.366 |
| SPY | g=0.0,k=0.5,exit=close | 1231 | 0.036 | 11.974 | 0.086 |
| SPY | g=0.0,k=0.5,exit=fill | 1231 | -0.107 | -114.907 | -1.205 |
| SPY | g=0.0,k=1.0,exit=close | 1231 | -0.022 | -71.341 | -0.435 |
| SPY | g=0.0,k=1.0,exit=fill | 1231 | -0.047 | -100.825 | -0.829 |
| SPY | g=0.25,k=0.5,exit=close | 341 | -0.043 | -18.569 | -0.240 |
| SPY | g=0.25,k=0.5,exit=fill | 341 | -0.143 | -45.809 | -0.874 |
| SPY | g=0.25,k=1.0,exit=close | 341 | -0.102 | -68.323 | -0.699 |
| SPY | g=0.25,k=1.0,exit=fill | 341 | -0.115 | -76.141 | -0.987 |

## All versions at 0.02%, fully pessimistic fills (the stop counts on the entry day even if the low came before the entry; shown only, not judged: on random walks it costs up to ~0.5R a trade)

| market | version | trades | avg_R_gross | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|---|
| QQQ | g=0.0,k=0.5,exit=close | 765 | -0.176 | -0.196 | -172.008 | -0.993 |
| QQQ | g=0.0,k=0.5,exit=fill | 765 | -0.330 | -0.351 | -344.698 | -2.960 |
| QQQ | g=0.0,k=1.0,exit=close | 765 | 0.012 | 0.001 | 40.845 | 0.219 |
| QQQ | g=0.0,k=1.0,exit=fill | 765 | -0.030 | -0.040 | -75.931 | -0.655 |
| QQQ | g=0.25,k=0.5,exit=close | 188 | -0.593 | -0.613 | -139.535 | -1.825 |
| QQQ | g=0.25,k=0.5,exit=fill | 188 | -0.700 | -0.720 | -170.106 | -2.603 |
| QQQ | g=0.25,k=1.0,exit=close | 188 | -0.044 | -0.054 | -20.576 | -0.220 |
| QQQ | g=0.25,k=1.0,exit=fill | 188 | -0.082 | -0.092 | -55.855 | -0.791 |
| SPY | g=0.0,k=0.5,exit=close | 1231 | -0.183 | -0.214 | -225.937 | -1.633 |
| SPY | g=0.0,k=0.5,exit=fill | 1231 | -0.313 | -0.344 | -344.270 | -3.178 |
| SPY | g=0.0,k=1.0,exit=close | 1231 | -0.049 | -0.064 | -154.790 | -0.917 |
| SPY | g=0.0,k=1.0,exit=fill | 1231 | -0.073 | -0.089 | -184.678 | -1.399 |
| SPY | g=0.25,k=0.5,exit=close | 341 | -0.599 | -0.630 | -180.260 | -2.432 |
| SPY | g=0.25,k=0.5,exit=fill | 341 | -0.661 | -0.693 | -197.127 | -2.857 |
| SPY | g=0.25,k=1.0,exit=close | 341 | -0.208 | -0.224 | -138.421 | -1.311 |
| SPY | g=0.25,k=1.0,exit=fill | 341 | -0.221 | -0.237 | -146.644 | -1.581 |

