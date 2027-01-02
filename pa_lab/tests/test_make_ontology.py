"""Tests for scripts/make_ontology.py (the PA Lab project map)."""
import json
from pathlib import Path

import pytest

import make_ontology as mo

LAB = Path(__file__).resolve().parent.parent


# ---------- markdown tables ----------

TABLE_MD = """# Title

| idea | Sharpe | fate |
|---|---|---|
| 1. IBS | 1.84 / 1.03 | NEAR-MISS |
| 2. Double 7s | 1.43 / 0.06 | fails |

text

| a | b |
|---|---|
| x \\| y | 2 |
"""


def test_parse_md_tables_reads_every_table_and_row():
    tables = mo.parse_md_tables(TABLE_MD)
    assert len(tables) == 2
    assert tables[0][0] == {"idea": "1. IBS", "Sharpe": "1.84 / 1.03", "fate": "NEAR-MISS"}
    assert tables[0][1]["idea"] == "2. Double 7s"
    assert tables[1][0]["a"] == "x | y"  # escaped pipe stays in the cell


def test_find_row_needs_exactly_one_match(tmp_path):
    f = tmp_path / "SCOREBOARD.md"
    f.write_text(TABLE_MD)
    assert mo.find_row(f, "Double 7s")["fate"] == "fails"
    assert mo.find_row(f, "no such idea") is None
    with pytest.raises(ValueError):
        mo.find_row(f, "|")  # matches more than one row


# ---------- graph building on a tiny fixture ----------

SCHEMA = mo.load_yaml(LAB / "ontology" / "ontology.yaml")


def tiny_curated():
    return {
        "markets": [{"id": "nq", "name": "Nasdaq-100 / MNQ"}],
        "timeframes": [{"id": "15m", "name": "15 minutes"}],
        "creators": [{"id": "vid_guy", "name": "Some Channel", "kind": "youtube"}],
        "sources": [{"id": "vid1", "name": "A video", "kind": "video", "by": ["vid_guy"]}],
        "checks": [{"id": "p3", "name": "Positive in p3"}],
        "ingredients": [{"id": "atr_stop", "name": "ATR stop", "kind": "exit"}],
        "studies": [{"id": "s", "name": "A study", "folder": "results/x"}],
        "strategies": [
            {"id": "st", "name": "Strategy", "study": "s", "verdict": "failed",
             "sources": ["vid1"], "markets": ["nq"], "timeframes": ["15m"],
             "uses": ["atr_stop"], "failed": ["p3"], "passed": [],
             "sharpe": {"p1": 1.0, "p2": 0.5, "p3": -0.2}, "dollars_per_year": 120},
            {"id": "st2", "name": "Better", "study": "s", "verdict": "near_miss", "near_miss_of": "st"},
        ],
        "lessons": [{"id": "l1", "name": "Wide stops", "ingredients": ["atr_stop"],
                     "evidence": [{"strategy": "st", "says": "supports"}], "sources": ["vid1"]}],
        "rules": [{"id": "r1", "name": "Daily loss limit", "kind": "mindset", "sources": ["vid1"],
                   "evidence": ["st"]}],
    }


def edge_set(graph):
    return {(e["source"], e["type"], e["target"]) for e in graph["edges"]}


