# R5-C results - round 5 ideas 4, 5, 6 on crypto (2026-12-17)

Rules, versions and pass bar: DECLARATION.md (written before any data; addendum 1 before results, addendum 2 after the
first run - the Turtle same-day order fix, stated openly). Data stops 31 Dec 2025; no 2026 file was downloaded or kept.

## How to read this
- Data: Binance spot daily bars, all 565 USDT coins incl. delisted ones (data.binance.vision), Aug 2017 - Dec 2025.
  Every number uses the same window, Sep 2018 - Dec 2025 (the first month the coin universe exists).
  Train = Sep 2018 - 2022 (settings picked here only). Test = 2023-2025 (main). p2 = Oct 2021-Jul 2024, p3 = Aug 2024-Dec 2025.
- Sharpe = return per unit of wobble, a year (0.5 decent, 1 good). Costs taken off: 0.1% per side (main), 0.2% (2x),
  perpetual futures 0.05% + real Binance funding (+0.01%/8h where none existed).
- $ figures: per $10,000 account, fixed size (not compounded). "Worst drop" is compounded.
- "Placebo" = the day-shift luck test: the strategy's exact in/out pattern slid to random other dates (1,000 times).
  If timing matters, the real dates beat the slid ones. "Family" = the best of ALL that idea's versions per slide.

## Baselines (Sep 2018 - Dec 2025)
| | Sharpe train / test | p2 / p3 | CAGR | Worst drop |
|---|---|---|---|---|
| Buy-and-hold BTC | 0.64 / 1.42 | 0.52 / 0.70 | 41% | 77% |
| Buy-and-hold ETH | 0.84 / 0.79 | 0.38 / 0.28 | 38% | 79% |
| Equal-weight top-20 coins (monthly, point-in-time) | 0.45 / 0.42 | -0.18 / 0.10 | 3% | 90% |

## Idea 6 - Turtle System 1 and 2 on BTC and ETH (30 versions; all 30 positive in train AND test)
Long only on spot, 1% of equity per N per unit, max 1x. Orders worked through 1-hour bars (addendum 2).
| Version (BTC+ETH 50/50) | Sharpe train / test | p2 / p3 | Test at 2x / perp | CAGR (test) | Worst drop all / test | $/yr test | Trades |
|---|---|---|---|---|---|---|---|
| S1 20/10, 2N, 4 units, skip rule (source) | 1.13 / 1.49 | 1.02 / 1.03 | 1.44 / 1.46 | 38% (41%) | 25% / 16% | $3,751 | 99 |
| S2 55/20, 2N, 4 units (source) | 1.20 / 1.13 | 0.51 / 1.41 | 1.10 / 1.06 | 39% (31%) | 28% / 23% | $3,121 | 67 |
| Pick: S1, 3N stop, 1 unit, no skip | 1.40 / 1.20 | 1.02 / 0.60 | 1.15 / 1.06 | 16% (13%) | 9% / 9% | $1,240 | 104 |
- Per year S1 source (% of account): 2018 -7, 2019 +23, 2020 +145, 2021 +51, 2022 -11, 2023 +54, 2024 +63, 2025 +12.
  BTC alone: test 1.47 (p3 0.82); ETH alone: test 1.16. Worst month -7.3%; longest losing run 11 trades; 34% winners.
  Without the best 1% of trades the total falls from +499% to +364% (still strong); without the best 1% of days Sharpe 0.38.
- Long/short on perps is WORSE in the test years (S1 0.75, S2 0.76): shorts helped in 2018/2022, lost in 2025.
- Skip-rule check: it removed 44 trades averaging +3.1% (kept trades +8.0%) - it drops weaker trades, but they were
  still winners; without it S1 is better in train (1.44) and about equal in test (1.43).
- Luck: placebo p = 0.011 alone, family-wise 0.056 (fails the 0.05 bar by a hair); S2 0.009 / 0.073; pick 0.013 / 0.061.
  t-test per trade p(Bonferroni) = 1 (few, very uneven trades); on daily returns BTC S1 p(Bonf) = 0.08.
  Block bootstrap: test Sharpe 95% range 0.23 - 2.62 (above zero); better than holding BTC: not proven (p = 0.47).
  Deflated Sharpe (all 280,723 TRIALS.csv rows) 0.98 - passes. Trade-order reshuffle: worst drop 76% of the trade-sum
  vs median 73%, 95% range up to 118% - normal.

