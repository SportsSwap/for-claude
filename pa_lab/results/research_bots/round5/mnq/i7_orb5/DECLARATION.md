# Idea 7 - CONTROL: 5-minute opening range breakout on MNQ (declared 2026-12-16, before reading data)

Purpose: a control. Two replications found about zero after costs. A big edge here means the fill or cost model is
wrong - stop and look for the bug before trusting the other ideas. Source of the main version: Zarattini & Aziz
(2023) "Can Day Trading Really Be Profitable?" (5-minute ORB on QQQ). See ../COMMON_DECLARATION.md.

## Rules
- Opening range = the 09:30-09:34 minutes (first 5-minute bar): open O5, high H5, low L5, close C5.
- Entry A (main, the source): C5 > O5 -> buy at the 09:35 open; C5 < O5 -> sell; C5 = O5 -> no trade.
- Entry B (classic breakout): buy stop at H5, sell stop at L5, from 09:35; first one touched (fill at the level or at
  the open if gapped); both in one minute -> no trade; one trade a day.
- Stop "full" (main): the other end of the range (L5 for buys, H5 for sells); "half": entry -/+ 0.5 x (H5 - L5).
- Target T x R from entry (R = entry-to-stop distance), fills only if traded THROUGH (touch variant reported);
  T in {1, 2, 3, 5, 10 (main), none}. Otherwise out at 16:00 (close of the 15:59 minute).
- Same minute with stop and target -> stop. Entry B: a stop touch inside the entry minute counts; a target inside it
  does not (worst case).
- Source sizing: contracts = min(1% of account / R, 4x leverage), reported as "sized". Fixed: 1 MNQ.

## Grid (24 versions) = entry {A, B} x stop {full, half} x target {1, 2, 3, 5, 10, none}
Pick on p1 robust score at main cost. Also run on the S&P 500. t-test on R per trade.
