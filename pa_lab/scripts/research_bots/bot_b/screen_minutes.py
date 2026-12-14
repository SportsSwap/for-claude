"""Bot B ideas 9-11: first screen on minute data p1 at real MNQ cost (COMMON_RULES.md, minute-only addendum).

    LAB_UNLOCK=final_test python -I scripts/research_bots/bot_b/screen_minutes.py p1 on_range ib_range weekend_gap
    python -I scripts/research_bots/bot_b/screen_minutes.py synthetic        # random-walk minutes: no edge may appear

`p1` reads ONLY Dukascopy days up to 2021-09-30 (the logged unlock is used, as the brief asks for lab-window reads).
"""
import argparse
import csv
import datetime as dt
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (HERE, ROOT / "scripts", ROOT):
    sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import minute as mn  # noqa: E402

OUT = ROOT / "results" / "research_bots" / "bot_b"
TRIALS = ROOT / "results" / "research_bots" / "TRIALS.csv"
CACHE = ROOT / "vendor_cache" / "dukascopy"
P1 = (dt.date(2012, 12, 1), dt.date(2021, 10, 1))
TICK = 0.25

GRIDS = {
    "on_range": {"mode": ["break", "fade"], "s": [0.5, 1.0], "target": ["close", "1R", "2R"]},
    "ib_range": {"mode": ["break", "fade"], "s": [0.5, 1.0], "target": ["close", "1R", "2R"]},
    "weekend_gap": {"mode": ["fade", "follow"], "g": [0.1, 0.25], "k": [0.5, 1.0], "exit": ["mon08", "mon16"]},
}


def build(M, idea, prm):
    if idea == "on_range":
        return mn.orders_on_range(M, **prm)
    if idea == "ib_range":
        return mn.orders_ib_range(M, **prm)
    return mn.orders_weekend_gap(M, M.at, **prm)


def versions(idea):
    g = GRIDS[idea]
    names = list(g)
    for ix in itertools.product(*[range(len(v)) for v in g.values()]):
        yield ix, {k: g[k][i] for k, i in zip(names, ix)}


def vname(prm):
    return ",".join(f"{k}={v}" for k, v in prm.items())


# ------------------------------------------------------------------ data
def load_minutes(sym, first, last):
    """Dukascopy cache days first..last (inclusive) -> frame like cached_minutes; prices on the 0.25 tick."""
    import fetch_dukascopy as fd
    frames = []
    for f in sorted((CACHE / sym).glob("*_BID.bi5")):
        day = dt.date.fromisoformat(f.name[:10])
        if day < first or day > last or day > dt.date(2026, 11, 6):
            continue
        d = fd.decode(f.read_bytes(), day)
        if len(d):
            d = d[d.volume > 0]
            d["high"] = d[["open", "high", "close"]].max(axis=1); d["low"] = d[["open", "low", "close"]].min(axis=1)
            frames.append(d)
    m = pd.concat(frames, ignore_index=True).drop_duplicates("ts_event").sort_values("ts_event").reset_index(drop=True)
    for x in ("open", "high", "low", "close"):
        m[x] = (m[x] / TICK).round() * TICK
    return m


# ------------------------------------------------------------------ evaluation
def evaluate(M, idea, prm, through=0.25):
    tr = mn.run_orders(M.o, M.h, M.l, M.c, build(M, idea, prm), through)
    exd = M.et[tr["exit_i"].to_numpy(np.int64)].astype("datetime64[D]") if len(tr) else np.array([], "datetime64[D]")
    tr["xday"] = np.minimum(np.searchsorted(M.days64, exd), len(M.days64) - 1)
    tr["date"] = [str(x) for x in M.et[tr["fill_i"].to_numpy(np.int64)].astype("datetime64[D]")] if len(tr) else []
    daily = {}
    for col in ("pct_mnq", "pct_stress", "pct_low", "usd"):
        a = np.zeros(len(M.days64))
        np.add.at(a, tr["xday"].to_numpy(np.int64), tr[col].to_numpy(float))
        daily[col] = a
    return tr, daily


def period_row(M, tr, daily, s, e):
    dm = (M.days64 >= np.datetime64(s)) & (M.days64 < np.datetime64(e))
    td = M.days64[tr["xday"].to_numpy(np.int64)] if len(tr) else np.array([], "datetime64[D]")
    t = tr[(td >= np.datetime64(s)) & (td < np.datetime64(e))]
    yrs = dm.sum() / 252
    st = lc.trade_stats(t["R_net"].to_numpy())
    row = {"trades": st["trades"], "win": st["win"], "avg_R_net": st["avg_R"], "avg_R_gross": float(t.R.mean()) if len(t) else np.nan,
           "sharpe_mnq": lc.sharpe(daily["pct_mnq"][dm]), "sharpe_stress": lc.sharpe(daily["pct_stress"][dm]),
           "sharpe_low": lc.sharpe(daily["pct_low"][dm]), "usd": float(daily["usd"][dm].sum()),
           "usd_per_year": float(daily["usd"][dm].sum() / yrs) if yrs else np.nan,
           "dd_usd": lc._dd(daily["usd"][dm])}
    for nm, sd in (("buys", 1), ("sells", -1)):
        x = t[t.side == sd]
        row[f"{nm}_n"] = len(x); row[f"{nm}_usd"] = float(x.usd.sum())
    return row


def md(df, digits=3):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[cc].iloc[i]) for cc in cols) + " |" for i in range(len(df))])


def robust_within_mode(rows, idea):
    """robust score on p1 Sharpe at MNQ cost; neighbours on every setting except mode."""
    out = {}
    for mode in GRIDS[idea]["mode"]:
        sh = {ix[1:]: r["sharpe_mnq"] for ix, r in rows.items() if r["mode"] == mode}
        sc = lc.robust(sh)
        for ix, r in rows.items():
            if r["mode"] == mode:
                out[ix] = sc[ix[1:]]
    return out


