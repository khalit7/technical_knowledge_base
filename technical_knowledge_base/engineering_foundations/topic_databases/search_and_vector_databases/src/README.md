# Search and vector databases: source

`sh build.sh` runs `build_data.py` (inputs to `parts/22_js_data.js`, which also carries `SV.facts`, and `facts.json`) and writes `../index.html` from `parts/` (`01_head`, `10_header`, `20_read_*.html` for the Reading tab, `3x_tab_*.html` one per tab, every `*.js` in its own `<script>`, `99_js_tabs.js` last). Links are written `{{text|url}}` (`n:<notion id>` or `#t-<tab>`); measured numbers in the prose are written `@@key@@` and filled from `facts.json`, so prose, figures and data cannot disagree. The header's reading time is set by hand from `html_utils/audit_pages.mjs` (230 words a minute).

## Tabs and parts (rebuilt 2026-10-24 to the teaching contract)
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read_a` (styles, nav, the idea in one screen: core sentence, hero, you need, new terms, running example; section 1) to `20_read_g` (sections 12, 13 and the closed Reference block). JS: `21_js_rd_common.js` (skill template; since 2026-11-06 animations play when scrolled into view), `22_js_data.js` (generated), `22b_js_bm25.js` (BM25 and RRF arithmetic), `22c_js_fig.js` (FG: wrapped SVG text, boxes, arrows, bar charts), `23_js_rd_figs.js` (analysis, LIKE bars, filter bars, hybrid bars, storage tiers, rebuild; the hero and the two steppers became the 3D stages `31` to `35` on 2026-11-06), `25_js_rd_bm25.js` (BM25 sliders), `26_js_rd_tables.js` (measured tables, ts_debug, glossary), `27_js_rd_ann.js` (recall-latency chart and memory calculator, moved from the ANN lab tab) | sections 1 to 13 core, depth in closed blocks |
| Retrievers side by side `t-side` | `35_tab_side.html`, `45_js_side.js` | real labelled questions answered five ways; used across sections 4, 8 and 11 |
| Further reading `t-more` | `39_tab_more.html` | |

## Data and checks
- `measure/`: `svpg.py`, `embed.py`, `m1_ann.py`, `m2_fts.py`, `m3_tiny.py`. Outputs in `inputs/`: `embed_log.json`, `m1_ann.json`, `m2_fts.json`, `m3_tiny.json` (unchanged by the rebuild; no new runs).
- `python3 recompute.py`: BM25, idf and RRF for the worked example and the derived facts, re-derived from `inputs/`; checks every fact appears in `../index.html`; writes `recompute_out.json`.
- `node <this folder>/check_page.mjs` (from the repo root): clicks every control at 390 px dark and 920 px light, steps both steppers to the end, checks that neither moves by itself, that every figure is drawn, and compares the page's JavaScript with `recompute_out.json`.
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check <page>`). `viz_ideas.md`: visuals built and rejected.

