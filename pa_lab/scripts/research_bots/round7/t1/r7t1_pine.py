"""R7-T1 candidate.pine writer: one Pine v6 strategy per idea that passed the first screen (round 6/7 Pine rules:
MNQ/MES/NQ/ES/NNQ/NES/QQQ/SPY, margin 0, Position size input, History symbol for long lookbacks, title < 120 chars,
status in the title). Numbers in the headers come from <idea>/pick_summary*.json.

    python -I scripts/research_bots/round7/t1/r7t1_pine.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402

COMMON_HEAD = """// Costs: preset to 0.003% a side + 1 tick so it runs on any symbol. Set exact costs under Settings > Properties
//   (MNQ/MES: commission $0.62 per contract per side + slippage 1 tick; ETFs about 0.02% a side).
// Limit orders must trade 1 tick THROUGH the price to fill (as in the lab).
// Position size: "Auto" = 1 contract on futures, % of equity on stocks, ETFs, indices and coins (input).
// Margin check off (margin 0%) so 1 futures contract can trade on a $10k test account.
// NNQ1! / NES1! (E-nano, $0.20 / $0.50 a point) work too; they only trade since 24 Aug 2026, so long lookbacks come
//   from the "History symbol" (Auto = CME_MINI:MNQ1! on NNQ, CME_MINI:MES1! on NES). NNQ's 0.5-point tick doubles the
//   slippage in points: set its commission and 1 tick (0.5 point) slippage under Settings > Properties.
// CHART: an INTRADAY chart, 1-15 minutes best (30 minutes works if the times below fall on bar ends). The script builds
//   each 09:30-16:00 New York day from the chart's candles and acts at the close of the candle ending at each time.
//   Daily charts are not supported (the rule needs times of day). QQQ/SPY: only regular-hours candles exist, so any
//   overnight part of the rule happens at the next regular-hours candle.
// Lab data: Dukascopy Nasdaq-100 / S&P 500 minutes Dec 2012 - 31 Dec 2025. 2026 was never seen - test it there.
"""

COMMON_CODE = """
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

// ---- History symbol (long lookbacks only; orders and fills stay on this chart) ----
histIn = input.string("Auto", "History symbol (for long lookbacks)", group = "History",
     tooltip = "Auto = CME_MINI:MNQ1! on NNQ (E-nano Nasdaq) charts, CME_MINI:MES1! on NES (E-nano S&P) charts, otherwise this chart itself.")
string histTk = histIn != "Auto" and str.length(histIn) > 0 ? histIn : syminfo.root == "NNQ" ? "CME_MINI:MNQ1!" : syminfo.root == "NES" ? "CME_MINI:MES1!" : syminfo.tickerid

if not timeframe.isintraday
    runtime.error("Use an intraday chart (1-15 minutes best): this rule acts at set times of day.")

sessTz = "America/New_York"
minOf(t) => hour(t, sessTz) * 60 + minute(t, sessTz)
dayKey(t) => year(t, sessTz) * 10000 + month(t, sessTz) * 100 + dayofmonth(t, sessTz)
mo = minOf(time)
mc = minOf(time_close)
// true on the candle that ends at clock minute m (or first passes it; a candle over midnight counts too)
endsAt(m) => mc == m or (mo < m and mc > m) or (mc < mo and (m > mo or m < mc))
// exits: the candle ending at m, or the first candle starting at/after m (charts without that candle, e.g. QQQ)
atOrAfter(m) => endsAt(m) or (mo >= m and mo < m + 30)
tickRound(x, up) => up ? math.ceil(x / syminfo.mintick) * syminfo.mintick : math.floor(x / syminfo.mintick) * syminfo.mintick
"""

DAY_BUILDER = """
// ---------- the day's regular-hours open / high / low / close, decided at the candle ending CLOSEMIN
float dO = na
float dH = na
float dL = na
float dC = na
bool decide = false
var float curO = na
var float curH = na
var float curL = na
var int   curKey = na
if mo >= 570 and mo < CLOSEMIN
    k = dayKey(time)
    if na(curKey) or k != curKey
        curKey := k
        curO := open
        curH := high
        curL := low
    else
        curH := math.max(curH, high)
        curL := math.min(curL, low)
    if endsAt(CLOSEMIN)
        dO := curO
        dH := curH
        dL := curL
        dC := close
        decide := true

