# Idea 11: index short-term reversal, weighted 4-day contrarian MAC(5) - RESULTS (R3-D2, 2026-12-15)

**Fate: FAILS on both markets.** Strong in p1 (and in 1993-2012), but the Nasdaq pick lost money in both later periods
and the S&P pick lost in p2. The luck tests say the p1 picks look like normal best-of-144 luck.

Rules: DECLARATION.md (written before any data was read) and ../COMMON_RULES.md. Detail files: gate.md, screen.md,
full.md, *_all_versions.csv, trades_pick_NQ.csv / trades_pick_ES.csv.

## The idea in plain words
At each 16:00 New York close, add up the last 4 days' moves (today counts 4x, yesterday 3x, then 2x, 1x). After a big
weighted drop, buy; after a big weighted rise, sell (or stay flat in the long-only versions). Index-fund and ETF flows
push the whole index and the push fades, so the bounce is the reward. Versions: how big the move must be (k), long-only
or both ways, only when volatility is high (realised or VIX) or when the past year shows reversal, hold 1 or 3 days,
stops at 3 or 2 ATR.

## Steps
1. **Yahoo gate 1993-2012: passed.** Paper version (always in, both ways) at 0.02%: QQQ Sharpe 0.59, SPY 0.42.
   130 of 144 versions positive on QQQ, 139 of 144 on SPY.
2. **p1 screen (real cost):**
   - MNQ pick **k=0, long only, only when 20-day volatility is above its 1-year median, 1-day hold, 2 ATR stop**:
     p1 Sharpe 1.08, 136 trades. The paper version: p1 Sharpe 0.42 (costs eat 17% of its average gross trade).
   - MES pick **k=1.0 (big moves only), long only, any regime, 3-day hold, 2 ATR stop**: p1 Sharpe 0.71, 119 trades.
     The paper version: p1 0.23 (costs eat 34% of its average gross trade).
   - Positive in p1: 126/144 (NQ), 117/144 (ES).
3. **Full run (real cost):**

| market, pick | p1 Sharpe | p2 Sharpe | p3 Sharpe | $ a year p1 / p2 / p3 (1 contract) | holding the index p2 / p3 |
|---|---|---|---|---|---|
| MNQ, k=0 long rv_high 1 day 2ATR | 1.08 | -0.37 | -0.31 | +1,890 / -1,211 / -1,091 | 0.53 / 0.78 |
| MES, k=1 long 3 days 2ATR | 0.70 | -0.02 | 1.43 | +733 / -66 / +3,710 | 0.59 / 0.88 |

   - MNQ pick: worst month -$4,673, worst drop -$11,218, worst years 2022 (-$7,021) and 2025 (-$6,880).
   - MES pick: worst month -$1,608, worst drop -$5,039, worst year 2022 (-$4,532), best 2026 (+$5,321).
   - All trades of both picks are buys (long-only versions won the p1 pick), so these mostly earn the market's rise
     after dips; that is why "beats holding the index" is the key test, and they do not.
   - The high-volatility filter (MNQ pick): in p1 the removed calm-market trades lost (-$1,148) while the kept ones made
     +$10,978, but in p2 it flipped (removed +$2,175, kept -$3,364). The filter was luck in p1.
   - The paper's both-ways version: MNQ p2 0.09 / p3 -0.05; MES p2 0.76 / p3 -0.03. The VIX-high version did better on
     MNQ (p2 0.29, p3 0.77) but was not the p1 pick and is one of 144 tries.
4. **Luck tests:** MNQ shuffle family-wise p 1.000 (single 0.92); MES family-wise p 0.863 (single 0.21). t-tests p 1.0
   after the allowance for 864 trials. Deflated Sharpe: 66% (MNQ) and 35% (MES) chance the true Sharpe is above zero.

## Why it fails
MNQ: lost money in p2 and p3. MES: lost money in p2 (Sharpe -0.02), family-wise p 0.86, below holding the S&P in p2.
Not sent to the confirmation markets.

## Can the user place it from Sydney?
Hard: the decision is made at the 16:00 New York close nearly every day (06:00-08:00 Sydney); it needs an alarm or
automation. Doing it at 16:59 New York (no stops) kept most of the gross result in the backtest, but it does not matter
since the idea fails.
