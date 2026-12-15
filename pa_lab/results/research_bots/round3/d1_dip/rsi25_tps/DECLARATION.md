# Idea 4: RSI-25 with a second unit (Connors 2018) and TPS scale-in (Connors & Alvarez) (SHORTLIST 4; scout_sites 4, 5)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

New to the lab: the scale-in (buy more as the stretch deepens) and the RSI exits. Who pays us: as idea 1-3.
Two sub-rules, each judged separately at the gate. Always with close > SMA(200) at the first entry (source).

## 4a RSI-25
Close > SMA(200) and RSI(4) < x -> buy 1 unit at the close. Version "2 units": while in the trade, the first close
with RSI(4) < x - 5 adds a 2nd unit at that close (at most 2 units). Source exit (src): RSI(4) > 55.
Versions: x in {20, 25, 30} x units {1, 2} x exits (time H 1/2/3/5/7; pdh, ma5, ibs, rsi, src each cap 3/5/7/15;
all x k 6/3/2 = 75) = 450, plus the 8 R-target versions for units = 1 only (3 x 8 = 24). Total 474.
Ordered: x, units, H, k, R. Categorical: exit kind.

## 4b TPS (Time, Price, Scale-in), MNQ-sized ladder
Close > SMA(200) and RSI(2) < 25 on two closes in a row -> buy 1 unit at the close. Each later close BELOW the last
entry price adds units: ladder "1-1-2" adds 1, then 2 (max 4 units, 2 adds); ladder "1-1" adds 1 (max 2 units).
Source exit: RSI(2) > 70 (= the rsi kind). Versions: ladder {1-1, 1-1-2} x exits (time H 1/2/3/5/7; pdh, ma5, ibs,
rsi each cap 3/5/7/15; x k 6/3/2 = 63) = 126. Ordered: ladder, H, k. Categorical: exit kind.

The stop is k x ATR14 below the FIRST entry price and takes all units out; time caps count from the first entry.
Dollars are reported per position and per unit.

## Main (source) versions for the gate
4a: x = 25, 2 units, exit src (RSI(4) > 55) cap 15, k = 6.  4b: ladder 1-1-2, exit rsi cap 15, k = 6.
Total idea 4: 600 versions.
