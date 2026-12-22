Lesson 7 of the ML fundamentals course (course plan: `../../src/course.md`).

## Rebuilt as lesson 7 (2026-12-22 course)
- **Why**: the old Reading assumed the reader knew what a hidden layer is and began at slopes. The lesson starts from lesson 1's four customers and builds the network, the bend, its failures and its modern forms from there. Plan: `lesson_plan.md`.
- **Reading time**: 25 min core and 5 closed before; 35 min core and 6 closed now (30 and 6 before review round 1), for eight ideas instead of a reference. Every section has one worked example; that is the length they need. Advanced 25 min, Activation atlas 3, Inside real models 2.
- **Moved**: the old Reading whole to the Advanced tab with its ids (`#s-*`, `#stg-*`), one line per section saying what it extends. A link to any id opens its tab (`99_js_tabs.js`, from the root page). `#s-out` keeps its heading and points to lesson 1, whose Advanced A6 holds its content (ledger units 109 to 120, `owned`). `#s-mist` stays whole until lessons 4, 8 and 11 take their lines.
- **Corrected in the old text**: GPT-2's layer 6 is the seventh block; Gemma 3's widths are 3.2d to 6d; the gated variants lead ReLU by five to ten times the spread, and plain GLU only ties GELU at 65,536 steps; all-positive inputs push all weights one way for one example, not for a batch; the sigmoid's slope alone divides by at least 4; one ReLU unit, not none, died in the 20 runs at rates up to 0.04; "almost always" and "nearly every" now name the models.
- **Reviews** (reports in `review/`; a section passes at 4 or 5 of 5): round 1, sections 6 and 8 at 3, 5 or more expert errors; round 2, section 7 at 3; round 3, section 6 at 3; round 4, sections 6 and 8 at 3 in part; round 5, section 6 at 3; round 6, all at 4 or 5, passed; polish, no error.
- **Review round 1** (newcomer and expert): the second tent worked with numbers; the two edges with numbers; the feed-forward block introduced before the gated one; 4,000 starts per width instead of 200 (15, 35, 53, 89% solved; 200 had given 23, 30, 51, 88); tanh with eight layers is mostly a matter of its starting weights, the sigmoid's is not; Shazeer's gate without a bend added; Frankle and Carbin's and He's experiments described correctly; the dead-unit chart text in Advanced corrected. Three rows of the width table left the lesson (`inputs/configs_2026-12.json` keeps all seven).
- **Review round 2**: section 6 now rests on 32 runs a row (`deep_starts.py`, `out/deep_starts.json`; 40 s): tanh 0.342 to 0.291 and sigmoid 0.371 to 0.352 with Xavier, ReLU 0.283; four runs a row had misled us (0.381 for the sigmoid). Its bookkeeping of slopes moved to an aside, GELU's bell curve too; the feed-forward block is introduced for a reader who has never seen a language model.
- **Review round 3**: section 6 now says in the main line that the weights multiply along the same road as the bend's slopes, with numbers; `deep_starts.py` also runs two layers 32 times, ReLU without per-weight step sizes (0.475 and 0.377, against 0.285 and 0.282 from a larger start) and the sigmoid with an optimiser that scales up the tiniest slopes (0.378: no rescue).
- **Review round 4**: section 8 works one tiny feed-forward block by hand, plain and gated; its table of model configs moved to Advanced (all seven rows) and five of Shazeer's eight rows are only in the figure there and in the lesson's bars. Tanh's slope at 0 explained by its shape. Why the small start hurts tanh and not ReLU is stated as open: "almost straight near 0" was tested by the reviewer and fails (SiLU and GELU do not mind the small start).
- **Review round 5**: section 6 made smaller. It shows one start (the usual one) with two and eight layers, and says that fading slopes are only part of the gap. The larger start, the slopes before training, the other optimisers and the chains with weights 0.5 and 4, named in rounds 2 to 4 above, went to lesson 8 with their numbers; `deep_starts.py` keeps only what section 6 prints. "One unit beats the line" was one start per inbox (eight starts: 83.4% against 83.1%) and is now "about as well".
- **Final polish**: fading slopes are called "at most part" of why the S-shapes fall behind (tanh fades less than ReLU before training); section 8 is in two parts, the gated unit and the feed-forward block, each with its own box.
- **Ledger**: 215 units: 192 on this page (4 in the lesson word for word, 188 in Advanced), 12 owned by lesson 1, 11 fat (navigation and duplicates, each read again).
- **New files**: `build_it.py` (the printed code), `compute.py` (every new number, `out/`, `parts/22_js_nn_data.js`; 40 s), `configs_2026_12.py` (`inputs/configs_2026-12.json`), `page_text.py` (from lesson 1), `parts/03_nn_css.html`, `parts/20_read_a` to `_f`, `parts/23_js_nn_figs.js`, `parts/30_tab_adv_a` to `_c`, `terms.json`.
- **Checks** (repository root): `python3 html_utils/term_order.py <page>`; `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B <page>/src/check_numbers.py` (tables, sums, code and output of the lesson); `node <page>/src/check_lesson.mjs [shots]` (its figures, the old ids); `check_stages.mjs` and `check_page.mjs` (the older figures, now on Advanced); `node html_utils/verify_layout.mjs`.
- **Not rerun**: `real_models.py` (still PyTorch 2.14). `dead_relu_toy.py` was repeated on 2.16 with the same result.

