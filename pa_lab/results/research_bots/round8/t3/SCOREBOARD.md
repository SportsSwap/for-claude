# R8-T3 scoreboard - the ASX 200 in the Sydney day (SHORTLIST items 12-15), 2026-12-24

Data: Dukascopy AUSIDXAUD (ASX 200 CFD) minutes Jan 2013 - Dec 2025 (+ ES/NQ minutes, Yahoo ^AXJO/^AXVI/^VIX).
Thin-data rule: days whose needed window is < 80% full are skipped (2013-2017 lose many days; 2015 most).
Main cost SPI 200 AP: A$25/pt, 2.24 pts a round trip; mini SPI A$5/pt, 3.2 pts. Strict fills pick; TradingView way
reported (identical for every pick here: no pick uses a limit or target). 230 versions logged in TRIALS.csv (r8t3).

| # | idea | versions | p1 pick | AP Sharpe p1 / p2 / p3 (strict = TV way) | A$ a year on 1 AP (a trade) | hold | fate |
|---|---|---|---|---|---|---|---|
| 12 | ASX after the US night (D3 relay + G3 bad night + S4 gap fade + mirrors) | 175 | D3: weak ES close + gap-down >= 0.25 ATR, buy 10:10, stop 1 ATR, out 16:25 | 0.52 / -1.54 / 1.25 | +1,117 (+47); mini +109 | ~6 h | FAILED p2 (passed the first screen). Gain = ES moving in Sydney hours + 3 trades in 2020; luck p 0.999 |
| 13 | ASX close flush, one night, MES hedge | 27 | IBS < 0.25 + down, hedged, out 16:25 next day | 0.09 / 0.06 / 0.27 | +392 (+12); mini -77 | ~24 h | DEAD (first screen) |
| 14 | ASX noise area (D7) + early bird (G5) | 22 | D7 1.5 band, 14 days, with gap, out 16:25 | -0.29 / -0.46 / -1.79 | -2,618 (-30) | ~1 h | DEAD (first screen); early bird also dead (-0.69 p1, no gross edge) |
| 15a | Index event day short 15:10 -> 16:12 | 2 | 15:10 entry | 0.55 / 0.38 / -0.16 | +634 (+86); mini +91 | 1 h | FAILED p3, too few trades (7 a year); event days beat other Fridays (placebo p 0.002) |
| 15b | End of financial year long | 4 | buy last June day, sell 5th July day | 0.78 / -0.09 / 0.84 (12 trades) | - | 2 weeks | DEAD at the 1993-2012 ^AXJO gate |

Survivors: none. "Passed all but the luck test": none.
Best near-miss: 15a (index event-day short) - small, real-looking difference vs other days, but lost in p3 and has
only ~7 trades a year; costs and bad fills eat most of it.

candidate.pine (passed the first screen only; both labelled FAILED):
1. i15_asx_calendar/candidate.pine - FAILED p3 (best near-miss)
2. i12_asx_after_us_night/candidate.pine - FAILED p2

Lessons: the SPI's cost (2.24-3.2 points) is larger than the ASX's intraday moves (noise area ~1 point a trade
before costs, early bird ~0); the US-to-ASX hand-over trades are mostly the US futures moving in Sydney hours.
