# Idea 10: stock returns over the FOMC cycle, even weeks 2/4/6 - RESULTS (R3-D2, 2026-12-15)

**Fate: FAILS on both markets.** The famous pattern held 1994-2012 and in the lab's p1 (2013-2021), then faded: about
flat in p2 and a small loss in p3. Moving the Fed meeting dates at random does just as well since Oct 2021.

Rules: DECLARATION.md (written before any data was read) and ../COMMON_RULES.md. FOMC dates: every scheduled meeting
1994-2026 from the Fed's own pages (scripts/research_bots/round3/d2_flows/fomc_dates.csv; the lab's 2013-2026 list
matched the Fed's pages exactly). Detail files: gate.md, screen.md, full.md, *_all_versions.csv, trades_pick_*.csv.

## The idea in plain words
Count trading days from each Fed announcement day (day 0). Be long 1 contract in "even weeks", days 9-13, 19-23 and
29-33 after the meeting, and flat otherwise (the paper also counts week 0, days -1 to +3, which is the pre-FOMC drift the
lab already tested). Pure calendar: every date is known weeks ahead.

## Steps
1. **Yahoo gate 1994-2012: passed.** Main version (weeks 2/4/6) at 0.02%: QQQ Sharpe 0.50, SPY 0.46, ^NDX 0.61.
   All 48 versions positive on QQQ and SPY.
2. **p1 screen (real cost):** pick on both markets = the main version (weeks 2/4/6, no trend filter, no stop; the
   picked "2R target" = a 4 ATR target that was never or almost never hit, so it is the plain rule).
   MNQ p1 Sharpe 1.02 (141 trades, about $1,085 a year); MES 0.83. Positive in p1: 40/48 (NQ), 30/48 (ES).
3. **Full run (real cost):**

| market | p1 Sharpe | p2 Sharpe | p3 Sharpe | $ a year p1 / p2 / p3 (1 contract) | holding the index p2 / p3 |
|---|---|---|---|---|---|
| MNQ | 1.02 | 0.18 | -0.08 | +1,085 / +115 / -368 | 0.53 / 0.78 |
| MES | 0.83 | 0.42 | -0.11 | +734 / +703 / -156 | 0.59 / 0.88 |

   - MNQ: worst month -$4,780, worst drop -$6,459, longest losing streak 4 trades. Without the best 1% of trades the
     p2 and p3 results are negative.
   - The paper's own version (weeks 0/2/4/6): MNQ p2 0.64 / p3 0.02; MES p2 0.65 / p3 -0.03. Week 0 helped in p2 only.
   - No version (of 48) had Sharpe >= 0.5 in both p2 and p3 on either market.
   - Average 5-day return by cycle week (full.md, Nasdaq): in p1 weeks 2, 3 and 4 were all strong (+0.84%, +0.78%,
     +0.60%), so even the p1 profit was not a clean even/odd pattern; in p3 the best weeks were week -1 (+1.02%) and the
     ODD week 3 (+0.87%), while week 2 made +0.15% and week 4 lost -0.35%. (Week 6 is rarely reached and is too thin
     to read.)
4. **Luck tests:** shuffle family-wise p 0.92 (NQ) and 0.86 (ES); placebo calendar (all meeting dates since Oct 2021
   moved by the same random number of days) family-wise p 0.96 / 0.97, i.e. the real dates are no better than wrong
   dates since 2021. Bonferroni t-test p 1.0. Deflated Sharpe 67% / 42%.

## Why it fails
Sharpe below 0.5 in p2 and p3, a loss in p3, family-wise p far above 0.05, worse than holding the index. Not sent to
the confirmation markets. This matches the scout's warning that the Fed's communication changed (press conference at
every meeting since 2019).

## Can the user place it from Sydney?
Easiest of the three (all dates known weeks ahead), but it does not work any more.
