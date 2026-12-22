# src: Convolutional networks (lesson 12)

Notion id `43e5c17b0d0d81d8a192c7e06d75d89b`. Page prefix `cv`, storage key `cv-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links, the printed code with its real output (`page_text.py`) and the rows of the measured tables (`tables.py`).
- **Numbers**: from `src/`, `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 python -B compute.py main cures photos halves depth near pale inverted keep_near keep_pale keep_inverted prepared arms more filters blocks page` (numpy, torch, CPU). Each stage writes `out/<stage>.json`; `blocks` runs `build_it.py`; `page` writes `parts/22_js_cv_data.js`. Ten runs each.
- **Photos**: the world's `photos.py`; `parcels.py` adds tears kept to one half and the second shop's envelopes.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 12 (2026-12-22)
- **Recipe**: step size 0.001 and 50 passes, not the world's 0.003 and 25: network A gets 86.5% instead of 77.2%, network B stays at 99%. The page says so (Advanced A6).
- **Fair race**: five cures without new photos; augmentation; up to 64,000 photos for network A.
- **Envelopes**: three styles chosen by us (near, between, far; `STYLES` in `compute.py`, the middle one is `pale`). The first draft had only the middle one, and its rule (fine-tuning is best in every row) turned round for the others (expert, round 1). Every way has the same eight settings, searched on other runs and photos, then ten new runs. Round 2 added the old last layer kept (`keep_*`) and the old network on the exact negative of "far": most of what "everything" lost near was the discarded last layer. Round 3: section 7 teaches the ways on "between" alone, then near and far as contrasts. The 95% of average pooling (section 5) is the review's own run of network B with our recipe, three starts; it is not in `compute.py`. Round 4: "between" becomes readable by stretching the contrast (`prepared`; run it with OMP_NUM_THREADS=1, like near, pale and inverted: another number of threads trains slightly different networks), so section 7 prepares first and trains last; all training results are for photos left as they are.
- **After review round 1**: sections 1 (photos enter from -0.5 to 0.5), 4 (a second-layer filter by hand), 5 (fourth arm: pooling without sharing; the frozen filters of the network without pooling do see the tear), 6 and 8 (shortened; studies moved to Advanced A5), 7 (rebuilt).
- **Real photographs**: SimCLR's table 8, rows "Supervised" and "Random init"; five of its twelve collections, chosen for a spread of sizes. In the seven left out, everything trained on also beats from scratch.
- **ResNet's 18 against 34 layers** stays in lesson 8; this page links to it.
- **Ledger**: empty. The inventory's units 193 to 215 of the root were read: none is about convolutional networks (dilated convolutions belong to lesson 13).
- **Reviews** (2026-12-22, `review/`): five rounds (newcomer and expert), every section at 4 or 5 after the fifth; round 4's expert showed that stretching the contrast beats every training on the pale envelopes, and section 7 was rebuilt around it. Final polish, checked by the expert: no error.
