"""Build fomc_dates.csv: day 0 (announcement day) of every SCHEDULED FOMC meeting 1994-2026 (DECLARATION idea 10).

    python -I scripts/research_bots/round3/d2_flows/build_fomc_dates.py PAGES_DIR

PAGES_DIR holds the Fed's fomchistoricalYYYY.htm pages for 1994-2012 (downloaded from federalreserve.gov). 2013-2026
come from the lab's data/news lists, cross-checked here against the Fed pages saved in data/news/sources/.
"""
import datetime as dt
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}
DROP = {"2003-09-15": "special session, no policy statement (the scheduled meeting with a statement was 16 Sep)"}
KEEP_CANCELLED = {"2020-03-18": "scheduled 17-18 Mar 2020 meeting, cancelled after the 15 Mar unscheduled move; kept "
                                "as a cycle day 0 because it was the date known in advance (DECLARATION)"}


def last_day(heading, year):
    """'January 31-February 1 Meeting - 1995' -> 1995-02-01; 'March 22 Meeting - 1994' -> 1994-03-22."""
    h = heading.split(" Meeting")[0].replace("(unscheduled)", "").replace("(cancelled)", "").strip()
    m = re.match(r"^([A-Z][a-z]+)/([A-Z][a-z]+) (\d+)-(\d+)$", h)       # 'Jan/Feb 31-1': the last day is in month 2
    if m:
        return dt.date(year, _month(m.group(2)), int(m.group(4)))
    month = out = None
    for mname, day in re.findall(r"([A-Z][a-z]+)?\s*(\d+)", h):
        if mname:
            month = _month(mname)
        out = dt.date(year, month, int(day))
    return out


def _month(name):
    return next(i for full, i in MONTHS.items() if full.startswith(name))


def scheduled_from_page(text, year):
    rows = []
    for h in re.findall(r"<h5[^>]*>([^<]*)</h5>", text):
        h = " ".join(h.split())
        if "Meeting" not in h or "unscheduled" in h or "Conference Call" in h or "notation" in h:
            continue
        d = last_day(h, year)
        rows.append((d, h))
    return rows


def main(pages):
    rows = []
    for y in range(1994, 2013):
        for d, h in scheduled_from_page((Path(pages) / f"fomchistorical{y}.htm").read_text(errors="replace"), y):
            if d.isoformat() in DROP:
                continue
            rows.append({"date": d.isoformat(), "source": f"fomchistorical{y}.htm", "heading": h})
    a = pd.read_csv(LAB / "data" / "news" / "fomc_history.csv")
    b = pd.read_csv(LAB / "data" / "news" / "news_calendar.csv")
    lab = sorted(set(a[a.event == "FOMC"].date) | set(b[b.event == "FOMC"].date))
    # cross-check 2013-2020 against the Fed's historical pages saved by the lab
    for y in range(2013, 2021):
        f = LAB / "data" / "news" / "sources" / f"fomchistorical{y}.htm"
        fed = {d.isoformat() for d, h in scheduled_from_page(f.read_text(errors="replace"), y) if "cancelled" not in h}
        mine = {x for x in lab if x.startswith(str(y))}
        if fed != mine:
            print("MISMATCH", y, sorted(fed ^ mine))
    for x in lab:
        if "2013" <= x[:4] <= "2026":
            rows.append({"date": x, "source": "data/news (lab list, Fed-checked)", "heading": ""})
    for x, why in KEEP_CANCELLED.items():
        rows.append({"date": x, "source": "fomchistorical2020.htm", "heading": why})
    df = pd.DataFrame(rows).sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df.to_csv(HERE / "fomc_dates.csv", index=False)
    print(len(df), "dates;", df.groupby(df.date.str[:4]).size().to_dict())


if __name__ == "__main__":
    main(sys.argv[1])
