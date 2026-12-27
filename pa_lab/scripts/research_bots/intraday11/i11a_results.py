"""Writes RESULTS.md for I16, M01, I17, I01 from report.json (tables) and i11a_texts.json (the plain words on top)."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11a_run as M  # noqa: E402

K, OUT, SCR = M.K, M.OUT, M.SCR
PN = {"U": "Unseen: Dec 2012 - Apr 2019", "seen": "Seen by the run: May 2019 - Dec 2025", "p1": "p1: Dec 2012 - Sep 2021",
      "p2": "p2: Oct 2021 - Jul 2024", "p3": "p3: Aug 2024 - Dec 2025", "all": "Whole span"}


def m(x):
    return "-" if x is None else ("-" if x < 0 else "") + f"${abs(x):,.0f}"


def m2(x):
    return "-" if x is None else ("-" if x < 0 else "") + f"${abs(x):,.2f}"


def tab(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def split_tab(sp):
    keys = [k for k in sp["U"] if not k.startswith("p_")]
    rows = []
    for p in ("U", "seen", "p1", "p2", "p3"):
        for i, k in enumerate(keys):
            x = sp[p][k]
            if x["trades"]:
                rows.append([PN[p] if i == 0 else "", k, x["trades"], m2(x["usd_trade"]), x["avg_R"], m(x["usd"]), x["sharpe"],
                             sp[p].get("p_random_split_this_good", "-") if i == 0 else ""])
    return tab(["Period", "At the signal", "Trades", "$ a trade", "Average R", "Total $", "Sharpe", "p: a random split is this good"], rows)


def write(r, text):
    rep = json.load(open(OUT / r / "report.json")); cov = json.load(open(SCR / "coverage.json")); pc = json.load(open(SCR / "pinecheck.json"))
    a, b = rep["as_sent_report"], rep["pick_report"]
    s = f"# {r} {text['name']} - RESULTS (2026-12-28)\n\n**{rep['label']}**\n\n" + "\n".join(text["plain"]) + "\n\n"
    for who, x in (("As sent: " + rep["as_sent"], a), ("Lab pick (chosen on p1 only): " + rep["pick"], b)):
        s += f"## {who}\nReal MNQ cost (1.12 points a round trip), 1 MNQ. Sharpe on daily % P&L; days without a trade count as 0.\n\n"
        rows = []
        for p in PN:
            q, t = x["strict"]["periods"][p], x["tradingview"]["periods"][p]
            rows.append([PN[p], q["sharpe"], t["sharpe"], m(q["usd_year"]), m(t["usd_year"]), m2(q["usd_trade"]), q["trades"],
                         "-" if q["win"] is None else f"{q['win'] * 100:.0f}%"])
        s += tab(["Period", "Sharpe strict", "Sharpe TradingView way", "$ a year strict", "$ a year TV way", "$ a trade", "Trades", "Winners"], rows) + "\n"
        D, U, S = x["strict"]["dollars"], x["strict"]["dollars_U"], x["strict"]["dollars_seen"]
        f = lambda q, k: m(q[k])  # noqa: E731
        s += tab(["1 MNQ, strict", "Unseen years", "Seen years", "Whole span"],
                 [["Worst drop"] + [f(q, "worst_drop") for q in (U, S, D)], ["Worst month"] + [f(q, "worst_month") for q in (U, S, D)],
                  ["Longest losing streak"] + [q["longest_losing_streak"] for q in (U, S, D)],
                  ["Total $"] + [f(q, "total_usd") for q in (U, S, D)],
                  ["Total $ without the best 1% of trades"] + [f(q, "without_top1pct") for q in (U, S, D)],
                  ["Buys: $ (a trade)"] + [f"{m(q['buys']['usd'])} ({m2(q['buys']['avg_usd'])})" for q in (U, S, D)],
                  ["Sells: $ (a trade)"] + [f"{m(q['sells']['usd'])} ({m2(q['sells']['avg_usd'])})" for q in (U, S, D)]]) + "\n"
        y = D["per_year"]
        s += "Dollars per year: " + ", ".join(f"{k} {m(v)}" for k, v in y.items()) + ".\n\n"
        c = x["strict"]["costs"]
        lab = {"gross": "No costs", "main": "Real MNQ, 1.12 points", "sender_2pts": "The sender's ~2 points", "x2": "2x real cost", "plus1tick": "+1 tick a side on stop / market orders",
               "bad": "+2 ticks a side (bad fills)", "lo": "0.005%", "hi": "0.02%"}
        s += tab(["Costs (strict)", "Unseen", "p1", "p2", "p3", "Whole", "$ a year"],
                 [[v] + [c[k][p] for p in ("U", "p1", "p2", "p3", "all")] + [m(c["usd_year"].get(k)) if k in c["usd_year"] else ""] for k, v in lab.items()])
        h, z = x["strict"]["hold"], x["strict"]["sydney"]
        s += f"\n1 NNQ: {m(c['usd_year']['nano'])} a year. Held {h['median_minutes']:.0f} minutes in the median, {h['avg_minutes']:.0f} on average. "
        s += f"Targets hit {x['strict']['exits']['target']} times. Median entry {z['median_entry_new_york']} New York; in Sydney {z['entries_before_midnight'] * 100:.0f}% of entries come 22:00-24:00, "
        s += f"{z['entries_00_to_03'] * 100:.0f}% 00:00-03:00, {z['entries_03_to_08'] * 100:.0f}% 03:00-08:00.\n\n"
    for who, nm in (("as_sent", rep["as_sent"]), ("pick", rep["pick"])):
        if f"{who}_split_0925" in rep:
            s += f"## What the 09:25 filter removes ({nm} without the filter, split when the signal comes)\n" + split_tab(rep[f"{who}_split_0925"]) + "\n"
        if f"{who}_split_sma200" in rep and who == "as_sent":
            s += f"## What the 200-day average removes ({nm} without it)\n" + split_tab(rep[f"{who}_split_sma200"]) + "\n"
        if f"{who}_weekdays" in rep:
            w = rep[f"{who}_weekdays"]["strict"]
            s += f"## Is Friday special? The same rule on every weekday ({nm})\n"
            s += tab(["Day", "Sharpe unseen", "$ a year unseen", "Sharpe seen", "$ a year seen", "p1", "p2", "p3", "Whole", "$ a year whole"],
                     [[d, v["U"]["sharpe"], m(v["U"]["usd_year"]), v["seen"]["sharpe"], m(v["seen"]["usd_year"]), v["p1"]["sharpe"], v["p2"]["sharpe"], v["p3"]["sharpe"],
                       v["all"]["sharpe"], m(v["all"]["usd_year"])] for d, v in w.items() if not d.startswith("p_")])
            pp = w["p_random_weekday_each_week"]
            s += "\nChance that one random weekday per week does as well (10,000 draws): " + ", ".join(f"{k} {v}" for k, v in pp.items()) + ".\n\n"
    s += "## How much hangs on the exact minute (report only, strict)\n"
    for who, nm in (("as_sent", "as sent"), ("pick", "pick")):
        s += tab([rep[who] + f" ({nm})", "Unseen", "Seen", "p1", "p2", "p3", "Whole", "$ a year"],
                 [[k] + [v["strict"][p]["sharpe"] for p in ("U", "seen", "p1", "p2", "p3", "all")] + [m(v["strict"]["all"]["usd_year"])] for k, v in rep[f"{who}_minute_checks"].items()]) + "\n"
    s += "On 5-minute candles (as a 5-minute TradingView chart sees it), Sharpe unseen / seen / whole: "
    s += "; ".join(f"{n} " + " / ".join(str(pc[f"{r} {w}"]["on_5min_candles"][p][0]) for p in ("U", "seen", "all")) for w, n in (("as_sent", "as sent"), ("pick", "pick"))) + ".\n\n"
    v = pd.read_csv(OUT / r / "versions.csv"); v = v[v.fills == "strict"]
    s += f"## All {rep['n_versions']} versions (strict; the TradingView way is in versions.csv)\n"
    s += tab(["Version", "p1 robust", "Unseen", "Seen", "p1", "p2", "p3", "Whole", "$ a year"],
             [[q.version + (" (as sent)" if q.as_sent else "") + (" **pick**" if q.pick else ""), f"{q.p1_robust_strict:.2f}", q.U_sharpe, q.seen_sharpe, q.p1_sharpe, q.p2_sharpe, q.p3_sharpe, q.all_sharpe, m(q.all_usd_year)] for q in v.itertuples()])
    vp = rep["versions_positive"]["strict"]
    s += "\nPositive versions (Sharpe above 0): " + ", ".join(f"{k} {vp[k]}/{rep['n_versions']}" for k in ("U", "seen", "p1", "p2", "p3", "all")) + ".\n\n"
    s += "## Pass bar (on the pick)\n" + tab(["Check", "Strict", "TradingView way"], [[k, "pass" if x else "FAIL", "pass" if rep["checks"]["tradingview"][k] else "FAIL"] for k, x in rep["checks"]["strict"].items()]) + "\n"
    s += "## Luck tests (strict)\n"
    rows = []
    L = [rep["luck"][w]["strict"] for w in ("as_sent", "pick")]
    rows.append(["Slot shuffle, whole span: single p"] + [x["shuffle_single"] for x in L])
    rows.append([f"... family-wise over this rule's {rep['n_versions']} versions"] + [x["shuffle_familywise_rule"] for x in L])
    rows.append(["... family-wise over the 33 versions of I16, M01, I17, I01"] + [x["shuffle_familywise_33"] for x in L])
    rows.append(["... family-wise over all 82 versions of the 11 rules (500 draws)"] + [x["shuffle_familywise_all_82"] for x in L])
    rows.append(["... unseen years only, single p"] + [x["shuffle_single_U"] for x in L])
    rows.append(["... seen years only, single p"] + [x["shuffle_single_seen"] for x in L])
    rows.append(["Median Sharpe on shuffled markets"] + [x["shuffle_median_sharpe"] for x in L])
    rows.append([f"t-test on R: t, p, p x {M.N_BONF} versions"] + [f"{x['ttest_R']['t']:.2f}, {x['ttest_R']['p']:.4f}, {x['ttest_R']['p_bonf']:.2f}" for x in L])
    rows.append(["Average R before costs: unseen / seen"] + [f"{x['avg_R_before_costs']['U']} / {x['avg_R_before_costs']['seen']}" for x in L])
    rows.append([f"Deflated Sharpe over {L[0]['deflated_sharpe']['n_trials']:,} lab trials (needs 0.95)"] + [f"{x['deflated_sharpe']['dsr']:.4f}" for x in L])
    rows.append(["Worst drop if the trades came in another order (10,000): middle / 1 in 20"] + [f"{m(x['trade_order_drop_usd']['dd_median'])} / {m(x['trade_order_drop_usd']['dd_p95'])}" for x in L])
    s += tab([f"Test ({rep['luck']['shuffle_draws']:,} shuffles)", "As sent", "Pick"], rows)
    rw = json.load(open(SCR / "rw.json"))[f"{r} strict"]
    s += f"\nRandom walk (6 runs of 13 years, as sent): average Sharpe {rw['mean_before']} before costs, {rw['mean_after']} after - no edge, as it should be.\n\n"
    s += "## Benchmarks (1 MNQ)\n"
    s += tab(["", "Unseen: Sharpe, $ a year", "Seen", "p1", "p2", "p3", "Whole", "Worst drop"],
             [[k] + [f"{v[p]['sharpe']}, {m(v[p]['usd_year'])}" for p in ("U", "seen", "p1", "p2", "p3", "all")] + [m(v["all"]["worst_drop"])] for k, v in rep["benchmarks"].items()])
    s += f"""
