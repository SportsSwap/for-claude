"""Build and pickle the R8-T3 data objects (ASX grid, ES/NQ minute objects) in the scratch folder.
Run from pa_lab:  LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/round8/t3/r8t3_build.py"""
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t3_data as D  # noqa: E402


def get(name):
    f = D.SCR / f"{name}.pkl"
    with open(f, "rb") as fh:
        return pickle.load(fh)


def main():
    D.SCR.mkdir(parents=True, exist_ok=True)
    m = D.load_asx()
    g = D.AsxGrid(m)
    with open(D.SCR / "grid.pkl", "wb") as fh:
        pickle.dump(g, fh)
    print("ASX grid days", len(g), g.dates[0], g.dates[-1], flush=True)
    for s in ("ES", "NQ"):
        u = D.UsMinutes(D.load_us(s))
        with open(D.SCR / f"us_{s}.pkl", "wb") as fh:
            pickle.dump(u, fh)
        print(s, "RTH days", len(u.dates), u.dates[0], u.dates[-1], flush=True)


if __name__ == "__main__":
    main()