// ---------- day history (closes, true ranges, close-to-close returns)
var closes = array.new_float()
var trs    = array.new_float()
var rets   = array.new_float()
float prevC = na
float atr14 = na
float sig20 = na
float ibs = na
float r1 = na
if decide
    prevC := array.size(closes) > 0 ? array.last(closes) : na
    sig20 := array.size(rets) >= 20 ? array.stdev(rets, false) : na
    tr = na(prevC) ? dH - dL : math.max(dH - dL, math.abs(dH - prevC), math.abs(dL - prevC))
    array.push(trs, tr)
    if array.size(trs) > 14
        array.shift(trs)
    atr14 := array.size(trs) == 14 ? array.avg(trs) : na
    r1 := na(prevC) ? na : dC / prevC - 1
    if not na(r1)
        array.push(rets, r1)
        if array.size(rets) > 20
            array.shift(rets)
    array.push(closes, dC)
    if array.size(closes) > 30
        array.shift(closes)
    ibs := dH != dL ? (dC - dL) / (dH - dL) : 0.5
"""


def head(title_status, lines, sydney):
    return "\n".join([f"// {title_status}", "// UNTESTED in TradingView - PA Lab round 7 (R7-T1, 2026-12-22). Paper trade / 1 contract only, not proven."]
                     + [f"// {x}" for x in lines] + [f"// {x}" for x in sydney]) + "\n" + COMMON_HEAD


def strat(title, short, pyramid=0):
    assert len(title) < 120, (len(title), title)
    return (f'//@version=6\nstrategy("{title}",\n     shorttitle = "{short}", overlay = true, initial_capital = 10000, '
            'margin_long = 0, margin_short = 0,\n     max_bars_back = 500, commission_type = strategy.commission.percent, '
            'commission_value = 0.003, slippage = 1,\n     process_orders_on_close = true, backtest_fill_limits_assumption = 1, '
            f'pyramiding = {pyramid})\n')


def S(idea, unit="-"):
    f = rd.OUT / idea / f"pick_summary{'' if unit == '-' else '_' + unit}.json"
    return json.loads(f.read_text())


def fmt(s, key="sharpe"):
    return " / ".join(f"{s[key][k]:.2f}" for k in ("p1", "p2", "p3"))


def lab_lines(s, rule, extra=()):
    d = s["dayshift"]
    return [f"Lab result, real costs, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025:",
            f"  Nasdaq (MNQ) {fmt(s)} on {s['trades']['p1']} / {s['trades']['p2']} / {s['trades']['p3']} trades; "
            f"S&P (MES) {fmt(s, 'es_sharpe')}.",
            f"  1 MNQ: about ${s['mnq_per_year']:,.0f} a year, ${s['mnq_avg_trade']:,.0f} a trade; 1 MES about "
            f"${s['mes_per_year']:,.0f} a year. Held {s['hold_hours']['mean']:.1f} hours on average.",
            f"  Luck tests: day-shift placebo family-wise p {d['p_familywise']:.3f} (single {d['p_single']:.3f}); "
            f"deflated Sharpe {s['dsr']['dsr']:.2f}."] + list(extra) + [f"Rules: {rule[0]}"] + [f"  {x}" for x in rule[1:]]


# ------------------------------------------------------------------ idea 2
def p_dip_limit():
    s, ss = S("dip_limit_day", "long"), S("dip_limit_day", "short")
    title = "NEAR-MISS (few trades) - PA Lab dip-day limit day trade (MNQ/MES/NNQ 1-15m) - UNTESTED - needs to be backtested"
    hdr = head("NEAR-MISS - failed 30 trades per period (29 in Oct 2021-Jul 2024, 8 in Aug 2024-Dec 2025) and the S&P "
               "Dec 2012-Sep 2021 (-0.03).",
               lab_lines(s, ["at the 16:00 New York close, if the day closed in the bottom 25% of its 09:30-16:00 range",
                             "(IBS < 0.25) AND yesterday's VXN (Nasdaq) / VIX close is >= 5% above its 10-day average,",
                             "place a BUY LIMIT at the close - 0.25 x ATR(14) for the next session (09:30-15:55 NY).",
                             "If filled: resting sell limit (target) at that signal day's close; else sell at the 16:00 close.",
                             "No stop by default (wide stops / none were best on this dip family)."],
                         ["  Without the VIX/VXN gate (input): about 3x the trades but Sharpe 0.81 / 0.91 / 0.36.",
                          "  Shorts (input, OFF; same limit/exit/stop settings): IBS > 0.75 below the 200-day average - lost in",
                          f"  2021-2025 in the lab ({fmt(ss)}); only for testing."]),
               ["SYDNEY: the signal is known at the 16:00 NY close (08:00 Sydney Nov-Mar, 06:00 Apr-Oct). Place the limit +",
                "  target before bed: they only work 09:30-15:55 NY (01:30-07:55 Sydney summer / 23:30-05:55 winter).",
                "  The 16:00 'flat by the close' exit is 08:00 Sydney Nov-Mar (by hand); Apr-Sep it needs a timed order /",
                "  Trade-at-Settlement / an alert to a broker (the user is asleep at 06:00)."])
    body = COMMON_CODE + """
