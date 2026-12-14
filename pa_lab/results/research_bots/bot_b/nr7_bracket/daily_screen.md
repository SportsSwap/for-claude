# nr7_bracket: daily screen

Generated 2026-12-14 by scripts/research_bots/bot_b/screen_daily.py. Rules: DECLARATION.md and ../COMMON_RULES.md. Yahoo daily bars to 2012-11-30; pnl % per trade net of cost, Sharpe from daily pnl (all days), drawdown additive in %. Fills: 'path' mode (addendum 2026-12-14 in COMMON_RULES.md).

**Verdict: DIES at the daily screen (main version loses on QQQ, SPY).** Main version setup=NR7,stop=opp,exit=c1; versions positive on QQQ at 0.02%: 6 of 12.

## Main version at 0.02% a round trip

| market | trades | per_year | win | avg_R | sum_pct | sharpe | dd_pct | buys_n | buys_sum_pct | sells_n | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | 529 | 38.573 | 0.473 | -0.077 | -21.216 | -0.166 | 43.306 | 303 | -29.869 | 226 | 8.653 |
| SPY | 777 | 39.176 | 0.472 | -0.042 | -14.616 | -0.140 | 31.055 | 460 | -19.613 | 317 | 4.997 |

## All versions at 0.02% (and avg R gross of costs)

| market | version | trades | win | avg_R_gross | avg_R | sum_pct | sharpe | dd_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | setup=NR7,stop=opp,exit=c1 | 529 | 0.473 | -0.057 | -0.077 | -21.216 | -0.166 | 43.306 | -29.869 | 8.653 |
| QQQ | setup=NR7,stop=opp,exit=c3 | 434 | 0.385 | -0.052 | -0.071 | 19.340 | 0.099 | 65.017 | -31.837 | 51.178 |
| QQQ | setup=NR7,stop=opp,exit=t2 | 439 | 0.424 | -0.021 | -0.040 | 40.398 | 0.223 | 53.883 | -19.461 | 59.859 |
| QQQ | setup=NR7,stop=mid,exit=c1 | 529 | 0.444 | 0.074 | 0.036 | 39.678 | 0.355 | 28.189 | 1.315 | 38.364 |
| QQQ | setup=NR7,stop=mid,exit=c3 | 453 | 0.298 | 0.089 | 0.052 | 64.685 | 0.370 | 41.079 | 14.973 | 49.712 |
| QQQ | setup=NR7,stop=mid,exit=t2 | 481 | 0.416 | -0.037 | -0.074 | 15.870 | 0.143 | 28.819 | -26.095 | 41.965 |
| QQQ | setup=IDNR4,stop=opp,exit=c1 | 233 | 0.494 | -0.057 | -0.076 | -9.940 | -0.121 | 25.311 | -15.198 | 5.258 |
| QQQ | setup=IDNR4,stop=opp,exit=c3 | 219 | 0.352 | -0.180 | -0.199 | -34.694 | -0.267 | 49.710 | -37.065 | 2.371 |
| QQQ | setup=IDNR4,stop=opp,exit=t2 | 221 | 0.416 | -0.072 | -0.091 | -12.432 | -0.105 | 29.476 | -25.955 | 13.523 |
| QQQ | setup=IDNR4,stop=mid,exit=c1 | 233 | 0.464 | 0.106 | 0.068 | 21.740 | 0.308 | 14.671 | -0.446 | 22.186 |
| QQQ | setup=IDNR4,stop=mid,exit=c3 | 224 | 0.254 | -0.198 | -0.236 | -13.993 | -0.125 | 29.166 | -25.437 | 11.443 |
| QQQ | setup=IDNR4,stop=mid,exit=t2 | 230 | 0.396 | -0.130 | -0.168 | -11.949 | -0.168 | 21.532 | -25.951 | 14.002 |
| SPY | setup=NR7,stop=opp,exit=c1 | 777 | 0.472 | -0.009 | -0.042 | -14.616 | -0.140 | 31.055 | -19.613 | 4.997 |
| SPY | setup=NR7,stop=opp,exit=c3 | 621 | 0.395 | -0.014 | -0.046 | -1.778 | -0.011 | 29.073 | -4.132 | 2.353 |
| SPY | setup=NR7,stop=opp,exit=t2 | 629 | 0.437 | -0.031 | -0.063 | -7.800 | -0.053 | 30.936 | -3.801 | -3.999 |
| SPY | setup=NR7,stop=mid,exit=c1 | 777 | 0.426 | 0.045 | -0.021 | -5.148 | -0.056 | 18.751 | -9.820 | 4.672 |
| SPY | setup=NR7,stop=mid,exit=c3 | 660 | 0.285 | 0.015 | -0.050 | -18.483 | -0.137 | 47.419 | 3.673 | -22.156 |
| SPY | setup=NR7,stop=mid,exit=t2 | 702 | 0.379 | -0.152 | -0.218 | -44.309 | -0.478 | 47.785 | -27.466 | -16.843 |
| SPY | setup=IDNR4,stop=opp,exit=c1 | 362 | 0.497 | 0.041 | 0.007 | 13.503 | 0.190 | 18.105 | -13.405 | 26.907 |
| SPY | setup=IDNR4,stop=opp,exit=c3 | 335 | 0.391 | 0.076 | 0.043 | 33.912 | 0.253 | 23.180 | 3.817 | 30.096 |
| SPY | setup=IDNR4,stop=opp,exit=t2 | 336 | 0.426 | -0.051 | -0.084 | -1.350 | -0.012 | 23.010 | -6.728 | 5.378 |
| SPY | setup=IDNR4,stop=mid,exit=c1 | 362 | 0.453 | 0.164 | 0.096 | 19.711 | 0.302 | 9.803 | -9.079 | 28.790 |
| SPY | setup=IDNR4,stop=mid,exit=c3 | 346 | 0.303 | 0.268 | 0.200 | 36.075 | 0.321 | 18.128 | 15.495 | 20.580 |
| SPY | setup=IDNR4,stop=mid,exit=t2 | 354 | 0.421 | 0.000 | -0.067 | 5.894 | 0.087 | 16.254 | -3.622 | 9.517 |

