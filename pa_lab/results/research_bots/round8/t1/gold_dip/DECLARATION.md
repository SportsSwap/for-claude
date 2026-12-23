# Idea 4 - Gold dip book + gold after a US stock shock day (SHORTLIST 4: C-S1 + P-H2 as versions) - DECLARATION

Declared 2026-12-23 by R8-T1 before any market data was read for it. Shared rules: ../COMMON_RULES.md (family SWING).
Merged card: S1 and H2 are declared versions of ONE idea (all 72 + 12 report rows counted for luck).

## Who pays
S1: short-term traders and trend funds trimming gold in an uptrend (physical / official buyers take the dip); on
equity margin-call days leveraged funds sell gold for cash and it comes back (used as a SIZE). H2: safe-haven buying
for days after a US equity shock (Baur & Lucey 2010).
## Data / session
Gold 24h day (close = 16:59 NY bar close); entries at that close; ES = Dukascopy USA500 RTH session of the same NY date
(close 16:00, known before 16:59).
## S1 rules (48 versions)
- Trend T: T0 none; T1 close > SMA100; T2 63-session return > 0.
- Dip D: D1 IBS < 0.2; D2 RSI(2) < 10.
- Entry at the 16:59 NY close. Size Q: Q1 1 MGC; Q2 = 2 MGC on a margin-call day = ES same-day RTH return
  <= -1.5 x ES sigma20 AND gold's day return < 0; else 1.
- Exit X: X1 first close above the prior day's high; X2 first close above SMA5; either capped at the 10th close.
- Stop S: S0 none; S1 resting 2.5 x ATR14 below entry.
Grid T3 x D2 x X2 x S2 x Q2 = 48. All S1 settings are categorical (T0/T1/T2 are different trend tests, not
steps), so the robust score uses as neighbours the versions that differ in ONE of {S, Q} (the risk and size
settings): own p1 Sharpe averaged with the S-flipped and the Q-flipped versions.
Main S1 version: T1 | D1 | X1 | S0 | Q1.
## H2 rules (24 versions + 12 report rows)
- Shock day d: ES RTH return <= -k x ES sigma20, k {2.0, 2.5} (ordered).
- Confirm C: C1 gold's day-d return > 0 (haven day); C0 none. Report-only C2: gold's day-d return < 0 (the
  dash-for-cash split, 12 rows).
- Buy 1 MGC at the 16:59 NY close of day d; hold H: H1 to the London open (close of the 02:59 NY bar next morning),
  H5 / H10 = the close of the 5th / 10th gold day after entry (ordered H1 < H5 < H10).
- Stop S: none / 2.5 x ATR14 resting.
Grid k2 x C2 x H3 x S2 = 24. Neighbours: k, H (ordered) and the S flip. Main H2 version: k 2.0 | C0 | H5 | S0.
## Pick
On p1 gold real-cost Sharpe, robust, across all 72 (S1 and H2 rows compete; >= 30 p1 trades needed - H2 rows will
likely have too few and then are reported only). Baselines reported side by side: buy-and-hold gold Sharpe; plain
gold IBS < 0.2 (T0|D1|X1|S0|Q1 is in the grid); for H2, the same hold H entered at EVERY 16:59 close (unconditional).
## Gate (Yahoo GC=F + ^GSPC daily, 2000-08 .. 2012-11)
S1 all 48 versions (Q2 uses ^GSPC daily return and sigma20); H2 H5/H10 versions (H1 needs an overnight price: not
gateable). Stops first on daily bars.
## Report extra
Margin-call-day trades alone (count, average) vs other dips; trades the trend filter removes and their result (also
after the pick, p2/p3); GVZ stretch as a further 2nd-contract signal (report only, counted); runs unchanged on NQ/ES
(report only). Hold: days. Sydney: decide and enter at 09:00 Sydney (summer) / 07:00 (winter) by hand.

## Addendum 2026-12-23 (before any gate or lab result was computed)
Gate survival is applied to each SOURCE separately (S1 rows with the S1 main version, H2 rows with the H2 main
version): a source whose main version loses at 0.02% in the gate, or with fewer than half of its gateable versions
positive, is dead and its rows are not run in stage 2 (they still count as trials). The other source goes on.