ibsMax  = input.float(0.25, "Signal: IBS below (0.25 = close in the bottom 25% of the day)", step = 0.05)
useVix  = input.bool(true, "Only when yesterday's VXN/VIX is stretched above its 10-day average")
sMin    = input.float(0.05, "Stretch at least (0.05 = 5% above the 10-day average)", step = 0.01)
kAtr    = input.float(0.25, "Buy limit = close minus this x ATR(14)", step = 0.25, minval = 0)
winSel  = input.string("09:30-15:55 only", "Limit works", options = ["09:30-15:55 only", "From 18:00 (overnight) to 15:55"])
exitSel = input.string("Target at the signal day's close, else 16:00", "Exit", options = ["Target at the signal day's close, else 16:00", "16:00 close only", "Target fill + 0.5 x ATR, else 16:00", "Target fill + 1 x ATR, else 16:00"])
stopSel = input.string("None", "Stop", options = ["None", "1 x ATR(14)", "1.5 x ATR(14)"])
doShort = input.bool(false, "Also shorts (lab: lost in 2021-2025)")
volSel  = input.string("Auto", "Volatility index", options = ["Auto", "VXN", "VIX"], group = "Volatility")
vxnSym  = input.symbol("CBOE:VXN", "VXN symbol", group = "Volatility")
vixSym  = input.symbol("CBOE:VIX", "VIX symbol", group = "Volatility")
""" + DAY_BUILDER.replace("CLOSEMIN", "960") + """
// yesterday's VXN/VIX close vs the 10-day average of the closes up to yesterday (never today's close)
chartKey = dayKey(time)
volVals(sym) =>
    [vt, c0, c1, s0, s1] = request.security(sym, "D", [time_tradingday, close, close[1], ta.sma(close, 10), ta.sma(close, 10)[1]], lookahead = barmerge.lookahead_on)
    same = year(vt, "UTC") * 10000 + month(vt, "UTC") * 100 + dayofmonth(vt, "UTC") == chartKey
    [same ? c1 : c0, same ? s1 : s0]
isNas = str.contains(syminfo.root, "NQ") or str.contains(syminfo.ticker, "QQQ") or str.contains(syminfo.ticker, "NDX")
[xC1, xS1] = volVals(vxnSym)
[vC1, vS1] = volVals(vixSym)
useVxn = volSel == "VXN" or (volSel == "Auto" and isNas)
ivp = useVxn ? xC1 : vC1
ivs = useVxn ? xS1 : vS1
stretched = not na(ivs) and ivp >= (1 + sMin) * ivs
sma200 = request.security(histTk, "D", ta.sma(close, 200)[1], lookahead = barmerge.lookahead_on)

var float pendL = na
var int   pendDir = 0
var float sigC = na
var float sigAtr = na
var bool  armed = false
// flat by the 16:00 close; unfilled orders are cancelled
if decide
    if strategy.position_size != 0
        strategy.close_all(comment = "16:00")
    strategy.cancel("Dip")
    strategy.cancel("Pop")
    pendDir := 0
    armed := false
    if not na(atr14)
        if ibs < ibsMax and (not useVix or stretched)
            pendDir := 1
            pendL := tickRound(dC - kAtr * atr14, false)
        else if doShort and ibs > 1 - ibsMax and not na(sma200) and dC < sma200
            pendDir := -1
            pendL := tickRound(dC + kAtr * atr14, true)
        sigC := dC
        sigAtr := atr14
