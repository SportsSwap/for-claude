"""Build tradingview/scripts_page.html: every Pine script with a copy button."""
import html
import pathlib

T = pathlib.Path(__file__).resolve().parent.parent / "tradingview"

CARDS = [
    ("breakout", "15-minute level breakout", "15-minute chart · NQ1! or MNQ1!", "Failed on 2013–2021",
     "Trades the first 15-minute close through a level made of three swing points, long or short, between 8am and 4pm New York time. Stop beyond the last swing, target equal to the risk, out after 96 bars.",
     "Lab, Aug 2024 to Nov 2026: NQ 941 trades, Sharpe 0.72 · ES 993 trades, Sharpe 0.59. Older years, 2013 to Sep 2021: NQ 3,383 trades, Sharpe 0.17 · ES 3,290 trades, Sharpe −0.51 (lost money).", "palab_breakout_15m.pine"),
    ("fvg", "Daily fair value gap", "1-hour chart · NQ1! or MNQ1!", "Failed on 2013–2021",
     "After each daily close, a three-day gap gets a limit order at its near edge, with the stop beyond the far edge and a target of three times the risk. The order lives, and any trade closes, after 96 hourly bars. Gaps formed on CPI, jobs-report or Fed days are skipped.",
     "Lab, Aug 2024 to Nov 2026: NQ 50 trades, Sharpe 1.01 · ES 49 trades, Sharpe 0.84. Older years, 2013 to Sep 2021: NQ 175 trades, Sharpe 0.09 · ES 165 trades, Sharpe 0.12 (about break-even; 2020 was the only clearly winning year on NQ).", "palab_daily_fvg_1h.pine"),
    ("noiseband", "Noise band (the post's rules), any symbol", "5-minute chart · any stock, ETF or future", "Tested on QQQ only",
     "Opening range (first 15 minutes), a noise band from the last 20 days' average distance from the open at each minute (x1.25), and a 5-day ATR, all worked out from the session set in the settings (default 9:30-16:00 New York, right for US stocks and ETFs). Buys or shorts when price closes outside the band and the range. Version menu: the post's rules as written, or the best version picked on 2013-2021 (30-minute checks, out when price crosses back through VWAP). Needs 20 days of history: the label on the last bar must read 20/20. On futures (NQ1!, MNQ1!) it trades a fixed number of contracts, set in the settings, and you should set Properties > Commission to about $2 a contract for NQ or $0.50 for MNQ.",
     "Lab, QQQ itself, simple sums after costs: as written 2013-Sep 2021 +7.7% · 2022-Jul 2024 +36.7% · Aug 2024-Nov 2026 +12.6%; best from 2013-2021 +30.4% · +21.0% · +8.7%, worst drop 8.4%. On the S&P 500 (SPY) the same rules were flat or losing (best version -2.9% · +9.9% · -0.2%). Other symbols untested. Options on these signals lost money in the lab's estimate.", "palab_noise_band.pine"),
    ("noisebandtest", "Noise band, any symbol: NEW TEST VERSION", "5-minute chart · any stock, ETF or future", "Not tested yet",
     "Same rules as the card above, with fixes for other symbols: minutes with no trades and half-day sessions no longer block the band, it starts once 14 days are loaded (uses up to 20), checks work on any minute chart up to 30 minutes, and the label on the last bar says 'ready' or what it is waiting for. Shows up in TradingView as 'PA Lab Noise Band TEST', so you can compare it with the version above.",
     "Being tested by you before it replaces the version above. Where the version above trades, this one takes the same trades; the lab tested a 14-day band too (best version +19.6% · +21.3% on the two earlier periods against +30.4% · +21.0% with 20 days).", "palab_noise_band_test.pine"),
    ("firstcandle", "First Candle Rule (from the post's video)", "1-minute chart · stocks or MNQ1!", "Needs more backtesting",
     "NEEDS TO BE BACKTESTED MORE before any real money. The 09:30-09:35 New York candle sets the day's high and low; on 1-minute bars, wait for a fair value gap as price breaks one of them, a retest of the gap and an engulfing candle; enter at its close, stop just beyond the engulfing candle, target 3 x risk. One setup a day, entries until 12:00, out by 15:55. The chart marks every step (gap, retest, entry, stop and target lines) so each trade can be checked.",
     "Lab, one NQ contract after costs: 2013-Sep 2021 -$25,327 · 2022-Jul 2024 +$8,033 · Aug 2024-Nov 2026 -$4,385; win rate 19-26%; on the S&P 500 it lost in all three periods. Looked reasonable in the user's own TradingView test; more testing needed.", "palab_first_candle_rule.pine"),
    ("wickless", "Wickless Candles, 1:1 ratio (from the post's video)", "1-minute to 1-day chart · any symbol", "Needs more backtesting",
     "NEEDS TO BE BACKTESTED MORE before any real money. Bearish trend: a red candle with no top wick (open = high); its open is marked and a sell limit waits there for price to come back and tap it. Bullish trend: a green candle with no bottom wick, buy on the tap. Stop at the recent high/low of the last 10 bars with a little room, target 1 x the risk (1:1). The background and the label on the last bar say BULLISH or BEARISH trend; yellow triangles are setups in the trend, grey ones are ignored. Settings: how the trend is judged (200 EMA by default), what to do when several appear at once, wait for the tap or enter at the candle's close, stop size, target, buys/sells only. Shows up in TradingView as 'PA Lab Wickless Candles 1:1 ratio'.",
     "Lab, Nasdaq-100 and S&P 500, 1h/2h/4h/1D, 9,216 versions: the video's version won about 45-60% of trades (not 88%); no version picked on the early years kept making money afterwards. About 89% of the marked levels do get tapped within 50 bars. Worked well in the user's own TradingView tests on 1-minute, 5-minute and 1-hour charts; more testing needed.", "palab_wickless_1to1.pine"),
    ("wickless3", "Wickless Candles, 3:1 ratio", "1-minute to 1-day chart · any symbol", "Needs more backtesting",
     "NEEDS TO BE BACKTESTED MORE before any real money. The same setups as the 1:1 version (red candle with no top wick in a bearish trend, green candle with no bottom wick in a bullish trend, enter when price comes back and taps its open), but the target is 3 x the risk and the stop is the recent high/low of the last 5 bars (not 10), so each loss is smaller. You win fewer trades: 1 win in 4 breaks even before costs. Same settings and drawing as the 1:1 version. Shows up in TradingView as 'PA Lab Wickless Candles 3:1 ratio'.",
     "Lab, Nasdaq-100 and S&P 500, 1m/5m/15m/1h/4h/1D, profit:loss 1-5:1 and 7 stop sizes (1,176 versions): at 3:1 it won about 25-29% of trades (break-even is 25%). Every 1-minute version and most 5-minute ones lost after costs; 4-hour and 1-day were the least bad. Stops smaller than about 1 x ATR did worse. No version picked on the early years kept making money afterwards.", "palab_wickless_3to1.pine"),
    ("supertrend", "Supertrend Day Trade (Nasdaq)", "5-minute chart · QQQ or MNQ1! on regular hours", "Passed the lab's tests on 15-min · paper trade first",
     "Day trades only, out by 16:00 New York. BUY when Supertrend (ATR 10 x 3) flips up at a bar's close and price is above the 200 EMA; SELL short when it flips down and price is below the 200 EMA. Stop 1 x ATR(14) from the entry; the opposite signal closes the trade and flips you the other way. New trades only on bars starting 09:30-13:45. Use regular-hours bars (QQQ, or MNQ1! with regular trading hours): night bars change the signals. Shows up in TradingView as 'PA Lab Supertrend Day Trade'.",
     "Lab, Nasdaq-100 regular hours, picked on 2013-2021 only out of about 31,000 indicator versions. 15-MINUTE chart (the version that passed): Sharpe 1.12 (2013-21) · 1.49 (2021-24) · 1.24 (2024-26); about 79 trades a year, 36% winners, average win +0.77%, average loss -0.28%, worst drop about 9%, made money in 11 of 14 years; beat randomly reshuffled days even after paying for testing 48 day-trading rules (p = 0.027). 5-MINUTE chart, same rule: much weaker, Sharpe 0.18 · 0.78 · 0.44, about 186 trades a year, about break-even at 4x costs. Not passed on the S&P 500.", "palab_supertrend_day.pine"),
    ("supertrendfilt", "Supertrend Day Trade with filters (needs to be tested)", "15-minute chart · QQQ or MNQ1! on regular hours", "Not tested yet",
     "NEEDS TO BE TESTED. The Supertrend Day Trade above (the rule that passed the lab's tests) plus three filters from published research, each with an on/off switch: 1. busy-day filter, trade only when the 09:30-10:00 range is at least its 20-day average (intraday momentum is strongest on volatile days: Gao, Han, Li & Zhou 2018; Baltussen, Da, Lammers & Martens 2021); 2. direction filter, buy only if 10:00 is above yesterday's 16:00 close and sell only if below (the first half hour predicts the close: Gao et al. 2018); 3. size by risk (off by default), contracts so every stop costs about the same dollars. With filter 1 or 2 on there are no trades before 10:00. Switch filters 1 and 2 off and it trades exactly like the tested version. Shows up in TradingView as 'PA Lab Supertrend Day Trade with filters (needs to be tested)'.",
     "The base rule was tested (13 years, 1,035 trades, Sharpe 1.12 / 1.49 / 1.24 on 15-minute bars). The filters have NOT been tested yet: the lab's minute data has to be downloaded again first; they will be tested in round 8.", "palab_supertrend_day_filtered.pine"),
    ("volmgd", "Volatility-managed QQQ (from an SSRN paper)", "Daily chart · QQQ or SPY", "Beat holding QQQ after publication · not proven",
     "From Moreira & Muir, 'Volatility-Managed Portfolios' (SSRN 2015, Journal of Finance 2017). Once a month, hold QQQ at exposure = (median of all past months' daily-return variance) / (last month's variance), at most 'Most exposure': calm month, hold more; wild month, hold less and keep the rest in cash. Default 1 = never borrow (fits a cash account); 2 = up to 2x with margin, as in the paper. Rebalances at the close of the first trading day of each month (daily chart); needs about a year of history first. Shows up in TradingView as 'PA Lab Volatility-managed QQQ'.",
     "Lab, Yahoo daily prices, only the years AFTER the paper was published (2016 - Dec 2026), 0.05% costs: QQQ +20.4% a year, Sharpe 0.83, worst drop -24% vs holding QQQ +18.2%, Sharpe 0.76, worst drop -35%. With a 1x cap: +15.4% a year, Sharpe 0.86, worst drop -19%. Better than holding on all three, but a bootstrap says it could still be luck (p = 0.31). On SPY it did not beat holding (Sharpe 0.65 vs 0.70). The best of 8 published strategies tested as published; none passed the lab's 'clearly better than holding' bar.", "palab_volmanaged_qqq.pine"),
    ("twobreaks", "2 Breaks 1 Tap (from the post's video) (UNTESTED - needs to be backtested)", "1-minute to 4-hour chart · MNQ, MES, QQQ", "Not tested yet",
     "NEEDS TO BE BACKTESTED. Direction from the 4-hour chart's most recent fair value gap (only buys if it points up, only sells if down; the video's GEX data is left out, TradingView has no GEX history). On the small chart: 1) a close above the last swing high (break of structure); 2) wait for price to dip back into the area that caused the break, the last down candle at the bottom of that move (mitigation, the green box); 3) buy on a close above the high made after the first break. Stop under the area or the dip's low, target R x the risk (default 2). Sells are the mirror image. Optional: only trade 03:00-12:00 New York. Shows up in TradingView as 'PA Lab 2 Breaks 1 Tap (UNTESTED - needs to be backtested)'.",
     "Not tested yet: the lab test (Nasdaq and S&P 500, 2013-2026, every chart from 1 minute to 4 hours, 432 versions each: targets 1R to 4R, a tighter stop, break-even) runs once its minute data has downloaded again. Note the video's '+224R in 5 weeks' counts each trade at the best point price reached, not where you would really have got out, over only 5 weeks.", "palab_two_breaks.pine"),
    ("twobreakslab", "2 Breaks 1 Tap: TESTED (lab's best settings, MES 30-minute)", "30-minute chart · MES1! (S&P 500 micro future)", "Tested · FAILED the luck test (p = 0.68) · do not trade",
     "The 2 Breaks 1 Tap above with the settings that came out best in the lab test: S&P 500 (MES1!) on the 30-minute chart, swing 3 bars, target 2.5 x the risk, direction from the 4-hour close vs its 50 EMA, only trade 03:00-12:00 New York, tight stop under the tap, no break-even (switchable in Settings, plus the stop type). Same rules otherwise: break of structure, wait for the tap into the zone, enter on the second break; out at 16:55 New York. Shows up in TradingView as 'PA Lab 2 Breaks 1 Tap (lab settings: MES 30m, not proven)'.",
     "Lab, 1-minute Nasdaq + S&P 500 data 2013-2026 (first run, ~94% / 80% of days), every chart 1 minute to 4 hours, 432 versions each (targets 1x to 4x, stop types, break-even, direction filters, hours). The video's own settings did not make money with real exits on any chart (Nasdaq 1-minute: +83 x the risk over 7,827 trades, which costs eat; counted the video's way, at the best price each trade reached: +9,187). Best version per chart picked on 2013-2021: 15 of 16 failed on 2021-2026. This one held up: Sharpe 0.24 (2013-21) / 0.68 (2021-24) / 0.70 (2024-26), still positive at 4x costs, but only about 64 trades in 2021-2026. LUCK TEST: failed (randomly reshuffled markets did as well about 2 times in 3 once all 16 picks are counted, p = 0.68; on its own p = 0.21). None of the 16 picks passed. Do not trade it.", "palab_two_breaks_lab.pine"),
    ("twobreaksbetter", "2 Breaks 1 Tap: tested, tried to make better (round 2)", "1-hour chart · MNQ1! (Nasdaq micro future)", "Tried 207,360 versions · none held up · failed luck test · do not trade",
     "Round 2: everything the video does not say exactly is now a setting: the zone (last opposite candle, its body only, or the bottom half of the move), what counts as the tap (touching the zone's edge or reaching its middle), what cancels a setup (a close or any wick beyond the zone), the stop (under the zone or the tap) and its buffer, the target, how long to wait, the direction filter, the hours and break-even. The defaults are the best version found for MNQ on the 1-hour chart: swing 3, bottom half of the move, touch the edge, any wick cancels, stop under the tap + 0.1 ATR, target 2x, 4-hour fair value gap direction, 03:00-12:00 New York, break-even on. Shows up in TradingView as 'PA Lab 2 Breaks 1 Tap: tested, tried to make better (failed luck test)'.",
     "Lab: 207,360 versions (25,920 per chart) on MNQ and MES, 5-minute to 1-hour charts, 2013-2026, real micro-futures costs ($1.24 commission + 1 tick slippage each side), results in dollars for 1 contract; checked first on random prices (no edge came out, as it should). Best version per chart picked on 2013-2021, then checked on 2021-2026: none held up. Closest, this one (MNQ 1-hour): 63 trades in 2021-2026, +$2,634 for 1 MNQ, Sharpe 0.21 (2021-24) / 0.75 (2024-26); after allowing for all the versions tried, the chance it is a real edge is 0.3% (it needs 95%). On MES most versions lost money. Conclusion: 2 Breaks 1 Tap has no edge that holds up on MNQ or MES after real costs; the video's results come from counting each trade at its best price. Do not trade it.", "palab_two_breaks_tried_better.pine"),
    ("ce50tested", "CE50 Opening Range: TESTED (Nasdaq)", "1 or 3-minute chart (works 1 minute to 1 hour) · MNQ1!, NQ1!, QQQ", "Passed at lab costs · about zero 2013-2022 at real MNQ costs · not ready for real money",
     "From the ticker_trading.y video. The video's rules with the video's filter switched OFF by default (the lab found it did not help): mark the 08:30-09:30 New York range and its middle; if the 09:30-09:33 candle closes above the middle BUY, below it SELL; stop one tick beyond the other side of the range, trailed behind each 15-minute swing; out at 16:00. One trade a day. Use it on the Nasdaq (MNQ1!, NQ1!, QQQ), not the S&P 500. Shows up in TradingView as 'PA Lab CE50 Opening Range (TESTED: Nasdaq)'.",
     "Lab, Nasdaq-100 1-minute bars 2013-2026 (first run, about 94% of days downloaded; final numbers to follow). No filter: 3,174 trades, 33% winners (small losses, bigger trend-day wins), average +0.10R a trade, Sharpe 0.52 (2013-21) / 0.55 (2021-24) / 1.42 (2024-26), passed the luck test (p = 0.023 after allowing for 4 versions tested). All 36 versions tried made money in every period. With the video's outside-close filter: 1,329 trades, +0.13R a trade but only Sharpe 0.11 in 2021-24, just missed. Losing years: 2013, 2015, 2020. S&P 500: failed (about break-even before costs). REAL MNQ COSTS (about $1.24 commission + 1 tick slippage each side), checked after: 1 MNQ contract made about +$23,400 over 2013-2026, but about $20,100 of it in 2023-2026; 2013-2022 only about +$2,200 with 5 losing years; worst month -$1,994, worst drop -$5,659, 17 losses in a row at worst. Remove the best 1% of trades and it loses money. Buys are much stronger than sells. The profit comes on wide-range days. Do not judge it on TradingView's ~1 month of 1-minute history (about 20 trades): one big day decides that. Verdict: paper-trade only for now.", "palab_ce50_tested.pine"),
]


