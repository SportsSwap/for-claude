# mac_reversal: Yahoo daily gate 1993-2012

Generated 2026-12-15 by scripts/research_bots/round3/d2_flows/run_d2.py gate. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily bars to 2012-11-30, pnl in % of price, Sharpe from all days' mark-to-market pnl.

**Verdict: PASSES the Yahoo gate.** Versions positive on QQQ at 0.02%: 130 of 144; on SPY: 139 of 144.

## Main (paper) version

| market | cost_pct | trades | sharpe | sum_pct | dd_pct | avg_gross_pct | buys | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|---|
| QQQ | 0.020 | 915 | 0.593 | 257.042 | 66.247 | 0.287 | 457 | 153.817 | 90.271 |
| QQQ | 0.005 | 915 | 0.623 | 270.767 | 65.782 | 0.287 | 457 | 160.672 | 97.141 |
| SPY | 0.020 | 1309 | 0.415 | 161.274 | 49.140 | 0.137 | 654 | 147.703 | 5.821 |
| SPY | 0.005 | 1309 | 0.464 | 180.909 | 43.455 | 0.137 | 654 | 157.513 | 15.646 |
| ^NDX | 0.020 | 1295 | 0.471 | 281.861 | 118.725 | 0.220 | 647 | 258.739 | 0.601 |
| ^NDX | 0.005 | 1295 | 0.502 | 301.286 | 113.580 | 0.220 | 647 | 268.444 | 10.321 |
| ^GSPC | 0.020 | 1281 | 0.292 | 111.674 | 115.062 | 0.102 | 640 | 123.001 | -18.213 |
| ^GSPC | 0.005 | 1281 | 0.342 | 130.889 | 107.622 | 0.102 | 640 | 132.601 | -8.598 |

- QQQ: versions positive 130/144, median Sharpe 0.29, best 0.70 (M:k=1.0,dir=both,regime=none,H=1,stop=None)
- SPY: versions positive 139/144, median Sharpe 0.24, best 0.55 (M:k=1.0,dir=long,regime=none,H=1,stop=None)
- ^NDX: versions positive 131/144, median Sharpe 0.35, best 0.86 (M:k=1.0,dir=long,regime=none,H=1,stop=None)
- ^GSPC: versions positive 142/144, median Sharpe 0.27, best 0.51 (M:k=0.5,dir=long,regime=none,H=3,stop=None)

## Families (QQQ and SPY, 0.02%): median Sharpe and share of versions positive

| fam | market | versions | median_sharpe | positive |
|---|---|---|---|---|
| M | QQQ | 144 | 0.290 | 0.903 |
| M | SPY | 144 | 0.239 | 0.965 |

## All versions at 0.02% (QQQ and SPY)

