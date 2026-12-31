# LLM-graded quality, perplexity and data selection: source

`bash build.sh` writes `../index.html` from `parts/` and the course world's `../../src/world/world_data.js` and `world_draw.js` (read only). It first runs `data/make_old_js.py` (`parts/24_js_lg_old_data.js` from `old/old_data.json`) and `data/make_page_js.py` (`parts/22_js_lg_data.js` from `data/lg_data.json` and `data/fineweb_edu_prompt.txt`), and last `data/fill.py`, which writes every `@@key@@` of the parts from `lg_data.json`'s `text` (so each number in the prose comes from the data; it fails on a missing key). Kind: **lesson** (lesson 8 of the data curation course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; ledger: `ledger.json` (written by `old/make_ledger.py`).

- **Reading**: `20_read_a` (start), `b` (1 data selection), `c` (2 LLM grading), `d` (3 labeller and student), `e` (4 perplexity), `f` (5 DSIR), `g` (6 LESS), `h` (7 ensembles), `i` (8 the contest), `j` (checklist, Summary for later; closes the tab). Ids and classes `lg-*`; CSS `03_lg_css.html`; figures `30_js_lg_figs.js`.
- **Advanced**: `35_tab_adv_a` (A1 to A4, ours), `36_tab_adv_b` (A5 to A11 taken over); the taken-over figures are drawn by `31_js_lg_old.js` from `24_js_lg_old_data.js`.
- **Further reading**: `39_tab_more.html`.
- **Data** (`data/`): `make_data.py` (world venv: numpy, pandas, scipy) reads the lesson's work folder (`$L8`, default `~/kb_data/data/l8`) and the world (`$DC_WORLD`) and writes `lg_data.json`. Not run by the build.

## The lesson's runs (work folder, outside the repo)
The Python scripts are copied in `runs/` (same files, so the line numbers the page quotes match); the GPU queue shell scripts stay in the work folder (machine-specific). Scripts in `$L8/scripts/`, outputs in `$L8/out/`, logs in `$L8/logs/`; GPU work on card 1 under lock `gpu1` (owner `dc-l8`), holds of at most 24 minutes.
- `build_pool.py`: the pool = the world's WET pipeline (`ids/first_wet/minhash.kept.parquet`), 208,398 pages, 294,037,036 tokens (page tokens plus one end-of-text), and a random sample of 20,000 pages (seed 0) for the labeller.
- `grade.py` (inference venv, vLLM): Qwen/Qwen2.5-7B-Instruct revision a09a3545 with FineWeb-Edu's prompt (HuggingFaceFW/fineweb-edu-classifier revision 284663cb, `utils/prompt.txt`, sha256 cb09c2b9...), pages clipped to 1,500 labeller tokens, greedy, 300 new tokens at most; score = the last "Educational score: N" in the reply.
- `scores.py edu`: the FineWeb-Edu classifier (same revision, Apache-2.0, model.safetensors sha256 27fbfe65...) over the pool: its own score and the frozen encoder's CLS vectors (first 512 tokens). `scores.py ppl`: mean loss per token of the world run `fineweb_s0`'s saved sparrow on each page's first 1,024 tokens.
- `student.py`: head Linear(768, 768), tanh, Linear(768, 1) on the frozen vectors, mean squared error, AdamW 3e-4, batch 256, 20 epochs, split 16,000 / 2,000 / rest (seed 0), epoch kept by validation error.
- `dsir.py`: DSIR as p-lambda/dsir commit 4802a1c (see its docstring); target = the world's 3,000 raw Wikipedia articles minus the 823 of the reference set. `dsir_example.py`: the two worked pages.
- `select_recipes.py`: each recipe keeps pages in its score order until 53,585,223 tokens (the world's `first_wet_q`); writes the token files to the lesson's overlay world `$L8/w` (symlinks to the world's read-only folders, own `tok/` and `runs/`).
- `seen.py`: which FineWeb rows the reference sparrow read (replays `tokens.stream`'s seeded order), and which pool pages they are.
- Training: the world's `train.py` with `DC_WORLD=$L8/w`, 160M tokens, 8 evaluations; jobs in `$L8/jobs.txt`.

## Units taken over from older pages (not edited there)
| Here | Source page, id | What |
|---|---|---|
| Reading section 3, `#qc-llmg` | `quality_classifiers_and_data_selection`, `qc-s4` | the labeller and student diagram (FineWeb-Edu and Nemotron-CC rows) |
| Reading section 6, `#qc-grad` | same page, `qc-s8` | the gradient alignment figure (illustrative) |
| A5, `#qc-nemo` and the six-classifier table | same page, `qc-s4` | FineWeb-Edu step by step, Nemotron-CC rebuilt on 1,000 documents, six more LLM-graded classifiers |
| A6, `#qc-qwen` | same page, `qc-s6` | perplexity filtering with Qwen3 and Pythia measured on one WARC |
| A7, `#qc-dsir` | same page, `qc-s7` | DSIR toward three targets, the length effect and its correction |
| A8, `#q-cc-hist` | topic root, Quality lab `q-s8` | CCNet perplexities of 2,617 documents, Qwen3-0.6B, agreement on 50,000 FineWeb rows |
| A9 | same page, `qc-s8` | LESS step by step |
| A10, `#qc-rep-*` | same page, `qc-s9` | the repetition calculator (unique tokens, epochs, effective data) |
| A11, `#q-nemo-dclm`, `#q-nemo-edu` | topic root, Quality lab `q-s7` | Nemotron-CC levels scored by DCLM and FineWeb-Edu |
| A12, `#rd-smol-bars` | topic root, Reading `rd-s5` with its Fig. 4 | quality models, the overlap of two classifiers, quality against unique tokens; SmolLM2's FineWeb-Edu against DCLM bars |
| A13 | `quality_classifiers_and_data_selection`, `qc-s13` | provenance of the dropped 50,000-row run; four interview questions |

The older quality page's `qc-s11` (DCLM's benchmark) is already lesson 2's A7, so it is not repeated here. Lesson 7 keeps copies of `qc-s4`, `s6`, `s7`, `s8`, `s9`, `s11`, `s13` and the root's `rd-s5` until this lesson is published, then drops them; this page owns them.

Claims of the older text corrected in place, each marked "corrected" with its date: FineWeb-Edu's "10x" is against Matrix (7.9x); the 16-epoch figure is where repeated data's value decays, not a cutoff; the "F1 82%" is the macro average (the card's matrix gives 68% pass-class, 83% macro); the root's 29.0 Core belongs to DCLM's 154M-model perplexity filter, not to CCNet. Old fragments as read: `old/frag/` (cut from the committed pages on 2026-12-28).

## Built as lesson 8 (2026-12-28)
All 8 lesson runs finished on 2026-12-31 (seed 0 on 2026-12-30, seed 1 on 2026-12-31, card 1, about 11 minutes each). Because the LLM-graded row's two C4 seeds disagreed (1.518 and 1.469), a third seed of it (l8_edu_s2) and of random pages (first_wet_r_s2, in the lesson's overlay on the world's own token file) were added the same day. Results (means; random pages and LLM-graded over three seeds, the rest over two; verdicts by the course's noise-floor rule, at least 3 spreads, gap in spreads in brackets):

| recipe | C4 bpb | HellaSwag | ARC-Easy | PIQA | SciQ |
|---|---|---|---|---|---|
| random | 1.441 | 0.270 | 0.296 | 0.536 | 0.586 |
| fastText | 1.530 worse (7.8) | 0.267 | 0.309 better (3.1) | 0.539 | 0.572 |
| LLM-graded student | 1.477 cannot tell (1.3; seeds 1.518, 1.469, 1.445) | 0.270 | 0.314 better (4.4) | 0.541 | 0.588 |
| perplexity, low | 1.521 worse (7.0) | 0.275 | 0.301 | 0.561 better (4.3) | 0.611 |
| perplexity, middle | 1.445 | 0.269 | 0.301 | 0.535 | 0.583 |
| DSIR toward Wikipedia | 1.428 | 0.273 | 0.302 | 0.532 | 0.593 |

Unmarked cells are "cannot tell". Contrasts (Advanced A1): DSIR better on Wikipedia bpb (6.3 spreads); fastText and the low band worse there. The six contest prose keys (race_prose, race_recap, race_summary, ppl_summary, adv_meas_cap, adv_meas_prose) were written from these numbers; every number in them is a key from make_data.py (m_, s_, v_, pcd_).

Final checks (2026-12-31): checkpage fail=0, term order 26 terms 0 problems, ledger 216 units (core 13, depth 196, fat 7) 0 problems, cut_tables ok at 1280 and 1400, verify_layout 0 problems (A8's histogram moved into a split; the contest table made full width), reading time (audit_pages) 33 min core plus 18 min in closed asides on the Reading tab, 35 min on the other tabs (after fixlist_v7). To reach that, the "At scale" boxes, FineWeb-Edu's prompt, the three-labeller story, the student comparison, FinePDFs-Edu's cut, CCNet's bands, LESS's four steps and Nemotron-CC's levels moved into closed asides (nothing dropped). check_stale waits for the page's pages.json entry.
