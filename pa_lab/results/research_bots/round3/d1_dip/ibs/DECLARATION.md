# Idea 1: IBS (Internal Bar Strength) dip buy (SHORTLIST 1; scout_sites 1, scout_papers A2)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

Who pays us: late-day sellers who push the close to the day's low (MOC imbalances, liquidations, stop runs);
the buyer at the close supplies liquidity and is paid by the next-day bounce (Pagonidis 2013; Campbell, Grossman
& Wang 1993). Source has a short side (IBS > 0.8, mainly in downtrends), so a small short family is included.

## Rules
IBS = (C - L) / (H - L) of the signal day. Long: IBS < theta at the close -> buy at that close.
Trend filter (version): close > SMA(200). Short (source V-short): IBS > theta_s -> sell at the close;
filter (version): close < SMA(200).

## Versions
- Long: theta in {0.10, 0.15, 0.20, 0.25} x filter {off, on} x E71 = 8 x 71 = 568.
- Short: theta_s in {0.75, 0.80, 0.85, 0.90} x filter {off, on} x exits {time H 1/2/3/5; pdl cap 3/5; ibs (IBS<0.2)
  cap 3/5}, emergency stop k = 6 only = 8 x 8 = 64.
- Total 632. Ordered dims: theta, filter, H, k, R. Categorical: side, exit kind.

## Main (source) version for the gate
Long, theta 0.20, filter off, exit ibs (IBS > 0.8) with cap 15, emergency stop k = 6 (classic V1, no stop).

## Extra reports (CLAUDE.md item 6)
For the pick: IBS trades that RSI(2) < 10 would also have taken vs the rest; IBS trades on down days vs up days;
filter on vs the trades it removes.
