# src: Why won't it learn? (lesson 11)

Page prefix `dt`, storage key `dt-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links and the printed code with its real output (`page_text.py`, on the header and the Reading parts only; the other tabs pass through untouched).
- **Numbers**: from `src/`, `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 python -B compute.py <names>` (torch 2.16.0, scikit-learn, CPU; about 8 minutes for all names in the file's first lines) writes `out/*.json`; the name `page` writes `parts/22_js_dt_data.js`, `blocks` runs `build_it.py` and keeps its output.
- **When training goes wrong** (`parts/34_*`, `debug/`): `debug/runs_digits.py` (15 s), then `debug/mk_data.py` writes `parts/34_js_debug_a.js`. **Training lab** (`parts/32_*`, `lab/`): needs no data.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, `node <page>/src/debug/check_debug.mjs`, `node <page>/src/lab/check_lab.mjs [quick]`, `node <page>/src/lab/check_presets.mjs`. Then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports the figures of the two copied tabs that stand outside a split, as on the root, and the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 11 (2026-12-22)
- **Why**: the course showed one fault at a time; nothing taught what to do when the fault is unknown. The root's tab lists symptoms, but not an order of checks.
- **The two runs of the puzzle** were measured before they were chosen: mixed-up labels end at 0.491 on held-out messages, dead units at 0.480, both answer "no" to everybody, and the curves agree from step 70 on.
- **One batch** has 8 urgent and 8 other messages. With the first 16 of a shuffled pass a constant answer sometimes got most right, once all of them, and the check was blunt.
- **Causes tested by removing them**: never cleared against its cleared twin (32 of 32 pairs), batch 256 with as many steps as before (0.286, so the missing steps were the cost), broadcasting against the same run repaired. A run ruined by ten steps at 1.0: its tables are 11 to 47 times too large, so 0.003 for four passes saves 0 of 32, 0.03 for 16 passes 22, scaling the tables back 26 (`compute.py rescue`).
- **One list of checks**: checks 1 to 6 are sections 1 to 6; the figure of section 8, `check_run` and the summary use the same numbers. Look inside (4) comes before the curve (5) because it needs no full run.
- **Batch 32** looked better at four passes only because it took twice the steps; at equal steps it is 0.018 worse in 31 of 32 pairs (`compute.py equalsteps`).
- **Changed in the copied tabs**: links go to the site instead of app.notion.com; the digits runs were recorded again with torch 2.16.0, and notes about unstable runs now claim only what survives a new version (the hand-written log dies, the fused one stays finite); spikes at scale and the spike score sit in a closed box that a link to `#dg-h-spike` opens; page titles are the present ones; a line at the top maps the tab's words to the lesson's. The lab's sigmoid preset holds on 9 of 10 seeds here, not 10. `runs_spike.py` needs Tiny Shakespeare and was not run again, nor was `runs_imbalance.py`.
- **Length**: Reading 34 minutes and 11 in closed asides (`audit_pages.py`), Advanced 8. There is no room left: what comes in must push something out.
- **Ledger**: 152 units, 132 core, 18 depth, 2 fat (the provenance lines of the root's tabs). 94 come from the root's ledger; the units that the older pages Normalisation, Activations and Optimisers left for this lesson are in Advanced A1.
- **Build it** uses the first seed (0) for the batch and for run A's shuffle; another seed was found to give an unusually uneven shuffle.
- **Why the never-cleared curve turns up** was tested by clearing the store from step 110 on: 0 of 32 runs climb then, 27 of 32 without (`compute.py climb`).
- **Section 4** keeps only the three measurements, two small tables and one line per run; the rescue study and the code are in closed boxes.
- **Run C** (section 8) stands on the main line, step by step; the buttons at its figure only change the picture.
- **Sources read on 2026-12-22**: Karpathy's recipe, the Tuning Playbook, CS231n's notes, PyTorch 2.16's pages on randomness and autograd.
- **Reviews** (2026-12-22, `review/`): three rounds (newcomer and expert), every section at 4 or 5 after the third, then a final polish and an expert check of it (two sentences corrected: the optimiser that still holds the old network, and what a few pairs can show).
