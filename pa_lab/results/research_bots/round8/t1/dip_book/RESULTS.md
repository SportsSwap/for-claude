# dip_book - Four-market dip-limit book, sized by stretch: RESULTS (R8-T1, 2026-12-23)

**Status: DEAD at the old-years gate (no stage 2, no script).** See ../GATE.md and gate.csv.

The declared main version (every weak close, 1 contract, limit 0.25 x ATR below the close, target at the prior close,
all four markets) lost on every leg on Yahoo daily data. 8 of 24 book versions were positive at 0.02%. The new legs
are the problem: a resting dip limit after a weak close lost on gold (GC=F 2008-2012) and the ASX 200 (^AXJO
2001-2012) in all ungated modes and with both exits (e.g. k 0.25, exit at the close: gold Sharpe -1.16 on 152 trades,
ASX -2.11 on 444 trades). Only the VIX/GVZ-gated, deeper limit was about flat there (19-39 trades). So the weak-close
dip bounce that pays on the Nasdaq does not carry to gold or the ASX day session in these years - the scout's "how it
could fail" (gold trends; ASX dips are US dips seen later) fits. The US-only leg is the round-7 dip-limit rule,
already on the testing page as a near-miss.
Gold/ASX Dukascopy minutes were not needed (the idea died before stage 2). 48 gate rows logged in TRIALS.csv.
