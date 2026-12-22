# weak_close_night (idea 1, overnight weak-close bounce): RESULTS (R7-T1, 2026-12-22)

**Status: DEAD at the 1993-2012 gate (declared rule).** No Dukascopy run, no script.

What the gate showed (Yahoo daily ^NDX / ^GSPC, entries 1993 - Nov 2012, 0.02% a round trip; ../GATE.md):
- The declared main version (buy the 16:00 close when IBS < 0.2, sell at the next 09:30 open) made money on the
  Nasdaq (+29% summed over 779 trades, Sharpe 0.24) but LOST on the S&P 500 (-3.8% over 265 trades, Sharpe -0.24).
  The gate rule (COMMON_RULES) needs the main version to make money on BOTH, so the idea dies.
- Yahoo's S&P opens are stale (equal to the prior close) in most years before 2007 and in 2012, so the S&P
  overnight test only had 2007-2011 - a short window with the 2008 crash in it. The Nasdaq had real opens from 2000.
- The other gate versions: 203 of 224 positive on the Nasdaq, 68 of 224 on the S&P. Morning exits (next open):
  13 of 14 distinct results positive on the Nasdaq, 2 of 14 on the S&P. Resting sell-limit exits: 99 of 112
  positive on the Nasdaq, 52 of 112 on the S&P (median Sharpe 0.41 vs -0.03).
- The 15:00 entries (E2) need intraday prices and were never run (the idea died before stage 2).

Plain words: the one-night version of the IBS dip looked fine on the Nasdaq in 2000-2012 but not on the S&P in
2007-2011, and the rule written before the test says both must work. It is not a bad sign for the user's IBS
dip itself (which holds for days); it says the FIRST NIGHT alone is not reliably enough. A future round could
re-declare it with a longer S&P sample (e.g. SPY opens) - that would be a new, separately counted test.
Hold would have been 11-24 hours. All 448 versions are logged in TRIALS.csv.
