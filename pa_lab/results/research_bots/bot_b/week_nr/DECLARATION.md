# Idea 8: narrow WEEK, then a bracket on its high/low for the next week - declared 2026-12-14, before its data

Source: Crabel's narrow-range idea on weekly bars. Related to idea 2 (daily NR7, which died at the daily screen), so
this is NOT a rescue of idea 2: a separate, declared idea on a different time frame, counted as its own trials.
Reason: volatility clustering means quiet weeks are followed by bigger weeks; stop-loss orders beyond a small, widely
watched weekly range push the break (Osler). For a sleeper: ONE set of orders a week, placed on the weekend.
Shared rules: ../COMMON_RULES.md (including the "path" fill addendum).

## Rule
Weeks = Monday-Friday calendar weeks of daily bars (holidays: whatever days the week has). Setup week (completed):
"NR4w" = its high-low range is the smallest of the last 4 weeks (itself included), or "inside" = its high <= the
previous week's high and its low >= the previous week's low. Next week, from its first day to its last day, one
cancels the other: buy-stop at the setup week's high, sell-stop at its low. Protective stop: "opp" = the other side of
the setup range, or "mid" = its middle. Exit: "fri" = the close of the week's last day; "t2" = target 2 x risk, else
the close of the week's last day. Both touched on the same day = the worse order of events.
Minute stage (if it survives): orders placed Monday 08:00 New York (Sunday/Monday evening in Sydney), live until
Friday 16:00, exit Friday 15:59 close.

## Versions (8): setup {NR4w, inside} x stop {opp, mid} x exit {fri, t2}.  MAIN version: NR4w, opp, fri.
Judged by the shared rules; buys and sells reported separately.