rthOnly = syminfo.type != "futures"
placeNow = rthOnly ? decide : winSel == "09:30-15:55 only" ? endsAt(570) : (mo >= 1080 and not decide)
if pendDir != 0 and not armed and placeNow
    if pendDir > 0
        strategy.entry("Dip", strategy.long, qty = orderQty(), limit = pendL)
    else
        strategy.entry("Pop", strategy.short, qty = orderQty(), limit = pendL)
    armed := true
if armed and endsAt(955) and strategy.position_size == 0
    strategy.cancel("Dip")
    strategy.cancel("Pop")
    pendDir := 0
    armed := false
// exits while in the trade: target and stop rest from the fill
if strategy.position_size != 0
    fillPx = strategy.position_avg_price
    dir = strategy.position_size > 0 ? 1 : -1
    float tg = na
    if exitSel == "Target at the signal day's close, else 16:00"
        tg := sigC
    else if exitSel == "Target fill + 0.5 x ATR, else 16:00"
        tg := fillPx + dir * 0.5 * sigAtr
    else if exitSel == "Target fill + 1 x ATR, else 16:00"
        tg := fillPx + dir * 1.0 * sigAtr
    if not na(tg) and dir * (tg - fillPx) <= 0
        tg := fillPx + dir * syminfo.mintick
    float st = na
    if stopSel == "1 x ATR(14)"
        st := fillPx - dir * sigAtr
    else if stopSel == "1.5 x ATR(14)"
        st := fillPx - dir * 1.5 * sigAtr
    tgR = na(tg) ? na : tickRound(tg, dir > 0)
    stR = na(st) ? na : tickRound(st, dir < 0)
    if not na(tgR) or not na(stR)
        strategy.exit("DipX", "Dip", limit = tgR, stop = stR)
        strategy.exit("PopX", "Pop", limit = tgR, stop = stR)
plot(pendDir != 0 ? pendL : na, "Next-day limit", color.new(color.green, 0), style = plot.style_linebr)
"""
    return hdr + strat(title, "Dip limit day") + body


# ------------------------------------------------------------------ idea 3
def p_close_pressure():
    s = S("close_pressure_fade")
    title = "NEAR-MISS (lost Aug 2024-Dec 2025) - PA Lab closing-pressure overnight fade - UNTESTED - needs to be backtested"
    hdr = head("NEAR-MISS - failed Sharpe 0.5 in Oct 2021-Jul 2024 and Aug 2024-Dec 2025 (lost money there), 30 trades per "
               "period, the S&P, the luck tests.",
               lab_lines(s, ["at the 16:00 NY close, if today's close-to-close move is at least 2 x its 20-day standard",
                             "deviation AND the last 30 minutes (15:30-16:00) moved the same way, FADE it at the close:",
                             "buy after a big down day, sell after a big up day. Out at 10:00 NY next session.",
                             "Resting stop 1.5 x ATR(14)."]),
               ["SYDNEY: entry at 16:00 NY = 08:00 Sydney Nov-Mar (by hand) / 06:00 Apr-Oct (needs Trade-at-Settlement or",
                "  an alert). The 10:00 NY exit = 02:00 Sydney Nov-Mar (asleep: timed order / automation) / 00:00 Apr-Oct.",
                "  The stop rests overnight."])
    body = COMMON_CODE + """
zMin    = input.float(2.0, "Big day = move at least this x 20-day st. dev.", step = 0.5)
useL30  = input.bool(true, "Only if the last 30 minutes moved the same way")
sides   = input.string("Both", "Sides", options = ["Both", "Buys only"])
exitSel = input.string("10:00", "Exit next session at", options = ["08:25", "09:30", "10:00"])
stopK   = input.float(1.5, "Stop (x ATR 14)", step = 0.5)
""" + DAY_BUILDER.replace("CLOSEMIN", "960") + """
var float c1530 = na
if endsAt(930)
    c1530 := close
