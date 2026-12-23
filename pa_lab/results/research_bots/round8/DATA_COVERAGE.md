# Round 8 gold / ASX data coverage (made by scripts/research_bots/round8/r8_data_check.py)

Made 2026-12-23 02:47 UTC.

## ASX (AUSIDXAUD), local time Australia/Sydney
- 10,976 minutes, 2013-01-07 00:00:00+00:00 .. 2013-02-06 23:58:00+00:00 UTC (local 2013-01-07 11:00:00 .. 2013-02-07 10:58:00); price 4698.0 .. 4942.0

```
          minutes  local_days  day_sessions_>=80%
ts_event                                         
2013        10976          25                  16
```

### Gaps over 60 h (3; over 5 days: 0)
```
   last bar (local)    next bar (local)  hours
2013-01-10 10:59:00 2013-01-14 11:00:00   96.0
2013-01-18 10:59:00 2013-01-21 11:00:00   72.0
2013-01-26 07:58:00 2013-01-28 23:59:00   64.0
```

### Local half hours with bars on more than half of the days, per year
- 2013: 44 of 48 half hours; quiet: 08:00, 08:30, 09:00, 16:30

### Day session ('09:50', '16:30') local: 22 days; minutes per day quantiles 1%=17, 5%=55, 50%=273, 95%=320
- first bar times: {'09:50': 14, '11:00': 5, '09:52': 1, '10:50': 1}
- last bar times: {'16:29': 16, '10:59': 4, '16:28': 1, '10:58': 1}
- short day sessions (<80% of the median minutes): 6; latest 15:
```
      date   n         first_local          last_local
2013-01-08  55 2013-01-08 09:52:00 2013-01-08 10:59:00
2013-01-10  57 2013-01-10 09:50:00 2013-01-10 10:59:00
2013-01-14 210 2013-01-14 11:00:00 2013-01-14 16:29:00
2013-01-18   7 2013-01-18 10:50:00 2013-01-18 10:59:00
2013-01-30  60 2013-01-30 09:50:00 2013-01-30 10:59:00
2013-02-07  63 2013-02-07 09:50:00 2013-02-07 10:58:00
```

- cache: 37 day files, 17 empty (404); empty weekdays inside the span: 0
- minutes with high == low: 38.3%; median tick volume 0.0001415

