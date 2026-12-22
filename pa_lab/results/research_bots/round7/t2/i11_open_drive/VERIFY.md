# Idea 11 "opening drive" - independent check (r7verify, 2026-12-22)

I rebuilt the rule from DECLARATION.md alone, with my own code. I did not use t2's code for this:
scripts/research_bots/round7/verify/r7v_i11.py. The numbers are in verify_numbers.json. Data is Dukascopy NQ / ES
minutes to 31 Dec 2025 only (read inside the logged unlock). No 2026 data was used.

## Short answer
- **No look-ahead and no timestamp mistake.** I checked both my code and t2's.
- **t2's numbers reproduce.** The rule really does lean on the first minute after 09:35. That is in the data, not a
  bug. Whether real MNQ futures behave the same way cannot be checked in the lab, because it has no futures minute
  data. The checks below argue against a general price-feed delay, but they cannot rule out a quirk at the open.
- Verdict: it stands as "passed, but fragile". It is not a fluke of the code. The user's TradingView test on MNQ1!
  1-minute 2026 data is still the real test, and the timing must be automated.

## 1. Time stamps
- Each Dukascopy minute bar is stamped with the minute it STARTS. Proof: on jobs-report Fridays (news at 08:30:00)
  the big bar is the one stamped 08:30 (median range 17.1 points against 3.3 the minute before). On every day the
  opening jump sits in the bar stamped 09:30 (11.1 points against 3.6 for 09:29).
- So "the first 5 minutes" = the bars stamped 09:30 to 09:34. The signal uses the 09:34 bar's close, which is known
  at 09:35:00. The entry is the OPEN of the 09:35 bar, the first price after 09:35:00. That is honest.
- t2's code does the same: `m5 = g.c[:, 4] - g.o[:, 0]` and `entry = g.o[:, ebar]` with ebar = 5
  (r7t2_sims.py, open_drive_z / i11_trades). Its grid puts column 0 at 09:30 New York time
  (18:00 + 930 minutes, from r7t2_core.build_ext).
- Entering at the 09:34 bar's CLOSE (the last price before 09:35:00) gives the same result: Sharpe 0.66 / 0.70 / 2.10.
  The gap between the 09:34 close and the 09:35 open is only +0.06 points in the trade's direction. So no price
  from after 09:35:00 leaks in.
- The direction and size use only the 09:30-09:34 bars and the previous 20 days. The stop is 0.10 x ATR14, built
  from completed days only (t2 shifts it with `self.p = shift1(...)`). The target is 3 x the stop distance. Every
  value is known before the entry. The stop is checked before the target inside the same bar.
- Daylight saving: New York time is used throughout. The 09:30 bar falls at 13:30 UTC on 2,119 days and at 14:30 UTC
  on 1,159 days, which matches summer and winter time.
- Half-days (13:00 close): none are in either grid, because the data has no 15:59 bar on those days. So they are
  never traded. A TradingView script must still close the trade at the session end on those days.

## 2. Reproduced numbers (1 MNQ, real cost 1.12 points a round trip; Sharpe p1 / p2 / p3 / all)
| version | Sharpe | $ a year (all) |
|---|---|---|
| pick: entry at the 09:35 open | 0.64 / 0.70 / 2.10 / 0.83 | $490 (752 trades) |
| t2 reported | 0.68 / 0.70 / 2.10 / 0.85 | $495 (753 trades) |
| 2x cost | 0.09 / 0.54 / 1.99 / 0.44 | $361 |
| no cost | 1.18 / 0.86 / 2.21 / 1.21 | $618 |
| entry at the 09:34 close | 0.66 / 0.70 / 2.10 / 0.84 | $492 |
| entry at the 09:35 close (= 09:36 price) | 0.04 / 0.24 / 1.74 / 0.30 | $252 |
| entry at the 09:36 open | 0.01 / 0.24 / 1.52 / 0.25 | $216 |
| entry at the 09:37 open | -0.24 / -0.48 / 1.99 / -0.01 | $139 |
| S&P 500, 1 MES, pick | -0.56 / -0.49 / 1.53 / -0.25 | -$19 |

- Per year on MNQ is the same as t2's except 2015 (+$50 here, +$117 for t2). The small gap is the ATR warm-up: I did
  not use t2's Yahoo warm-up days. The touch-fill target gives the same result as the traded-through target.
- First minute: in p1 the average trade made 2.84 points before costs, and 1.66 of them came from 09:35-09:36
  (t2 said 1.67 of 2.91). In p2 the first minute gave only 0.12 points (the second minute gave 2.46). In p3 it gave
  0.65 points. So leaning on the first minute is mainly a p1 (2013-2021) effect.

## 3. Is the first-minute gain real, or a quirk of the price feed?
- On all days, with no size filter, the 09:35-09:36 minute moves in the direction of the first 5 minutes by
  0.005 x ATR. On big days it moves more: 0.012 x ATR for z 1.5-2.5 and 0.018 x ATR for z above 2.5. On small days
  it moves by about 0. After 09:36 that drift stops (about 0 for the 09:36-09:41 minutes).
- Random days: I took 200 random sets of days, each as many days as the rule trades, and entered at 09:35 in the
  direction of the first 5 minutes. The median p1 Sharpe was -0.01, the top 5% reached 0.52, and only 1% matched
  the pick. So the size filter does real work: this is not "every day goes on".
- If the feed lagged in fast markets, a fast minute would tend to carry on in the next minute. That is not what
  happens:
  - A 5-minute move later in the day (10:05, 10:35, 11:35, 13:35) does not predict the next minute (about 0).
  - Through the day, one minute's move and the next have a correlation of about 0 (median -0.004).
  - On jobs-report Fridays, the 08:31 minute moves AGAINST the 08:30 news minute (-1.2 points; -2.3 on big ones).
    A lagging feed would show the opposite.
  The small carry-on appears only in the minutes just after the open (correlation +0.03 to +0.09 at 09:34-09:36).
  That fits real opening momentum better than a broken feed. But Dukascopy is a CFD price, and the lab has no
  futures, QQQ or SPY minute data to compare it with, so a quirk at the open cannot be ruled out.
- On S&P 500 the same first-minute carry-on is weaker (0.002 x ATR on all days) and the rule loses money at MES cost.

## What this means for the user
The backtest is honest: no peeking and no off-by-one. But the profit depends on getting in at 09:35:00 on the dot.
One minute late cuts it to roughly nothing in 2013-2021, and two minutes late loses money in p1 and p2. Double the
costs and 2013-2021 is near zero. Only test it with an automated order on the 09:34 bar's close. In the TradingView
2026 check, compare the fill price with the 09:35 open: slippage at the open is the main risk.
