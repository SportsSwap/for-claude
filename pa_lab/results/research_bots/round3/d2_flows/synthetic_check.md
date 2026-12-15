# R3-D2 simulator check on RANDOM-WALK data (no edge may appear)

Generated 2026-12-15 by run_d2.py synthetic. Driftless daily bars on NYSE days 1995-2012 (20 series per idea; bonds and VIX also random walks), every declared version, GROSS of costs. Pooled t = mean gross % per trade / its standard error over all trades of a version in all series.

## pension_rebalance: 186 versions, mean gross % per trade +0.0134 (min -0.0544, max +0.2540); pooled t: mean +0.12, |t| > 2 in 0 of 186 (about 9 expected by chance), max |t| 1.93

## fomc_cycle: 48 versions, mean gross % per trade -0.0292 (min -0.0651, max +0.0165); pooled t: mean -1.01, |t| > 2 in 4 of 48 (about 2 expected by chance), max |t| 2.77

## mac_reversal: 144 versions, mean gross % per trade -0.0019 (min -0.0628, max +0.0688); pooled t: mean -0.16, |t| > 2 in 2 of 144 (about 7 expected by chance), max |t| 2.22

## Minute engine (1-minute random-walk bars, 10 series x 300 days, ideas 10 and 11): versions WITH stops/targets 17918 trades, mean gross +0.0626% per trade; the same ideas' no-stop versions 6673 trades, +0.0710% (path drift is shared; stops/targets must not add an edge: difference -0.0084%)

