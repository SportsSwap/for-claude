# Idea 2 - Dip-day OCO long: limit below OR buy stop above (SHORTLIST 2, scout_designs.md C-D2) - DECLARATION

Declared 2026-12-23 by R8-T1 before any market data was read for it. Shared rules: ../COMMON_RULES.md (family DAY).

## Who pays
After a forced-selling close (weak IBS) the next session either flushes first and bounces (the limit leg) or bounces
straight away (the buy-stop leg). Round 7: unfilled limit days rose +1.6% close-to-close. The stop leg only buys
strength on the morning after a weak close; it is not a general breakout rule.

## Rules (NQ and ES; signal at the 16:00 close t: IBS_t < 0.25; gate G0 off / G1 stretch)
- Session t+1, 09:30-15:55 NY, one-cancels-other: buy LIMIT at C_t - k x ATR14 | buy STOP at C_t + s x ATR14 (a bar
  opening above the stop fills at that open; a bar opening below the limit fills at that open). The first to fill
  cancels the other; an ambiguous bar (open between the two, both reached) = stop leg (COMMON_RULES).
- Limit leg exit: resting target at C_t (traded through), else the 16:00 close (the round-7 rule).
- Stop leg exit E: E0 the 16:00 close only; E1 target fill + 0.5 x ATR14, else 16:00; E2 fill + 1.0 x ATR14, else 16:00.
  Stop leg protective stop P: P0 none; P1 resting at C_t - 0.5 x ATR14 (below the prior close = the bounce failed).
## Grid
k {0.25, 0.5} x s {0.10, 0.25} x E {E0, E1, E2} x P {P0, P1} x G {G0, G1} = 48 per market; judged POOLED NQ + ES
(equal-weight daily %, pooled trade counts). Ordered: k, s, E inside the target group (E1 < E2; E0 alone).
Categorical: P, G. Main version (gate-free idea): k 0.25 | s 0.10 | E0 | P0 | G1.
Reported, not picked (counted as trials): limit leg alone and stop leg alone for each (k or s, G) = 4 + 12 rows.

## Gate
Not gateable: a daily bar cannot show which OCO leg fills first nor whether the stop leg's target or stop came first
(round-6 "dip reclaim" was inconclusive for exactly this). Dukascopy p1 is the kill test.

## Report extra
P&L split by leg (limit vs stop); RTH-only return (09:30 open -> 16:00 close) of the signal days the limit would NOT
have filled (if ~0, the round-7 +1.6% was all overnight gap and the stop leg has nothing to catch); number of
gap-through stop fills (open above the stop) and their average; ambiguous bars count; touch-fill variant.
Hold: hours. Sydney: OCO + attached target / stop placed before bed, exit at 16:00 NY by hand (summer 08:00 Sydney)
or a timed order (winter 06:00).
