"""Gamma study, tester gvB: prior-day values only, rank, labels, rule C by hand, D / E are the lab's own, label shuffles."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in ("gamma_vwap", "intraday11"):
    sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / p))
import gvB_core as G  # noqa: E402

K = G.K
D0 = dt.date(2015, 1, 5).toordinal()


def weekdays(n, start=D0):
    return np.array([x for x in range(start, start + 2 * n) if dt.date.fromordinal(x).weekday() < 5][:n], np.int64)


def walk(n=60, seed=0, sig=0.0004, half=()):
    rng = np.random.default_rng(seed)
    c = 10000 * np.exp(np.cumsum(rng.normal(0, sig, n * K.EXT))); o = np.r_[10000, c[:-1]]
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, sig / 3, len(c))))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, sig / 3, len(c))))
    e = {"days": weekdays(n), "present": np.ones((n, K.EXT), bool), "v": np.ones((n, K.EXT))}
    for k, x in zip("ohlc", (o, h, l, c)):
        e[k] = x.reshape(n, K.EXT).copy()
    hd = np.zeros(n, bool); hd[list(half)] = True
    return e, hd


# ------------------------------------------------------------------ gamma: only rows before the day
def test_before_uses_last_earlier_row_only():
    src = np.array([10, 11, 12, 15]); x = [1.0, 2.0, 3.0, 4.0]
    assert G.before([11, 12, 13, 15, 16], src, x).tolist() == [1, 2, 3, 3, 4]
    assert np.isnan(G.before([10], src, x)[0])                       # its own row is not allowed
    assert np.isnan(G.before([21], src, x)[0])                       # 6 days old
    assert G.before([20], src, x)[0] == 4


def test_labels_do_not_change_when_today_or_later_gamma_changes():
    rng = np.random.default_rng(1)
    gd = weekdays(500); g = rng.normal(1, 2, 500)
    days = gd[300:]
    a = G.gamma_labels(days, (gd, g))
    for cut in (0, 50, 199):                                           # wreck the row of day `cut` and everything after it
        g2 = g.copy(); g2[300 + cut:] = -1e9
        b = G.gamma_labels(days, (gd, g2))
        for k in a:
            np.testing.assert_array_equal(a[k][:cut + 1], b[k][:cut + 1])
    g3 = g.copy(); g3[349] = -1e9                                       # the row before day 50 does count
    assert G.gamma_labels(days, (gd, g3))["quarter"][50] == 1


def test_real_gamma_file_has_no_2026_and_every_label_uses_an_older_row():
    gd, g = G.gamma_series()
    assert gd[-1] == dt.date(2025, 12, 31).toordinal()
    days = gd[1:]
    np.testing.assert_array_equal(G.gamma_labels(days)["gex"], g[:-1])


def test_read_daily_never_parses_2026(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("date,close\n2025-12-31,5\n2026-01-02,BROKEN\n")
    d, c = G.read_daily(f, ["close"])
    assert d.tolist() == [dt.date(2025, 12, 31).toordinal()] and c["close"].tolist() == [5]


def test_stand_in_parts_match_plain_loop_and_use_only_their_own_past():
    day, p = G.part_ranks()
    dv, v = G.read_daily(G.LAB / "data/yahoo/^VIX.csv", ["close"])
    ds, s = G.read_daily(G.LAB / "data/yahoo/^GSPC.csv", ["close"])
    for dd in (dt.date(2016, 6, 24), dt.date(2025, 12, 31)):
        q = dd.toordinal(); i = np.searchsorted(day, q)
        x = v["close"][[int(np.searchsorted(dv, z)) for z in day[i - 251:i + 1]]]
        assert p["VIX"][i] == pytest.approx(sum(a <= x[-1] for a in x[:-1]) / 251)
        r = []
        for z in day[i - 251:i + 1]:
            j = int(np.searchsorted(ds, z)); r.append(s["close"][j] / np.mean(s["close"][j - 19:j + 1]))
        assert p["SPX/SMA20"][i] == pytest.approx(sum(a <= r[-1] for a in r[:-1]) / 251)


# ------------------------------------------------------------------ rank, cuts, labels
def test_pct_rank_by_hand():
    assert G.pct_rank([1, 2, 3, 2, 0], 3)[3:].tolist() == [pytest.approx(2 / 3), 0]
    assert np.isnan(G.pct_rank([1, 2, 3, 2, 0], 3)[:3]).all()


def test_labels_cuts():
    gd = weekdays(253); g = np.arange(253.0); g[251] = -1                # lowest of all, and below zero
    a = G.gamma_labels(np.array([gd[252]]), (gd, g))
    assert (a["sign"][0], a["half"][0], a["quarter"][0]) == (1, 1, 1)
    g[251] = 999
    a = G.gamma_labels(np.array([gd[252]]), (gd, g))
    assert (a["sign"][0], a["half"][0], a["quarter"][0]) == (-1, -1, -1)


def test_share_cut_flags_the_same_share():
    s = np.random.default_rng(0).random(1000); flag = np.where(np.arange(1000) < 130, 1.0, -1.0)
    cut = G.share_cut(s, flag, np.ones(1000, bool))
    assert (s >= cut).sum() == 130
    m = np.arange(1000) < 500                                           # only the masked (p1) days may set the cut
    s2 = s.copy(); s2[500:] = 5
    assert G.share_cut(s, flag, m) == G.share_cut(s2, flag, m)


def test_bal_acc():
    a = G.bal_acc(np.array([1, 1, -1, 0, np.nan]), np.array([1, -1, -1, -1, 1]))
    assert a["balanced"] == pytest.approx((1 + 2 / 3) / 2) and a["n"] == 4 and a["agree"] == 0.75


def test_stand_in_ignores_the_day_itself_and_later(monkeypatch):
    day, _ = G.part_ranks()
    days = day[-300:]
    a, v = G.standin_labels(days), G.vix_labels(days, np.ones(300))
    real = G.read_daily

    def wrecked(path, cols):
        d, c = real(path, cols)
        return d, {k: np.where(d >= days[200], 999.0, x) for k, x in c.items()}
    monkeypatch.setattr(G, "read_daily", wrecked)
    b, w = G.standin_labels(days), G.vix_labels(days, np.ones(300))
    for k in a:
        np.testing.assert_array_equal(a[k][:201], b[k][:201])
    np.testing.assert_array_equal(v["rank"][:201], w["rank"][:201])
    assert not np.array_equal(a["score"][201:], b["score"][201:])


# ------------------------------------------------------------------ rule C
def test_rule_c_by_hand():
    e, hd = walk(5, half=(2,))
    D = K.Data(e, hd)
    ok = np.ones(5, bool); ok[4] = False
    t = G.rule_c(D, ok)
    assert t["day"].tolist() == D.days[[1, 3]].tolist()                  # first day, half day and missing-yesterday day: nothing
    assert t["side"].iloc[0] == np.sign(D.c[1, 359] - D.c[0, 389])
    assert t["side"].iloc[1] == np.sign(D.c[3, 359] - D.c[2, 209])       # after a half day: its 13:00 close
    assert t["entry"].iloc[0] == D.o[1, 360] and t["exit"].iloc[0] == D.c[1, 389]


def test_rules_no_look_ahead_and_flat_by_the_close():
    e, hd = walk(80, 3, half=(40,))
    ok = np.ones(80, bool)
    _, a = G.unsplit(e, hd, prev_ok=ok)
    cut = 60
    e2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in e.items()}
    for k in "ohlc":
        e2[k][cut + 1:] *= 1.3                                          # later days changed
        e2[k][cut, K.RTH0 + 360:] *= 1.02                               # and the last half hour of day `cut`
    _, b = G.unsplit(e2, hd, prev_ok=ok)
    n = 0
    for r in G.RULES:
        x, y = (z[r][z[r]["day"] <= e["days"][cut]] for z in (a, b))
        x, y = (z[z["ebar"] < 359].reset_index(drop=True) if r != "C" else z.reset_index(drop=True) for z in (x, y))
        assert x[["day", "side", "ebar"]].equals(y[["day", "side", "ebar"]])
        n += len(x)
        assert (a[r]["xbar"] <= 389).all() and (a[r]["xbar"] >= a[r]["ebar"]).all()
    assert n > 60
    assert not np.isin(e["days"][40], a["D"]["day"]) and not np.isin(e["days"][40], a["C"]["day"])


def test_split_keeps_and_removes_whole_days_only():
    e, hd = walk(80, 4)
    D, t = G.unsplit(e, hd, prev_ok=np.ones(80, bool))
    f = np.random.default_rng(0).random(80) < 0.4
    for r in G.RULES:
        a, b = G.keep_days(t[r], D.days, f), G.keep_days(t[r], D.days, ~f)
        assert len(a) + len(b) == len(t[r])
        np.testing.assert_allclose(K.daily(a, D.days) + K.daily(b, D.days), K.daily(t[r], D.days), atol=1e-12)
        np.testing.assert_allclose(K.daily(t[r], D.days) * f, K.daily(a, D.days), atol=1e-12)


def test_es_costs():
    e, hd = walk(40, 5)
    _, t = G.unsplit(e, hd, mk="ES", prev_ok=np.ones(40, bool))
    x = t["C"].iloc[0]
    assert K.usd(t["C"])[0] == pytest.approx(5 * (x.side * (x.exit - x.entry) - 0.75))
    assert G.T2.pct(t["C"])[0] == pytest.approx((x.side * (x.exit - x.entry) - 0.75) / x.entry * 100)


# ------------------------------------------------------------------ shuffles, random walk
def test_shuffles_keep_the_numbers():
    rng = np.random.default_rng(0)
    x = (np.arange(1003) % 7 == 0).astype(float)
    y = G.block_shuffle(x, rng)
    assert y.sum() == x.sum() and len(y) == len(x) and (y != x).any()
    year = np.repeat([1, 2], [500, 503])
    z = G.random_days(x == 1, year, rng)
    assert z[:500].sum() == x[:500].sum() and z[500:].sum() == x[500:].sum()


def test_random_walk_has_no_edge_after_costs():
    sh = []
    for s in range(3):
        e, hd = walk(500, 10 + s, sig=0.0003)
        D, t = G.unsplit(e, hd, prev_ok=np.ones(500, bool))
        f = np.random.default_rng(s).random(500) < 0.5
        sh += [K.lc.sharpe(K.daily(G.keep_days(t[r], D.days, f), D.days)) for r in G.RULES]
    assert np.mean(sh) < 0.35
