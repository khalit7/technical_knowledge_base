Source of the interactive HTML on the Notion page "Contrastive and self-supervised learning" (child of Topic: ml-fundamentals).

## Rebuilt as lesson 14 (2026-12-22 course)
Lesson 14 of the ML fundamentals course (Part 4, one of its three wider lessons). Plan: `lesson_plan.md`. Tabs: Reading (new, from zero), Advanced (the Reading tab below, whole, with its ids), Further reading.

| | Before | After |
|---|---|---|
| Reading | 31 min, plus 8 closed | 34 min, plus 9 closed |
| Advanced | none | 34 min, plus 8 closed |
| Further reading | 2.4 min | 2.7 min |

- **Moved to the lesson**: the MAE photograph (`#mk-card`, section 7; its I-JEPA half stays in Advanced as `#ij-card`, `25_js_ijepa.js`). All other figures and labs stay in Advanced.
- **Corrected in the older text**: BERT was labelled "masked-LM only" (it was also trained on next-sentence prediction); ln 4,096 was called the most a SimCLR batch can certify (one positive among 4,096 candidates; SimCLR has 8,191, chance level ln 8,191 = 9.0); LeWM's venue dropped (arXiv names none); "an encoder suffices"; "in 2026 the standard" replaced by a dated example.
- **Ledger**: 271 units (201 core, 29 depth, 41 fat), problems 0; keys of 6 reworded sentences renewed.
- **Files**: `compute.py` (all measured numbers; writes `out/numbers.json` and `parts/22_js_ct_data.js`), `build_it.py` (printed code; `out/blocks.json`), `page_text.py` (maths and code into the page), `terms.json`, `23_js_ct_figs.js` (figures), `22_js_adv_on.js` and `49_js_adv_off.js` (the older scripts register for the Advanced tab).
- **Checks**: `check_numbers.py`, `check_lesson.mjs` (the lesson); `check_core.mjs` + `recompute.py`, `check_page.mjs`, `check_stages.mjs` (Advanced).
- **Build**: `bash src/build.sh`. After a change to `compute.py` or `build_it.py`, run them first with the course's venv (CPU).
- The 100% of section 3 is for wordings never paired but each seen in training; a wording never seen gets 15% (the protocol of lesson 6, `without_labels/src/compute.py`; `compute.py` stops if the two lessons disagree).

**Round 1 (2026-12-22, newcomer and expert).** Section 5 compares runs in which only the number of strangers differs (20 starts); section 6 has all three parts of VICReg; section 8 has a fair fine-tuning recipe (last layer first), the collapsed encoder and 40 runs; "teaches what the halves share, lets the rest go" became "strong" and "faint". H1: "Labels for free: pairs, embeddings and self-supervised learning".

**Round 2 (2026-12-22, newcomer and expert).** The collapsed encoder's high hit rate is explained in section 2, where it is first met; section 6 works the price for moving together by hand; section 5 measures how the groups form (pushes before the first step); the advice on fine-tuning is split by whether the pairs shared the question, in the same words in section 8, the summary, the table, Part 4's problem and the interview. `compute.py` section 5 holds the side tests: VICReg's weight, those pushes, and why last layer first loses on the product (98% of the 30 labels right after its time alone; 63% with small steps, 68% with full ones).

**Round 3 (2026-12-22).** Subtraction: section 8 gives its rule before the product table and says that from scratch was at least as good as fine-tuning there at every size (the same in the summary, the table, Part 4 and the interview); why last layer first loses, and why a finished group stops closing up, are closed asides; VICReg's three parts are named once, and the third ends with its number.

**Round 4 (2026-12-22).** Section 6 computes VICReg's whole loss once, for three encoders side by side, and names what to print without labels (tested in `compute.py`, section 5). The third part's weight is now written for the average over the two halves of the pairs: 0.1, 0.4 and 2 are the 0.05, 0.2 and 1 of rounds 1 to 3; the runs are the same. Section 8 cites SimCLR's table 8 for when fine-tuning pays. `compute.py` takes its thread count from `OMP_NUM_THREADS`.

**Round 5 (2026-12-22).** Section 6 made small: one idea (a price on collapse itself), one calculation (one number over four messages), three rows of results; the third part of VICReg and the reason for 0.25 are a closed aside, the count of directions is in Advanced ("What to print without labels").