## Reproduce
All from a scratch folder; nothing installed system-wide; each step under 15 minutes on an M1 Pro.
1. PostgreSQL 18.6 built from source into `$SV_PG` (the storage sibling's step 2), then pgvector 0.8.7 and pg_trgm with PGXS: `make PG_CONFIG=$SV_PG/bin/pg_config PG_SYSROOT=$(xcrun --show-sdk-path) && make ... install` in the pgvector source and in `contrib/pg_trgm` (with `USE_PGXS=1`).
2. BEIR Quora and SciFact zips from `https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/`, unzipped under one folder.
3. `SV_WORK=<scratch>/work uv run --no-project --python 3.12 --with sentence-transformers --with numpy python measure/embed.py <beir folder> scifact,quora` (about 2.5 minutes on the M1 GPU through MPS).
4. `SV_PG=... SV_WORK=... uv run --no-project --python 3.12 --with 'psycopg[binary]' --with pgvector --with numpy python measure/m1_ann.py`, then `m2_fts.py`, then `m3_tiny.py` (add `--with sentence-transformers`). Each stage saves as it goes; rerunning skips finished stages unless `FORCE=1`.

## Ownership
This page owns search and vector databases as products: full-text search in Postgres (tsvector, GIN) and in Lucene engines (analysis, inverted index, BM25 as configured, segments, refresh, reindexing), hybrid search inside one database (pgvector plus full-text, RRF in SQL), vector stores compared by design (pgvector, Qdrant, Weaviate, Milvus, Turbopuffer: storage, filtering, multi-tenancy, cost), when Postgres is enough, and operating a search index. ANN internals are Vector indexes from the inside's (3f85c17b0d0d81f29707c130b2ebcfb1: IVF section 3, quantisation 4, IVF-PQ 5, HNSW 6, filtered ANN 9); fusion and BM25's knobs are The retrieval pipeline's (3c65c17b0d0d819899fde889e1e8b782: sections 4 and 2); SPLADE is Rerankers and late interaction's (3f85c17b0d0d813fba53fc883f8a2c8f, section 10).

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core idea in one sentence, a hero diagram (one question through both shortcuts and the SQL fusion, with the measured numbers), "You need", new terms. The old one-screen table is a closed reference block.
- **Every core idea has its visual inline**, chosen by kind: analysis (static diagram from the real `ts_debug`), the inverted index (existing stepper, now paused until the reader acts), LIKE against GIN (bars), BM25 (existing sliders and saturation curve), the Lucene write path (new stepper: buffer, translog, refresh, segments, delete marks, merge, flush), recall against latency (the ANN lab chart, moved inline), filters and hybrid (bars from the measured data), where each vector store keeps its data (new structure diagram), will the index fit (the memory calculator, moved inline), and the zero-downtime rebuild (new diagram shared by Elasticsearch reindexing and pgvector re-embedding).
- **The ANN lab tab was removed**: its chart explains one mechanism (section 8) and its calculator one decision (section 12). Retrievers side by side stays as a tab: a dataset view used across sections.
- **Merged**: old sections 8 to 10 (exact kNN, pgvector's indexes, measured) into one section 8; production practice into section 13. **Closed**: postings compression and GIN internals, lemmatisation and the full `ts_debug`, BM25 provenance and Lucene's departures, the lighter engines and licences, knob table, measured tables, corrections from the old storage page, mistakes, numbers, glossary.
- **New owned content**: the vector-store design table gained multi-tenancy and "what you pay for" columns, sourced from Qdrant, Weaviate, Milvus and Turbopuffer docs (checked 2026-10-24); versions and licences of every product are one dated table (closed).
- **Stale links fixed**: Vector indexes' removed labs (HNSW, IVF-PQ, Filter) are now named as its inline sections 6, 5 and 9; its quantisation reference is sections 4 and 5; The retrieval pipeline's "section 4 and Fusion lab" is now section 4; reading times in Further reading updated (Vector indexes 34 min, retrieval pipeline 42, siblings as of 2026-10-24).
- **No autoplay**: `21_js_rd_common.js` is the skill template, `99_js_tabs.js` the template with key `sv-tab`, and the inverted-index stepper no longer plays on a mode switch.
- **Deleted as fat** (15 units, each with a note in the ledger): wind-ups, run-in headings, pointers to the removed tab.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 41 min (9,483 words) | 27 min (6,228 words) |
| Reading, closed details | 1 min (298 words) | 14 min (3,191 words) |
| Other tabs, core | ANN lab 2 + side 3 = 5 min (Further reading 3.5 apart) | side 3 min |
| Visuals drawn in Reading | 1 (plus the inverted-index stepper, HTML) | 10 (plus the stepper and the calculator) |

Why 27 minutes is right: the page covers two complete search stacks (lexical and vector), their fusion, the choice between Postgres and five dedicated stores, and how to run an index, each with a measured number, a picture and the SQL a reader would deploy. Every core unit in the ledger is needed for one of those decisions; about a fifth of the core words are figure captions and stepper text. What made the old page long (tables restating the charts, provenance, the old page's corrections, per-product notes, mistakes, numbers, glossary) is now closed and optional, which is why the closed time grew from 1 to 14 minutes.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
380 units: core 284, depth 66, volatile 15 (product versions and dates, kept in the one dated table of section 12), fat 15. 360 were drafted from the old page by `ledger.py init`; 20 were added by hand for script-drawn figures and tables and for the new design facts (multi-tenancy per store, storage tiers, the rebuild pattern).

## Departures from the page-kind shape, and why
- No dedicated vector database was run locally; the design comparison is from vendor documentation and says so, and the only head-to-head numbers are vendor-run.
- No real images: nothing physical to show on a mechanism page.

## The 2026-11-06 pass: split layout, five 3D stages (renderer v2), explained and autoplaying animations
- **Templates**: `02_split.html` (added to `build.sh` after `01_head.html`), `21_js_rd_common.js`, `99_js_tabs.js` (key `sv-tab`) and `05z_errbox.js.html` from the skill; the renderer `25_js_s3.js` copied unchanged as `30_js_s3.js` (the page already has a `25_js_rd_bm25.js`), before the scenes `31` to `35`. The page's `#t-read .an-ctl` rules now skip `.stg-bar`. `.s3side figure.fig` gets the card look.
- **Split layout** (Reading): the top (hero stage beside the core sentence, its six steps, You need, new terms; running example and reference table full width); 2 (text beside the analysis figure); 3 twice (inverted-index stage beside its seven steps; LIKE bars beside GIN costs); 4 twice (BM25 stage beside the three intuitions; the slider card beside the formula and the ts_rank correction); 6 (write-path stage beside its eight steps; consequences, the engine table and licences full width); 8 (the recall-latency chart beside its explanation, bullets and SQL); 10 twice (filter stage beside the three strategies and five steps; filter bars beside "What to do"); 11 (hybrid bars beside the intro); 12 twice (storage tiers beside the intro; the memory calculator beside the unconfirmed-threshold warning); 13 (rebuild diagram beside the intro). Full width: 1, 5, 7, 9, the rest of 6, 11, 12 and 13, Reference; Retrievers side by side (a dataset view with one paragraph of prose) and Further reading.
- **Five 3D stages**, every value from the page's data: hero (`31_js_sc_hero.js`, 6 steps: the six section-3 questions by BM25 via `SV.bm25`, by measured cosine, fused by `SV.rrf`; timings and nDCG from `SV.facts`); inverted index (`32_js_sc_inv.js`, 7 steps: `SV.tiny` lexemes and positions; the old stepper's LIKE mode became step 7, its index table a closed block); BM25 (`33_js_sc_bm25.js`, 4 steps: the formula's tf part over tf 1 to 8 and length 0.25 to 3 times avgdl, the six questions at their real lengths); write path (`34_js_sc_es.js`, 8 steps, the old stepper's states; its captions and the old "stepper as text" block became the step list); filtered query (`35_js_sc_filt.js`, 5 steps: `SV.ann.filter`; which candidates belong to the tenant is illustrative and says so). `window.CHK` exposes the scenes' numbers.
- **Kept 2D, and why**: analysis chips (a sequence of words), LIKE bars (a log axis), the BM25 slider card (a widget with a table and a curve), the recall-latency chart (log axes), filter, hybrid and quantisation bars (numbers on an axis), storage tiers (a comparison grid of five products), memory calculator (a widget), rebuild diagram (a five-row sequence beside two state columns).
- **Checks**: `node src/check_stages.mjs` (every stage plays when scrolled into view, steps to its last step, one list item per step, no motion under reduced motion, no redraw off screen, splits two columns at 1400 px, the scenes' numbers and the step lists' quotes); `check_page.mjs` no longer steps the removed 2D steppers.

## Length judgement, 2026-11-06
| | Before (audit 2026-11-06) | After |
|---|---|---|
| Reading core | 6,228 words, 27 min | 7,608 words, 33 min |
| Reading closed | 3,191 words, 14 min | 3,095 words, 13 min |
| Retrievers side by side, Further reading | 759, 833 | 759, 833 |
| Visuals inline in Reading (audit count) | 10 | 13 |
The six minutes added are the five step lists (the old stepper captions were drawn by script and not counted) and the hero's walk through the six questions; the write path's text block left the closed details for its step list. Each step explains what its picture shows, so this is the explanation the figures need, not new ground.

Ledger 2026-11-06: 384 units (core 287, depth 66, volatile 15, fat 16); four keys updated for the reworded steppers, four units added for the stages; `ledger.py check` problems 0.

## Rebuilt as lesson 17 of the databases course (2026-12-23)
- **Reading** is new: `parts/20_read_a.html` to `20_read_d.html`, classes `sw-` (`03_sw_css.html`), figures in `51_js_sw_figs.js` from `50_js_sw_data.js`. The plan is `lesson_plan.md`, the terms `terms.json`.
- **Advanced** (`t-adv`, `30_tab_adv_a.html` to `_g.html`) is the old Reading, whole: old section N is A<N>, ids unchanged. Corrected there: phrases in a GIN index (row recheck, no positions), Q2 and Q4 "tie" (1.5442 and 1.5404), the k1 and b of the quoted BM25 scores, which pgvector versions stop after ef_search candidates, `ivfflat.probes` since 1.0.0, eight versions in the product table. Its measurements stay those of PostgreSQL 18.6 with pgvector 0.8.7.
- **Measurements** in `lesson17/`, results in `lesson17/l17.json` (one part per script): `embed.py` (vectors, CPU), `small.py` (six messages), `big.py` (10 million messages), `passages.py` (100,000 paragraphs: recall, filter, planner, building), `example.py` (the one question of sections 6 and 7), `places.py`, `insert.py` (1,000 new passages with and without the vector index; replaces the insert part of `passages.py`, whose rows were copies and which pgvector stores more cheaply; near duplicates), `quality.py` (1,456 questions with a marked paragraph), `run_search.py` (runs `search.py` as printed), `check_code.py` (runs the page's other statements as printed). The servers need pgvector 1.0.0, installed apart from the course's environment (`common17.py`).
- **Texts and vectors**: 100,000 rows of the retrieval course's sample of BEIR's HotpotQA paragraphs (Wikipedia, CC BY-SA 4.0), all-MiniLM-L6-v2, 384 numbers. The vectors were made for that course; 200 were made again on the CPU and agree (smallest cosine 0.999999). Owners are random: real users' texts are more alike, so real filters can do better or worse.
- **Numbers that move**: building an HNSW index draws random numbers. `example.py` used one more build than `passages.py`, so its single question belongs to its own index.
- **Length**: the old Reading said 33 minutes, plus 13 in closed blocks; it is the Advanced tab now. The new one: `lesson17/time.txt`.
- **Checks**: `lesson17/check_numbers.py` (text against l17.json), `lesson17/check_lesson.mjs <out dir>` (drawings and controls), `check_page.mjs` and `check_stages.mjs` (Advanced and the lab; on file:// the second reports the buddy loader's fetch of kb_index.json).
- **Round 1 (2026-12-23)**: `steps.py` (six messages: the hybrid statement step by step, the deleted message, one index on two columns) and `ways.py` (the printed `hybrid.sql` on the 1,456 questions, as typed and through `any_word.py`; a table in partitions; a search without 'english') were added. The numbers of section 8 are now those of the printed statement through the vector index (merged 1,188 = 82%, all words 982 = 67%, meaning alone 962 = 66%). `ways.py` builds its own index, and a build draws random numbers, so its counts can differ by a few from another run.
- **Round 2 (2026-12-23)**: `walk.py` was added: the small net of section 6, and the pages of the real walk (43 opened, 949 compared, 92 in the upper layers, 11 for the start and the ten rows: 1,095; its own index build, at most 1 page away from EXPLAIN for each of 500 questions). Section 7 ends at its rule; the partial index, the partitions, the planner and MATERIALIZED moved to Advanced, A10.
- **Polish (2026-12-23)**: `limits.py` was added (all of 150 checked searches of Lucia end at a limit, 6 of 150 of Emma's; 4 of Lucia's 500 give fewer than ten rows); `run_search.py` also runs the hybrid statement for one user with three values.

## Review as lesson 17 of the databases course (2026-12-23)
Rebuilt in place as "Search in a database: words and vectors" (it was "Search and vector databases: inverted indexes, BM25, ANN, pgvector"; folder, Notion id and section ids unchanged; the old Reading is in the Advanced tab). Raw reports in `review/`. The largest finding: the SQL statement printed for merging both lists found 67% of the test questions, not the 84% beside it, which came from another program; the page now prints the statement that was measured (82%), next to BM25 alone (85%). The changed parts were read by a new newcomer (`coldread_v3`), and the expert checked both rounds of polish (`expert_polish`, `expert_polish2`).
