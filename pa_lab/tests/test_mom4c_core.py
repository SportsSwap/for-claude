"""M15 close momentum, stress-gated (results/research_bots/momentum4/DECLARATION.md, M15 addendum 2026-12-26):
signal timing, no look-ahead, sizing, filter, shuffle null and a random walk with no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
sys.path.insert(0, str(ROOT / "scripts"))
import mom4c_core as K  # noqa: E402
import lab_checks as lc  # noqa: E402

NY = "America/New_York"


def day(date, base, moves=None, start="09:30", end="16:00"):
    """Start-stamped minutes from `start` to `end` (exclusive) New York, flat at `base`; moves = {"HH:MM": close}
    sets that minute's close and the price from then on."""
    idx = pd.date_range(f"{date} {start}", f"{date} {end}", freq="1min", tz=NY, inclusive="left")
    p, rows = base, []
    for t in idx:
        o = p
        hm = t.strftime("%H:%M")
        if moves and hm in moves:
            p = moves[hm]
        rows.append((t.tz_convert("UTC"), o, max(o, p), min(o, p), p))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close"])


def frame(days):
    return pd.concat(days, ignore_index=True).sort_values("ts_event").reset_index(drop=True)


def feats(m, dirn=1.0, rank=0.9):
    """Day table with the daily features forced (so timing tests do not need a year of warm-up)."""
    B = K.bars5(m)
    used = K.used_days(m)
    F = K.day_table(B, used, np.array([0]), np.array([dirn]), np.array([rank]))
    return F


# ------------------------------------------------------------------ timing
def test_entry_is_close_of_1525_bar_exit_close_of_1555_bar_prev_is_prior_1600():
    m = frame([day("2024-03-04", 100.0, {"15:59": 100.0}),
               day("2024-03-05", 100.0, {"11:00": 101.0, "15:29": 102.0, "15:30": 90.0, "15:59": 95.0})])
    F = feats(m)
    r = F[F.day == pd.Timestamp("2024-03-05").date().toordinal()].iloc[0]
    assert r.p_prev == 100.0 and r.p_entry == 102.0 and r.p_exit == 95.0
    tr = K.trades(F, gate=False, filt=False, long_only=False)
    t = tr[tr.day == r.day].iloc[0]
    assert t.side == 1 and t.entry == 102.0 and t.exit == 95.0 and t.qty == 1


def test_sell_when_down_at_1530_and_no_trade_when_flat():
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"10:00": 98.0}),
               day("2024-03-06", 98.0)])
    tr = K.trades(feats(m), gate=False, filt=False, long_only=False)
    d5, d6 = (pd.Timestamp(x).date().toordinal() for x in ("2024-03-05", "2024-03-06"))
    assert tr[tr.day == d5].iloc[0].side == -1
    assert (tr.day == d6).sum() == 0            # 15:30 equals the prior 16:00 close -> r = 0 -> no trade


def test_prior_close_more_than_5_days_back_means_no_trade():
    m = frame([day("2024-03-01", 100.0), day("2024-03-11", 100.0, {"10:00": 105.0})])
    tr = K.trades(feats(m), gate=False, filt=False, long_only=False)
    assert len(tr) == 0


def test_short_days_are_not_used():
    # an early-close day (13:00) has too few regular-hours minutes and no 15:59 minute
    m = frame([day("2024-03-04", 100.0), day("2024-03-05", 100.0, {"10:00": 101.0}, end="13:00"),
               day("2024-03-06", 100.0, {"10:00": 101.0})])
    used = K.used_days(m)
    assert pd.Timestamp("2024-03-05").date().toordinal() not in set(used)
    F = feats(m)
    r = F[F.day == pd.Timestamp("2024-03-06").date().toordinal()].iloc[0]
    assert r.p_prev == 100.0                     # previous USED day's 16:00 close (4 March)


def _year_of_days(seed=3, n=420):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2021-01-04", periods=n)
    out, p = [], 100.0
    for d in dates:
        mv = {}
        for hm in ("19:00", "03:00", "10:00", "12:00", "15:10", "15:45", "16:30"):
            p *= float(np.exp(rng.normal(0, 0.004)))
            mv[hm] = p
        prev = d - pd.offsets.BDay(1)
        night = day(prev.strftime("%Y-%m-%d"), out[-1].close.iloc[-1] if out else 100.0,
                    {k: v for k, v in mv.items() if k == "19:00"}, start="18:00", end="23:59")
        early = day(d.strftime("%Y-%m-%d"), mv["19:00"], {k: v for k, v in mv.items() if k == "03:00"},
                    start="00:00", end="09:30")
        rth = day(d.strftime("%Y-%m-%d"), mv["03:00"], {k: v for k, v in mv.items() if k in ("10:00", "12:00", "15:10", "15:45")})
        after = day(d.strftime("%Y-%m-%d"), mv["15:45"], {"16:30": mv["16:30"]}, start="16:00", end="17:00")
        out += [night, early, rth, after]
    return frame(out)


def test_no_lookahead_daily_features_come_from_completed_days_only():
    m = _year_of_days()
    F_all = K.build(m)
    last = F_all.day.iloc[-1]
    # cut everything from 15:30 New York on the last day: the decision for that day must not change
    cut = pd.Timestamp(pd.Timestamp.fromordinal(int(last)).strftime("%Y-%m-%d") + " 15:30", tz=NY).tz_convert("UTC")
    m_cut = m[m.ts_event < cut].reset_index(drop=True)
    # which days count is a calendar / data-quality fact (early closes are known ahead), so it comes from the full
    # data; every price and daily feature comes from the cut minutes only
    B_cut = K.bars5(m_cut)
    D_cut, c_cut = K.daily_closes(B_cut)
    F_cut = K.table_from_bars(B_cut, K.used_days(m), D_cut, c_cut, require_exit=False)
    a = F_all[F_all.day == last].iloc[0]
    b = F_cut[F_cut.day == last].iloc[0]
    assert a.p_entry == b.p_entry and a.p_prev == b.p_prev
    assert a.dirn == b.dirn and a["rank"] == b["rank"]
    # and the features of day i are those of the previous completed futures day
    D, c = K.daily_closes(K.bars5(m))
    dirn, rank = K.daily_features(c)
    j = np.searchsorted(D, last) - 1
    assert D[j] < last and a.dirn == dirn[j] and a["rank"] == rank[j]


