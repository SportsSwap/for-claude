# Idea 11: the weekly open (weekend gap) - fade or follow - declared 2026-12-14, before any data

Reason. News that arrives over the weekend is first priced when the futures reopen (Sunday 18:00 New York) in very
thin early-Asia trading; liquidity providers then are few and charge for absorbing the rush (Boyarchenko, Larsen &
Whelan 2023: inventory-driven price pressure that reverses), so the reopening gap away from Friday's close may
partly reverse ("fade"); or, if weekend news is under-reacted to, continue ("follow"). Before bed: the reopen is
10:00 Monday Sydney in summer (08:00 in winter): the user is awake to place the order.
Shared rules: ../COMMON_RULES.md (stage 2 + the minute-only addendum).

## Rule
A weekend break = a gap of more than 36 hours between consecutive 1-minute bars. F = the close of the last bar
before it (Friday's close); the first bar after it is the reopen bar, its open = the weekly open WO; gap = WO - F.
ATR = 14-day ATR of regular-hours daily bars, from days before the break. If |gap| >= g x ATR:
- "fade": market order at the open of the bar after the reopen bar, against the gap; target = F (limit, 1 tick
  through); protective stop k x ATR from the entry;
- "follow": the same entry with the gap; no target; protective stop k x ATR.
Time exit: "mon08" = close of the last bar before 08:00 New York on the first regular-hours day after the break;
"mon16" = its 15:59 close.

## Versions (16): mode {fade, follow} x g {0.1, 0.25} x k {0.5, 1.0} x exit {mon08, mon16}. Neighbours within a mode.