exitMin = exitSel == "08:25" ? 505 : exitSel == "09:30" ? 570 : 600
var int entryT = na
if strategy.position_size != 0 and atOrAfter(exitMin) and not na(entryT) and time - entryT > 4 * 3600 * 1000
    strategy.close_all(comment = "morning")
if decide and strategy.position_size == 0 and not na(r1) and not na(sig20) and not na(atr14)
    l30 = na(c1530) ? na : dC / c1530 - 1
    big = math.abs(r1) >= zMin * sig20 and (not useL30 or (not na(l30) and math.sign(l30) == math.sign(r1)))
    if big and r1 < 0
        strategy.entry("Fade", strategy.long, qty = orderQty())
        strategy.exit("FadeX", "Fade", stop = tickRound(dC - stopK * atr14, false))
        entryT := time
    else if big and r1 > 0 and sides == "Both"
        strategy.entry("Fade", strategy.short, qty = orderQty())
        strategy.exit("FadeX", "Fade", stop = tickRound(dC + stopK * atr14, true))
        entryT := time
"""
    return hdr + strat(title, "Close fade") + body


# ------------------------------------------------------------------ idea 4
def p_last_hour():
    s = S("last_hour_fade")
    title = "NEAR-MISS (few trades) - PA Lab last-hour fade, buy a weak last hour (MNQ/MES/NNQ) - UNTESTED - needs to be backtested"
    hdr = head("NEAR-MISS - failed 30 trades per period (25 in Oct 2021-Jul 2024, 11 in Aug 2024-Dec 2025), beats holding "
               "the index, the luck tests.",
               lab_lines(s, ["at the 16:00 NY close, if the LAST HOUR (15:00-16:00) fell by at least 1.5 x the standard",
                             "deviation of the last hour over the previous 60 days, buy at the close (buys only by default).",
                             "Sell at the next session's 16:00 close. Resting stop 1.0 x ATR(14).",
                             "The 60-day last-hour spread comes from the History symbol's 1-hour candles (no long warm-up)."],
                         ["  74% of its trades are also IBS < 0.2 days (the user's IBS dip); the other 26% made money too."]),
               ["SYDNEY: entry and exit are both at the 16:00 NY close = 08:00 Sydney Nov-Mar (fully by hand); Apr-Oct the",
                "  close is 06:00 Sydney (asleep): Trade-at-Settlement / a timed order / an alert. The stop rests."])
    body = COMMON_CODE + """
kSd     = input.float(1.5, "Weak last hour = fall of at least this x its 60-day st. dev.", step = 0.5)
sides   = input.string("Buys only", "Sides", options = ["Buys only", "Both"])
exitSel = input.string("16:00", "Exit next session at", options = ["10:00", "12:00", "16:00"])
stopK   = input.float(1.0, "Stop (x ATR 14)", step = 0.5)
""" + DAY_BUILDER.replace("CLOSEMIN", "960") + """
var float c1500 = na
if endsAt(900)
    c1500 := close
// 60-day st. dev. of the 15:00-16:00 move, from the History symbol's 1-hour candles (days before today only)
lhStd() =>
    var a = array.new_float()
    float out = na
    if hour(time, "America/New_York") == 15 and minute(time, "America/New_York") == 0
        out := array.size(a) >= 60 ? array.stdev(a, false) : na
        array.push(a, close / open - 1)
        if array.size(a) > 60
            array.shift(a)
    out
sdH = request.security(histTk, "60", lhStd(), lookahead = barmerge.lookahead_off)
var float sdKeep = na
if not na(sdH)
    sdKeep := sdH
var int entryT = na
if strategy.position_size != 0
    if exitSel == "16:00"
        if decide and time - entryT > 4 * 3600 * 1000
            strategy.close_all(comment = "next close")
    else if atOrAfter(exitSel == "10:00" ? 600 : 720) and time - entryT > 4 * 3600 * 1000
        strategy.close_all(comment = "next session")
if decide and strategy.position_size == 0 and not na(c1500) and not na(sdKeep) and not na(atr14)
    lh = dC / c1500 - 1
    if lh <= -kSd * sdKeep
        strategy.entry("LH", strategy.long, qty = orderQty())
        strategy.exit("LHX", "LH", stop = tickRound(dC - stopK * atr14, false))
        entryT := time
    else if sides == "Both" and lh >= kSd * sdKeep
        strategy.entry("LH", strategy.short, qty = orderQty())
        strategy.exit("LHX", "LH", stop = tickRound(dC + stopK * atr14, true))
        entryT := time
