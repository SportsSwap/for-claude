"""Writes results/research_bots/intraday11/{I16,M01,I17,I01}/candidate.pine from the shared blocks below and report.json.
Run from pa_lab: .venv/bin/python -I scripts/research_bots/intraday11/i11a_pine.py (overwrites the four files)."""
import json
import sys
from pathlib import Path

if __name__ == "__main__" and "--overwrite-reviewed-scripts" not in sys.argv:
    raise SystemExit("The four candidate.pine files were hand-fixed after this generator ran (PINE_REVIEW.md); "
                     "re-running would undo the fixes. Pass --overwrite-reviewed-scripts only if you mean that.")
OUT = Path(__file__).resolve().parents[3] / "results" / "research_bots" / "intraday11"

HDR_COMMON = """// SYDNEY: New York 09:30-16:00 = 01:30-08:00 Sydney in the Sydney summer (Nov to mid-Mar), 23:30-06:00 in the Sydney winter
//   (Apr to early Oct), 00:30-07:00 in the few weeks between. {syd}
// COSTS: preset 0.003% a side + 1 tick so it runs on any symbol. For MNQ set Settings > Properties: commission $0.62 per
//   contract per side, slippage 1 tick (then try 2 and 3 ticks). The preset is about $1.50 a side on MNQ, more than real.
// SIZE: Position size "Auto" = 1 contract on futures, % of equity on stocks, ETFs, indices and coins. Margin check off (0%).
// STARTING CAPITAL: preset $25,000 covers 1 MNQ (worst drop in the lab {dd}). NQ1! / ES1! / GC1!: 100,000 or more.
// FILLS: TradingView fills targets on a touch. The lab counted that way AND the stricter way (target only if price trades
//   through; stop first): the results were the same to 2 decimals. On 5-minute candles TradingView must guess whether the
//   stop or the target came first; "Bar magnifier" (Properties, paid plans) or a 1-minute chart is closer to the lab.
// HOW FAR BACK: TradingView loads about 5,000 candles on the free plan, 10,000 on Essential / Plus, 20,000 on Premium.
//   On 5-minute futures candles (276 a day) that is only about 18, 36 or 72 trading days; on 1-minute 4, 7 or 14 days.
//   For years of history use Deep Backtesting. MNQ1! starts May 2019; NQ1! goes back further ($20 a point: divide by 10).
//   Contract rolls do not matter: every trade opens and closes the same day.
// HALF DAYS: out at 13:00 New York (day after Thanksgiving, 24 Dec, 3 Jul); no trades on US market holidays (built-in
//   calendar, only used on the New York hours). One-off closures are not in it.
// NNQ1! / NES1! (E-nano) work; {hist}
//   NNQ's bigger tick costs ~2.25 points a round trip: about ${nano} a year.
// Gold and ASX: works on COMEX:GC1!/MGC1!/1OZ1!, XAUUSD, GLD, ASX24:AP1!/AM1!, ASX:XJO and ASX shares (Market hours input,
//   Auto = that market's own day; all times below move with its open and close). NOT tested in the lab on gold or ASX -
//   those are your own first tests. Set real costs in Properties.{pre}
//@version=6
"""
PRE = """
//   ASX has no trading in the half hour before its open (SPI night session ends 07:00, shares open 10:00), so this rule
//   cannot trade there: the message box will say so."""

