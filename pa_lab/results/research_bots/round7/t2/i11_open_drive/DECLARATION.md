# Idea 11 - Opening drive after an unusually big first 5 minutes (P-D3) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md.

Reason: a very large first 5 minutes signals informed / forced flow (news, a big order) that keeps coming through
the day (moise744 ODM1, Concretum ORB on TQQQ, Gao et al. 2018). The size condition is what the lab's ORB5 lacked.

## Rules
- m5 = close of bar 4 (price at 09:35) - open of bar 0 (09:30). z = |m5| / mean(|m5|) of the previous 20 grid days.
- If z >= Z: enter at the open of bar 5 (09:35) in the sign of m5 (m5 = 0: no trade). One trade a day.
- Stop: "range" = the other end of the 09:30-09:34 high/low; "atr" = 0.10 x ATR14 (daily, completed days) from entry.
  Resting stop (touch / gap). If the range stop is on the wrong side of the entry (cannot happen by construction
  except ties), no trade.
- Exit 16:00 close; target {none, 3R} (resting, through-fill).
- Grid (declared order): Z {1.5, 2.0, 2.5} x stop {range, atr} x target {none, 3R} = 12.
- Report-only (counted): Concretum 0.05 x ATR14 stop with the pick's Z and target.
- Report: z < Z days (what the size filter removes: same rule on all days), without the best 1% of trades, buys vs
  sells.

## Pick, screen, pass bar
Robust p1 score at MAIN cost. Screen/pass bar as COMMON. Touch-fill variant for 3R picks.