# ------------------------------------------------------------------ rules
def test_m04_weight_as_sent():
    up = np.linspace(100, 200, 300)
    w = K.m04_weight(pd.Series(up))
    assert w.iloc[-1] == 1.0 and (w.iloc[:21] == 0).all()
    c = np.r_[np.linspace(100, 200, 280), np.linspace(200, 190, 21)]           # long up, last month down
    assert K.m04_weight(pd.Series(c)).iloc[-1] == 0.8
    c = np.r_[np.linspace(200, 100, 280), np.linspace(100, 110, 21)]           # long down, last month up
    assert abs(K.m04_weight(pd.Series(c)).iloc[-1] - 0.2) < 1e-12
    c = np.linspace(200, 100, 300)
    assert K.m04_weight(pd.Series(c)).iloc[-1] == -1.0


def test_vol_rank_is_pine_percentrank():
    rng = np.random.default_rng(0)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 400))))
    rk = K.vol_rank(c.to_numpy())
    rv = c.pct_change().rolling(20).std(ddof=0).to_numpy()
    i = 350
    prev = rv[i - 252:i]
    assert abs(rk[i] - (prev <= rv[i]).mean()) < 1e-12
    assert np.isnan(rk[200])


def _ftab():
    return pd.DataFrame({"day": [1, 2, 3, 4, 5, 6], "p_prev": [100.0] * 6,
                         "p_entry": [101, 99, 101, 101, 101, 99.0], "p_exit": [102, 98, 102, 102, 102, 100.0],
                         "dirn": [1, 1, -1, 1, 0, -1.0], "rank": [0.9, 0.9, 0.9, 0.5, 0.9, 0.2]})


def test_sizing_main_half_rounds_up_to_one_and_other_bases():
    F = _ftab()
    t = K.trades(F, gate=True, filt=False, long_only=False).set_index("day")
    assert list(t.index) == [1, 2, 3, 4, 5] and (t.qty == 1).all()             # rank 0.2 -> no trade
    t2 = K.trades(F, gate=True, filt=False, long_only=False, sizing="base2").set_index("day")
    assert t2.qty.to_dict() == {1: 2, 2: 2, 3: 2, 4: 1, 5: 2}
    ts = K.trades(F, gate=True, filt=False, long_only=False, sizing="skip").set_index("day")
    assert list(ts.index) == [1, 2, 3, 5]
    tg = K.trades(F, gate=False, filt=False, long_only=False, sizing="base2")
    assert (tg.qty == 2).all() and len(tg) == 6


def test_m04_filter_and_long_only():
    F = _ftab()
    t = K.trades(F, gate=False, filt=True, long_only=False)
    assert list(t.day) == [1, 4, 6] and list(t.side) == [1, 1, -1]             # dirn 0 -> no trade
    t = K.trades(F, gate=False, filt=False, long_only=True)
    assert list(t.day) == [1, 3, 4, 5] and (t.side == 1).all()


def test_daily_pnl_charges_cost_per_contract():
    tr = pd.DataFrame({"day": [5], "side": [1], "qty": [2], "entry": [100.0], "exit": [101.0]})
    days = np.array([4, 5, 6])
    p = K.daily_pct(tr, days, pts=0.5)
    assert np.allclose(p, [0, 2 * (1.0 - 0.5), 0])
    u = K.net_usd(tr, pts=0.5)
    assert np.allclose(u, [2 * 0.5 * 2.0])


# ------------------------------------------------------------------ luck machinery
def test_shuffle_keeps_returns_within_year_and_slot_and_the_hole():
    rng = np.random.default_rng(1)
    n = 2000
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    day = np.repeat(np.arange(737000, 737000 + n // 4), 4)
    day[1000:] += 400                                       # second "year" far later -> a hole at bar 999
    slot = np.tile(np.arange(4), n // 4)
    gapn = np.zeros(n, bool); gapn[999] = True
    c2 = K.shuffle_closes(c, day, slot, gapn, np.random.default_rng(2))
    r, r2 = np.diff(np.log(c)), np.diff(np.log(c2))
    assert abs(r2[999] - r[999]) < 1e-12
    yr = (day[1:] - 719163).astype("datetime64[D]").astype("datetime64[Y]").astype(int)
    for y in np.unique(yr):
        for s in range(4):
            msk = (yr == y) & (slot[1:] == s)
            msk[999] = False
            assert np.allclose(np.sort(r[msk]), np.sort(r2[msk]))
    assert not np.allclose(r, r2)


def test_random_walk_has_no_edge():
    shs = []
    for seed in range(4):
        m = lc.random_walk_bars(1000, seed=seed, start="2015-01-05", session="rth")
        F = K.build(m)
        for g in (False, True):
            for f in (False, True):
                tr = K.trades(F, gate=g, filt=f, long_only=False)
                shs.append(lc.sharpe(K.daily_pct(tr, F.day.to_numpy(), pts=0.0)))
    shs = np.array(shs)
    assert len(shs) == 16 and abs(shs.mean()) < 0.6       # ~2 standard errors with ~730 days a path
