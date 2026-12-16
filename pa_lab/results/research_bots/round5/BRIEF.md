# Round 5 brief (2026-12-16) - research batch sent by the user from another chat

Data to 31 Dec 2025 ONLY (2026 is the user's own TradingView test). Figures quoted are the sources' claims.
Lab rules (CLAUDE.md) apply: declare first, honest fills, real costs + dollars, luck tests, TRIALS.csv, no PA Lab
changes without the user's OK; failing only the luck test is not a scrap. Map (pa_lab/ontology/MEMORY.md) is a guide.

## Ideas (as sent)
1. Noise-area intraday momentum, MNQ (Zarattini/Aziz/Barbon "Beat the Market"). Bands = open x (1 +/- 14-day avg abs
   move from open at that time of day), gap-adjusted. Check at :00/:30 only; long above upper, short below lower;
   stop = tighter of band or VWAP; flat at close; size min(4x, 2%/14-day vol). Claim SPY 2007-24 net 19.6%/yr, Sharpe 1.33.
   (Overlap: the lab's QQQ noise band, near-miss; this adds :00/:30 checks, VWAP stop, vol sizing, MNQ.)
2. Last-30-min momentum, MNQ (Baltussen et al. JFE 2021): sign of prior close -> 15:30 ET return sets direction for
   15:30-16:00. (Overlap: Bot A late-day momentum, dead at first screen.)
3. Multi-horizon trend, NQ daily: S = mean(sign of 1, 3, 12-month returns), vol-target 10-15%.
4. Donchian ensemble, top coins daily (Zarattini/Pagani/Barbon 2025): lookbacks 5-360 days, enter on close at new
   high, trail at channel midpoint, 25% vol target per position, leverage cap 2x. Claim Sharpe > 1.5 net.
5. BTC above SMA(50) else cash; also an alt-coin filter.
6. Turtle System 1 (20/10-day Donchian) and 2 (55/20), 2N ATR stop, N-based sizing, on MNQ, BTC, ETH.
7. Control: 5-min opening range breakout on MNQ. Two replications found ~0 after costs; a big edge here means the
   fill/cost model is off.

## Testing (as sent)
- MNQ: ~$1.50 per side commission + 1 tick slippage per side (main for this round; the lab's usual 1.12-point
  round trip also shown). Binance spot 0.1%/side; futures 0.05% taker + funding. Rerun everything at 2x costs.
- Keep a ledger of every variant (incl. the 13 of round 4) for a deflated Sharpe: results/research_bots/TRIALS.csv.
- Match the luck test to the strategy: direction-shuffle placebos always fail long-only systems, so use a
  day-shift placebo for those (plus the lab's slot-shuffle where it fits).
- Full rules for 16 strategies, an S/R zone algorithm and the test battery are in the user's report "Trading
  strategy research for bots" (to be pasted in later).
