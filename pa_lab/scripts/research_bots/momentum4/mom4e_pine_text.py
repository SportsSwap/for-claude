"""Header text, titles and default labels of the M03 / M02 / M06 candidate.pine. Every lab number is read from the
result files (M03: this tester's report.json / luck.json copied to M03/; M02, M06: the main tester's pick_reports.json
and luck.json), never typed by hand."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[3] / "results" / "research_bots" / "momentum4"
_j = lambda p: json.load(open(p))
MY = _j(OUT / "M03" / "report.json"); MYL = _j(OUT / "M03" / "luck.json")
TH = _j(OUT / "pick_reports.json"); THL = _j(OUT / "luck.json"); BE = MY["bench"]
GS = _j(OUT / "grid_summary.json"); GA = _j(OUT / "gate_1993_2012.json")


def usd(x):
    return ("-" if x < 0 else "") + "$" + format(int(round(abs(x), -1 if abs(x) < 1000 else -2)), ",")


def nums(rule):
    if rule == "M03":
        r = MY["reports"]["M03_pick"]; m = r["main"]; L = MYL["shuffle"]["versions"][r["version"]]
        sh = {k: m[k] for k in ("p1", "p2", "p3", "all")}; c2 = r["costs"]["x2"]["all"]; bf = r["costs"]["bad_fills"]["all"]
        sp, fp, fam = L["single_p"], L["family12_p"], "family-wise p over its 12 versions"
        tb = r["ttest_daily"]["x186"]["p_bonf"]; ds = r["dsr_186"]["dsr"]; nn = r["costs"]["nnq"]["usd_year"]
        rb = float(MY["picks"]["M03"]["robust"]); ga = MY["gate_M03"]["x1"]["positive"]; nd = MYL["shuffle"]["n"]
        hi = [r["costs"]["pct0.02"][p] for p in ("p1", "p2", "p3")]
    else:
        r = TH[rule]["main"]; m = r["dollars"]; s = r["costs"]["real"]["sharpe"]
        sh = {k: s[k] for k in ("p1", "p2", "p3", "all")}
        c2 = r["costs"]["x2"]["sharpe"]["all"]; bf = r["costs"]["bad_fills"]["sharpe"]["all"]
        sp, fp, fam = their_p(rule)
        tb = r["ttest_daily_bonf"]["p_bonf"]; ds = TH[rule]["deflated_sharpe_186"]["dsr"]; nn = r["costs"]["nnq"]["usd_year"]
        rb = GS["picks"][rule]["robust_p1"]; ga = GA[rule]["verdict"] == "alive"; nd = THL["slot_shuffle_1D"]["n_shuffles"]
        hi = [r["costs"]["pct0.02"]["sharpe"][p] for p in ("p1", "p2", "p3")]
    return dict(sh=sh, m=m, c2=c2, bf=bf, sp=sp, fp=fp, fam=fam, tb=tb, ds=ds, nnq=nn, robust=rb, gate=ga, hi=hi, draws=nd)


def their_p(rule):
    d = THL["slot_shuffle_1D"]["versions"][TH[rule]["pick"]]
    return d["single_p"], d["familywise_p"], "family-wise p over the 18 main versions of 4 rules"


def status(rule):
    """Labels of the DECLARATION's "Clarification: how the pass bar is read" (same for all 15 rules)."""
    n = nums(rule); s = n["sh"]
    if n["robust"] < 0.3 or not n["gate"] or n["m"]["usd_total"] < 0:
        return "FAILED - first screen or old years"
    bad = [p for p in ("p2", "p3") if s[p] < 0.5] + (["0.02% cost"] if min(n["hi"]) <= 0 else [])
    if bad:
        return "NEAR-MISS - failed " + " and ".join(bad)
    return "PASSED" if n["fp"] <= 0.05 else "PASSED all but luck test"


NAME = {"M03": "M03 t-stat trend", "M02": "M02 Breakout", "M06": "M06 Cubic trend"}
SHORT = {"M03": "M03 t-stat trend", "M02": "M02 breakout", "M06": "M06 cubic trend"}
SRC = {"M03": "Baltas & Kosowski: Newey-West t-stat trend, Yang-Zhang vol sizing", "M02": "Carver breakout rule",
       "M06": "Schmidhuber 2021 cubic trend"}
