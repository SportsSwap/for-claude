"""Writes candidate.pine for M03, M02 and M06 from shared blocks + each rule's header text (header numbers are typed
in mom4e_pine_text.py after the results exist)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if "--overwrite-reviewed-scripts" not in sys.argv:
    raise SystemExit("M02, M03 and M06 candidate.pine were hand-fixed after this generator ran (PINE_REVIEW.md); "
                     "re-running would undo the fixes. Pass --overwrite-reviewed-scripts only if you mean that.")
from mom4e_pine_text import HEAD, TITLE, SHORT, LABEL  # noqa: E402

OUT = Path(__file__).resolve().parents[3] / "results" / "research_bots" / "momentum4"

STRAT = '''//@version=6
strategy("{title}",
     shorttitle = "{short}", overlay = false, initial_capital = 10000, margin_long = 0, margin_short = 0,
     max_bars_back = 1500, commission_type = strategy.commission.percent, commission_value = 0.003, slippage = 1,
     process_orders_on_close = false, calc_on_every_tick = false, pyramiding = 0)

'''

COMMON_IN = '''longOnly  = input.string("{dirdef}", "Direction", options = ["Long only", "Long and short"], tooltip = "{dirtip}") == "Long only"
targetVol = input.float(20.0, "Target yearly volatility %", minval = 1.0, step = 1.0, tooltip = "Lab: 20.") / 100
expCap    = input.float(2.0, "Biggest exposure (cap)", minval = 0.1, step = 0.5, tooltip = "Lab: 2 (so 0, 1 or 2 contracts).")

// ---- History symbol: MNQ starts in May 2019 and NNQ in Aug 2026, so the rule's numbers come from NQ1! / ES1! by default
histIn = input.string("Auto", "History symbol (source of the rule's numbers)", group = "History",
     tooltip = "Auto = CME_MINI:NQ1! on MNQ / NNQ charts and CME_MINI:ES1! on MES / NES charts (same index points, much longer history), otherwise this chart itself. Or type a symbol. Same timeframe, completed bars; orders and fills stay on this chart.")
string histTk = histIn != "Auto" and str.length(histIn) > 0 ? histIn : syminfo.root == "MNQ" or syminfo.root == "NNQ" ? "CME_MINI:NQ1!" : syminfo.root == "MES" or syminfo.root == "NES" ? "CME_MINI:ES1!" : syminfo.tickerid

// ---- bars per day: 1 on daily; on intraday futures 23 hours / bar size rounded up (4h = 6, as the lab)
bpdIn = input.float(0.0, "Bars per day (0 = Auto)", minval = 0.0, group = "History",
     tooltip = "Only used by the volatility estimate. Auto: daily = 1; 4h futures = 6 (lab); stocks use a 6.5-hour day; weekly = 0.2.")
float dayMin = syminfo.type == "futures" ? 1380.0 : syminfo.type == "crypto" or syminfo.type == "forex" or syminfo.type == "cfd" ? 1440.0 : 390.0
float tfMin  = timeframe.in_seconds() / 60.0
float bpd = bpdIn > 0 ? bpdIn : timeframe.isintraday ? math.max(1.0, math.ceil(dayMin / tfMin)) : timeframe.isweekly ? 0.2 : timeframe.ismonthly ? 1.0 / 21 : 1.0 / timeframe.multiplier
float bpy = 252.0 * bpd

sizeMode = input.string("Auto", "Position size", options = ["Auto", "Contracts = round(exposure x base)", "Exposure x equity"], group = "Position size",
     tooltip = "Auto = round(exposure) contracts on futures (0, 1 or 2 with base 1); exposure x equity on stocks, ETFs, indices and coins.")
baseQty  = input.float(1.0, "Base contracts (futures)", minval = 0.1, step = 1.0, group = "Position size", tooltip = "Lab main: 1 (0-2 contracts). 5 = finer sizing, 0-10 contracts (lab report-only).")
equityPct = input.float(100.0, "% of equity for exposure 1.0 (stocks)", minval = 0.1, group = "Position size")
expStep  = input.float(0.2, "Stocks: re-size only when exposure moves to a new step of", minval = 0.01, step = 0.05, group = "Position size",
     tooltip = "Exposure is rounded to this step and shares change only when the step changes (0.2 = the lab's report-only 5-contract sizing).")
bool useContracts = sizeMode == "Auto" ? syminfo.type == "futures" : sizeMode == "Contracts = round(exposure x base)"

// ---- keep x between lo and hi; na stays na
clampX(float x, float lo, float hi) =>
    na(x) ? na : math.max(lo, math.min(hi, x))

// ---- volatility floor: never below the 5% quantile of its own last 2 years (needs half a year of values), as the lab.
//      A first-in-first-out list plus a sorted copy; the quantile is linearly interpolated like the lab's.
int floorLen = math.max(2, math.floor(2 * bpy))
int floorMin = math.max(1, math.floor(bpy / 2))
lowerBound(array<float> a, float x) =>
    int lo = 0
    int hi = array.size(a)
    while lo < hi
        int mid = math.floor((lo + hi) / 2)
        if array.get(a, mid) < x
            lo := mid + 1
        else
            hi := mid
    lo

volFloor(float v) =>
    var array<float> fifo = array.new<float>()
    var array<float> srt  = array.new<float>()
    float res = v
    if not na(v)
        array.push(fifo, v)
        array.insert(srt, lowerBound(srt, v), v)
        if array.size(fifo) > floorLen
            float old = array.shift(fifo)
            array.remove(srt, lowerBound(srt, old))
        int k = array.size(srt)
        if k >= floorMin
            float pos = 0.05 * (k - 1)
            int lo = math.floor(pos)
            float a = array.get(srt, lo)
            float b = array.get(srt, math.min(lo + 1, k - 1))
            res := math.max(v, a + (pos - lo) * (b - a))
    res

'''

EWVOL = '''// ---- volatility: exponentially weighted stdev of one-bar returns (span 35 days), bias-corrected exactly like the lab's
//      pandas ewm(span, adjust = False).std(), x sqrt(bars per year), then the floor above
int volSpan = math.max(2, math.round(35 * bpd))
ewVol() =>
    var float m = na
    var float cov = 0.0
    var float sw2 = 1.0
    var int k = 0
    float r = close / close[1] - 1
    float a = 2.0 / (volSpan + 1.0)
    if not na(r)
        k += 1
        if k == 1
            m := r
        else
            float om = m
            m := (1 - a) * om + a * r
            cov := (1 - a) * (cov + math.pow(om - m, 2)) + a * math.pow(r - m, 2)
            sw2 := sw2 * math.pow(1 - a, 2) + a * a
    float raw = k >= volSpan and sw2 < 1 ? math.sqrt(cov / (1 - sw2) * bpy) : na
    volFloor(raw)

// ---- scale to an average absolute forecast of 10 (mean of |raw| over ALL bars so far), clipped at +-20.
//      fallback > 0: that fixed multiplier until 252 values exist (the thread's 0.82); fallback 0: na until 20 values
scaleFc(float raw, float fallback) =>
    var float s = 0.0
    var int k = 0
    if not na(raw)
        s += math.abs(raw)
        k += 1
    float mult = fallback > 0 and k < 252 ? fallback : k >= 20 and s > 0 ? 10.0 / (s / k) : na
    clampX(raw * mult, -20.0, 20.0)

'''

ORDERS = '''
// ---- all numbers from completed bars only (no look-ahead)
[expo, sig, volNow] = request.security(histTk, timeframe.period, calcRule(), lookahead = barmerge.lookahead_off)
float e = na(expo) ? 0.0 : longOnly ? math.max(expo, 0.0) : expo

// ---- decide at this bar's close, fill at the next bar's open; trade only when the rounded size changes
float tgt = strategy.position_size
float stepNow = math.sign(e) * math.floor(math.abs(e) / expStep + 0.5) * expStep
var float stepHeld = 0.0
if useContracts
    tgt := math.sign(e) * math.floor(math.abs(e) * baseQty + 0.5)
else if math.abs(stepNow - stepHeld) > expStep / 2
    float raw = strategy.equity * equityPct / 100 * math.abs(stepNow) / (close * syminfo.pointvalue)
    tgt := math.sign(stepNow) * (syminfo.type == "crypto" ? math.floor(raw * 1e6) / 1e6 : math.floor(raw))
    stepHeld := stepNow
float diff = tgt - strategy.position_size
if diff > 0
    strategy.order("Buy", strategy.long, qty = diff, comment = tgt == 0 ? "Cover" : "Buy to " + str.tostring(tgt))
if diff < 0
    strategy.order("Sell", strategy.short, qty = -diff, comment = tgt == 0 ? "Sell to flat" : "Sell to " + str.tostring(tgt))

plot(e, "Exposure (after direction)", color = color.new(color.blue, 0), linewidth = 2)
plot(sig, "%SIG%", color = color.new(color.orange, 40), display = %DISP%)
plot(volNow * 100, "Yearly volatility %", color = color.new(color.gray, 50), display = display.data_window)
plot(useContracts ? tgt : stepNow, "Size wanted from the next open", color = color.new(color.green, 0), style = plot.style_stepline)
hline(0, "Zero", color = color.new(color.gray, 50))
'''

M03 = '''// ---- Newey-West t-stat of the slope of ln(close) on time over the last n bars. Bartlett weights 1 - l / (L + 1),
//      L = floor(4 (n / 100)^(2/9)); same formula as the lab's numpy version (tested to 1e-6)
nwT(int n) =>
    var array<float> y = array.new<float>()
    array.push(y, math.log(close))
    if array.size(y) > n
        array.shift(y)
    float t = na
    if array.size(y) == n
        int L = math.floor(4 * math.pow(n / 100.0, 2.0 / 9.0))
        float w1 = 1 <= L ? 1 - 1.0 / (L + 1) : 0.0
        float w2 = 2 <= L ? 1 - 2.0 / (L + 1) : 0.0
        float w3 = 3 <= L ? 1 - 3.0 / (L + 1) : 0.0
        float w4 = 4 <= L ? 1 - 4.0 / (L + 1) : 0.0
        float w5 = 5 <= L ? 1 - 5.0 / (L + 1) : 0.0
        float w6 = 6 <= L ? 1 - 6.0 / (L + 1) : 0.0
        float w7 = 7 <= L ? 1 - 7.0 / (L + 1) : 0.0
        float w8 = 8 <= L ? 1 - 8.0 / (L + 1) : 0.0
        float xb = (n - 1) / 2.0
        float nf = n
        float sxx = nf * (nf * nf - 1) / 12
        float m = array.avg(y)
        float b = 0.0
        for j = 0 to n - 1
            b += (j - xb) * array.get(y, j)
        b := b / sxx
        float z1 = 0.0
        float z2 = 0.0
        float z3 = 0.0
        float z4 = 0.0
        float z5 = 0.0
        float z6 = 0.0
        float z7 = 0.0
        float z8 = 0.0
        float S = 0.0
        for j = 0 to n - 1
            float d = j - xb
            float x = d * (array.get(y, j) - m - b * d)
            S += x * (x + 2 * (w1 * z1 + w2 * z2 + w3 * z3 + w4 * z4 + w5 * z5 + w6 * z6 + w7 * z7 + w8 * z8))
            z8 := z7
            z7 := z6
            z6 := z5
            z5 := z4
            z4 := z3
            z3 := z2
            z2 := z1
            z1 := x
        t := S > 0 ? b * sxx / math.sqrt(S) : na
    t

// ---- Yang-Zhang volatility over 63 days (sample variances), x sqrt(bars per year), then the floor
int yzLen = math.max(3, math.round(63 * bpd))
yzVol() =>
    float on = math.log(open / close[1])
    float oc = math.log(close / open)
    float rs = math.log(high / open) * math.log(high / close) + math.log(low / open) * math.log(low / close)
    float k  = 0.34 / (1.34 + (yzLen + 1.0) / (yzLen - 1.0))
    float v  = ta.variance(on, yzLen, false) + k * ta.variance(oc, yzLen, false) + (1 - k) * ta.sma(rs, yzLen)
    volFloor(na(v) ? na : math.sqrt(math.max(v, 0.0) * bpy))

int n1 = math.floor(126 * scaleIn + 0.5)
int n2 = math.floor(252 * scaleIn + 0.5)
calcRule() =>
    float t1 = nwT(n1)
    float t2 = nwT(n2)
    float v = yzVol()
    float s1 = t1 > tThr ? 1.0 : t1 < -tThr ? -1.0 : 0.0
    float s2 = t2 > tThr ? 1.0 : t2 < -tThr ? -1.0 : 0.0
    float w = na(t1) or na(t2) ? na : 0.5 * (s1 + s2)
    [clampX(w * targetVol / v, -expCap, expCap), w, v]
'''

M02 = '''// ---- one breakout forecast: where the close sits in its n-bar close channel (-20 .. +20), smoothed, scaled
chan(int n, bool use) =>
    var int k = 0
    var float sm = na
    k += 1
    float hi = ta.highest(close, n)
    float lo = ta.lowest(close, n)
    float raw = k >= n and hi > lo ? 40.0 * (close - (hi + lo) / 2) / (hi - lo) : na
    float a = 2.0 / (math.max(math.floor(n / 4), 1) + 1.0)
    if not na(raw)
        sm := na(sm) ? raw : sm + a * (raw - sm)
    float f = scaleFc(sm, 0.82)
    use ? f : na

int L20  = math.floor(20 * scaleIn + 0.5)
int L40  = math.floor(40 * scaleIn + 0.5)
int L80  = math.floor(80 * scaleIn + 0.5)
int L160 = math.floor(160 * scaleIn + 0.5)
int L320 = math.floor(320 * scaleIn + 0.5)
bool useFast = not str.startswith(setIn, "Slow")          // 20 and 40
bool useSlow = not str.startswith(setIn, "Fast")          // 160 and 320 (80 is in every set)
calcRule() =>
    float f1 = chan(L20, useFast)
    float f2 = chan(L40, useFast)
    float f3 = chan(L80, true)
    float f4 = chan(L160, useSlow)
    float f5 = chan(L320, useSlow)
    float v = ewVol()
    // average of the forecasts that exist so far (as the lab), x 1.19, clipped at +-20
    float cnt = (na(f1) ? 0 : 1) + (na(f2) ? 0 : 1) + (na(f3) ? 0 : 1) + (na(f4) ? 0 : 1) + (na(f5) ? 0 : 1)
    float fc = cnt == 0 ? na : clampX(1.19 * (nz(f1) + nz(f2) + nz(f3) + nz(f4) + nz(f5)) / cnt, -20.0, 20.0)
    [clampX(fc / 10 * targetVol / v, -expCap, expCap), fc, v]
'''

M06 = '''// ---- one horizon: double-EMA trend strength phi, then the cubic phi - phi^3 / 1.78^2 (0 once |phi| > 1.78)
cubicOne(float x, int T) =>
    var float psi = 0.0
    var float phi = 0.0
    float a  = math.exp(-2.0 / T)
    float Mt = math.sqrt(1 - math.exp(-4.0 / T))
    float Nt = math.pow(1 - math.exp(-4.0 / T), 2) / math.sqrt(1 - math.exp(-8.0 / T))
    psi := a * psi + Mt * x
    phi := a * phi + Nt / Mt * psi
    float p = math.max(-2.5, math.min(2.5, phi))
    math.abs(p) > 1.78 ? 0.0 : p - math.pow(p, 3) / math.pow(1.78, 2)

int T1 = math.floor(16 * scaleIn + 0.5)
int T2 = math.floor(32 * scaleIn + 0.5)
int T3 = math.floor(64 * scaleIn + 0.5)
int T4 = math.floor(128 * scaleIn + 0.5)
int T5 = math.floor(256 * scaleIn + 0.5)
calcRule() =>
    // one-bar log return / its own 252-bar sample stdev (from 60 bars on), clipped at +-6
    var array<float> win = array.new<float>()
    float r = na(close[1]) ? 0.0 : math.log(close / close[1])
    array.push(win, r)
    if array.size(win) > 252
        array.shift(win)
    float sd = array.size(win) >= 60 ? array.stdev(win, false) : na
    float x = na(sd) or sd == 0 ? 0.0 : math.max(-6.0, math.min(6.0, r / sd))
    float c1 = cubicOne(x, T1)
    float c2 = cubicOne(x, T2)
    float c3 = cubicOne(x, T3)
    float c4 = cubicOne(x, T4)
    float c5 = cubicOne(x, T5)
    float raw = na(sd) ? na : (c1 + c2 + c3 + c4 + c5) / 5
    float fc = scaleFc(raw, 0.0)
    float v = ewVol()
    [clampX(fc / 10 * targetVol / v, -expCap, expCap), fc, v]
'''

INPUTS = {
    "M03": '''scaleIn = input.float({scale}, "Lookback scale", options = [0.5, 1.0, 2.0], tooltip = "{scaletip}")
tThr    = input.float(2.0, "t-stat threshold", minval = 0.0, step = 0.5, tooltip = "Lab: 2. 0 = just the direction of the line (lab report-only: worse).")
''',
    "M02": '''setIn   = input.string("{setdef}", "Channel lookbacks", options = ["Slow (80, 160, 320)", "All five (20 to 320), as sent", "Fast (20, 40, 80)"], tooltip = "{settip}")
scaleIn = input.float({scale}, "Lookback scale", options = [0.5, 1.0, 2.0], tooltip = "{scaletip}")
''',
    "M06": '''scaleIn = input.float({scale}, "Lookback scale", options = [0.5, 1.0, 2.0], tooltip = "{scaletip}")
'''}
RULE = {"M03": M03, "M02": M02, "M06": M06}
SIG = {"M03": "Weight (average of the two t-stat signs)", "M02": "Forecast (-20 to 20)", "M06": "Forecast (-20 to 20)"}


def build(rule):
    L = LABEL[rule]
    s = HEAD[rule].strip("\n") + "\n" + STRAT.format(title=TITLE[rule], short=SHORT[rule])
    s += INPUTS[rule].format(**L)
    s += COMMON_IN.replace("{dirdef}", L["dirdef"]).replace("{dirtip}", L["dirtip"])
    if rule != "M03":
        s += EWVOL
    return s + RULE[rule] + ORDERS.replace("%SIG%", SIG[rule]).replace("%DISP%", "display.all" if rule == "M03" else "display.data_window")


if __name__ == "__main__":
    for r in sys.argv[1:] or RULE:
        assert len(TITLE[r]) <= 120 and "UNTESTED - needs to be backtested" in TITLE[r], (r, len(TITLE[r]))
        t = build(r)
        f = OUT / r / "candidate.pine"
        f.write_text(t)
        print(f, len(TITLE[r]), "title chars", t.count("\n"), "lines")
