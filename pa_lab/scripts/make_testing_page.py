"""Build the 'Testing before PA Lab' page: lab candidate Pine scripts the user can copy and test on TradingView.

Nothing here touches pa_lab/tradingview or the PA Lab scripts page. Run: python3 pa_lab/scripts/make_testing_page.py
"""
import html
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RB = LAB / "results" / "research_bots"
OUT = LAB / "testing_lab" / "testing_page.html"

# status: keep = passed all but the luck test; near = near-miss; fail = failed more than the luck test
SCRIPTS = [  # best to worst results
    dict(id="ibs", name="IBS dip buy (daily)", status="keep", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/d1_dip/ibs/candidate.pine",
         chart="QQQ or NDX daily chart (regular-hours bars, like the lab). Orders at the US close, about 8 am Sydney.",
         result="Nasdaq, real MNQ costs: Sharpe 1.84 / 1.03 / 1.83 (2013-21 / 2021-24 / 2024-26), about $3,300 a year on 1 MNQ, worst drop about $4,000. Profitable unchanged on DAX (barely), Nikkei and Russell. Beat holding Nasdaq.",
         failed="Only the luck tests: shuffle across all 3,820 dip versions (p 0.77) and deflated Sharpe. Its t-test passed.",
         settings="Buy when IBS < 0.20; sell at the first close above the 5-day average or after 15 days; emergency stop 6 x ATR."),
    dict(id="vortex", name="Vortex + MACD (4-hour, crypto)", status="keep", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/crypto4h/candidate.pine",
         chart="4-hour chart of BTCUSDT, ETHUSDT or another major coin. Long only.",
         result="8 Binance coins, test years 2023-2025: Sharpe 1.46 vs 1.08 for holding the coins and 0.92 for MACD 12/144/9. Worst drop 17% vs 54% holding. On MNQ: about $1,250 a year on 1 MNQ but not better than holding.",
         failed="Luck test after allowing for all 12 judged versions (p 0.38). Half its profit came in 2021.",
         settings="Stop 2 x ATR (the video uses 1.5 - change it in the settings), volume filter on, Vortex 14."),
    dict(id="irb", name="Hoffman IRB (30-minute)", status="near", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/s1_pullbacks/hoffman_irb/candidate.pine",
         chart="30-minute MNQ1! or NQ1! chart. Trades New York hours, buys and sells.",
         result="Real MNQ costs: Sharpe 0.90 / 0.72 / 1.42, about $920 a year on 1 MNQ, worst drop about $1,800.",
         failed="Luck test (family-wise p 1.00; re-pick p 0.075) and not confirmed on the S&P 500.",
         settings="Pullback bar with open and close in the bottom 55%, steep 20 EMA, 2-hour trend agrees; stop 2 x ATR, 1R target, EMA trail, out after 10 sessions."),
    dict(id="iwm", name="IWM end of June", status="keep", added="16 Dec 2026", round="Round 4",
         file=RB / "round4/etf/idea5_iwm_june/candidate.pine",
         chart="IWM daily chart.",
         result="Beat buy-and-hold and MACD in 2023-2025; positive in every period; about +1.5% of capital a year (about $69 a year on 1 micro Russell).",
         failed="t-test and deflated Sharpe of the luck tests; only 26 trades ever, 3 in 2023-2025.",
         settings="Buy at the close of the first trading day after 23 June, sell at the close of the first trading day of July."),
    dict(id="pension", name="60/40 month-end rebalancing (MES)", status="fail", added="16 Dec 2026", round="Round 3",
         file=RB / "round3/d2_flows/pension_rebalance/candidate.pine",
         chart="MES1! or ES1! daily chart (uses IEF for bonds).",
         result="MES about $900 a year 2013-21, $1,030 a year 2021-24, $510 a year 2024-26. Buys made the money; sells lost.",
         failed="2024-26 Sharpe 0.31 (needs 0.5), too few trades then (28), and the luck test (p 0.745).",
         settings="5 trading days before month-end: bonds ahead month-to-date -> buy, stocks ahead -> sell; only big months; opposite position on the 1st day of the new month."),
    dict(id="brooks", name="Al Brooks High 2 / Low 2 (2-hour)", status="fail", added="15 Dec 2026", round="Round 3",
         file=RB / "round3/s2_setups/brooks_h2/candidate.pine",
         chart="2-hour MNQ1! or NQ1! chart.",
         result="Real MNQ costs: Sharpe 0.81 / -0.70 / 1.04, about $340 a year on 1 MNQ.",
         failed="Lost money Oct 2021 - Jul 2024, the luck tests, and the S&P 500.",
         settings="Second pullback entry that touched the 20 EMA, strong signal bar, stop past the second leg, 1R target, break-even after 1R."),
]