"""
    return hdr + strat(title, "Last-hour fade") + body


# ------------------------------------------------------------------ idea 5
def p_weak_mornings():
    s = S("weak_mornings")
    title = "NEAR-MISS (lost Oct 2021-Jul 2024) - PA Lab two weak mornings, buy the close - UNTESTED - needs to be backtested"
    hdr = head("NEAR-MISS - failed Sharpe 0.5 in Oct 2021-Jul 2024 (lost money there), beats holding the index, the luck tests.",
               lab_lines(s, ["at the 16:00 NY close, if the first half hour (09:30-10:00) fell on each of the last 2 days",
                             "(today included) AND today closed in the bottom half of its range (IBS < 0.5), buy at the",
                             "close. Sell at the next session's 16:00 close. No stop.",
                             "Price-only stand-in for Quantpedia's morning order-flow signal (the CFD data has no volume)."]),
               ["SYDNEY: entry and exit at the 16:00 NY close = 08:00 Sydney Nov-Mar (by hand); Apr-Oct 06:00 Sydney needs",
                "  Trade-at-Settlement / a timed order / an alert."])
    body = COMMON_CODE + """
nDays   = input.int(2, "Weak first half hour on this many days in a row", minval = 1, maxval = 3)
useIbs  = input.bool(true, "Only if today closed in the bottom half of its range (IBS < 0.5)")
exitSel = input.string("16:00", "Exit next session at", options = ["08:25", "09:30", "16:00"])
""" + DAY_BUILDER.replace("CLOSEMIN", "960") + """
var float c1000 = na
if endsAt(600)
    c1000 := close
var weak = array.new_bool()
var int entryT = na
if strategy.position_size != 0
    if exitSel == "16:00"
        if decide and time - entryT > 4 * 3600 * 1000
            strategy.close_all(comment = "next close")
    else if atOrAfter(exitSel == "08:25" ? 505 : 570) and time - entryT > 4 * 3600 * 1000
        strategy.close_all(comment = "morning")
if decide
    array.push(weak, not na(c1000) and c1000 < dO)
    if array.size(weak) > 3
        array.shift(weak)
    bool allWeak = array.size(weak) >= nDays
    if allWeak
        for j = array.size(weak) - nDays to array.size(weak) - 1
            allWeak := allWeak and array.get(weak, j)
    c1000 := na
    if strategy.position_size == 0 and allWeak and (not useIbs or ibs < 0.5)
        strategy.entry("WM", strategy.long, qty = orderQty())
        entryT := time
"""
    return hdr + strat(title, "Weak mornings") + body


# ------------------------------------------------------------------ idea 6
def p_pre_holiday():
    s = S("pre_holiday")
    title = "NEAR-MISS (lost Oct 2021-Jul 2024) - PA Lab pre-holiday close, 2-day hold - UNTESTED - needs to be backtested"
    pr = s["pooled"]
    hdr = head("NEAR-MISS - failed Sharpe 0.5 in Oct 2021-Jul 2024 (lost money there), 30 trades per period, the S&P, "
               "beats holding, the luck tests.",
               lab_lines(s, ["buy at the close of the last session before each NYSE market holiday or half-day (13:00 close",
                             "on half-days); sell at the close 2 sessions later. Resting stop 2 x ATR(14).",
                             "NYSE holidays and half-days are computed from the calendar rules (unplanned closures are not known)."],
                         [f"  Judged pooled Nasdaq + S&P: {pr['pool_p1_sh']:.2f} / {pr['pool_p2_sh']:.2f} / {pr['pool_p3_sh']:.2f}."]),
               ["SYDNEY: entry at the US close = 08:00 Sydney Nov-Mar by hand (05:00-06:00 Apr-Oct: Trade-at-Settlement / alert);",
                "  exit 2 closes later, the same way. About 10 trades a year."])
    body = COMMON_CODE + """
exitSel = input.string("2 closes later", "Exit", options = ["Next 09:30", "Next close", "2 closes later"])
useIbs  = input.bool(false, "Only if the day closed in the bottom half of its range (IBS < 0.5)")
stopK   = input.float(2.0, "Stop (x ATR 14)", step = 0.5)