## The page before the course
Source of the interactive HTML on the Notion page "Activation functions" (child of Topic: ml-fundamentals).

Build: `python3 mk_data.py` (only when `inputs/` change), then `bash build.sh` writes `../index.html`. Page prefix `af`, storage key `af-tab`.

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (a child page). Reading follows the subject's history and logic: in one screen (family table), why a nonlinearity, sigmoid and tanh (saturation, zero-centring), the ReLU family, dead units measured (animation and sweep on a real trained network), smooth rectifiers (GELU forms, SiLU correction), gated units (real-token before/after animation, Shazeer's results), the 2/3 rule (recomputed against configs), inside real models (summary), the output layer (softmax facts, projection-cost correction), common mistakes. Tabs: Activation atlas, Inside real models, Further reading. The parent's five-network variance animation, Training lab and Defaults tab are linked by tab name, not rebuilt.

Files:
- `parts/`: HTML and one JS part per visual; `21_js_core.js` holds every formula and derivative (pure functions); `20_js_data.js` is generated.
- `inputs/`: `real_models.json` (from `real_models.py`), `dead_relu_toy.json` (from `dead_relu_toy.py`), `configs.json` (fields of released config.json files), `source_extracts.txt` (verbatim extracts used on the page).
- `real_models.py`: OPT-125m, GPT-2, SmolLM2-135M on WikiText-2 test; per-layer statistics and two token records. `OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 uv run --with torch --with transformers --with pandas --with pyarrow python real_models.py` (about 25 min on CPU).
- `dead_relu_toy.py`: the digits MLP, 100 runs. `OMP_NUM_THREADS=2 uv run --with torch --with scikit-learn python dead_relu_toy.py` (about 2 min).
- `check_core.mjs` + `recompute.py`: runs the page's JS core, then recomputes everything with PyTorch, autograd and SciPy. `node check_core.mjs && OMP_NUM_THREADS=2 uv run --with torch --with scipy --with numpy python recompute.py` (129 checks, 0 failures; results in `check/`).
- `slope_numbers.mjs`: prints the counters quoted beside the Reading tab's slope figure (`node src/slope_numbers.mjs`).
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check <page>`).
- `check_page.mjs [shots dir]`: drives every control (the gate menu, Shazeer toggles, slope figure, atlas, real-model tab) in headless Chrome, light 920 px and dark 390 px, fails on script errors, NaN, undefined or Infinity, and saves close-ups to `../.shots/x-*.png`. The stages and the motion rules are checked by `check_stages.mjs`.
- `check_stages.mjs [shots dir]` (from the repository root, about 5 minutes): the three 3D stages in every mode at 1400 and 920 px light and 390 px dark: autoplay on view, replay on a mode switch, one step-list item per step, last steps, stillness off screen and under reduced motion, splits two columns only from 1100 px, the 52 numbers written in the step lists (`data-fd`, `data-dr`, `data-gf` spans) against what the scenes compute, and four independent recomputes; writes mid-step screenshots.
- `mk_fold.py`: the points and fits of Fig. 1 (`inputs/fold.json`, `parts/20_js_fold.js`; under a second, `python3 src/mk_fold.py`).
- `viz_ideas.md`: ranked ideas.

## The 2026-10-24 rebuild to the teaching contract
Editing only, no new runs (`.claude/skills/explainer-page/teaching/teaching-contract.md`).
- **Top**: the core idea in one sentence (the slope decides training; gating sets the slope per token), a static hero (`25_js_hero.js`: sigmoid, tanh, ReLU, GELU, SiLU with their slopes on the same axes, dead and saturated regions marked, plus the SwiGLU block), "You need" (root step 2, The transformer from zero, Normalisation and initialisation) and five new terms.
- **New visual inline** (`26_js_slope.js`, the brief's gradient-flow before/after): GPT-2's 3,072 recorded pre-activations of one token through each activation's derivative, as recorded or scaled by 3, with a predict prompt and a closed answer table (`slope_numbers.mjs`). It shows what the prose only said: ReLU passes the least gradient on a real token (88.8% exactly 0) and does not change with scale; tanh and GELU saturate when inputs grow; sigmoid caps every unit at 0.25.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (the old controller in `22_js_common.js` started animations on scroll; it is removed and `22_js_common.js` keeps only `PF`); the two mode switches no longer call `play()`.
- **Predict prompts** on the dead-unit animation and the gated-block animation (with a closed answer: 5.5% near zero in GPT-2's GELU block against 24.2% in SmolLM2's SwiGLU block).
- **Moved to closed blocks**: Leshno et al.'s quote, ReLU's origins, SELU's reproduced fixed point, who found SiLU and Swish's search result, PaLM's and Llama's adoption quotes (a one-paragraph "why gating won" stays in the core), the vocabulary-projection correction (its title stays visible), and the nine common mistakes (one closed block).
- **Deleted as fat**: the "this page owns the details" wind-up, the three-things sentence the core sentence now carries, the "history below" sentence; the root-links paragraph cut to one sentence.
- **Tabs kept**: Activation atlas (a tool the whole page points to) and Inside real models (a dataset view across three models and every layer, summarised in the Reading tab). Their content is unchanged.
- **Images**: none. This is a mechanism page with no physical object; hand-built SVG carries every idea, and no paper figure is the canonical reference that a redraw would not serve better.
- `rtime.py` was removed: the header's reading time is written by hand in `10_header.html` from `html_utils/audit_pages.mjs`.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 21.4 min (4,917 words) | 22.2 min (5,104 words) |
| Reading, closed details | 1.9 min | 4.5 min |
| Activation atlas / Inside real models / Further reading | 3.0 / 2.1 / 2.5 min | unchanged (2.6 min Further reading) |
| Visuals drawn in Reading | 4 | 11 (hero panels counted one each) |

Why about 22 minutes is right: the core grew by under a minute although about 600 words moved into closed blocks, because the page gained what the contract asks for and lacked: the core sentence, a hero, new terms and a visual for saturation, the one core mechanism that had none (about 450 words, a third of them captions and counters). Every remaining core unit in the ledger is needed to understand one of the page's seven ideas (why a nonlinearity, saturation, the ReLU family, dead units, smooth rectifiers, gating and the 2/3 width, the output layer), each with its numbers and sources.

## Knowledge ledger (`ledger.json`, check: problems 0)
206 units: core 162, depth 34, fat 10. 201 drafted by `ledger.py init`, 5 added by hand for the new visuals and terms. Fat units carry a `note`.

- 2026-10-24, topic close: Further reading times set to headers (root 23 min, plus 1); root card's mention of "activations and normalisation compared" updated to the rebuilt root.

## 2026-11-10: the split layout and three 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (after `02_css.html` in `build.sh`), `25_js_s3.js` (after the data and engine parts, before the scenes), `21_js_rd_common.js`, `99_js_tabs.js` (key `af-tab`). The page no longer has any `RD.anim` animation: both 2D animations became 3D stages.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea (core, you need, terms) | split | hero, 2D static (five activations and slopes, SwiGLU block) | no |
| Reading | In one screen | full width | table | no |
| Reading | Why a nonlinearity | split | **3D** `stg-fd` (Fig. 1, new) | yes, 6 |
| Reading | Saturation (table), then the slope figure | full width, then split | slope widget, 2D (reader-driven) | no |
| Reading | The ReLU family | full width | table | no |
| Reading | Dead units, measured | split | **3D** `stg-dr` (Fig. 2, replaces the 2D epoch animation) | yes, 3 / 6 / 4 (three runs) |
| Reading | Across seeds and rates, what to do, OPT | split | learning-rate sweep, 2D | no |
| Reading | Smooth rectifiers | full width | tables, correction | no |
| Reading | Gated units | split | **3D** `stg-gf` (Fig. 3, replaces the 2D strips) | yes, 4 / 6 (two blocks) |
| Reading | Shazeer's results, why gating won | split | Shazeer bars, 2D | no |
| Reading | The 2/3 rule, Inside real models, Output, mistakes | full width | tables | no |
| Activation atlas, Inside real models | | full width (reader-driven tools) | 2D plots | no |
| Further reading | | unchanged | | |

**The stages and their data.** Fig. 1 (`33_js_sc_fold.js`): 60 seeded points in an XOR layout from `mk_fold.py` (illustrative), the least-squares plane (53% right), the hand-set ReLU layer h1 = ReLU(x1 + x2), h2 = ReLU(x1 + x2 - 1), y = h1 - 2h2 as creased sheets, and the cut at 0.5 (100%); without the ReLUs the same weights give a plane (75%). Fig. 2 (`34_js_sc_dead.js`): the three seed-0 runs of `dead_relu_toy.py`, 384 units as columns (height the share of images on, dead flat red), three layers in depth, flows as dense as the live share of the layer they leave; the 31 epochs of each run are grouped into 3, 6 and 4 explained stretches (the long-replay rule). Fig. 3 (`35_js_sc_glu.js`): the recorded " cat" vectors of GPT-2 small layer 6 and SmolLM2-135M layer 15 (first 24 numbers of x and y, first 32 hidden units), weight matrices as glass plates on the floor sized d deep and hidden-width wide from the models' real widths (two of 768 x 3,072 against three of 576 x 1,536, the same 8d² area), the gate applied in place, flows along each projection; the gate menu stays.
**Kept 2D:** the hero and the atlas (curves read best flat), the slope figure (a sorted bar profile, reader-driven), the learning-rate sweep (a scatter on a square-root axis), Shazeer's bars, every table, and the Inside real models tab (per-layer shares are a bar chart). "Inside real models" in Reading stays text: a 3D of per-layer shares would be a bar chart in perspective (viz_ideas AF18).
**Text.** The dead-unit and gated-block captions (script-written before) are now the step lists, with their numbers as static spans checked against the data; the predict prompts say "watch" (the stages play by themselves); "Non-linear" became the opening sentence of Fig. 1's section.

### Length judgement
| | Before (2026-10-24) | After (2026-11-10) |
|---|---|---|
| Reading, core (230 words a minute) | 22.2 min (5,104 words) | 26.7 min (6,134 words) |
| Reading, closed details | 4.5 min (1,036 words) | 4.5 min (1,036 words) |
| Atlas / Inside real models / Further reading | 3.0 / 2.1 / 2.6 min | unchanged |
| Visuals counted in Reading (audit) | 11 | 12 |
About 1,000 of the new words are the six step lists, and most of them are not new: the dead-unit and gated-block captions were drawn by script before, so the audit never counted them. Three of the lists (two more dead-unit runs, the SwiGLU block) are alternative modes, of which a reader sees one at a time (about 540 words), so a reader of one mode per stage reads about 24 minutes. Genuinely new: Fig. 1's six steps (266 words), which give the "why a nonlinearity" bullet the picture it lacked. The length is right: every remaining core unit is needed for one of the page's seven ideas.

### Ledger
212 units: core 167, depth 34, fat 11, problems 0. Re-keyed two units whose sentences changed ("a flat red tile is dead", "both blocks cost 8"); the old strips' colour legend became fat (the stage carries it); six units added for the stages' findings (the folding steps, dead units coming back, the silent and the loud failure).
