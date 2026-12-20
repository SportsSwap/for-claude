# Idea 16 - Opening gap: fade on stress days, go on calm days (results 2026-12-20, data to 31 Dec 2025)

**Versions:** 180 = 144 fade + 36 go. Stress = VXN opening print up 5%+ (X1; the Yahoo VXN open equalled the prior close on 27-43% of days
in 2012-2021, so the declared VIX-open fallback was used on those days; under 2% from 2023) or VXN above its 20-day 80th percentile (X2).
**FADE pick (gap >= 0.75 ATR, X2, enter 09:35, half-gap target, 1-gap stop, out by 12:00):** Sharpe 0.24 / -0.22 /
1.08 at real MNQ cost - DEAD at the first screen. 39 of 144 positive in p1. Slot-shuffle family-wise 0.82.
**GO pick (gap >= 0.25 ATR in the trend's direction on calm days, enter 09:45, stop the 09:30-09:45 extreme, 3R
target, else 16:00):** Sharpe 0.42 / 1.10 / -0.78 - passes the screen, fails p3. About $206 a year on 1 MNQ (2022
+$1,634, 2023 +$1,088, 2025 -$1,117); worst drop -$1,497. MES loses in every period (-0.61). The calm filter did not
beat random filters (placebo family-wise 0.33); without it the go rule had p3 0.06.
Slot shuffle: single 0.016, idea family-wise 0.17, all R6-T2 0.84.
**Fate:** fade DEAD; go NEAR-MISS (failed p3, S&P and luck). Script: candidate_go.pine. Hold: about 2.7 hours.
Needs automation (09:30-09:45 New York = 01:30 Sydney summer).
