# Idea 14 - NQ-vs-ES overnight-gap reversal pair, open to close (S-5) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md.

Reason: market-closure reversal (Della Corte, Kosowski & Wang 2015): overnight moves made on thin liquidity are
partly reversed in the day session; the RELATIVE overnight gap (NQ vs beta x ES) strips out the market's direction.

## Rules (days in both grids)
- At the 09:31 price (close of bar 0): rN = NQ / NQ prior 16:00 close - 1, rE likewise for ES.
  beta = slope of NQ on ES daily close-to-close returns over the previous 60 grid days; g = rN - beta x rE;
  s = std of g (computed the same way at 09:31) over the previous 60 days.
- If g > +k x s: short NQ, long ES; if g < -k x s: long NQ, short ES. Entry at that 09:31 close (honest timing: the
  signal uses the 09:31 price and the entry is at that close). No stop.
- Exit (grid): 16:00 close, or 12:00 (close of bar 149).
- Legs (grid): "pair" = 1 MNQ against n MES, n = max(1, round(beta x MNQ notional / MES notional)) at the prior
  closes ($2 x NQ vs $5 x ES); "nq" = the NQ leg alone (1 MNQ).
- Cost: MAIN on every leg (1.12 pts per MNQ + 0.75 pts per MES, four sides); 2x and bad fills likewise.
- Sharpe: daily $ pnl / (MNQ notional at entry) in %.
- Grid (declared order): k {0.5, 1.0, 1.5} x exit {16:00, 12:00} x legs {pair, nq} = 12.
- Not run: the optional Russell (M2K) leg (Dukascopy Russell starts 2019-03, too short for p1).

## Pick, screen, pass bar
Robust p1 score at MAIN cost. Screen/pass bar as COMMON (the pair is not run "unchanged on ES": it already uses
both; the "nq" legs are mirrored as an "es"-only leg report).
