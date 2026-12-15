# Tester R3-D1 scoreboard: daily 'buy the dip' family (2026-12-15)

**Result: nothing passed.** 8 ideas, 3,820 declared versions, all run on Yahoo ^NDX/^GSPC 1993-2012 (the gate), then on Dukascopy Nasdaq-100 and S&P 500 minutes Dec 2012 - 6 Nov 2026 (daily bars closing at 16:00 New York, stops on the minute path). Every idea passed the gate and the p1 first screen (these dip rules were strong in 1993-2021), but every p1 pick then failed the pass bar. The best near-miss is IBS (idea 1).

Orders for all of these are at the 16:00 New York close = about 08:00 Sydney in the southern summer (06:00 in winter), so the user can place them after waking; only the wide emergency stop rests overnight.

| idea | versions | gate | p1 pick | Sharpe p1/p2/p3 (real) | judged on | trades p1/p2/p3 | $/yr 1 MNQ (1 MES) | worst drop MNQ | versions + in p1/p2/p3 | fate |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. IBS (close near the day's low) | 632 | SURVIVES | side=1,sub=long,theta=0.2,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 1.84 / 1.03 / 1.83 | NQ | 251 / 100 / 60 | 3,307 (1,437) | 3,966 | 576/615/572 | NEAR-MISS (best of the group): deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.77 > 0.05 |
| 2. Double 7s | 498 | SURVIVES | side=1,sub=-,N=7,trend=0,kind=rt,H=10,k=2.0,R=3.0 | 1.43 / 0.06 / 1.07 | NQ | 133 / 48 / 35 | 3,046 (1,243) | 12,868 | 498/466/491 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 1.00 > 0.05 |
| 3. 3-Day High/Low and Multiple Days Down | 284 | SURVIVES; SURVIVES | side=1,sub=3DHL,trend=1,kind=rt,H=10,k=2.0,R=1.5 | 1.27 / 0.11 / 0.19 | NQ | 46 / 13 / 15 | 1,175 (601) | 5,349 | 282/265/259 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05 |
| 4. RSI-25 with a 2nd unit / TPS scale-in | 600 | SURVIVES; SURVIVES | side=1,sub=4a,x=30,units=1,kind=rsi,H=3,k=2.0,R=0.0 | 0.94 / 0.31 / 0.98 | NQ | 116 / 28 / 39 | 1,413 (785) | 3,854 | 596/446/588 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05 |
| 5. Turnaround Tuesday (+IBS filter) | 426 | SURVIVES | side=1,sub=-,d=0.005,filt_on=1,kind=ma5,H=7,k=6.0,R=0.0 | 1.28 / 1.57 / -0.71 | NQ | 33 / 18 / 2 | 809 (522) | 1,586 | 425/422/217 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); profitable in p2 and p3 (real cost); >= 30 trades in each period; Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.96 > 0.05 |
| 6. NR7 (narrowest day of 7), long swing | 426 | SURVIVES | side=1,sub=-,N=7,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 1.38 / -0.32 / 0.25 | NQ | 292 / 85 / 72 | 866 (510) | 8,087 | 426/31/155 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); profitable in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; beats holding NQ (whole-span Sharpe); day-shuffle family-wise p 1.00 > 0.05 |
| 7. Combined dip signal, NQ+ES pooled | 426 | SURVIVES | side=1,sub=-,m=1,trend=0,kind=rsi,H=7,k=2.0,R=0.0 | 1.30 / 0.84 / 0.31 | NQ+ES pooled | 578 / 217 / 149 | 1,862 (1,077) | 9,285 | 426/391/416 | fails: Sharpe >= 0.5 in p2 and p3 (real cost); Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 1.00 > 0.05 |
| 8. Volatility filter on the combined dip signal | 528 | SURVIVES | side=1,sub=-,filt=F2,m=1,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 1.24 / 1.57 / 1.94 | NQ+ES pooled | 230 / 68 / 60 | 2,048 (1,016) | 2,217 | 528/398/528 | fails: Bonferroni t-test p <= 0.05 (x275,972); deflated Sharpe probability >= 0.95; day-shuffle family-wise p 0.20 > 0.05 |

## What it means

- Dip buying on US indices made money in every period at real MNQ costs for almost every version (costs are tiny next to a 0.3-0.7% average trade). But most of that is the market's own upward drift collected while in the market 20-40% of the time: the day-shuffle null, which keeps the drift but removes any day-to-day pattern, gives a median p2+p3 Sharpe of 0.2-0.5 to these picks for free, and the best of 3,820 shuffled versions about 1.5.
- IBS is the only rule whose extra edge looks real by the t-test even after a 275,000-trial Bonferroni allowance, and it was profitable on Nikkei and Russell unchanged (DAX flat). It fails the family-wise shuffle (p 0.77) and the deflated Sharpe (0.76).
- The VIX-stretch filter (idea 8) kept the better half of the combined dip trades and was very strong in 2021-26, but with ~70 trades per period that is not distinguishable from luck after the allowances.
- Tight ATR stops and R targets rarely won the p1 pick; the picks mostly exit on strength (close above the 5-day average / prior high / RSI) with only the wide emergency stop, as the sources say.

## Checks done

- Declarations before data: COMMON_RULES.md + each <idea>/DECLARATION.md (one addendum, clarifications only, before any data).
- Simulators: 62 unit tests (tests/test_r3_d1_core.py, _ideas.py, _lib.py, _minute.py, _luck.py); random-walk runs show no edge (synthetic_gate.md, synthetic_minute.md); an independent plain-pandas re-run of the IBS pick matched (p1 Sharpe 2.09 without the 6 x ATR stop vs 1.84 with it; p2 1.16 vs 1.03; p3 1.52 vs 1.83).
- Dukascopy closes match Yahoo index closes (median difference -0.01% NQ, -0.004% ES).
- Logged 7,641 rows in ../../TRIALS.csv (gate + stage 2 + 1 confirmation run); TRIALS.csv held 279,793 rows at the end. Confirmation run logged in results/confirmation_markets/TRIALS.md (row 2, IBS).
- Lab-window minutes were read only under LAB_UNLOCK=final_test; nothing after 2026-11-06 was read (Yahoo files were cut at 2026-11-06 before saving).

## Files

Code scripts/research_bots/round3/d1_dip/ (dipcore.py simulator, d1ideas.py rules and grids, gate.py, stage2.py, report.py, d1luck.py, d1minute.py, confirm.py, synthetic_minute.py, fetch.py, scoreboard.py). Results here: gate_verdicts.csv, stage2_screen.csv, shuffle_test.csv / SHUFFLE_TEST.md, synthetic_*.md, and per idea DECLARATION.md, GATE.md, gate.csv, stage2_versions.csv, STAGE2.md, pick_summary.json, pick_trades_*.csv, RESULTS.md (ibs also CONFIRM.md and candidate.pine = NEAR-MISS Pine).
