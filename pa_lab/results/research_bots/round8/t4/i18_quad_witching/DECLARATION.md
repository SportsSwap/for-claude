# Idea 18 - Quad-witching Friday: fade the settlement open on NQ/ES (scout_social 9) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Why: index futures and options settle on the Friday opening prints (SOQ); hedges are unwound into the open, pushing
price, which is then released through the day (Stoll & Whaley 1987; "tent-shaped" SOQ reversal).

## Days
- Quarterly: 3rd Friday of Mar/Jun/Sep/Dec (if an NYSE holiday, the Thursday before). Monthly: 3rd Friday of every
  month (same holiday rule); monthly includes the quarterly days. Half days excluded.
## Rules
- Signal sig {open5 = price(09:35)/RTH open(09:30 bar open) - 1, overnight = RTH open / previous 15:59 close - 1}.
- Entry time {09:35, 10:00}: at the entry price (close of the bar before), go AGAINST the sign of the signal
  (signal up -> short, down -> long); signal exactly 0 -> no trade.
- Exit at 15:55 (close of the 15:54 bar).
- Stop {none, 1.0 x ATR14 (prior completed day) from entry}, touch / gap-through fills.
- Days {quarterly, monthly}.
- Axes (ordered): days (2) x sig (2) x entry (2) x stop (2) = 16 versions per market.
## Pick
Pooled MES + MNQ (both must agree), robust p1 score, >= 20 pooled p1 trades (quarterly days give ~70 pooled p1 trades).
Report each market apart, quarterly vs other-monthly days apart, and the same rule on all ordinary Fridays (baseline).
## Luck
Placebo dates: random non-OPEX Fridays (no CPI/NFP/FOMC days, no half days), same count per year, 1,000 draws,
family-wise over 16; Bonferroni t; deflated Sharpe; MC; random-walk run.
## Hold, Sydney
~6 hours. 09:35 NY = 01:35 Sydney (Nov-Mar, asleep: automation) / 23:35 (Apr-Sep, by hand); exit 15:55 NY = 07:55 /
05:55 Sydney (time exit order or alert).
