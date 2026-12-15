"""R3-D2 ideas 9-11 planners on small handcrafted series (DECLARATION.md of each idea)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "d2_flows"))
import d2lib as L  # noqa: E402
import ideas as I  # noqa: E402


def daily(start, end, c, bond=None, vix=None):
    days = L.nyse_days(start, end)
    c = np.asarray(c(len(days)) if callable(c) else c, float)
    D = L.Daily(days, c, c * 1.001, c * 0.999, c)
    if bond is not None:
        D.extra["bond"] = np.asarray(bond(len(days)) if callable(bond) else bond, float)
    if vix is not None:
        D.extra["vix"] = np.asarray(vix, float)
    return D


def idx(D, s):
    return int(np.searchsorted(D.dates, np.datetime64(s)))


# ------------------------------------------------------------------ idea 9
def test_calendar_rule_short_when_stocks_beat_bonds():
    # Jan-Mar 2015; stocks rise steadily, bonds flat -> SHORT in the last W days of Feb
    D = daily("2015-01-02", "2015-03-31", lambda n: 100 * 1.001 ** np.arange(n), bond=lambda n: np.ones(n))
    a, b, s = I.plan_calendar(D, W=5, last="hold", rev="off", mag="off")
    feb_end = idx(D, "2015-02-27")
    k = list(b).index(feb_end)
    assert a[k] == feb_end - 5 and s[k] == -1
    # skip the last day; and the reversal leg
    a, b, s = I.plan_calendar(D, W=4, last="skip", rev="on", mag="off")
    k = list(a).index(feb_end - 4)
    assert b[k] == feb_end - 1 and s[k] == -1
    r = list(a).index(feb_end)
    assert b[r] == feb_end + 1 and s[r] == +1
    # January has no completed previous month in the data -> no January trade
    assert not any(D.dates[x] < np.datetime64("2015-01-26") for x in a)


def test_calendar_rule_long_when_bonds_beat_stocks():
    D = daily("2015-01-02", "2015-03-31", lambda n: 100 * 0.999 ** np.arange(n), bond=lambda n: 1.0001 ** np.arange(n))
    a, b, s = I.plan_calendar(D, W=3, last="hold", rev="off", mag="off")
    assert len(s) and (s == 1).all()


def test_magnitude_filter_needs_12_previous_months_and_bigger_drift():
    n_days = len(L.nyse_days("2014-01-02", "2015-12-31"))
    rng = np.random.default_rng(1)
    D = daily("2014-01-02", "2015-12-31", 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n_days))), bond=np.ones(n_days))
    a0, b0, s0 = I.plan_calendar(D, W=5, last="hold", rev="off", mag="off")
    a1, b1, s1 = I.plan_calendar(D, W=5, last="hold", rev="off", mag="on")
    assert set(a1) <= set(a0)
    assert all(D.dates[x] >= np.datetime64("2015-01-01") for x in a1)
    assert 0 < len(a1) < 12


def test_threshold_signal_one_jump():
    c = np.r_[np.full(5, 100.0), np.full(5, 115.0)]
    D = daily("2015-01-05", "2015-01-16", c, bond=np.ones(10))
    th = I.threshold_signal(D.c, D.extra["bond"])
    w = 0.69 / 1.09 - 0.6
    assert th[4] == pytest.approx(0.0) and th[5] == pytest.approx(w)
    assert th[6] == pytest.approx(0.0)          # every band (<= 2.5%) was breached and rebalanced on day 5
    a, b, s = I.plan_threshold(D, x=0.015)
    assert list(a) == [5] and list(b) == [6] and list(s) == [-1]


def test_dash_for_cash_settlement_dates():
    assert I.settlement_lag(np.datetime64("1995-06-06")) == 5
    assert I.settlement_lag(np.datetime64("2017-09-01")) == 3
    assert I.settlement_lag(np.datetime64("2017-09-29")) == 2
    assert I.settlement_lag(np.datetime64("2024-05-31")) == 1
    D = daily("2015-01-02", "2015-03-31", lambda n: np.full(n, 100.0), bond=lambda n: np.ones(n))
    a, b, s = I.plan_dash(D, entry="s+1", exit="third")
    feb_end = idx(D, "2015-02-27")
    k = list(a).index(feb_end - 4)                 # T+3 in 2015: entry 4 days before the month end
    assert b[k] == feb_end + 3 and s[k] == 1


# ------------------------------------------------------------------ idea 10
def test_fomc_weeks():
    D = daily("2015-01-02", "2015-04-30", lambda n: np.full(n, 100.0))
    wk = I.fomc_weeks(D.dates, np.array(["2015-01-28", "2015-03-18", "2015-04-29"], "datetime64[D]"))
    d0 = idx(D, "2015-01-28")
    assert wk[d0] == 0 and wk[d0 - 1] == 0 and wk[d0 + 3] == 0 and wk[d0 + 4] == 1
    assert wk[d0 + 9] == 2 and wk[d0 + 13] == 2 and wk[d0 + 14] == 3 and wk[d0 + 19] == 4
    nxt = idx(D, "2015-03-18")
    assert wk[nxt - 1] == 0 and wk[nxt - 2] == -1 and wk[nxt - 6] == -1
    assert all(w == -99 for w in wk[:d0 - 6])     # before the first known meeting: flat (unknown)


def test_fomc_plan_runs_and_shorts():
    D = daily("2015-01-02", "2015-04-30", lambda n: np.full(n, 100.0))
    D.extra["fomc"] = np.array(["2015-01-28", "2015-03-18", "2015-04-29"], "datetime64[D]")
    d0 = idx(D, "2015-01-28")
    a, b, s = I.plan_fomc(D, weeks="246", trend="none")
    assert (d0 + 8) in a and b[list(a).index(d0 + 8)] == d0 + 13 and (s == 1).all()
    a, b, s = I.plan_fomc(D, weeks="246+odd", trend="none")
    k = list(a).index(d0 + 3)
    assert b[k] == d0 + 8 and s[k] == -1


# ------------------------------------------------------------------ idea 11
def test_mac_signal_and_plans():
    rng = np.random.default_rng(3)
    n = len(L.nyse_days("2014-01-02", "2016-12-30"))
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    D = daily("2014-01-02", "2016-12-30", c, vix=np.r_[np.full(n // 2, 10.0), np.full(n - n // 2, 30.0)])
    z = I.mac_z(D.c)
    r = np.r_[np.nan, D.c[1:] / D.c[:-1] - 1]
    t = 100
    S = -(4 * r[t] + 3 * r[t - 1] + 2 * r[t - 2] + r[t - 3])
    assert z[t] == pytest.approx(S / (np.std(r[t - 19:t + 1], ddof=1) * np.sqrt(30)))
    a, b, s = I.plan_mac(D, k=0.0, dir="both", regime="none", H=1)
    assert (b == a + 1).all() and len(a) > 0.9 * (n - 30)
    assert ((s == 1) == (z[a] > 0)).all()
    a1, b1, s1 = I.plan_mac(D, k=0.0, dir="long", regime="none", H=1)
    assert (s1 == 1).all()
    a3, b3, s3 = I.plan_mac(D, k=1.0, dir="both", regime="none", H=3)
    assert (b3 == a3 + 3).all() and (np.diff(a3) >= 3).all() and (np.abs(z[a3]) > 1).all()
    av, _, _ = I.plan_mac(D, k=0.0, dir="both", regime="vix_high", H=1)
    assert av.min() >= n // 2                      # VIX above its trailing median only after the jump
    am, _, _ = I.plan_mac(D, k=0.0, dir="both", regime="mac_neg", H=1)
    mac = I.trailing_mac(D.c)
    assert (mac[am] < 0).all()


def test_versions_counts_match_declarations():
    assert len(I.versions("pension_rebalance")) == 186
    assert len(I.versions("fomc_cycle")) == 48
    assert len(I.versions("mac_reversal")) == 144
