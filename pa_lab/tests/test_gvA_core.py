"""gvA (VWAP vs gamma flip, rules A and B): prior-day gamma only, no look-ahead in prices, hand cases, fills, flat at the
close, shuffle carries activity, a random walk has no edge."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "gamma_vwap"))
import gvA_core as G  # noqa: E402
import gvA_shuf as S  # noqa: E402

O = lambda s: dt.date.fromisoformat(s).toordinal()  # noqa: E731


def flat_day(nd=2, px=100.0, half=()):
    days = np.array([O("2015-01-05") + i for i in range(nd)], np.int64)
    a = np.full((nd, 390), px)
    h = np.zeros(nd, bool); h[list(half)] = True
    return {"days": days, "o": a.copy(), "h": a.copy(), "l": a.copy(), "c": a.copy(), "v": np.ones((nd, 390)), "half": h}


def setbar(g, i, j, o, h, l, c, v=5.0):
    """Write one 5-minute bar into the minutes: open, high, low, close in that order inside the bar."""
    s = slice(5 * j, 5 * j + 5)
    for k, x in (("o", [o, h, l, c, c]), ("c", [h, l, c, c, c])):
        g[k][i, s] = x
    g["h"][i, s] = np.maximum(g["o"][i, s], g["c"][i, s]); g["l"][i, s] = np.minimum(g["o"][i, s], g["c"][i, s])
    g["v"][i, s] = v / 5


def walk(n=40, seed=0, sig=0.0005, half=()):
    rng = np.random.default_rng(seed)
    c = 10000 * np.exp(np.cumsum(rng.normal(0, sig, n * 390))); o = np.r_[10000, c[:-1]]
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, sig / 3, len(c)))); l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, sig / 3, len(c))))
    days, x = [], O("2015-01-05")
    while len(days) < n:
        if dt.date.fromordinal(x).weekday() < 5:
            days.append(x)
        x += 1
    hd = np.zeros(n, bool); hd[list(half)] = True
    g = {k: a.reshape(n, 390) for k, a in zip("ohlc", (o, h, l, c))}
    return {**g, "days": np.array(days), "v": rng.integers(1, 300, (n, 390)).astype(float), "half": hd}


# ------------------------------------------------------------------ gamma: only rows dated before the day
def test_before_is_strict():
    d = np.array([O("2020-01-02"), O("2020-01-03"), O("2020-01-06")]); v = np.array([1.0, 2.0, 3.0])
    q = np.array([O(x) for x in ("2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07", "2020-01-20")])
    r = G.before(q, d, v)
    assert np.isnan(r[0]) and r[1] == 1 and r[2] == 2 and r[3] == 3 and np.isnan(r[4])


def test_gamma_file_prior_row_and_no_2026(monkeypatch, tmp_path):
    d, v = G.series(G.GEXF, "gex")
    assert d.max() <= O("2025-12-31")
    assert G.series(ROOT / "data" / "yahoo" / "^VIX.csv", "close")[0].max() <= O("2025-12-31")
    day = np.array([O("2022-06-15")])
    x, r = G.gex(day)
    assert x[0] == v[d == O("2022-06-14")][0]
    w = v[:np.flatnonzero(d == O("2022-06-14"))[0] + 1][-252:]
    assert r[0] == pytest.approx((w[:-1] <= w[-1]).mean())
    df = pd.read_csv(G.GEXF)                                       # garble the day itself and everything after it
    df.loc[df["date"] >= "2022-06-15", "gex"] = -9e12
    df.to_csv(tmp_path / "g.csv", index=False)
    monkeypatch.setattr(G, "GEXF", tmp_path / "g.csv")
    x2, r2 = G.gex(day)
    assert x2[0] == x[0] and r2[0] == r[0]


def test_regimes_are_disjoint_and_vix_sign_share():
    d, _ = G.series(G.GEXF, "gex")
    days = d[(d >= O("2013-01-02"))]
    for R in (G.regimes(days), G.regimes_vix(days)):
        for g in G.REG:
            assert not (R[g, "brake"] & R[g, "gas"]).any()
    p = days < O("2021-10-01")
    assert abs(G.regimes(days)["sign", "brake"][p].mean() - G.regimes_vix(days)["sign", "brake"][p].mean()) < 0.01


# ------------------------------------------------------------------ features
def test_features_hand():
    g = flat_day()
    setbar(g, 0, 0, 100, 104, 98, 101, v=10); setbar(g, 0, 1, 101, 103, 101, 102, v=30)
    D = G.Day5(g)
    tp0, tp1 = (104 + 98 + 101) / 3, (103 + 101 + 102) / 3
    assert D.vwap[0, 1] == pytest.approx((tp0 * 10 + tp1 * 30) / 40)
    assert D.twap[0, 1] == pytest.approx((tp0 + tp1) / 2)
    g["v"][1, 0:5] = 2.0                                            # day 2 bar 0: average of yesterday's last 20 bars (5 each)
    assert G.Day5(g).act[1, 0] == pytest.approx(2.0)
    K = G.K                                                          # ATR equals the tested intraday11 one
    w = walk(30, half=(7,))
    e = {k: np.zeros((30, K.EXT)) + 10000 for k in "ohlc"}
    for k in "ohlc":
        e[k][:, K.RTH0:] = w[k]
    e.update(days=w["days"], present=np.ones((30, K.EXT), bool))
    np.testing.assert_allclose(G.Day5(w).atr, K.Data(e, w["half"]).atr5)


def a_day():
    """Range 100-110 in the first hour, a touch of the low, then a signal bar that closes back up on high activity."""
    g = flat_day(2, 106.0)
    for j in range(78):
        setbar(g, 1, j, 104, 104, 104, 104)
    setbar(g, 1, 0, 104, 110, 104, 104); setbar(g, 1, 3, 104, 104, 100, 101, v=1); setbar(g, 1, 4, 101, 104, 101, 104, v=1)
    setbar(g, 1, 12, 104, 105.5, 100.5, 105.4, v=20)               # closes 10:35, above VWAP, low within 10% of 100
    for j in range(13, 78):
        setbar(g, 1, j, 105.4, 105.4, 105.4, 105.4)
    setbar(g, 1, 15, 105.4, 111, 105.4, 108)
    return g


def test_rule_a_hand():
    D = G.Day5(a_day())
    s = G.sig_a(D, "first hour", absorb=True)
    assert np.argwhere(s["ok"]).tolist() == [[1, 12]]
    assert s["stop"][1, 12] == pytest.approx(99.0) and s["tgt"][1, 12] == 110
    t = G.trades(D, s, "range high")
    assert len(t) == 1 and (t["ebar"][0], t["entry"][0], t["exit"][0], t["xt"][0]) == (65, 105.4, 110, 0)
    g = a_day(); setbar(g, 1, 12, 104, 105.5, 99.5, 105.4, v=20)     # signal low under the range: stop under that low
    assert G.sig_a(G.Day5(g), "first hour")["stop"][1, 12] == pytest.approx(98.5)
    g = a_day(); setbar(g, 1, 12, 104, 105.5, 100.5, 105.4, v=6)     # ordinary activity: no absorption
    D = G.Day5(g)
    assert not G.sig_a(D, "first hour", absorb=True)["ok"].any() and G.sig_a(D, "first hour")["ok"][1, 12]
    g = a_day(); setbar(g, 1, 3, 104, 104, 104, 104); setbar(g, 1, 0, 104, 110, 100, 104)
    assert G.sig_a(G.Day5(g), "first hour")["ok"][1, 12]             # the touch in bar 0 is still within the last hour
    g = a_day(); setbar(g, 1, 12, 104, 104.1, 100.5, 101.5, v=20)    # closes below VWAP
    D = G.Day5(g)
    assert not G.sig_a(D, "first hour")["ok"][1, 12] and G.sig_a(D, "first hour", line=None)["ok"][1, 12]


def test_range_excludes_signal_bar_and_needs_full_window():
    D = G.Day5(walk(5))
    hi, lo = G.levels(D, "roll 60")
    assert np.isnan(hi[0, 11]) and hi[0, 12] == D.h5[0, :12].max() and lo[0, 20] == D.l5[0, 8:20].min()
    hi, _ = G.levels(D, "roll 120")
    assert np.isnan(hi[0, 23]) and hi[0, 24] == D.h5[0, :24].max()


def test_mirror_is_a_true_mirror():
    g = walk(30, 3)
    m = {**g, "o": 20000 - g["o"], "h": 20000 - g["l"], "l": 20000 - g["h"], "c": 20000 - g["c"]}
    a, b = G.Day5(g), G.Day5(m)
    for r in G.RANGES:
        x, y = G.sig_a(a, r, 1), G.sig_a(b, r, -1)
        assert x["ok"].sum() > 0 and (x["ok"] == y["ok"]).all()
        for way in (0, 1):
            s, t = G.trades(a, x, "range high", way), G.trades(b, y, "range high", way)
            np.testing.assert_allclose(G.T2.gross_pts(s), G.T2.gross_pts(t), atol=1e-6)


def test_rule_b_hand():
    g = flat_day(2, 100.0)
    for j in range(78):
        setbar(g, 1, j, 95, 95, 95, 95)
    setbar(g, 1, 0, 110, 110, 100, 100)
    setbar(g, 1, 1, 100, 100, 90, 95)                                # day's low 90
    D = G.Day5(g); j = 10; vw = D.vwap[1, j]
    setbar(g, 1, j, 95.5, vw + 0.5, 94, 95)
    D = G.Day5(g)
    s = G.sig_b(D, 0.5)
    assert np.argwhere(s["ok"]).tolist() == [[1, 10]]
    assert s["stop"][1, 10] == pytest.approx(max(D.vwap[1, 10], vw + 0.5) + 0.5 * D.atr[1, 10]) and s["tgt"][1, 10] == 90
    setbar(g, 1, j, 94.5, vw + 0.5, 94, 95)                          # closes above its open: sellers did not return
    assert not G.sig_b(G.Day5(g), 0.5)["ok"].any()
    setbar(g, 1, j, 95.5, vw + 0.5, 94, 95); setbar(g, 1, 7, 95, 130, 95, 130, v=0.01)
    assert not G.sig_b(G.Day5(g), 0.5)["ok"][1, 10]                  # one of the six bars closed above VWAP


# ------------------------------------------------------------------ no look-ahead
def test_signals_do_not_see_the_future():
    g = walk(12, 5)
    i, j = 8, 30
    h = {k: v.copy() for k, v in g.items()}
    for k in "ohlc":
        h[k][i, 5 * (j + 1):] *= 1.1; h[k][i + 1:] *= 0.8
    h["v"][i, 5 * (j + 1):] *= 9; h["v"][i + 1:] *= 7
    a, b = G.Day5(g), G.Day5(h)
    for f in (lambda D: G.sig_a(D, "first hour"), lambda D: G.sig_a(D, "roll 60", absorb=True), lambda D: G.sig_a(D, "roll 120"),
              lambda D: G.sig_a(D, "roll 60", side=-1, line="twap"), lambda D: G.sig_b(D), lambda D: G.sig_b(D, line="twap")):
        x, y = f(a), f(b)
        for k in ("ok", "stop", "tgt", "absorb"):
            np.testing.assert_array_equal(np.r_[x[k][:i].ravel(), x[k][i, :j + 1]], np.r_[y[k][:i].ravel(), y[k][i, :j + 1]])


# ------------------------------------------------------------------ engine
def test_engine_matches_intraday11_fills():
    D = G.Day5(walk(60, 2, half=(11, 40)))
    for way in (0, 1):
        for sig, ex in ((G.sig_a(D, "roll 60"), "range high"), (G.sig_a(D, "first hour"), "60 min"), (G.sig_b(D), "day low"), (G.sig_b(D, 1.0), "120 min")):
            t = G.trades(D, sig, ex, way)
            assert len(t) > 5
            r = t["row"].to_numpy(); j = t["ebar"].to_numpy() // 5 - 1
            xe = D.end[r] if ex in ("range high", "day low") else np.minimum(D.end[r], t["ebar"] + int(ex.split()[0]) - 1)
            tg = sig["tgt"][r, j] if ex in ("range high", "day low") else np.full(len(t), np.nan)
            k = G.K.simulate(D.o[r], D.h[r], D.l[r], D.c[r], np.full(len(t), sig["side"]), t["ebar"], sig["stop"][r, j], tg, xe, way=way)
            np.testing.assert_allclose(k["exit"], t["exit"]); np.testing.assert_array_equal(k["xbar"], t["xbar"])


def test_one_at_a_time_two_a_day_and_flat():
    D = G.Day5(walk(200, 4, half=(11, 40, 90)))
    for (kw, x) in G.sets().values():
        t = G.trades(D, (G.sig_a if "rng" in kw else G.sig_b)(D, **kw), x)
        assert t.groupby("row").size().max() <= 2
        assert (t["xbar"] <= D.end[t["row"]]).all() and (t["ebar"] >= (65 if "rng" in kw else 35)).all() and (t["ebar"] <= D.end[t["row"]] - 59).all()
        for _, q in t.groupby("row"):
            if len(q) == 2:
                assert q["ebar"].iloc[1] > q["xbar"].iloc[0]


def test_same_bar_reentry_rule():
    g = flat_day(1, 100.0)
    D = G.Day5(g)
    ok = np.zeros((1, 78), bool); ok[0, 12:] = True
    sig = {"ok": ok, "side": 1, "stop": np.full((1, 78), 90.0), "tgt": np.full((1, 78), 110.0), "absorb": ok, "above": ok}
    t = G.trades(D, sig, "60 min")
    assert t["ebar"].tolist() == [65, 65 + 65] and t["xbar"].tolist() == [124, 189]   # out 11:35, next signal bar closes 11:40


# ------------------------------------------------------------------ shuffle, versions, random walk
def test_shuffle_moves_price_and_activity_together():
    g = walk(300, 1); g["present"] = np.ones(g["c"].shape, bool)
    q = S.Shuf(g).draw([1, 0])
    idx = q["idx"]; n = 390
    assert (idx % n == np.arange(len(idx)) % n).all()
    np.testing.assert_allclose(np.log(q["c"] / q["o"]).ravel(), np.log(g["c"] / g["o"]).ravel()[idx], atol=1e-9)
    np.testing.assert_array_equal(q["v"].ravel(), g["v"].ravel()[idx])
    yr = np.repeat([dt.date.fromordinal(int(x)).year for x in g["days"]], n)
    assert (yr[idx] == yr).all()


def test_versions():
    v = G.versions()
    assert sum(x[1] == "A" for x in v) == 54 and sum(x[1] == "B" for x in v) == 18 and len({x[0] + x[1] for x in v}) == 72
    for r in "AB":
        assert G.SENT[r] in [x[0] for x in v if x[1] == r]


def test_random_walk_has_no_edge():
    lcb = G.lc.random_walk_bars(900, seed=11, start="2013-01-01", session="rth")
    k = lcb.iloc[:].copy()
    days = pd.bdate_range("2013-01-01", periods=900)
    a = {c: k[c].to_numpy(float).reshape(900, -1)[:, -390:] for c in ("open", "high", "low", "close", "volume")}
    D = G.Day5({"days": np.array([x.toordinal() for x in days]), "o": a["open"], "h": a["high"], "l": a["low"], "c": a["close"],
                "v": a["volume"], "half": np.zeros(900, bool)})
    for rule in "AB":
        gr = np.concatenate([G.T2.gross_pts(t) / t["entry"] for k, t in G.all_sets(D).items() if k[0] == rule])
        one = G.all_sets(D)["A", "roll 60", False, "60 min"] if rule == "A" else G.all_sets(D)["B", 0.5, "60 min"]
        x = G.T2.gross_pts(one) / one["entry"]
        assert len(x) > 200 and abs(x.mean()) < 3 * x.std() / np.sqrt(len(x))
        assert G.T2.usd(one).mean() < G.T2.usd(one, "gross").mean()


# ------------------------------------------------------------------ both parts in one script, the stand-in
def test_joint_equals_parts_when_days_do_not_overlap():
    D = G.Day5(walk(160, 9, half=(11,)))
    m = np.arange(160) % 2 == 0
    for ka, kb in ((("A", "roll 60", False, "range high"), ("B", 0.5, "day low")), (("A", "roll 60", False, "120 min"), ("B", 1.0, "120 min"))):
        for way in (0, 1):
            j = G.joint(D, ka, kb, m, ~m, way)
            A = G.all_sets(D, way)
            parts = pd.concat([G.keep(A[ka], m), G.keep(A[kb], ~m)]).sort_values(["day", "ebar"])
            assert len(j) == len(parts) > 20
            for c in ("day", "side", "ebar", "xbar", "entry", "exit"):
                np.testing.assert_allclose(j[c], parts[c])
    one = np.ones(160, bool)
    j = G.joint(D, ka, kb, one, one)                                 # same days: never two positions at once
    assert j["part"].nunique() == 2
    for _, q in j.groupby("row"):
        assert (q["ebar"].to_numpy()[1:] > q["xbar"].to_numpy()[:-1]).all()


@pytest.mark.skipif(not (G.OUT / "proxy_daily.csv").exists(), reason="stand-in not built")
def test_standin_rebuilt_and_blind_to_the_day_itself(monkeypatch, tmp_path):
    import gvA_proxy as X
    x = pd.read_csv(G.OUT / "proxy_daily.csv", parse_dates=["date"])
    days = np.array([t.toordinal() for t in x["date"].dt.date])
    assert days.max() <= O("2025-12-31")
    s = X.score(days)
    np.testing.assert_allclose(s, x["standin_score"], atol=1e-5)
    real = G.series
    cut = O("2022-06-15")

    def garbled(path, col):                                          # the day itself and everything later is garbage
        d, v = real(path, col)
        return d, np.where(d >= cut, v * 3, v)
    monkeypatch.setattr(G, "series", garbled)
    i = np.searchsorted(days, cut)
    np.testing.assert_array_equal(X.score(days)[:i + 1], s[:i + 1])
