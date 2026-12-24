# Idea 20 - Gold settlement-window momentum: rest-of-day return -> last half hour into the 13:30 settle (papers G7) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Source: Baltussen, Da, Lammers & Martens (JFE 2021): short-gamma hedgers trade with the day's move into the settle.
Cheap check (score 1: the edge per trade is expected below cost).

## Rules (COMEX days 08:20-13:30 NY with data)
- s = price(13:00) / previous COMEX day's settle (close of its 13:29 bar) - 1. sigma20 = sd of s over the 20 prior
  COMEX days.
- Trade only if |s| >= c x sigma20, c {1.0, 1.5} (2 versions); c = 0 (every day) reported, counted as a version.
- Enter in the sign of s at price(13:00) (close of the 12:59 bar); exit at the close of the 13:29 bar. No stop.
- Pick on p1 among c {1.0, 1.5} (robust score over the c axis), MGC cost.
## Luck
Slot shuffle of the gold 1-minute bars (lab_checks.slot_shuffle, slot = New York minute of day), 200 draws,
family-wise over the 3 versions; Bonferroni t; deflated Sharpe; MC; random walk.
## Hold, Sydney
30 minutes at 05:00-05:30 Sydney (summer) / 03:00-03:30 (winter): automation only.

## Addendum 2026-12-24 (before any gold data was read for this idea)
- The c axis is ordered {0, 1.0, 1.5}; c = 0 is a grid neighbour in the robust score but not a pick candidate; a tie
  between 1.0 and 1.5 is broken by the own p1 Sharpe. Previous settle = the previous gold day's 13:29 bar close.
- Slot shuffle on all gold minutes (slot = New York minute of day), prices re-rounded to 0.10, the same bar
  indices used for 12:59 / 13:29.
