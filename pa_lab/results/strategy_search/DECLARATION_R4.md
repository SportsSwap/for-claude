# Round 4: out-of-sample timing test for the frozen picks (declared 2026-12-05, before the re-run of rounds 1-2
# after the data-hole fix and before round 3's results were seen)

Why: the period-1 permutation test (rounds 1-2) re-runs the whole grid on short, shuffled early data, so it has
little power (futures' period 1 is under 3 years). This test asks a narrower question with no searching at all.

Candidates: every pick from rounds 1-3 (after the fix) that HOLDS UP and, if long only, BEATS BUY-AND-HOLD's Sharpe
in periods 2 and 3. The rule is frozen exactly as picked on period 1.
Test: periods 2 and 3 together (2021-10 .. 2026-11). Shuffle those bars (across the whole span; intraday families
inside each day; event families: placebo dates, as in round 3), run the frozen rule, keep its Sharpe.
5,000 shuffles. p = share of shuffles with a Sharpe at least as high as the real one.
Survivor: p <= 0.05 / (number of candidates) (Bonferroni, so luck across many candidates is paid for).
A shuffle keeps the market's drift, so a long-only rule only passes if its timing adds something beyond being in
a rising market.