INPUT_MKT = '''
// ---- Market hours: Auto = New York 09:30-16:00 on US charts (as the lab); gold and ASX use their own day
mktSel  = input.string("Auto", "Market hours", options = ["Auto", "New York 09:30-16:00", "COMEX gold 08:20-13:30 New York", "ASX SPI futures 09:50-16:30 Sydney", "ASX shares 10:00-16:00 Sydney", "Custom"], group = "Market")
mktCust = input.session("0930-1600", "Custom hours", group = "Market")
mktCtz  = input.string("America/New_York", "Custom time zone", group = "Market")
bool isAsx  = syminfo.prefix == "ASX" or syminfo.prefix == "ASX24" or syminfo.timezone == "Australia/Sydney"
bool isGold = syminfo.root == "GC" or syminfo.root == "MGC" or syminfo.root == "1OZ" or str.contains(syminfo.ticker, "XAU") or syminfo.ticker == "GLD"
string mkt  = mktSel != "Auto" ? mktSel : isAsx ? (syminfo.type == "futures" ? "ASX SPI futures 09:50-16:30 Sydney" : "ASX shares 10:00-16:00 Sydney") : isGold ? "COMEX gold 08:20-13:30 New York" : "New York 09:30-16:00"
hhmm(string s) => int(str.tonumber(str.substring(s, 0, 2))) * 60 + int(str.tonumber(str.substring(s, 2, 4)))
int openM  = mkt == "Custom" ? hhmm(str.substring(mktCust, 0, 4)) : str.contains(mkt, "COMEX") ? 500 : str.contains(mkt, "SPI") ? 590 : str.contains(mkt, "ASX shares") ? 600 : 570
int closeM = mkt == "Custom" ? hhmm(str.substring(mktCust, 5, 9)) : str.contains(mkt, "COMEX") ? 810 : str.contains(mkt, "SPI") ? 990 : 960
string TZ  = mkt == "Custom" ? mktCtz : str.contains(mkt, "Sydney") ? "Australia/Sydney" : "America/New_York"

// ---- Position size
sizeMode = input.string("Auto", "Position size", options = ["Auto", "1 contract/share", "% of equity"], group = "Position size")
sizePct  = input.float(100.0, "% of equity", minval = 0.1, maxval = 100, group = "Position size", tooltip = "Auto = 1 contract on futures; this % of equity on stocks, ETFs, indices and coins.")
orderQty() =>
    string m = sizeMode == "Auto" ? (syminfo.type == "futures" ? "1 contract/share" : "% of equity") : sizeMode
    float q = 1.0
    if m == "% of equity"
        float raw = strategy.equity * sizePct / 100 / (close * syminfo.pointvalue)
        q := syminfo.type == "crypto" ? math.floor(raw * 1e6) / 1e6 : math.max(1, math.floor(raw))
    q

// ---- US calendar: 2 = market holiday (no trades), 1 = 13:00 close, 0 = normal day. Only used on the New York hours
usDay() =>
    int y = year(time, TZ)
    int m = month(time, TZ)
    int d = dayofmonth(time, TZ)
    int w = dayofweek(time, TZ)
    bool mon = w == dayofweek.monday
    bool fri = w == dayofweek.friday
    bool hol = (m == 1 and (d == 1 or (d == 2 and mon) or (mon and d >= 15 and d <= 21))) or (m == 2 and mon and d >= 15 and d <= 21) or (m == 5 and mon and d >= 25) or (m == 9 and mon and d <= 7)
    hol := hol or (m == 6 and y >= 2022 and (d == 19 or (d == 18 and fri) or (d == 20 and mon))) or (m == 7 and (d == 4 or (d == 3 and fri) or (d == 5 and mon)))
    hol := hol or (m == 11 and w == dayofweek.thursday and d >= 22 and d <= 28) or (m == 12 and (d == 25 or (d == 24 and fri) or (d == 26 and mon)))
    bool monThu = w >= dayofweek.monday and w <= dayofweek.thursday
    bool half = (m == 11 and fri and d >= 23 and d <= 29) or (m == 12 and d == 24 and monThu) or (m == 7 and d == 3 and monThu)
    hol ? 2 : half ? 1 : 0

// ---- the clock (minutes after midnight in the market's own time zone)
int tfMin   = int(timeframe.in_seconds() / 60)
bool okTf   = timeframe.isintraday and (tfMin == 1 or tfMin == 5)
int oMin    = hour(time, TZ) * 60 + minute(time, TZ)
int cMin    = oMin + tfMin
int dayKey  = year(time, TZ) * 10000 + month(time, TZ) * 100 + dayofmonth(time, TZ)
int usd     = mkt == "New York 09:30-16:00" ? usDay() : 0
int endM    = usd == 1 ? 780 : closeM
bool inSess = okTf and usd != 2 and oMin >= openM and oMin < endM
'''

INPUT_AGREE = '''
// ---- the last 5 minutes before the open (09:25-09:30): direction of that 5-minute bar
var int curDay = 0
var float agO = na
var float agC = na
var int agN = 0
bool newDay = dayKey != curDay
if newDay
    curDay := dayKey
    agO := na
    agC := na
    agN := 0
if okTf and oMin >= openM - 5 and oMin < openM
    if na(agO)
        agO := open
    agC := close
    agN += tfMin
int agDir = agN < 3 or na(agO) ? 0 : agC > agO ? 1 : agC < agO ? -1 : 0
'''