def screen(M, idea, s, e, label, log=True):
    rows = {}
    for ix, prm in versions(idea):
        tr, daily = evaluate(M, idea, prm)
        rows[ix] = {"version": vname(prm), **prm, **period_row(M, tr, daily, s, e)}
    rb = robust_within_mode(rows, idea)
    for ix in rows:
        rows[ix]["robust"] = rb[ix]
    df = pd.DataFrame(list(rows.values()))
    pick = df.loc[df.robust.idxmax()]
    alive = pick.sharpe_mnq >= 0.3 and pick.trades >= 30
    verdict = (f"SURVIVES the p1 screen (pick {pick.version}: p1 Sharpe {pick.sharpe_mnq:.2f} at MNQ cost, "
               f"{int(pick.trades)} trades)" if alive else
               f"DEAD at the p1 screen (pick {pick.version}: p1 Sharpe {pick.sharpe_mnq:.2f} at MNQ cost, "
               f"{int(pick.trades)} trades; needs >= 0.3 and >= 30)")
    npos = int((df.sharpe_mnq > 0).sum())
    L = [f"# {idea}: first screen, minute data {label}", "",
         f"Generated {dt.date.today().isoformat()} by scripts/research_bots/bot_b/screen_minutes.py. Rules: DECLARATION.md, "
         "../COMMON_RULES.md. Nasdaq-100 CFD minutes (USATECHIDXUSD); MNQ cost 1.12 points a round trip, $2 a point, "
         "1 contract; Sharpe from daily % pnl; dd_usd = worst drop in dollars.", "",
         f"**Verdict: {verdict}.** Versions with positive p1 Sharpe at MNQ cost: {npos} of {len(df)}.", "",
         md(df[["version", "robust", "trades", "win", "avg_R_gross", "avg_R_net", "sharpe_mnq", "sharpe_low",
                "sharpe_stress", "usd", "usd_per_year", "dd_usd", "buys_n", "buys_usd", "sells_n", "sells_usd"]]
            .sort_values("robust", ascending=False), 3), ""]
    if log:
        with open(TRIALS, "a", newline="") as fh:
            w = csv.writer(fh)
            for v in df.version:
                w.writerow(["B", idea, v, f"minute {label} USATECHIDXUSD", dt.date.today().isoformat()])
    return "\n".join(L), df, alive


# ------------------------------------------------------------------ synthetic
def synthetic_minutes(n_days, seed, weekend_sd=0.01):
    """Random-walk 24h minutes with a random jump at every weekend reopen (so weekend gaps exist)."""
    m = lc.random_walk_bars(n_days, seed=seed, start="2014-01-06", session="24h")
    et = m.ts_event.dt.tz_convert(mn.NY)
    rng = np.random.default_rng(seed + 1000)
    newweek = (et.dt.day_of_week.to_numpy() == 0) & (et.dt.hour.to_numpy() == 0) & (et.dt.minute.to_numpy() == 0)
    jump = np.cumsum(np.where(newweek, rng.standard_normal(len(m)) * weekend_sd, 0.0))
    f = np.exp(jump) * 15000 / m.close.iloc[0]
    for x in ("open", "high", "low", "close"):
        m[x] = ((m[x] * f) / TICK).round() * TICK
    m["high"] = m[["open", "high", "close"]].max(axis=1); m["low"] = m[["open", "low", "close"]].min(axis=1)
    return m


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["p1", "synthetic"])
    ap.add_argument("ideas", nargs="*")
    a = ap.parse_args(argv)
    ideas = a.ideas or list(GRIDS)
    if a.cmd == "synthetic":
        parts = ["# Bot B minute ideas on RANDOM-WALK minutes (simulator check: no edge may appear)", ""]
        for name, seed in (("RW1", 41), ("RW2", 42)):
            M = mn.Minutes(synthetic_minutes(1500, seed))
            s, e = str(M.days64[0]), str(M.days64[-1] + np.timedelta64(1, "D"))
            for idea in ideas:
                text, df, alive = screen(M, idea, s, e, f"{name} (random walk)", log=False)
                parts += [f"## {name} {idea}: mean avg R gross {df.avg_R_gross.mean():+.4f} "
                          f"(min {df.avg_R_gross.min():+.4f}, max {df.avg_R_gross.max():+.4f}); "
                          f"versions with positive Sharpe at MNQ cost {int((df.sharpe_mnq > 0).sum())}/{len(df)}; "
                          f"mean Sharpe at 0.005% {df.sharpe_low.mean():+.3f}",
                          md(df[["version", "trades", "avg_R_gross", "avg_R_net", "sharpe_low", "sharpe_mnq"]]), ""]
                print(parts[-3], flush=True)
        (OUT / "synthetic_minute.md").write_text("\n".join(parts) + "\n")
        return
    from lab import guard
    with guard.unlock("final_test"):
        m = load_minutes("USATECHIDXUSD", dt.date(2012, 11, 1), dt.date(2021, 9, 30))
    M = mn.Minutes(m)
    print(f"loaded {len(m):,} bars, {len(M.days64)} regular-hours days {M.days64[0]}..{M.days64[-1]}", flush=True)
    for idea in ideas:
        text, df, alive = screen(M, idea, str(P1[0]), str(P1[1]), "p1 (Dec 2012 - Sep 2021)")
        (OUT / idea).mkdir(parents=True, exist_ok=True)
        (OUT / idea / "p1_screen.md").write_text(text + "\n")
        df.to_csv(OUT / idea / "p1_screen.csv", index=False)
        print(idea, text.split("\n")[4], flush=True)


if __name__ == "__main__":
    main()
