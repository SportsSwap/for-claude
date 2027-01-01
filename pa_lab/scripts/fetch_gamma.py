"""One-off download of SqueezeMetrics' public daily S&P 500 DIX / GEX file, cut at 31 Dec 2025 before it is saved.
Source: https://squeezemetrics.com/monitor/dix ("The public CSV may be downloaded without asking"). GEX is their ESTIMATE of
S&P 500 dealer gamma exposure in dollars; a row's value uses that day's close, so a strategy may use it only from the
next day. Saved to data/gamma (not committed: it is their file). Run from pa_lab: .venv/bin/python -I scripts/fetch_gamma.py"""
import urllib.request
from pathlib import Path

URL = "https://squeezemetrics.com/monitor/static/DIX.csv"
LAST = "2025-12-31"          # 2026 on stays unseen
OUT = Path(__file__).resolve().parents[1] / "data" / "gamma" / "sqzme_dix_gex.csv"


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} exists; delete it to download again")
    rows = urllib.request.urlopen(URL, timeout=30).read().decode().splitlines()
    keep = [rows[0]] + [r for r in rows[1:] if r.split(",")[0] <= LAST]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(keep) + "\n")
    print(len(keep) - 1, "days to", keep[-1].split(",")[0])


if __name__ == "__main__":
    main()
