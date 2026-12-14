# Bot A scoreboard (intraday, flat by 16:00 New York) - 2026-12-14

Rules: BRIEF.md + CLAUDE.md. Ideas and sources: IDEAS.md. Every version run is in ../TRIALS.csv.
First screen = the p1 (Dec 2012 - Sep 2021) robust pick's daily Sharpe at REAL MNQ cost (1.12 points a round
trip) below 0.3 -> dead, no rescue filters.

| # | Idea | Versions run | p1 pick, Sharpe at real MNQ cost | Fate | Why |
|---|---|---|---|---|---|
| 1 | Late-day momentum (Baltussen et al. 2021) | 6 | 15:00, >= 1 sigma: 0.11 | DEAD (screen) | Too weak after costs in 2013-21; every version lost in 2024-26 (the last hour now tends to reverse) |
| 2 | Overnight drift at the European open (Boyarchenko et al. 2023) | 6 | 04:00 exit, after down last hour: -0.42 (best single 0.13) | DEAD (screen) | Real before costs in 2013-21 (Sharpe 1.28) but ~1.5 bp a night < the ~4 bp MNQ round trip; gone after 2020 even before costs (as the authors now say) |
| 3 | Supertrend Day Trade on 10/20/30-minute bars | 3 | 20m: 0.76 (robust 0.82) | FAILED pass bar | 2024-26 Sharpe 0.44 < 0.5 at real cost. Also shows the 15m survivor does not hold up on smaller bars (10m p1 0.18) but does on larger (20m, 30m) |
| 4 | Month-end pension rebalancing | 0 | - | not tested | needs bond data; next-day (overnight) effect, not intraday |
| 5 | Same-half-hour periodicity (Heston et al. 2010) | 0 | - | not tested | reason fails at the index level (negative in Baltussen et al. Table 4) |
| 6 | First-half-hour momentum (Gao et al. 2018) | 0 | - | not retested | already dead in the lab (round 1 F8) |
| 7 | Opening-range breakout | 0 | - | not repeated | already tested in the lab |
| 8 | Noise-band intraday momentum | 0 | - | not repeated | already tested in the lab |
| 9 | VWAP trend | 0 | - | not tested | no real volume in the data |
| 10 | Closing-auction reversal | 0 | - | not tested | overnight hold, not intraday |

Survivors that passed everything: NONE.

Job 1 (Supertrend Day Trade, unchanged, on DAX / Nikkei / Russell): see supertrend_confirm/RESULTS.md.
