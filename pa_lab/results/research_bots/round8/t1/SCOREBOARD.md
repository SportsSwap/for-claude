# R8-T1 scoreboard (2026-12-23) - PARTIAL (gold / ASX minute data still downloading; see PROGRESS.md)

Data to 31 Dec 2025 only. Real costs: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt). Best to worst.

| # | idea | status | real-cost Sharpe p1 / p2 / p3 | $ a year, 1 contract | avg $ a trade | hold | script |
|---|---|---|---|---|---|---|---|
| 2 | dip_oco: after a weak close, OCO buy limit 0.5 ATR below + buy stop 0.25 ATR above, flat at 16:00 | NEAR-MISS - not better than holding the index; failed Bonferroni + deflated Sharpe (day-shift p 0.018 passed) | pooled NQ+ES 0.73 / 0.58 / 1.19; NQ 1.12 / 0.67 / 1.18; ES 0.11 / 0.38 / 1.15 | MNQ $1,505 (2x cost $1,391, bad fills $1,427, NNQ $139); MES $434 | MNQ $30, MES $9 | ~5 hours (day trade) | dip_oco/candidate.pine |
| 3 | weekly_flush4 (4-market weekly flush + breadth size + US->ASX relay) | survived the gate; stage 2 WAITING for gold/ASX minutes (US legs re-run = round 7: MNQ $1,768/yr, $165 a trade) | - | - | - | 3-10 days | - |
| 4 | gold_dip (S1 gold dip book + H2 gold after a US shock day) | survived the gate (both sources); stage 2 WAITING for gold minutes | - | - | - | 1 night - 10 days | - |
| 5 | asx_super (ASX IBS dip + super-inflow 2nd contract) | survived the gate (plain port 0.34, sized 0.45 on ^AXJO 2001-12); stage 2 WAITING for ASX minutes | - | - | - | 2-10 days | - |
| 1 | dip_book (four-market dip-limit book) | DEAD at the gate: the dip limit lost on gold and the ASX in every ungated mode | - | - | - | - | none |

## Idea 2 in plain words
On the Nasdaq the OCO pair is in a trade on 96% of weak-close days (664 of 690), about 51 trades a year, 59% winners.
The stop leg made most of the money (437 trades, 14.5 pts avg); 220 stop fills were at a gapped-up open. The IBS
signal matters: the same orders after other closes lost (-5.5 pts a trade on the Nasdaq, negative in every period).
But simply buying the 09:30 open after the same weak close made about the same (15.1 vs 14.8 pts a trade), so the
resting orders are mostly a convenient way in. On the S&P it is thin ($9 a trade; "bad fills" leave $244 a year).
Losing years on MNQ: 2013, 2015, 2019 (small). Worst month -$2,418, worst drop -$3,895, longest losing streak 6.
Sydney: fully resting orders placed after the 16:00 NY close (08:00 Sydney summer / 06:00 winter); the 16:00 exit is
by hand in summer (08:00) or a timed / market-on-close order in winter.

## Luck and checks
Random-walk: no edge (SYNTHETIC.md). TRIALS.csv: 64 stage-2 rows + 1 baseline + 266 gate / check rows logged.