FLAT = '''
// ---- flat at the close of the last candle of the session (or on any candle outside the session, as a safety net)
if strategy.position_size != 0 and (cMin == endM or not inSess)
    strategy.close_all(comment = "Session close", immediately = true)
'''


def msg(cases):
    s = '''
// ---- plain message on the chart when the script has made no trade at all (not a rule)
var table msgBox = table.new(position.top_right, 1, 1)
if barstate.islast
    string txt = ""
    if strategy.closedtrades + strategy.opentrades == 0
'''
    for i, (c, t) in enumerate(cases):
        s += f"        {'if ' + c if i == 0 else 'else if ' + c if c else 'else'}\n            txt := \"{t}\"\n"
    return s + '''    table.cell(msgBox, 0, 0, txt, text_color = color.white, bgcolor = txt == "" ? color.new(color.red, 100) : color.new(color.red, 0))
'''


def strat(title, short, extra=""):
    assert len(title) <= 120, (len(title), title)
    return f'''strategy("{title}",
     shorttitle = "{short}", overlay = true, initial_capital = 25000, margin_long = 0, margin_short = 0,
     commission_type = strategy.commission.percent, commission_value = 0.003, slippage = 1,
     process_orders_on_close = false, pyramiding = 0, max_bars_back = 500{extra})
'''


def i16(rule, title, short, head):
    m01 = rule == "M01"
    pick = "Lab pick: 15-minute closes, target 5R" if m01 else "Lab pick: 5-minute closes, target 5R"
    pb = 15 if m01 else 5
    s = head + strat(title, short) + f'''
preset  = input.string("{pick}", "Version", options = ["{pick}", "As sent: 5-minute closes, target 3R", "Custom"])
custBar = input.int(5, "Custom: signal candle (minutes)", options = [5, 15])
custR   = input.float(3.0, "Custom: target (x the stop distance)", minval = 0.1, step = 0.5)
useAg   = input.bool({"true" if m01 else "false"}, "Trade only if the last 5 minutes before the open went the same way", tooltip = "{"This is M01's filter. Off = the plain box breakout (I16)." if m01 else "Off = I16. On = M01 (the box breakout with the 09:25 filter)."}")
int sigMin  = preset == "Custom" ? custBar : str.startswith(preset, "As sent") ? 5 : {pb}
float tgtR  = preset == "Custom" ? custR : str.startswith(preset, "As sent") ? 3.0 : 5.0
''' + INPUT_MKT + INPUT_AGREE + '''
// ---- the box: high and low of the 30 minutes before the open (09:00-09:30)
var float boxH = na
var float boxL = na
var int boxN = 0
var bool done = false
var int boxDays = 0
var int outDays = 0
if newDay
    boxH := na
    boxL := na
    boxN := 0
    done := false
if okTf and oMin >= openM - 30 and oMin < openM
    boxH := na(boxH) ? high : math.max(boxH, high)
    boxL := na(boxL) ? low : math.min(boxL, low)
    boxN += tfMin
if inSess and oMin == openM and boxN >= 20
    boxDays += 1

// ---- the first signal candle that CLOSES outside the box decides the day; the order fills at the next candle's open
bool isSig = inSess and cMin > openM and (cMin - openM) % sigMin == 0 and cMin < endM - 5
if isSig and not done and boxN >= 20
    int side = close > boxH ? 1 : close < boxL ? -1 : 0
    if side != 0
        done := true
        outDays += 1
        if (not useAg or agDir == side) and strategy.position_size == 0
            if side == 1
                strategy.entry("Long", strategy.long, qty = orderQty(), comment = "Close above box")
                strategy.exit("Long out", "Long", stop = boxL, limit = close + tgtR * (close - boxL), comment_loss = "Stop", comment_profit = "Target")
            else
                strategy.entry("Short", strategy.short, qty = orderQty(), comment = "Close below box")
                strategy.exit("Short out", "Short", stop = boxH, limit = close - tgtR * (boxH - close), comment_loss = "Stop", comment_profit = "Target")

// ---- once filled: the target is re-set from the real fill price (the stop stays at the other side of the box)
if strategy.position_size > 0 and inSess
    float f = strategy.opentrades.entry_price(strategy.opentrades - 1)
    strategy.exit("Long out", "Long", stop = boxL, limit = f + tgtR * (f - boxL), comment_loss = "Stop", comment_profit = "Target")
if strategy.position_size < 0 and inSess
    float f = strategy.opentrades.entry_price(strategy.opentrades - 1)
    strategy.exit("Short out", "Short", stop = boxH, limit = f - tgtR * (boxH - f), comment_loss = "Stop", comment_profit = "Target")
''' + FLAT + msg([
        ("not okTf", "NO TRADES: use a 1-minute or 5-minute chart."),
        ("boxDays == 0", "NO TRADES: no candles in the 30 minutes before the open.\\nThis rule needs them: use a futures chart (MNQ1!), or turn on\\nextended hours for shares and ETFs. ASX has none."),
        ("outDays == 0", "NO TRADES YET: no candle closed outside the box\\nin the loaded history. Load more candles."),
        ("", "NO TRADES YET: every break in the loaded candles was\\nblocked by the filter. Load more candles.")]) + '''
plot(inSess and boxN >= 20 ? boxH : na, "Box high", color = color.new(color.green, 0), style = plot.style_linebr)
plot(inSess and boxN >= 20 ? boxL : na, "Box low", color = color.new(color.red, 0), style = plot.style_linebr)
bgcolor(okTf and oMin >= openM - 30 and oMin < openM ? color.new(color.blue, 90) : na, title = "Box window")
'''
    return s


