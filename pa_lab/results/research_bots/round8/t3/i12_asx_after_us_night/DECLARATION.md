# Idea 12 - ASX after the US night (declared 2026-12-24, before any data was read)

One idea, three declared families (SHORTLIST item 12): C-D3 "Sydney relay", P-G3 "rebound after a bad US night",
S-4 "SPI day session fades the Wall Street gap" (both-sides baseline). Shared rules: ../COMMON_DECLARATION.md.

**Why it might work:** the ASX's overnight gap is set by the US session and the SPI night session; local holders
(super funds, retail, local desks) did not take part in that selling and absorb it during the Sydney day (Fung, Lam &
Lam 2010; Todorova 2017; Lou-Polk-Skouras "tug of war"). The lab's rule: reverse only across a hand-over.
**Who loses:** overnight sellers / gap-chasers at the ASX open. **How it could fail:** the SPI night session already
prices the overreaction (the Korean lesson); ES keeps falling in Asian hours on crisis days; costs are ~5x MNQ.

## Common definitions
- C(d-1) = previous ASX day close (P(16:30)). P10 = P(10:10). ATR14 / ATR20 as in the common declaration.
- Gap g = (P10 - C(d-1)) / ATR14 (D3, G3) or / ATR20 (S4, as its card says).
- Needed window: 10:10 - 16:25 must have bars in >= 80% of its minutes (the same window for every version of the
  idea, so all versions see the same days). Previous ASX day must exist (no hole between).
- US day before (common declaration): needed by every D3 and G3 version (US holiday -> no trade in D3/G3);
  S4 does not need it.

## Family D3 - Sydney relay (72 versions, long only)
- U: U0 none; U1 ES RTH IBS < 0.25 and ES down on the day; U2 the same on NQ.
- Need g <= -G, G in {0.25, 0.5}.
- Entry E1: buy at P10. E2: buy LIMIT at P10 - 0.25 x ATR14, live from the 10:10 bar to the 15:29 bar (filled at the
  limit only if a bar trades 1 point through it; touch variant reported).
- Exit X1: sell at P(16:25). X2: target (sell limit) at C(d-1) (full gap fill), else P(16:25). X3: target at
  (P10 + C(d-1)) / 2 (half the gap), else P(16:25).
- Stop S: none, or entry - 1.0 x ATR14.
- Grid U3 x G2 x E2 x X3 x S2 = 72; neighbour axes in that order.
- Mirror D3m (report only, 12): U0, SELL the gap-down at P10 (gap continues), G2 x X3 x S2 with mirrored targets
  (X2: P10 - |gap in points|, X3: P10 - |gap|/2), stop entry + 1 ATR14.
- Mirror D3u (report only, 12): gap-UP fade after a strong US close: U {U0, U1' = ES IBS > 0.75 and ES up} x
  need g >= +G (G2) x X3 (targets mirrored: X2 C(d-1), X3 half the gap) x stop none; SELL at P10.
- Extra reports: U1/U2 vs U0 (trades removed by the US condition and their result); the US ES RTH return of the
  NEXT US session on the same days (is the ASX just front-running the US bounce?).

## Family G3 - bad-US-night rebound (36 versions, long only)
- Signal N: N = g (ATR14 gap, as D3). N_US: ES log return from the ES price at 16:30 Sydney on d-1 to the ES price
  at 10:00 Sydney on d, divided by sigma20 = sd of the same window's return over the 20 prior ASX days.
- Need N <= -Z, Z in {1.0, 1.5, 2.0}. Buy at P10.
- Exit X1 P(12:00), X2 P(14:00), X3 P(16:05). Stop none or entry - 1.0 x ATR14.
- Grid sig2 x Z3 x X3 x S2 = 36; neighbour axes in that order.
- Mirror G3m (report only, 18): SHORT after N >= +Z (up night), sig2 x Z3 x X3, stop none.
- Extra: regression of the pick's trade return on the ES return over the same Sydney window (10:10 -> exit).

## Family S4 - fade the Wall Street gap, both-sides baseline (24 versions)
- Gap uses ATR20. If g >= +k sell at P10; if g <= -k buy at P10.
- k {0.25, 0.5, 1.0}; sides {both, buy gap-downs only}; exit {P(16:10), P(16:30)}; disaster stop {none, 1 x ATR20}.
- Grid k3 x side2 x exit2 x stop2 = 24; neighbour axes in that order.
- Night-hold leg (report only, 1): buy at C(d-1) (16:30), sell at P(09:55) on d (the CFD's night session), every
  day; compared with buy-and-hold.
- Ex-dividend flag: trades in Feb-Mar and Aug-Sep (heavy ASX ex-dividend months; a price CFD may show fake gap-downs)
  reported apart from the other months.

## Pick and tests
- The pick = best robust p1 score over the 132 main versions (D3 72 + G3 36 + S4 24), >= 20 p1 trades. Each
  family's own best is also reported. Mirrors (D3m 12, D3u 12, G3m 18, night leg 1) are run, counted, never picked.
  Total versions for luck/Bonferroni: 175.
- Random-day placebo (common declaration), family-wise over all 175 versions; random walk; t-test; MC; deflated
  Sharpe. 2025 H1 vs H2 reported (single open from 23 Jun 2025). AP and mini dollars. Strict and TradingView-way fills.
- Placed from Sydney: check the US close and the SPI at breakfast; at 10:10 buy (or rest the limit), rest the stop and
  target, sell by hand (or by a timed exit) at the rule's exit time.

## Addendum 2026-12-24 (after the runs; no rule changed)
- In the random-day placebo, each trade's target distance (gap fill / half gap) is rounded to 0.05 ATR14 so outcomes
  can be looked up per day; the real statistic is computed the same way (the pick has no target, so it is exact).
- The night-hold leg trades every day, so it is left out of the family-wise placebo max (174 versions there).