# When each script was made (first committed) and added to the PA Lab scripts page, Sydney time (from git).
DATES = {
    "palab_breakout_15m.pine": ("9 Nov 2026", "9 Nov 2026"),
    "palab_daily_fvg_1h.pine": ("9 Nov 2026", "9 Nov 2026"),
    "palab_noise_band.pine": ("22 Nov 2026", "22 Nov 2026"),
    "palab_noise_band_test.pine": ("22 Nov 2026", "23 Nov 2026"),
    "palab_first_candle_rule.pine": ("25 Nov 2026", "25 Nov 2026"),
    "palab_wickless_1to1.pine": ("5 Dec 2026", "5 Dec 2026"),
    "palab_wickless_3to1.pine": ("5 Dec 2026", "5 Dec 2026"),
    "palab_supertrend_day.pine": ("5 Dec 2026", "5 Dec 2026"),
    "palab_supertrend_day_filtered.pine": ("13 Dec 2026", "13 Dec 2026"),
    "palab_volmanaged_qqq.pine": ("13 Dec 2026", "13 Dec 2026"),
    "palab_two_breaks.pine": ("13 Dec 2026", "13 Dec 2026"),
    "palab_two_breaks_lab.pine": ("14 Dec 2026", "14 Dec 2026"),
    "palab_two_breaks_tried_better.pine": ("14 Dec 2026", "14 Dec 2026"),
    "palab_ce50_tested.pine": ("14 Dec 2026", "14 Dec 2026"),
}


