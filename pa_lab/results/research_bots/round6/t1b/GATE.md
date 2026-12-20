# R6-T1b gate: Yahoo daily 1993-01-04 .. 2012-11-30 (old-years check)

Generated 2026-12-20 by r6t1b_run.py gate. ^NDX (Nasdaq) and ^GSPC (S&P) daily bars, daily-bar fills, 0.02% a round trip. Volume rules start when QQQ (1999-03) / SPY volume exists; idea 10 when IWM exists (2000-05). Noise-exit versions need minutes and are not run here. An idea dies if its MAIN version loses on either index, or fewer than half its versions make money on ^NDX.

| idea | verdict | main | NQ_main_sum% | NQ_main_sh | NQ_main_trades | ES_main_sum% | ES_main_sh | NQ_pos | ES_pos | first_trade_NQ |
|---|---|---|---|---|---|---|---|---|---|---|
| vol_dip | SURVIVES | sig=ibs0.3,r=1.5,gate=off,ctrl=0,kind=pdh,H=5,k=6.0 | 37.21 | 0.26 | 77 | 75.57 | 0.52 | 205/216 | 215/216 | 1999-04-14 |
| band_ibs | SURVIVES | n_h=10,n_r=25,m=2.5,theta=0.3,gate=off,kind=pdh,H=10,k=6.0 | 273.24 | 1.03 | 295 | 196.52 | 1.06 | 192/192 | 192/192 | 1993-02-08 |
| mfi_guard | SURVIVES | x=10,R=R1,H=5,F=F1 | 152.68 | 0.48 | 506 | 70.47 | 0.33 | 72/72 | 72/72 | 1999-03-22 |
| vix_fix | SURVIVES | ent=signal,ibsf=off,kind=ma5,H=5,k=6.0 | 237.64 | 0.87 | 369 | 116.89 | 0.72 | 48/48 | 48/48 | 1993-01-27 |
| vote3 | SURVIVES | V=4,size=flat,kind=ma5,H=7,k=6.0 | 167.75 | 0.69 | 213 | 120.43 | 0.72 | 24/24 | 24/24 | 2000-06-27 |
| noise_wash | SURVIVES | N=20,z=1.5,vix=off,kind=ma5,H=5,k=6.0 | 164.03 | 0.55 | 424 | 106.44 | 0.56 | 24/24 | 24/24 | 1993-01-04 |
| month_flow | SURVIVES | win=4-3,a_in=0.4,kind=ma5,H=5,k=6.0 | 281.35 | 0.95 | 515 | 98.06 | 0.51 | 24/24 | 24/24 | 1993-01-07 |

## Addendum 2026-12-20: noise-band washout on ETF bars (information only)

Yahoo ^NDX opens equal the prior close on most days before 2003 (^GSPC before 2008), so on the index the 'cash-session move' is really close to close in those years. The same versions on QQQ (from 1999-03) and SPY (from 1993-01) bars, which have real opens, 0.02% a round trip: QQQ versions positive 24/24, SPY 24/24; main version:

| market | version | trades | sum_0.02% | sh_0.02% |
|---|---|---|---|---|
| QQQ | N=20,z=1.5,vix=off,kind=ma5,H=5,k=6.0 | 314 | 125.80 | 0.56 |
| SPY | N=20,z=1.5,vix=off,kind=ma5,H=5,k=6.0 | 423 | 107.13 | 0.56 |