## Data and checks
- Dukascopy Nasdaq-100 CFD minutes to 31 Dec 2025; 2026 never read. {cov['kept']:,} of {cov['nyse_days']:,} trading days kept ({cov['half_days_kept']} half days);
  {cov['dropped']} dropped for missing minutes, most of them the Feb-May 2013 hole and Oct 2013. {"I16 / M01 / I17 also have no trades before late 2013: no pre-open minutes in 2012 and patchy ones in 2013." if r != "I01" else "No pre-open minutes are needed."}
- Oct 2013 - Mar 2014 days miss 14:15-14:34 (price held flat there).
{text['check']}
- The script (candidate.pine) was never compiled or run on TradingView. Its logic was copied line by line into a second program and run
  on 5-minute candles: {pc[r + ' as_sent']['script_trades']:,} trades against the lab's {pc[r + ' as_sent']['lab_trades']:,} as sent, {pc[r + ' pick']['script_trades']:,} against {pc[r + ' pick']['lab_trades']:,} for the pick, total points within
  {max(abs(pc[r + ' ' + w]['script_points'] - pc[r + ' ' + w]['lab_points']) for w in ('as_sent', 'pick')):.0f} points.
- Prices are a CFD, not MNQ itself: fills in the first minutes after 09:30 can differ on the real contract.
"""
    (OUT / r / "RESULTS.md").write_text(s)
    print(r, rep["label"])


if __name__ == "__main__":
    T = json.load(open(Path(__file__).with_name("i11a_texts.json")))[2]
    for r in M.RULES:
        write(r, T[r])