## Idea 5 - BTC above SMA(50) else cash, and alt coins filtered by BTC (42 versions; all 28 BTC versions positive)
| Version | Sharpe train / test | p2 / p3 | Test at 2x / perp | CAGR (test) | Worst drop all / test | $/yr test | Trades |
|---|---|---|---|---|---|---|---|
| BTC SMA50 (source) | 1.16 / 1.57 | 0.82 / 0.86 | 1.51 / 1.42 | 60% (64%) | 58% / 27% | $5,607 | 74 |
| Pick: BTC SMA100, 20% stop | 1.24 / 1.19 | 0.90 / 0.92 | 1.15 / 1.03 | 56% (47%) | 39% / 36% | $4,559 | 49 |
| Alt top-20 when BTC > SMA50 (source) | 1.02 / 0.47 | 0.22 / 0.02 | 0.43 / 0.39 | 32% (11%) | 63% / 62% | $2,651 | - |
| Pick: alt + own close > SMA50 | 1.14 / 0.73 | 0.25 / 0.53 | 0.67 / 0.65 | 39% (24%) | 55% / 39% | $2,971 | - |
- Per year BTC SMA50: 2018 -19, 2019 +82, 2020 +314, 2021 +127, 2022 -50, 2023 +140, 2024 +78, 2025 +4.
  Worst month -18%; 24% winners, longest losing run 11 trades. Without the best 1% of trades the sum falls 710% -> 296%.
- The 20% stop never triggered (the SMA exit always came first), so the pick = plain SMA100.
- Alt filter check: the alt exposure removed by the own-SMA rule earned 0.02%/day vs 0.35%/day for what was kept - it
  does remove the weak part. Alts are still far behind BTC.
- Luck: BTC SMA50 placebo p = 0.004 alone, family-wise 0.096 (fails); bootstrap test 95% range 0.40 - 2.67; beats
  holding BTC: not proven (p = 0.35); deflated Sharpe 0.89; trade t-test weak (most profit from a few long trends).

## Idea 4 - Donchian ensemble (Zarattini/Pagani/Barbon 2025), exact paper rules (72 versions; all positive in train and test)
Universe = top 20 Binance coins by 30-day median USDT volume (point-in-time, 365 days listed, $2M min; the paper used
CoinMarketCap volume over 21,616 coins from 2015 - declared approximation; no market caps needed).
| Version | Sharpe train / test | p2 / p3 | Test at 2x / perp | CAGR (test) | Worst drop all / test | $/yr test |
|---|---|---|---|---|---|---|
| Portfolio B=20, 9 lookbacks, 20% threshold (paper) | 0.93 / 0.90 | 0.40 / 0.69 | 0.84 / 0.82 | 7% (7%) | 13% / 8% | $713 |
| Pick: B=5, fast lookbacks 5-60, no threshold | 1.26 / 1.11 | 0.70 / 0.52 | 1.00 / 1.03 | 12% (11%) | 15% / 11% | $1,103 |
| BTC alone, paper settings | 1.26 / 1.06 | 0.81 / 0.40 | 1.00 / 0.90 | 18% (18%) | 20% / 12% | $1,761 |
| ETH alone, paper settings | 1.29 / 0.65 | 0.54 / 0.25 | 0.60 / 0.50 | 15% (8%) | 15% / 15% | $888 |
- Paper claim: portfolio Sharpe 1.57, 18% a year (2015-Mar 2025). Here: 0.92 and 7% a year - the 25% vol target per coin
  leaves the account mostly in cash (average exposure 0.08x, never above 0.32x; the paper's own portfolio vol was only 9%), and Binance-only coins from 2018 miss
  the paper's 2015-2017 years. It never needed leverage (0% of days above 1x).
- Per year paper portfolio: 2018 0, 2019 +1, 2020 +17, 2021 +20, 2022 -6, 2023 +13, 2024 +12, 2025 -3. Longest losing run 7 months.
- Luck: portfolio placebo p = 0.21 alone / 0.61 family-wise (timing not shown to matter); deflated Sharpe 0.35.
  BTC alone 0.017 / 0.30; pick 0.032 / 0.26. All fail the family-wise test.

## Random-walk check (simulator must show no edge, no costs)
40 random coins x 3,000 days, 5-minute paths. Turtle S1 t = -1.3, S2 -2.1, SMA50 -1.4, ensemble slow -0.1, all -1.8,
fast -2.7 on that one path set; 6 fresh path sets for the fast ensemble gave t = +0.8, +0.8, +0.2, -0.7, -0.9, -2.0 (about
zero on average). No positive edge anywhere; the small negatives come from the declared pessimistic same-bar order.

## Verdict
None holds up fully: all fail the family-wise luck test. Three pass everything else -> "PASSED all but the luck test":
Turtle S1 (narrowest miss, 0.056), Turtle S2 (0.073), BTC SMA50 (0.096). Donchian ensemble (single BTC) passes the rest
but with a weak p3 (0.40) and no edge over holding BTC on Sharpe. Paper portfolio: passes the rest, clearly fails luck (0.61).
Alt version of idea 5 fails (test 0.47, p3 0.02). Nothing beat buy-and-hold BTC by a proven margin; the gain is
mainly much smaller drops (Turtle S1 25% vs 77%).
Candidate scripts (not compiled here): idea6_turtle_candidate.pine, idea5_sma_filter_candidate.pine,
idea4_donchian_ensemble_candidate.pine.
