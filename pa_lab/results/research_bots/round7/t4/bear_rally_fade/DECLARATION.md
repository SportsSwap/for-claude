# Idea 23 - Bear-Rally Fade, short hedge (SHORTLIST 23, scout_designs.md C-S3) - DECLARATION

Declared 2026-12-22 by R7-T4 before any market data was read. Family rules: ../COMMON_RULES.md.

## Reason (who pays us)
In a downtrend with high fear, sharp up days are mostly short covering and dealer re-hedging, while volatility-target
funds (low allowed exposure when realised volatility is high) and de-risking institutions sell into strength.
Shorting those spikes is paid by the forced buyers. It is meant as a HEDGE for 2018 Q4 / 2020 / 2022-type years.

## Rules (decided at the 15:59 close), short only
- Regime R1: close < SMA200. R2: close < SMA200 AND the implied-vol index's PRIOR close > the median of its 252
  closes before that (VXN for Nasdaq where it exists, else VIX; VIX for the S&P).
- Signal: IBS >= q AND ret >= +1.0 x sigma20.
- Sell 1 at the close.
- Exit (grid): SMA5 = first later close below the SMA5, capped at the 5th close; or 2C = out at the 2nd close.
- Stop (grid): resting k x ATR14 above entry, k in {2, 3}.
- Target (exit/risk grid): none, or a resting buy limit at entry - 2 x ATR14.

## Grid (32 versions)
R {R1, R2} x q {0.8, 0.9} x exit {SMA5, 2C} x stop {2, 3 ATR} x target {2 ATR, none}.
Ordered: q, stop, target (2 ATR < none). Categorical: R, exit.
Main version (gate rule): R1, q 0.8, SMA5, 2 ATR, no target.
Judged on pooled NQ + ES (few trades).

## Hedge judgement (reported, does not change the pass bar)
Daily-pnl correlation with plain IBS (long) and with holding the index; results in 2018, 2020 and 2022; IBS + this
hedge (1 MNQ each) vs IBS alone: Sharpe, worst drop, 2022 dollars.

## Expected
5-10 trades a year, clustered; hold 1-5 days. Fully hand-placeable at the NY close. How it could fail: V-shaped
recoveries start with exactly these spikes; shorting fights the index's upward drift (lab shorts usually lost).

## Pass bar
../COMMON_RULES.md "Holds up".
