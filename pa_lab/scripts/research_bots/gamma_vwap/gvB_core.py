"""Gamma study, tester gvB: gamma / VIX / stand-in regimes known before the open, and rules C, D, E.
Declaration: results/research_bots/gamma_vwap/DECLARATION.md (with the gvB addendum). D and E are the lab's tested code."""
import io
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
if str(HERE.parent / "intraday11") not in sys.path:
    sys.path.insert(0, str(HERE.parent / "intraday11"))
import i11b_core as K  # noqa: E402
import i11b_rules as R  # noqa: E402
import r5m_intraday as NI  # noqa: E402

T2, lc = K.T2, K.lc
OUT = LAB / "results" / "research_bots" / "gamma_vwap"
SCR = Path(os.environ.get("GVB_SCR", "/tmp/claude-0/s/721108676186/scratchpad/gvB"))
LOOK = 251                                # a rank compares a value with the 251 before it
REGIMES = ("sign", "half", "quarter")     # written order (neighbours)
RULES = ("C", "D", "E")
PARTS = ("VIX", "VIX/VIX3M", "VIX-RV20", "SPX/SMA20")
CUT = "2026-01-01"


# ------------------------------------------------------------------ daily inputs (nothing from 2026 on is parsed)
def read_daily(path, cols):
    """{col: array} and day ordinals of a daily csv; lines dated 2026 or later are dropped before parsing."""
    with open(path) as f:
        head = f.readline()
        rows = [x for x in f if x[:10] < CUT]
    df = pd.read_csv(io.StringIO(head + "".join(rows)))
    df = df.dropna(subset=cols)
    day = np.array([x.toordinal() for x in pd.to_datetime(df["date"]).dt.date], np.int64)
    assert (np.diff(day) > 0).all()
    return day, {c: df[c].to_numpy(float) for c in cols}


def pct_rank(x, n=LOOK):
    """ta.percentrank(x, n) / 100: share of the n values before this one that are at or below it."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    if len(x) > n:
        w = np.lib.stride_tricks.sliding_window_view(x, n + 1)
        bad = ~np.isfinite(w).all(axis=1)
        out[n:] = np.where(bad, np.nan, (w[:, :-1] <= w[:, -1:]).mean(axis=1))
    return out


def before(days, src_day, x, max_age=5):
    """Value of the last row dated BEFORE each day; nan if none or older than max_age calendar days."""
    days = np.asarray(days, np.int64)
    i = np.searchsorted(src_day, days, side="left") - 1
    ok = (i >= 0) & (days - src_day[np.maximum(i, 0)] <= max_age)
    return np.where(ok, np.asarray(x, float)[np.maximum(i, 0)], np.nan)


def gamma_series():
    day, c = read_daily(LAB / "data" / "gamma" / "sqzme_dix_gex.csv", ["gex"])
    return day, c["gex"]


def part_ranks():
    """(day, {input: 252-day rank}) on the S&P's own days, raw direction (high value = high rank), value of that day's close."""
    y = LAB / "data" / "yahoo"
    dv, v = read_daily(y / "^VIX.csv", ["close"])
    d3, v3 = read_daily(y / "^VIX3M.csv", ["close"])
    ds, s = read_daily(y / "^GSPC.csv", ["close"])
    day = np.intersect1d(np.intersect1d(dv, d3), ds)
    vix, vix3 = v["close"][np.searchsorted(dv, day)], v3["close"][np.searchsorted(d3, day)]
    c = pd.Series(s["close"])
    rv = (np.log(c / c.shift(1)).rolling(20).std(ddof=1) * np.sqrt(252) * 100).to_numpy()[np.searchsorted(ds, day)]
    ma = (c / c.rolling(20).mean()).to_numpy()[np.searchsorted(ds, day)]
    raw = {"VIX": vix, "VIX/VIX3M": vix / vix3, "VIX-RV20": vix - rv, "SPX/SMA20": ma}
    return day, {k: pct_rank(x) for k, x in raw.items()}


# ------------------------------------------------------------------ labels: +1 gas, -1 opposite, 0 neither, nan unknown
def gamma_labels(days, src=None):
    gd, g = gamma_series() if src is None else src
    v, r = before(days, gd, g), before(days, gd, pct_rank(g))
    ok = np.isfinite(v)
    rk = np.isfinite(r)
    return {"gex": v, "rank": r,
            "sign": np.where(ok, np.where(v < 0, 1.0, np.where(v > 0, -1.0, 0.0)), np.nan),
            "half": np.where(rk, np.where(r < 0.5, 1.0, -1.0), np.nan),
            "quarter": np.where(rk, np.where(r < 0.25, 1.0, np.where(r >= 0.75, -1.0, 0.0)), np.nan)}


def p1_mask(days):
    _, a, b = K.bounds()[1]
    return (days >= a) & (days < b)


def share_cut(score, flag, m):
    """Cut so that `score >= cut` flags (as nearly as ties allow) the share of masked days that `flag` does."""
    k = m & np.isfinite(score) & np.isfinite(flag)
    s = np.sort(score[k])[::-1]
    n = int(round((flag[k] == 1).sum()))
    return float((s[n - 1] + s[min(n, len(s) - 1)]) / 2) if n else np.inf


def score_labels(score, cuts, low_quarter=None):
    """Labels from a score where high = gas. Opposite = the rest, or for the quarter the score's own lowest quarter."""
    ok = np.isfinite(score)
    out = {}
    for r in REGIMES:
        gas = score >= cuts[r]
        opp = ~gas if r != "quarter" else score < (0.25 if low_quarter is None else low_quarter)
        out[r] = np.where(ok, np.where(gas, 1.0, np.where(opp, -1.0, 0.0)), np.nan)
    return out


