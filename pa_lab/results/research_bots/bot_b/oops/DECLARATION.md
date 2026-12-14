# Idea 3: "Oops" (gap beyond yesterday's extreme, back through it) - declared 2026-12-14, before any data was looked at

Source: Larry Williams. Reason: overnight clientele over-reacts and the New York open tends to reverse (Lou, Polk &
Skouras 2019; Boyarchenko, Larsen & Whelan 2023); retracing through yesterday's low traps the gap sellers.
Shared rules: ../COMMON_RULES.md.

## Rule (long; short is the mirror for a gap above yesterday's high)
Daily screen: today's open is below yesterday's low by at least g x ATR(14) -> buy-stop at yesterday's low, live
until today's close. Minute data: the 07:59 New York bar closes below yesterday's regular-hours low by at least
g x ATR(14) -> buy-stop at yesterday's low placed at 08:00, live until 16:00 (so it may fill before the 09:30 open).
Protective stop = entry level - k x ATR(14). Exit: "close" = today's close; "fill" = target at yesterday's close
(the full gap fill; limit, needs price through), else today's close.

## Versions (8): g in {0, 0.25} x k in {0.5, 1.0} x exit {close, fill}.
MAIN version: g = 0, k = 1.0, exit = close (Williams' original exits at the close).

## Judged by the shared rules. Buys (gap-down reclaims) and sells reported separately.