def i17(title, short, head):
    return head + strat(title, short) + '''
preset   = input.string("Lab pick: no average, 5-minute candle, target 10R", "Version", options = ["Lab pick: no average, 5-minute candle, target 10R", "As sent: with the 200-day average", "Custom"])
custSma  = input.bool(false, "Custom: use the 200-day average filter")
custBar  = input.int(5, "Custom: first candle (minutes)", options = [5, 15])
custR    = input.float(10.0, "Custom: target (x the stop distance, 0 = none)", minval = 0, step = 1)
useAg    = input.bool(true, "Trade only if the last 5 minutes before the open went the same way")
smaLen   = input.int(200, "Average length (days)", minval = 2)
histIn   = input.string("Auto", "History symbol for the 200-day average", group = "History", tooltip = "Auto = CME_MINI:MNQ1! on NNQ charts, CME_MINI:MES1! on NES charts, otherwise this chart. Or type a symbol, e.g. CME_MINI:NQ1!. Only the daily average is read from it.")
bool useSma = preset == "Custom" ? custSma : str.startswith(preset, "As sent")
int sigMin  = preset == "Custom" ? custBar : 5
float tgtR  = preset == "Custom" ? custR : 10.0
''' + INPUT_MKT + INPUT_AGREE + '''
// ---- yesterday's finished daily close against its 200-day average ([1] with lookahead_on = completed days only)
string histTk = histIn != "Auto" and str.length(histIn) > 0 ? histIn : syminfo.root == "NNQ" ? "CME_MINI:MNQ1!" : syminfo.root == "NES" ? "CME_MINI:MES1!" : syminfo.tickerid
[dClose, dSma] = request.security(histTk, "D", [close[1], ta.sma(close, smaLen)[1]], lookahead = barmerge.lookahead_on)
int trend = na(dClose) or na(dSma) ? 0 : dClose > dSma ? 1 : dClose < dSma ? -1 : 0

// ---- the first candle after the open (09:30-09:35, or 15 minutes)
var float fbO = na
var float fbH = na
var float fbL = na
var float stopLvl = na
var int agDays = 0
if newDay
    fbO := na
    fbH := na
    fbL := na
if inSess and oMin == openM
    fbO := open
    fbH := high
    fbL := low
    agDays += agN >= 3 ? 1 : 0
else if inSess and oMin < openM + sigMin and not na(fbO)
    fbH := math.max(fbH, high)
    fbL := math.min(fbL, low)

if inSess and cMin == openM + sigMin and not na(fbO) and strategy.position_size == 0
    int side = close > fbO ? 1 : close < fbO ? -1 : 0
    if side != 0 and (not useAg or agDir == side) and (not useSma or trend == side)
        if side == 1
            stopLvl := fbL - syminfo.mintick
            strategy.entry("Long", strategy.long, qty = orderQty(), comment = "First candle up")
            strategy.exit("Long out", "Long", stop = stopLvl, limit = tgtR > 0 ? close + tgtR * (close - stopLvl) : na, comment_loss = "Stop", comment_profit = "Target")
        else
            stopLvl := fbH + syminfo.mintick
            strategy.entry("Short", strategy.short, qty = orderQty(), comment = "First candle down")
            strategy.exit("Short out", "Short", stop = stopLvl, limit = tgtR > 0 ? close - tgtR * (stopLvl - close) : na, comment_loss = "Stop", comment_profit = "Target")

// ---- once filled: the target is re-set from the real fill price
if strategy.position_size > 0 and inSess
    float f = strategy.opentrades.entry_price(strategy.opentrades - 1)
    strategy.exit("Long out", "Long", stop = stopLvl, limit = tgtR > 0 ? f + tgtR * (f - stopLvl) : na, comment_loss = "Stop", comment_profit = "Target")
if strategy.position_size < 0 and inSess
    float f = strategy.opentrades.entry_price(strategy.opentrades - 1)
    strategy.exit("Short out", "Short", stop = stopLvl, limit = tgtR > 0 ? f - tgtR * (stopLvl - f) : na, comment_loss = "Stop", comment_profit = "Target")
''' + FLAT + msg([
        ("not okTf", "NO TRADES: use a 1-minute or 5-minute chart."),
        ("useAg and agDays == 0", "NO TRADES: no candles in the 5 minutes before the open.\\nThis rule needs them: use a futures chart (MNQ1!), or turn on\\nextended hours for shares and ETFs. ASX has none."),
        ("useSma and trend == 0", "NO TRADES: the 200-day average needs 200 daily candles\\non this symbol. Try CME_MINI:NQ1! in History symbol."),
        ("", "NO TRADES YET: no day in the loaded candles passed\\nthe filters. Load more candles.")]) + '''
plot(strategy.position_size != 0 ? stopLvl : na, "Stop", color = color.new(color.red, 0), style = plot.style_linebr)
bgcolor(inSess and oMin < openM + sigMin ? color.new(color.blue, 90) : na, title = "First candle")
'''


