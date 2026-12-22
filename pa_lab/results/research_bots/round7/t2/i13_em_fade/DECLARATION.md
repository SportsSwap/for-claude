# Idea 13 - VXN/VIX implied expected-move band fade, resting limits from the prior close (S-6) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md.

Reason: implied volatility overstates realised moves (variance risk premium; Krueger: the S&P closes inside one
VIX expected move ~81% of days vs 68% if fair). Resting limits at the implied band sell overstretched intraday moves.
Warning declared up front: days that reach the band are disproportionately trend days (the noise-area mirror); the
lab's price-band fades all died. The mirror (follow) is reported.

## Rules (regular-hours grid)
- EM = prior 16:00 close x VXN (prior day's Yahoo close; VIX for ES) / 100 / sqrt(252).
- Orders live 09:30-15:30 (bars 0-359), OCO, one trade a day: sell limit at prior close + k x EM, buy limit at prior
  close - k x EM. Through-fill (a 09:30 open beyond the level fills at that open).
- Stop: 0.5 x EM beyond the entry LEVEL (prior close +/- (k + 0.5) x EM), touch / gap.
- Target (grid): "pc" = the prior close; "half" = halfway between the entry level and the prior close (through).
- Else out at 15:55 (close of bar 384).
- Gate (grid): off / on = skip the day when the prior day's own close-to-close move was larger than its EM.
- Grid (declared order): k {0.75, 1.0, 1.25} x target {pc, half} x gate {off, on} = 12.
- Report-only (counted): the mirror (stop orders at the same levels, following the move, stop at the prior close,
  out 15:55) for each k with gate off = 3 versions.
- Touch-rate report: share of days reaching +/- k x EM intraday, with the slot-shuffle random baseline; share of
  closes inside 1 EM.

## Pick, screen, pass bar
Robust p1 score at MAIN cost. Screen/pass bar as COMMON. Touch-fill variant always reported (limit entry).
