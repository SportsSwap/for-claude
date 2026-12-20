"""Writes candidate.pine for R6-T1a's ideas that passed the first screen (one shared engine + each idea's rules).

    python -I scripts/research_bots/round6/t1a/r6t1a_pine.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parents[4] / "results" / "research_bots" / "round6" / "t1a"

COMMON_HEAD = """// Orders at the US close = about 08:00 Sydney (summer) / 06:00 (winter); entries and exits are decided at the
//   16:00 New York close; stops (and any next-day limit/stop entry) rest overnight - placeable before bed.
// CHARTS - MNQ1!, NQ1!, MES1!, ES1!, QQQ or SPY (any stock/ETF/future works):
//   - INTRADAY chart (1-30 minutes best; 1 hour works): the script builds each 09:30-16:00 New York day from the
//     chart's candles and decides at the close of the candle ending 16:00, like the lab. Next-day orders work through
//     the night on futures charts, as in the lab. Only about 25 days of history are needed before the first trade.
//   - DAILY chart: QQQ/SPY bars are used as they are; on futures it rebuilds 09:30-16:00 from 30-minute candles.
// VIX data: CBOE daily values from the PRIOR day (today's VIX close is never used - it settles at 16:15); today's
//   VIX open where a rule needs it. Symbols are inputs. Daily-chart dates are read in UTC (time_tradingday).
// Thresholds are scale-free (IBS, RSI, ATR multiples, VIX ratios), so they mean the same on every market.
// Costs: preset to 0.003% a side + 1 tick so it runs on any symbol. Set exact costs under Settings > Properties
//   (MNQ/MES: commission $0.62 per contract per side + slippage 1 tick; ETFs about 0.02% a side).
// Limit orders must trade 1 tick THROUGH the price to fill (as in the lab).
// Position size: "Auto" = 1 contract on futures, % of equity on stocks, ETFs, indices and coins (input).
// Margin check off (margin 0%) so 1 futures contract can trade on a $10k test account; set your real account size
//   and margin under Settings > Properties if you want TradingView to check it.
// Lab data: Dukascopy Nasdaq-100 / S&P 500 minutes Dec 2012 - 31 Dec 2025. 2026 was never seen - test it there.
//@version=6
"""

ENGINE = r'''
stopK   = input.float(__K__, "Emergency stop (x ATR 14 of the days below the entry)", minval = 0.5)
maxDays = input.int(__H__, "Sell at the 16:00 close of this day after the fill day at the latest", minval = 1)

sessTz  = input.string("America/New_York", "Regular-hours time zone", group = "The day")
sStart  = input.int(570, "Regular hours start (minutes after midnight; 570 = 09:30)", group = "The day")
sEnd    = input.int(960, "Regular hours end (minutes after midnight; 960 = 16:00)", group = "The day")
dayMode = input.string("Auto", "On a DAILY chart use", options = ["Auto", "Chart bar", "Regular hours only"], group = "The day",
     tooltip = "Auto = rebuild 09:30-16:00 on futures, the chart's own bar on everything else. Intraday charts always build 09:30-16:00.")

// ---- Position size: works on any symbol ----
sizeMode = input.string("Auto", "Position size", options = ["Auto", "1 contract/share", "% of equity"], group = "Position size")
sizePct  = input.float(100.0, "% of equity", minval = 0.1, maxval = 100, group = "Position size",
     tooltip = "Auto = 1 contract on futures; this % of equity on stocks, ETFs, indices and coins.")
orderQty() =>
    mode = sizeMode == "Auto" ? (syminfo.type == "futures" ? "1 contract/share" : "% of equity") : sizeMode
    float q = 1.0
    if mode == "% of equity"
        raw = strategy.equity * sizePct / 100 / (close * syminfo.pointvalue)
        q := syminfo.type == "crypto" ? math.floor(raw * 1e6) / 1e6 : math.max(1, math.floor(raw))
    q

if timeframe.isweekly or timeframe.ismonthly
    runtime.error("Use an intraday or a daily chart.")

isIntra = timeframe.isintraday
minOf(t) => hour(t, sessTz) * 60 + minute(t, sessTz)
dayKey(t, tz) => year(t, tz) * 10000 + month(t, tz) * 100 + dayofmonth(t, tz)

// ---------- 1) the day's regular-hours open / high / low / close and the decision point (16:00 close)
float dO = na
float dH = na
float dL = na
float dC = na
bool decide = false
var float curO = na
var float curH = na
var float curL = na
var int   curKey = na
if isIntra
    mo = minOf(time)
    mc = minOf(time_close)
    if mo >= sStart and mo < sEnd
        k = dayKey(time, sessTz)
        if na(curKey) or k != curKey
            curKey := k
            curO := open
            curH := high
            curL := low
        else
            curH := math.max(curH, high)
            curL := math.min(curL, low)
        if mc == sEnd or (mc > sEnd and mo < sEnd)
            dO := curO
            dH := curH
            dL := curL
            dC := close
            decide := true
useRth = dayMode == "Regular hours only" or (dayMode == "Auto" and syminfo.type == "futures")
[tA, oA, hA, lA, cA] = request.security_lower_tf(syminfo.tickerid, isIntra ? timeframe.period : "30", [time, open, high, low, close])
if not isIntra
    if useRth
        if array.size(tA) > 0
            for i = 0 to array.size(tA) - 1
                m = minOf(array.get(tA, i))
                if m >= sStart and m < sEnd
                    dO := na(dO) ? array.get(oA, i) : dO
                    dH := na(dH) ? array.get(hA, i) : math.max(dH, array.get(hA, i))
                    dL := na(dL) ? array.get(lA, i) : math.min(dL, array.get(lA, i))
                    dC := array.get(cA, i)
    else
        dO := open
        dH := high
        dL := low
        dC := close
    decide := not na(dC)
chartKey = isIntra ? dayKey(time, sessTz) : dayKey(time_tradingday, "UTC")

// ---------- 2) volatility index values known at the 16:00 decision (prior-day close; today's open)
// The daily VIX bar lined up with this chart bar is "today" on intraday and stock/ETF daily charts, "yesterday" on
// futures daily charts (their day starts the evening before): the date check picks the right one, never today's close.
volVals(sym) =>
    [vt, c0, c1, o0, o1, s0, s1, r0, r1] = request.security(sym, "D", [time_tradingday, close, close[1], open, open[1],
         ta.sma(close, 10), ta.sma(close, 10)[1], ta.rsi(close, 2), ta.rsi(close, 2)[1]], lookahead = barmerge.lookahead_on)
    same = dayKey(vt, "UTC") == chartKey
    [same ? c1 : c0, same ? o1 : o0, same ? o0 : na, same ? s1 : s0, same ? r1 : r0]

// ---------- 3) day history kept in arrays (so it works on any timeframe)
var closes = array.new_float()
var highs  = array.new_float()
var lows   = array.new_float()
var trs    = array.new_float()
var float su2 = 0.0
var float sd2 = 0.0
var float au2 = na
var float ad2 = na
var float su4 = 0.0
var float sd4 = 0.0
var float au4 = na
var float ad4 = na
var int   nChg = 0
lastN(a, n) =>
    sz = array.size(a)
    float s = na
    if sz >= n
        s := 0.0
        for j = sz - n to sz - 1
            s += array.get(a, j)
        s := s / n
    s
minLastN(a, n, skip) =>
    sz = array.size(a)
    float m = na
    if sz >= n + skip
        for j = sz - n - skip to sz - 1 - skip
            m := na(m) ? array.get(a, j) : math.min(m, array.get(a, j))
    m

float ibs = na
float sma5 = na
float sma200 = na
float atr14 = na
float rsi2 = na
float rsi4 = na
float prevC = na
float prevH = na
float lowN = na
bool low7 = false
bool dhl3 = false
bool mdd = false
if decide
    prevC := array.size(closes) > 0 ? array.last(closes) : na
    prevH := array.size(highs) > 0 ? array.last(highs) : na
    lowN  := minLastN(lows, __N__, 0)
    tr = na(prevC) ? dH - dL : math.max(dH - dL, math.abs(dH - prevC), math.abs(dL - prevC))
    if not na(prevC)
        dd = dC - prevC
        up = math.max(dd, 0.0)
        dn = math.max(-dd, 0.0)
        nChg += 1
        if nChg <= 2
            su2 += up
            sd2 += dn
            if nChg == 2
                au2 := su2 / 2
                ad2 := sd2 / 2
        else
            au2 := (au2 * 1 + up) / 2
            ad2 := (ad2 * 1 + dn) / 2
        if nChg <= 4
            su4 += up
            sd4 += dn
            if nChg == 4
                au4 := su4 / 4
                ad4 := sd4 / 4
        else
            au4 := (au4 * 3 + up) / 4
            ad4 := (ad4 * 3 + dn) / 4
    array.push(closes, dC)
    array.push(highs, dH)
    array.push(lows, dL)
    array.push(trs, tr)
    if array.size(closes) > 260
        array.shift(closes)
        array.shift(highs)
        array.shift(lows)
    if array.size(trs) > 20
        array.shift(trs)
    ibs   := dH != dL ? (dC - dL) / (dH - dL) : na
    sma5  := lastN(closes, 5)
    sma200 := lastN(closes, 200)
    atr14 := lastN(trs, 14)
    rsi2  := na(au2) ? na : ad2 == 0 ? 100.0 : 100.0 - 100.0 / (1.0 + au2 / ad2)
    rsi4  := na(au4) ? na : ad4 == 0 ? 100.0 : 100.0 - 100.0 / (1.0 + au4 / ad4)
    sz = array.size(closes)
    low7 := sz >= 7 and dC <= minLastN(closes, 7, 0)
    if sz >= 4
        h0 = array.get(highs, sz - 1)
        h1 = array.get(highs, sz - 2)
        h2 = array.get(highs, sz - 3)
        h3 = array.get(highs, sz - 4)
        l0 = array.get(lows, sz - 1)
        l1 = array.get(lows, sz - 2)
        l2 = array.get(lows, sz - 3)
        l3 = array.get(lows, sz - 4)
        dhl3 := h0 < h1 and h1 < h2 and h2 < h3 and l0 < l1 and l1 < l2 and l2 < l3 and not na(sma5) and dC < sma5
    if sz >= 6
        int downs = 0
        for j = sz - 5 to sz - 1
            downs += array.get(closes, j) < array.get(closes, j - 1) ? 1 : 0
        mdd := downs >= 4 and not na(sma5) and dC < sma5
// 200-day average from the symbol's daily data when the chart has fewer than 200 days (long warm-up never blocks)
sma200D = request.security(syminfo.tickerid, "D", ta.sma(close, 200)[1], lookahead = barmerge.lookahead_on)
trendOk = na(sma200) ? (not na(sma200D) and dC > sma200D) : dC > sma200

// ---------- 4) trade bookkeeping (held = closes after the fill day)
var int   held = na
var bool  closeEntry = false
var float stopPx = na
inTrade = strategy.position_size > 0
'''

TAIL = r'''
plot(inTrade ? stopPx : na, "Emergency stop", color.new(color.red, 40), style = plot.style_linebr)
'''


def header(title_status, name, lines):
    return "// " + title_status + "\n// UNTESTED in TradingView - PA Lab round 6 (R6-T1a, 2026-12-20). Paper trade / 1 contract only, not proven.\n" + \
        "\n".join("// " + x for x in lines) + "\n" + COMMON_HEAD


def strat(title, short, pyr=1):
    return (f'strategy("{title}",\n     shorttitle = "{short}", overlay = true, initial_capital = 10000, margin_long = 0, margin_short = 0,\n'
            f'     max_bars_back = 500, commission_type = strategy.commission.percent, commission_value = 0.003, slippage = 1,\n'
            f'     process_orders_on_close = true, backtest_fill_limits_assumption = 1, pyramiding = {pyr})\n')


def engine(K, H, N=5):
    return ENGINE.replace("__K__", str(K)).replace("__H__", str(H)).replace("__N__", str(N))


# common exit block for close-entry ideas: exitNow (bool at decide) defined by each idea
CLOSE_TRADE = r'''
if inTrade and decide
    held := na(held) ? 0 : held + 1
    canExit = held > 0 or not closeEntry
    if canExit and exitNow
        strategy.close_all(comment = "strength")
    else if held >= maxDays
        strategy.close_all(comment = "time")
if not inTrade
    held := na
if inTrade
    strategy.exit("Stop", "Dip", stop = stopPx)
if not inTrade and decide and setup and not na(atr14)
    stopPx := dC - stopK * atr14
    closeEntry := true
    held := na
    strategy.entry("Dip", strategy.long, qty = orderQty())
    strategy.exit("Stop", "Dip", stop = stopPx)
plotshape(decide and setup and not inTrade, "Buy signal (16:00 close)", shape.triangleup, location.belowbar, color.new(color.green, 0), size = size.small)
'''


def fear_curve():
    h = header("PASSED all but luck test - failed the family-wise day-shift placebo (p 0.95), Bonferroni t-test and deflated Sharpe (0.33).",
               "fear", [
                   "Lab result (real costs, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025):",
                   "  Nasdaq + S&P pooled: 1.03 / 1.04 / 0.65.  Nasdaq (MNQ) 0.58 / 1.30 / 0.89; S&P (MES) 1.23 / 0.39 / 0.05.",
                   "  1 MNQ: about $1,550 a year, worst drop $4,848, worst month -$1,772. 1 MES: about $953 a year, worst drop $3,390.",
                   "  About 10 trades a year per market, 76% winners, held 3 days on average (longest 10). Buys only.",
                   "  It did NOT beat the user's round-3 'Dip buy + VIX stretch' (pooled 1.24 / 1.57 / 1.56) on the same days.",
                   "Rules: at the 16:00 close buy when the VIX curve is flat or inverted - yesterday's VIX close / yesterday's VIX3M close",
                   "  >= 0.90 - AND the day's RSI(2) is below 15. Sell at the first later 16:00 close above the prior day's high, or",
                   "  the 10th close at the latest. Emergency stop 3 x ATR(14) below the entry.",
               ])
    body = strat("PASSED all but luck test - PA Lab fear-curve dip (VIX/VIX3M; MNQ, MES, QQQ, SPY; any timeframe) - UNTESTED - needs to be backtested",
                 "Fear-curve dip") + r'''
gMin    = input.float(0.90, "Buy only when VIX / VIX3M (yesterday) is at least", step = 0.05)
trig    = input.string("RSI(2) < 15", "Weak-close trigger", options = ["RSI(2) < 15", "IBS < 0.25", "IBS < 0.35 and a down close"])
exitSel = input.string("Close above prior day's high", "Sell on strength", options = ["Close above prior day's high", "Close above 5-day average", "Curve back below 0.92"])
vixSym  = input.symbol("CBOE:VIX", "VIX symbol", group = "Volatility")
v3Sym   = input.symbol("CBOE:VIX3M", "VIX3M symbol", group = "Volatility")
''' + engine(3.0, 10) + r'''
[vixC1, vixO1, vixO0, vixS1, vixR1] = volVals(vixSym)
[v3C1, v3O1, v3O0, v3S1, v3R1] = volVals(v3Sym)
ts1 = vixC1 / v3C1
trigOk = trig == "RSI(2) < 15" ? (not na(rsi2) and rsi2 < 15) : trig == "IBS < 0.25" ? (not na(ibs) and ibs < 0.25) : (not na(ibs) and ibs < 0.35 and dC < prevC)
setup = decide and not na(ts1) and ts1 >= gMin and trigOk
exitNow = exitSel == "Close above prior day's high" ? (not na(prevH) and dC > prevH) : exitSel == "Close above 5-day average" ? (not na(sma5) and dC > sma5) : (not na(ts1) and ts1 < 0.92)
''' + CLOSE_TRADE + "plot(ts1, \"VIX / VIX3M (yesterday)\", display = display.data_window)\n" + TAIL
    return h + body


def vix_rsi():
    h = header("NEAR-MISS - failed 30 trades per period (2b: 12 trades Aug 2024-Dec 2025) and the luck tests (family-wise p 0.95).",
               "vix", [
                   "Lab result for the default '2b VIX reversal' (real costs, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025):",
                   "  Nasdaq + S&P pooled: 1.06 / 1.21 / 0.62.  Nasdaq (MNQ) 1.21 / 1.08 / 0.56; S&P (MES) 0.57 / 1.28 / 0.70.",
                   "  1 MNQ: about $948 a year, worst drop $3,552 (one month). 1 MES: about $584 a year, worst drop $1,831.",
                   "  Only about 3-4 trades a year per market, 82% winners, held 3.4 days on average (longest 10). Buys only.",
                   "  The 'VIX opens lower' turn really removes weak trades (Nasdaq removed-trade average 0.24% vs 1.49% kept).",
                   "  Mode '2a Connors VIX RSI' (lab: 0.85 / -0.02 / 0.85, about $246 a year): NEAR-MISS - lost money Oct 2021-Jul 2024.",
                   "Rules 2b: at the 16:00 close buy when yesterday's VIX close is >= 15% above its 10-day average, the index RSI(2)",
                   "  is below 30, and TODAY the VIX opened below yesterday's close (fear starting to turn). Sell at the first close",
                   "  with RSI(2) above 65, or the 10th close. Emergency stop 6 x ATR(14).",
                   "Rules 2a: yesterday's VIX RSI(2) > 85, today's VIX open above yesterday's close, IBS < 0.2, close above the",
                   "  200-day average; sell at the first close above the 5-day average or the 10th close; stop 6 x ATR(14).",
               ])
    body = strat("NEAR-MISS (too few trades) - PA Lab VIX reversal dip (MNQ, MES, QQQ, SPY; any timeframe) - UNTESTED - needs to be backtested",
                 "VIX reversal dip") + r'''
mode    = input.string("2b VIX reversal", "Rule", options = ["2b VIX reversal", "2a Connors VIX RSI"])
stretch = input.float(0.15, "2b: VIX at least this much above its 10-day average (0.15 = 15%)", step = 0.05)
vrsiMin = input.float(85, "2a: VIX RSI(2) above")
exitSel = input.string("Auto (lab pick)", "Sell on strength", options = ["Auto (lab pick)", "RSI(2) above 65", "Close above 5-day average", "Close above prior day's high"])
vixSym  = input.symbol("CBOE:VIX", "VIX symbol", group = "Volatility")
''' + engine(6.0, 10) + r'''
[vixC1, vixO1, vixO0, vixS1, vixR1] = volVals(vixSym)
// today's VIX open on a futures DAILY chart (its daily bar starts the evening before): from 30-minute VIX candles
[vtA, voA] = request.security_lower_tf(vixSym, isIntra ? timeframe.period : "30", [time, open])
float vixOpen = vixO0
if na(vixOpen) and not isIntra and array.size(vtA) > 0
    for i = 0 to array.size(vtA) - 1
        if na(vixOpen) and minOf(array.get(vtA, i)) >= sStart and dayKey(array.get(vtA, i), sessTz) == chartKey
            vixOpen := array.get(voA, i)
is2b = mode == "2b VIX reversal"
setup2b = not na(vixS1) and vixC1 >= (1 + stretch) * vixS1 and not na(rsi2) and rsi2 < 30 and not na(vixOpen) and vixOpen < vixC1
setup2a = not na(vixR1) and vixR1 > vrsiMin and not na(vixOpen) and vixOpen > vixC1 and not na(ibs) and ibs < 0.2 and trendOk
setup = decide and (is2b ? setup2b : setup2a)
ex = exitSel == "Auto (lab pick)" ? (is2b ? "RSI(2) above 65" : "Close above 5-day average") : exitSel
exitNow = ex == "RSI(2) above 65" ? (not na(rsi2) and rsi2 > 65) : ex == "Close above 5-day average" ? (not na(sma5) and dC > sma5) : (not na(prevH) and dC > prevH)
''' + CLOSE_TRADE + TAIL
    return h + body


def stretch_limit():
    h = header("NEAR-MISS - failed 30 trades per period (25 trades Aug 2024-Dec 2025 pooled) and the luck tests (family-wise p 0.48).",
               "stretch", [
                   "Lab result for the default 'Buy at the close' (real costs, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025):",
                   "  Nasdaq + S&P pooled: 1.14 / 1.67 / 1.28.  Nasdaq (MNQ) 1.24 / 1.58 / 1.15; S&P (MES) 0.59 / 1.38 / 0.82.",
                   "  1 MNQ: about $1,813 a year, worst drop $1,784, worst month -$1,784. 1 MES: about $854 a year, worst drop $2,675.",
                   "  About 10 trades a year per market, 80% winners, held 2.8 days on average (longest 7). Buys only.",
                   "  This is the user's round-3 'Dip buy + VIX stretch' with an 8% stretch and a 7-day cap - about equal to it",
                   "  (round 3 on the same days: 1.24 / 1.57 / 1.56, $1,718 a year). The DEEPER LIMIT ENTRY did not help:",
                   "  'Limit only' fills about half the setups and MISSES the best bounces (missed setups averaged 1.77% bought at",
                   "  the close vs 1.35% for the filled ones). 'Close + second limit' adds a 2nd contract on deeper flushes: about",
                   "  $3,100 a year on Nasdaq for up to 2 MNQ with the same Sharpe (more money, more risk, not a better edge).",
                   "Rules: at the 16:00 close buy when the day is a dip (IBS < 0.2, or the lowest close of 7 days, or 3 lower highs",
                   "  and lows / 4 of 5 down closes below the 5-day average, or RSI(4) < 25) AND yesterday's VXN (Nasdaq) or VIX",
                   "  (S&P) close is >= 8% above its 10-day average. Sell at the first later close above the 5-day average, or the",
                   "  7th close. Emergency stop 6 x ATR(14) below the first entry.",
               ])
    body = strat("NEAR-MISS (too few trades) - PA Lab VIX-stretch dip + optional deeper limit (MNQ, MES, QQQ, SPY; any timeframe) - UNTESTED - needs to be backtested",
                 "Stretch dip", pyr=2) + r'''
sMin    = input.float(0.08, "Volatility index at least this much above its 10-day average (0.08 = 8%)", step = 0.01)
entMode = input.string("Buy at the close", "Entry", options = ["Buy at the close", "Limit only (next day)", "Close + second limit (2 units)"])
limF    = input.float(0.5, "Limit price = close minus this x ATR(14)", step = 0.25)
exitSel = input.string("Close above 5-day average", "Sell on strength", options = ["Close above 5-day average", "Close above prior day's high", "Prior day's high + resting sell limit"])
volSel  = input.string("Auto", "Volatility index", options = ["Auto", "VXN", "VIX"], group = "Volatility",
     tooltip = "Auto = VXN on Nasdaq symbols (NQ, MNQ, QQQ, NDX), VIX on everything else (as the lab).")
vxnSym  = input.symbol("CBOE:VXN", "VXN symbol", group = "Volatility")
vixSym  = input.symbol("CBOE:VIX", "VIX symbol", group = "Volatility")
''' + engine(6.0, 7) + r'''
isNas = str.contains(syminfo.root, "NQ") or str.contains(syminfo.ticker, "QQQ") or str.contains(syminfo.ticker, "NDX")
[xC1, xO1, xO0, xS1, xR1] = volVals(vxnSym)
[vC1, vO1, vO0, vS1, vR1] = volVals(vixSym)
useVxn = volSel == "VXN" or (volSel == "Auto" and isNas)
ivp = useVxn ? xC1 : vC1
ivs = useVxn ? xS1 : vS1
dip = (not na(ibs) and ibs < 0.2) or low7 or dhl3 or mdd or (not na(rsi4) and rsi4 < 25)
setup = decide and dip and not na(ivs) and ivp >= (1 + sMin) * ivs
exitNow = exitSel == "Close above 5-day average" ? (not na(sma5) and dC > sma5) : (not na(prevH) and dC > prevH)
limPx(x) => math.floor(x / syminfo.mintick) * syminfo.mintick
restLim = exitSel == "Prior day's high + resting sell limit"
var float exitLim = na
if inTrade and decide
    held := na(held) ? 0 : held + 1
    canExit = held > 0 or not closeEntry
    if canExit and exitNow
        strategy.close_all(comment = "strength")
    else if held >= maxDays
        strategy.close_all(comment = "time")
    exitLim := restLim ? dH : na
if not inTrade
    held := na
// next-day entry orders are good until the next 16:00 close only
if decide
    strategy.cancel("Add")
    if not inTrade
        strategy.cancel("Dip")
if decide and setup and not na(atr14) and not inTrade
    stopPx := limPx(dC - stopK * atr14)
    exitLim := restLim ? dH : na
    held := na
    if entMode == "Limit only (next day)"
        closeEntry := false
        stopPx := limPx(limPx(dC - limF * atr14) - stopK * atr14)
        strategy.entry("Dip", strategy.long, qty = orderQty(), limit = limPx(dC - limF * atr14))
    else
        closeEntry := true
        strategy.entry("Dip", strategy.long, qty = orderQty())
        if entMode == "Close + second limit (2 units)"
            strategy.entry("Add", strategy.long, qty = orderQty(), limit = limPx(dC - limF * atr14))
// stop (and the optional resting sell limit at the prior day's high, from the session after entry) on every bar
if not na(stopPx)
    strategy.exit("Out1", "Dip", stop = stopPx, limit = exitLim)
    strategy.exit("Out2", "Add", stop = stopPx, limit = exitLim)
plotshape(setup and not inTrade, "Dip + stretch (16:00 close)", shape.triangleup, location.belowbar, color.new(color.green, 0), size = size.small)
plot(ivp / ivs - 1, "Stretch (yesterday)", display = display.data_window)
''' + TAIL
    return h + body


def smash_day():
    h = header("NEAR-MISS - failed 30 trades per period (26 and 17 Nasdaq trades in 2021-24 / 2024-25) and the luck tests (family-wise p 1.00).",
               "smash", [
                   "Lab result (Nasdaq judged; real costs, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025):",
                   "  Nasdaq (MNQ) 0.83 / 1.48 / 0.79; S&P (MES) 0.65 / 0.06 / 0.87.",
                   "  1 MNQ: about $892 a year, worst drop $2,928, worst month -$1,878. 1 MES: about $380 a year, worst drop $2,151.",
                   "  About 9 trades a year per market, 94% winners on Nasdaq (many small wins), held 2.3 days on average (longest 11).",
                   "  WARNING from the lab: buying the same smash setups at the 16:00 close (no buy stop) earned about 3x more;",
                   "  the buy-stop confirmation costs money here. The round-3 IBS / VIX-stretch dips did better on the same days.",
                   "Rules (Larry Williams Smash Day, long side): a smash day closes below the lowest low of the 5 days before it, OR",
                   "  closes up but in the bottom 25% of its range. Then a buy stop 1 tick above that day's high, good until the next",
                   "  16:00 close. Sell at the first 16:00 close above the fill price (can be the fill day), or the 10th close.",
                   "  Emergency stop 3 x ATR(14) below the buy-stop price.",
               ])
    body = strat("NEAR-MISS (too few trades) - PA Lab Larry Williams Smash Day buy stop (MNQ, MES, QQQ, SPY; any timeframe) - UNTESTED - needs to be backtested",
                 "Smash day") + r'''
typ     = input.string("Both", "Smash day type", options = ["Both", "Naked (close below the N-day low)", "Hidden (up close in the bottom 25%)"])
nLow    = input.int(5, "Naked: close below the lowest low of this many days before", minval = 1)
useTrnd = input.bool(false, "Only above the 200-day average")
exitSel = input.string("First profitable close", "Exit", options = ["First profitable close", "First profitable open (intraday charts)", "Close above 5-day average", "3rd close after the fill day"])
''' + engine(3.0, 10, "nLow") + r'''
naked = not na(lowN) and dC < lowN
hidden = not na(prevC) and dC > prevC and not na(ibs) and ibs < 0.25
smash = typ == "Both" ? (naked or hidden) : str.startswith(typ, "Naked") ? naked : hidden
setup = decide and smash and (not useTrnd or trendOk)
capDays = exitSel == "3rd close after the fill day" ? 3 : maxDays
stopTick(x) => math.ceil(x / syminfo.mintick) * syminfo.mintick
if inTrade and decide
    held := na(held) ? 0 : held + 1
    profit = dC > strategy.position_avg_price
    ex = exitSel == "First profitable close" ? profit : exitSel == "Close above 5-day average" ? (not na(sma5) and dC > sma5) : false
    if ex
        strategy.close_all(comment = "strength")
    else if held >= capDays
        strategy.close_all(comment = "time")
// first profitable open: the first regular-hours candle after the fill (fills at that candle's close in TradingView)
if inTrade and isIntra and exitSel == "First profitable open (intraday charts)" and minOf(time) == sStart and open > strategy.position_avg_price
    strategy.close_all(comment = "profitable open")
if not inTrade
    held := na
if decide and not inTrade
    strategy.cancel("Dip")
if decide and setup and not na(atr14) and not inTrade
    bpx = stopTick(dH + syminfo.mintick)
    stopPx := math.floor((bpx - stopK * atr14) / syminfo.mintick) * syminfo.mintick
    held := na
    closeEntry := false
    strategy.entry("Dip", strategy.long, qty = orderQty(), stop = bpx)
    strategy.exit("Stop", "Dip", stop = stopPx)
if inTrade
    strategy.exit("Stop", "Dip", stop = stopPx)
plotshape(setup and not inTrade, "Smash day (buy stop placed)", shape.triangleup, location.belowbar, color.new(color.green, 0), size = size.small)
''' + TAIL
    return h + body


def main():
    for idea, f in (("fear_curve", fear_curve), ("vix_rsi", vix_rsi), ("stretch_limit", stretch_limit), ("smash_day", smash_day)):
        (OUT / idea / "candidate.pine").write_text(f())
        print("wrote", OUT / idea / "candidate.pine")


if __name__ == "__main__":
    main()
