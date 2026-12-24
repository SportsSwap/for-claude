# R8-T1 scoreboard (2026-12-24) - COMPLETE (ideas 1-5 + optional item 6)

Data to 31 Dec 2025 only (2026 never read). Real costs: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt), MGC 0.324 pts
($10/pt), SPI AP 2.24 pts (A$25/pt) / mini SPI 3.2 pts (A$5/pt). Sharpe = daily % pnl, all sessions of the period.
"TV way" = touch fills for limits/targets (the round-8 tester note): ideas 3-5 have only market orders at closes and
protective stops, so it equals the strict result for them (checked: identical in every version); idea 2's touch
result is in its RESULTS.md. Best to worst.

| # | idea | status | real-cost Sharpe p1 / p2 / p3 (strict = TV way) | $ a year, 1 contract | avg $ a trade | hold | script |
|---|---|---|---|---|---|---|---|
| 3 | weekly_flush4: weekly IBS < 0.25 on Nasdaq, S&P, ASX; 2 contracts when >= 2 markets flushed (already-closed weeks only); + SPI relay Monday 10:10 Sydney after a S&P flush week; gold left out | **PASSED all but luck test** (day-shift family-wise p 0.18, single p 0.10; Bonferroni and deflated Sharpe fail) | book 1.07 / 0.78 / 1.95 (510 trades; holding the 3 markets 1.00 / 0.61 / 1.05). Legs: MNQ 1.00 / 0.88 / 1.58; MES 0.84 / 0.38 / 1.93; SPI own leg 0.29 / 0.10 / -0.02; SPI relay 0.89 / 0.62 / 1.53 | MNQ $3,311; MES $1,898; SPI relay A$7,502 (AP) / A$1,459 (mini); SPI own leg A$2,376 (AP) / A$425 (mini); book with mini SPI ~US$6,487 | MNQ $309, MES $199, relay A$862 (AP), book $166 | ~3 sessions (max 10) | weekly_flush4/candidate.pine |
| 2 | dip_oco: after a weak close, OCO buy limit 0.5 ATR below + buy stop 0.25 ATR above, flat at 16:00 | NEAR-MISS - not better than holding the index; failed Bonferroni + deflated Sharpe (day-shift p 0.018 passed) | pooled NQ+ES 0.73 / 0.58 / 1.19; NQ 1.12 / 0.67 / 1.18 (touch 1.14 / 0.67 / 1.18); ES 0.11 / 0.38 / 1.15. Unchanged on gold COMEX -0.39 / -0.18 / -0.92, ASX -0.14 / -0.89 / 0.95 (report only) | MNQ $1,505; MES $434 | MNQ $30, MES $9 | ~5 hours (day trade) | dip_oco/candidate.pine |
| 4 | gold_dip: gold 24h-day IBS < 0.2 in an uptrend (close > SMA100), 2.5 ATR stop, exit close > SMA5; 2 MGC on US margin-call days | NEAR-MISS - failed p3 (Sharpe -0.32, 27 trades) + luck (family-wise p 0.97) | 0.56 / 1.08 / -0.32 (230 trades; buy-and-hold gold 0.09 / 0.89 / 2.26) | MGC $559 | $32 | ~3 sessions (max 10) | gold_dip/candidate.pine |
| 5 | asx_super: ASX IBS < 0.2 at 16:25 Sydney + 2nd contract in super-inflow windows | DEAD at the first screen (p1 robust 0.29 < 0.30) | best robust W3/Esma/S0/Q2: 0.38 / 1.18 / 0.10; plain ASX IBS 0.10-0.27 in p1 | - | - | 2-10 days | none |
| 1 | dip_book (four-market dip-limit book) | DEAD at the gate: the dip limit lost on gold and the ASX in every ungated mode | - | - | - | - | none |

## In plain words
- **Idea 3** is the find of this group. On the Nasdaq and S&P it is round 7's weekly flush (unchanged); the new parts
  are the breadth size (a second contract when another market also had a bad week that has already closed) and the
  US->ASX relay. The relay - buy the SPI at 10:10 Sydney on Monday after a weak S&P week - made about 34 SPI points (A$862 on 1 AP) a trade
  and was positive in all three periods; the ASX's OWN weekly flush was weak (Sharpe 0.23 overall) and gold's was
  flat (0.07), so "gold out" was picked. Breadth helped on the Nasdaq (B >= 3 weeks: $286 a trade vs $98-120). It
  fails only the luck tests: long-only rules make money on random days too in rising markets (the family's best
  placebo has a median Sharpe of 0.88), so its 1.13 is not clearly special. The drawdown order test also shows the
  real worst drop (33.6 R) is worse than 95% of reshuffles: losses cluster (2018, 2020 crash).
- A look-ahead bug in the declared breadth (the ASX leg used US/gold week closes that come ~15 h after its entry)
  was found after the first run and fixed by a dated addendum; the pick did not change.
- **Idea 4**: the uptrend gold dip worked 2013-2024 but lost in 2024-25 when gold went almost straight up (few dips,
  and the ones it bought kept falling first). The plain gold IBS dip (no trend) is ~zero (0.16 overall). Side
  finding (not this idea; tester t2's gold-night card): buying gold at every 17:00 New York close and selling at
  03:00 the next morning had Sharpe 1.07 / 1.03 / 2.58 in this data.
- **Idea 5**: the ASX IBS dip is weak at SPI costs (2.24 points), and thin 2013-2017 data (up to 124 skipped days a
  year) does not help. The inflow window did pick better dips (14.7 vs 1.8 points a trade inside vs outside) but
  the robust score is 0.29, just under the 0.30 screen: dead, no rescue.

## Luck and checks
Random walk: no edge (SYNTHETIC.md: OCO engine and the swing builders). Day-shift family (SWING): 120 versions
(12 + 84 + 24), 536 shifts. TRIALS.csv: 147 rows added 2026-12-24 (stage 2 of ideas 3-5 incl. the first idea-3 run
with the look-ahead, report rows, idea 2 on gold/ASX), on top of the 2026-12-23 rows. Markets built:
markets_info.json (gold 24h 3,374 sessions; ASX 2,802 kept, 452 skipped; ^AXVI covers 99.96% of ASX sessions).
