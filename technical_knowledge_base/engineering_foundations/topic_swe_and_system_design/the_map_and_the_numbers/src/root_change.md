# The change to make in the root, once this page is reviewed

Root: `engineering_foundations/topic_swe_and_system_design` (paths below are inside it unless they start elsewhere). Nothing here is applied yet. Do it in one commit with the new page.

**Decided**: the root's whole Advanced tab goes, its 3D map is not moved, and Notion, `pages.json` and `OWNERS.md` are done at publishing.

**Run it with `root_change.py`.** `python3 src/root_change.py` only checks (each old text once, each file to remove there, each link count). `python3 src/root_change.py --apply --id <this page's Notion id>` writes, all or nothing; it refuses while any page of the root says "being rebuilt" or "coming". Then rebuild the pages it prints. The exact old and new texts are in the script, in these groups:

| Group | What | Where |
|---|---|---|
| a | the root's sentences that name a tab, a step or a lesson "being rebuilt" (three of them may be done already) | header, sections 1 to 3 and 8, the course list, Further reading, `README.md` |
| b | units with no home yet: 69, 71, 72, 77 (one paragraph before the balancer's worked instance); 89; 124; 204; 215; 224 | lessons 6, 2 and 7; llm_serving_in_production, continuous_batching, gateways_and_routing |
| c | the disagreements: election, tracing, Kafka's silence, the commit, stale reads, the retries' "inferred" | lesson 0 sections 7 and 8, lesson 12 section 7 |
| d | "the root's Step 3" and "Step 5" | lesson 7's Advanced |
| e | three scripts that read `num_data.json` | lesson 0, lesson 6, the case studies |
| f | every sentence elsewhere, linked or not, that sends the reader to the root for something now on this page, with the owner's name corrected | 20 pages |
| links | 12 links in 7 files that only need the new id | |
| check | the root's `check_stages.mjs` without the tabs that left | |
| ledgers | the root's 296 units of the tabs that go (`root_units.json`), and 55 keys whose words changed (`KEYS` in the script) | 15 ledgers |

Three claims were wrong before the move and are corrected on the way: the simulator never had a "cold cache" or a retry storm to switch on, and the 21 queries now take 42 ms, not 43. Japan (1.63, should be 1.62) and the retry storm's old figures stand only in the Advanced tab, so they go with it.

Nothing falls in `speculative_decoding` or `distributed_and_disaggregated_serving`. No link in `topic_math` goes to the root.

**Tried on a copy (2026-12-22)**: applied; every page it prints rebuilt; checkpage fail=0 on each; no ledger of the 375 got a new problem; the data scripts of lessons 0 and 6 give the same data and lesson 14's recompute passes; the root's `check_stages.mjs` found only the AI buddy's `file://` errors, which today's root shows too.

**By hand after it**: `pages.json`, `OWNERS.md` line 218, Notion; the root's `src/README.md`, comments in `src/build.sh`, `src/course.md` row 15 and "Root"; planning notes that name an old tab (section 5).

## 1. Remove from the root
- **Parts**: `src/parts/` `28_js_rd_est.js`, `31_tab_sim.html`, `31_js_sim_dia.js`, `31_js_sim_model.js`, `31_js_sim_ui.js`, `32_tab_num.html`, `32_js_num_data.js`, `32_js_num.js`, `33_tab_cases.html`, `33_js_cases_0data.js`, `33_js_cases_anim.js`, `33_js_cases_main.js` (277 KB), and the Advanced tab: `30_tab_adv_a.html` to `30_tab_adv_g.html`, `30_tab_adv_z.html`, `22_js_rd_cards.js`, `25_js_s3.js`, `26_js_sc_map.js` (the 3D map stage; not moved, Fig. 1 here replaces it). Keep `21_js_rd_common.js`, `02_split.html`, `22_js_l0_data.js`, `23_js_l0.js`. (`23_js_l0.js` uses nothing from `25_js_s3.js`.)
- **Folders**: `src/num/`, `src/sim/`, `src/cases/` (copies with corrections are in this page's `src/`), `src/read/` (the old map's scripts; its estimate is checked here by `src/num/recompute_est.py`).
- **Tabs**: the four buttons `t-adv`, `t-sim`, `t-num`, `t-cases` in `10_header.html`, and any mention in `99_js_tabs.js`.
- Steps 1 to 5 of the old map (`rd-s1` to `rd-s5`) are not on this page; section 4 names the lesson that teaches each unit.

## 2. Repoint scripts first (they read files that go)
| File | Reads | Change to |
|---|---|---|
| `src/lesson0/l0_numbers.py` line 19 | `../num/num_data.json` | `../../the_map_and_the_numbers/src/num/num_data.json` |
| `capacity_planning_and_performance/src/lab6/l6_data.py` line 32 (comment line 6) | `src/num/num_data.json` | `the_map_and_the_numbers/src/num/num_data.json` |
| `system_design_case_studies/src/recompute.py` line 11 (in review) | `../../src/num/num_data.json` | `../../the_map_and_the_numbers/src/num/num_data.json` |

Every key of the old file is in the new one (compared 2026-12-22). `src/check_stages.mjs` (stage `stg-map`, the `t-adv`, `t-cases` and `t-num` rows, the audits of the tool tabs) loses those rows; they are covered by `check_figs.mjs` here.

## 3. The root's own text that must change
- `10_header.html`: the sub line (tabs, "tools that move to the course's read-last page", the Advanced reading time).
- `20_read_i.html` line 72: lesson 15 becomes a link with its reading time, without "coming"; line 55, "a page to read last".
- `20_read_b.html` line 24 and `20_read_h.html` line 13: "Numbers to know" now on this page.
- `39_tab_more.html` lines 8 to 10: the three tool cards link here; the "Step N" timings in the later cards belong to the old map and need the lesson's name.
- `README.md`, `src/README.md`, `src/build.sh` (comments), `src/course.md` row 15 and the paragraph "Root", `src/world/README.md` if it names a tool tab.
- Ledger: done by the script.
- Repository files: `pages.json` (new entry, parent the root, prerequisite lesson 14; Notion page to create; at publishing), `OWNERS.md` line 218 (map, simulator, numbers, cases to this page).

## 4. Where the units of the root's Advanced tab live
Made by `root_units.py`, which checks that the named word stands on each page. The word shows that the page treats the subject; it does not compare the sentences. The old illustrative figures (600 against 400 requests a second, 1,000 reads against 600, five uploads among 30 messages) are replaced by the lessons' measured ones.

| Page | Units (ids in the root's ledger) | Count |
|---|---|---|
| the_map_and_the_numbers | 6, 10, 15 to 24, 55, 106, 136, 145, 147, 154, 196 to 198, 209 to 211, 229 to 231, 234, 236, 239 to 243, 245 to 248, 250 to 251, 254 to 257, 259 to 262, 264 to 265, 267 to 285 | 69 |
| dropped | 11, 13, 25 to 28 | 6 |
| topic_swe_and_system_design | 32, 34 to 39, 42, 45, 47 | 10 |
| latency_and_queueing | 50 to 51, 53, 58 to 61, 146, 148 to 149, 202 | 11 |
| scaling_a_database | 63 to 65 | 3 |
| capacity_planning_and_performance | 66, 68 to 69, 71 to 73, 77, 81, 83 to 85, 90, 92 to 93, 95 to 96, 100 to 101 | 18 |
| database_behind_a_service | 86 to 89 | 4 |
| distributed_systems_fundamentals | 104 to 105, 107, 113 to 115, 119 to 121 | 9 |
| partitions_clocks_and_consensus | 108 to 109, 111 to 112 | 4 |
| queues_streams_and_async_work | 124 to 128, 131 to 133, 138 to 139, 141 to 143, 150 to 151, 177 to 178 | 17 |
| reliability_engineering | 153, 155 to 158, 160 to 163, 168, 170, 181 to 188, 191 to 192 | 21 |
| observability | 189 | 1 |
| prefill_decode_and_kv_cache | 201, 207 to 208 | 3 |
| llm_serving_in_production | 203 to 206 | 4 |
| continuous_batching | 212 to 215 | 4 |
| batching_kv_cache_and_scheduling | 220, 222 | 2 |
| caching | 223 | 1 |
| gateways_and_routing | 224, 226, 228 | 3 |
| system_design_case_studies | 237 | 1 |

## 5. Planning notes that still name an old tab
Not shown to a reader; change them when the page is next edited. Under `engineering_foundations/`: `viz_ideas.md` of topic_databases/caching, storage_engines_and_indexes and topic_databases (`src/read/`, with `children_notes.md`), and of lessons 6, 7, 11, 13 and 14; `src/README.md` of lessons 5, 6, 7, 11, 13 and 14; `src/handoff_reliability.md` of lesson 9; comments in lesson 6's `model.py`, `recompute.py` and `l6_data.py` and in lesson 14's `recompute.py`.
