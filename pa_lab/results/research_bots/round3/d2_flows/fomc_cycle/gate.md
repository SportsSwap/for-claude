# fomc_cycle: Yahoo daily gate 1993-2012

Generated 2026-12-15 by scripts/research_bots/round3/d2_flows/run_d2.py gate. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily bars to 2012-11-30, pnl in % of price, Sharpe from all days' mark-to-market pnl.

**Verdict: PASSES the Yahoo gate.** Versions positive on QQQ at 0.02%: 48 of 48; on SPY: 48 of 48.

## Main (paper) version

| market | cost_pct | trades | sharpe | sum_pct | dd_pct | avg_gross_pct | buys | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|
| QQQ | 0.020 | 225 | 0.498 | 129.913 | 37.572 | 0.570 | 225 | 123.723 | 0.000 |
| QQQ | 0.005 | 225 | 0.511 | 133.288 | 37.302 | 0.570 | 225 | 127.098 | 0.000 |
| SPY | 0.020 | 310 | 0.459 | 101.509 | 34.705 | 0.339 | 310 | 99.024 | 0.000 |
| SPY | 0.005 | 310 | 0.480 | 106.159 | 34.495 | 0.339 | 310 | 103.674 | 0.000 |
| ^NDX | 0.020 | 310 | 0.611 | 212.737 | 42.754 | 0.679 | 310 | 204.215 | 0.000 |
| ^NDX | 0.005 | 310 | 0.624 | 217.387 | 42.409 | 0.679 | 310 | 208.865 | 0.000 |
| ^GSPC | 0.020 | 310 | 0.463 | 99.088 | 37.042 | 0.334 | 310 | 97.291 | 0.000 |
| ^GSPC | 0.005 | 310 | 0.485 | 103.738 | 36.832 | 0.334 | 310 | 101.941 | 0.000 |

- QQQ: versions positive 48/48, median Sharpe 0.52, best 0.72 (F:weeks=0246+odd,trend=none,stop=None,tgt=2)
- SPY: versions positive 48/48, median Sharpe 0.48, best 0.68 (F:weeks=0246,trend=none,stop=None,tgt=2)
- ^NDX: versions positive 48/48, median Sharpe 0.60, best 0.78 (F:weeks=0246,trend=none,stop=None,tgt=2)
- ^GSPC: versions positive 48/48, median Sharpe 0.55, best 0.73 (F:weeks=0246+odd,trend=none,stop=2,tgt=None)

## Families (QQQ and SPY, 0.02%): median Sharpe and share of versions positive

| fam | market | versions | median_sharpe | positive |
|---|---|---|---|---|
| F | QQQ | 48 | 0.524 | 1.000 |
| F | SPY | 48 | 0.479 | 1.000 |

## All versions at 0.02% (QQQ and SPY)

