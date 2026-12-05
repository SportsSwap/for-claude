# Strategy search, round 2 (declared 2026-12-05, after seeing round 1's held-up list, before its shuffle tests
# finished and before running anything below)

Round 1: 19 of 98 picks held up and all 19 were long only, mostly trend-following or buy-the-dip on the index
itself. A long-only rule on a rising index can hold up just by being in the market, so round 2 adds a stricter
bar for long-only rules and tests ideas aimed at the two things round 1 hinted at (dips in an uptrend; when to be
in the market), plus the futures' overnight session.

Same data, periods, engine, costs, robust-score pick (period 1 only), "holds up" rule and 200-shuffle permutation
test as round 1. NEW for every long-only version: it must ALSO beat buy-and-hold's Sharpe in period 2 and in
period 3 ("beats B&H"). Survivor = holds up + beats B&H (if long only) + permutation p <= 0.05.

G1 Dip in an uptrend: close > SMA(T) and RSI(p) < x -> buy at the close; exit at the first close above SMA(e).
   T [50,100,200] x p [2,3,4] x x [5,10,15,25] x e [3,5,10]. Long only. fut 1h/4h/1D, stock 1h/1D.
G2 Down streak: buy after D down closes in a row, D [2,3,4,5]; filter close > SMA200 [off,on]; exit after H bars
   or the first up close, H [1,3,5,10]. Long only. fut 1h/4h/1D, stock 1h/1D.
G3 Futures night session (fut 15m): buy at the 16:00 ET close, sell at 03:00 / 08:00 / 09:30 ET;
   on [every day, after a down day (16:00 close below the previous 16:00 close), after an up day];
   [Mon-Fri, Mon-Thu]. Long only.
G4 Trend filter on the daily chart: long when close > SMA(N) [50,100,150,200,250] and (optional) the N-day
   return > 0 [off,on]. Long only. fut 1D, stock 1D. (The "10-month average" idea.)
G5 Short-term reversal (long/short): position = -sign(return over the last L bars), L [1,2,3,5,10], only when
   that return is bigger than z x its 100-bar standard deviation, z [0, 0.5, 1] (else flat).
   fut 1h/4h/1D, stock 1h/1D.
About 46 picks. Results go to all_versions_r2.csv / picks_r2.csv.
