# Idea 23 - Bear-Rally Fade (short hedge) - RESULTS (R7-T4, 2026-12-22)

**Status: DEAD at the first screen** (pick p1 Sharpe 0.15 < 0.3, pooled NQ + ES). No script. Numbers: REPORT_DATA.md,
stage2_versions.csv, GATE.md.

## Rule tested (32 declared versions)
When the index closes below its 200-day average (R1; R2 also needs VXN/VIX above its 1-year median), short the 16:00
close of a sharp up day (return >= 1 x 20-day volatility, close in the top 20% / 10% of the day). Out at the first
close below the 5-day average (max 5 closes) or after 2 closes; stop 2 or 3 x ATR above; target 2 x ATR or none.

## Steps
- Gate 1993-2012: survived (32/32 versions positive at 0.02% on ^NDX and ^GSPC; main Sharpe 0.43 / 0.25) - 2000-02 and
  2008 are its home ground.
- Stage 2 (Dec 2012 - Dec 2025): positive versions p1 20/32, p2 28/32, p3 32/32, but every Sharpe is small and p3 has
  only 1-2 trades (the index was rarely below its 200-day average). Pick R1 | q 0.9 | SMA5 exit | 3 ATR | no target:
  pooled 0.15 / 0.31 / 0.85; Nasdaq 0.18 / 0.32 / 0.85; S&P 0.11 / 0.25 / 0.85. Dead (p1 < 0.3), no rescue.

## Money of the pick (1 contract, real cost) - for information
MNQ: 37 trades in 13 years, +$5,195 total (about $397 a year), $140 a trade, worst month / drop -$2,736, win rate 54%,
hold 3.5 sessions (max 5). MES: 34 trades, +$2,696 ($206 a year). All sells. 2x cost / bad fills change little.

## Hedge judgement (the reason it was on the list)
| | Nasdaq | S&P |
|---|---|---|
| daily-pnl correlation with plain IBS / with the index | 0.00 / -0.19 | 0.00 / -0.21 |
| hedge $ in 2018 / 2020 / 2022 | +224 / +1,462 / **+3,019** | -152 / +1,570 / +1,142 |
| plain IBS $ in 2018 / 2020 / 2022 | +704 / +13,927 / +316 | -1,864 / +1,485 / +2,676 |
| Sharpe all years: IBS alone -> IBS + hedge | 1.57 -> 1.52 | 0.82 -> 0.80 |
| worst drop: IBS alone -> IBS + hedge | $3,966 -> $5,129 (worse) | $3,089 -> $2,301 (better) |
It did make money in 2022 (+$3,019 on 1 MNQ, the year the IBS dip earned only $316) and is uncorrelated with IBS, but
over the 13 years it lowers the combined Sharpe and on the Nasdaq makes the worst drop deeper (the Jan 2023 rebound
cost -$1,145; V-shaped recoveries hurt it). Not good enough as a standing hedge.
Luck (for the record): t-test p 0.70; day-shift single p 0.051 (shorts on random days lose, median -0.21), family-wise 1.00.