def test_build_graph_makes_typed_nodes_and_edges():
    g = mo.build_graph(tiny_curated(), SCHEMA, lab=None)
    types = {n["id"]: n["type"] for n in g["nodes"]}
    assert types["strategy:st"] == "strategy"
    assert types["source:vid1"] == "source"
    assert types["creator:vid_guy"] == "creator"
    assert types["lesson:l1"] == "lesson"
    assert types["rule:r1"] == "rule"
    es = edge_set(g)
    assert ("strategy:st", "came_from", "source:vid1") in es
    assert ("source:vid1", "made_by", "creator:vid_guy") in es
    assert ("strategy:st", "tested_on", "market:nq") in es
    assert ("strategy:st", "uses_timeframe", "timeframe:15m") in es
    assert ("strategy:st", "uses", "ingredient:atr_stop") in es
    assert ("strategy:st", "failed", "check:p3") in es
    assert ("strategy:st", "part_of", "study:s") in es
    assert ("strategy:st2", "near_miss_of", "strategy:st") in es
    assert ("strategy:st", "evidence_for", "lesson:l1") in es
    assert ("lesson:l1", "about", "ingredient:atr_stop") in es
    assert ("strategy:st", "evidence_for", "rule:r1") in es
    assert ("rule:r1", "came_from", "source:vid1") in es


def test_strategy_details_are_kept():
    g = mo.build_graph(tiny_curated(), SCHEMA, lab=None)
    st = next(n for n in g["nodes"] if n["id"] == "strategy:st")
    assert st["verdict"] == "failed"
    assert st["sharpe"] == {"p1": 1.0, "p2": 0.5, "p3": -0.2}
    assert st["dollars_per_year"] == 120


def test_unknown_reference_is_an_error():
    cur = tiny_curated()
    cur["strategies"][0]["sources"] = ["nope"]
    with pytest.raises(ValueError, match="nope"):
        mo.build_graph(cur, SCHEMA, lab=None)


def test_bad_verdict_is_an_error():
    cur = tiny_curated()
    cur["strategies"][0]["verdict"] = "great"
    with pytest.raises(ValueError, match="verdict"):
        mo.build_graph(cur, SCHEMA, lab=None)


def test_duplicate_ids_are_an_error():
    cur = tiny_curated()
    cur["strategies"].append(dict(cur["strategies"][0]))
    with pytest.raises(ValueError, match="duplicate"):
        mo.build_graph(cur, SCHEMA, lab=None)


def test_every_edge_type_is_in_the_schema():
    g = mo.build_graph(tiny_curated(), SCHEMA, lab=None)
    allowed = set(SCHEMA["edge_types"])
    assert {e["type"] for e in g["edges"]} <= allowed


# ---------- scripts page and discovery ----------

def test_scripts_on_pa_lab_reads_the_page_builder():
    cards = mo.scripts_on_pa_lab(LAB)
    assert "palab_supertrend_day.pine" in cards
    assert cards["palab_supertrend_day.pine"]["title"]


def test_discover_studies_finds_declared_folders(tmp_path):
    (tmp_path / "results" / "a" / "b").mkdir(parents=True)
    (tmp_path / "results" / "a" / "b" / "DECLARATION.md").write_text("x")
    (tmp_path / "results" / "c").mkdir()
    (tmp_path / "results" / "c" / "declaration.md").write_text("x")
    found = mo.discover_studies(tmp_path)
    assert found == ["results/a/b", "results/c"]


def test_count_trials(tmp_path):
    f = tmp_path / "TRIALS.csv"
    f.write_text("bot,idea,version,data_window,date\nA,x,\"a=1,b=2\",p1,2026\nA,y,v,p1,2026\nB,z,v,p1,2026\n")
    assert mo.count_trials(f) == {"A": 2, "B": 1}


# ---------- html ----------

def test_render_html_embeds_graph_safely():
    template = "<html><script>const GRAPH = /*GRAPH_JSON*/;</script></html>"
    g = {"nodes": [{"id": "x", "name": "</script><b>"}], "edges": []}
    out = mo.render_html(g, template)
    assert "</script><b>" not in out
    blob = out.split("const GRAPH = ")[1].split(";</script>")[0]
    assert json.loads(blob)["nodes"][0]["name"] == "</script><b>"


# ---------- the real map ----------

@pytest.fixture(scope="module")
def real():
    cur = mo.load_yaml(LAB / "ontology" / "curated.yaml")
    return mo.build_graph(cur, SCHEMA, lab=LAB)


