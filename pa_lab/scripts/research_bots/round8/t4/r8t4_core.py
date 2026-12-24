"""R8-T4 engine pieces (results/research_bots/round8/t4/*/DECLARATION.md).

- Daily: a day table (dates, dn day numbers, o = first price after the previous close, h/l over the whole window since
  the previous close, c = close, atr = ATR14 complete at each close).
- hold_trades: close-to-close holds of H days with an optional ATR stop (round-7 r7t3_engine.daily_walk: stop on a
  touch or at the open if gapped; the last close before a > 5-day data gap closes the trade), one position at a time.
- i16_side: idea-16 directions from the 2-year yield surprise (family A) or the Ma-Zhang "bad news" day (family B).
- i18_trades: idea-18 settlement-open fade on minute bars (round-7 Mkt + exit_walk).
- draw_dates: placebo dates with the same count per calendar year.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
R7 = LAB / "scripts" / "research_bots" / "round7" / "t3"
D2 = LAB / "scripts" / "research_bots" / "round3" / "d2_flows"
for p in (HERE, R7, D2, LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import d2lib  # noqa: E402
import r7t3_engine as E7  # noqa: E402
import r7t3_ideas as I7  # noqa: E402


class Daily:
    def __init__(self, dates, o, h, l, c, atr=None, dn=None):
        self.dates = np.asarray(dates, "datetime64[D]")
        self.dn = self.dates.astype(np.int64) if dn is None else np.asarray(dn, np.int64)
        self.o, self.h, self.l, self.c = (np.asarray(x, float).copy() for x in (o, h, l, c))
        self.atr = d2lib.atr(self.h, self.l, self.c, 14) if atr is None else np.asarray(atr, float)

    @classmethod
    def from_mkt(cls, k):
        """Round-7 Mkt (NQ/ES): RTH closes; o/h/l from the previous 16:00 close (overnight included)."""
        return cls(k.dates, k.xO, k.xH, k.xL, k.dC, atr=k.atr, dn=k.dn)

    def __len__(self):
        return len(self.dates)


def hold_trades(D, a, side, H, stop_mult, ep=None, ph=None, pl=None):
    """Enter at the close of day a (or at price ep), exit at the close of a + H, optional stop = ep -/+ stop_mult x
    ATR14(a). Entries while a trade is open, or whose exit day is past the data, are dropped.
    ph/pl (with ep): high / low of day a AFTER the entry bar, so a stop can fill on the entry day.
    Returns (trades frame, gross daily % pnl marked at each close)."""
    a = np.asarray(a, np.int64); side = np.asarray(side, np.int64)
    n = len(D)
    order = np.argsort(a, kind="stable")
    a, side = a[order], side[order]
    ep_all = D.c[a] if ep is None else np.asarray(ep, float)[order]
    keep = []
    last_exit = -1
    for j in range(len(a)):
        if side[j] == 0 or a[j] + H > n - 1 or a[j] <= last_exit:
            continue
        keep.append(j)
        last_exit = a[j] + H                          # stops can only shorten; the next FOMC is weeks away anyway
    keep = np.array(keep, np.int64)
    if len(keep) == 0:
        return I7.empty_trades(), np.zeros(n)
    a, side, ep_ = a[keep], side[keep], ep_all[keep]
    ph_ = np.full(len(a), np.nan) if ph is None else np.asarray(ph, float)[order][keep]
    pl_ = np.full(len(a), np.nan) if pl is None else np.asarray(pl, float)[order][keep]
    b = a + H
    if stop_mult is None or not np.isfinite(stop_mult):
        S = np.full(len(a), np.nan)
    else:
        S = ep_ - side * stop_mult * D.atr[a]
    nanv = np.full(len(a), np.nan)
    xi, xp, how, pnl = E7.daily_walk(D.o, D.h, D.l, D.c, D.dn, a, b, side, S, ep_, ph_, pl_)
    # exits that stop at a hole leave later trades valid; recompute one-position-at-a-time with real exits
    tr = pd.DataFrame({"dE": a, "dX": xi, "ep": ep_, "xp": xp, "side": side, "etype": np.zeros(len(a)),
                       "how": how, "hold": ((D.dn[xi] - D.dn[a]) * 1440).astype(float),
                       "gE": np.zeros(len(a)), "gX": np.zeros(len(a))})
    return tr, pnl


def i16_side(fam, prm, s, z, esm):
    """Directions per event: A = sign against the yield surprise (z <= -T long; z >= T short if on), B = long when
    the S&P fell 13:55 -> close and the 2-year yield fell."""
    s, z, esm = (np.asarray(x, float) for x in (s, z, esm))
    out = np.zeros(len(z), np.int64)
    if fam == "A":
        T = prm["T"]
        lo = np.isfinite(z) & (z < 0) & (z <= -T)
        hi = np.isfinite(z) & (z > 0) & (z >= T)
        out[lo] = 1
        if prm.get("short") == "on":
            out[hi] = -1
        return out
    ok = np.isfinite(s) & np.isfinite(esm) & (s < 0) & (esm < 0)
    out[ok] = 1
    return out


def i18_trades(k, days, prm, touch=False):
    """Fade the settlement-open move on days (day indices of the round-7 Mkt k): signal open5 = price(09:35) / RTH open
    - 1, or overnight = RTH open / previous close - 1; enter against it at price(entry) (09:35 or 10:00); exit at
    price(15:55); stop none or 1 x ATR14 of the prior completed day."""
    d = np.asarray(days, np.int64)
    d = d[(d > 0) & ~k.half[d]]
    rth_o = k.o[k.rth_first[d]]
    p935, i935 = k.price_before(d, 935)
    if prm["sig"] == "open5":
        sig = p935 / rth_o - 1
    else:
        sig = rth_o / k.dC[d - 1] - 1
    pE, iE = k.price_before(d, prm["entry"])
    ix = k.before(d, 1555)
    ok = (iE >= 0) & (i935 >= 0) & (ix > iE) & np.isfinite(sig) & (sig != 0) & (k.rth_first[d] <= iE)
    side = -np.sign(sig)
    at = k.atr_prev[d]
    S = np.where(prm["stop"] == "none", np.nan, pE - side * at)
    ok &= (prm["stop"] == "none") | np.isfinite(at)
    sel = np.flatnonzero(ok)
    return I7.minute_trades(k, d[sel], iE[sel], pE[sel], side[sel], S[sel], np.full(len(sel), np.nan), ix[sel], 0,
                            touch=touch)


def draw_dates(rng, pool_dates, counts):
    """Random dates from the pool, counts[year] per calendar year, without replacement."""
    pool_dates = np.asarray(pool_dates, "datetime64[D]")
    py = pool_dates.astype("datetime64[Y]").astype(int) + 1970
    out = []
    for y, c in counts.items():
        cand = pool_dates[py == y]
        if len(cand) == 0 or c == 0:
            continue
        out.append(rng.choice(cand, size=min(c, len(cand)), replace=False))
    return np.sort(np.concatenate(out)) if out else np.zeros(0, "datetime64[D]")


def year_counts(dates):
    y = np.asarray(dates, "datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    return pd.Series(y).value_counts().to_dict()


def day_index(dates_table, days):
    """Indices into dates_table of the days present in it."""
    days = np.asarray(days, "datetime64[D]")
    i = np.minimum(np.searchsorted(dates_table, days), len(dates_table) - 1)
    return np.unique(i[dates_table[i] == days])
