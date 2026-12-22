# Making every testing-page script run on gold and ASX futures (the user's request, 2026-12-22)

The user wants to TEST every Testing-page script on gold (COMEX:GC1!, COMEX:MGC1!, COMEX:1OZ1!, OANDA:XAUUSD, GLD)
and ASX (ASX24:AP1! SPI 200 futures, ASX24:AM1! mini SPI, ASX:XJO index, ASX shares/ETFs e.g. ASX:STW) charts.
No lab test was run on these markets: every header must say so. Strategy logic stays the same; only market
hours / reference symbols / time-of-day anchors become market-aware. On MNQ/MES/NQ/ES/NNQ/NES/QQQ/SPY/crypto the
behaviour must be EXACTLY as before (Auto picks today's settings there).

## Shared "Market" block (copy this design into every script that uses market hours or US reference symbols)
Inputs (group "Market"):
- "Market hours": Auto | "New York 09:30-16:00" | "COMEX gold 08:20-13:30 New York" |
  "ASX SPI futures 09:50-16:30 Sydney" | "ASX shares 10:00-16:00 Sydney" | "Custom", + "Custom hours" (input.session)
  and "Custom time zone".
- Auto: isAsx = syminfo.prefix == "ASX" or syminfo.prefix == "ASX24" or syminfo.timezone == "Australia/Sydney" ->
  futures ? SPI hours : ASX shares hours; isGold = syminfo.root in GC / MGC / 1OZ, or ticker contains "XAU", or
  ticker == "GLD" -> COMEX gold hours (08:20-13:30 New York, the main pit session; settlement 13:30); else New York
  09:30-16:00 (today's behaviour).
- "Volatility index" (only where a script uses VIX/VXN): Auto = CBOE:GVZ (gold), ASX:XVI (ASX), else today's
  VIX/VXN choice. VIX3M-type second curves: gold/ASX have none -> the script uses its documented fallback or
  switches that check off on those markets, stated in the header.
- Scripts comparing several US indices (e.g. the 3-index vote) or using SPY/IEF/QQQ legs: on gold/ASX keep the
  defaults as inputs and state plainly what they mean there (e.g. "US pension flows; on ASX this is a US signal").
- History symbol: unchanged rule (NNQ/NES map to MNQ/MES); gold and ASX use the chart itself.

## Time-of-day rules
Times tied to the session (opening range, 09:35 entry, first hour, last hour, 16:00 exit, lunch windows): express as
minutes after the session OPEN or before the session CLOSE of the chosen market hours, so on ASX they move to Sydney
time. US event times (FOMC 14:00-14:30, CPI/NFP 08:30, NY night windows): stay in New York time; state in the header
that on ASX these fall outside the ASX day session (the script then simply makes no trades or uses the overnight
session if the chart has it) and that gold trades them normally.

## Sizing and costs
Use syminfo.pointvalue / syminfo.mintick only (GC $100/pt, MGC $10/pt, 1OZ $1/pt, SPI $25/pt, mini SPI $5/pt).
"Auto" = 1 contract on futures. Thresholds in points must be scaled (ATR or % based) - check none assumes Nasdaq points.

## Header line to add (keep titles under 120 characters, do not change titles otherwise)
// Gold and ASX: works on COMEX:GC1!/MGC1!/1OZ1!, XAUUSD, GLD, ASX24:AP1!/AM1!, ASX:XJO and ASX shares (Market hours
//   input, Auto). NOT tested in the lab on gold or ASX - those are your own first tests. Set real costs in Properties.

## Checks
No Pine compiler here: read each changed script back line by line. Pine v6: `x != na` never true; input options must
be constant strings; request.security symbol strings may be series (allowed) but keep them simple.