def i01(title, short, head):
    return head + strat(title, short) + '''
preset   = input.string("Lab pick: 60-minute range, stop 1.5 x width", "Version", options = ["Lab pick: 60-minute range, stop 1.5 x width", "As sent: 30-minute range, stop 1 x width", "Custom"])
custRng  = input.int(30, "Custom: opening range (minutes)", options = [15, 30, 60])
custStop = input.float(1.0, "Custom: stop (x the range width)", minval = 0.1, step = 0.25)
dayIn    = input.string("Friday", "Trade on", options = ["Friday", "Monday", "Tuesday", "Wednesday", "Thursday", "Every day"], tooltip = "Friday is the rule. The other days are there so you can compare.")
int rngMin   = preset == "Custom" ? custRng : str.startswith(preset, "As sent") ? 30 : 60
float stopX  = preset == "Custom" ? custStop : str.startswith(preset, "As sent") ? 1.0 : 1.5
''' + INPUT_MKT + '''
int wd = dayofweek(time, TZ)
bool dayOk = dayIn == "Every day" or (dayIn == "Friday" and wd == dayofweek.friday) or (dayIn == "Monday" and wd == dayofweek.monday) or (dayIn == "Tuesday" and wd == dayofweek.tuesday) or (dayIn == "Wednesday" and wd == dayofweek.wednesday) or (dayIn == "Thursday" and wd == dayofweek.thursday)

// ---- the opening range
var float rH = na
var float rL = na
var int rngDays = 0
if inSess and oMin == openM
    rH := high
    rL := low
else if inSess and oMin < openM + rngMin and not na(rH)
    rH := math.max(rH, high)
    rL := math.min(rL, low)
if not inSess
    rH := na
    rL := na

// ---- at the end of the range: a buy stop 1 tick above and a sell stop 1 tick below; the first fill cancels the other
if inSess and dayOk and cMin == openM + rngMin and not na(rH) and rH > rL and strategy.position_size == 0
    rngDays += 1
    float lossTicks = math.max(1, math.round(stopX * (rH - rL) / syminfo.mintick))
    strategy.entry("Long", strategy.long, qty = orderQty(), stop = rH + syminfo.mintick, oca_name = "ORB", oca_type = strategy.oca.cancel, comment = "Break up")
    strategy.entry("Short", strategy.short, qty = orderQty(), stop = rL - syminfo.mintick, oca_name = "ORB", oca_type = strategy.oca.cancel, comment = "Break down")
    strategy.exit("Long out", "Long", loss = lossTicks, comment_loss = "Stop")
    strategy.exit("Short out", "Short", loss = lossTicks, comment_loss = "Stop")

// ---- unfilled orders end 60 minutes before the close (15:00 New York), on a half day 5 minutes before it
int ordEnd = math.min(closeM - 60, endM - 5)
if cMin >= ordEnd or not inSess
    strategy.cancel("Long")
    strategy.cancel("Short")
''' + FLAT + msg([
        ("not okTf", "NO TRADES: use a 1-minute or 5-minute chart."),
        ("rngDays == 0", "NO TRADES YET: no finished opening range on the chosen\\nweekday in the loaded candles. Load more candles."),
        ("", "NO TRADES YET: no break of the range in the loaded\\ncandles. Load more candles.")]) + '''
plot(inSess and oMin >= openM + rngMin and dayOk ? rH : na, "Range high", color = color.new(color.green, 0), style = plot.style_linebr)
plot(inSess and oMin >= openM + rngMin and dayOk ? rL : na, "Range low", color = color.new(color.red, 0), style = plot.style_linebr)
bgcolor(inSess and dayOk and oMin < openM + rngMin ? color.new(color.blue, 90) : na, title = "Opening range")
'''