// ---- NYSE calendar rules ----
easterKey(y) =>
    a = y % 19
    b = math.floor(y / 100)
    c = y % 100
    d = math.floor(b / 4)
    e = b % 4
    f = math.floor((b + 8) / 25)
    g = math.floor((b - f + 1) / 3)
    h = (19 * a + b - d - g + 15) % 30
    i = math.floor(c / 4)
    kk = c % 4
    l = (32 + 2 * e + 2 * i - h - kk) % 7
    m = math.floor((a + 11 * h + 22 * l) / 451)
    mon = math.floor((h + l - 7 * m + 114) / 31)
    dd = ((h + l - 7 * m + 114) % 31) + 1
    timestamp("UTC", y, mon, dd, 0, 0)
DAY = 86400000
nthWd(y, mon, wd, n) =>
    t0 = timestamp("UTC", y, mon, 1, 0, 0)
    w0 = dayofweek(t0, "UTC")
    t0 + ((wd - w0 + 7) % 7) * DAY + (n - 1) * 7 * DAY
lastWd(y, mon, wd) =>
    tEnd = timestamp("UTC", mon == 12 ? y + 1 : y, mon == 12 ? 1 : mon + 1, 1, 0, 0) - DAY
    tEnd - ((dayofweek(tEnd, "UTC") - wd + 7) % 7) * DAY
observed(t, satToFri) =>
    w = dayofweek(t, "UTC")
    w == dayofweek.saturday ? (satToFri ? t - DAY : na) : w == dayofweek.sunday ? t + DAY : t
isHoliday(t) =>
    y = year(t, "UTC")
    nyd = observed(timestamp("UTC", y, 1, 1, 0, 0), false)
    jt = y >= 2022 ? observed(timestamp("UTC", y, 6, 19, 0, 0), true) : na
    (not na(nyd) and t == nyd) or (not na(jt) and t == jt) or (y >= 1998 and t == nthWd(y, 1, dayofweek.monday, 3)) or t == nthWd(y, 2, dayofweek.monday, 3) or t == easterKey(y) - 2 * DAY or t == lastWd(y, 5, dayofweek.monday) or t == observed(timestamp("UTC", y, 7, 4, 0, 0), true) or t == nthWd(y, 9, dayofweek.monday, 1) or t == nthWd(y, 11, dayofweek.thursday, 4) or t == observed(timestamp("UTC", y, 12, 25, 0, 0), true)
isHalf(t) =>
    y = year(t, "UTC")
    w = dayofweek(t, "UTC")
    thx = nthWd(y, 11, dayofweek.thursday, 4)
    t == thx + DAY or ((t == timestamp("UTC", y, 12, 24, 0, 0) or t == timestamp("UTC", y, 7, 3, 0, 0)) and w >= dayofweek.monday and w <= dayofweek.thursday and not isHoliday(t))
nextSession(t) =>
    int n = t + DAY
    for j = 0 to 9
        w = dayofweek(n, "UTC")
        if w == dayofweek.saturday or w == dayofweek.sunday or isHoliday(n)
            n += DAY
    n
todayT = timestamp("UTC", year(time, sessTz), month(time, sessTz), dayofmonth(time, sessTz), 0, 0)
todayHalf = isHalf(todayT)
CLOSE_T = todayHalf ? 780 : 960
""" + DAY_BUILDER.replace("CLOSEMIN", "CLOSE_T") + """
// event: the next weekday is a holiday, or the next session is a half-day
nxtWd = todayT + (dayofweek(todayT, "UTC") == dayofweek.friday ? 3 : 1) * DAY
isEvent = isHoliday(nxtWd) or isHalf(nextSession(todayT))
var int entryT = na
var int closesSeen = 0
if strategy.position_size != 0
    if exitSel == "Next 09:30"
        if atOrAfter(570) and time - entryT > 4 * 3600 * 1000
            strategy.close_all(comment = "next open")
    else if decide and time - entryT > 4 * 3600 * 1000
        closesSeen += 1
        if closesSeen >= (exitSel == "Next close" ? 1 : 2)
            strategy.close_all(comment = "time")