| market | version | trades | sharpe | sum_pct | dd_pct | avg_gross_pct | buys_sum_pct | sells_sum_pct |
|---|---|---|---|---|---|---|---|---|
| QQQ | M:k=0.0,dir=both,regime=none,H=1,stop=None | 915 | 0.593 | 257.042 | 66.247 | 0.287 | 153.817 | 90.271 |
| QQQ | M:k=0.0,dir=both,regime=none,H=1,stop=3 | 915 | 0.363 | 147.970 | 63.961 | 0.183 | 51.101 | 98.047 |
| QQQ | M:k=0.0,dir=both,regime=none,H=1,stop=2 | 915 | 0.158 | 59.804 | 99.955 | 0.089 | -8.290 | 71.195 |
| QQQ | M:k=0.0,dir=both,regime=none,H=3,stop=None | 535 | 0.438 | 190.567 | 66.394 | 0.350 | 123.156 | 53.455 |
| QQQ | M:k=0.0,dir=both,regime=none,H=3,stop=3 | 535 | 0.335 | 131.132 | 70.303 | 0.260 | 57.261 | 71.286 |
| QQQ | M:k=0.0,dir=both,regime=none,H=3,stop=2 | 535 | 0.241 | 87.232 | 66.908 | 0.177 | 44.844 | 39.280 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=1,stop=None | 423 | 0.615 | 199.344 | 38.167 | 0.472 | 119.571 | 71.754 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=1,stop=3 | 423 | 0.426 | 130.189 | 37.853 | 0.332 | 58.361 | 73.651 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=1,stop=2 | 423 | 0.380 | 109.354 | 46.236 | 0.285 | 44.627 | 67.293 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=3,stop=None | 251 | 0.333 | 109.548 | 55.592 | 0.400 | 68.562 | 26.769 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=3,stop=3 | 251 | 0.120 | 35.958 | 68.045 | 0.162 | -14.717 | 50.405 |
| QQQ | M:k=0.0,dir=both,regime=rv_high,H=3,stop=2 | 251 | 0.184 | 51.725 | 59.769 | 0.225 | -2.783 | 54.178 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=1,stop=None | 444 | 0.696 | 235.324 | 28.861 | 0.524 | 108.124 | 115.686 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=1,stop=3 | 444 | 0.537 | 172.912 | 47.615 | 0.405 | 52.603 | 118.490 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=1,stop=2 | 444 | 0.342 | 103.311 | 38.247 | 0.253 | 4.444 | 98.795 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=3,stop=None | 269 | 0.204 | 71.530 | 54.253 | 0.262 | 50.406 | 14.593 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=3,stop=3 | 269 | 0.121 | 39.252 | 65.284 | 0.166 | 17.008 | 22.149 |
| QQQ | M:k=0.0,dir=both,regime=vix_high,H=3,stop=2 | 269 | 0.133 | 40.344 | 62.021 | 0.176 | 11.859 | 30.099 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=None | 777 | 0.493 | 197.521 | 66.247 | 0.265 | 85.599 | 104.674 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=3 | 777 | 0.299 | 114.003 | 60.775 | 0.170 | 16.041 | 100.121 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=2 | 777 | 0.125 | 44.544 | 84.316 | 0.079 | -23.473 | 69.694 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=None | 450 | 0.308 | 123.838 | 54.567 | 0.275 | 47.938 | 66.934 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=3 | 450 | 0.132 | 50.354 | 76.244 | 0.131 | -23.861 | 73.991 |
| QQQ | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=2 | 450 | -0.034 | -11.774 | 101.581 | 0.001 | -62.744 | 54.200 |
| QQQ | M:k=0.0,dir=long,regime=none,H=1,stop=None | 457 | 0.521 | 171.478 | 59.994 | 0.357 | 153.817 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=none,H=1,stop=3 | 457 | 0.178 | 53.831 | 122.999 | 0.132 | 51.101 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=none,H=1,stop=2 | 457 | -0.035 | -9.400 | 123.075 | 0.002 | -8.290 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=none,H=3,stop=None | 334 | 0.475 | 173.473 | 79.174 | 0.491 | 157.435 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=none,H=3,stop=3 | 334 | 0.358 | 113.616 | 76.894 | 0.346 | 108.884 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=none,H=3,stop=2 | 334 | 0.153 | 43.794 | 71.297 | 0.156 | 45.466 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=1,stop=None | 212 | 0.526 | 130.454 | 21.863 | 0.584 | 119.571 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=1,stop=3 | 212 | 0.260 | 58.927 | 51.963 | 0.295 | 58.361 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=1,stop=2 | 212 | 0.212 | 44.053 | 26.713 | 0.231 | 44.627 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=3,stop=None | 157 | 0.479 | 133.867 | 29.500 | 0.779 | 119.129 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=3,stop=3 | 157 | 0.194 | 48.058 | 63.219 | 0.311 | 45.694 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=rv_high,H=3,stop=2 | 157 | 0.169 | 38.329 | 41.636 | 0.261 | 37.883 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=1,stop=None | 242 | 0.454 | 121.253 | 32.386 | 0.467 | 108.124 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=1,stop=3 | 242 | 0.227 | 56.310 | 74.742 | 0.237 | 52.603 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=1,stop=2 | 242 | 0.023 | 5.161 | 49.703 | 0.038 | 4.444 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=3,stop=None | 183 | 0.550 | 167.081 | 34.251 | 0.856 | 153.021 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=3,stop=3 | 183 | 0.434 | 118.771 | 34.108 | 0.637 | 112.836 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=vix_high,H=3,stop=2 | 183 | 0.310 | 77.453 | 37.293 | 0.437 | 76.263 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=None | 388 | 0.320 | 97.532 | 59.994 | 0.241 | 85.599 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=3 | 388 | 0.061 | 17.305 | 106.910 | 0.061 | 16.041 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=2 | 388 | -0.092 | -24.109 | 100.311 | -0.040 | -23.473 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=None | 284 | 0.288 | 97.997 | 79.174 | 0.326 | 86.779 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=3 | 284 | 0.227 | 67.819 | 73.502 | 0.246 | 64.272 | 0.000 |
| QQQ | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=2 | 284 | 0.076 | 20.716 | 65.739 | 0.096 | 21.513 | 0.000 |
| QQQ | M:k=0.5,dir=both,regime=none,H=1,stop=None | 832 | 0.509 | 178.254 | 36.526 | 0.218 | 91.741 | 72.794 |
| QQQ | M:k=0.5,dir=both,regime=none,H=1,stop=3 | 832 | 0.465 | 159.857 | 36.526 | 0.200 | 66.715 | 83.134 |
| QQQ | M:k=0.5,dir=both,regime=none,H=1,stop=2 | 832 | -0.007 | -2.398 | 93.677 | 0.017 | -60.880 | 58.337 |
| QQQ | M:k=0.5,dir=both,regime=none,H=3,stop=None | 588 | 0.366 | 142.936 | 65.986 | 0.243 | 86.066 | 44.803 |
| QQQ | M:k=0.5,dir=both,regime=none,H=3,stop=3 | 588 | 0.315 | 119.148 | 71.257 | 0.210 | 57.448 | 54.037 |
| QQQ | M:k=0.5,dir=both,regime=none,H=3,stop=2 | 588 | 0.091 | 31.982 | 83.673 | 0.068 | -10.384 | 38.418 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=1,stop=None | 342 | 0.414 | 109.320 | 39.673 | 0.315 | 51.635 | 49.406 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=1,stop=3 | 342 | 0.382 | 97.722 | 39.008 | 0.288 | 40.025 | 51.665 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=1,stop=2 | 342 | 0.170 | 40.802 | 39.156 | 0.137 | -5.783 | 45.761 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=3,stop=None | 262 | 0.059 | 17.119 | 51.367 | 0.052 | 24.277 | -15.898 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=3,stop=3 | 262 | 0.003 | 0.743 | 62.282 | 0.006 | 8.757 | -12.544 |
| QQQ | M:k=0.5,dir=both,regime=rv_high,H=3,stop=2 | 262 | -0.197 | -50.989 | 87.910 | -0.175 | -29.522 | -21.655 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=1,stop=None | 365 | 0.471 | 131.200 | 23.508 | 0.354 | 47.574 | 74.164 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=1,stop=3 | 365 | 0.398 | 108.603 | 29.576 | 0.299 | 27.277 | 74.615 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=1,stop=2 | 365 | 0.057 | 14.582 | 40.890 | 0.057 | -37.532 | 51.011 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=3,stop=None | 272 | 0.472 | 148.704 | 34.317 | 0.525 | 68.593 | 68.776 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=3,stop=3 | 272 | 0.402 | 122.463 | 47.156 | 0.446 | 46.704 | 69.162 |
| QQQ | M:k=0.5,dir=both,regime=vix_high,H=3,stop=2 | 272 | 0.174 | 50.324 | 51.882 | 0.193 | -4.163 | 51.095 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=None | 696 | 0.422 | 136.559 | 39.837 | 0.202 | 56.518 | 70.078 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=3 | 696 | 0.354 | 113.571 | 41.751 | 0.172 | 36.214 | 69.587 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=2 | 696 | -0.092 | -27.765 | 93.677 | -0.020 | -69.513 | 41.920 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=None | 493 | 0.296 | 106.716 | 65.986 | 0.217 | 43.485 | 53.427 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=3 | 493 | 0.222 | 78.109 | 59.354 | 0.165 | 16.816 | 54.799 |
| QQQ | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=2 | 493 | 0.047 | 15.477 | 72.520 | 0.042 | -26.633 | 37.624 |
| QQQ | M:k=0.5,dir=long,regime=none,H=1,stop=None | 389 | 0.386 | 106.852 | 53.994 | 0.256 | 91.741 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=none,H=1,stop=3 | 389 | 0.291 | 78.841 | 53.994 | 0.192 | 66.715 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=none,H=1,stop=2 | 389 | -0.248 | -60.766 | 119.350 | -0.137 | -60.880 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=none,H=3,stop=None | 303 | 0.304 | 95.622 | 74.981 | 0.288 | 81.314 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=none,H=3,stop=3 | 303 | 0.198 | 59.449 | 80.530 | 0.187 | 50.633 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=none,H=3,stop=2 | 303 | -0.189 | -50.133 | 112.157 | -0.145 | -50.018 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=1,stop=None | 164 | 0.288 | 60.788 | 24.484 | 0.335 | 51.635 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=1,stop=3 | 164 | 0.233 | 47.024 | 20.964 | 0.264 | 40.025 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=1,stop=2 | 164 | -0.026 | -4.786 | 25.641 | -0.015 | -5.783 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=3,stop=None | 138 | 0.301 | 72.443 | 25.683 | 0.466 | 61.510 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=3,stop=3 | 138 | 0.219 | 49.540 | 38.283 | 0.329 | 42.664 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=rv_high,H=3,stop=2 | 138 | -0.007 | -1.433 | 39.396 | 0.001 | -2.639 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=1,stop=None | 211 | 0.253 | 58.498 | 29.899 | 0.245 | 47.574 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=1,stop=3 | 211 | 0.158 | 35.432 | 38.021 | 0.149 | 27.277 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=1,stop=2 | 211 | -0.179 | -36.771 | 54.214 | -0.158 | -37.532 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=3,stop=None | 170 | 0.337 | 89.528 | 34.578 | 0.470 | 76.485 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=3,stop=3 | 170 | 0.244 | 62.004 | 42.701 | 0.335 | 53.472 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=vix_high,H=3,stop=2 | 170 | -0.093 | -21.659 | 69.295 | -0.111 | -22.321 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=None | 330 | 0.267 | 68.683 | 53.994 | 0.191 | 56.518 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=3 | 330 | 0.181 | 46.163 | 53.994 | 0.130 | 36.214 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=2 | 330 | -0.297 | -69.732 | 119.203 | -0.191 | -69.513 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=None | 258 | 0.165 | 48.571 | 74.981 | 0.162 | 36.567 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=3 | 258 | 0.053 | 15.007 | 80.530 | 0.050 | 7.836 | 0.000 |
| QQQ | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=2 | 258 | -0.238 | -60.256 | 111.256 | -0.215 | -60.619 | 0.000 |
| QQQ | M:k=1.0,dir=both,regime=none,H=1,stop=None | 577 | 0.698 | 177.341 | 31.818 | 0.313 | 125.993 | 42.880 |
| QQQ | M:k=1.0,dir=both,regime=none,H=1,stop=3 | 577 | 0.618 | 153.826 | 33.837 | 0.277 | 101.667 | 46.465 |
| QQQ | M:k=1.0,dir=both,regime=none,H=1,stop=2 | 577 | 0.437 | 106.294 | 31.589 | 0.198 | 59.231 | 43.532 |
| QQQ | M:k=1.0,dir=both,regime=none,H=3,stop=None | 465 | 0.406 | 130.171 | 40.154 | 0.275 | 69.971 | 48.730 |
| QQQ | M:k=1.0,dir=both,regime=none,H=3,stop=3 | 465 | 0.343 | 106.557 | 44.488 | 0.229 | 49.758 | 47.637 |
| QQQ | M:k=1.0,dir=both,regime=none,H=3,stop=2 | 465 | 0.240 | 71.193 | 45.811 | 0.162 | 11.470 | 54.493 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=1,stop=None | 236 | 0.634 | 123.552 | 16.359 | 0.522 | 100.206 | 18.363 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=1,stop=3 | 236 | 0.517 | 97.281 | 24.479 | 0.422 | 75.840 | 19.039 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=1,stop=2 | 236 | 0.473 | 87.348 | 30.071 | 0.380 | 67.056 | 17.888 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=3,stop=None | 192 | 0.196 | 47.219 | 50.003 | 0.231 | 30.209 | 10.214 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=3,stop=3 | 192 | 0.148 | 33.955 | 50.159 | 0.169 | 19.222 | 9.429 |
| QQQ | M:k=1.0,dir=both,regime=rv_high,H=3,stop=2 | 192 | 0.074 | 16.285 | 46.253 | 0.092 | 1.411 | 12.393 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=1,stop=None | 257 | 0.681 | 137.951 | 15.656 | 0.532 | 87.513 | 44.087 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=1,stop=3 | 257 | 0.565 | 111.022 | 15.666 | 0.437 | 63.147 | 44.087 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=1,stop=2 | 257 | 0.382 | 75.227 | 23.168 | 0.300 | 34.440 | 37.627 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=3,stop=None | 211 | 0.383 | 100.644 | 34.158 | 0.451 | 23.931 | 66.942 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=3,stop=3 | 211 | 0.309 | 78.201 | 33.982 | 0.356 | 3.678 | 67.269 |
| QQQ | M:k=1.0,dir=both,regime=vix_high,H=3,stop=2 | 211 | 0.267 | 64.509 | 37.025 | 0.302 | -8.263 | 67.669 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=None | 462 | 0.602 | 139.410 | 37.037 | 0.309 | 101.121 | 32.320 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=3 | 462 | 0.549 | 124.975 | 33.550 | 0.282 | 85.532 | 35.676 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=2 | 462 | 0.392 | 89.812 | 32.941 | 0.208 | 58.074 | 28.561 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=None | 379 | 0.345 | 101.289 | 41.132 | 0.262 | 48.573 | 43.008 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=3 | 379 | 0.318 | 91.509 | 40.213 | 0.240 | 40.283 | 42.971 |
| QQQ | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=2 | 379 | 0.219 | 60.420 | 45.811 | 0.167 | 10.627 | 44.907 |
| QQQ | M:k=1.0,dir=long,regime=none,H=1,stop=None | 271 | 0.638 | 135.683 | 22.663 | 0.485 | 125.993 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=none,H=1,stop=3 | 271 | 0.526 | 108.787 | 22.663 | 0.395 | 101.667 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=none,H=1,stop=2 | 271 | 0.318 | 63.830 | 30.168 | 0.239 | 59.231 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=none,H=3,stop=None | 228 | 0.320 | 83.832 | 46.154 | 0.333 | 71.461 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=none,H=3,stop=3 | 228 | 0.242 | 61.105 | 45.811 | 0.245 | 51.248 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=none,H=3,stop=2 | 228 | 0.016 | 3.833 | 76.491 | 0.015 | -1.169 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=1,stop=None | 117 | 0.630 | 106.211 | 15.656 | 0.876 | 100.206 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=1,stop=3 | 117 | 0.492 | 79.282 | 15.282 | 0.668 | 75.840 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=1,stop=2 | 117 | 0.445 | 70.159 | 21.816 | 0.593 | 67.056 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=3,stop=None | 97 | 0.240 | 49.358 | 29.968 | 0.446 | 41.295 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=3,stop=3 | 97 | 0.192 | 36.808 | 27.020 | 0.332 | 30.308 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=rv_high,H=3,stop=2 | 97 | 0.092 | 16.734 | 26.884 | 0.155 | 13.089 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=1,stop=None | 160 | 0.525 | 94.596 | 18.043 | 0.567 | 87.513 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=1,stop=3 | 160 | 0.391 | 67.667 | 18.043 | 0.415 | 63.147 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=1,stop=2 | 160 | 0.217 | 37.827 | 29.065 | 0.235 | 34.440 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=3,stop=None | 131 | 0.173 | 39.188 | 39.003 | 0.248 | 29.817 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=3,stop=3 | 131 | 0.076 | 16.429 | 35.481 | 0.093 | 9.565 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=vix_high,H=3,stop=2 | 131 | 0.014 | 2.838 | 46.628 | 0.006 | -1.785 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=None | 224 | 0.553 | 108.279 | 22.663 | 0.471 | 101.121 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=3 | 224 | 0.475 | 90.703 | 24.416 | 0.402 | 85.532 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=2 | 224 | 0.321 | 62.173 | 27.760 | 0.279 | 58.074 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=None | 191 | 0.275 | 66.742 | 46.154 | 0.317 | 56.716 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=3 | 191 | 0.241 | 57.030 | 45.811 | 0.274 | 48.426 | 0.000 |
| QQQ | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=2 | 191 | 0.110 | 24.550 | 72.954 | 0.121 | 19.362 | 0.000 |
| SPY | M:k=0.0,dir=both,regime=none,H=1,stop=None | 1309 | 0.415 | 161.274 | 49.140 | 0.137 | 147.703 | 5.821 |
| SPY | M:k=0.0,dir=both,regime=none,H=1,stop=3 | 1309 | 0.188 | 67.263 | 97.847 | 0.071 | 72.885 | -6.464 |
| SPY | M:k=0.0,dir=both,regime=none,H=1,stop=2 | 1309 | 0.021 | 7.102 | 106.492 | 0.026 | 24.332 | -16.328 |
| SPY | M:k=0.0,dir=both,regime=none,H=3,stop=None | 773 | 0.465 | 181.273 | 52.211 | 0.247 | 159.899 | 15.837 |
| SPY | M:k=0.0,dir=both,regime=none,H=3,stop=3 | 773 | 0.376 | 132.276 | 49.330 | 0.189 | 135.021 | -4.284 |
| SPY | M:k=0.0,dir=both,regime=none,H=3,stop=2 | 773 | 0.292 | 94.509 | 45.521 | 0.141 | 99.450 | -5.607 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=1,stop=None | 674 | 0.311 | 102.778 | 53.311 | 0.163 | 96.825 | -0.131 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=1,stop=3 | 674 | 0.143 | 43.615 | 63.254 | 0.084 | 48.129 | -5.052 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=1,stop=2 | 674 | 0.019 | 5.488 | 54.494 | 0.030 | 16.350 | -9.846 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=3,stop=None | 425 | 0.051 | 17.169 | 84.733 | 0.048 | 54.517 | -42.474 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=3,stop=3 | 425 | -0.139 | -41.711 | 93.670 | -0.074 | 7.469 | -47.583 |
| SPY | M:k=0.0,dir=both,regime=rv_high,H=3,stop=2 | 425 | -0.163 | -44.835 | 82.654 | -0.081 | -2.433 | -40.473 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=1,stop=None | 736 | 0.451 | 150.648 | 34.811 | 0.215 | 118.784 | 24.508 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=1,stop=3 | 736 | 0.253 | 77.253 | 46.198 | 0.125 | 51.784 | 25.223 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=1,stop=2 | 736 | 0.101 | 28.500 | 47.490 | 0.060 | 20.289 | 9.123 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=3,stop=None | 470 | 0.197 | 67.285 | 44.770 | 0.150 | 89.312 | -28.242 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=3,stop=3 | 470 | 0.053 | 16.378 | 67.799 | 0.055 | 42.353 | -25.726 |
| SPY | M:k=0.0,dir=both,regime=vix_high,H=3,stop=2 | 470 | 0.037 | 10.540 | 63.509 | 0.046 | 25.926 | -13.679 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=None | 1232 | 0.223 | 83.276 | 88.129 | 0.086 | 85.891 | -4.327 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=3 | 1232 | 0.106 | 37.200 | 117.729 | 0.050 | 48.548 | -11.676 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=1,stop=2 | 1232 | 0.006 | 1.954 | 109.755 | 0.022 | 19.261 | -16.378 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=None | 726 | 0.284 | 107.425 | 36.743 | 0.168 | 111.820 | -4.505 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=3 | 726 | 0.281 | 97.878 | 49.942 | 0.155 | 102.228 | -4.572 |
| SPY | M:k=0.0,dir=both,regime=mac_neg,H=3,stop=2 | 726 | 0.047 | 15.042 | 60.094 | 0.042 | 53.460 | -37.308 |
| SPY | M:k=0.0,dir=long,regime=none,H=1,stop=None | 654 | 0.521 | 158.179 | 39.295 | 0.246 | 147.703 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=none,H=1,stop=3 | 654 | 0.285 | 75.742 | 52.537 | 0.131 | 72.885 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=none,H=1,stop=2 | 654 | 0.102 | 24.742 | 49.575 | 0.057 | 24.332 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=none,H=3,stop=None | 495 | 0.524 | 173.134 | 31.472 | 0.345 | 160.982 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=none,H=3,stop=3 | 495 | 0.313 | 86.621 | 38.493 | 0.190 | 84.151 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=none,H=3,stop=2 | 495 | 0.156 | 39.119 | 46.275 | 0.099 | 38.959 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=1,stop=None | 332 | 0.399 | 104.841 | 31.937 | 0.312 | 96.825 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=1,stop=3 | 332 | 0.216 | 50.211 | 40.629 | 0.165 | 48.129 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=1,stop=2 | 332 | 0.077 | 16.474 | 41.133 | 0.069 | 16.350 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=3,stop=None | 267 | 0.329 | 94.134 | 29.986 | 0.337 | 84.692 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=3,stop=3 | 267 | 0.156 | 38.102 | 35.418 | 0.154 | 35.897 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=rv_high,H=3,stop=2 | 267 | 0.025 | 5.567 | 49.722 | 0.040 | 5.285 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=1,stop=None | 395 | 0.467 | 127.892 | 26.478 | 0.321 | 118.784 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=1,stop=3 | 395 | 0.225 | 53.711 | 36.788 | 0.151 | 51.784 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=1,stop=2 | 395 | 0.095 | 20.349 | 42.570 | 0.071 | 20.289 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=3,stop=None | 309 | 0.483 | 143.916 | 26.478 | 0.450 | 132.869 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=3,stop=3 | 309 | 0.257 | 65.300 | 29.210 | 0.222 | 62.559 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=vix_high,H=3,stop=2 | 309 | 0.094 | 21.372 | 48.940 | 0.088 | 20.949 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=None | 619 | 0.313 | 89.691 | 56.565 | 0.159 | 85.891 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=3 | 619 | 0.193 | 50.445 | 60.710 | 0.098 | 48.548 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=1,stop=2 | 619 | 0.081 | 19.357 | 55.364 | 0.051 | 19.261 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=None | 467 | 0.444 | 140.429 | 39.359 | 0.308 | 134.333 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=3 | 467 | 0.348 | 96.632 | 39.083 | 0.222 | 94.399 | 0.000 |
| SPY | M:k=0.0,dir=long,regime=mac_neg,H=3,stop=2 | 467 | 0.204 | 51.745 | 40.169 | 0.131 | 51.669 | 0.000 |
| SPY | M:k=0.5,dir=both,regime=none,H=1,stop=None | 1187 | 0.404 | 125.437 | 27.345 | 0.120 | 120.910 | -1.745 |
| SPY | M:k=0.5,dir=both,regime=none,H=1,stop=3 | 1187 | 0.213 | 61.742 | 39.156 | 0.071 | 64.153 | -3.430 |
| SPY | M:k=0.5,dir=both,regime=none,H=1,stop=2 | 1187 | 0.117 | 32.527 | 52.651 | 0.047 | 47.930 | -16.475 |
| SPY | M:k=0.5,dir=both,regime=none,H=3,stop=None | 867 | 0.373 | 132.639 | 40.030 | 0.167 | 132.343 | -5.133 |
| SPY | M:k=0.5,dir=both,regime=none,H=3,stop=3 | 867 | 0.227 | 73.483 | 42.016 | 0.104 | 84.629 | -12.056 |
| SPY | M:k=0.5,dir=both,regime=none,H=3,stop=2 | 867 | 0.195 | 58.995 | 42.475 | 0.089 | 72.180 | -12.407 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=1,stop=None | 598 | 0.300 | 79.673 | 35.051 | 0.146 | 80.368 | -4.990 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=1,stop=3 | 598 | 0.167 | 41.127 | 37.398 | 0.088 | 51.080 | -10.708 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=1,stop=2 | 598 | 0.064 | 15.345 | 54.537 | 0.044 | 36.341 | -21.829 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=3,stop=None | 455 | 0.231 | 70.930 | 40.852 | 0.167 | 76.727 | -9.848 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=3,stop=3 | 455 | 0.088 | 24.695 | 38.493 | 0.074 | 37.486 | -13.142 |
| SPY | M:k=0.5,dir=both,regime=rv_high,H=3,stop=2 | 455 | 0.022 | 5.858 | 41.540 | 0.035 | 26.863 | -20.096 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=1,stop=None | 619 | 0.333 | 90.952 | 29.792 | 0.157 | 97.993 | -13.156 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=1,stop=3 | 619 | 0.148 | 37.412 | 31.640 | 0.079 | 48.191 | -11.870 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=1,stop=2 | 619 | 0.067 | 16.369 | 40.568 | 0.045 | 30.317 | -14.811 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=3,stop=None | 463 | 0.391 | 122.919 | 30.785 | 0.274 | 114.970 | 2.828 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=3,stop=3 | 463 | 0.229 | 65.210 | 35.210 | 0.159 | 68.445 | -4.183 |
| SPY | M:k=0.5,dir=both,regime=vix_high,H=3,stop=2 | 463 | 0.164 | 43.683 | 36.509 | 0.116 | 47.301 | -2.847 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=None | 1115 | 0.182 | 53.559 | 51.665 | 0.067 | 63.344 | -11.370 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=3 | 1115 | 0.107 | 30.432 | 56.213 | 0.046 | 39.609 | -10.167 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=1,stop=2 | 1115 | 0.057 | 15.561 | 63.943 | 0.033 | 30.364 | -15.880 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=None | 814 | 0.261 | 89.128 | 41.296 | 0.128 | 99.968 | -11.929 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=3 | 814 | 0.168 | 54.154 | 48.742 | 0.085 | 70.341 | -17.312 |
| SPY | M:k=0.5,dir=both,regime=mac_neg,H=3,stop=2 | 814 | 0.140 | 42.272 | 60.246 | 0.073 | 54.880 | -11.869 |
| SPY | M:k=0.5,dir=long,regime=none,H=1,stop=None | 543 | 0.517 | 128.036 | 24.608 | 0.243 | 120.910 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=none,H=1,stop=3 | 543 | 0.296 | 65.852 | 28.745 | 0.138 | 64.153 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=none,H=1,stop=2 | 543 | 0.236 | 49.265 | 36.578 | 0.108 | 47.930 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=none,H=3,stop=None | 435 | 0.487 | 142.586 | 34.630 | 0.329 | 134.433 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=none,H=3,stop=3 | 435 | 0.366 | 92.993 | 29.927 | 0.227 | 89.901 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=none,H=3,stop=2 | 435 | 0.343 | 79.200 | 35.190 | 0.199 | 77.730 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=1,stop=None | 271 | 0.400 | 85.591 | 23.608 | 0.317 | 80.368 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=1,stop=3 | 271 | 0.276 | 52.475 | 23.944 | 0.208 | 51.080 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=1,stop=2 | 271 | 0.207 | 37.417 | 32.065 | 0.154 | 36.341 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=3,stop=None | 220 | 0.325 | 83.476 | 37.914 | 0.370 | 76.922 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=3,stop=3 | 220 | 0.184 | 41.432 | 33.083 | 0.197 | 39.030 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=rv_high,H=3,stop=2 | 220 | 0.169 | 34.493 | 37.129 | 0.172 | 33.472 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=1,stop=None | 342 | 0.456 | 104.496 | 22.851 | 0.307 | 97.993 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=1,stop=3 | 342 | 0.244 | 49.709 | 23.944 | 0.161 | 48.191 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=1,stop=2 | 342 | 0.165 | 31.503 | 29.609 | 0.109 | 30.317 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=3,stop=None | 279 | 0.457 | 122.919 | 30.336 | 0.433 | 115.109 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=3,stop=3 | 279 | 0.284 | 66.682 | 30.539 | 0.249 | 63.922 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=vix_high,H=3,stop=2 | 279 | 0.241 | 51.456 | 36.518 | 0.200 | 50.282 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=None | 509 | 0.286 | 65.426 | 42.989 | 0.144 | 63.344 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=3 | 509 | 0.188 | 41.025 | 45.366 | 0.098 | 39.609 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=1,stop=2 | 509 | 0.155 | 31.624 | 50.932 | 0.080 | 30.364 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=None | 408 | 0.422 | 116.022 | 39.149 | 0.296 | 112.740 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=3 | 408 | 0.346 | 87.108 | 34.446 | 0.227 | 84.343 | 0.000 |
| SPY | M:k=0.5,dir=long,regime=mac_neg,H=3,stop=2 | 408 | 0.328 | 74.894 | 39.274 | 0.201 | 73.697 | 0.000 |
| SPY | M:k=1.0,dir=both,regime=none,H=1,stop=None | 830 | 0.439 | 100.963 | 30.291 | 0.136 | 102.932 | -6.934 |
| SPY | M:k=1.0,dir=both,regime=none,H=1,stop=3 | 830 | 0.198 | 41.610 | 23.684 | 0.071 | 50.158 | -7.980 |
| SPY | M:k=1.0,dir=both,regime=none,H=1,stop=2 | 830 | 0.290 | 58.097 | 22.609 | 0.089 | 64.424 | -7.143 |
| SPY | M:k=1.0,dir=both,regime=none,H=3,stop=None | 679 | 0.534 | 153.336 | 29.022 | 0.235 | 124.134 | 21.922 |
| SPY | M:k=1.0,dir=both,regime=none,H=3,stop=3 | 679 | 0.294 | 78.615 | 36.206 | 0.134 | 54.018 | 23.614 |
| SPY | M:k=1.0,dir=both,regime=none,H=3,stop=2 | 679 | 0.401 | 101.622 | 22.306 | 0.167 | 71.266 | 28.454 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=1,stop=None | 417 | 0.453 | 92.037 | 27.749 | 0.232 | 75.990 | 12.259 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=1,stop=3 | 417 | 0.233 | 42.441 | 21.101 | 0.125 | 32.399 | 11.192 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=1,stop=2 | 417 | 0.351 | 60.805 | 18.206 | 0.165 | 48.813 | 11.708 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=3,stop=None | 332 | 0.273 | 68.662 | 35.415 | 0.207 | 56.384 | 5.707 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=3,stop=3 | 332 | -0.023 | -5.321 | 43.904 | 0.003 | -13.696 | 8.148 |
| SPY | M:k=1.0,dir=both,regime=rv_high,H=3,stop=2 | 332 | 0.048 | 10.291 | 34.326 | 0.047 | -1.193 | 10.175 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=1,stop=None | 421 | 0.539 | 112.823 | 22.524 | 0.277 | 88.686 | 19.601 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=1,stop=3 | 421 | 0.286 | 53.927 | 25.788 | 0.150 | 36.160 | 18.711 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=1,stop=2 | 421 | 0.428 | 76.050 | 14.852 | 0.199 | 54.696 | 20.852 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=3,stop=None | 340 | 0.406 | 105.587 | 28.599 | 0.309 | 81.432 | 16.987 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=3,stop=3 | 340 | 0.166 | 39.759 | 33.519 | 0.134 | 19.321 | 19.462 |
| SPY | M:k=1.0,dir=both,regime=vix_high,H=3,stop=2 | 340 | 0.244 | 55.260 | 23.604 | 0.178 | 27.279 | 26.413 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=None | 761 | 0.173 | 36.321 | 32.924 | 0.066 | 47.880 | -13.014 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=3 | 761 | 0.065 | 13.445 | 36.476 | 0.038 | 27.028 | -13.328 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=1,stop=2 | 761 | 0.206 | 40.055 | 28.847 | 0.071 | 47.986 | -8.796 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=None | 625 | 0.296 | 81.694 | 35.699 | 0.140 | 67.156 | 7.984 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=3 | 625 | 0.125 | 32.563 | 39.949 | 0.069 | 20.129 | 10.616 |
| SPY | M:k=1.0,dir=both,regime=mac_neg,H=3,stop=2 | 625 | 0.233 | 57.554 | 35.069 | 0.108 | 39.532 | 15.404 |
| SPY | M:k=1.0,dir=long,regime=none,H=1,stop=None | 381 | 0.548 | 108.302 | 18.225 | 0.290 | 102.932 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=none,H=1,stop=3 | 381 | 0.286 | 49.976 | 23.453 | 0.152 | 50.158 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=none,H=1,stop=2 | 381 | 0.403 | 65.635 | 17.527 | 0.189 | 64.424 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=none,H=3,stop=None | 312 | 0.501 | 119.234 | 24.991 | 0.377 | 111.476 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=none,H=3,stop=3 | 312 | 0.189 | 40.734 | 48.436 | 0.146 | 39.335 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=none,H=3,stop=2 | 312 | 0.315 | 63.726 | 38.135 | 0.216 | 61.149 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=1,stop=None | 196 | 0.453 | 80.401 | 16.960 | 0.408 | 75.990 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=1,stop=3 | 196 | 0.208 | 31.848 | 21.896 | 0.185 | 32.399 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=1,stop=2 | 196 | 0.347 | 49.666 | 14.628 | 0.269 | 48.813 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=3,stop=None | 155 | 0.259 | 54.898 | 25.597 | 0.327 | 47.586 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=3,stop=3 | 155 | -0.113 | -21.377 | 46.286 | -0.125 | -22.494 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=rv_high,H=3,stop=2 | 155 | -0.044 | -7.768 | 37.194 | -0.044 | -9.991 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=1,stop=None | 253 | 0.499 | 93.685 | 16.746 | 0.371 | 88.686 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=1,stop=3 | 253 | 0.217 | 35.663 | 25.370 | 0.163 | 36.160 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=1,stop=2 | 253 | 0.367 | 55.683 | 14.628 | 0.236 | 54.696 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=3,stop=None | 202 | 0.350 | 78.879 | 23.219 | 0.374 | 71.463 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=3,stop=3 | 202 | 0.043 | 8.621 | 37.439 | 0.056 | 7.327 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=vix_high,H=3,stop=2 | 202 | 0.136 | 25.701 | 25.959 | 0.136 | 23.340 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=None | 348 | 0.283 | 49.441 | 24.846 | 0.158 | 47.880 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=3 | 348 | 0.159 | 26.879 | 34.241 | 0.098 | 27.028 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=1,stop=2 | 348 | 0.312 | 49.073 | 30.089 | 0.158 | 47.986 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=None | 285 | 0.293 | 66.597 | 35.974 | 0.231 | 60.227 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=3 | 285 | 0.061 | 12.767 | 53.492 | 0.059 | 11.175 | 0.000 |
| SPY | M:k=1.0,dir=long,regime=mac_neg,H=3,stop=2 | 285 | 0.186 | 36.723 | 45.467 | 0.140 | 34.085 | 0.000 |

