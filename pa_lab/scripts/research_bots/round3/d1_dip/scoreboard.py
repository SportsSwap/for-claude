"""R3-D1: write each idea's RESULTS.md and the group SCOREBOARD.md (plain words) from the saved outputs.

    python -I scripts/research_bots/round3/d1_dip/scoreboard.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1lib as dl  # noqa: E402
import d1ideas as ide  # noqa: E402

TITLE = {"ibs": "1. IBS (close near the day's low)", "double7": "2. Double 7s", "three_day_hl": "3. 3-Day High/Low and Multiple Days Down",
         "rsi25_tps": "4. RSI-25 with a 2nd unit / TPS scale-in", "turnaround_tue": "5. Turnaround Tuesday (+IBS filter)",
         "nr7": "6. NR7 (narrowest day of 7), long swing", "dip_ensemble": "7. Combined dip signal, NQ+ES pooled",
         "vol_filter": "8. Volatility filter on the combined dip signal"}
PLAIN = {
    "ibs": "Buy at the 16:00 close when the close is in the bottom 20% of the day's range; sell at the first close above the "
           "5-day average (or after 15 days); a very wide 6 x ATR emergency stop. The strongest idea of the group: good in "
           "all three periods on Nasdaq and the S&P, 3 of 3 confirmation markets profitable (DAX only barely), and its "
           "t-test survives even a Bonferroni allowance for 275,000 trials. It still FAILS two declared luck tests: the "
           "day-shuffle null over all 3,820 D1 versions (p 0.77; a null that keeps the market's drift gives p2+p3 Sharpe "
           "~0.4 for free and the best of 3,820 random versions ~1.5) and the deflated Sharpe (0.76 < 0.95). Much of the "
           "dollar profit is recent (NQ price is higher now); 2015, 2018 and 2022 were close to flat.",
    "double7": "Buy at a 7-day-low close; the p1 pick exits on a 3R target with a 2 x ATR stop (not the book's 7-day-high exit). "
               "p2 Sharpe 0.06 fails the bar; worst drop $12.9k on 1 MNQ.",
    "three_day_hl": "3 lower highs and lower lows below the 5-day average. Too few trades (13 in p2, 15 in p3) and p2/p3 Sharpe "
                    "0.11/0.19.",
    "rsi25_tps": "The pick is plain RSI(4) < 30 with 1 unit, out when RSI(2) > 70 or after 3 days; the scale-in versions did not "
                 "win the p1 pick. p2 Sharpe 0.31 and only 28 p2 trades.",
    "turnaround_tue": "Monday down > 0.5% with a weak close. Works in p1/p2 but only 2 trades in p3 (Sharpe -0.71); far too few trades.",
    "nr7": "Buy after the narrowest day of 7. Lost in p2 (Sharpe -0.32); only 31 of 426 versions were positive in p2.",
    "dip_ensemble": "Any one of the four dip signals, NQ+ES pooled. Many trades, positive every period, but p3 Sharpe 0.31 < 0.5 "
                    "and nothing near significance after the luck allowances.",
    "vol_filter": "Idea 7 taken only when the VIX/VXN closed >= 5% above its 10-day average the day before (Connors' VIX "
                  "stretch). Excellent p2/p3 (Sharpe 1.57/1.94 pooled), but it fails the Bonferroni t-test (p 0.09), the "
                  "deflated Sharpe (0.17) and the all-version shuffle (p 0.21; it passes the shuffle counted over the 8 picks only, "
                  "p 0.019). The filter's trades are the better half of idea 7's (filter check in STAGE2.md).",
}


def main():
    g = pd.read_csv(dl.OUT / "gate_verdicts.csv")
    s = pd.read_csv(dl.OUT / "stage2_screen.csv").set_index("idea")
    sh = pd.read_csv(dl.OUT / "shuffle_test.csv").set_index("idea")
    rows = []
    for idea in ide.IDEAS:
        j = json.loads((dl.OUT / idea / "pick_summary.json").read_text())
        r, x = s.loc[idea], sh.loc[idea]
        gv = g[g.idea == idea]
        nq, es = j["money"]
        fails = [k for k, v in j["checks"].items() if not v]
        if x.familywise_p_all_versions > 0.05:
            fails.append(f"day-shuffle family-wise p {x.familywise_p_all_versions:.2f} > 0.05")
        conf = (dl.OUT / idea / "CONFIRM.md")
        conf_txt = conf.read_text().split("**Verdict: ")[1].split("**")[0] if conf.exists() else "not run (not a survivor)"
        fate = "NEAR-MISS (best of the group)" if idea == "ibs" else "fails"
        rows.append({"idea": TITLE[idea], "versions": r.versions, "gate": "; ".join(gv.verdict.str.split(" ").str[0]),
                     "p1 pick": r.pick, "Sharpe p1/p2/p3 (real)": f"{j['sh']['p1']:.2f} / {j['sh']['p2']:.2f} / {j['sh']['p3']:.2f}",
                     "judged on": "NQ+ES pooled" if r.judged_on == "pool" else "NQ",
                     "trades p1/p2/p3": " / ".join(str(int(j["trades"][p])) for p in ("p1", "p2", "p3")),
                     "$/yr 1 MNQ (1 MES)": f"{nq['avg_per_year']:,.0f} ({es['avg_per_year']:,.0f})",
                     "worst drop MNQ": f"{nq['max_drop']:,.0f}", "versions + in p1/p2/p3": f"{r.p1_positive}/{r.p2_positive}/{r.p3_positive}",
                     "fate": fate + ": " + "; ".join(fails)})
        L = [f"# {TITLE[idea]} - results (tester R3-D1, {dt.date.today().isoformat()})", "",
             f"Rules: DECLARATION.md (declared before any data), ../COMMON_RULES.md. Details: GATE.md (Yahoo 1993-2012), "
             f"STAGE2.md (Dukascopy minutes 2012-2026), ../SHUFFLE_TEST.md{', CONFIRM.md' if conf.exists() else ''}.", "",
             "## In plain words", "", PLAIN[idea], "",
             "Orders: every entry and every non-stop exit is at the 16:00 New York close, which is about 08:00 Sydney "
             "(southern summer) or 06:00 (winter): the user can place them on waking; the emergency stop rests overnight.", "",
             "## The numbers", "",
             f"- Gate (Yahoo ^NDX/^GSPC 1993-2012, 0.02% cost): {'; '.join(gv.verdict)}. "
             + "; ".join(f"{u}: main version Sharpe ^NDX {a:.2f}, ^GSPC {b:.2f}, {n} of {v} versions positive on ^NDX"
                         for u, a, b, n, v in zip(gv.unit, gv.NQ_sharpe, gv.ES_sharpe, gv.npos_NQ, gv.nversions)) + ".",
             f"- Versions run: {r.versions} (each on ^NDX, ^GSPC, NQ and ES minutes). Positive at real cost in p1 / p2 / p3: "
             f"{r.p1_positive} / {r.p2_positive} / {r.p3_positive}.",
             f"- p1 pick (robust neighbour-averaged p1 Sharpe, {'pooled NQ+ES' if r.judged_on == 'pool' else 'NQ'}): `{r.pick}`.",
             f"- Real-cost Sharpe p1 / p2 / p3: {j['sh']['p1']:.2f} / {j['sh']['p2']:.2f} / {j['sh']['p3']:.2f} "
             f"(S&P alone: {r.ES_p1_sh:.2f} / {r.ES_p2_sh:.2f} / {r.ES_p3_sh:.2f}); whole span {j['pick_sharpe_all']:.2f} vs holding NQ "
             f"{j['hold_sharpe_all']:.2f}. Trades p1 / p2 / p3: {' / '.join(str(int(j['trades'][p])) for p in ('p1', 'p2', 'p3'))}.",
             f"- 1 MNQ: about ${nq['avg_per_year']:,.0f} a year (total ${nq['total']:,.0f}, {nq['trades']} trades), worst month "
             f"${nq['worst_month']:,.0f}, worst drop ${nq['max_drop']:,.0f}, longest losing streak {nq['longest_losing_streak']}, "
             f"without the best 1% of trades ${nq['without_top1pct']:,.0f}; all trades are buys. 1 MES: about ${es['avg_per_year']:,.0f} "
             f"a year, worst drop ${es['max_drop']:,.0f}.",
             f"- 0.02% stress cost: still profitable ({j['stress_sum_pct']:.0f}% summed).",
             f"- Luck: t-test t {j['ttest']['t']:.2f}, Bonferroni (x{j['n_trials']:,}) p {j['ttest']['p_bonf']:.3g}; deflated Sharpe "
             f"{j['dsr']:.2f}; day-shuffle p2+p3: single p {x.single_p:.3f}, family-wise over the 8 picks {x.familywise_p_picks:.3f}, "
             f"over all 3,820 versions {x.familywise_p_all_versions:.3f}; trade-order Monte Carlo worst drop 95% "
             f"{j['mc']['dd_p95']:.1f} R (real {j['mc']['dd_real']:.1f} R).",
             f"- Confirmation markets: {conf_txt}.", "",
             f"## Fate: {fate.upper()}", "", "Failed: " + ("; ".join(fails) if fails else "nothing") + ".", ""]
        (dl.OUT / idea / "RESULTS.md").write_text("\n".join(L))
    df = pd.DataFrame(rows)
    t = pd.read_csv(dl.TRIALS)
    S = ["# Tester R3-D1 scoreboard: daily 'buy the dip' family (2026-12-15)", "",
         "**Result: nothing passed.** 8 ideas, 3,820 declared versions, all run on Yahoo ^NDX/^GSPC 1993-2012 (the gate), "
         "then on Dukascopy Nasdaq-100 and S&P 500 minutes Dec 2012 - 6 Nov 2026 (daily bars closing at 16:00 New York, "
         "stops on the minute path). Every idea passed the gate and the p1 first screen (these dip rules were strong in "
         "1993-2021), but every p1 pick then failed the pass bar. The best near-miss is IBS (idea 1).", "",
         "Orders for all of these are at the 16:00 New York close = about 08:00 Sydney in the southern summer (06:00 in "
         "winter), so the user can place them after waking; only the wide emergency stop rests overnight.", "",
         dl.md(df), "",
         "## What it means", "",
         "- Dip buying on US indices made money in every period at real MNQ costs for almost every version (costs are tiny "
         "next to a 0.3-0.7% average trade). But most of that is the market's own upward drift collected while in the "
         "market 20-40% of the time: the day-shuffle null, which keeps the drift but removes any day-to-day pattern, gives a "
         "median p2+p3 Sharpe of 0.2-0.5 to these picks for free, and the best of 3,820 shuffled versions about 1.5.",
         "- IBS is the only rule whose extra edge looks real by the t-test even after a 275,000-trial Bonferroni "
         "allowance, and it was profitable on Nikkei and Russell unchanged (DAX flat). It fails the family-wise shuffle "
         "(p 0.77) and the deflated Sharpe (0.76).",
         "- The VIX-stretch filter (idea 8) kept the better half of the combined dip trades and was very strong in 2021-26, "
         "but with ~70 trades per period that is not distinguishable from luck after the allowances.",
         "- Tight ATR stops and R targets rarely won the p1 pick; the picks mostly exit on strength (close above the 5-day "
         "average / prior high / RSI) with only the wide emergency stop, as the sources say.", "",
         "## Checks done", "",
         "- Declarations before data: COMMON_RULES.md + each <idea>/DECLARATION.md (one addendum, clarifications only, "
         "before any data).",
         "- Simulators: 62 unit tests (tests/test_r3_d1_core.py, _ideas.py, _lib.py, _minute.py, _luck.py); random-walk runs "
         "show no edge (synthetic_gate.md, synthetic_minute.md); an independent plain-pandas re-run of the IBS pick matched "
         "(p1 Sharpe 2.09 without the 6 x ATR stop vs 1.84 with it; p2 1.16 vs 1.03; p3 1.52 vs 1.83).",
         "- Dukascopy closes match Yahoo index closes (median difference -0.01% NQ, -0.004% ES).",
         f"- Logged {sum(len(ide.versions(i)) for i in ide.IDEAS) * 2 + 1:,} rows in ../../TRIALS.csv (gate + stage 2 + "
         f"1 confirmation run); TRIALS.csv held {len(t):,} rows at the end. Confirmation run logged in "
         "results/confirmation_markets/TRIALS.md (row 2, IBS).",
         "- Lab-window minutes were read only under LAB_UNLOCK=final_test; nothing after 2026-11-06 was read (Yahoo files "
         "were cut at 2026-11-06 before saving).", "",
         "## Files", "",
         "Code scripts/research_bots/round3/d1_dip/ (dipcore.py simulator, d1ideas.py rules and grids, gate.py, stage2.py, "
         "report.py, d1luck.py, d1minute.py, confirm.py, synthetic_minute.py, fetch.py, scoreboard.py). Results here: gate_verdicts.csv, "
         "stage2_screen.csv, shuffle_test.csv / SHUFFLE_TEST.md, synthetic_*.md, and per idea DECLARATION.md, GATE.md, "
         "gate.csv, stage2_versions.csv, STAGE2.md, pick_summary.json, pick_trades_*.csv, RESULTS.md (ibs also CONFIRM.md "
         "and candidate.pine = NEAR-MISS Pine).", ""]
    (dl.OUT / "SCOREBOARD.md").write_text("\n".join(S))
    print(df.to_string())


if __name__ == "__main__":
    main()