if decide and strategy.position_size == 0 and isEvent and not na(atr14) and (not useIbs or ibs < 0.5)
    strategy.entry("Hol", strategy.long, qty = orderQty())
    strategy.exit("HolX", "Hol", stop = tickRound(dC - stopK * atr14, false))
    entryT := time
    closesSeen := 0
"""
    return hdr + strat(title, "Pre-holiday") + body


# ------------------------------------------------------------------ idea 7
def p_fear_night():
    s = S("fear_night")
    title = "NEAR-MISS (lost Oct 2021-Jul 2024) - PA Lab high-VIX night window 23:30-03:30 NY - UNTESTED - needs to be backtested"
    hdr = head("NEAR-MISS - failed Sharpe 0.5 in Oct 2021-Jul 2024 and Aug 2024-Dec 2025, the S&P, beats holding, the luck tests.",
               lab_lines(s, ["when today's VIX close is at or above its 70th percentile of the last 252 days, buy at 23:30",
                             "New York (the evening before the next session; Sunday for Monday) and sell at 03:30 NY.",
                             "Resting stop 1.5 x the average 23:30-03:30 move of the last 20 nights."],
                         ["  Every night without the VIX condition: 0.18 / -0.40 / -0.16 (the condition is what helps)."]),
               ["SYDNEY: 23:30-03:30 NY = 15:30-19:30 Sydney Nov-Mar, 13:30-17:30 Apr-Oct: placed and closed by hand while",
                "  awake. Futures only (QQQ/SPY have no overnight candles)."])
    body = COMMON_CODE + """
pct     = input.int(70, "VIX at or above this percentile of the last 252 days", minval = 50, maxval = 95)
useDown = input.bool(false, "Only after a down session (16:00 close below the 09:30 open)")
winSel  = input.string("23:30-03:30", "Window (New York)", options = ["23:30-03:30", "02:00-04:00"])
stopK   = input.float(1.5, "Stop = this x the window's average move of the last 20 nights", step = 0.5)
vixSym  = input.symbol("CBOE:VIX", "VIX symbol")
""" + DAY_BUILDER.replace("CLOSEMIN", "960") + """
var bool lastDown = false
if decide
    lastDown := dC < dO
[vC, vP] = request.security(vixSym, "D", [close, ta.percentile_linear_interpolation(close, 252, pct)], lookahead = barmerge.lookahead_off)
inMin = winSel == "23:30-03:30" ? 1410 : 120
outMin = winSel == "23:30-03:30" ? 210 : 240
var moves = array.new_float()
var float cIn = na
var int entryT = na
wd = dayofweek(time, sessTz)
eveOk = winSel == "23:30-03:30" ? (wd != dayofweek.friday and wd != dayofweek.saturday) : (wd != dayofweek.saturday and wd != dayofweek.sunday)
if endsAt(outMin) and not na(cIn)
    array.push(moves, math.abs(close - cIn))
    if array.size(moves) > 20
        array.shift(moves)
    cIn := na
    if strategy.position_size != 0
        strategy.close_all(comment = "window end")
if endsAt(inMin) and eveOk
    avgMove = array.size(moves) >= 15 ? array.avg(moves) : na
    cIn := close
    if strategy.position_size == 0 and not na(avgMove) and not na(vP) and vC >= vP and (not useDown or lastDown)
        strategy.entry("Night", strategy.long, qty = orderQty())
        strategy.exit("NightX", "Night", stop = tickRound(close - stopK * avgMove, false))
        entryT := time
"""
    return hdr + strat(title, "Fear night") + body


def main():
    out = {"dip_limit_day": p_dip_limit, "close_pressure_fade": p_close_pressure, "last_hour_fade": p_last_hour,
           "weak_mornings": p_weak_mornings, "pre_holiday": p_pre_holiday, "fear_night": p_fear_night}
    for idea, fn in out.items():
        if idea == "dip_limit_day" and "SAFETY CLOSE" in (rd.OUT / idea / "candidate.pine").read_text():
            print(idea, "skipped: hand-fixed after this generator ran (safety close, 28 Dec 2026)")
            continue
        txt = fn()
        (rd.OUT / idea / "candidate.pine").write_text(txt)
        print(idea, len(txt.splitlines()), "lines")


if __name__ == "__main__":
    main()