| market | version | trades | sharpe | sum_pct | dd_pct | avg_gross_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|
| QQQ | F:weeks=246,trend=none,stop=None,tgt=None | 225 | 0.498 | 129.913 | 37.572 | 0.570 | 123.723 | 0.000 |
| QQQ | F:weeks=246,trend=none,stop=None,tgt=2 | 225 | 0.498 | 129.913 | 37.572 | 0.570 | 123.723 | 0.000 |
| QQQ | F:weeks=246,trend=none,stop=3,tgt=None | 225 | 0.408 | 104.924 | 41.441 | 0.470 | 101.170 | 0.000 |
| QQQ | F:weeks=246,trend=none,stop=3,tgt=2 | 225 | 0.408 | 104.924 | 41.441 | 0.470 | 101.170 | 0.000 |
| QQQ | F:weeks=246,trend=none,stop=2,tgt=None | 225 | 0.430 | 105.637 | 48.179 | 0.478 | 102.961 | 0.000 |
| QQQ | F:weeks=246,trend=none,stop=2,tgt=2 | 225 | 0.430 | 105.637 | 48.179 | 0.478 | 102.961 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=None,tgt=None | 132 | 0.363 | 50.548 | 28.846 | 0.381 | 47.690 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=None,tgt=2 | 132 | 0.363 | 50.548 | 28.846 | 0.381 | 47.690 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=3,tgt=None | 132 | 0.215 | 28.503 | 36.953 | 0.232 | 27.957 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=3,tgt=2 | 132 | 0.215 | 28.503 | 36.953 | 0.232 | 27.957 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=2,tgt=None | 132 | 0.280 | 34.470 | 22.710 | 0.274 | 33.466 | 0.000 |
| QQQ | F:weeks=246,trend=sma200,stop=2,tgt=2 | 132 | 0.280 | 34.470 | 22.710 | 0.274 | 33.466 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=None,tgt=None | 334 | 0.676 | 211.600 | 35.635 | 0.626 | 202.513 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=None,tgt=2 | 334 | 0.676 | 211.600 | 35.635 | 0.626 | 202.513 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=3,tgt=None | 334 | 0.572 | 177.013 | 39.504 | 0.532 | 170.880 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=3,tgt=2 | 334 | 0.572 | 177.013 | 39.504 | 0.532 | 170.880 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=2,tgt=None | 334 | 0.554 | 164.366 | 40.919 | 0.502 | 161.080 | 0.000 |
| QQQ | F:weeks=0246,trend=none,stop=2,tgt=2 | 334 | 0.554 | 164.366 | 40.919 | 0.502 | 161.080 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=None,tgt=None | 195 | 0.453 | 74.182 | 29.819 | 0.386 | 71.276 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=None,tgt=2 | 195 | 0.453 | 74.182 | 29.819 | 0.386 | 71.276 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=3,tgt=None | 195 | 0.311 | 49.309 | 31.514 | 0.270 | 48.832 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=3,tgt=2 | 195 | 0.311 | 49.309 | 31.514 | 0.270 | 48.832 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=2,tgt=None | 195 | 0.381 | 56.925 | 23.683 | 0.307 | 56.008 | 0.000 |
| QQQ | F:weeks=0246,trend=sma200,stop=2,tgt=2 | 195 | 0.381 | 56.925 | 23.683 | 0.307 | 56.008 | 0.000 |
| QQQ | F:weeks=0246+odd,trend=none,stop=None,tgt=None | 609 | 0.714 | 288.277 | 52.656 | 0.472 | 202.513 | 72.904 |
| QQQ | F:weeks=0246+odd,trend=none,stop=None,tgt=2 | 609 | 0.718 | 289.473 | 52.656 | 0.473 | 202.513 | 73.650 |
| QQQ | F:weeks=0246+odd,trend=none,stop=3,tgt=None | 609 | 0.628 | 252.083 | 58.570 | 0.418 | 170.880 | 71.269 |
| QQQ | F:weeks=0246+odd,trend=none,stop=3,tgt=2 | 609 | 0.641 | 256.987 | 58.570 | 0.425 | 170.880 | 75.792 |
| QQQ | F:weeks=0246+odd,trend=none,stop=2,tgt=None | 609 | 0.648 | 252.397 | 50.733 | 0.423 | 161.080 | 84.513 |
| QQQ | F:weeks=0246+odd,trend=none,stop=2,tgt=2 | 609 | 0.652 | 253.592 | 50.733 | 0.424 | 161.080 | 85.259 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=None,tgt=None | 299 | 0.622 | 161.012 | 37.168 | 0.547 | 71.276 | 86.176 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=None,tgt=2 | 299 | 0.631 | 163.704 | 37.168 | 0.554 | 71.276 | 88.463 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=3,tgt=None | 299 | 0.524 | 134.012 | 39.213 | 0.464 | 48.832 | 83.821 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=3,tgt=2 | 299 | 0.524 | 134.012 | 39.213 | 0.464 | 48.832 | 83.821 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=2,tgt=None | 299 | 0.582 | 144.444 | 35.980 | 0.496 | 56.008 | 86.318 |
| QQQ | F:weeks=0246+odd,trend=sma200,stop=2,tgt=2 | 299 | 0.592 | 147.137 | 35.980 | 0.504 | 56.008 | 88.605 |
| QQQ | F:weeks=246+odd,trend=none,stop=None,tgt=None | 500 | 0.566 | 206.591 | 42.267 | 0.413 | 123.723 | 72.904 |
| QQQ | F:weeks=246+odd,trend=none,stop=None,tgt=2 | 500 | 0.570 | 207.786 | 42.267 | 0.415 | 123.723 | 73.650 |
| QQQ | F:weeks=246+odd,trend=none,stop=3,tgt=None | 500 | 0.496 | 179.994 | 48.181 | 0.365 | 101.170 | 71.269 |
| QQQ | F:weeks=246+odd,trend=none,stop=3,tgt=2 | 500 | 0.510 | 184.898 | 48.181 | 0.374 | 101.170 | 75.792 |
| QQQ | F:weeks=246+odd,trend=none,stop=2,tgt=None | 500 | 0.550 | 193.668 | 39.553 | 0.395 | 102.961 | 84.513 |
| QQQ | F:weeks=246+odd,trend=none,stop=2,tgt=2 | 500 | 0.554 | 194.863 | 39.553 | 0.396 | 102.961 | 85.259 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=None,tgt=None | 236 | 0.563 | 137.378 | 33.310 | 0.587 | 47.690 | 86.176 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=None,tgt=2 | 236 | 0.572 | 140.070 | 33.310 | 0.597 | 47.690 | 88.463 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=3,tgt=None | 236 | 0.470 | 113.206 | 35.354 | 0.494 | 27.957 | 83.821 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=3,tgt=2 | 236 | 0.470 | 113.206 | 35.354 | 0.494 | 27.957 | 83.821 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=2,tgt=None | 236 | 0.523 | 121.989 | 32.121 | 0.528 | 33.466 | 86.318 |
| QQQ | F:weeks=246+odd,trend=sma200,stop=2,tgt=2 | 236 | 0.533 | 124.681 | 32.121 | 0.537 | 33.466 | 88.605 |
| SPY | F:weeks=246,trend=none,stop=None,tgt=None | 310 | 0.459 | 101.509 | 34.705 | 0.339 | 99.024 | 0.000 |
| SPY | F:weeks=246,trend=none,stop=None,tgt=2 | 310 | 0.461 | 101.879 | 34.705 | 0.341 | 99.402 | 0.000 |
| SPY | F:weeks=246,trend=none,stop=3,tgt=None | 310 | 0.377 | 81.298 | 35.809 | 0.278 | 79.993 | 0.000 |
| SPY | F:weeks=246,trend=none,stop=3,tgt=2 | 310 | 0.377 | 81.298 | 35.809 | 0.278 | 79.993 | 0.000 |
| SPY | F:weeks=246,trend=none,stop=2,tgt=None | 310 | 0.346 | 72.023 | 30.790 | 0.249 | 70.885 | 0.000 |
| SPY | F:weeks=246,trend=none,stop=2,tgt=2 | 310 | 0.348 | 72.392 | 30.790 | 0.250 | 71.263 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=None,tgt=None | 201 | 0.321 | 40.883 | 18.939 | 0.218 | 39.866 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=None,tgt=2 | 201 | 0.321 | 40.883 | 18.939 | 0.218 | 39.866 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=3,tgt=None | 201 | 0.226 | 26.787 | 26.018 | 0.152 | 26.589 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=3,tgt=2 | 201 | 0.226 | 26.787 | 26.018 | 0.152 | 26.589 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=2,tgt=None | 201 | 0.168 | 19.394 | 31.318 | 0.116 | 19.235 | 0.000 |
| SPY | F:weeks=246,trend=sma200,stop=2,tgt=2 | 201 | 0.168 | 19.394 | 31.318 | 0.116 | 19.235 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=None,tgt=None | 461 | 0.681 | 185.049 | 24.822 | 0.412 | 180.891 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=None,tgt=2 | 461 | 0.682 | 185.293 | 24.822 | 0.413 | 181.141 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=3,tgt=None | 461 | 0.567 | 149.318 | 29.829 | 0.340 | 147.579 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=3,tgt=2 | 461 | 0.567 | 149.318 | 29.829 | 0.340 | 147.579 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=2,tgt=None | 461 | 0.526 | 134.107 | 29.353 | 0.308 | 132.852 | 0.000 |
| SPY | F:weeks=0246,trend=none,stop=2,tgt=2 | 461 | 0.527 | 134.351 | 29.353 | 0.309 | 133.102 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=None,tgt=None | 302 | 0.559 | 86.746 | 14.915 | 0.303 | 85.542 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=None,tgt=2 | 302 | 0.558 | 86.620 | 14.915 | 0.303 | 85.413 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=3,tgt=None | 302 | 0.491 | 72.602 | 16.046 | 0.259 | 72.228 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=3,tgt=2 | 302 | 0.491 | 72.602 | 16.046 | 0.259 | 72.228 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=2,tgt=None | 302 | 0.418 | 60.683 | 22.109 | 0.220 | 60.452 | 0.000 |
| SPY | F:weeks=0246,trend=sma200,stop=2,tgt=2 | 302 | 0.418 | 60.557 | 22.109 | 0.220 | 60.324 | 0.000 |
| SPY | F:weeks=0246+odd,trend=none,stop=None,tgt=None | 841 | 0.667 | 234.918 | 30.547 | 0.293 | 180.891 | 49.116 |
| SPY | F:weeks=0246+odd,trend=none,stop=None,tgt=2 | 841 | 0.666 | 234.627 | 30.547 | 0.293 | 181.141 | 48.539 |
| SPY | F:weeks=0246+odd,trend=none,stop=3,tgt=None | 841 | 0.578 | 199.580 | 32.486 | 0.254 | 147.579 | 49.552 |
| SPY | F:weeks=0246+odd,trend=none,stop=3,tgt=2 | 841 | 0.607 | 209.909 | 30.703 | 0.266 | 147.579 | 59.154 |
| SPY | F:weeks=0246+odd,trend=none,stop=2,tgt=None | 841 | 0.614 | 207.071 | 31.655 | 0.265 | 132.852 | 72.840 |
| SPY | F:weeks=0246+odd,trend=none,stop=2,tgt=2 | 841 | 0.612 | 206.779 | 31.655 | 0.264 | 133.102 | 72.263 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=None,tgt=None | 415 | 0.638 | 147.951 | 27.739 | 0.373 | 85.542 | 61.113 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=None,tgt=2 | 415 | 0.625 | 145.858 | 27.739 | 0.369 | 85.413 | 59.310 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=3,tgt=None | 415 | 0.588 | 133.336 | 28.535 | 0.340 | 72.228 | 60.625 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=3,tgt=2 | 415 | 0.599 | 136.376 | 28.535 | 0.347 | 72.228 | 63.351 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=2,tgt=None | 415 | 0.561 | 125.859 | 27.124 | 0.323 | 60.452 | 65.197 |
| SPY | F:weeks=0246+odd,trend=sma200,stop=2,tgt=2 | 415 | 0.548 | 123.766 | 27.124 | 0.318 | 60.324 | 63.393 |
| SPY | F:weeks=246+odd,trend=none,stop=None,tgt=None | 690 | 0.481 | 151.379 | 34.549 | 0.235 | 99.024 | 49.116 |
| SPY | F:weeks=246+odd,trend=none,stop=None,tgt=2 | 690 | 0.480 | 151.213 | 33.077 | 0.234 | 99.402 | 48.539 |
| SPY | F:weeks=246+odd,trend=none,stop=3,tgt=None | 690 | 0.424 | 131.560 | 40.680 | 0.208 | 79.993 | 49.552 |
| SPY | F:weeks=246+odd,trend=none,stop=3,tgt=2 | 690 | 0.456 | 141.889 | 38.703 | 0.222 | 79.993 | 59.154 |
| SPY | F:weeks=246+odd,trend=none,stop=2,tgt=None | 690 | 0.478 | 144.987 | 32.794 | 0.228 | 70.885 | 72.840 |
| SPY | F:weeks=246+odd,trend=none,stop=2,tgt=2 | 690 | 0.477 | 144.821 | 32.373 | 0.228 | 71.263 | 72.263 |
| SPY | F:weeks=246+odd,trend=sma200,stop=None,tgt=None | 314 | 0.477 | 102.088 | 25.692 | 0.342 | 39.866 | 61.113 |
| SPY | F:weeks=246+odd,trend=sma200,stop=None,tgt=2 | 314 | 0.464 | 100.120 | 25.692 | 0.336 | 39.866 | 59.310 |
| SPY | F:weeks=246+odd,trend=sma200,stop=3,tgt=None | 314 | 0.419 | 87.522 | 32.480 | 0.298 | 26.589 | 60.625 |
| SPY | F:weeks=246+odd,trend=sma200,stop=3,tgt=2 | 314 | 0.432 | 90.561 | 32.480 | 0.306 | 26.589 | 63.351 |
| SPY | F:weeks=246+odd,trend=sma200,stop=2,tgt=None | 314 | 0.409 | 84.570 | 32.187 | 0.289 | 19.235 | 65.197 |
| SPY | F:weeks=246+odd,trend=sma200,stop=2,tgt=2 | 314 | 0.397 | 82.602 | 32.187 | 0.283 | 19.235 | 63.393 |

