"""R6-T1b: write candidate.pine for every idea whose pick passed the first screen (round-6 BRIEF Pine rules), with the
lab numbers filled in from <idea>/pick_summary.json.

    python -I scripts/research_bots/round6/t1b/r6t1b_pine.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[4] / "results" / "research_bots" / "round6" / "t1b"

COMMON_TOP = '''//@version=6
strategy("{title}", shorttitle="{short}", overlay=true, initial_capital=10000, margin_long=0, margin_short=0,
     max_bars_back=500, commission_type=strategy.commission.percent, commission_value=0.003, slippage=1,
     process_orders_on_close=true)

{inputs}
stopK   = input.float({k}, "Emergency stop (x ATR 14 of the days; 0 = no stop)", minval=0)
maxDays = input.int({H}, "Sell at the 16:00 close of this day at the latest", minval=1)

sessTz = input.string("America/New_York", "Regular-hours time zone", group="The day")
sStart = input.int(570, "Regular hours start (minutes after midnight; 570 = 09:30)", group="The day")
sEnd   = input.int(960, "Regular hours end / decision time (minutes after midnight; 960 = 16:00)", group="The day")
sideIn = input.string("Auto", "Nasdaq or S&P side data", options=["Auto", "Nasdaq", "S&P 500"], group="Side data",
     tooltip="Auto: Nasdaq for NQ / MNQ / QQQ / NDX charts, S&P 500 for everything else.")

// ---- Position size: works on any symbol ----
sizeMode = input.string("Auto", "Position size", options=["Auto", "1 contract/share", "% of equity"], group="Position size")
sizePct  = input.float(100.0, "% of equity", minval=0.1, maxval=100, group="Position size",
     tooltip="Auto = 1 contract on futures; this % of equity on stocks, ETFs, indices and coins.")
orderQty() =>
    mode = sizeMode == "Auto" ? (syminfo.type == "futures" ? "1 contract/share" : "% of equity") : sizeMode
    float q = 1.0
    if mode == "% of equity"
        raw = strategy.equity * sizePct / 100 / (close * syminfo.pointvalue)
        q := syminfo.type == "crypto" ? math.floor(raw * 1e6) / 1e6 : math.max(1, math.floor(raw))
    q

if timeframe.isweekly or timeframe.ismonthly
    runtime.error("Use an intraday chart (1-30 minutes best) or a daily chart.")

isIntra = timeframe.isintraday
minOf(t) => hour(t, sessTz) * 60 + minute(t, sessTz)
dayKey(t) => year(t, sessTz) * 10000 + month(t, sessTz) * 100 + dayofmonth(t, sessTz)
// candles used to build each 09:30-16:00 day: the chart's own on intraday charts, 30-minute candles on daily charts
ltf = isIntra ? timeframe.period : "30"
isNasdaq = sideIn == "Nasdaq" or (sideIn == "Auto" and (str.contains(syminfo.ticker, "NQ") or str.contains(syminfo.ticker, "QQQ") or str.contains(syminfo.ticker, "NDX")))
homeEtf  = isNasdaq ? "NASDAQ:QQQ" : "AMEX:SPY"
otherEtf = isNasdaq ? "AMEX:SPY" : "NASDAQ:QQQ"
ivSym    = isNasdaq ? "CBOE:VXN" : "CBOE:VIX"

// ---------- 09:30-16:00 day of any symbol, built from candles (arrays); values are the day so far
rthDay(array<int> aT, array<float> aO, array<float> aH, array<float> aL, array<float> aC, array<float> aV) =>
    var int   k  = na
    var float o_ = na
    var float h_ = na
    var float l_ = na
    var float c_ = na
    var float v_ = na
    if array.size(aT) > 0
        for i = 0 to array.size(aT) - 1
            t = array.get(aT, i)
            m = minOf(t)
            if m >= sStart and m < sEnd
                kk = dayKey(t)
                if na(k) or kk != k
                    k  := kk
                    o_ := array.get(aO, i)
                    h_ := array.get(aH, i)
                    l_ := array.get(aL, i)
                    v_ := 0.0
                h_ := math.max(h_, array.get(aH, i))
                l_ := math.min(l_, array.get(aL, i))
                c_ := array.get(aC, i)
                v_ += nz(array.get(aV, i))
    [k, o_, h_, l_, c_, v_]

// ---------- small array helpers
pushCap(array<float> a, float v, int cap) =>
    array.push(a, v)
    if array.size(a) > cap
        array.shift(a)
lastMean(array<float> a, int n) =>
    float s = na
    sz = array.size(a)
    if sz >= n
        s := 0.0
        for j = sz - n to sz - 1
            s += array.get(a, j)
        s := s / n
    s
lastMax(array<float> a, int n) =>
    float s = na
    sz = array.size(a)
    if sz >= n
        s := array.get(a, sz - n)
        for j = sz - n to sz - 1
            s := math.max(s, array.get(a, j))
    s
lastStd(array<float> a, int n, bool pop) =>
    float s = na
    m = lastMean(a, n)
    sz = array.size(a)
    if not na(m) and n > 1
        float q = 0.0
        for j = sz - n to sz - 1
            q += math.pow(array.get(a, j) - m, 2)
        s := math.sqrt(q / (pop ? n : n - 1))
    s

// home market day: on intraday charts from the chart's own candles, on daily charts from 30-minute candles
[lT, lO, lH, lL, lC, lV] = request.security_lower_tf(syminfo.tickerid, ltf, [time, open, high, low, close, volume])
hTa = isIntra ? array.from(time) : lT
hOa = isIntra ? array.from(open) : lO
hHa = isIntra ? array.from(high) : lH
hLa = isIntra ? array.from(low) : lL
hCa = isIntra ? array.from(close) : lC
hVa = isIntra ? array.from(volume) : lV
[hK, dO, dH, dL, dC, dV] = rthDay(hTa, hOa, hHa, hLa, hCa, hVa)

// decision point = the candle that ends at 16:00 (intraday) / every daily bar that has a 09:30-16:00 day
bool decide = false
if isIntra
    mo = minOf(time)
    mc = minOf(time_close)
    decide := mo >= sStart and mo < sEnd and (mc == sEnd or (mc > sEnd and mo < sEnd)) and hK == dayKey(time)
else
    decide := array.size(lT) > 0 and not na(dC) and hK == dayKey(array.get(lT, array.size(lT) - 1))
{side}
// ---------- day history (arrays, so every timeframe works)
var closes = array.new_float()
var highs  = array.new_float()
var trs    = array.new_float()
float prevC = na
float prevH = na
float ibs   = na
float atr14 = na
float sma5  = na
float sma200 = na
if decide
    prevC := array.size(closes) > 0 ? array.get(closes, array.size(closes) - 1) : na
    prevH := array.size(highs) > 0 ? array.get(highs, array.size(highs) - 1) : na
    float tr = na(prevC) ? na : math.max(dH - dL, math.abs(dH - prevC), math.abs(dL - prevC))
    pushCap(closes, dC, 300)
    pushCap(highs, dH, 300)
    if not na(tr)
        pushCap(trs, tr, 30)
    ibs    := dH != dL ? (dC - dL) / (dH - dL) : na
    atr14  := lastMean(trs, 14)
    sma5   := lastMean(closes, 5)
    sma200 := lastMean(closes, 200)
'''

COMMON_TRADE = '''
// ---------- trades, only at the day's decision point (the 16:00 close)
var float stopPx = na
var int   daysHeld = 0
inTrade = strategy.position_size > 0
if inTrade and decide
    daysHeld += 1
    if exitNow or daysHeld >= maxDays
        strategy.close("Dip", comment = exitNow ? "{exit_word}" : "time")
if inTrade and stopK > 0
    strategy.exit("Stop", "Dip", stop=stopPx)
if not inTrade and decide and buySig and not na(atr14)
    stopPx := stopK > 0 ? dC - stopK * atr14 : na
    daysHeld := 0
    strategy.entry("Dip", strategy.long, qty=orderQty(){units})
    if stopK > 0
        strategy.exit("Stop", "Dip", stop=stopPx)

plotshape(buySig and not inTrade, "Buy signal (16:00 close)", shape.triangleup, location.belowbar, color.new(color.green, 0), size=size.small)
plot(inTrade and stopK > 0 ? stopPx : na, "Emergency stop", color.new(color.red, 40), style=plot.style_linebr)
'''

ETF_SIDE = '''
// ---------- side ETF day ({what})
[eT, eO, eH, eL, eC, eV] = request.security_lower_tf(homeEtf, ltf, [time, open, high, low, close, volume])
[eK, eDo, eDh, eDl, eDc, eDv] = rthDay(eT, eO, eH, eL, eC, eV)
sameE = eK == hK
'''

IV_SIDE = '''
// ---------- implied vol: the PRIOR day's close only (VIX/VXN settle after the 16:00 decision)
ivPrev = request.security(ivSym, "D", close[1], lookahead=barmerge.lookahead_on)
var ivs = array.new_float()
bool ivStretch = false
if decide and not na(ivPrev)
    pushCap(ivs, ivPrev, 20)
    m10 = lastMean(ivs, 10)
    ivStretch := not na(m10) and ivPrev >= 1.05 * m10
'''

MFI_BLOCK = '''
var etp = array.new_float()
var emf = array.new_float()
float mfi2 = na
if decide
    tp = sameE ? (eDh + eDl + eDc) / 3 : na
    pushCap(etp, tp, 5)
    pushCap(emf, sameE ? tp * eDv : na, 5)
    n = array.size(etp)
    if n >= 3
        float pos = 0.0
        float neg = 0.0
        bool okM = true
        for j = n - 2 to n - 1
            a = array.get(etp, j)
            b = array.get(etp, j - 1)
            f = array.get(emf, j)
            if na(a) or na(b) or na(f)
                okM := false
            else if a > b
                pos += f
            else if a < b
                neg += f
        mfi2 := okM ? (pos + neg > 0 ? 100 * pos / (pos + neg) : 50.0) : na
'''

IDEAS = {
    "vol_dip": {
        "short": "Volume dip", "name": "Volume-confirmed dip",
        "inputs": '''ibsMax = input.float(0.20, "Buy when IBS is below", step=0.05)
rvMin  = input.float(1.2, "...and the ETF's volume is at least this x its 20-day average", step=0.1)
exitMa = input.int(5, "Sell at the first close above this many days' average", minval=1)''',
        "side": ETF_SIDE.format(what="QQQ for Nasdaq, SPY for S&P: today's volume vs the prior 20 days"),
        "logic": '''
var vols = array.new_float()
float relVol = na
if decide
    v = sameE ? eDv : na
    base = lastMean(vols, 20)
    relVol := not na(v) and not na(base) and base > 0 ? v / base : na
    pushCap(vols, v, 25)
buySig = decide and not na(prevC) and dC < prevC and not na(ibs) and ibs < ibsMax and not na(relVol) and relVol >= rvMin
exitNow = decide and dC > lastMean(closes, exitMa)
''', "exit_word": "strength", "k": 6.0, "H": 10,
        "rules": ["At the 16:00 close buy when the day closed DOWN (below yesterday's close), IBS = (close - low) / (high - low)",
                  "  of the 09:30-16:00 day is below 0.20, AND the side ETF's volume (QQQ for Nasdaq, SPY for S&P) is at least",
                  "  1.2 x its average of the previous 20 days. Sell at the first later 16:00 close above the 5-day average, or",
                  "  at the close of day 10. Emergency stop 6 x ATR(14) of the days below the entry."]},
    "band_ibs": {
        "short": "Band + IBS", "name": "Lower band + IBS",
        "inputs": '''nHigh  = input.int(10, "Band: highest high of this many days", minval=1)
nRange = input.int(20, "Band: average day range of this many days", minval=1)
mult   = input.float(2.0, "Band: this many average ranges below the high", step=0.25)
ibsMax = input.float(0.25, "...and IBS below", step=0.05)
ibsOut = input.float(0.80, "Sell at the first close with IBS above", step=0.05)''',
        "side": "",
        "logic": '''
var rngs = array.new_float()
float band = na
if decide
    pushCap(rngs, dH - dL, 40)
    hh = lastMax(highs, nHigh)
    ar = lastMean(rngs, nRange)
    band := na(hh) or na(ar) ? na : hh - mult * ar
buySig = decide and not na(band) and dC < band and not na(ibs) and ibs < ibsMax
exitNow = decide and not na(ibs) and ibs > ibsOut
''', "exit_word": "strength (IBS)", "k": 6.0, "H": 10,
        "rules": ["Band = highest 09:30-16:00 high of the last 10 days - 2.0 x the average day range (high - low) of the",
                  "  last 20 days. At the 16:00 close buy when the close is below the band AND IBS is below 0.25. Sell at",
                  "  the first later close with IBS above 0.80, or at the close of day 10. Emergency stop 6 x ATR(14)."]},
    "mfi_guard": {
        "short": "MFI-2 guarded", "name": "MFI-2 guarded",
        "inputs": '''mfiMax = input.float(10, "Buy when the ETF's 2-day MFI is below", step=1)
useReg = input.bool(true, "Skip when below the 200-day average AND 20-day volatility is in its top 20% of the year")''',
        "side": ETF_SIDE.format(what="QQQ for Nasdaq, SPY for S&P: 2-day money flow index") + MFI_BLOCK,
        "logic": '''
var rets = array.new_float()
var rvH  = array.new_float()
bool skip = false
if decide
    if not na(prevC) and prevC > 0
        pushCap(rets, math.log(dC / prevC), 30)
    rv20 = lastStd(rets, 20, false)
    q80 = array.size(rvH) >= 252 ? array.percentile_linear_interpolation(rvH, 80) : na
    skip := useReg and not na(sma200) and dC < sma200 and not na(rv20) and not na(q80) and rv20 > q80
    if not na(rv20)
        pushCap(rvH, rv20, 252)
buySig = decide and not na(mfi2) and mfi2 < mfiMax and not skip
exitNow = decide and not na(prevH) and dC > prevH
''', "exit_word": "above prior high", "k": 0.0, "H": 10,
        "rules": ["At the 16:00 close buy when the 2-day Money Flow Index of the side ETF (QQQ for Nasdaq, SPY for S&P) is",
                  "  below 10, EXCEPT when the index is below its 200-day average AND its 20-day volatility is above the 80th",
                  "  percentile of the previous year (the regime guard). Sell at the first later close above the prior day's",
                  "  high, or at the close of day 10. No stop (the lab pick had none). Needs ~14 months of days to warm up."]},
    "vix_fix": {
        "short": "VIX Fix dip", "name": "Williams VIX Fix dip",
        "inputs": '''ibsMax = input.float(0.30, "Buy on a VIX Fix spike day when IBS is below", step=0.05)''',
        "side": "",
        "logic": '''
var wvfs  = array.new_float()
bool spike = false
if decide
    hc = lastMax(closes, 22)
    w = na(hc) ? na : (hc - dL) / hc * 100
    if not na(w)
        pushCap(wvfs, w, 60)
        up = lastMean(wvfs, 20) + 2.0 * lastStd(wvfs, 20, true)
        rh = lastMax(wvfs, 50)
        spike := (not na(up) and w >= up) or (not na(rh) and w >= 0.85 * rh)
buySig = decide and spike and not na(ibs) and ibs < ibsMax
exitNow = decide and not na(prevH) and dC > prevH
''', "exit_word": "above prior high", "k": 3.0, "H": 10,
        "rules": ["Williams VIX Fix on the 09:30-16:00 days: WVF = (highest close of 22 days - today's low) / that close x 100.",
                  "  Spike = WVF at/above its upper Bollinger band (20 days, 2.0) or at/above 0.85 x its 50-day high (ChrisMoody",
                  "  defaults). At the 16:00 close buy on a spike day with IBS below 0.30. Sell at the first later close above",
                  "  the prior day's high, or at the close of day 10. Stop 3 x ATR(14)."]},
    "vote3": {
        "short": "3-index vote", "name": "Three-index washout vote",
        "inputs": '''needVotes = input.int(3, "Buy when at least this many of the 6 votes say 'washout'", minval=1, maxval=6)
twoUnits  = input.bool(false, "Buy 2 x the size when votes >= needed + 2 (lab pick: off)")
exitMa    = input.int(5, "Sell at the first close above this many days' average", minval=1)''',
        "side": ETF_SIDE.format(what="home ETF for MFI") + MFI_BLOCK + '''
// other index (SPY for Nasdaq charts, QQQ for S&P charts) and the Russell 2000 (IWM)
[oT, oO, oH, oL, oC, oV] = request.security_lower_tf(otherEtf, ltf, [time, open, high, low, close, volume])
[oK, oDo, oDh, oDl, oDc, oDv] = rthDay(oT, oO, oH, oL, oC, oV)
[rT, rO, rH, rL, rC, rV] = request.security_lower_tf("AMEX:IWM", ltf, [time, open, high, low, close, volume])
[rK, rDo, rDh, rDl, rDc, rDv] = rthDay(rT, rO, rH, rL, rC, rV)
''' + IV_SIDE,
        "logic": '''
// Wilder RSI(3) of the day closes
var float au = na
var float ad = na
var int nChg = 0
var float sU = 0.0
var float sD = 0.0
float rsi3 = na
if decide and not na(prevC)
    d = dC - prevC
    nChg += 1
    if nChg <= 3
        sU += math.max(d, 0)
        sD += math.max(-d, 0)
        if nChg == 3
            au := sU / 3
            ad := sD / 3
    else
        au := (au * 2 + math.max(d, 0)) / 3
        ad := (ad * 2 + math.max(-d, 0)) / 3
    if nChg >= 3
        rsi3 := ad == 0 ? 100.0 : 100 - 100 / (1 + au / ad)
int votes = 0
if decide
    oIbs = oK == hK and oDh != oDl ? (oDc - oDl) / (oDh - oDl) : na
    rIbs = rK == hK and rDh != rDl ? (rDc - rDl) / (rDh - rDl) : na
    votes := (not na(ibs) and ibs < 0.25 ? 1 : 0) + (not na(oIbs) and oIbs < 0.25 ? 1 : 0) + (not na(rIbs) and rIbs < 0.25 ? 1 : 0)
         + (not na(mfi2) and mfi2 < 20 ? 1 : 0) + (not na(rsi3) and rsi3 < 20 ? 1 : 0) + (ivStretch ? 1 : 0)
buySig = decide and votes >= needVotes
exitNow = decide and dC > lastMean(closes, exitMa)
plot(decide ? votes : na, "Washout votes (0-6)", display=display.data_window)
''', "exit_word": "strength", "k": 6.0, "H": 7, "units": " * (twoUnits and votes >= needVotes + 2 ? 2 : 1)",
        "rules": ["Six 'washout' votes at the 16:00 close: (1) this market's IBS < 0.25, (2) the other index's IBS < 0.25",
                  "  (SPY for Nasdaq charts, QQQ for S&P), (3) the Russell 2000 (IWM) IBS < 0.25, (4) the home ETF's 2-day MFI",
                  "  < 20, (5) RSI(3) of the day closes < 20, (6) yesterday's VXN (VIX for S&P) >= 1.05 x its 10-day average.",
                  "  Buy at the close when 3 or more vote yes. Sell at the first later close above the 5-day average, or at",
                  "  the close of day 7. Emergency stop 6 x ATR(14)."]},
    "noise_wash": {
        "short": "Noise washout", "name": "Noise-band washout",
        "inputs": '''nBand = input.int(14, "Band: average size of the 09:30-16:00 move over this many days", minval=2)
zMult = input.float(2.0, "Buy when today's 09:30-16:00 drop is at least this x the band", step=0.25)
ibsMax = input.float(0.35, "...and IBS below", step=0.05)
exitMa = input.int(5, "Sell at the first close above this many days' average", minval=1)''',
        "side": "",
        "logic": '''
var moves = array.new_float()
float mv = na
float bandN = na
if decide
    mv := dC / dO - 1
    bandN := lastMean(moves, nBand)
    pushCap(moves, math.abs(mv), 40)
buySig = decide and not na(bandN) and mv <= -zMult * bandN and not na(ibs) and ibs < ibsMax
exitNow = decide and dC > lastMean(closes, exitMa)
''', "exit_word": "strength", "k": 3.0, "H": 5,
        "rules": ["Cash-session move m = 16:00 close / 09:30 open - 1. Band = average |m| of the previous 14 days. At the 16:00",
                  "  close buy when m <= -2.0 x band (an unusually big sell-off during the session) AND IBS < 0.35. Sell at",
                  "  the first later close above the 5-day average, or at the close of day 5. Stop 3 x ATR(14)."]},
    "month_flow": {
        "short": "Month-end dip", "name": "Month-end flow dip",
        "inputs": '''lastN  = input.int(3, "Window: the last this many trading days of the month", minval=0)
firstN = input.int(2, "...and the first this many", minval=0)
ibsIn  = input.float(0.50, "Inside the window buy when IBS is below", step=0.05)
ibsOut = input.float(0.20, "Outside the window buy only when IBS is below this AND the VXN/VIX is stretched", step=0.05)
exitMa = input.int(5, "Sell at the first close above this many days' average", minval=1)''',
        "side": IV_SIDE,
        "logic": '''
// trading day of the month (counted on the chart) and weekdays left in the month (holidays not known: see header)
var int tdm = 0
var int lastMonth = na
bool inWin = false
if decide
    y = math.floor(hK / 10000)
    mth = math.floor(hK / 100) % 100
    dd = hK % 100
    tdm := na(lastMonth) or mth != lastMonth ? 1 : tdm + 1
    lastMonth := mth
    t0 = timestamp("UTC", y, mth, dd, 12, 0)
    int left = 0
    for j = 1 to 10
        t2 = t0 + j * 86400000
        dw = dayofweek(t2, "UTC")
        if month(t2, "UTC") == mth and dw != dayofweek.saturday and dw != dayofweek.sunday
            left += 1
    inWin := tdm <= firstN or left < lastN
buySig = decide and not na(ibs) and (inWin ? ibs < ibsIn : (ibs < ibsOut and ivStretch))
exitNow = decide and dC > lastMean(closes, exitMa)
bgcolor(decide and inWin ? color.new(color.blue, 93) : na, title="Month-end window")
''', "exit_word": "strength", "k": 6.0, "H": 5,
        "rules": ["Window = the last 3 and the first 2 trading days of each month. At the 16:00 close: inside the window buy",
                  "  when IBS < 0.50; outside it buy only when IBS < 0.20 AND yesterday's VXN (VIX for S&P) >= 1.05 x its",
                  "  10-day average. Sell at the first later close above the 5-day average, or at the close of day 5.",
                  "  Emergency stop 6 x ATR(14). (Holidays near a month end can move the window by a day on TradingView.)"]},
}


def header(idea, s):
    st = s["status"]
    pr, pe = s["periods_real"][0], s["periods_real"][1]
    m, me, lk = s["money_MNQ"], s["money_MES"], s["luck"]
    label = ("PASSED all but luck test" if st.startswith("PASSED all but") else
             "NEAR-MISS - failed " + ("Sharpe 0.5 in p3" if pr["p3_sh"] < 0.5 else "Sharpe 0.5 in p2")
             + ("; MFI loss-cut bar" if idea == "mfi_guard" else "") + "; luck test")
    L = [f"// {label} - family-wise day-shuffle luck test p {lk['shuffle_fw_p']:.2f} (single {lk['shuffle_single_p']:.2f}); "
         f"deflated Sharpe {s['dsr']:.2f} (< 0.95).",
         "// UNTESTED - needs to be backtested in TradingView. PA Lab round 6 (R6-T1b, 2026-12-20). Paper trade / 1 contract only.",
         "// Lab result (Dukascopy minute data Dec 2012 - 31 Dec 2025 only; 2026 never seen - test it here), real costs,",
         "//   Sharpe p1 2013-Sep 2021 / p2 Oct 2021-Jul 2024 / p3 Aug 2024-Dec 2025:",
         f"//   Nasdaq (MNQ): {pr['p1_sh']:.2f} / {pr['p2_sh']:.2f} / {pr['p3_sh']:.2f}, about ${m['per_year_avg']:,.0f} a year on 1 MNQ, "
         f"worst drop ${m['max_drop']:,.0f}, worst month -${-m['worst_month']:,.0f}.",
         f"//   S&P 500 (MES): {pe['p1_sh']:.2f} / {pe['p2_sh']:.2f} / {pe['p3_sh']:.2f}, about ${me['per_year_avg']:,.0f} a year on 1 MES.",
         f"//   About {m['trades'] / 13.1:.0f} trades a year, buys only, average hold {s['hold_days']['mean']:.1f} days (longest "
         f"{s['hold_days']['max']}).",
         "//   Plain IBS < 0.2 (the lab's best dip rule) still did better over the whole span (Sharpe 1.60 vs "
         f"{pr['all_sh']:.2f}).",
         "// Rules:"] + ["//   " + r for r in IDEAS[idea]["rules"]] + [
         "// CHARTS - MNQ1!, NQ1!, MES1!, ES1!, QQQ, SPY (or other stocks/ETFs, with S&P side data):",
         "//   - INTRADAY chart (1, 3, 5, 10, 15 or 30 minutes best): builds each 09:30-16:00 New York day from the chart's",
         "//     candles and trades at the close of the candle ending 16:00, like the lab. 1h candles that do not line up",
         "//     with 09:30 shift the day's start; 13:00 half-days are skipped.",
         "//   - DAILY chart: rebuilds the 09:30-16:00 day from 30-minute candles (shorter history) and trades at the",
         "//     daily bar's close (17:00 New York on futures).",
         "//   Side data (QQQ / SPY / IWM / VXN / VIX) is fetched automatically; set 'Nasdaq or S&P side data' if needed.",
         "// Orders at the US close = about 08:00 Sydney (summer) / 06:00 (winter); stops rest overnight.",
         "// Costs: preset to 0.003% a side + 1 tick so it runs on any symbol. For MNQ/MES set commission $0.62 per",
         "//   contract per side + slippage 1 tick under Settings > Properties (the lab used ~1.12 Nasdaq points a round trip).",
         "// Position size: 'Auto' = 1 contract on futures, 100% of equity on stocks and ETFs (input).",
         "// Margin check off (margin 0%) so 1 futures contract can trade on a $10k test account; set your real margin",
         "//   under Settings > Properties if you want TradingView to check it."]
    title = f"{label} - PA Lab {IDEAS[idea]['name']} (any timeframe) - UNTESTED - needs to be backtested"
    return "\n".join(L), title


def write(idea):
    s = json.loads((OUT / idea / "pick_summary.json").read_text())
    cfg = IDEAS[idea]
    hdr, title = header(idea, s)
    top = COMMON_TOP.format(title=title, short=cfg["short"], inputs=cfg["inputs"], k=cfg["k"], H=cfg["H"],
                            side=cfg["side"])
    code = hdr + "\n" + top + cfg["logic"] + COMMON_TRADE.format(exit_word=cfg["exit_word"], units=cfg.get("units", ""))
    (OUT / idea / "candidate.pine").write_text(code)
    return title


if __name__ == "__main__":
    for idea in IDEAS:
        if (OUT / idea / "pick_summary.json").exists():
            print(write(idea))
