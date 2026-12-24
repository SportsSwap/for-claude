# Idea 16 - Post-FOMC drift in the direction of the 2-year yield move - RESULTS (R8-T4, 2026-12-23) - US PART

**Fate (MES/MNQ): NEAR-MISS - passes the first screen but fails p3 (only 2 trades Aug 2024 - Dec 2025, slightly
negative) and the luck test (random non-Fed days with the same rule do about as well).** Gold and SPI legs (report
only, run 2026-12-24 with the unchanged MES pick) are at the end: they do not change the verdict.

Rules: DECLARATION.md (written before any data was read) and ../COMMON_DECLARATION.md. Tables: full.md. All versions:
all_versions.csv; old years: gate_all_versions.csv; trades: trades_pick_MES.csv / trades_pick_MNQ.csv. Script:
candidate.pine.

## The idea in plain words
On each scheduled Fed day, look at whether the US 2-year Treasury yield fell or rose that day (the bond market's
verdict on the decision). The papers say stocks then drift for 2-3 weeks in the "easier money" direction. The pick:
if the 2-year yield FELL on the Fed day, buy at the 16:00 New York close and sell 15 trading days later (3 weeks).

## Versions run (30 per market: 24 "yield move" + 6 "bad news"; MES pick, MNQ unchanged)
- Positive real-cost Sharpe: p1 18 of 30 (MES) / 23 (MNQ); p2 28 / 30; p3 only 2 / 2; all three periods: 2 (MES).
- Stops (3 x ATR) were worse in all 12 pairs (p1 and 2013-2025). Shorts after a yield RISE helped in 8 of 12 pairs
  in p1 but only 4 of 12 over 2013-2025. 5-day holds lost on average in p1 (mean MES Sharpe -0.15).
- Old years 1994-2012 (S&P daily, MES cost): every "yield move" version made a small profit (Sharpe 0.03-0.28);
  the pick +8.5% over 72 trades (Sharpe 0.06). The gate is passed, weakly.

## p1 pick: yield fell (any amount), long only, hold 15 days, no stop
| period | trades | Sharpe MES | Sharpe MNQ | $ MES | $ MNQ |
|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 33 | 0.67 | 0.81 | +5,176 | +8,572 |
| p2 Oct 2021 - Jul 2024 | 14 | 0.91 | 0.89 | +5,242 | +9,800 |
| p3 Aug 2024 - Dec 2025 | 2 | -0.03 | -0.01 | -849 | -1,567 |
Holding the index (Sharpe p1/p2/p3): MES 0.85 / 0.59 / 0.96, MNQ 1.10 / 0.53 / 0.96 - this is not better.

- Costs hardly matter (large average trade): 2x cost MES 0.65 / 0.90 / -0.03; bad fills 0.65 / 0.90 / -0.03;
  0.02% 0.68 / 0.91 / -0.03; NES view 0.64. Entered one day LATER (report-only): MES 0.93 / 0.94 / -0.19.
- Dollars, 1 contract, real cost, Dec 2012 - Dec 2025: **MNQ about $1,285 a year** (49 trades, average **$343 a
  trade**, 67% winners, worst month -$3,182, worst drop -$3,182, longest losing streak 3, without the best 1%
  $14,013 of $16,805). **MES about $732 a year** (average $195, worst drop -$1,611). NNQ about $128 a year.
- Buys only (the pick has no shorts). Per year (MNQ $): 2013 -275, 2014 +754, 2015 +193, 2016 +565, 2017 -331,
  2018 +731, 2019 +2,301, 2020 +3,525, 2021 +1,110, 2022 -354, 2023 +3,252, 2024 +6,560, 2025 -1,226.
- Deepest open loss inside one hold: -15% (May 2022); the median trade's worst point -1.8%.
- Bigger surprises did NOT drift more: net % a trade by |z| quintile 1.78, 1.41, 2.28, 0.50, 0.09 (smallest to
  biggest). That is the opposite of the papers' story and points to plain market drift.

## Luck tests
- Placebo DATES (same rule on random non-Fed, non-CPI/NFP days, same count a year, 1,000 draws, all 30 versions):
  declared statistic (2021-2025 Sharpe) single p 0.29, **family-wise p 0.82**; whole 2013-2025 single p 0.11,
  family-wise 0.39. Random 3-week longs on ordinary days did about as well.
- Placebo SIGNS (random long/short on the true Fed days): family-wise p 0.75 (2021-2025), single p 0.005 over
  2013-2025 (this mostly says "long beats random long/short in a rising market").
- t-test on net % per trade (98 trades, both markets): t 4.23, Bonferroni over 60 rows p 0.003 - but the t-test
  only says the trades made money, not that the Fed day matters; the placebo-date test is the fair null here.
- Deflated Sharpe 0.04 (287,250 trials in TRIALS.csv). Trade-order reshuffle (10,000): MNQ worst drop real $3,182,
  typical $3,441, 95% range up to $5,008. Random walk: the same code shows no edge (mean Sharpe 0.01).

## Why it fails
p3 Sharpe -0.03 on 2 trades (needs >= 0.5 and positive); fewer than 30 trades in p2 and p3; placebo-date p 0.82;
not better than holding the index. Holds 3 weeks (over your ~2-week preference; the 10-day version was weaker:
MES 0.38 / 0.78 / -0.14).

## Can the user place it from Sydney?
Yes, fully by hand: Fed days are Wednesdays; the 16:00 NY close is 08:00 (Nov-Mar) / 06:00 (Apr-Oct) Sydney on
Thursday. Check whether the 2-year yield (TVC:US02Y) fell that day, buy at the close, sell at the close 15 trading
days later. About 4 trades a year.

## Gold and SPI legs (report only, 2026-12-24; unchanged MES pick; tables in gold_spi_legs.md)
Same rule on the other markets: when the US 2-year yield FELL on a Fed day, buy and hold 15 trading days. Gold: buy at
the 17:00 New York close of the Fed day. SPI: buy at 10:10 Sydney the next morning (only full ASX sessions; 15 events
skipped, 5 of them in thin 2015), sell at the 16:29 close of the 15th ASX day. All 30 versions were run and logged.
TradingView-way fills: no targets or limits in this rule, so the numbers are the same.

| market | trades p1/p2/p3 | Sharpe p1 / p2 / p3 | $ a year, 1 contract | avg a trade | holding the market (Sharpe) |
|---|---|---|---|---|---|
| Gold MGC | 34 / 14 / 2 | 0.25 / -0.19 / 0.15 | +$130 | +$34 | 0.09 / 0.89 / 2.26 |
| SPI AP | 29 / 13 / 3 | 0.66 / 0.54 / -0.62 | +A$3,578 | +A$1,056 | 0.41 / 0.33 / 0.46 |

- Gold: weak and not better than holding gold; without its best trade it loses (-$149). Worst drop $3,468.
- SPI: looks like the US version (good p1/p2, bad p3: 2025 -A$12,632), worst drop A$13,595, mini SPI about A$706 a
  year. Positive versions on SPI: p1 28 of 30, p2 24, p3 0. It is long-only on a rising index - the US placebo-date
  test already showed ordinary 3-week longs do about as well.
- Random walk: the SPI-style entry (next-morning price, entry-day stop) shows no edge (random_walk_gold_asx.csv).