LABEL = {"keep": "Passed all but the luck test", "near": "Near-miss", "fail": "Failed (for a look only)"}


def build():
    cards = []
    for s in SCRIPTS:
        code = s["file"].read_text()
        cards.append({k: (str(v) if k != "file" else str(s["file"].relative_to(LAB))) for k, v in s.items()} | {"code": code, "label": LABEL[s["status"]]})
    data = json.dumps(cards).replace("</", "<\\/")
    page = TEMPLATE.replace("__DATA__", data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)
    return OUT


TEMPLATE = r"""<title>Testing before PA Lab</title>
<meta name="claude:search" content="A page of TradingView Pine scripts from the trading lab that are waiting to be tested by hand before they go onto the main PA Lab scripts page. Each card shows the lab result, what test it failed, which chart to use, and the code with a copy button. Like a staging shelf or test bench for trading strategies.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#1a0f1f;--panel:#241829;--line:#3a2a40;--ink:#fbf8fc;--mute:#b9aec0;--rose:#ff8fa3;--keep:#4fd18b;--near:#f5b942;--fail:#8a7f90}
*{box-sizing:border-box;min-width:0}
html,body{margin:0;background:var(--bg);color:var(--ink)}
body{font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2{font-family:"Inter Tight",Inter,system-ui,sans-serif;line-height:1.08;margin:0}
h1{font-weight:300;font-size:clamp(32px,5vw,52px)}
h2{font-weight:500;font-size:clamp(20px,2.6vw,26px)}
.band{padding-block:clamp(24px,4vw,52px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
header p{color:var(--mute);max-width:70ch;margin:12px 0 0}
.counts{display:flex;flex-wrap:wrap;gap:10px 32px;margin-top:22px}
.counts b{display:block;font:300 40px/1 "Inter Tight",sans-serif}
.counts span{color:var(--mute);font-size:14px}
.nav{display:flex;gap:8px;overflow-x:auto;margin-top:22px;padding-bottom:4px}
.nav a{flex:none;color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-size:14px;min-height:40px;display:inline-flex;align-items:center;gap:8px}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:clamp(16px,2.4vw,26px);margin-top:18px;scroll-margin-top:16px}
.top{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between}
.badge{display:inline-block;border-radius:6px;padding:3px 10px;font-size:13px;font-weight:600;color:#1a0f1f}
.keep{background:var(--keep)}.near{background:var(--near)}.fail{background:var(--fail)}
.meta{color:var(--mute);font-size:14px;margin-top:4px}
dl{display:grid;grid-template-columns:minmax(0,9em) minmax(0,1fr);gap:6px 16px;margin:16px 0}
dt{color:var(--mute);font-size:14px}dd{margin:0}
@media(max-width:600px){dl{grid-template-columns:minmax(0,1fr)}dt{margin-top:6px}}
.codehead{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:8px}
button{font:inherit;color:#1a0f1f;background:var(--rose);border:0;border-radius:8px;min-height:44px;padding:8px 18px;font-weight:600;cursor:pointer}
button.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);font-weight:500}
:focus-visible{outline:2px solid var(--rose);outline-offset:2px}
pre{overflow-x:auto;background:#130a17;border:1px solid var(--line);border-radius:10px;padding:14px;font:13px/1.5 ui-monospace,Menlo,Consolas,monospace;margin:10px 0 0;max-height:420px}
pre[hidden]{display:none}
.ok{color:var(--keep);font-size:14px}
.warn{border-left:3px solid var(--near);padding:8px 12px;background:#2e2026;border-radius:6px;color:#e6dfe9;font-size:15px}
footer{color:var(--mute);font-size:14px}
</style>
<div class="band"><div class="wrap">
<header>
<h1>Testing before PA Lab</h1>
<p>Ranked best to worst. Scripts from the lab that are waiting for your own TradingView test before anything goes onto the PA Lab page. The lab only used data up to the end of 2025 for new strategies, so testing them on 2026 is a fresh check. None of these is proven: paper trade or use 1 contract.</p>
<div class="counts" id="counts"></div>
<div class="nav" id="nav"></div>
</header>
</div></div>
<div class="band" style="padding-top:0"><div class="wrap" id="cards"></div></div>
<footer class="band"><div class="wrap"><p>Built from the lab's results files by pa_lab/scripts/make_testing_page.py. Tell Claude which ones you want moved onto the PA Lab page after you have tested them.</p></div></footer>
<script>
{
const S = __DATA__;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const col = {keep:'var(--keep)',near:'var(--near)',fail:'var(--fail)'};
const n = k => S.filter(s => s.status === k).length;
document.getElementById('counts').innerHTML = [['keep','passed all but the luck test'],['near','near-misses'],['fail','failed, for a look']].map(([k,t]) => `<div><b style="color:${col[k]}">${n(k)}</b><span>${t}</span></div>`).join('');
document.getElementById('nav').innerHTML = S.map(s => `<a href="#${esc(s.id)}"><span class="dot" style="background:${col[s.status]}"></span>${esc(s.name)}</a>`).join('');
document.getElementById('cards').innerHTML = S.map((s, i) => `
<article class="card" id="${esc(s.id)}">
 <div class="top"><h2>#${i+1} ${esc(s.name)}</h2><span class="badge ${esc(s.status)}">${esc(s.label)}</span></div>
 <div class="meta">${esc(s.round)} · added ${esc(s.added)}</div>
 <dl>
  <dt>Chart</dt><dd>${esc(s.chart)}</dd>
  <dt>Lab result</dt><dd>${esc(s.result)}</dd>
  <dt>Failed</dt><dd>${esc(s.failed)}</dd>
  <dt>Settings</dt><dd>${esc(s.settings)}</dd>
 </dl>
 <div class="codehead"><button type="button" data-copy="${esc(s.id)}" id="copy-${esc(s.id)}">Copy code</button><button type="button" class="ghost" data-show="${esc(s.id)}" id="show-${esc(s.id)}">Show code</button></div>
 <span class="ok" id="ok-${esc(s.id)}" aria-live="polite"></span>
 <pre id="code-${esc(s.id)}" hidden><code>${esc(s.code)}</code></pre>
</article>`).join('');
document.addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  const id = b.dataset.copy || b.dataset.show; const s = S.find(x => x.id === id); if (!s) return;
  const pre = document.getElementById('code-' + id), ok = document.getElementById('ok-' + id);
  if (b.dataset.show) { pre.hidden = !pre.hidden; b.textContent = pre.hidden ? 'Show code' : 'Hide code'; return; }
  try { await navigator.clipboard.writeText(s.code); ok.textContent = ' Copied - paste it into the Pine Editor.'; }
  catch { pre.hidden = false; const r = document.createRange(); r.selectNodeContents(pre); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); ok.textContent = ' Copy did not work here: the code is selected, press Ctrl+C / Cmd+C.'; }
});
}
</script>
"""

if __name__ == "__main__":
    print(build())