# ------------------------------------------------------------------ headers from the reports
NAMES = {"I16": "Pre-open box breakout", "M01": "Pre-open box breakout + 09:25 filter",
         "I17": "Opening candle + 09:25 filter", "I01": "Friday opening-range breakout"}
SHORT = {"I16": "Pre-open box", "M01": "Pre-open box + 9:25", "I17": "Open candle + 9:25", "I01": "Friday ORB"}
RULE_TXT = {
    "I16": """// RULES: box = high and low of 09:00-09:30 New York. The first {bar}-minute candle after 09:30 that CLOSES outside the box
//   decides the day: buy (above) or sell short (below) at the next candle's open. Stop = the other side of the box.
//   Target = {tgt} x (fill to stop). Otherwise out at 16:00. One trade a day, no new trade in the last 5 minutes.
// CHART: MNQ1! (or NQ1!, NNQ1!), 5-minute or 1-minute candles. EXTENDED HOURS NEEDED: the box is made before 09:30. Futures
//   charts have those candles; for QQQ, SPY and shares turn on Settings > Symbol > Session > Extended.""",
    "I17": """// RULES: look at the 09:25-09:30 candle and the first {bar}-minute candle from 09:30 New York. If both went the same way, trade
//   that way at the next candle's open (09:35). Stop = 1 tick beyond the first candle. Target = {tgt} x (fill to stop).
//   Otherwise out at 16:00. One trade a day. "As sent" also wants yesterday's close on the same side of its 200-day average.
// CHART: MNQ1! (or NQ1!, NNQ1!), 5-minute or 1-minute candles. EXTENDED HOURS NEEDED: 09:25-09:30 comes before the open.
//   Futures charts have it; for QQQ, SPY and shares turn on Settings > Symbol > Session > Extended.""",
    "I01": """// RULES: Fridays only. Range = high and low of the first {bar} minutes from 09:30 New York. Then a buy stop 1 tick above and
//   a sell stop 1 tick below; the first one filled cancels the other; orders end at 15:00. Stop = {tgt} x the range width from
//   the fill. No target: out at 16:00. One trade a day.
// CHART: MNQ1! (or NQ1!, NNQ1!, QQQ), 5-minute or 1-minute candles. Regular hours are enough. A regular-hours chart also
//   reaches further back (78 five-minute candles a day: about 64 / 128 / 256 days for 5,000 / 10,000 / 20,000 candles)."""}
RULE_TXT["M01"] = RULE_TXT["I16"].replace("// CHART:", """//   FILTER: only if the 09:25-09:30 candle went the same way as the break. If the first break disagrees, no trade that day.
// CHART:""")
SYD = {"I16": "Two thirds of the trades start at 09:35.", "M01": "Over 90% of the trades start by 10:00 New York.",
       "I17": "The order comes 5 minutes after the open.", "I01": "Orders are placed after the range (30 or 60 minutes after the open)."}