def date_line(fname):
    made, added = DATES[fname]
    if made == added:
        return f"Made and added to PA Lab scripts: {made}"
    return f"Made: {made} · Added to PA Lab scripts: {added}"


def card(idn, title, chart, status, desc, stats, fname):
    code = (T / fname).read_text()
    cls = "ok" if status == "Tested" else "warn"
    return f'''
<section class="script" aria-labelledby="{idn}-h">
  <header class="script-head">
    <div class="titles">
      <h2 id="{idn}-h">{title}</h2>
      <p class="dates">{date_line(fname)}</p>
      <p class="setup"><span class="chip">{chart}</span> <span class="badge {cls}">{status}</span></p>
    </div>
    <button class="copy" type="button" id="{idn}-btn" data-target="{idn}-code">Copy code</button>
  </header>
  <p class="desc">{desc}</p>
  <p class="stats">{stats}</p>
  <div class="codewrap"><pre><code id="{idn}-code">{html.escape(code)}</code></pre></div>
</section>'''


STYLE = """<style>
/* layout: one narrow column of script cards, code scrolls inside its own box */
:root {
  --bg: #f4f6f8; --surface: #ffffff; --fg: #17202a; --muted: #5a6776; --line: #d9e0e7;
  --accent: #0f7b6c; --accent-fg: #ffffff; --warn: #9a5b00; --code-bg: #0f1720; --code-fg: #d7e2ec;
  --sans: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #0d1218; --surface: #141b23; --fg: #e3e9ef; --muted: #93a1b0; --line: #243040;
  --accent: #3cc2ad; --accent-fg: #06221d; --warn: #e7a94a; --code-bg: #0a0f14; --code-fg: #d7e2ec; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #0d1218; --surface: #141b23; --fg: #e3e9ef; --muted: #93a1b0; --line: #243040;
  --accent: #3cc2ad; --accent-fg: #06221d; --warn: #e7a94a; --code-bg: #0a0f14; --code-fg: #d7e2ec; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font-family: var(--sans); font-size: 16px; line-height: 1.55;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 32px 48px; }
main { max-width: 860px; margin: 0 auto; display: grid; gap: 28px; }
h1 { font-size: 1.75rem; margin: 0; text-wrap: balance; }
.lede { color: var(--muted); margin: 6px 0 0; max-width: 65ch; }
.howto { margin: 0; padding-left: 1.2em; color: var(--muted); display: grid; gap: 4px; }
.script { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 20px; display: grid; gap: 10px; min-width: 0; }
.script-head { display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-start; justify-content: space-between; }
.titles { min-width: 0; }
h2 { font-size: 1.2rem; margin: 0; }
.dates { margin: 3px 0 0; font-size: 0.85rem; color: var(--muted); }
.setup { margin: 6px 0 0; display: flex; flex-wrap: wrap; gap: 8px; }
.chip, .badge { font-family: var(--mono); font-size: 0.8rem; letter-spacing: 0.02em; border: 1px solid var(--line); border-radius: 999px; padding: 2px 10px; color: var(--muted); }
.badge.ok { color: var(--accent); border-color: var(--accent); }
.badge.warn { color: var(--warn); border-color: var(--warn); }
.desc { margin: 0; max-width: 65ch; }
.stats { margin: 0; color: var(--muted); font-size: 0.9rem; font-variant-numeric: tabular-nums; }
.copy { font: 600 0.95rem var(--sans); background: var(--accent); color: var(--accent-fg); border: 0; border-radius: 8px; padding: 10px 18px; cursor: pointer; min-width: 140px; }
.copy:focus-visible { outline: 3px solid var(--fg); outline-offset: 2px; }
.codewrap { overflow: auto; max-height: 420px; background: var(--code-bg); border-radius: 8px; min-width: 0; }
pre { margin: 0; padding: 14px 16px; }
code { font-family: var(--mono); font-size: 0.8rem; color: var(--code-fg); white-space: pre; }
.note { color: var(--muted); font-size: 0.9rem; margin: 0; max-width: 65ch; }
</style>"""

