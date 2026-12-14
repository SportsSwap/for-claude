# Bot B ideas: higher-timeframe levels (written 2026-12-14, before any test was run)

Goal: a level-based rule for MNQ, like the Daily Fair Value Gap, whose orders can be placed before bed
(about 08:00 New York = 00:00 Sydney in summer, 22:00 in winter), that wins in ALL periods. Sources below are
idea sources and reasons; none is proof. Ideas are listed in order of how strong the reason is.

"Before bed" here means: the orders are worked out from completed bars and placed at or before 08:00 New York.
Rules that close at 16:00 New York need a timed "flatten" (most futures platforms and TradingView-to-broker
links can do it); that is flagged where it applies.

## 1. Failed breakout of an N-day low/high ("Turtle Soup Plus One", Raschke & Connors, Street Smarts 1995)
- Rule idea: a day closes at a new N-day low (and the previous N-day low was at least 3 days earlier). Next day a
  buy-stop sits at that earlier low; if price climbs back through it, buy; stop under the new low; target a
  multiple of the risk or a time exit. Shorts are the mirror image.
- Who loses and why: traders who sell the break of an obvious low (breakout sellers) and long holders whose
  stop-loss orders sit just beyond it. Osler (J. Finance 2003) found stop-loss orders cluster just beyond
  obvious levels and their execution makes prices overshoot ("price cascades"); when the cascade is spent and
  price recovers the level, those sellers are trapped and buy back. They keep doing it because putting stops
  just past the obvious low is the textbook habit.
- Before bed: yes, one buy-stop with its stop and target attached (a bracket), worked out from the daily close.
- Links: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf (Osler 2001/2003);
  https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf (Osler, stop-loss cascades);
  https://www.tradingview.com/script/28gN99Tw-Turtle-Soup-Indicator (rule description only).

## 2. Narrow-range day, then a bracket breakout of its high/low (Crabel 1990, NR7 / inside day)
- Rule idea: after the narrowest day of the last 7 (NR7) or an inside day, place a buy-stop just above its high and
  a sell-stop just below its low (one cancels the other); stop on the other side; exit at the close or a target.
- Who loses and why: volatility is mean-reverting, so a very quiet day is usually followed by a bigger one;
  sellers of short-dated options and range traders who fade the quiet range get run over, and stop-loss orders
  resting just beyond the small range (Osler) push the break further. Habit: selling quiet markets feels safe.
- Before bed: yes, an OCO pair of stop orders with brackets. Exit at 16:00 needs a timed flatten.
- Links: https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7 ;
  https://store.traders.com/-v07-c05-orb-pdf.html (Crabel, Stocks & Commodities 1989).

## 3. "Oops": a gap beyond yesterday's low/high that comes back through it (Larry Williams)
- Rule idea: if price is below yesterday's (regular-hours) low before the open, place a buy-stop at yesterday's low;
  if it trades back through it, buy; stop below; exit at the close. Mirror for a gap above yesterday's high.
- Who loses and why: overnight traders react to news in a thin market (Lou, Polk & Skouras 2019: separate overnight
  and daytime clienteles; Polk et al. 2026: the market mean-reverts in the day against overnight moves driven by
  household sentiment), and the New York open itself tends to reverse (Boyarchenko, Larsen & Whelan 2023:
  08:30-10:00 returns negative on average). Retracing through yesterday's low traps the gap sellers.
- Before bed: yes at 08:00 New York the gap is visible in the futures; one buy-stop (or sell-stop) bracket.
  Exit at 16:00 needs a timed flatten.
- Links: https://personal.lse.ac.uk/polk/research/TugOfWar.pdf ;
  https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf ;
  https://ungeracademy.com/?p=7737 (informal backtest, idea source only).

## 4. Fade yesterday's high/low with limit orders (range-edge mean reversion)
- Rule idea: before bed, a sell limit a little above yesterday's high and a buy limit a little below yesterday's
  low; stop beyond; target back to yesterday's close (or a multiple of risk); out at the close.
- Who loses and why: Osler's take-profit orders cluster AT obvious levels and turn prices; daily index returns
  have been mostly mean-reverting since the 2000s. Breakout buyers at yesterday's high pay us. (This is the
  opposite bet to idea 2, so both are counted as separate trials.)
- Before bed: yes, two limit orders with brackets.
- Links: https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.html (Osler 2000, published
  support/resistance levels interrupt intraday trends in FX).

