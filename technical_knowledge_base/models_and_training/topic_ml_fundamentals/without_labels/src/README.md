# src: Without labels (lesson 6)

Page prefix `wl`, storage key `wl-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links and the printed code with its real output (`page_text.py`).
- **Numbers**: from `src/`, `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (numpy, scikit-learn, torch, umap-learn, CPU, about 75 s) runs `build_it.py` block by block and writes `data/texts.json` (the 800 texts with their 16 numbers, read by the third printed block), `out/blocks.json`, `out/numbers.json` and `parts/22_js_wl_data.js`.
- **Language models as embeddings** (Advanced A7): `shelf_models.py`, needs the three models in a local Hugging Face cache; writes `out/shelf_models.json`.
- **Advanced data**: `scaling.py` writes `data/wine.json`; `data/mk_data.py` writes `inputs/datasets.json` and `parts/31_js_data.js`. `inputs/faithful.csv` is R's datasets::faithful.
- **Figures**: Reading in `parts/23_js_wl_figs.js`; Advanced in 38, 40, 44, 45, 46, 48 with their helpers 30, 32, 35. 29 and 69 move those older scripts to the Advanced tab.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, `node <page>/src/check/check_adv.mjs [shots dir]`; from `src/`, `python -B check/ref_sklearn.py && node check/check_ml.mjs` (the browser's k-means, mixture, DBSCAN and PCA against scikit-learn; `check/ref.json` is not kept). Then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 6 (2026-12-22)
- **Why**: no lesson taught data without labels. The pieces lay in the older parts of Trees, forests and boosting (its A9 to A12) and in the first section of Normalisation and initialisation.
- **Order**: one tool, distance: copy the nearest (1), let k vote (2), who decides what is near (3), groups (4), what the numbers stand for (5), flat views (6, 7), odd ones out (8), then how to judge without labels.
- **Copied, same ids**: `rd-knn`, `rd-cd`, `rd-clu`, `rd-cl`, `rd-anom`, `rd-if`, `rd-dim`, `stg-pc`, `rd-dim2`, `rd-pc`, `rd-dim3` from Trees; `s-scale`, `sc-card` from Normalisation. The text now says A1 to A5; "scaling is mandatory" became "the units decide the answer", because section 3 shows a case where it does not help. Tick labels of the wine figure raised from 10 to 11.5 px.
- **k-means by hand**: the start of the world's example (Nadia, Tom) ends at 18.5; the lowest sum is 17.87. Both are shown.
- **Reviews** (reports in `review/`; a section passes at 4 or 5 of 5): round 1, sections 3 and 6, Build it and the interview at 3, seven expert errors; round 2, sections 3, 5 and 8 at 3; round 3, section 6 at 3; round 4, all at 4 or 5, passed; polish, three wordings.
- **After review round 1**: one rule for scaling (scale first, then ask which clues the question needs) stated in section 3 and used in 4, 6, the summary and the interview; the hand sums stay raw and say so, with the scaled result beside them. The miss in minutes is against the real time (the expected time, which the world's table uses, is still in `out/numbers.json`). PCA's direction is worked by hand. One wording of four kept out of the encoder's training gives 15% (luck 12.5%), so section 5 says what the 1.00 does not show.
- **After review round 2**: section 3 says why raw clues already help the minutes (measured: length has 0.2% of the distance between random messages, but the 25 raw neighbours are 6.5 words apart from the new message, random ones 14.3; without length the miss is 25.1). Section 5 shows the 32 wordings. The purity bars were dropped (the table has the same numbers).
- **After review round 3**: section 6 starts from a line in the figure (weights 0.8 and 0.6, Nadia's place 3.675 marked; a button shows PCA's line) and brings scaled clues in a table of their own after scaled spread is explained.
- **Scaling and "urgent"**: raw clues win in all six inboxes, by 0.3 to 2.1 points. Measured cause: 95 of 100 neighbours of a new customer are new customers with raw clues, 79 after scaling; replacing account age by "new customer?" gives 88.5%.
- **Embeddings**: the page says that the encoder saw 2,000 pairs known to be about one problem and all 32 wordings. Three small language models with averaged states did little better than word counts (Advanced A7); no sentence-embedding model was at hand.
- **Judging with a few marks**: purity from 50 marked messages reads too high (0.54 against 0.44), so the page asks about pairs instead.
- **Chosen examples**: the first draw (seed 0) for the drawn scatters, the group of 148, the neighbours of the odd message and Build it.
- **Ledger**: 62 entries, 46 from Trees and 16 from Normalisation: core 50, depth 11, fat 1.
