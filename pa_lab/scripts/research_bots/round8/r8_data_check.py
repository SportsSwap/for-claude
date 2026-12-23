"""Coverage report for the round 8 gold / ASX minutes -> results/research_bots/round8/DATA_COVERAGE.md.

    .venv/bin/python -I scripts/research_bots/round8/r8_data_check.py [GOLD ASX]

Per market: span, minutes and local days per year, gaps over 60 hours (weekends are ~49 h; long holidays up to ~100 h;
anything over 5 days is a data hole the simulators must respect), which local half hours trade, day-session sizes,
short day sessions, and empty (404) cache files on weekdays inside the span (worth one re-fetch: delete and re-run).
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r8_markets as rm  # noqa: E402

OUT = rm.LAB / "results" / "research_bots" / "round8" / "DATA_COVERAGE.md"


def table(df, index=True):
    return "```\n" + df.to_string(index=index) + "\n```"


def hh_label(h):
    return f"{h // 2:02d}:{30 * (h % 2):02d}"


def report(mk):
    L = []
    m = rm.load_minutes(mk)
    tz = rm.MARKETS[mk]["tz"]
    loc = m.ts_event.dt.tz_convert(tz).dt.tz_localize(None)
    days = loc.dt.normalize()
    L.append(f"## {mk} ({rm.MARKETS[mk]['sym']}), local time {tz}")
    L.append(f"- {len(m):,} minutes, {m.ts_event.min()} .. {m.ts_event.max()} UTC "
             f"(local {loc.min()} .. {loc.max()}); price {m.close.min():.1f} .. {m.close.max():.1f}")
    y = pd.DataFrame({"minutes": loc.dt.year.value_counts().sort_index(),
                      "local_days": days.groupby(days.dt.year).nunique()})
    S = rm.day_sessions(m, mk, min_minutes=1)
    y["day_sessions_>=80%"] = S[S.n >= 0.8 * S.n.median()].date.dt.year.value_counts()
    L.append("\n" + table(y.fillna(0).astype(int)) + "\n")
    g = rm.find_gaps(m, min_hours=60)
    L.append(f"### Gaps over 60 h ({len(g)}; over 5 days: {(g.hours > 120).sum()})")
    if len(g):
        g2 = pd.DataFrame({"last bar (local)": g.start.dt.tz_convert(tz).dt.tz_localize(None),
                           "next bar (local)": g.end.dt.tz_convert(tz).dt.tz_localize(None),
                           "hours": g.hours.round(1)})
        L.append(table(g2, index=False))
    L.append("\n### Local half hours with bars on more than half of the days, per year")
    for yr in sorted(loc.dt.year.unique()):
        sub = loc[loc.dt.year == yr]
        c = (pd.DataFrame({"d": sub.dt.normalize(), "h": sub.dt.hour * 2 + sub.dt.minute // 30})
             .drop_duplicates().groupby("h").size() / sub.dt.normalize().nunique())
        on = [h for h, v in c.items() if v > 0.5]
        off = [hh_label(h) for h in range(48) if h not in on]
        L.append(f"- {yr}: {len(on)} of 48 half hours; quiet: {', '.join(off) if off else 'none'}")
    L.append(f"\n### Day session {rm.MARKETS[mk]['day_session']} local: {len(S)} days; minutes per day "
             f"quantiles " + ", ".join(f"{k:.0%}={v:.0f}" for k, v in S.n.quantile([.01, .05, .5, .95]).items()))
    L.append(f"- first bar times: {S.first_local.dt.strftime('%H:%M').value_counts().head(4).to_dict()}")
    L.append(f"- last bar times: {S.last_local.dt.strftime('%H:%M').value_counts().head(6).to_dict()}")
    short = S[S.n < 0.8 * S.n.median()]
    L.append(f"- short day sessions (<80% of the median minutes): {len(short)}; latest 15:")
    if len(short):
        L.append(table(short[["date", "n", "first_local", "last_local"]].tail(15), index=False))
    cache = rm.CACHE / rm.MARKETS[mk]["sym"]
    files = sorted(cache.glob("*_BID.bi5"))
    empty = [f.name[:10] for f in files if f.stat().st_size == 0]
    lo, hi = str(days.min().date()), str(days.max().date())
    inside = [d for d in empty if lo <= d <= hi and pd.Timestamp(d).weekday() < 5]
    L.append(f"\n- cache: {len(files)} day files, {len(empty)} empty (404); empty weekdays inside the span: "
             f"{len(inside)}" + (f" (first 30: {', '.join(inside[:30])})" if inside else ""))
    L.append(f"- minutes with high == low: {(m.high == m.low).mean():.1%}; median tick volume {m.volume.median():.4g}\n")
    return "\n".join(L)


def main(argv):
    mks = argv or ["GOLD", "ASX"]
    body = "\n\n".join(report(mk) for mk in mks)
    OUT.write_text("# Round 8 gold / ASX data coverage (made by scripts/research_bots/round8/r8_data_check.py)\n\n"
                   f"Made {pd.Timestamp.now("UTC"):%Y-%m-%d %H:%M} UTC.\n\n" + body + "\n")
    print(body)


if __name__ == "__main__":
    main(sys.argv[1:])
