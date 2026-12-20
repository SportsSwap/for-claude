# R6-T1b random-walk check

All 624 versions on 20 driftless random-walk paths of 6,000 daily bars (random volume, implied vol, IWM and S&P IBS). No edge may appear: median Sharpe near 0, average t near 0. Single paths swing with how far that path happened to rise or fall (these rules are long only), so only the average over many paths means anything.

| idea | versions | median_sharpe | mean_t | share_abs_t_over_3 |
|---|---|---|---|---|
| band_ibs | 192 | -0.021 | 0.013 | 0.015 |
| mfi_guard | 72 | 0.084 | 0.152 | 0.000 |
| month_flow | 24 | -0.003 | -0.002 | 0.000 |
| noise_wash | 48 | -0.053 | -0.039 | 0.017 |
| vix_fix | 48 | 0.027 | 0.094 | 0.011 |
| vol_dip | 216 | 0.000 | 0.076 | 0.019 |
| vote3 | 24 | -0.023 | -0.037 | 0.008 |

All versions: median Sharpe 0.000, share with |t| > 3: 1.378%.