FACT = {}


def money(x):
    return ("-" if x < 0 else "") + f"${abs(x):,.0f}"


def header(rule, rep):
    a, b = rep["as_sent_report"]["strict"], rep["pick_report"]["strict"]
    A, B, D = a["periods"], b["periods"], b["dollars"]
    L = rep["luck"]["pick"]["strict"]; LA = rep["luck"]["as_sent"]["strict"]
    v = rep["_ix"]["pick"]
    if rule in ("I16", "M01"):
        bar, tgt = [5, 15][v[0]], [2, 3, 5][v[1]]
    elif rule == "I17":
        bar, tgt = [5, 15][v[1]], [5, 10, 0][v[2]]
    else:
        bar, tgt = [15, 30, 60][v[0]], [0.5, 1.0, 1.5][v[1]]
    losing = [y for y, x in D["per_year"].items() if x < 0]
    h = f"""// LAB STATUS: {rep['label']}.
// UNTESTED in TradingView - PA Lab intraday rule {rule} "{NAMES[rule]}", 2026-12-28. Paper trade / 1 contract only.
// CLEAN TEST: this rule came from a research run that chose it on May 2019 - Dec 2025. The years it never saw (Dec 2012 - Apr
//   2019), AS SENT ({rep['as_sent']}): Sharpe {A['U']['sharpe']}, {money(A['U']['usd_year'])} a year on 1 MNQ, ${A['U']['usd_trade']} a trade. On the
//   years it was chosen on: Sharpe {A['seen']['sharpe']}, {money(A['seen']['usd_year'])} a year.
{FACT[rule]}
// Lab pick (chosen on 2013-Sep 2021 only): {rep['pick']}. Real MNQ costs ($0.62 a side + 1 tick a side): Sharpe Dec 2012-Sep
//   2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025 = {B['p1']['sharpe']} / {B['p2']['sharpe']} / {B['p3']['sharpe']}; the unseen 2013-Apr 2019 {B['U']['sharpe']}. About {money(B['all']['usd_year'])}
//   a year and ${D['avg_usd_per_trade']} a trade on 1 MNQ, {B['all']['trades_year']:.0f} trades a year, {D['win_rate'] * 100:.0f}% winners, held {b['hold']['median_minutes']:.0f} minutes (median). Worst drop
//   {money(D['worst_drop'])}, worst month {money(D['worst_month'])}, {D['longest_losing_streak']} losses in a row at most. Losing years: {', '.join(losing)}.
//   Shuffled-market luck test (1,000 draws), as sent / pick: alone p {LA['shuffle_single']:.3f} / {L['shuffle_single']:.3f}, over all 82 lab versions p {LA['shuffle_familywise_all_82']:.3f} / {L['shuffle_familywise_all_82']:.3f}.
// DATA: Dukascopy Nasdaq-100 minutes, Dec 2012 - 31 Dec 2025. 2026 was never used: it is your fresh test. MNQ only.
"""
    h += RULE_TXT[rule].format(bar=bar, tgt=f"{tgt:g}") + "\n"
    hist = "the 200-day average then comes from MNQ1! / MES1! (History symbol)." if rule == "I17" else "no long history is needed."
    return h + HDR_COMMON.format(syd=SYD[rule], dd=money(D["worst_drop"]), hist=hist, nano=f"{b['costs']['usd_year']['nano']:.0f}",
                                 pre=PRE if rule != "I01" else "")


def main(facts, titles):
    FACT.update(facts)
    for r in ("I16", "M01", "I17", "I01"):
        rep = json.load(open(OUT / r / "report.json"))
        h = header(r, rep)
        s = i16(r, titles[r], SHORT[r], h) if r in ("I16", "M01") else i17(titles[r], SHORT[r], h) if r == "I17" else i01(titles[r], SHORT[r], h)
        (OUT / r / "candidate.pine").write_text(s)
        print(r, len(titles[r]), titles[r], len(s.splitlines()), "lines")


if __name__ == "__main__":
    main(*json.load(open(Path(__file__).with_name("i11a_texts.json")))[:2])
