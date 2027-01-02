"""Writes reel/candidate.pine: the header from report.json's numbers on top of the script body given as argument."""
import json
import sys
import textwrap
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[3] / "results" / "research_bots" / "gamma_vwap" / "reel"


def money(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.0f}"


def cents(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def short_table():
    """The report-only any-timeframe table (reel/anytf.csv), fixed width."""
    d = pd.read_csv(OUT / "anytf.csv")
    f = lambda x: f"{x:5.2f}"  # noqa: E731
    out = [f"{'candle':8}" + "".join(f"| {n:31}" for n in ("as sent", "lab pick", "as sent, absorption off"))]
    for tf, g in d.groupby("minutes", sort=True):
        q = f"{g['timeframe'].iloc[0]:8}"
        for n in ("as sent", "lab pick", "as sent, absorption off"):
            x = g[g["setting"] == n].iloc[0]
            q += "| " + f"{x['trades_year']:5.1f}/yr {money(x['usd_year']):>7} " + "/".join(f(x[f"sharpe_{p}"]) if x[f"n_{p}"] else "    -" for p in ("p1", "p2", "p3")) + " "
        out.append(q.rstrip())
    return ["// " + x for x in out]


def main(body):
    r = json.load(open(OUT / "report.json")); j = r["joined_script"]
    nqA, nqB, pA = r["NQ gamma"]["A"], r["NQ gamma"]["B"], r["NQ standin"]["A"]
    L = []
    add = lambda s: L.extend(textwrap.wrap(s, 112, initial_indent="// ", subsequent_indent="//   "))  # noqa: E731

    def line(key):
        q = j[key]; m, t, d = q["strict"]["metrics"], q["tv"]["metrics"], q["strict"]["dollars"]
        f = lambda x: " / ".join(f"{x[p + '_main']:.2f}" for p in ("p1", "p2", "p3"))  # noqa: E731
        same = "the same with TradingView's fill rules" if f(m) == f(t) else f"{f(t)} with TradingView's fill rules"
        return (f"Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025 = {f(m)} ({same}), whole span {m['all_main']:.2f}. "
                f"{money(d['usd_per_year'])} a year on 1 contract, {cents(d['avg_usd_per_trade'])} a trade, {d['trades']} trades (~{d['trades_a_year']:.0f} a year), win rate "
                f"{d['win_rate'] * 100:.0f}%, held {d['median_min']:.0f} minutes (median), worst drop {money(d['worst_drop'])}, worst month {money(d['worst_month'])}, "
                f"{d['longest_losing_streak']} losses in a row at most.")
    a, b = j["NQ standin as_sent"]["parts"]["A"], j["NQ standin as_sent"]["parts"]["B"]
    add("LAB STATUS: FAILED (first screen). The rule from the Instagram reel, built as sent. It lost money after costs in the lab. For looking at and testing, not for trading.")
    add("UNTESTED in TradingView - PA Lab gamma study, 2 Jan 2027. Paper trade / 1 contract only. Not compiled in the lab (there is no TradingView compiler here): the first proof is pasting it into the Pine Editor.")
    add("Lab data: Dukascopy Nasdaq-100 minutes Dec 2012 - 31 Dec 2025, real MNQ costs ($0.62 a side + 1 tick). 2026 was never used for any test - it is your fresh test. 72 versions of the two parts.")
    add("ALL RESULTS HERE USE THE STAND-IN for gamma, because that is what this script trades (TradingView has no gamma history).")
    add("AS SENT (the default), MNQ: " + line("NQ standin as_sent"))
    add(f"Of that, part A (buy the range low): {a['trades']} trades, {money(a['usd_year'])} a year, {cents(a['usd_trade'])} a trade. Part B (sell the VWAP pullback): {b['trades']} trades, {money(b['usd_year'])} a year, {cents(b['usd_trade'])} a trade.")
    add("LAB PICK (chosen on 2012-2021), MNQ: " + line("NQ standin pick") + " It fails too: too weak in the years it was picked on, one period under 0.5, and it lost on MES.")
    add("MES, same settings: as sent " + line("ES standin as_sent"))
    add("MES, lab pick: " + line("ES standin pick"))
    o, oa = j["NQ gamma as_sent"]["strict"], j["NQ gamma pick"]["strict"]
    add(f"With the real gamma file instead of the stand-in (MNQ): as sent {money(o['dollars']['usd_per_year'])} a year (Sharpe {o['metrics']['all_main']:.2f}), lab pick {money(oa['dollars']['usd_per_year'])} a year ({oa['metrics']['all_main']:.2f}).")
    g = nqA["regimes"]["sign | roll 60 | False | range high"]; f = lambda q: f"{q['gross_pts'] + 0.0 if abs(q['gross_pts']) >= 0.05 else 0.0:.1f} points a trade before costs (range {q['gross_lo']:+.1f} to {q['gross_hi']:+.1f}, {q['n']:,} trades)"  # noqa: E731
    add(f"THE REEL'S CLAIM, tested with real gamma on MNQ (absorption off, to have enough trades): buying the range low on brake days {f(g['brake'])}; on gas-pedal days {f(g['gas'])}. The cost is 1.12 points. So on brake days it is a coin flip, not an edge; on gas days it is a bit worse, but that gap could be luck.")
    add(f"LUCK: shuffled-market p {r['luck']['A as_sent']['family_rule']:.2f} for part A and {r['luck']['B as_sent']['family_rule']:.2f} for part B (0.05 or less is needed; {r['luck']['draws']} shuffles). Gamma did not beat its four checks in either part as sent.")
    x = json.load(open("/tmp/claude-0/s/721108676186/scratchpad/gvA/extra.json"))
    add(f"YOUR VOLUME IS NOT THE LAB'S. This script uses TradingView's real volume for VWAP and for the absorption check. The lab only had a count of price updates, which hardly moves in some years: on MNQ 'absorption' fired on only {a['trades']} part A trades in 13 years ({x['A_p3_trades_standin']} since Aug 2024), on MES about {x['ES_A_trades']}. Real volume swings more, so you will probably see more part A trades, and on other candles. So the lab has NOT really tested the absorption check; what it did test is the same buy without it: {x['off_trades']:,} trades, {cents(x['off_usd_trade'])} each. VWAP will also sit a little differently; a plain average worked about the same in the lab.")
    add("Absorption here is a guess from candles (high volume, close in the upper half). Real absorption needs order flow, which neither the lab nor a normal chart has.")
    add("ANY TIMEFRAME (new, asked for by the user). On a 5-minute chart the defaults are exactly the tested rule above. On every other chart the script counts CANDLES: 12 candles are 1 hour on 5 minutes, 3 hours on 15 minutes, 12 days on a daily chart. 'Count in: Minutes' keeps the 60 / 120 minutes instead (up to 30 minutes).")
    add("UP TO 30 MINUTES = DAY TRADE: day session only, VWAP from the open, flat by the close. On 30 minutes the 12 candles run over from the day before (the 24-candle range does so on 15 minutes too). ABOVE 30 MINUTES = SWING: every candle counts, night too; trades are held overnight and over weekends, 24 candles at most; VWAP and 'day's low' restart every week (under 1 day), month (1 to 4 days) or year (longer). You can switch style and VWAP restart by hand. Seconds and tick charts: no trades.")
    add("GAMMA ON SWING CHARTS: the last finished VIX and S&P 500 day before the day the candle closes; on candles longer than a day, before the candle opened. A swing trade needs money for the overnight margin, and a stop can be jumped over at night or after a weekend.")
    add("RESULTS PER TIMEFRAME, REPORT ONLY: nothing was picked from this table and the 5-minute result stays the result. MNQ, 1 contract, real costs, Dec 2012 - 31 Dec 2025, stand-in. Each box: trades a year, $ a year, Sharpe Dec 2012-Sep 2021 / Oct 2021-Jul 2024 / Aug 2024-Dec 2025 (- = no trades).")
    L.extend(short_table())
    add("With 48 boxes some look good by luck alone. The best one (1 day, absorption off) is only 46 trades in 13 years, 38 of them buys in a market that mostly rose. On 2 and 3-day candles there are almost no trades. Holding 1 MNQ all the time made $3,382 a year. Swing results leave out the cost of rolling to the next futures contract.")
    add("RULES (written for 5-minute candles of the day session 09:30-16:00 New York; signal at the candle's close, trade at the next open).")
    add("PART A, BRAKE DAYS, BUY. Range = high and low of the last 60 minutes (12 finished candles). The candle's low comes within 10% of the range's height of the range low or under it, it closes back above the range low and above VWAP, at least one earlier candle of the last hour also came that close, its volume is 1.5 x the average of the 20 candles before, and it closes in its upper half. Stop: 10% of the range under the range low (or under the candle's low if that is lower). Target: the range high. Signals 10:35-15:00.")
    add("PART B, GAS-PEDAL DAYS, SELL SHORT. Six candles in a row closed below VWAP, then a candle's high reaches VWAP (within 0.1 ATR) and it closes below VWAP and below its open. Stop: 0.5 ATR above VWAP or the candle's high, whichever is higher. Target: the day's low so far. Signals 10:05-15:00.")
    add("One position at a time, at most 2 trades a day for each part, flat at 16:00 (13:00 on half days). Each part has its own on / off switch.")
    add("GAMMA, AUTO = THE STAND-IN: yesterday's VIX against its last year, plus how weak yesterday's S&P 500 close was against its 20-day average, also against its last year; 0 = brake, 1 = gas pedal. From finished daily candles only (CBOE:VIX and SP:SPX). Gas pedal from 0.910 (as sent). It is a fear-and-weakness gauge, NOT real gamma: of the days when the real file was below zero it found 58% in 2012-2021 and 34% in 2021-2024.")
    add("GAMMA, TYPED: choose 'Type today's flip price' and type the flip in THIS chart's prices. On the chart's current day only (on swing charts: candles that end today or later), part A then needs price above it and part B below it, and part B's stop goes above both lines. Earlier days keep the stand-in, so a backtest does NOT test your typed price. Change it every day.")
    add("CHART: 5 MINUTES is the tested one; any chart from 1 minute up works. MNQ1!, MES1!, NNQ1!, NQ1!, ES1!, QQQ, SPY or any stock, coin or future with volume. Up to 30 minutes night candles may be shown or not: the script ignores them. Swing charts use whatever candles the chart shows. Gamma is always the S&P 500's; on a single stock it is only the market's mood that day. Stocks were not tested in the lab.")
    add("SYDNEY (day trades): signals 02:05-07:00 in the Sydney summer (flat by 08:00), 00:05-05:00 in the Sydney winter (flat by 06:00), 01:05-06:00 in the change-over weeks (flat by 07:00).")
    add("HOW FAR BACK: TradingView loads about 5,000 candles on the free plan, 10,000 on Essential / Plus and 20,000 on Premium. On 5-minute futures candles (about 276 a day) that is only about 18, 36 and 72 trading days, so you may see only one or two trades. Tip: chart settings > Symbol > Session = Regular trading hours shows about 80 candles a day, so 5,000 candles reach about 60 days. 5,000 futures candles are about 4 days on 1 minute, 11 weeks on 15 minutes, 10 months on 1 hour, 3 years on 4 hours; daily goes back to the start. For years of trades use Deep Backtesting.")
    add(f"NNQ1! (E-nano, $0.20 a point): works; about {money(j['NQ standin as_sent']['nano_usd_per_year'])} a year on 1 NNQ in the lab after its bigger costs (2.25 points a round trip). It only trades since 24 Aug 2026.")
    add("Costs: preset to 0.003% a side + 1 tick so it runs on any symbol. Set exact costs under Settings > Properties (MNQ: commission $0.62 per contract per side + slippage 1 tick).")
    add("Position size: 'Auto' = 1 contract on futures, % of equity on stocks, ETFs, indices and coins. Margin check off (0%), so 1 contract can trade on any starting capital. Preset capital $10,000 covers 1 MNQ or 1 MES; for NQ1! / ES1! set 100,000 or more.")
    add("HOLIDAYS (day trades): US stock-exchange holidays are skipped and 13:00 half days close at 13:00, as in the lab. If the normal closing candle does not come, a safety close sells on the exchange's last regular candle or on the next candle there is.")
    add("Gold and ASX: works on COMEX:GC1!/MGC1!/1OZ1!, XAUUSD, GLD, ASX24:AP1!/AM1! and ASX shares (Market hours input, Auto). NOT tested in the lab there, and the gamma stand-in stays a US signal (on ASX it can be a day older). Set real costs in Properties. An index without volume (ASX:XJO) uses the plain average and cannot show absorption.")
    txt = "\n".join(L) + "\n" + Path(body).read_text()
    assert all(len(x) < 125 or not x.startswith("//") for x in txt.split("\n"))
    (OUT / "candidate.pine").write_text(txt)
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
