# Sources of lesson 9

Build: `bash build.sh` (parts in order, slots and figure data from `runs/*.json` through `build_data.py`). The world of the course is `../../src/world` (read only).

| File | What it is |
|---|---|
| `lesson_plan.md`, `terms.json`, `viz_ideas.md`, `ledger.json` | plan, term order, visuals, units taken over from the older pages |
| `runs/PLAN.md` | written before the runs: models, questions, ranges |
| `runs/enc.py` -> `enc.json` | every text and claim through the four models (card, one minute; the vectors stay outside the repository) |
| `runs/card.py` -> `card.json` | encoding times, and the small reranker over bge-small's first 100 |
| `runs/measure.py` -> `out.json` | rankings, compression, means, differences with ranges |
| `runs/timing.py` -> `timing.json` | time per claim on 4 threads, bytes stored |
| `runs/tiny.py` -> `tiny.json`, `runs/figs.py` -> `steps.json`, `ctcf_words.json` | worked examples and figure data |
| `runs/extra.py` -> `extra.json` | looked at after the first review: added words struck out, both measures on the same claims, ColBERT-small over the merged list |
| `runs/places.py` -> `places.json` | places of the two opening abstracts in the reordered merged list, from saved scores |
| `runs/fit.py` -> `fit.json` | how well "infant" fits at each place of one sentence |
| `runs/late.py`, `runs/sparse.py` and their `.out` | the printed programs, run as printed |
| `runs/models.json` | models, revisions, licences, sha256 |
| `check_numbers.py`, `check_page.mjs` | the text's numbers against the runs; the page in a browser |

Order: enc, card, timing, measure, tiny, figs, late, sparse. Python: sentence-transformers 6.3, torch 2.14, numpy, scipy, faiss-cpu.