## All versions at 0.005%

| market | version | trades | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|
| QQQ | setup=NR7,stop=opp,exit=c1 | 529 | -0.062 | -13.281 | -0.104 |
| QQQ | setup=NR7,stop=opp,exit=c3 | 434 | -0.057 | 25.850 | 0.132 |
| QQQ | setup=NR7,stop=opp,exit=t2 | 439 | -0.026 | 46.983 | 0.259 |
| QQQ | setup=NR7,stop=mid,exit=c1 | 529 | 0.064 | 47.613 | 0.426 |
| QQQ | setup=NR7,stop=mid,exit=c3 | 453 | 0.080 | 71.480 | 0.409 |
| QQQ | setup=NR7,stop=mid,exit=t2 | 481 | -0.046 | 23.085 | 0.208 |
| QQQ | setup=IDNR4,stop=opp,exit=c1 | 233 | -0.062 | -6.445 | -0.078 |
| QQQ | setup=IDNR4,stop=opp,exit=c3 | 219 | -0.185 | -31.409 | -0.241 |
| QQQ | setup=IDNR4,stop=opp,exit=t2 | 221 | -0.077 | -9.117 | -0.077 |
| QQQ | setup=IDNR4,stop=mid,exit=c1 | 233 | 0.097 | 25.235 | 0.357 |
| QQQ | setup=IDNR4,stop=mid,exit=c3 | 224 | -0.207 | -10.633 | -0.095 |
| QQQ | setup=IDNR4,stop=mid,exit=t2 | 230 | -0.139 | -8.499 | -0.120 |
| SPY | setup=NR7,stop=opp,exit=c1 | 777 | -0.017 | -2.961 | -0.028 |
| SPY | setup=NR7,stop=opp,exit=c3 | 621 | -0.022 | 7.537 | 0.045 |
| SPY | setup=NR7,stop=opp,exit=t2 | 629 | -0.039 | 1.635 | 0.011 |
| SPY | setup=NR7,stop=mid,exit=c1 | 777 | 0.029 | 6.507 | 0.071 |
| SPY | setup=NR7,stop=mid,exit=c3 | 660 | -0.001 | -8.583 | -0.064 |
| SPY | setup=NR7,stop=mid,exit=t2 | 702 | -0.169 | -33.779 | -0.365 |
| SPY | setup=IDNR4,stop=opp,exit=c1 | 362 | 0.033 | 18.933 | 0.266 |
| SPY | setup=IDNR4,stop=opp,exit=c3 | 335 | 0.068 | 38.937 | 0.291 |
| SPY | setup=IDNR4,stop=opp,exit=t2 | 336 | -0.059 | 3.690 | 0.034 |
| SPY | setup=IDNR4,stop=mid,exit=c1 | 362 | 0.147 | 25.141 | 0.385 |
| SPY | setup=IDNR4,stop=mid,exit=c3 | 346 | 0.251 | 41.265 | 0.366 |
| SPY | setup=IDNR4,stop=mid,exit=t2 | 354 | -0.017 | 11.204 | 0.165 |

