# Idea 21 - Washout Thrust - RESULTS (R7-T4, 2026-12-22)

**Status: DEAD at the 1993-2012 gate.** No script (it did not reach the first screen). Numbers: GATE.md, gate.csv.

## Rule tested (48 declared versions)
Buy the 16:00 close of a big up day (return >= 1.5 or 2 x the 20-day volatility, close in the top 30% of the day)
that comes within 5 or 10 sessions after a 20-day-low close; stop at the first close below the thrust day's low (S1) or
a resting stop 0.5 x ATR under it (S2); target 2 / 3 x ATR or none; out after 5 or 10 closes.

## Gate (Yahoo daily 1993-01 .. 2012-11, 0.02% a round trip)
- Declared main version (N 10, z 1.5, H 10, S2, no target) LOST on both indexes: ^NDX -46% (Sharpe -0.16, 125 trades),
  ^GSPC -1.4% (Sharpe -0.01, 124 trades).
- Only 22 of 48 versions made money on ^NDX (median version -22%); on ^GSPC 32 of 48, best Sharpe 0.43.
- Rule: the main must make money on both AND at least half the versions on ^NDX - it fails both parts.
Why (plain words): in 2000-2002 and 2008 the Nasdaq threw many big "thrust" days right after new lows that failed
within days (bear-market rallies), exactly the failure the scout warned about. Buying strength after the low did not
pay; buying the weak close (the user's IBS) remains the lab's better dip entry.
The report-only "breadth" version was not run (there is no pick). Hold (gate): about 7 sessions on average.
