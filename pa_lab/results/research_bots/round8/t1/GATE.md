# R8-T1 old-years gate (Yahoo daily, at 0.02% a round trip) - 2026-12-23

Code: scripts/research_bots/round8/t1/r8t1_gate.py. Files: <idea>/gate.csv, gate_verdicts.json; first run (all
years) in gate_run1/. Daily-bar fills conservative (stops first; a limit target counts only if the day's high AND
close are above it). Gate years: ^NDX / ^GSPC 1993-2012; ^AXJO 2001-2012 and GC=F 2008-2012 after the data-quality
addendum (COMMON_RULES: years with > 20% of bars high == low left out - ^AXJO has no intraday range before mid-2000,
GC=F has 26-52% flat bars 2000-2007). The verdicts are the same in both runs.

| idea | gateable versions | positive | main version | verdict |
|---|---|---|---|---|
| 1 dip_book | 24 | 8 | B / k 0.25 / X2 / K2: loses on every leg (book Sharpe -2.39) | **DIES** |
| 2 dip_oco | - | - | not gateable (daily bars cannot order the two legs) | goes to Dukascopy |
| 3 weekly_flush4 | 12 | 12 | Z0 / gold in / relay off: book Sharpe 0.52 (2000-12 legs) | survives |
| 4 gold_dip (S1 source) | 48 | 47 | T1 / D1 / X1 / no stop / 1 contract: Sharpe 0.12 (2008-12) | survives |
| 4 gold_dip (H2 source) | 16 (H5/H10) | 16 | k 2.0 / C0 / H5: Sharpe 0.63 (49 trades) | survives |
| 5 asx_super | 24 | 24 | W3 / Epdh / no stop / Q2: Sharpe 0.45 (plain port Q1: 0.34), 2001-12 | survives |

Idea 1 in plain words: the dip-limit day trade on gold and the ASX lost money in every mode on daily data (mode B
k 0.25 X1: gold -38.7% summed over 152 trades, ASX -135.9% over 444 trades; Sharpe -1.16 / -2.11). Only the VIX/GVZ-
gated mode A with the deeper limit (k 0.5, exit at the close) was flat-to-positive on gold and the ASX (19 / 39
trades). The book's main version (exit at a target at the prior close) also loses on ^NDX/^GSPC on daily bars - that
part is the conservative daily-bar rule for targets (round 7's minute test of the US leg was fine) - but the new
gold and ASX legs lose with either exit, so adding them does not make the dip edge more frequent. Dead, no rescue.
Weekly flush per market (main, 1993/2000/2001-2012): Nasdaq 0.76, S&P 0.55, gold 0.46 (2008-12), ASX 0.11 (2001-12);
the US->ASX Monday relay lost (-0.83) and breadth sizing did not help (Z3 0.25, Z2 0.48 vs Z0 0.52).