PICK = {"M03": "daily bars, lookback scale 0.5 (63 and 126 days), LONG ONLY",
        "M02": "daily bars, SLOW channels (80, 160, 320 days), scale 1, LONG ONLY",
        "M06": "daily bars, lookback scale 2 (horizons 32, 64, 128, 256, 512 days), LONG ONLY"}
NTR = {"M03": "12 versions tried, picked on 2013-Sep 2021 only",
       "M02": "3 main versions tried, picked on 2013-Sep 2021 only; 12 more in the extension grid below",
       "M06": "3 main versions tried, picked on 2013-Sep 2021 only; 12 more in the extension grid below"}
RULES = {
 "M03": """// Rules: fit a straight line through ln(close) over the last 63 bars and over the last 126 bars. Its t-stat (Newey-West,
//   so runs of days in the same direction do not fool it) says how sure the slope is. Each window votes +1 if t > 2,
//   -1 if t < -2, else 0; weight = the average of the two votes (1, 0.5, 0, -0.5, -1).
//   Exposure = weight x 20% / yearly volatility (Yang-Zhang, 63 days, never below its 2-year 5% low), at most 2.
//   Long only: a negative weight = flat. Contracts = exposure rounded (0, 1 or 2 MNQ). No stop, no target.""",
 "M02": """// Rules: for each lookback n (80, 160, 320 days): where is the close inside its n-day range of closes (+20 = at the top,
//   -20 = at the bottom)? Smooth it (EMA of n/4 days) and scale it so its average size is 10. Forecast = the average of
//   the three x 1.19, kept within +-20. Exposure = forecast / 10 x 20% / yearly volatility (EW stdev, span 35 days,
//   never below its 2-year 5% low), at most 2. Long only: a negative forecast = flat.
//   Contracts = exposure rounded (0, 1 or 2 MNQ). No stop, no target.""",
 "M06": """// Rules: daily returns divided by their own volatility go through 5 trend filters (32 to 512 days). Each trend strength phi
//   becomes phi - phi^3 / 1.78^2: more trend = bigger position up to a point, then smaller, and 0 once |phi| > 1.78
//   (very strong trends tend to reverse). Forecast = the average, scaled so its average size is 10, kept within +-20.
//   Exposure = forecast / 10 x 20% / yearly volatility (EW stdev, span 35 days, never below its 2-year 5% low), at most
//   2. Long only: a negative forecast = flat. Contracts = exposure rounded (0, 1 or 2 MNQ). No stop, no target.""",
}


def other(rule):
    import csv
    f = OUT / rule / ("versions.csv" if rule == "M03" else "extension.csv")
    rows = {r["version"]: r for r in csv.DictReader(open(f))}
    g = lambda v: " / ".join(f"{float(rows[v]['sh_' + p]):.2f}" for p in ("p1", "p2", "p3")) + f" ({usd(float(rows[v]['usd_year']))} a year)"
    if rule == "M03":
        return f"""// Other settings (inputs), Sharpe in the same three periods: as sent (scale 1, long and short) {g('M03_1D_x1_LS')};
//   scale 1 long only {g('M03_1D_x1_L')}; scale 2 long only {g('M03_1D_x2_L')};
//   4-hour chart, long only: scale 0.5 {g('M03_4h_x0.5_L')}, 1 {g('M03_4h_x1_L')}, 2 {g('M03_4h_x2_L')}.
//   Shorts lost money in all 6 long-and-short versions."""
    a = {"M02": "all five lookbacks (as sent)", "M06": "horizons 16 to 256 (as sent)"}[rule]
    x = TH[rule]["as_sent"]["costs"]["real"]
    lead = (f"scale 1, long only: {a} " + " / ".join(f"{x['sharpe'][p]:.2f}" for p in ("p1", "p2", "p3")) + f" ({usd(x['usd_year'])} a year)")
    p = rule
    ext = MY["picks"][rule]["version"]
    en = {"M02_1D_x2_L": "daily, all five lookbacks, scale 2, long only", "M06_1D_x2_LS": "daily, scale 2, long AND short"}[ext]
    return f"""// Other settings (inputs), Sharpe in the same three periods: {lead}.
//   Extension grid (12 versions: daily / 4-hour x scale 0.5 / 1 / 2 x long only / long and short{', all five lookbacks' if rule == 'M02' else ''}): its pick is
//   {en}: {g(ext)}.
//   4-hour chart, long only: scale 0.5 {g(p + '_4h_x0.5_L')}, 1 {g(p + '_4h_x1_L')}, 2 {g(p + '_4h_x2_L')}."""


