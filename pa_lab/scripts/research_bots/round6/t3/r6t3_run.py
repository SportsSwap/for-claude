"""R6-T3 runs: data -> every declared version -> p1 picks -> reports, luck tests.

    cd pa_lab; LAB_UNLOCK=final_test NUMBA_NUM_THREADS=2 .venv/bin/python -I \
        scripts/research_bots/round6/t3/r6t3_run.py <command> [args]

commands: base | grid SYM | rwgrid | shuffle N SEED | report | trials
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "two_breaks" / "round2", LAB / "scripts" / "research_bots" / "bot_a",
          LAB / "scripts" / "research_bots" / "round5" / "mnq"):
    sys.path.insert(0, str(p))
import r6t3_bars as B    # noqa: E402
import r6t3_ideas as D   # noqa: E402
import r6t3_luck as L    # noqa: E402
import r6t3_sim as M     # noqa: E402

OUT = LAB / "results" / "research_bots" / "round6" / "t3"
CACHE = Path(os.environ.get("R6T3_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r6t3"))
LAST_DAY = dt.date(2025, 12, 31)
SYMS = {"NQ": ("USATECHIDXUSD", "^NDX", "^VXN", 1.12, 2.0, "MNQ"), "ES": ("USA500IDXUSD", "^GSPC", "^VIX", 0.75, 5.0, "MES")}
PERIODS = [("p1", dt.date(2012, 12, 1), dt.date(2021, 10, 1)), ("p2", dt.date(2021, 10, 1), dt.date(2024, 8, 1)),
           ("p3", dt.date(2024, 8, 1), dt.date(2026, 1, 1))]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ data
def load_base(sym):
    f = CACHE / f"base5_{sym}.parquet"
    if f.exists():
        b = pd.read_parquet(f)
    else:
        import r5m_data
        m = r5m_data.load_minutes(SYMS[sym][0])              # cut at 1 Jan 2026 00:00 NY inside the logged unlock
        b = B.base_bars(m)
        CACHE.mkdir(parents=True, exist_ok=True)
        b.to_parquet(f)
    b = b[b.sess <= LAST_DAY.toordinal()].reset_index(drop=True)
    return b


def yahoo(t):
    import r5m_data
    return r5m_data.load_yahoo(t)


def periods_of(sess_dates):
    per = np.full(len(sess_dates), -1, np.int64)
    for i, (_, s, e) in enumerate(PERIODS):
        per[(sess_dates >= s.toordinal()) & (sess_dates < e.toordinal())] = i
    return per


def market(sym, base=None):
    base = load_base(sym) if base is None else base
    return D.Market(base, yahoo(SYMS[sym][1]), yahoo(SYMS[sym][2])), base


def sess_dates(mk):
    return mk.st["sess"].to_numpy()


# ------------------------------------------------------------------ grids
def cmd_grid(sym):
    t0 = time.time()
    mk, base = market(sym)
    log(sym, "base bars", len(base), B.to_date(base.sess.iloc[0]), B.to_date(base.sess.iloc[-1]),
        f"market built {time.time() - t0:.0f}s")
    per = periods_of(sess_dates(mk))
    g = mk.run_all(per, SYMS[sym][3], full=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    g.to_parquet(CACHE / f"grid_{sym}.parquet")
    log("saved", len(g), f"{time.time() - t0:.0f}s")


def rw_inputs():
    import lab_checks as lc
    f = CACHE / "base5_RW.parquet"
    if f.exists():
        base = pd.read_parquet(f)
    else:
        m = lc.random_walk_bars(3420, seed=23, start="2012-12-03", session="24h", price0=3000.0)
        base = B.base_bars(m)
        base = base[base.sess <= LAST_DAY.toordinal()].reset_index(drop=True)
        base.to_parquet(f)
    days = pd.bdate_range("2012-01-02", "2025-12-31")
    rng = np.random.default_rng(3)
    vol = pd.DataFrame({"date": days, "close": 20 * np.exp(np.cumsum(rng.normal(0, 0.05, len(days))) * 0.3)})
    y = pd.DataFrame({"date": pd.to_datetime([]), "close": np.array([], float)})
    return base, y, vol


def cmd_rwgrid():
    base, y, vol = rw_inputs()
    mk = D.Market(base, y, vol)
    per = periods_of(sess_dates(mk))
    g = mk.run_all(per, 1.12, full=True)
    g.to_parquet(CACHE / "grid_RW.parquet")
    log("saved RW", len(g))


# ------------------------------------------------------------------ picks
def picks(g, min_trades=30):
    rows, counts = [], []
    for idea in D.IDEAS:
        d = g[g.idea == idea].reset_index(drop=True)
        k, rob = L.pick(d, D.sizes(idea), min_trades)
        r = d.iloc[k].copy()
        r["robust_p1"] = rob[k]
        rows.append(r)
        counts.append({"idea": idea, "versions": len(d), "p1_positive": int((d.p1_sum > 0).sum()),
                       "p2_positive": int((d.p2_sum > 0).sum()), "p3_positive": int((d.p3_sum > 0).sum()),
                       "all_three_positive": int(((d.p1_sum > 0) & (d.p2_sum > 0) & (d.p3_sum > 0)).sum()),
                       "p1_sh>=0.3": int((d.p1_sh >= 0.3).sum()), "median_p1_sh": float(d.p1_sh.median()),
                       "best_p1_sh": float(d.p1_sh.max()), "median_p23_sh": float(d.p23_sh.median())})
    return pd.DataFrame(rows).reset_index(drop=True), pd.DataFrame(counts)


# ------------------------------------------------------------------ shuffle null
def cmd_shuffle(n, seed, sym="NQ"):
    base0 = load_base(sym)
    y, vol = yahoo(SYMS[sym][1]), yahoo(SYMS[sym][2])
    f = CACHE / f"shuffle_{sym}_{seed}.csv"
    done = len(pd.read_csv(f)) if f.exists() else 0
    for i in range(done, n):
        t0 = time.time()
        rng = np.random.default_rng([seed, i])
        mk = D.Market(L.shuffled_base(base0, rng), y, vol)
        per = periods_of(sess_dates(mk))
        g = mk.run_all(per, SYMS[sym][3])
        row = {"seed": seed, "i": i, "max_all": float(g.p23_sh.max()),
               "max_eligible": float(g.loc[g.p1_trades >= 30, "p23_sh"].max())}
        pk, _ = picks(g)
        for _, r in pk.iterrows():
            row[f"repick_{r.idea}"] = float(r.p23_sh)
            row[f"max_{r.idea}"] = float(g.loc[g.idea == r.idea, "p23_sh"].max())
        row["repick_max"] = max(row[f"repick_{x}"] for x in D.IDEAS)
        pd.DataFrame([row]).to_csv(f, mode="a", header=not f.exists(), index=False)
        log(f"shuffle {i + 1}/{n} ({time.time() - t0:.0f}s) max_all {row['max_all']:.2f} repick_max {row['repick_max']:.2f}")


def shuffle_sims(sym="NQ"):
    fs = sorted(CACHE.glob(f"shuffle_{sym}_*.csv"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else None


# ------------------------------------------------------------------ trials log
def cmd_trials():
    import csv
    import io
    f = LAB / "results" / "research_bots" / "TRIALS.csv"
    if (pd.read_csv(f, usecols=["bot"]).bot == "R6-T3").any():
        raise SystemExit("R6-T3 rows already in TRIALS.csv")
    g = pd.read_parquet(CACHE / "grid_NQ.parquet")
    buf = io.StringIO()
    w = csv.writer(buf)
    win = "USATECHIDXUSD Dec 2012 - 31 Dec 2025, pick on p1 only; same version also on USA500IDXUSD"
    today = dt.date.today().isoformat()
    for r in g.itertuples(index=False):
        w.writerow(["R6-T3", r.idea, r.version, win, today])
    extra = json.load(open(CACHE / "extra_versions.json")) if (CACHE / "extra_versions.json").exists() else []
    for idea, v in extra:
        w.writerow(["R6-T3", idea, v, win + " (reported only, not picked)", today])
    with open(f, "a", newline="") as fh:
        fh.write(buf.getvalue())
    log("logged", len(g) + len(extra), "versions")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "base":
        for s in SYMS:
            b = load_base(s); log(s, len(b))
    elif cmd == "grid":
        cmd_grid(sys.argv[2])
    elif cmd == "rwgrid":
        cmd_rwgrid()
    elif cmd == "shuffle":
        cmd_shuffle(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "report":
        import r6t3_report
        r6t3_report.main()
    elif cmd == "trials":
        cmd_trials()
    else:
        raise SystemExit(__doc__)
