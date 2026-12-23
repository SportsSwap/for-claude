# Idea 18 - Quad-witching Friday: fade the settlement open (NQ/ES) - RESULTS (R8-T4, 2026-12-23)

**Fate: NEAR-MISS - profitable in all three periods but fails the declared luck test (2021-2025 placebo p 0.40),
has far too few trades (4 a year; 22 / 12 pooled trades in p2 / p3) and p2 is weak (Sharpe 0.18).** Over all
13 years the real witching days beat the best of the 16 versions on random Fridays (family-wise p 0.037).

Rules: DECLARATION.md (written before any data was read). Tables: full.md. All versions: all_versions.csv.
Trades: trades_pick_MES.csv / trades_pick_MNQ.csv. Script: candidate.pine.

## The idea in plain words
Four times a year (third Friday of March, June, September, December) index futures and options settle on the
opening prices. Hedges are unwound into the open, which pushes price; the push is then released. The pick: at
10:00 New York go AGAINST the overnight move (gap up -> short, gap down -> long), stop 1 x the 14-day average range,
out at 15:55.

## Versions run (16 per market, pooled MES + MNQ for the pick)
- Positive pooled real-cost Sharpe: p1 10 of 16, p2 11, p3 8, all three periods 4 (all four are quarterly
  "overnight move" versions; entry 09:35 or 10:00, stop or not - they agree).
- Fading the first 5 minutes did nothing; adding the other monthly expiry Fridays made it weaker (p2 negative).
- Baseline: the same rule on ordinary (non-expiry) Fridays LOSES (MES -0.09%, MNQ -0.13% a trade; Sharpe -0.7
  to -0.8), so whatever is there belongs to the witching days.

## p1 pick: quarterly days, fade the overnight move, enter 10:00, stop 1 x ATR14, exit 15:55
| period | trades MES / MNQ | Sharpe MES | Sharpe MNQ | pooled | $ MES | $ MNQ |
|---|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 33 / 34 | 0.45 | 0.53 | 0.49 | +878 | +1,585 |
| p2 Oct 2021 - Jul 2024 | 11 / 11 | 0.14 | 0.20 | 0.18 | +134 | +255 |
| p3 Aug 2024 - Dec 2025 | 6 / 6 | 1.15 | 1.32 | 1.25 | +670 | +1,310 |
Holding the index (Sharpe p1/p2/p3): MES 0.85 / 0.59 / 0.96, MNQ 1.10 / 0.53 / 0.96.

- Costs: 2x cost pooled 0.45 / 0.14 / 1.23; bad fills (+2 ticks a side) 0.44 / 0.13 / 1.23; 0.02% 0.51 / 0.15 /
  1.23; NNQ/NES view 0.43 / 0.12 / 1.23.
- Dollars, 1 contract, real cost, Dec 2012 - Dec 2025: **MNQ about $241 a year** (51 trades, average **$62 a trade**,
  57% winners, worst month -$244, worst drop -$644, longest losing streak 4, without the best 1% $2,466 of $3,150).
  **MES about $129 a year** (50 trades, average $34, worst drop -$288, streak 7). NNQ about $23 a year.
- Buys vs sells: MNQ buys +$1,201 (23) / sells +$1,949 (28); MES buys +$562 / sells +$1,119. Both sides positive.
- Per year (MNQ $): 2013 -32, 2014 +53, 2015 -143, 2016 -2, 2017 -88, 2018 +557, 2019 +105, 2020 +1,149, 2021 +8,
  2022 +575, 2023 -365, 2024 +763, 2025 +563. Little before 2018.
- Hold about 6 hours (10:00 -> 15:55), a day trade.

## Luck tests
- Placebo dates (same rules on random ordinary Fridays - no expiry, CPI, NFP or Fed days - same count a year,
  1,000 draws, all 16 versions): declared statistic (2021-2025 Sharpe) single p 0.05, **family-wise p 0.40**
  (fails); whole 2013-2025 single p 0.003, **family-wise p 0.037**.
- t-test on net % per trade (101 trades, both markets): t 2.62, p 0.010; Bonferroni over 32 rows p 0.33.
  Deflated Sharpe ~0. Trade-order reshuffle (10,000): MNQ worst drop real $644, typical $464, 95% up to $763.
- Random walk: the same code on random minutes shows no edge (mean Sharpe -0.17, i.e. no false profit).

## Why it fails
Declared luck test p 0.40 (needs 0.05); 4 trades a year (p2 22 and p3 12 pooled trades, under 30); p2 Sharpe 0.18;
weaker risk-adjusted than holding the index. It is the cleanest "real but rare" effect in this group.

## Can the user place it from Sydney?
10:00 NY = 02:00 Sydney (Nov-Mar: asleep - TradingView alert to the broker) or 00:00 (Apr-Sep: by hand before bed).
The stop is a resting order; the 15:55 exit (07:55 / 05:55 Sydney) needs a timed close or an alert.
