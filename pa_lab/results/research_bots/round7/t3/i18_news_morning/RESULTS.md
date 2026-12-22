# Idea 18 - CPI / jobs-report morning (bracket, 09:45 follow, noise area on event days, 08:30 straddle) - RESULTS

R7-T3, 2026-12-22. **Fate: NEAR-MISS - the 09:45 follow passes the first screen (pooled p1 0.71) but LOST money in p2
(Oct 2021 - Jul 2024) and the luck test says random non-news days do about as well (p 0.79).** The bedtime bracket and
the release-candle straddle lost in every period; the noise area on news days was no better than on other days.

Rules: DECLARATION.md and ../COMMON_DECLARATION.md. Tables: full.md. All versions: all_versions.csv. Trades:
trades_pick_MES.csv / _MNQ.csv. Script: candidate.pine.

## The idea in plain words (the pick)
On CPI and jobs-report days, at 09:45 New York: if the market is already up by at least a quarter of a normal day's
range (ATR) from yesterday's close AND above the 09:30 open, buy (mirror for shorts). Stop at the other end of the
09:30-09:45 range, target 2 x the risk, else out at 16:00.

## Versions run (20 per market, MES and MNQ, pooled for the pick)
| family | what | pooled real-cost Sharpe p1 / p2 / p3 (range over versions) |
|---|---|---|
| A bedtime bracket (08:25 OCO, bad fills) | stop orders k x typical move away, stop at the 08:25 price | -1.97..-1.00 / -1.14..-0.51 / -2.21..-1.43 (all lose) |
| B 09:45 follow | as above (g 0.25 / 0.5 ATR; 16:00 or 2R) | 0.52..0.71 / -0.15..0.18 / 1.21..1.51 |
| N noise area on event days | round-5 rule only on CPI/NFP, FOMC or all three | -0.57..0.34 / 0.44..1.13 / -0.39..1.16 |
| S 08:30 straddle (bad fills) | 08:00-08:29 range or the 08:30 candle, 2R / 3R / none | pre-range -0.19..0.05 / 1.30..1.67 / 0.97..1.15; candle -1.37..-1.26 / all negative |
Positive (pooled): 9 of 20 in p1, 11 in p2, 12 in p3, 6 in all three. Of those 6, only the two B versions with
g 0.5 ATR also pass 0.3 in p1 (0.52 / 0.18 / 1.21 and 0.59 / 0.10 / 1.25), and both are far below 0.5 in p2.
The pre-release-range straddle was strong in 2021-2025 but about zero in 2013-2021: the "older years are the real test".

## Results of the pick (B, g 0.25 ATR, 2R target; real cost)
| period | trades MES / MNQ | Sharpe MES | Sharpe MNQ | pooled | $ MES | $ MNQ |
|---|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 77 / 72 | 0.48 | 0.76 | 0.71 | +680 | +1,788 |
| p2 Oct 2021 - Jul 2024 | 26 / 24 | -0.24 | -0.06 | -0.15 | -290 | +66 |
| p3 Aug 2024 - Dec 2025 | 17 / 15 | 1.02 | 1.77 | 1.51 | +854 | +2,778 |
- Costs matter on MES (small average trade): 2x cost pooled 0.57 / -0.21 / 1.48; bad fills 0.57 / -0.21 / 1.47;
  0.02% 0.75 / -0.18 / 1.47; NNQ cost (MNQ) 0.68 / -0.09 / 1.76; NES cost (MES) 0.13 / -0.39 / 0.93.
- Dollars on 1 contract: **MNQ about $354 a year** (111 trades, average **$42 a trade**, worst month -$389, worst drop
  -$773, longest losing streak 5, without the best 1% $3,167); **MES about $95 a year** (120 trades, average $10, worst
  drop -$461). 1 NNQ: about $33 a year. Buys MNQ +$2,538 (74), sells +$2,094 (37).
- Hold time: median 50-60 minutes, at most about 6.5 hours (in by 09:45, out by 16:00). A day trade.

## Luck tests
- Placebo dates (the same 20 versions on 1,000 sets of random non-news days, same count per year): p2+p3 single p 0.11,
  **family-wise p 0.79** (fails); whole period family-wise p 0.052.
- Noise area by day type (MNQ, avg net % per trade): CPI/NFP days +0.03 / +0.14 / +0.17%, non-event days +0.01 /
  +0.05 / -0.01% (p1 / p2 / p3) - news days a little better, but on few trades; FOMC days lost in p1.
- t-test (231 trades): Bonferroni over 40 versions p 0.15. Deflated Sharpe ~0.
- Trade-order reshuffle: MNQ real worst drop $773, 95% range up to $1,189.
- Random walk: no positive edge; the stop-order families come out slightly negative on random data (the worst-case
  same-candle rule and tick rounding cost a little), so their real results are if anything a bit understated.

## Why it fails
p2 Sharpe negative (-0.15 pooled; needs >= 0.5 and positive), placebo p 0.79. Fails "works on the S&P too" at NES cost.

## Can the user place it from Sydney?
09:45 New York = 23:45 Sydney Apr-Oct (awake: by hand) but 01:45 Nov-Mar (asleep: automation). Stop and target are
resting orders; the 16:00 exit needs a timed close. About 8-9 trades a year per market.