## 5. Round numbers (Osler 2003; Bhattacharya, Holden & Jacobsen 2012)
- Rule idea: limit orders at the nearest round level (e.g. multiples of 100 Nasdaq points) to fade the first touch;
  stop a little beyond (where stop-losses cluster).
- Who loses: liquidity demanders who buy just below / sell just above round numbers (Bhattacharya et al. estimate
  ~$1 billion a year in US stocks) and take-profit orders at round levels.
- Before bed: yes, limit brackets.
- Weakness: the evidence is for FX and single stocks; for an index the "roundness" depends on its price level, so a
  1993-2012 daily screen is not like for like. Low priority.
- Links: https://ideas.repec.org/a/bla/jfinan/v58y2003i5p1791-1819.html ;
  https://ideas.repec.org/a/inm/ormnsc/v58y2012i2p413-431.html

## 6. The lab's Daily Fair Value Gap on the never-used 1993-2012 years (reference measurement)
- Not a new idea: the lab's exact rule, daily version, to learn whether 2013-21 (break-even) or 2024-26 (good)
  is the odd period. One version only. Counted as a trial.

## 7. Nearness to the 52-week high (Li & Yu, J. Financial Economics 2012)
- Index near its 52-week high predicts HIGHER returns (anchoring: traders under-react near the anchor); near its
  all-time high predicts lower returns. Before bed: yes (a daily-close decision).
- Not run: as a trading rule it is market timing (in or out of a long position); the lab already tested trend
  timing (round 1 F2 Donchian, round 2 G4 trend filter) and published timing rules (paper_strategies); none beat
  holding. Too close to work already done. Link: https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:401-419

## 8. Options-expiry pinning (Ni, Pearson & Poteshman 2005; Golez & Jackwerth 2012 for S&P futures)
- On expiry day prices drift toward big strikes because option dealers rebalance hedges.
- Not run: monthly expiries give ~12 trades a year, so p3 (27 months) cannot reach the 30-trade minimum, and
  weekly/daily expiries changed the effect after 2016-2022. Link: https://ideas.repec.org/a/eee/jfinec/v78y2005i1p49-87.html

## 9. Overnight drift after a down day (Boyarchenko, Larsen & Whelan, RFS 2023)
- Not run: the lab tested it (strategy_search round 2, G3 night session) and the authors themselves report the
  drift disappeared in 2021-25 (https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/).

## 10. Gap fade to yesterday's close
- Not run: the lab tested it (round 1, F10 gap fade/follow at 09:35): p1 Sharpe 0.14 on Nasdaq, below the 0.3 screen.

## Also noted (not levels, for Bot A): Baltussen, Da, Lammers & Martens (JFE 2021), intraday momentum from option
dealers' gamma hedging: https://www3.nd.edu/~zda/intramom.pdf . Trading-range-break rules (Brock, Lakonishok &
LeBaron 1992) failed out of sample after 1987 (Sullivan, Timmermann & White 1999; Bajgrowicz & Scaillet 2012:
https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Bajgrowicz_Scaillet.pdf),
a warning that simple level rules on the index tend to fade once known.

## Order of testing
1 Turtle Soup, 2 NR7 bracket, 3 Oops, 4 prior-day fade, 6 FVG reference, 5 round numbers (if time).

## Addendum 2026-12-14 (after the daily screens of ideas 1-4 and 6: all died)
- Idea 7 added: break of yesterday's high/low with stop orders (pdhl_break). Prompted by idea 4's result (fading the
  levels lost far more than on random walks), so its 1993-2012 screen is not independent; flagged in its declaration.
- Idea 8 added: weekly narrow-range bracket (week_nr), one set of orders per week.
- Idea 5 (round numbers) not run: for stock indices the evidence is contested (Donaldson & Kim 1993 found DJIA
  barriers; later work correcting the digit-uniformity assumption found little or none:
  https://mpra.ub.uni-muenchen.de/40960/1/MPRA_paper_40960.pdf), and limit-order fades (idea 4) already lost badly.

## Addendum 2026-12-14 (lab assistant's next step: 3 remaining ideas, minute-data-only levels)
- Idea 9 on_range: overnight (18:00-07:59) range break or fade, orders at 08:00 New York (before bed).
- Idea 10 ib_range: first-hour range break or fade at 10:30 (needs automation; break side related to round 1 F7).
- Idea 11 weekend_gap: weekly open vs Friday close, fade or follow at the Sunday reopen.
First screen for these: minute p1 at real MNQ cost (Sharpe < 0.3 = dead). That brings Bot B to 10 tested ideas.
