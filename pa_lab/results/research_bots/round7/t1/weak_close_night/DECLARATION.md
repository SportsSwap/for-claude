# Idea 1 - Overnight weak-close bounce (C-D1 Late-Flush + S-1 overnight dip hold) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: round7/scout_designs.md D1, round7/scout_social.md card 1 (QuantifiedStrategies overnight dip rules).
Who pays: forced / mechanical sellers into a weak close (leveraged-ETF rebalancing, vol-target funds, margin
selling); the liquidity providers who buy that close are paid when the pressure stops - much of it overnight.
New here: the lab's dip rules all held to a close-based exit (2-15 days); this is a trigger + a ONE-NIGHT exit.

## Rules (long only)
Signal on session t (E1: from the full 09:30-16:00 session; E2: from the 09:30-15:00 part, "close" = price at
15:00, high/low/IBS of that part). Triggers T:
- T1 IBS < 0.1;  T2 IBS < 0.2;  T3 IBS < 0.1 and r <= -1.0 x sigma20;  T4 IBS < 0.2 and r <= -1.0 x sigma20
  (C-D1 theta x z grid; r uses the E1/E2 "close");
- T5 three lower closes (C_t < C_t-1 < C_t-2 < C_t-3) (QS (a));
- T6 the session opened at a 5-day low (open_t < every low of the prior 4 sessions) and closed above its open (QS (c));
- T7 (T5 or T2) and t is one of the last 3 or first 2 sessions of the month (QS (d)).
Entry E: E1 buy at the 16:00 close; E2 buy at 15:00.
Gate G: G0 off; G1 stretch (implied-vol prior close >= 1.05 x its SMA10, COMMON_RULES).
Exit X (all at most one night; times on the next session date): X1 03:00 price; X2 08:25 price; X3 09:30 open;
X4 10:30 price; resting sell limits placed at entry, good until the next session's close, else out at that close:
X5 entry + 0.2 x ATR10; X6 entry + 0.4 x ATR10; X7 entry + 0.5 x ATR14; X8 the signal day's midpoint (H+L)/2
(raised to entry + 1 tick if not above the entry).
Stop S: S0 none; S1 resting entry - 2.5 x ATR14 (C-D1's wide emergency stop; covers the whole hold).
Grid: T 7 x E 2 x X 8 x S 2 x G 2 = 448 versions. Ordered settings for the robust score: E, X within {X1-X4} (by
time) and within {X5-X7} (by size; X8 has no neighbours), S, G. T is categorical.
Main version (gate): T2, E1, X3, S0, G0.

## Gate (Yahoo 1993-2012)
E1 versions only (E2 needs 15:00 prices). X1-X4 all map to the next 09:30 open (the only morning price a daily
bar has); X5-X8 = sell limit on the next daily bar (open beyond it = open; high > level = level; else next
close); S1 stop on the next daily bar, checked first. 7 x 5 x 2 x 2 = 140 gate versions.

## Report extra
(a) the pick's signal days held with the plain IBS exit (first close > SMA5, cap 15, no stop): share of that
profit earned by the first night, and $ per hour held; (b) bounce nights after a gap-down vs gap-up next open;
(c) fill rates of X5-X8; baselines on the same window: plain IBS < 0.2 (multi-day), every-night holding
(16:00 -> 09:30 every session), and holding the index.
Hold: 11-24 hours. Placing (Sydney): see RESULTS.md.