**Rounds and publishing.** Six review rounds (newcomer and expert), final polish, expert check of the polish; every section ended at 4 or 5 of 5. Reports: `src/review/`.

**Final polish (2026-12-22).** Section 6 says on the main line what the third part charges for; section 5 gives the pulls as one row of three numbers; section 8 ties the photographs to the rule (marked as our reading).

## The page before the course


Build: `python3 mk_data.py` (only when `inputs/` change), then `sh build.sh` writes `../index.html`. (The header's times are now written in `10_header.html`.)

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (a child page), rebuilt 2026-10-24 to the teaching contract. Tabs: Reading (every visual inline) and Further reading.

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core sentence (two views must land close; something must stop the constant answer; the families differ only in that something), a hero (`25_js_rd_hero.js`, replaced on 2026-11-06 by the stage `32_js_sc_hero.js`: the first 8 real STS-B pairs as a cosine matrix, BERT before and SimCSE after, diagonal outlined), You need, new terms, the families table.
- **Triplet loss in depth (new, this page owns it)**: Hadsell's margin loss, FaceNet's triplet loss with its sourced numbers (margin 0.2, semi-hard definition, about 1,800 exemplars per batch and 40 faces per identity, the collapse quote, LFW 99.63%), and a new lab on the real batch (`26_js_rd_trip.js`: one anchor's 47 negatives on a squared-distance axis with hard, semi-hard and easy zones; margin slider; batch counts: 21 of 2,256 triplets active at 0.2 under BERT, 1 after SimCSE). Then the derived tau to 0 limit (InfoNCE becomes a margin-free hinge on the hardest negative) and the link to Loss functions' ranking section (ListNet top-one = InfoNCE).
- **Tabs moved inline**: One real batch became the InfoNCE section's lab (temperature, batch, gradient bars); its STS table moved to the CLIP and embeddings section. The Collapse lab became the collapse section's lab, its three-seed table and honesty note in a closed block. Both explained one mechanism each.
- **New two-branch diagram** (`27_js_rd_arch.js`, a toggle-compare of one static diagram; replaced on 2026-11-06 by the stage `34_js_sc_arch.js`): SimCLR, MoCo, BYOL, SimSiam, DINO, VICReg, with a comparison table; SimCLR's recipe and MoCo (queue, momentum update) sit under it.
- **CLIP** gets its own paragraph as InfoNCE across modalities (symmetric, 32,768 pairs, learned temperature); CLIP as an encoder is linked to Vision encoders.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `cs-tab`); the page's helpers moved to `22_js_rd_fmt.js` (PF); mode switches no longer start an animation. `check_page.mjs` asserts every animation is still on step 0 after scrolling the page (also under reduced motion).
- **Closed depth**: pretext tasks, SimSiam's batch and epoch numbers, DINO's centre momentum with DINOv2 and DINOv3, V-JEPA and the JEPA origin, the pooling table with the Qwen3 correction and BERT-flow, the family tree, and the collected mistakes (each already shown in the core).
- **Images**: none added. The page is about mechanisms; the MAE section already uses a real photograph with real reconstructions. Paper figures (DINO attention maps) carry the arXiv default licence, not reusable.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core | 22.2 min (5,103 words) | 26.7 min (6,134 words) |
| Reading, closed details | 1.0 min | 8.1 min |
| Other tabs, core | One real batch 4.3 + Collapse lab 3.5 = 7.8 min | none |
| Core total, excluding Further reading | 30.0 min | 26.7 min |
| Visuals in Reading | 5 | 13 |

Why 27 minutes is right: the core now carries what two lab tabs held, plus two units this page owns and did not teach (the triplet loss in depth, and the six two-branch designs side by side), and still comes out 3 minutes shorter than the old core total. About a fifth of the core words are the labs' own captions, counters and sentence labels. Per-item tables, lineage, published ablation numbers and the mistakes list are closed.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
259 units: core 191, depth 28, fat 40. 238 were drafted from the old page by `ledger.py init`; 21 were added by hand for the new triplet content and for script-rendered tables (STS table, collapse table, family tree), whose keys sit in static captions. Fat units carry a `note` (fragments merged into a neighbour, wind-ups, pointers to removed tabs, instructions replaced by predict prompts).

Files:
- `parts/`: `20_read_a` to `20_read_d` (Reading), `39_tab_more.html`; one JS part per visual. `20_js_data.js` is generated by `mk_data.py`; `30_js_batch.js` holds the InfoNCE maths (`CSI`); `26_js_rd_trip.js` exposes `CS_TRIP` (batch triplet counts) for the check.
- `real_embeddings.py`: STS-B test cosines, Spearman, alignment, uniformity and mean cosine for BERT-base and unsup-SimCSE-BERT-base under several poolings, and the 48-pair batch. `OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 uv run --with torch --with transformers --with pandas --with pyarrow python real_embeddings.py` (about 3 minutes).
- `real_mae.py`: facebook/vit-mae-base on scikit-image's "chelsea" at 50, 75 and 90% masking. `... uv run --with torch --with transformers --with scikit-image --with pillow python real_mae.py`.
- `train_toy.py`: the digit toys, `sphere` (2-D, three runs; kept as a record, no longer embedded), `sphere3` (3-D output, three runs, the page's Fig. 4; added 2026-11-10) and `collapse` (16-d, eleven runs), three seeds each, 3,000 steps. `OMP_NUM_THREADS=2 uv run --with torch --with scikit-learn --with numpy python train_toy.py sphere|sphere3|collapse` (about 2, 1 and 10 minutes on two CPU threads). `raw_knn.py`: the raw-pixel baseline.
- `inputs/`: `real_batch.json`, `mae.json`, `toy_sphere3.json` (embedded), `toy_sphere.json` (the 2-D record), `toy_collapse.json`, `raw_knn.json`, `collapse_about.html` (the Collapse lab's honesty note).
- `check_core.mjs` + `recompute.py`: the page's InfoNCE losses, top-1, gradients and hardest-negative shares against PyTorch cross_entropy and autograd, every number quoted in the text, the published Spearman figures, derived constants. `node check_core.mjs && OMP_NUM_THREADS=2 uv run --with torch --with numpy --with scipy python recompute.py` (169 checks, 0 failures, now including the hero means and the triplet counts; results in `check/`).
- `check_page.mjs`: drives every control and every animation step at 390 px dark with reduced motion and 920 px light; checks no animation moves by itself, the triplet counts against `recompute.py`, sideways scroll; fails on script errors, NaN, undefined or Infinity (258 checks, 0 errors).
- `viz_ideas.md`: ranked ideas.

- 2026-10-24, topic close: Further reading times set to headers (root 23 min, plus 1; Loss, Evaluation metrics, Activation, Distillation).

## 2026-11-10: the split layout and four 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (after `02_css.html` in `build.sh`), `25_js_s3.js` (after the data and engine parts, before the scenes), `21_js_rd_common.js`, `99_js_tabs.js` (key `cs-tab`). `build.sh` now writes the em-dash test as bytes. Removed: `25_js_rd_hero.js`, `27_js_rd_arch.js`, `22_js_sphere.js` (each replaced by a stage).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea (core, you need, terms) | split | **3D** `stg-hr`, Fig. 1 (replaces the 2D cosine matrix with its toggle) | yes, 3 |
| Reading | The five families | full width | table | no |
| Reading | Pairs and triplets | split | triplet lab, 2D widget (reader-driven) | no |
| Reading | InfoNCE, fact 1 | split | **3D** `stg-nce`, Fig. 2 (new) | yes, 5 |
| Reading | InfoNCE, facts 2 and 3 | split | InfoNCE lab, 2D widget | no |
| Reading | Two branches, SimCLR, MoCo | split | **3D** `stg-ar`, Fig. 3 (replaces the 2D toggle diagram) | yes, 6 |
| Reading | The six designs side by side | full width | table | no |
| Reading | Alignment and uniformity | split | **3D** `stg-sp`, Fig. 4 (replaces the 2D circle animation) | yes, 4 (two modes) |
| Reading | Collapse, BYOL, SimSiam, DINO, Barlow Twins, VICReg | split | collapse lab, 2D widget (16 snapshots, opens on the last) | no (live caption) |
| Reading | Masked modelling | split | 2D animation on the real photograph (`RD.anim`) | yes, 6 per mode (MAE, I-JEPA) |
| Reading | CLIP and embeddings, Depth | full width | tables | no |
| Further reading | | unchanged | | |

**The stages and their data.** Fig. 1 (`32_js_sc_hero.js`): the first 8 pairs of the real 48-pair STS-B batch as an 8 × 8 bar field of real cosines, BERT morphing into SimCSE, row 7's streams as dense as its softmax at τ = 0.05. Fig. 2 (`33_js_sc_nce.js`): anchor 31's 48 real cosines (BERT, then SimCSE), the softmax over them and the gradient shares, three rows in depth, all computed with the page's `CSI` (checked against PyTorch by `recompute.py`). Fig. 3 (`34_js_sc_arch.js`): the two-branch structure as glass plates for six designs, flows for data, gradient and EMA weights, a stop-gradient slab; structural, its numbers are the sourced ones already on the page. Fig. 4 (`35_js_sc_sphere.js`): a new toy run, `train_toy.py sphere3` (the same digits toy with a 3-D output, so the embedding is on a real sphere; about a minute on two CPU threads, three seeds), 24 snapshots grouped into four explained stretches (the long-replay rule), InfoNCE τ 0.5 or 0.2 against positives only.
**Kept 2D:** the triplet lab (points on a distance axis with a margin slider), the InfoNCE lab (sliders, heatmap, gradient bars, loss curve), the collapse lab (heatmaps, per-dimension bars and std curves; its outcome is the point, so it is a widget), the masking animation (the real photograph and the real MAE reconstruction are the content; tiles in perspective would lose them), and every table. No CLIP stage: the page has no real image-text embeddings, and CLIP as an encoder is owned by Vision encoders and the CLIP paper page.
**Text.** The old per-step captions (sphere, masking, two-branch) became the step lists; their numbers are static spans checked against the data by `check_stages.mjs`. The circle's numbers were replaced by the sphere's (uniformity of an even sphere log((1 − e^−8)/8) = −2.08, 5-NN 74.5 to 80.5% over three seeds; the 2-D run's "about 50%" is kept as a record). `check_page.mjs` no longer asserts that nothing plays (inverted: the collapse widget never moves, the masking animation never moves under reduced motion).

### Length judgement
| | Before (2026-10-24) | After (2026-11-10) |
|---|---|---|
| Reading, core (230 words a minute) | 26.8 min (6,167 words) | 31.7 min (7,300 words) |
| Reading, closed details | 8.1 min (1,853 words) | 8.1 min (1,853 words) |
| Further reading | 2.2 min | unchanged |
| Visuals counted in Reading (audit) | 13 | 13 |
The 1,130 new words are almost all step lists (Fig. 1 to 4 and the two masking lists, about 1,250 words), and about 700 of them are not new: the masking, circle and two-branch captions were drawn by script before, so the audit never counted them; the I-JEPA list is an alternative mode a reader sees instead of the MAE one. Genuinely new are Fig. 1's and Fig. 2's steps (one anchor followed through the loss), which give InfoNCE's gradient the picture it lacked. The length is right: every remaining core unit belongs to one of the page's eight ideas.

### Ledger
269 units: core 200, depth 28, fat 41, problems 0. Re-keyed four units for the sphere (64-256-256-3, the even-sphere uniformity, the 2-D record, "Nothing pushes on the right"); the circle's radius offset became fat; ten units added for findings now written in the step lists (Fig. 1 row 7, Fig. 2's pull and pushes and the false negative, Fig. 4's brief collapse, the MoCo queue, three masking steps that were script-drawn).

### Checks
`check_stages.mjs [shots dir]` (from the repository root, about 5 minutes): the four stages and the masking animation at 1400 and 920 px light and 390 px dark: autoplay on view, replay on the sphere's mode switch, one step-list item per step, last steps, stillness off screen and under reduced motion, widgets never moving, splits two columns only from 1100 px, the step lists' numbers (`data-hr`, `data-nc`, `data-sp`, `data-mk` spans) against what the scenes compute, three independent recomputes; writes mid-step screenshots. `recompute.py` now also checks the even-sphere uniformity (closed form and integration), the sphere run's seed accuracies, its collapse, and the stored points' uniformity.