def test_real_map_builds_and_has_every_kind(real):
    kinds = {n["type"] for n in real["nodes"]}
    for k in ["strategy", "source", "creator", "check", "market", "timeframe",
              "lesson", "rule", "script", "ingredient", "study"]:
        assert k in kinds, k
    assert sum(n["type"] == "strategy" for n in real["nodes"]) >= 50


def test_real_map_file_links_exist(real):
    missing = [(n["id"], p) for n in real["nodes"] for p in n.get("files", []) + n.get("code", [])
               if not (LAB / p).exists()]
    assert missing == []


def test_real_map_scoreboard_rows_are_found(real):
    assert [w for w in real["meta"]["warnings"] if "scoreboard" in w] == []


def test_real_map_marks_pa_lab_scripts(real):
    on = [n for n in real["nodes"] if n["type"] == "script" and n.get("on_pa_lab")]
    assert len(on) >= 10
    es = edge_set(real)
    assert ("strategy:supertrend_nq_15m", "has_script", "script:palab_supertrend_day.pine") in es


# ---------- memory file (what Claude sessions read) ----------

def test_memory_text_lists_notes_strategies_lessons_and_rules():
    cur = tiny_curated()
    cur["meta"] = {"memory_notes": ["Judge every idea on its own test."]}
    g = mo.build_graph(cur, SCHEMA, lab=None)
    text = mo.memory_text(g)
    assert "Judge every idea on its own test." in text
    assert "Strategy" in text and "FAILED" in text and "1.00 / 0.50 / -0.20" in text
    assert "Better" in text and "NEAR-MISS" in text
    assert "Wide stops" in text and "Daily loss limit" in text
    assert "A video" in text


def test_real_memory_file_is_short_enough_to_read_every_session(real):
    text = mo.memory_text(real)
    assert len(text) < 160_000  # about 40k word-pieces (raised from 50k in round 5, from 70k in round 6, from 110k in round 7, from 125k in round 8: 21 more strategies; from 140k with the 16 momentum strategies; from 150k in Jan 2027)
    assert "small bars" not in text.lower() or "do not treat" in text.lower()
    for n in real["nodes"]:
        if n["type"] == "strategy":
            assert n["name"] in text


def test_memory_has_likes_and_reusable_building_blocks():
    cur = tiny_curated()
    cur["meta"] = {"user_likes": ["Orders placed before bed."], "user_dislikes": ["Blanket rules by bar size."]}
    text = mo.memory_text(mo.build_graph(cur, SCHEMA, lab=None))
    assert "Orders placed before bed." in text and "Blanket rules by bar size." in text
    assert "Reusable building blocks" in text
    blocks = text.split("Reusable building blocks")[1]
    assert "ATR stop" in blocks and "Strategy" in blocks


# ---------- short memory index ----------

def test_memory_index_is_short_and_sorts_tried_ideas_away():
    cur = tiny_curated()
    cur["meta"] = {"user_likes": ["Orders before bed."], "memory_notes": ["Guide, not rulebook."]}
    text = mo.memory_index(mo.build_graph(cur, SCHEMA, lab=None))
    assert "Orders before bed." in text and "Guide, not rulebook." in text
    best, tried = text.split("## Tried")[0], text.split("## Tried")[1]
    assert "Better" in best            # near-miss is up top
    assert "Strategy" in tried and "Positive in p3" in tried   # failed one: name + reason, in the tried list
    assert "MEMORY_DETAILS.md" in text


def test_real_memory_index_is_small(real):
    text = mo.memory_index(real)
    assert len(text) < 35_000  # about 8.7k word-pieces (raised from 14k in round 6: 28 more strategies; from 24k in round 7: 25 more; from 25k in round 8: 21 more; from 30k with the 16 momentum strategies; from 33k in Jan 2027)
    for n in real["nodes"]:
        if n["type"] == "strategy":
            assert n["name"] in text
