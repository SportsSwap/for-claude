"""Build the PA Lab project map (ontology / knowledge graph).

Reads ontology/ontology.yaml (schema) and ontology/curated.yaml (hand-curated facts), checks them against the
results files (scoreboard rows, file links, the PA Lab scripts page, Pine files, TRIALS.csv), and writes
ontology/graph.json, ontology/map.html (the interactive page, graph embedded) and ontology/MEMORY.md
(a short text summary for Claude sessions to read before new work).

    python3 pa_lab/scripts/make_ontology.py        # refresh everything

Read-only on everything outside pa_lab/ontology/. Reads no market data.
"""
import csv
import datetime as dt
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

LAB = Path(__file__).resolve().parent.parent
ONT = LAB / "ontology"


def load_yaml(path):
    return yaml.safe_load(Path(path).read_text())


# ---------- markdown tables ----------

def _cells(line):
    line = line.strip().strip("|")
    parts = re.split(r"(?<!\\)\|", line)
    return [p.strip().replace("\\|", "|") for p in parts]


def parse_md_tables(text):
    """Every markdown table in text, as a list of row dicts (header -> cell)."""
    tables, lines, i = [], text.splitlines(), 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            head = _cells(lines[i])
            rows, i = [], i + 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                c = _cells(lines[i])
                rows.append({h: (c[k] if k < len(c) else "") for k, h in enumerate(head)})
                i += 1
            tables.append(rows)
        else:
            i += 1
    return tables


def find_row(path, match):
    """The one table row in a markdown file whose text contains match (None if none; error if several)."""
    hits = [r for t in parse_md_tables(Path(path).read_text()) for r in t
            if match in " | ".join(r.values())]
    if len(hits) > 1:
        raise ValueError(f"{path}: '{match}' matches {len(hits)} rows")
    return hits[0] if hits else None


# ---------- things read from the repo ----------

