# R6-T1b luck tests (family-wise over all 624 versions of ideas 6-12)

Statistic: Nasdaq p2+p3 (Oct 2021 - Dec 2025) Sharpe at real cost on the daily-bar simulator (noise exits run as their ma5 twins). Day-shuffle: every day from 1 Oct 2021 takes a random p2+p3 day's moves (Nasdaq, QQQ, IWM and the S&P IBS share the source date; implied vol stays on its date). Day-shift placebo: entry signals shifted 21, 26, 31, ... days (circular inside the lab window), same exits, real prices.

Shuffles: 1000; family max median 1.39, 95th percentile 1.98.
Placebo shifts: 626; family max median 1.58, 95th percentile 2.12.

| idea | real | shuffle_single_p | shuffle_fw_p | n_shuffles | null_median | null_p95 | placebo_real | placebo_single_p | placebo_fw_p | n_shifts | placebo_median | placebo_p95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vol_dip | 0.204 | 0.599 | 0.999 | 1000 | 0.338 | 1.275 | 0.204 | 0.737 | 1.000 | 626 | 0.548 | 1.416 |
| band_ibs | 0.872 | 0.160 | 0.955 | 1000 | 0.352 | 1.209 | 0.872 | 0.270 | 0.997 | 626 | 0.580 | 1.434 |
| mfi_guard | 0.872 | 0.188 | 0.955 | 1000 | 0.397 | 1.309 | 0.872 | 0.356 | 0.997 | 626 | 0.707 | 1.479 |
| vix_fix | 0.612 | 0.228 | 0.998 | 1000 | 0.254 | 1.068 | 0.612 | 0.236 | 1.000 | 626 | 0.267 | 1.125 |
| vote3 | 1.163 | 0.079 | 0.764 | 1000 | 0.450 | 1.269 | 1.163 | 0.116 | 0.922 | 626 | 0.610 | 1.393 |
| noise_wash | 0.675 | 0.214 | 0.994 | 1000 | 0.268 | 1.134 | 0.675 | 0.241 | 1.000 | 626 | 0.374 | 1.164 |
| month_flow | 0.862 | 0.141 | 0.962 | 1000 | 0.352 | 1.221 | 0.862 | 0.159 | 0.998 | 626 | 0.402 | 1.207 |
