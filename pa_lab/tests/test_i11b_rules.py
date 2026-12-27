"""Intraday 11, tester i11b (I22, I09, I21, I24): hand cases for the fills, the rules, no look-ahead, session end."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "intraday11"))
import i11b_core as K  # noqa: E402
import i11b_rules as R  # noqa: E402

D0 = dt.date(2015, 1, 5).toordinal()


def weekdays(n, start=D0):
    out, x = [], start
    while len(out) < n:
        if dt.date.fromordinal(x).weekday() < 5:
            out.append(x)
        x += 1
    return np.array(out, np.int64)


def walk(n=60, seed=0, sig=0.0004, half=()):
    """Synthetic extended grid (18:00-15:59) with continuous random minutes."""
    rng = np.random.default_rng(seed)
    st = rng.normal(0, sig, n * K.EXT)
    c = 10000 * np.exp(np.cumsum(st)); o = np.r_[10000, c[:-1]]
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, sig / 3, len(c))))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, sig / 3, len(c))))
    e = {"days": weekdays(n), "present": np.ones((n, K.EXT), bool), "v": np.ones((n, K.EXT))}
    for k, x in zip("ohlc", (o, h, l, c)):
        e[k] = x.reshape(n, K.EXT).copy()
    hd = np.zeros(n, bool); hd[list(half)] = True
    return e, hd


def one(o, h, l, c, side, stop=np.nan, tgt=np.nan, ebar=0, xend=None, way=0, thru=0.0, trail=0.0, atr=None):
    a = [np.array([x], float) for x in (o, h, l, c)]
    n = a[0].shape[1]
    t = K.simulate(*a, np.array([side]), np.array([ebar]), np.array([stop], float), np.array([tgt], float),
                   np.array([n - 1 if xend is None else xend]), way=way, thru=thru, trail=trail,
                   atr5=np.full((1, 78), 1.0) if atr is None else atr)
    return t["exit"][0], t["xbar"][0], t["xt"][0]


# ------------------------------------------------------------------ fills
def test_stop_touch_and_gap():
    assert one([10, 10], [10, 10], [10, 9], [10, 9.5], 1, stop=9)[:2] == (9, 1)
    assert one([10, 8], [10, 8], [10, 7], [10, 7.5], 1, stop=9)[:2] == (8, 1)
    assert one([10, 12], [10, 12], [10, 11], [10, 11], -1, stop=11)[:2] == (12, 1)


def test_target_through_vs_touch():
    bars = ([10, 10], [10, 11], [10, 10], [10, 10.5])
    assert one(*bars, 1, tgt=11, way=0) == (10.5, 1, 1)               # only touched: strict does not fill, out at close
    assert one(*bars, 1, tgt=11, way=1) == (11, 1, 0)
    assert one([10, 10], [10, 11.2], [10, 10], [10, 10.5], 1, tgt=11, way=0) == (11, 1, 0)
    assert one([10, 10], [10, 11.2], [10, 10], [10, 10.5], 1, tgt=11, way=0, thru=0.25) == (10.5, 1, 1)


def test_both_in_one_bar():
    # open nearer the high: O-H-L-C -> target first the TradingView way, stop first the strict way
    b = ([10], [10.6], [8.5], [9])
    assert one(*b, 1, stop=9, tgt=10.5, way=0)[0] == 9
    assert one(*b, 1, stop=9, tgt=10.5, way=1)[0] == 10.5
    # open nearer the low: low first -> stop
    b = ([10], [12], [9], [11])
    assert one(*b, 1, stop=9.2, tgt=11, way=1)[0] == 9.2
    # short, open nearer the high -> high first -> stop
    assert one([10], [10.5], [8], [9], -1, stop=10.4, tgt=8.5, way=1)[0] == 10.4
    assert one([10], [12], [9.4], [9.9], -1, stop=11, tgt=9.5, way=1)[0] == 9.5


def test_time_exit_at_close_of_last_bar():
    assert one([10, 11, 12], [10, 11, 12], [10, 11, 12], [10, 11, 12], 1, xend=1) == (11, 1, 1)


def test_trail_moves_only_at_five_minute_closes_and_only_tightens():
    # best high 20 in minute 1, trail 2 x ATR 1 = 18, live only from minute 5
    o = [10, 15, 17, 17, 17, 17, 17.5]; h = [10, 20, 17, 17, 17, 17.9, 17.5]
    l = [10, 15, 17, 17, 17, 17, 17]; c = [10, 17, 17, 17, 17, 17, 17]
    assert one(o, h, l, c, 1, stop=5, trail=2.0)[:2] == (17, 5)        # opens at 17, below 18: filled at the open
    # an ATR jump later may not loosen the stop
    n = 12
    o = np.r_[10.0, np.full(n - 1, 19)]; h = np.r_[20.0, np.full(n - 1, 19)]
    l = np.r_[10.0, np.full(9, 19), 17.5, 17.5]; c = np.full(n, 19.0)
    a = np.full((1, 78), 1.0); a[0, 1:] = 5.0
    assert one(o, h, l, c, 1, stop=5, trail=2.0, atr=a)[:2] == (18, 10)


# ------------------------------------------------------------------ data
def test_daily_features_use_prior_days_and_half_day_close():
    e, hd = walk(40, 1, half=(10,))
    D = K.Data(e, hd)
    assert D.end[10] == 209 and D.end[11] == 389
    assert D.C[10] == D.c[10, 209] and D.H[10] == D.h[10, :210].max()
    r = np.diff(np.log(D.C))
    assert np.isclose(D.sig20[30], r[9:29].std(ddof=1))
    oc = D.C / D.O - 1
    D2 = K.Data(*walk(300, 2))
    oc = D2.C / D2.O - 1
    assert np.isnan(D2.oc_sd[119]) and np.isclose(D2.oc_sd[120], oc[:120].std(ddof=1))
    assert np.isclose(D2.oc_m[290], oc[40:290].mean())


def test_wilder_atr_and_hole_left_out():
    e, hd = walk(40, 3)
    e["days"][20:] += 90                                            # a data hole before day 20
    for k in "ohlc":
        e[k][20:] *= 1.5
    D = K.Data(e, hd)
    assert D.gap[20] and D.gap.sum() == 1
    tr = np.array([D.H[i] - D.L[i] if i in (0, 20) else max(D.H[i], D.C[i - 1]) - min(D.L[i], D.C[i - 1])
                   for i in range(40)])
    a = tr[:14].mean()
    for i in range(14, 39):
        a = (13 * a + tr[i]) / 14
    assert np.isclose(D.atr14[39], a)
    assert np.isnan(D.atr14[13]) and np.isclose(D.atr14[14], tr[:14].mean())
    assert D.sig20[25] < 0.05                                       # the 50% jump is not in the stdev


def test_five_minute_bars_and_atr_continuous():
    e, hd = walk(12, 4, half=(3,))
    D = K.Data(e, hd)
    assert D.nb[3] == 42 and D.nb[4] == 78
    assert D.h5[5, 7] == D.h[5, 35:40].max() and D.o5[5, 7] == D.o[5, 35] and D.c5[5, 7] == D.c[5, 39]
    seq = [(i, j) for i in range(12) for j in range(D.nb[i])]
    tr = []; pc = None
    for i, j in seq:
        hh, ll = D.h5[i, j], D.l5[i, j]
        tr.append(hh - ll if pc is None else max(hh, pc) - min(ll, pc)); pc = D.c5[i, j]
    a = np.mean(tr[:14]); out = {seq[13]: a}
    for q in range(14, len(seq)):
        a = (13 * a + tr[q]) / 14; out[seq[q]] = a
    for q in (13, 77, 78, 300, len(seq) - 1):
        assert np.isclose(D.atr5[seq[q]], out[seq[q]])


# ------------------------------------------------------------------ I22
def test_i22_side_levels_and_fill():
    e, hd = walk(40, 5)
    D = K.Data(e, hd)
    t = R.i22(D, 0.25, 720)
    s = R.i22_signal(D, 0.25)
    for i in range(40):
        if not np.isfinite(D.sig20[i]):
            assert s["side"][i] == 0
            continue
        o8 = e["o"][i, 840]; x = D.c[i, 0] / o8 - 1
        want = 0 if abs(x) < 0.25 * D.sig20[i] else (-1 if x > 0 else 1)
        fill = D.o[i, 1]
        if want and not (abs(fill / o8 - 1) < D.sig20[i] and (fill - o8) * want < 0):
            want = 0
        assert s["side"][i] == want
    assert (t["ebar"] == 1).all() and (t["xbar"] <= 149).all()
    i = np.searchsorted(D.days, t["day"].iloc[0])
    assert t["entry"].iloc[0] == D.o[i, 1]
    tg = t[t["xt"] == 0]
    if len(tg):
        ii = np.searchsorted(D.days, tg["day"])
        assert (tg["exit"].to_numpy() * tg["side"] >= e["o"][ii, 840] * tg["side"]).all()


def test_i22_skips_days_without_0800():
    e, hd = walk(40, 5)
    e["present"][:, 840] = False
    assert len(R.i22(K.Data(e, hd), 0.25, 720)) == 0


# ------------------------------------------------------------------ I09
def test_i09_threshold_and_stop():
    e, hd = walk(300, 6, half=(200,))
    D = K.Data(e, hd)
    t = R.i09(D, 840, 1.0)
    got = dict(zip(t["day"], t["side"]))
    oc = D.C / D.O - 1
    for i in range(120, 300):
        p = oc[max(0, i - 250):i]; m = D.c[i, 269] / D.o[i, 0] - 1
        want = 1 if m > p.mean() + p.std(ddof=1) else -1 if m < p.mean() - p.std(ddof=1) else 0
        if i == 200:
            want = 0                                                # half day: no 14:00
        assert got.get(D.days[i], 0) == want
    assert (t["ebar"] == 270).all()
    st = t[t["xbar"] < 389]
    i = np.searchsorted(D.days, st["day"])
    assert len(st) and np.allclose(st["risk"], 0.5 * D.atr14[i])


# ------------------------------------------------------------------ I21
def test_i21_first_close_beyond_uses_previous_bars_atr():
    e, hd = walk(40, 7)
    D = K.Data(e, hd)
    t = R.i21(D, (4.0, 5.0), 0.35)
    got = {d: (s, b) for d, s, b in zip(t["day"], t["side"], t["ebar"])}
    flat = {(i, j): q for q, (i, j) in enumerate((i, j) for i in range(40) for j in range(78))}
    a = D.atr5.ravel()
    for i in range(15, 40):
        want = None
        for j in range(77):                                         # last signal bar closes 15:55
            A = a[flat[(i, j)] - 1]
            if D.c5[i, j] > D.o[i, 0] + 4 * A:
                want = (1, 5 * (j + 1)); break
            if D.c5[i, j] < D.o[i, 0] - 5 * A:
                want = (-1, 5 * (j + 1)); break
        assert got.get(D.days[i]) == want
    r = t.iloc[0]; i = np.searchsorted(D.days, r["day"])
    assert np.isclose(r["risk"], 3 * a[flat[(i, int(r["ebar"]) // 5 - 1)] - 1])


# ------------------------------------------------------------------ I24
def test_i24_matches_a_plain_loop():
    e, hd = walk(80, 8, half=(30,))
    D = K.Data(e, hd)
    t = R.i24(D, 0.3, 3.5)
    got = {d: (s, b) for d, s, b in zip(t["day"], t["side"], t["ebar"])}
    cs = np.concatenate([D.c5[i, :D.nb[i]] for i in range(80)])
    hs = np.concatenate([D.h5[i, :D.nb[i]] for i in range(80)])
    ls = np.concatenate([D.l5[i, :D.nb[i]] for i in range(80)])
    st = np.r_[0, np.cumsum(D.nb)]
    n = 0
    for i in range(20, 80):
        want = None
        for j in (2, 3, 4, 5):
            q = st[i] + j
            s1, s0 = cs[q - 15:q + 1].mean(), cs[q - 16:q].mean()
            er = abs(cs[q] - cs[q - 10]) / np.abs(np.diff(cs[q - 10:q + 1])).sum()
            nz = np.mean([abs(D.c5[x, j] / D.o[x, 0] - 1) for x in range(i - 14, i)])
            if s1 > s0 and cs[q] > hs[q - 8:q].max() and er > 0.3 and cs[q] > D.o[i, 0] * (1 + nz):
                want = (1, 5 * (j + 1)); break
            if s1 < s0 and cs[q] < ls[q - 8:q].min() and er > 0.3 and cs[q] < D.o[i, 0] * (1 - nz):
                want = (-1, 5 * (j + 1)); break
        n += want is not None
        assert got.get(D.days[i]) == want
    assert n > 5
    r = t.iloc[0]; i = np.searchsorted(D.days, r["day"])
    assert np.isclose(r["risk"], 2 * D.atr5[i, int(r["ebar"]) // 5 - 1])


# ------------------------------------------------------------------ common properties
ALL = [("I22", (0.25, 780)), ("I09", (840, 1.0)), ("I21", ((4.0, 4.0), 0.25)), ("I24", (0.3, 2.5))]


@pytest.mark.parametrize("rule,v", ALL)
def test_flat_by_session_end_one_trade_a_day(rule, v):
    half = tuple(range(150, 200, 7))
    e, hd = walk(260, 9, half=half)
    D = K.Data(e, hd)
    for way in (0, 1):
        t = R.run(D, rule, v, way=way)
        assert len(t) > 10 and t["day"].is_unique
        i = np.searchsorted(D.days, t["day"])
        assert (t["xbar"].to_numpy() <= D.end[i]).all() and (t["xbar"] >= t["ebar"]).all()


@pytest.mark.parametrize("rule,v", ALL)
def test_no_look_ahead(rule, v):
    """Changing every price after minute m of the last day must not change that day's entry if it came by m."""
    e, hd = walk(260, 10)
    D = K.Data(e, hd)
    t = R.run(D, rule, v)
    cut = t[t["day"] > D.days[150]]
    for _, r in cut.iloc[:: max(1, len(cut) // 6)].iterrows():
        i = int(np.searchsorted(D.days, r["day"])); m = K.RTH0 + int(r["ebar"])
        e2 = {k: (x.copy() if isinstance(x, np.ndarray) else x) for k, x in e.items()}
        for k in "hlc":
            e2[k][i, m:] = e2["o"][i, m]                              # the fill minute's open stays, the rest is new
        e2["o"][i, m + 1:] = e2["o"][i, m] * 1.07
        for k in "ohlc":
            e2[k][i + 1:] *= 1.3
        t2 = R.run(K.Data(e2, hd), rule, v)
        r2 = t2[t2["day"] == r["day"]].iloc[0]
        assert (r2["side"], r2["entry"], r2["ebar"]) == (r["side"], r["entry"], r["ebar"])


def test_shuffle_keeps_slots_years_and_gap_bars():
    e, hd = walk(30, 11)
    e["days"][15:] += 365
    e["present"][5, 0:480] = False                                  # night missing until 02:00
    for k in "ohlc":
        e[k][5, 0:480] = e["c"][4, -1]
    S = K.Shuffler(e)
    s = S.draw(np.random.default_rng(0))
    g = lambda x: np.log(x["c"] / x["o"])  # noqa: E731
    for j in (0, 700, 930):
        assert all(np.isclose(np.abs(g(e)[:15, j] - v).min(), 0, atol=1e-9) for v in g(s)[:15, j])
        assert all(np.isclose(np.abs(g(e)[15:, j] - v).min(), 0, atol=1e-9) for v in g(s)[15:, j])
    gap = np.log(e["o"][5, 480] / e["c"][5, 479])
    assert np.isclose(np.log(s["o"][5, 480] / s["c"][5, 479]), gap)
    assert (s["h"] >= np.maximum(s["o"], s["c"]) - 1e-9).all()
