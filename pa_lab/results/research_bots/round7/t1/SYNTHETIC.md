# R7-T1 random-walk run (luck test e)

Every version of all seven ideas on 8 synthetic driftless random-walk minute markets (lab_checks.random_walk_bars, 24-hour weekdays, 1100 days each, price ~10,000, 0.25 tick, sessions 09:30-16:00 built the same way as the lab data; VIX/VXN values come from the real Yahoo dates and so carry no information about the walk). 'Excess' = gross return per trade less the walk's own realised drift over the bars held (otherwise a long-only rule just shows the walk's trend). t is over the 8 independent market means. No edge = excess near 0, |t| small, about half of the gross Sharpes positive, and real-cost Sharpes below zero.

| idea | versions x markets | mean excess bp/trade | t over 8 markets | share gross Sharpe > 0 | median Sharpe real cost | best Sharpe real cost |
|---|---|---|---|---|---|---|
| close_pressure_fade | 288 | 1.43 | 1.08 | 0.56 | -0.05 | 1.39 |
| dip_limit_day | 4776 | 3.02 | 1.30 | 0.61 | 0.12 | 1.68 |
| fear_night | 64 | -0.21 | -0.26 | 0.47 | -0.64 | 1.42 |
| last_hour_fade | 96 | -1.69 | -0.64 | 0.49 | -0.06 | 1.08 |
| pre_holiday | 48 | 9.44 | 1.58 | 0.71 | 0.30 | 1.26 |
| weak_close_night | 3584 | -0.22 | -0.16 | 0.51 | -0.07 | 1.91 |
| weak_mornings | 144 | 0.46 | 1.02 | 0.46 | -0.19 | 1.32 |

Extra check (idea 2, the best result): three idea-2 versions (the pick's settings without the gate with exits X1
and X2, and k 0.5 / W2 / X3 / stop 1 ATR) on 24 more independent random walks: mean excess -0.44, -0.61 and -1.21
bp a trade (t -0.6, -0.6, -0.9). No bias from the limit-fill rule.