def bal_acc(pred, true):
    k = np.isfinite(pred) & np.isfinite(true)
    p, t = pred[k] == 1, true[k] == 1
    hit, rej = p[t].mean(), (~p[~t]).mean()
    return {"n": int(k.sum()), "balanced": (hit + rej) / 2, "agree": float((p == t).mean()), "hit": float(hit),
            "reject": float(rej), "flagged": float(p.mean()), "true": float(t.mean()),
            "right_when_flagged": float(t[p].mean()) if p.any() else np.nan}


# ------------------------------------------------------------------ markets
def load_mk(mk):
    """(extended grid, half flags) of NQ (the i11b cache) or ES, built the same way; read inside the logged unlock."""
    if mk == "NQ":
        return K.load()
    from lab.guard import unlock
    f = SCR / f"ext_half_{mk}.npz"
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            e = {k: z[k] for k in z.files}
    else:
        import r5m_data
        m = r5m_data.load_minutes(T2.MK[mk]["sym"])
        full = T2.r5_days(mk)
        hd = np.setdiff1d(K.half_days(), full)
        loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(T2.NY).dt.tz_localize(None).to_numpy()
        dy = loc.astype("datetime64[D]")
        k = ((loc - dy) // np.timedelta64(1, "m")).astype(np.int64) - 570
        o = dy.astype(np.int64) + 719163
        sel = (k >= 0) & (k < 210) & np.isin(o, hd)
        cnt = pd.Series(k[sel]).groupby(o[sel]).agg(["size", "min", "max"])
        good = cnt.index[(cnt["size"] >= 195) & (cnt["min"] == 0) & (cnt["max"] >= 205)].to_numpy(np.int64)
        days = np.sort(np.r_[full, good])
        e = T2.build_ext(m, days)
        e["half"] = np.isin(days, good)
        SCR.mkdir(parents=True, exist_ok=True)
        np.savez(f, **e)
    keep = e["days"] <= T2.LAST_DAY
    e = {k: v[keep] for k, v in e.items()}
    return e, e.pop("half")


def as_market(tr, mk):
    """Put a trade frame on market mk's dollars and costs."""
    if mk == "NQ" or len(tr) == 0:
        return tr
    q = T2.MK[mk]
    return tr.assign(mkt=mk, upt=q["upt"], cpt=q["main"], ref=tr["entry"] * q["upt"] * tr["qty"])


def prev_session(days):
    """True where the listed day before is the exchange's previous session."""
    import r7t3_cal as cal
    ses = cal.nyse_days("2012-06-01", "2025-12-31").astype(np.int64) + 719163
    i = np.searchsorted(ses, days) - 1
    return np.r_[False, days[:-1] == ses[i[1:]]]


if str(HERE.parent / "round7" / "t3") not in sys.path:
    sys.path.insert(0, str(HERE.parent / "round7" / "t3"))


# ------------------------------------------------------------------ the three rules, unsplit
def rule_c(D, prev_ok):
    """Last half hour: 15:30 price against yesterday's close, filled at the 15:30 open, out at the 15:59 close."""
    pc = np.r_[np.nan, D.C[:-1]]
    with np.errstate(invalid="ignore"):
        s = np.sign(D.c[:, 359] - pc)
    ok = np.isfinite(s) & (s != 0) & ~D.half & ~D.gap & prev_ok
    i = np.flatnonzero(ok)
    return T2.frame(day=D.days[i], side=s[i], entry=D.o[i, 360], exit=D.c[i, 389], ebar=360, xbar=389)


def rule_d(e, half, next_open=False):
    """Testing page #7: band 1.5, 20 days, stop judged at the checks; full days only. next_open: fills one minute later."""
    g = T2.rth_grid({k: e[k][~half] for k in ("days", "o", "h", "l", "c", "v")})
    z = NI.noise_trades(g, NI.noise_sigma(g, 20), 1.5, "check")
    en, ex = z["entry"].to_numpy().copy(), z["exit"].to_numpy().copy()
    if next_open:
        i = np.searchsorted(g.days, z["day"].to_numpy())
        eb, xb = z["ebar"].to_numpy(), z["xbar"].to_numpy()
        en = g.o[i, eb + 1]
        ex = np.where(xb < 389, g.o[i, np.minimum(xb + 1, 389)], ex)
    return T2.frame(day=z["day"], side=z["side"], entry=en, exit=ex, ebar=z["ebar"], xbar=z["xbar"])


def rule_e(D):
    """Testing page #71, the lab's pick."""
    return R.i24(D, 0.5, 5.0)


def unsplit(e, half, mk="NQ", prev_ok=None):
    D = K.Data(e, half)
    prev_ok = prev_session(D.days) if prev_ok is None else prev_ok
    t = {"C": rule_c(D, prev_ok), "D": rule_d(e, half), "E": rule_e(D)}
    return D, {k: as_market(x, mk) for k, x in t.items()}


def keep_days(tr, days, flag):
    """Trades of the days where flag is True."""
    return tr[np.asarray(flag, bool)[np.searchsorted(days, tr["day"].to_numpy())]].reset_index(drop=True)


# ------------------------------------------------------------------ label shuffles
def block_shuffle(x, rng, block=20):
    """Labels cut in blocks of `block` days from a random start (wrapping round), blocks put in random order."""
    n = len(x)
    y = np.roll(x, -int(rng.integers(n)))
    st = np.arange(0, n, block)
    return np.concatenate([y[s:s + block] for s in rng.permutation(st)])


def random_days(x, year, rng):
    """The same number of True days in every calendar year, at random places."""
    out = np.zeros(len(x), bool)
    for y in np.unique(year):
        i = np.flatnonzero(year == y)
        out[rng.permutation(i)[:int(x[i].sum())]] = True
    return out


# ------------------------------------------------------------------ the stand-in picked by gvB_proxy.py (p1 only)
STANDIN = "VIX + SPX/SMA20"
STANDIN_CUTS = {"sign": 0.910, "half": 0.456, "quarter": 0.700}       # score >= cut = gas (rounded; same labels as the exact cuts)
STANDIN_LOW = 0.276                                                    # score < this = the quarter version's brake days


def standin_labels(days):
    """The stand-in's labels for each day, from closes dated before it. Score = mean of VIX's rank and 1 - rank of S&P / SMA20."""
    sd, pr = part_ranks()
    x = (before(days, sd, pr["VIX"]) + 1 - before(days, sd, pr["SPX/SMA20"])) / 2
    return {"score": x, **score_labels(x, STANDIN_CUTS, STANDIN_LOW)}


def vix_labels(days, gamma_sign):
    """Control 3: VIX's own 252-day rank, same shares as the gamma split (sign: the p1 share of days with GEX < 0)."""
    sd, pr = part_ranks()
    r = before(days, sd, pr["VIX"])
    cut = share_cut(r, gamma_sign, p1_mask(days))
    return {"rank": r, **score_labels(r, {"sign": cut, "half": 0.5, "quarter": 0.75}, 0.25)}
