# The change to make in the root, once this page is reviewed

Root: `systems_and_performance/topic_inference_and_serving`. Nothing here is applied yet. Do it in one commit with this page, after lesson 12 is published.

`python3 src/root_change.py` only checks (each old text once, each file to remove there, each link count). `python3 src/root_change.py --apply --id <this page's Notion id>` writes, all or nothing, and prints the pages to rebuild. It lists as WAIT, without blocking, every "being rebuilt", "Coming" and "when rebuilt" the root still says.

| Group | What | Where |
|---|---|---|
| a | the root's sentences and buttons that name a tab, and its "Read last" line | header, sections 1 and 9, Further reading |
| b | the load generator's new path; a "frozen" note on `src/plan/` and `src/sim/` | lessons 6 and 11, two READMEs |
| c | cards and one sentence that send the reader to the root for a tool | lessons 1, 4, 6, 10, 11, 12 |
| d | the root's `check_stages.mjs` without the tabs that left | root |
| f | one clause or sentence each: words per token (lesson 0), DeepSeek-V3's cache against the 8B's (lesson 1), 30 ms a token against reading speed (lesson 5), Triton "9 to 12%" (lesson 6), 4,128 is another run (lesson 11) | five Reading tabs |
| links | 49 links and phrases ("the parent's Capacity planner"), counted per file in `root_links.json` | 37 files of lessons 4, 6, 7, 9, 10, 11, 12 |
| ledgers | the root's 474 units (`root_units.json`) and the keys whose words changed (`root_keys.json`) | the root and seven lessons |

**Tried on a copy (2026-12-22)**: applied; the root and seven lessons rebuilt; no new ledger problem. Lesson 12 was not rebuilt (draft). Tried again after review 1, with group f.

## 1. What leaves the root
- `src/parts/`: `30_*` (Advanced), `31_*` (simulator), `32_*` (bench), `33_*` (planner), `25_js_s3.js` (the 3D stage; not moved).
- Folders: `src/bench/` (copied here), `src/read/` (checks of the old Advanced tab).
- **`src/plan/` and `src/sim/` stay, frozen.** Scripts of lessons 4, 7, 9 and 11 import them, and lesson 11's build asserts their numbers. This page's corrected copies differ slightly: repointing them would change printed numbers in lessons 4 and 11 without anybody reading those sentences.

## 2. Where the root's units live
474 units: `root_units.json` gives the page and the key of each; `root_units.py` checks them. 7 are dropped, each with its reason (old child cards, a fetch date, the 3D stage). For units whose sentence was rewritten by a lesson, the key is a phrase chosen by hand: it shows the subject is taught there, not that every word survives.

## 3. Lesson 11, if its planner numbers are to follow the correction
The input table is looked up, not read, so a step of the 70B reads 70.6 GB, not 72.7.

| Lesson 11 says | Corrected |
|---|---|
| 7,949 tokens a second (split over 8), 8.1 ms | 8,018, 8.0 ms |
| 2,796 (eight copies), 22.9 ms | 2,865, 22.3 ms |
| copies win from about 160 users per copy (answers only) | about 150 |
| from about 16 (prompts too) | 16, unchanged |
| 21.6 ms for one user | 21.1 |

The lesson already prints 8,018 and 2,865 in a source line, and 21.1 in its Advanced tab. To follow fully: point `src/recompute.py`, `src/code/mg_numbers.py` (line 206; its asserts on lines 201 and 214) and `src/pd/pd_sim.py` at this page's `src/`, rerun them (the last one is a sweep of many minutes), then edit `20_read_d.html` and `30_tab_adv_c.html`. Lesson 4's scheduling lab (`src/sched/gen_sched.py`) is the same case: about 1% at the median, a few rows more.

## 4. By hand
- `pages.json`: the new page (parent: the root; prerequisites: lesson 12). Notion: the page and its link line.
- `OWNERS.md` line 99: the levers, the engine comparison and the three tools belong to this page; lesson 0 keeps the request's lifecycle.
- The root's `README.md` (it still lists the tools and the old Reading), `src/README.md`, comments in `src/build.sh`, `src/course.md` row 13.
- Lesson 12: its cost figure quotes 0.40 dollars per million for Llama 3.1 70B (2026-10-08). On 2026-12-22 the only provider OpenRouter lists asks 0.72, which reverses the comparison with 0.54.
- `topic_hardware/choosing_and_sizing`, Further reading: a card to this page would be useful.
- `topic_math`: nothing to change; no page there names these tools.
