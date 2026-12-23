"""R8-T1 declared version grids (results/research_bots/round8/t1/<idea>/DECLARATION.md), names and neighbours."""
import itertools

BOOKS = {"K1": ("NQ", "GOLD", "ASX"), "K2": ("NQ", "ES", "GOLD", "ASX")}
MAIN = {"dip_book": "mode=B|k=0.25|X=X2|book=K2", "dip_oco": "k=0.25|s=0.1|E=E0|P=P0|G=G1",
        "weekly_flush4": "Z=Z0|gold=in|relay=off", "gold_dip_S1": "src=S1|T=T1|D=D1|X=X1|S=S0|Q=Q1",
        "gold_dip_H2": "src=H2|k=2.0|C=C0|H=H5|S=S0", "asx_super": "W=W3|E=Epdh|S=S0|Q=Q2"}


def _name(d, keys):
    return "|".join(f"{k}={d[k]}" for k in keys)


def dip_leg_versions():
    out = []
    for mode, k, X in itertools.product(("A", "B", "C"), (0.25, 0.5), ("X1", "X2")):
        v = {"mode": mode, "k": k, "X": X}
        v["name"] = _name(v, ("mode", "k", "X"))
        out.append(v)
    return out


def dip_book_versions():
    out = []
    for leg in dip_leg_versions():
        for book in ("K1", "K2"):
            v = dict(leg, book=book)
            v["name"] = _name(v, ("mode", "k", "X", "book"))
            out.append(v)
    return out


def dip_oco_versions():
    out = []
    for k, s, E, P, G in itertools.product((0.25, 0.5), (0.1, 0.25), ("E0", "E1", "E2"), ("P0", "P1"), ("G0", "G1")):
        v = {"k": k, "s": s, "E": E, "P": P, "G": G}
        v["name"] = _name(v, ("k", "s", "E", "P", "G"))
        out.append(v)
    return out


def dip_oco_report_rows():
    """Reported, not picked: limit leg alone (k x G) and stop leg alone (s x E x P x G... declared 12: s x E x G)."""
    rows = [{"leg": "limit", "k": k, "G": G, "name": f"leg=limit|k={k}|G={G}"} for k in (0.25, 0.5) for G in ("G0", "G1")]
    rows += [{"leg": "stop", "s": s, "E": E, "G": G, "P": "P0", "name": f"leg=stop|s={s}|E={E}|G={G}"}
             for s in (0.1, 0.25) for E in ("E0", "E1", "E2") for G in ("G0", "G1")]
    return rows


def weekly_flush4_versions():
    out = []
    for Z, gold, relay in itertools.product(("Z0", "Z3", "Z2"), ("in", "out"), ("off", "on")):
        v = {"Z": Z, "gold": gold, "relay": relay}
        v["name"] = _name(v, ("Z", "gold", "relay"))
        out.append(v)
    return out


def gold_dip_versions(report=True):
    out = []
    for T, D, X, S, Q in itertools.product(("T0", "T1", "T2"), ("D1", "D2"), ("X1", "X2"), ("S0", "S1"), ("Q1", "Q2")):
        v = {"src": "S1", "T": T, "D": D, "X": X, "S": S, "Q": Q}
        v["name"] = _name(v, ("src", "T", "D", "X", "S", "Q"))
        out.append(v)
    for k, C, H, S in itertools.product((2.0, 2.5), ("C0", "C1") + (("C2",) if report else ()), ("H1", "H5", "H10"),
                                        ("S0", "S1")):
        v = {"src": "H2", "k": k, "C": C, "H": H, "S": S}
        v["name"] = _name(v, ("src", "k", "C", "H", "S"))
        out.append(v)
    return out


def asx_super_versions():
    out = []
    for W, E, S, Q in itertools.product(("W1", "W2", "W3"), ("Epdh", "Esma"), ("S0", "S1"), ("Q1", "Q2")):
        v = {"W": W, "E": E, "S": S, "Q": Q}
        v["name"] = _name(v, ("W", "E", "S", "Q"))
        out.append(v)
    return out


ORDER = {"k": [0.25, 0.5], "s": [0.1, 0.25], "Z": ["Z0", "Z3", "Z2"], "H": ["H1", "H5", "H10"], "kh": [2.0, 2.5]}


def neighbours(vs, ordered, flips=(), groups=None):
    """Neighbour index lists: versions differing in exactly one key, which is ordered (one step) or a flip key."""
    keys = [k for k in vs[0] if k != "name"]
    out = []
    for i, p in enumerate(vs):
        nb = []
        for j, q in enumerate(vs):
            if i == j:
                continue
            diff = [k for k in keys if p.get(k) != q.get(k)]
            if len(diff) != 1:
                continue
            k = diff[0]
            if k in flips:
                nb.append(j)
            elif k in ordered:
                seq = ordered[k]
                if p[k] in seq and q[k] in seq and abs(seq.index(p[k]) - seq.index(q[k])) == 1:
                    if groups and k in groups and groups[k].get(p[k]) != groups[k].get(q[k]):
                        continue
                    nb.append(j)
        out.append(nb)
    return out
