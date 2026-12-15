"""R3-S1 luck-test helpers: array version of the robust score, slot-shuffled base bars, per-shuffle statistics."""
import numpy as np

import lab_checks as lc


def robust_nd(a):
    """Own value averaged with the +/-1 neighbours on every axis (same as lab_checks.robust on a full grid)."""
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


def shuffled_base(b, rng, tick=0.25):
    """Round 7's slot shuffle on 15-minute base bars (slot = time of day in the session), whole span."""
    o, h, l, c = (b[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    o2, h2, l2, c2 = lc.slot_shuffle(o, h, l, c, b["sess"].to_numpy(), b["slot"].to_numpy(), 1, rng)
    o2, h2, l2, c2 = (np.round(x / tick) * tick for x in (o2, h2, l2, c2))
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    out = b.copy()
    out["o"], out["h"], out["l"], out["c"] = o2, h2, l2, c2
    return out


def shuffle_stats(g, dims, sizes, stat="p23_sh_real", min_trades=30):
    """Max of `stat` over all versions, over versions with >= min_trades p1 trades, and the p1 re-pick per idea."""
    out = {"max_all": float(g[stat].max()),
           "max_eligible": float(g.loc[g.p1_trades >= min_trades, stat].max())}
    rep = []
    for idea, d in g.groupby("idea", sort=False):
        d = d.sort_values(list(dims), kind="stable")
        rob = robust_nd(d["p1_sh_real"].to_numpy().reshape(sizes)).ravel()
        rob[d["p1_trades"].to_numpy() < min_trades] = -np.inf
        v = float(d[stat].to_numpy()[int(np.argmax(rob))])
        out[f"repick_{idea}"] = v
        rep.append(v)
    out["repick_max"] = float(max(rep))
    return out


def deflated_sharpe(sr_ann, n_days, n_trials, sr_ann_all_trials_sd, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014), as in scripts/two_breaks/round2/tb2.py: probability the true Sharpe > 0
    after picking the best of n_trials; also the annual Sharpe expected from luck alone."""
    import math
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sr_ann_all_trials_sd / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))