PC = _j(OUT / "M03" / "pinecheck.json")


def hist(rule):
    p = PC[rule]; n, m = p["from_1999_like_NQ1!"]["same_from_Oct_2021"] * 100, p["from_2019_like_MNQ1!"]["same_from_Oct_2021"] * 100
    why = "" if rule == "M03" else " (its scaling uses the average of ALL past bars)"
    return f"""//   MNQ1! only starts in May 2019, so "History symbol" Auto reads the numbers from CME_MINI:NQ1! (about 1999 on). In a lab
//   replica, history from 1999 gave the lab's contracts on {n:.0f}% of days since Oct 2021; from May 2019 only, {m:.0f}%{why}.
//   To test from 2013, put it on NQ1! itself (1 NQ = 10 MNQ in dollars)."""


def thin(rule):
    x = min(nums(rule)["sh"][p] for p in ("p2", "p3"))
    return f"//   The lab's bar is Sharpe 0.50 in both later periods: it only just clears it ({x:.3f}).\n//   With a shorter warm-up (600 days) Aug 2024-Dec 2025 drops to {TH[rule]['warmup_600_bars_check']['p3']:.2f} and it would miss the bar.\n" if 0.5 <= x < 0.55 else ""


def head(rule):
    n = nums(rule); s, m = n["sh"], n["m"]; bh = BE["buy_hold"]; p54 = BE["pick54"]
    st = status(rule)
    beats = s["all"] > bh["sharpe"]["all"]
    p2p3 = f"Oct 2021-Jul 2024 {s['p2']:.2f} vs {bh['sharpe']['p2']:.2f}, Aug 2024-Dec 2025 {s['p3']:.2f} vs {bh['sharpe']['p3']:.2f}"
    luck = (f"{st} (slot shuffle, {n['draws']:,} draws: {n['fam']} {n['fp']:.2f}, single p {n['sp']:.2f}; Bonferroni t-test over all 186 versions p "
            f"{n['tb']:.2f}).")
    b = ("a little better than" if beats else "NOT better than")
    yrs = {y: v["usd"] for y, v in m["per_year"].items()}
    lose = ", ".join(f"{y} ({usd(v)})" for y, v in yrs.items() if v < -100)
    return f"""// {luck}
//   Risk-adjusted it is {b} simply holding 1 MNQ: whole-span Sharpe {s['all']:.2f} vs {bh['sharpe']['all']:.2f} ({p2p3}).
//   Testing-page pick #54 (momentum cross) on the same days: {p54['sharpe']['all']:.2f}.
// UNTESTED in TradingView - PA Lab {NAME[rule]} ({SRC[rule]}), 2026-12-26.
//   Paper trade / small size only. It can hold 2 MNQ.
// Lab result (Dukascopy Nasdaq-100 minutes Dec 2012 - 31 Dec 2025; 2026 never used - it is your fresh test), lab pick
//   = {PICK[rule]}
//   ({NTR[rule]}).
//   Real MNQ costs ($0.62 a side + 1 tick): Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025 =
//   {s['p1']:.2f} / {s['p2']:.2f} / {s['p3']:.2f}. About {usd(m['usd_year'])} a year holding 0, 1 or 2 MNQ ({m['avg_contracts_held']:.1f} on average); worst month {usd(m['worst_month'])},
//   worst drop {usd(m['worst_drop'])} (holding 1 MNQ: {usd(bh['usd_year'])} a year, worst drop {usd(bh['worst_drop'])}).
//   In a trade {m['share_days_in_market'] * 100:.0f}% of days, {m['episodes']} holds in 13 years (median {m['hold_days_median']:.0f} days), {m['rebalances_a_year']:.0f} size changes a year, longest losing
//   streak {m['longest_losing_streak_episodes']} holds. Losing years: {lose}.
//   Without the best 1% of days it {'makes only' if m['usd_year_wo_best1pct_days'] > 0 else 'LOSES'} {usd(abs(m['usd_year_wo_best1pct_days']))} a year. Costs hardly matter (2x cost {n['c2']:.2f}, +2 ticks a side {n['bf']:.2f}).
{thin(rule)}//   NQ/MNQ only: not run on S&P, gold or ASX - those are your own first tests.
{other(rule)}
{RULES[rule]}
//   Decided at the bar's close from completed bars, filled at the NEXT bar's open. A trade only happens when the
//   rounded number of contracts changes.
// CHART: MNQ1! (or NQ1!, NNQ1!), DAILY candles (the lab's day is 18:00-17:00 New York, as TradingView's futures day).
//   Lookbacks count BARS: on a 4-hour chart use the 4-hour results above (extended hours on), not the daily ones.
//   The lab warmed the rule up on Nasdaq-100 index days since 1985. Small differences you cannot avoid:
{hist(rule)}
//   The lab's CFD day ends about 16:15 New York (futures 17:00), and it had no overnight prices for most of 2015-2017
//   and early 2018, so a size change can land a day earlier or later.
// SYDNEY: the daily bar closes at 09:00 (Nov to early Mar), 08:00 (a few weeks in Mar and Oct) or 07:00 (Apr-Sep); the
//   order fills at the 18:00 New York open = 10:00 / 09:00 / 08:00 Sydney. One look each morning is enough.
// Costs: preset to 0.003% a side + 1 tick so it runs on any symbol. Set exact costs under Settings > Properties
//   (MNQ: commission $0.62 per contract per side + slippage 1 tick).
// Position size: "Auto" = round(exposure) contracts on futures (0, 1 or 2); on stocks, ETFs, indices and coins =
//   exposure x equity (up to 2x equity; set the cap to 1 for no borrowing), re-sized in steps of 0.2.
// Margin check off (margin 0%) so futures contracts can trade on a $10k test account. Real trading needs
//   more: the worst drop in the lab was {usd(m['worst_drop'])}, before any margin the broker asks for.
// NNQ1! / NES1! (E-nano, $0.20 / $0.50 a point) work too. NNQ only trades since 24 Aug 2026, so by default ("History
//   symbol" Auto) the numbers come from CME_MINI:NQ1! / ES1! on the same timeframe (completed bars only); orders and
//   fills stay on the chart. NNQ's 0.5-point tick doubles the slippage: set it in Properties (lab: about {usd(n['nnq'])} a year on NNQ).
// Gold and ASX: works on COMEX:GC1!/MGC1!/1OZ1!, XAUUSD, GLD, ASX24:AP1!/AM1!, ASX:XJO and ASX shares (it uses no
//   market hours: everything scales to each chart by itself). NOT tested in the lab on gold or ASX - those are your
//   own first tests. Set real costs in Properties."""


HEAD = {r: head(r) for r in NAME}
TITLE = {r: f"{status(r)} - PA Lab {NAME[r]} (MNQ daily, long) - UNTESTED - needs to be backtested" for r in NAME}
LABEL = {
 "M03": {"scale": "0.5", "scaletip": "Lab pick 0.5 (63 and 126 bars). 1 = as sent (126 and 252), 2 = 252 and 504.",
         "dirdef": "Long only", "dirtip": "Lab pick: long only. Long and short = as sent by the research thread."},
 "M02": {"scale": "1.0", "scaletip": "Lab pick 1. Multiplies every lookback (extension grid: 0.5 / 1 / 2 with all five).",
         "setdef": "Slow (80, 160, 320)", "settip": "Lab pick: slow. All five = as sent by the research thread.",
         "dirdef": "Long only", "dirtip": "Lab pick: long only. Shorts lost money in the lab."},
 "M06": {"scale": "2.0", "scaletip": "Lab pick 2 (horizons 32 to 512). 1 = as sent (16 to 256).",
         "dirdef": "Long only", "dirtip": "Lab pick: long only. At these settings the shorts lost a little (about $1,400 in 13 years)."},
}
