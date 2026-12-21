# PA Lab project map

The map: https://claude.ai/artifact/413yTjqNoCfMuAwWj2Xt7W (private to the user unless shared)

## What it shows

- **Map**: a network of dots. Every strategy the lab tested (green = passed, amber = near-miss, grey = failed,
  dashed outline = listed but not tested), linked to where the idea came from (videos, Instagram posts, papers,
  books, websites, and the creator or author), the test round it was in, the tests it passed and failed, its
  markets, timeframes and building blocks (exits, stops, targets, filters), and its Pine scripts. Click a dot for
  the rules, Sharpe per period, dollars a year on 1 MNQ, and links to the results and code files.
  Filters: verdict, timeframe, market, source type, search.
- **Strategies**: one sortable table of all of them.
- **What works**: which test stops most strategies, verdicts by timeframe, by building block and by kind of source,
  and the patterns seen across many tests, each with the tests that back it up (or go against it).
- **Rules & mindset**: trading and discipline rules from the research, with their sources and lab evidence.
- **Sources**: every source and creator with the strategies it gave.

## Files

| File | What it is |
|---|---|
| `ontology.yaml` | The schema: kinds of dots and links, and the four verdicts. |
| `curated.yaml` | The facts, written by hand from the results files (strategies, sources, creators, lessons, rules). |
| `map_template.html` | The page; the graph is put into it at build time. |
| `graph.json`, `map.html` | Built by the script. Do not edit by hand. |
| `MEMORY.md`, `MEMORY_DETAILS.md` | Built by the script. MEMORY.md is the short index (about 5,000 tokens: the user's notes and likes, best strategies, one line per tried-and-dropped idea); MEMORY_DETAILS.md is the whole map as text, with the user's notes at the top, for Claude chats to read before testing a new idea (Claude has no memory between chats; this file is the memory). Do not edit by hand: change `memory_notes` or the facts in `curated.yaml`. |
| `../scripts/make_ontology.py` | The builder. Tests: `../tests/test_make_ontology.py`. |

The script also reads, without changing anything: each strategy's scoreboard row (and warns if it is gone),
every file link (warns if missing), every `.pine` file and the PA Lab scripts page builder (which scripts are on
PA Lab), `results/research_bots/TRIALS.csv` (how many versions were run), and every results folder with a
DECLARATION.md (warns "declared study not on the map yet" for new ones).

## Refresh it (after new results)

1. Add the new strategy to `curated.yaml` (copy an entry under `strategies:`; add any new `sources:` /
   `creators:`; link it in `lessons:` / `rules:` if it is evidence for one). Use the numbers from its
   SCOREBOARD.md / RESULTS.md, and `scoreboard: {file, row}` so the script checks them against the file.
2. Run, from the repo root:

       python3 pa_lab/scripts/make_ontology.py
       python3 -m pytest -q pa_lab/tests/test_make_ontology.py

   Fix any WARNING it prints (missing file, scoreboard row not found, study not on the map).
3. Republish to the SAME URL: in a Claude session, publish `pa_lab/ontology/map.html` with the Artifact tool and
   `url: https://claude.ai/artifact/413yTjqNoCfMuAwWj2Xt7W` (read it first; a publish without the url makes a
   new page).
4. Commit `pa_lab/ontology/` and push.