SCRIPT = """<script>
document.querySelectorAll(".copy").forEach(btn => {
  btn.addEventListener("click", () => {
    const el = document.getElementById(btn.dataset.target);
    const done = () => { btn.textContent = "Copied"; setTimeout(() => (btn.textContent = "Copy code"), 1800); };
    const fallback = () => {
      const r = document.createRange(); r.selectNodeContents(el);
      const s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
      btn.textContent = "Selected: press Ctrl+C";
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(el.textContent).then(done).catch(fallback);
    } else { fallback(); }
  });
});
</script>"""


def main():
    page = ('<title>PA Lab Pine Scripts</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">\n'
            + STYLE + '\n<main>\n  <header>\n    <h1>PA Lab Pine Scripts</h1>\n'
            '    <p class="lede">The strategies from the lab, ready for TradingView. Press Copy, then paste into the Pine Editor and click Add to chart.</p>\n'
            '  </header>\n  <ol class="howto">\n    <li>Open the symbol shown on the card.</li>\n'
            '    <li>Set the chart timeframe shown on the card.</li>\n'
            '    <li>Pine Editor, paste, Add to chart. Results show in the Strategy Tester tab.</li>\n  </ol>\n'
            + "".join(card(*c) for c in CARDS)
            + '\n  <p class="note">Neither futures strategy passed the backward check on 2013 to 2021, years the lab never used: both did well from 2022 on and poorly before 2018. Treat the recent results as unproven.</p>\n  <p class="note">Paper trade before using real money. On MNQ, set commission to about $0.50 per order in the strategy\'s Properties. News dates are built in from January 2013 through December 2027.</p>\n</main>\n'
            + SCRIPT + "\n")
    (T / "scripts_page.html").write_text(page)
    print("wrote", T / "scripts_page.html", len(page))


if __name__ == "__main__":
    main()
