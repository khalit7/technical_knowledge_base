# Source of "Data mixing, curricula and continued-pretraining ratios" (prefix mx2)

Child page of Topic: data-curation-and-datasets. Reuses the old Notion page "Data mixing".

## Build and check
- `sh build.sh`: runs `recompute.py` (every derived number and every check; writes `data/mx2_data.json` and `data/checks.json`), writes `parts/22_js_data.js`, assembles `../index.html`. Links `{{text|url}}`, `{{text|n:<notion id>}}`, `{{text|#t-<tab>}}`.
- From the repo root: `sh html_utils/checkpage.sh <page folder>`, `node <page folder>/src/check_page.mjs` (every control at 390 px dark and 920 px light with reduced motion; embedded data equals `data/mx2_data.json`; the page's JS reproduces `recompute.py` and `scripts/regmix_fit.py`; prose numbers match the data; the 6a animation plays on view, the replay widgets never do) and `node <page folder>/src/check_stages.mjs [shots dir]` (the five 3D stages and the 6a animation: autoplay on view, stop off screen, still under reduced motion, one step-list item per step, splits two columns only at 1100 px and up, every number in the step lists against `window.MX2` and `window.CPT`).

## Data and scripts
- `inputs/`: published tables cut by `scripts/extract_inputs.py` from arXiv HTML text and repos at pinned commits: `pile_table1.json` (The Pile, Table 1), `doremi_weights.json` (DoReMi Table 1 and repo configs at 7cde52d), `regmix_data/*.csv` (RegMix's released runs, MIT, at dd9d1c3), `regmix_1b_mixtures.json`, `smollm3_stages.json` (huggingface/smollm at 438be18), code excerpts `doremi_trainer_py_239_262.txt` and `megatron_helpers_cpp_77_135.txt` (NVIDIA/Megatron-LM at 80781ab). OLMo 2 tables are read from the OLMo 2 paper page's `tables.json` in this repo.
- `scripts/regmix_fit.py`: refits RegMix (linear, LightGBM with the notebook's settings, Data Mixing Laws form) on the released runs; writes `data/regmix_fit.json`. Run with `uv run --no-project --with numpy --with pandas --with scipy --with scikit-learn --with lightgbm`.
- `scripts/snippet_sampling.py` and `.out`: the code shown in Reading section 1 and its real output.
- `scripts/proxy_mix.py`: the tiny-proxy experiment (prep, train, sweep, doremi), designed for reuse by the root's Mixing lab; `scripts/fetch_pools.py` streams the five pools (about 100M characters each, pinned revisions); `scripts/collect_runs.py` writes `data/proxy_runs.json` (pools, the reference run, the DoReMi trajectory, weights and held-out losses); `scripts/run_pending.sh` records the exact commands. Run 2026-10-16: pools, tokenization, natural-share mix, and DoReMi (reference plus Group DRO proxy, 4,000 steps each, MPS, bench lock, about 35 + 52 min). Dropped by the lead's decision of 2026-10-15 (expensive, teaches little): the RegMix-style sweep and the rank check; the page says "not run here" and cites the published results. `data/smoke.json` is the earlier CPU smoke test.
- Large outputs live in the topic scratch (`mix2/`), never in the repo.

## The 2026-10-24 rebuild: what changed and why
Rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`) and **merged with the Continued Pretraining (CPT) page** (`models_and_training/topic_llm_training_and_post_training/continued_pretraining_cpt`), which this page now owns: domain weights and how they are chosen, upsampling and repetition, curricula and anneal mixes, and CPT (domain adaptation, replay ratios, forgetting, learning-rate re-warming, infinite schedules, CMR and D-CPT, recipes).
- **Top**: the core idea in one sentence, a static hero (`25_js_mx2_hero.js`: SmolLM3's three stage mixes from its configs with the WSD learning-rate shape, beside DeepSeekMath's 56/44 CPT mix; markers 1 to 3 for weights, order, CPT), "You need", new terms, the methods table (two CPT rows added).
- **Tabs moved inline** (each explained one mechanism): the measured DoReMi run is now the main visual of 3a (starts at step 0, with a prediction first); the DoReMi toy and its before/after are a closed block in 3a; the mixing-law fitter is inline in 3c (draws lazily when near the screen), its recommendations and coefficients a closed block. The CPT page's forgetting animation (6a), frontier chart (6b), schedule toggle (6c) and CMR calculator (6d) are inline; its Replay toy tab is a closed block in 6b and the D-CPT card a closed block in 6d.
- **Tabs kept**: Token-budget planner (a tool across sections 1, 2, 5) and CPT recipes compared (a dataset view; the "what labs did" summary moved to its top).
- **Depth into closed blocks**: code excerpts (sampling snippet, DoReMi trainer, Megatron blend), the experiment's setup and the not-run box, the refit table, other mixing methods, other stage recipes, the repetition law's limits, CPT's other findings and cost pipelines, mistakes (merged, 12) and interview (6).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `mx2-tab`) with two page additions (an optional tab id for `onRender`, `anim`, `onResize`, used by the planner; a redraw when a `<details>` opens); mode switches reset without playing. `check_page.mjs` part 3 confirms nothing starts by itself.
- **Pointers fixed** while absorbing CPT: "Anneal a toy tab" is now Pretraining Reading section 5; "Pretraining, section 4" for the anneal is now section 5.
- **Images**: none. The page is about mechanisms and mixtures, not a physical object; the canonical figures (RegMix, DoReMi) are rebuilt from released data instead.
- CPT's data and scripts are copied into `cpt/` (`recompute_cpt.py` writes `parts/26_js_cpt_data.js`, identical data to the CPT page's; `cpt/inputs/`, `cpt/toy/train.py`, `cpt/toy/runs/`; the toy corpus is gitignored: English books of the Pretraining toy and German Gutenberg ids 2229, 22367, 5323, 2403, 69327, 34811). The CPT folder itself was not edited except `src/ledger.json`.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 wpm, `audit_pages.mjs`) | 32 min (plus CPT page Reading 19) | 40 min |
| Reading, closed details | 3 min (CPT 1) | 22 min |
| Other tabs, core | DoReMi 4.4 + fitter 2.6 + planner 2.0 (CPT: toy 3.2 + recipes 2.8) | planner 2.0 + CPT recipes 3.6 |
| Visuals drawn in Reading (open) | 5 (CPT 5) | 15 |

Why 40 minutes is right: it carries two former pages (51 min of Reading core and about 66 min across all tabs before) with nothing important lost: weights and epochs, repetition, three proxy methods and their check, loaders, stages, then CPT's forgetting, two levers, schedules and ratio laws. Every core unit is needed for one of these; a fifth of the core words are figure captions. What made the pages long (code, setups, per-method lists, other findings, cost pipelines, mistakes, interview, the toy grid) is closed and optional.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
574 units: core 382, depth 171, fat 21. Units 1 to 346 were drafted from the old page, 347 to 357 added by hand for script-rendered tables and charts (keys in their static captions), 358 to 574 are the CPT page's 217 units (section "absorbed from continued_pretraining_cpt"). The CPT folder's own `src/ledger.json` lists the same 217 units, 212 labelled `owned:` this page and 5 fat, so the merge is checkable there.

## Shape before the rebuild
Child-page method (topic_pages.md Part B): Reading by the subject's own logic (weights, repetition, proxy methods, online mixing and loaders, stages, CPT, local experiment, mistakes, interview), three lab tabs (DoReMi step by step, Mixing-law fitter, Token-budget planner), Further reading. Departures: the running example is The Pile's 22 domains rather than the topic's Common Crawl slice, because every mixing method with public results was run on The Pile; the topic's samples appear in the proxy experiment. The CMR calculator, replay toy, stage animation and anneal split are linked on the CPT and Pretraining pages rather than rebuilt.

## Parts
`01_head.html`, `10_header.html`, `20_read_a` (top, s1) to `20_read_e` (checklist, depth), `21_js_rd_common.js` (template), `22_js_data.js` (generated), `23_js_mx2_rd.js`, `24_js_mx2_rd2.js`, `25_js_mx2_dr.js` (DoReMi measured run and toy), `25_js_mx2_fit.js` (fitter), `25_js_mx2_hero.js`, `26_js_cpt_data.js` (generated), `27_js_cp_plot.js`, `28_js_cp_*.js` (forgetting, frontier, toy grid, schedules, CMR and D-CPT, prose fill), `34_tab_plan.html` + `35_js_mx2_plan.js`, `36_tab_rcp.html` + `37_js_cp_rcp.js`, `39_tab_more.html`, `99_js_tabs.js` (template, storage key `mx2-tab`). `shot_el.mjs` screenshots single cards.

Page size about 505 KB (with the CPT data, 47 KB): RegMix's runs (needed for the in-browser fits) and the measured DoReMi trajectory.

## Topic close (2026-10-24)
The root was rebuilt as a map; this page's Further reading now quotes the root as "31 min, plus 7" and siblings as their headers, and its ledger keys that quoted old times were re-keyed.

## 2026-11-09: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html` (after `01_head.html` in `build.sh`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `mx2-tab`). The page's two old additions to the RD template moved into `21_js_rd_page.js` (`onRender`/`onResize` with a tab id for the planner; a redraw when a `<details>` opens). `build.sh` now writes its em-dash check from octal bytes.
- **Fig. 1 `stg-pile`** (section 1, 5 steps, new; replaces the Table 1 bars as the section's visual, the bars moved into a closed block): The Pile's 22 components as columns of their raw size, the hand weights drawing one stream as flows, the passes each weight implies stacked as layers, a close-up on Wikipedia (1.53% × 1,254.20 = 19.19 GiB, 3.0 passes), and natural shares (1.52 passes each) for comparison. Data: `MX2.pile`, `pile_totals`.
- **Fig. 2 `stg-rep`** (section 2, 5 steps, new): one slab per pass over the same data, height what that pass is worth under Muennighoff et al.'s fitted R_D* (`MX2.muennighoff`), columns at 1 to 64 passes, the ceiling 16.39 U as a glass plate, then the recipes' repetition counts. The slider widget stays beside the prediction in a second split.
- **Fig. 3 `stg-rm`** (3c, 5 steps, new; RegMix's four-item list became its step list): four released training mixtures as bars on plinths, their 1M models' Pile-CC losses, the exponential law fitted here on all 512 runs as a glass plate of exponents, RegMix's released 1B mixture, Table 4's averages. The in-browser fitter keeps its own split.
- **Fig. 4 `stg-bl`** (section 4, 6 steps; replaces the 61-frame 2D blend animation): offline (one pre-mixed shard) against online (a sampler per sample), then the same 60 slots filled by random draws and by Megatron's blend in four stretches of 20 and 40 samples, with count columns against target plates. Sequences from `RD.mx2blend` (unchanged code).
- **Fig. 6 `stg-ty`** (6b, 6 steps, new; the toy grid had been only in a closed block): the replay toy's nine runs as a 3 × 3 bar field (replay across, peak front to back), English loss rise, then German cost on the same scale, the best corner close up. Data: `CPT.toy.summary`.
- **Fig. 5, the 6a forgetting animation** (2D, 9 steps): the caption carousel became the step list `sx-fg` (its texts are written per mode by `28_js_cp_fg.js`); it autoplays on view.
- **Long replays made widgets** (`auto:false`, opening on their last frame): the measured DoReMi run (3a), the DoReMi toy (closed block), the planner's two-orders animation.
- **Splits**: the idea with the hero; 1 (stage); temperature and UniMax (slider); 2 (stage) and its prediction (slider); 3a three splits (measured run, before/after, the published weightings); 3c (stage) and the fitter; 4 (stage); 5 with the SmolLM3 chart; 6a (Fig. 5); 6b (stage) and the frontier; 6c schedules; 6d the CMR calculator. Full width: new terms and the methods table, 3b, 3d, the SmolLM2 and OLMo 2 tables, the CPT stage boxes, the corrections, 6e, 7, the depth section, and the planner and recipes tabs (reader-driven tools used across the page).
- **Kept 2D**: the hero (SmolLM3's stage shares on a token axis with a schedule shape), the temperature and repetition sliders, every loss curve and trajectory (DoReMi run, toy, 6a), the published-weightings bars, the fitter scatter, the frontier scatter, the schedule toggle, the CMR and D-CPT curves, the tables, and the two tabs: all are curves, scatters, log axes or tables.
- **Checks**: `check_stages.mjs` (new, from Production eval engineering's); `check_page.mjs` part 3 inverted (6a plays on view, the widgets never do, nothing under reduced motion).
- **Ledger**: 13 Further-reading keys that began with a minutes figure re-keyed on the words after it; 8 units added for the stages (section "added 2026-11-09"). 582 units: core 390, depth 171, fat 21; problems 0.
- **Length** (`audit_pages.mjs`, 230 wpm): Reading core 9,099 to 10,330 words (39.6 to 44.9 min), closed 5,053 to 5,294 (22.0 to 23.0); other tabs unchanged (2.0, 3.6, 3.9). The growth is the step lists: about 900 words for the five stages and about 300 for the 6a list, whose texts were script-written captions before (not counted then). Visuals drawn in Reading 15 to 20.

## Rebuilt as lesson 11 (2026-12-28 course)
Title: "Mixing sources: weights, repetition and epochs" (pages.json still has the old title; the lead changes it).
Reading time (audit_pages): before, Reading 45 min plus 23 in closed boxes; after, 24 min plus 3 (Advanced about 70, the old
page's sections kept whole). Six core ideas: mixture weights, epochs per source, temperature sampling and UniMax, effective data
(Muennighoff's law), repetition at fixed compute (sparrow's runs), quality-aware upsampling.

**Build.** `bash build.sh`. Parts: `03_ms_css` (lesson CSS, lesson 2's renamed), `04_mx2_css` (the old CSS), `10_header`, Reading
`20_read_a` (opening) to `20_read_g` (checklist and "Summary for later"); Advanced `30_tab_adv_a` (A1 to A3, new), `31_tab_adv_old`
(old mx2-s0, s1, s2, s4, s8, with the three visuals that moved into Reading marked), `32_tab_adv_l12` (mx2-s3, s5: lesson 12),
`33_tab_adv_l13` (mx2-s6, s7: lesson 13), `33_tab_adv_z` (copies of the corpora page's pc-s6 and the quality page's qc-s9);
`34_` planner, `36_` CPT recipes, `38_tab_mix_*` (the root's Mixing lab, mx-s0, s1, s5), `39_tab_more`. `lesson/make_adv.py`
writes 04_, 24_ to 28_ (old scripts, RD.onRender made RD.onRenderAdv), 31_ to 33_, 38_ and 54_ from `old/parts/` (the October
page's parts), the root's parts and the two other pages (read only). JS: `30_js_ms_figs.js` (sources, four Pile weights,
repetition chart, keep-share calculator); window.MS is `data/l11_data.json`.
Prose numbers `@@key@@` come from `data/l11_facts.json`, written by `runs/make_data.py` (world venv). Section 5's tables are
generated; the sentences that read the results go in `runs/rep_text.json` (keys results, verdicts, cap, recap, sum, adv), used
only once no run is pending; then `make_data.py` and `build.sh`. Reading times: `lesson/times.json`.

**Runs.** `runs/`: `sources_in_pool.py` (host groups in FineWeb rows), `make_subsets.py` (nested sets of FineWeb rows, seed 11,
read 2 to 16 times in 160M tokens; 1,003 held-out rows, seed 12), `train_l11.py` (the world's train.py unchanged plus the
held-out reference set), `eval_ckpt.py` (fineweb_s0's saved model on the held-out rows), `gpu_queue.sh` (card 1, lock gpu1,
lowest priority), `unimax.py`, `dprime.py` with their outputs. The 1-time arm is the world's fineweb_s0..s2.

**Checks.** term_order 0 (29 terms, `terms.json`); ledger 0 problems (622 units: core 52, depth 549, fat 21; `lesson/relabel_ledger.py`);
checkpage fail=0; `node src/check_l11.mjs` ok (also on a test copy with made-up results to see the chart drawn); cut_tables ok at
1280 and 1400; verify_layout: three problems, all in the copied tabs (planner, Mixing lab, CPT recipes), as before.

### 2026-12-30: early expert read (fix list 1)
Applied without new runs: k is a share of tokens (lesson 7's top 10% of pages is 18.2% of tokens); D′ "alone, at fixed model
size" with the full law's discount of weights in a closed aside (`runs/full_law.py`); the exponential form is assumed, R* fitted
on 182 runs; document shares labelled "trained on" with held shares beside; DoReMi's 9.19% "probably" padding; paper hosts
widened (`runs/sources_in_pool.py`; papers now 282 pages, 410,725 tokens); dated correction notes on six copied units
(`lesson/make_adv.py`, class ms-corr); a personal work detail removed from the lesson 13 copy, its old part and the ledger;
`make_data.py` adds verdicts for 16 times against fresh 105.8M and 8 times against fresh 132.5M, and a held-out floor (the
two 16-time seeds' spread). RegMix's released CSVs (`inputs/regmix_data/`): MIT licence, as the repository at dd9d1c3 states.

### 2026-12-31: the runs
All 8 jobs ran on card 1 (lowest priority, gpu1). `runs/write_rep_text.py` writes the sentences that read them (`runs/rep_text.json`,
every number read from `data/l11_data.json`); run `make_data.py`, then it, then `make_data.py` again. The subsets' token files
were deleted after the runs (rebuild with `runs/make_subsets.py`).