## All versions at 0.02%, fully pessimistic fills (the stop counts on the entry day even if the low came before the entry; shown only, not judged: on random walks it costs up to ~0.5R a trade)

| market | version | trades | avg_R_gross | avg_R | sum_pct | sharpe |
|---|---|---|---|---|---|---|
| QQQ | setup=NR7,stop=opp,exit=c1 | 529 | -0.057 | -0.077 | -19.946 | -0.156 |
| QQQ | setup=NR7,stop=opp,exit=c3 | 434 | -0.046 | -0.065 | 22.866 | 0.117 |
| QQQ | setup=NR7,stop=opp,exit=t2 | 439 | -0.016 | -0.034 | 43.870 | 0.243 |
| QQQ | setup=NR7,stop=mid,exit=c1 | 529 | -0.340 | -0.379 | -144.732 | -1.376 |
| QQQ | setup=NR7,stop=mid,exit=c3 | 478 | -0.326 | -0.363 | -114.069 | -0.762 |
| QQQ | setup=NR7,stop=mid,exit=t2 | 499 | -0.450 | -0.488 | -161.120 | -1.678 |
| QQQ | setup=IDNR4,stop=opp,exit=c1 | 233 | -0.057 | -0.076 | -9.534 | -0.116 |
| QQQ | setup=IDNR4,stop=opp,exit=c3 | 219 | -0.178 | -0.197 | -34.127 | -0.262 |
| QQQ | setup=IDNR4,stop=opp,exit=t2 | 221 | -0.070 | -0.089 | -11.866 | -0.101 |
| QQQ | setup=IDNR4,stop=mid,exit=c1 | 233 | -0.277 | -0.315 | -57.548 | -0.859 |
| QQQ | setup=IDNR4,stop=mid,exit=c3 | 226 | -0.434 | -0.472 | -78.752 | -0.846 |
| QQQ | setup=IDNR4,stop=mid,exit=t2 | 232 | -0.453 | -0.491 | -81.807 | -1.350 |
| SPY | setup=NR7,stop=opp,exit=c1 | 777 | -0.009 | -0.042 | -14.307 | -0.138 |
| SPY | setup=NR7,stop=opp,exit=c3 | 626 | 0.013 | -0.020 | 7.791 | 0.047 |
| SPY | setup=NR7,stop=opp,exit=t2 | 635 | -0.017 | -0.050 | -2.653 | -0.018 |
| SPY | setup=NR7,stop=mid,exit=c1 | 777 | -0.387 | -0.453 | -146.350 | -1.623 |
| SPY | setup=NR7,stop=mid,exit=c3 | 691 | -0.378 | -0.443 | -142.628 | -1.234 |
| SPY | setup=NR7,stop=mid,exit=t2 | 727 | -0.545 | -0.612 | -176.034 | -2.308 |
| SPY | setup=IDNR4,stop=opp,exit=c1 | 362 | 0.041 | 0.007 | 13.626 | 0.192 |
| SPY | setup=IDNR4,stop=opp,exit=c3 | 338 | 0.082 | 0.048 | 34.281 | 0.256 |
| SPY | setup=IDNR4,stop=opp,exit=t2 | 339 | -0.041 | -0.074 | -0.560 | -0.005 |
| SPY | setup=IDNR4,stop=mid,exit=c1 | 362 | -0.232 | -0.300 | -39.363 | -0.608 |
| SPY | setup=IDNR4,stop=mid,exit=c3 | 354 | -0.110 | -0.178 | -32.177 | -0.324 |
| SPY | setup=IDNR4,stop=mid,exit=t2 | 360 | -0.393 | -0.461 | -62.837 | -1.065 |

