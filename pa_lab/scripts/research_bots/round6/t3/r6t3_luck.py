"""R6-T3 luck tests: slot shuffle (lab_checks.slot_shuffle algorithm, also returning which bar each move came from so
volume moves with its bar), robust neighbour score, deflated Sharpe, random-entry placebo."""
import math

import numpy as np


def slot_shuffle_idx(o, h, l, c, day, k, start_index, rng):
    """Same as lab_checks.slot_shuffle (same random draws), plus the source index of each bar's moves."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    day, k = np.asarray(day), np.asarray(k)
    n, n1 = len(c), int(start_index)
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    order = n1 + np.argsort(k[n1:], kind="stable")
    ks = k[order]
    starts = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    szs = np.diff(np.r_[starts, len(ks)])
    grp = np.repeat(np.arange(len(starts)), szs)
    pick = starts[grp] + (rng.random(len(ks)) * szs[grp]).astype(np.int64)
    idx = np.arange(n)
    idx[order] = order[pick]
    newday = np.r_[True, day[1:] != day[:-1]]
    gg = g[idx].copy()
    first = np.flatnonzero(newday[n1:]) + n1
    gg[first] = g[first]
    seg = np.arange(n1, n)
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[n1 - 1]) + np.cumsum(gg[seg] + cc[idx[seg]])
    logo = logc - cc[idx[seg]]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc)
    h2[seg] = np.exp(logo + hh[idx[seg]]); l2[seg] = np.exp(logo + ll[idx[seg]])
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    return (o2, h2, l2, c2), idx


def shuffled_base(b, rng, tick=0.25):
    """Slot-shuffled 5-minute base bars over the whole span (slot = 5-minute time of day); volume follows its bar."""
    o, h, l, c = (b[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    (o2, h2, l2, c2), idx = slot_shuffle_idx(o, h, l, c, b["sess"].to_numpy(), b["slot"].to_numpy(), 1, rng)
    o2, h2, l2, c2 = (np.round(x / tick) * tick for x in (o2, h2, l2, c2))
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    out = b.copy()
    out["o"], out["h"], out["l"], out["c"] = o2, h2, l2, c2
    out["v"] = b["v"].to_numpy()[idx]
    return out


def robust_nd(a):
    """Own value averaged with the +/-1 neighbours on every axis."""
    a = np.asarray(a, float)
    s = a.copy()
    n = np.ones(a.shape)
    for ax in range(a.ndim):
        if a.shape[ax] < 2:
            continue
        lo = [slice(None)] * a.ndim; hi = [slice(None)] * a.ndim
        lo[ax] = slice(0, -1); hi[ax] = slice(1, None)
        s[tuple(lo)] += a[tuple(hi)]; n[tuple(lo)] += 1
        s[tuple(hi)] += a[tuple(lo)]; n[tuple(hi)] += 1
    return s / n


def pick(d, shape, min_trades=30, col="p1_sh", tcol="p1_trades"):
    """Row position (in declared grid order) of the robust p1 pick, and the robust scores."""
    rob = robust_nd(d[col].to_numpy().reshape(shape)).ravel()
    elig = d[tcol].to_numpy() >= min_trades
    r2 = np.where(elig, rob, -np.inf)
    return int(np.argmax(r2)), rob


def deflated_sharpe(sr_ann, n_days, n_trials, sr_ann_all_trials_sd, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014): probability the true Sharpe > 0 after picking the best of n_trials."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sr_ann_all_trials_sd / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))
