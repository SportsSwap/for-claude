"""Ask-side candles for a few days a year (kept in the scratchpad) to see the CFD's spread around the open.
Days: the 2nd Wednesday of Feb, Apr, Jun, Aug, Oct, Nov of 2013-2025. Never 2026."""
import sys, datetime as dt, time, lzma
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, requests
import i11v_core as V
from lab.guard import unlock
D = V.SCR / "ask"; D.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "pa-lab/0.1 (research backtest)"
g = V.load_grid(); have = set(g["days"].tolist()); rows = []; refused = 0; T0 = time.time()
def dec(b, day):
    a = np.frombuffer(lzma.decompress(b), dtype=np.dtype([("t", ">i4"), ("o", ">i4"), ("c", ">i4"), ("l", ">i4"), ("h", ">i4"), ("v", ">f4")])).astype([("t", "i8"), ("o", "f8"), ("c", "f8"), ("l", "f8"), ("h", "f8"), ("v", "f8")])
    t = pd.Timestamp(day, tz="UTC") + pd.to_timedelta(a["t"].astype("int64"), unit="s"); n = t.tz_convert("America/New_York")
    return pd.DataFrame({"k": n.hour * 60 + n.minute, "o": a["o"] / 1000, "c": a["c"] / 1000, "v": a["v"].astype(float)}).query("v > 0").set_index("k")
for mo in (6, 10, 2, 8, 4, 11):
    for y in range(2013, 2026):
        d = dt.date(y, mo, 1); d += dt.timedelta((2 - d.weekday()) % 7 + 7)
        if d.toordinal() not in have: continue
        f = D / f"{d}_ASK.bi5"
        if not f.exists():
            if time.time() - T0 > 520: continue
            time.sleep(2.0)
            try:
                r = S.get(f"https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{y}/{mo-1:02d}/{d.day:02d}/ASK_candles_min_1.bi5", timeout=30)
            except requests.RequestException as e:
                refused += 1; time.sleep(8); print(d, type(e).__name__); continue
            if r.status_code != 200 or not r.content: refused += 1; time.sleep(8); print(d, r.status_code, len(r.content)); continue
            f.write_bytes(r.content)
        with unlock("final_test"):
            b = dec((V.LAB / f"vendor_cache/dukascopy/USATECHIDXUSD/{d}_BID.bi5").read_bytes(), d); a = dec(f.read_bytes(), d)
        s = (a.o - b.o).dropna().sort_index(); px = b.o.get(570, np.nan)
        for lab, x in (("09:00-24", s.loc[540:564]), ("09:25-27", s.loc[565:567]), ("09:28-29", s.loc[568:569]), ("09:30-34", s.loc[570:574]), ("09:35", s.loc[575:575]), ("10:00-15:59", s.loc[600:959])):
            rows.append((y, lab, x.median(), x.median() / px * 1e4))
r = pd.DataFrame(rows, columns=["y", "when", "pts", "bp"])
print("days read a year", (r.groupby("y").size() / 6).astype(int).to_dict())
for c in ("pts", "bp"): print(f"\nmedian ask - bid at the minute's open, {c}\n", r.pivot_table(index="y", columns="when", values=c, aggfunc="median").round(2).to_string())