def scripts_on_pa_lab(lab):
    """fname -> {title, chart, status, stats} for every card on the PA Lab scripts page (read, never changed)."""
    spec = importlib.util.spec_from_file_location("_scripts_page", Path(lab) / "scripts" / "make_scripts_page.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for idn, title, chart, status, desc, stats, fname in mod.CARDS:
        out[fname] = {"title": title, "chart": chart, "status": status, "about": desc, "stats": stats}
    return out


def discover_studies(lab):
    """Every results folder holding a declaration, relative to the lab, sorted."""
    found = {p.parent.relative_to(lab).as_posix()
             for p in (Path(lab) / "results").rglob("*") if p.name.lower() == "declaration.md"}
    return sorted(found)


def count_trials(path):
    with open(path, newline="") as f:
        return dict(Counter(row["bot"] for row in csv.DictReader(f)))


def pine_files(lab):
    lab = Path(lab)
    files = sorted(lab.glob("tradingview/*.pine")) + sorted(lab.glob("results/**/*.pine"))
    return [p.relative_to(lab).as_posix() for p in files]


# ---------- graph ----------

LISTS = {  # curated key -> node type
    "studies": "study", "markets": "market", "timeframes": "timeframe", "creators": "creator",
    "sources": "source", "checks": "check", "ingredients": "ingredient", "strategies": "strategy",
    "lessons": "lesson", "rules": "rule",
}
LINKS = {  # field on a curated item -> (edge type, target node type)
    "study": ("part_of", "study"), "sources": ("came_from", "source"), "by": ("made_by", "creator"),
    "markets": ("tested_on", "market"), "timeframes": ("uses_timeframe", "timeframe"),
    "uses": ("uses", "ingredient"), "passed": ("passed", "check"), "failed": ("failed", "check"),
    "near_miss_of": ("near_miss_of", "strategy"), "ingredients": ("about", "ingredient"),
}


class Graph:
    def __init__(self, schema):
        self.schema, self.nodes, self.edges = schema, {}, []

    def add(self, ntype, item):
        if ntype not in self.schema["node_types"]:
            raise ValueError(f"unknown node type {ntype}")
        nid = f"{ntype}:{item['id']}"
        if nid in self.nodes:
            raise ValueError(f"duplicate id {nid}")
        node = {k: v for k, v in item.items() if k not in LINKS and k != "evidence"}
        node.update(id=nid, key=item["id"], type=ntype)
        self.nodes[nid] = node
        return node

    def link(self, src, etype, dst):
        if etype not in self.schema["edge_types"]:
            raise ValueError(f"unknown edge type {etype}")
        self.edges.append({"source": src, "type": etype, "target": dst})


def build_graph(curated, schema, lab=None):
    g, warnings = Graph(schema), []
    for key, ntype in LISTS.items():
        for item in curated.get(key) or []:
            node = g.add(ntype, item)
            if ntype == "strategy":
                if item.get("verdict") not in schema["verdicts"]:
                    raise ValueError(f"{node['id']}: bad verdict {item.get('verdict')!r}")
    if lab is not None:
        g.add("study", {"id": "pa_lab_page", "name": "PA Lab scripts page",
                        "summary": "The TradingView scripts page (tradingview/scripts_page.html).",
                        "files": ["scripts/make_scripts_page.py"]})

    def need(nid, where):
        if nid not in g.nodes:
            raise ValueError(f"{where}: unknown reference {nid}")
        return nid

    for key, ntype in LISTS.items():
        for item in curated.get(key) or []:
            me = f"{ntype}:{item['id']}"
            for field, (etype, ttype) in LINKS.items():
                vals = item.get(field)
                if vals is None:
                    continue
                for v in [vals] if isinstance(vals, str) else vals:
                    g.link(me, etype, need(f"{ttype}:{v}", me))
            for ev in item.get("evidence") or []:
                if isinstance(ev, str):
                    ev = {"strategy": ev, "says": "supports"}
                src = need(f"strategy:{ev['strategy']}", me)
                g.link(src, "evidence_against" if ev.get("says") == "against" else "evidence_for", me)
                if ev.get("note"):
                    g.nodes[me].setdefault("evidence_notes", []).append(
                        {"strategy": src, "says": ev.get("says", "supports"), "note": ev["note"]})

    if lab is not None:
        _add_repo_facts(g, curated, Path(lab), warnings)

    for nid, n in g.nodes.items():
        n["degree"] = 0
    for e in g.edges:
        g.nodes[e["source"]]["degree"] += 1
        g.nodes[e["target"]]["degree"] += 1
    return {"nodes": list(g.nodes.values()), "edges": g.edges,
            "meta": {"built": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "warnings": warnings,
                     "verdicts": schema["verdicts"], "node_types": schema["node_types"],
                     "edge_types": schema["edge_types"], **(curated.get("meta") or {}),
                     **getattr(g, "extra_meta", {})}}


def _add_repo_facts(g, curated, lab, warnings):
    # scoreboard rows: the results file's own words for each strategy
    for s in curated.get("strategies") or []:
        sb = s.get("scoreboard")
        if not sb:
            continue
        path = lab / sb["file"]
        row = find_row(path, sb["row"]) if path.exists() else None
        if row is None:
            warnings.append(f"scoreboard row not found: {s['id']} ({sb['file']}: {sb['row']!r})")
        else:
            g.nodes[f"strategy:{s['id']}"]["scoreboard_row"] = row
    # file links
    for n in g.nodes.values():
        for p in n.get("files", []) + n.get("code", []):
            if not (lab / p).exists():
                warnings.append(f"missing file: {n['id']} -> {p}")
    # Pine scripts: every .pine in the repo + every card on the PA Lab page
    cards = scripts_on_pa_lab(lab)
    names = {}
    for p in pine_files(lab):
        names[Path(p).name if p.startswith("tradingview/") else p] = p
    for fname in cards:
        names.setdefault(fname, None)
    for name, path in names.items():
        card = cards.get(name)
        node = g.add("script", {
            "id": name, "name": card["title"] if card else Path(name).name,
            "on_pa_lab": bool(card), "status": card["status"] if card else "candidate only (not on PA Lab)",
            "about": card["about"] if card else "", "stats": card["stats"] if card else "",
            "chart": card["chart"] if card else "",
            "files": [path] if path else [],
            "in_repo": bool(path)})
        if card:
            g.link(node["id"], "on_pa_lab", "study:pa_lab_page")
    for s in curated.get("strategies") or []:
        for sc in s.get("scripts") or []:
            sid = f"script:{sc}"
            if sid not in g.nodes:
                raise ValueError(f"strategy:{s['id']}: unknown script {sc}")
            g.link(f"strategy:{s['id']}", "has_script", sid)
    # studies found on disk but not on the map yet
    covered = {st.get("folder") for st in curated.get("studies") or []}
    for s in curated.get("strategies") or []:
        covered.update(f.rsplit("/", 1)[0] for f in s.get("files", []))
    covered.update(curated.get("meta", {}).get("folders_covered_elsewhere", []))
    unmapped = [f for f in discover_studies(lab) if f not in covered]
    for f in unmapped:
        warnings.append(f"declared study not on the map yet: {f}")
    trials = lab / "results" / "research_bots" / "TRIALS.csv"
    g.extra_meta = {"unmapped_studies": unmapped,
                    "trials": count_trials(trials) if trials.exists() else {}}


# ---------- memory file (plain text for Claude sessions) ----------

VLABEL = {"passed": "PASSED", "near_miss": "NEAR-MISS", "failed": "FAILED", "not_tested": "NOT TESTED"}


def memory_text(graph):
    """A short markdown summary of the whole map, for a Claude session to read before new work."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    out_, in_ = {}, {}
    for e in graph["edges"]:
        out_.setdefault(e["source"], []).append(e)
        in_.setdefault(e["target"], []).append(e)

    def linked(nid, etype, ttype=None, incoming=False):
        es = in_.get(nid, []) if incoming else out_.get(nid, [])
        other = "source" if incoming else "target"
        return [nodes[e[other]] for e in es if e["type"] == etype and (ttype is None or nodes[e[other]]["type"] == ttype)]

    names = lambda xs: ", ".join(x["name"] for x in xs)

    def by_verdict(xs):
        """'PASSED: a; NEAR-MISS: b, c' - each verdict label once, to keep the file short."""
        return "; ".join(f"{VLABEL[v]}: {names([x for x in xs if x['verdict'] == v])}"
                         for v in VLABEL if any(x["verdict"] == v for x in xs))

    meta = graph.get("meta", {})
    L = [f"# PA Lab memory ({meta.get('built', '')})", "",
         "Full details behind MEMORY.md (the short index). Built by pa_lab/scripts/make_ontology.py from "
         "pa_lab/ontology/curated.yaml. Sharpe = p1 / p2 / p3 at real MNQ cost unless noted; $ = 1 MNQ a year. "
         "File paths are under pa_lab/.", ""]
    if meta.get("memory_notes"):
        L += ["## Notes from the user", ""] + [f"- {x}" for x in meta["memory_notes"]] + [""]
    if meta.get("user_likes") or meta.get("user_dislikes"):
        L += ["## What the user likes / doesn't like", ""]
        L += [f"- Likes: {x}" for x in meta.get("user_likes") or []]
        L += [f"- Doesn't like: {x}" for x in meta.get("user_dislikes") or []] + [""]
    strategies = [n for n in graph["nodes"] if n["type"] == "strategy"]
    blocks = [n for n in graph["nodes"] if n["type"] == "ingredient"]
    if blocks:
        L += ["## Reusable building blocks (parts of past strategies that can be combined into new ideas)", "",
              "Each block with the strategies that used it, best first (PASSED / NEAR-MISS / FAILED). A guide, "
              "not a rule: a block that failed in one strategy can still help in another.", ""]
        order = {"passed": 0, "near_miss": 1, "failed": 2, "not_tested": 3}
        for b in blocks:
            users = sorted(linked(b["id"], "uses", "strategy", incoming=True), key=lambda x: order[x["verdict"]])
            if not users:
                continue
            good = [x for x in users if x["verdict"] in ("passed", "near_miss")]
            rest = [x for x in users if x["verdict"] not in ("passed", "near_miss")]
            L.append(f"- **{b['name']}** ({b.get('kind', '')}): {b.get('plain', '')} Used by: "
                     + (by_verdict(good) or "no passed or near-miss yet")
                     + (f"; also in {len(rest)} failed ({', '.join(x['name'] for x in rest[:3])}"
                        + (", ..." if len(rest) > 3 else "") + ")" if rest else ""))
        L.append("")
    for v in ["passed", "near_miss", "failed", "not_tested"]:
        group = [s for s in strategies if s["verdict"] == v]
        if not group:
            continue
        L += [f"## {VLABEL[v]} ({len(group)})", ""]
        for s in group:
            bits = [VLABEL[v], names(linked(s["id"], "uses_timeframe")),
                    "" if v == "failed" else names(linked(s["id"], "tested_on"))]
            sh = s.get("sharpe") or {}
            if sh:
                bits.append("Sharpe " + " / ".join(f"{sh[p]:.2f}" if sh.get(p) is not None else "-"
                                                     for p in ["p1", "p2", "p3"]))
            if s.get("dollars_per_year") is not None:
                bits.append(f"${s['dollars_per_year']:,}/yr")
            failed = linked(s["id"], "failed")
            if failed:
                bits.append("failed: " + names(failed))
            src = linked(s["id"], "came_from")
            if src and v in ("passed", "not_tested"):  # the rest: see "Sources already used"
                bits.append("from: " + names(src))
            L.append(f"- **{s['name']}** - " + " · ".join(b for b in bits if b))
            text = " ".join(x for x in [s.get("caveat"), s.get("summary"), s.get("sharpe_note")] if x)
            if text:
                cap = 130 if v == "failed" else 420  # keep the file short enough to read every session
                L.append(f"  {text[:cap]}{'...' if len(text) > cap else ''}")
            files = (s.get("files") or [])[:1]
            if files:
                L.append(f"  File: {files[0]}")
        L.append("")
    lessons = [n for n in graph["nodes"] if n["type"] == "lesson"]
    if lessons:
        L += ["## Patterns seen across tests (evidence, not laws)", ""]
        for n in lessons:
            ev = linked(n["id"], "evidence_for", incoming=True)
            ag = linked(n["id"], "evidence_against", incoming=True)
            L.append(f"- **{n['name']}**: {n.get('plain', '')} (for: {names(ev) or '-'}"
                     + (f"; against: {names(ag)}" if ag else "") + ")")
        L.append("")
    rules = [n for n in graph["nodes"] if n["type"] == "rule"]
    if rules:
        L += ["## Trading and mindset rules from the research", ""]
        L += [f"- **{n['name']}**: {n.get('plain', '')} (source: {names(linked(n['id'], 'came_from')) or '-'})"
              for n in rules] + [""]
    sources = [n for n in graph["nodes"] if n["type"] == "source"]
    if sources:
        L += ["## Sources already used", ""]
        for n in sources:
            strs = linked(n["id"], "came_from", "strategy", incoming=True)
            L.append(f"- {n['name']}" + (f" -> {by_verdict(strs)}" if strs else ""))
        L.append("")
    return "\n".join(L)


def memory_index(graph):
    """The short memory: read first. Best ideas up top; tried-and-failed ones as one line each."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    out_ = {}
    for e in graph["edges"]:
        out_.setdefault(e["source"], []).append(e)
    linked = lambda nid, et: [nodes[e["target"]] for e in out_.get(nid, []) if e["type"] == et]
    names = lambda xs: ", ".join(x["name"] for x in xs)
    meta = graph.get("meta", {})
    S = [n for n in graph["nodes"] if n["type"] == "strategy"]
    L = [f"# PA Lab memory - short index ({meta.get('built', '')})", "",
         "A guide, not a rulebook: use it with judgement, and give every new idea its own fair test. "
         "Full details for any line: pa_lab/ontology/MEMORY_DETAILS.md (or the map's graph.json).", ""]
    if meta.get("memory_notes"):
        L += ["## Notes", ""] + [f"- {x}" for x in meta["memory_notes"]] + [""]
    if meta.get("user_likes") or meta.get("user_dislikes"):
        L += ["## The user likes / doesn't like", ""]
        L += [f"- Likes: {x}" for x in meta.get("user_likes") or []]
        L += [f"- Doesn't like: {x}" for x in meta.get("user_dislikes") or []] + [""]
    best = [s for s in S if s["verdict"] in ("passed", "near_miss")]
    best.sort(key=lambda s: (s["verdict"] != "passed", -((s.get("sharpe") or {}).get("p3") or -9)))
    L += ["## Best so far (passed / near-miss)", ""]
    for s in best:
        sh = s.get("sharpe") or {}
        bits = [VLABEL[s["verdict"]], names(linked(s["id"], "uses_timeframe"))]
        if sh:
            bits.append("Sharpe " + "/".join(f"{sh[p]:.2f}" if sh.get(p) is not None else "-" for p in ["p1", "p2", "p3"]))
        if s.get("dollars_per_year") is not None:
            bits.append(f"${s['dollars_per_year']:,}/yr")
        f = linked(s["id"], "failed")
        if f:
            bits.append("missed: " + names(f))
        L.append(f"- {s['name']}: " + " · ".join(b for b in bits if b))
    L += ["", "## Tried - doesn't work as tested (don't re-run unchanged; parts may still be reused)", ""]
    for s in [s for s in S if s["verdict"] == "failed"]:
        why = s.get("why") or names(linked(s["id"], "failed")[:2]) or "failed"
        L.append(f"- {s['name']} ({names(linked(s['id'], 'uses_timeframe'))}): {why}")
    nt = [s for s in S if s["verdict"] == "not_tested"]
    if nt:
        L += ["", "## Listed, not tested yet", ""] + [f"- {s['name']}: {(s.get('summary') or '')[:120]}" for s in nt]
    lessons = [n for n in graph["nodes"] if n["type"] == "lesson"]
    if lessons:
        L += ["", "## Patterns seen (details in MEMORY_DETAILS.md)", ""] + [f"- {n['name']}" for n in lessons]
    return "\n".join(L) + "\n"


# ---------- page ----------

def render_html(graph, template):
    blob = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    return template.replace("/*GRAPH_JSON*/", blob)


def main():
    schema = load_yaml(ONT / "ontology.yaml")
    curated = load_yaml(ONT / "curated.yaml")
    graph = build_graph(curated, schema, lab=LAB)
    (ONT / "graph.json").write_text(json.dumps(graph, indent=1, ensure_ascii=False) + "\n")
    (ONT / "map.html").write_text(render_html(graph, (ONT / "map_template.html").read_text()))
    (ONT / "MEMORY.md").write_text(memory_index(graph))
    (ONT / "MEMORY_DETAILS.md").write_text(memory_text(graph))
    n = Counter(x["type"] for x in graph["nodes"])
    v = Counter(x["verdict"] for x in graph["nodes"] if x["type"] == "strategy")
    print(f"map: {len(graph['nodes'])} nodes, {len(graph['edges'])} links; " +
          ", ".join(f"{k} {c}" for k, c in sorted(n.items())))
    print("verdicts: " + ", ".join(f"{k} {c}" for k, c in sorted(v.items())))
    for w in graph["meta"]["warnings"]:
        print("WARNING:", w)
    print(f"wrote {ONT / 'graph.json'}, {ONT / 'map.html'}, MEMORY.md and MEMORY_DETAILS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
