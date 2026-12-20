# Dip reclaim buy-stop - results (tester R6-T1a, 2026-12-20)

Rules: DECLARATION.md, ../COMMON_RULES.md. Details: GATE.md.

## Fate: DEAD at the Yahoo 1993-2012 gate (no stage 2, no script)

In plain words: after a dip close (IBS < 0.2 or a 7-day low close) place a buy stop a little above the close for the next
day, with the stop under the dip day's low. The declared main version lost money on the Nasdaq-100 1993-2012 at 0.02% cost
(-138% summed; S&P +63%) and only 12 of 72 versions were positive, so by the declared gate rule it dies.

Honest caveat: on daily bars the order of the high and the low inside the fill day is unknown, and the declared gate
counts a fill-day low below the stop as a stop-out (conservative). On the Nasdaq main version 338 of 867 trades were
stopped that way (-519% summed); the other trades made +381%. So the gate could not really tell; minute data could.
It was NOT rescued (no rule changes after seeing data). It could be re-declared and tested on minute data in a later
round. Note the related smash-day result: confirmation buy stops cost money vs buying the dip at the close.
