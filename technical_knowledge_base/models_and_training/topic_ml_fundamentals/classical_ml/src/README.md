# src: Trees, forests and boosting (lesson 5; until 2026-12-22 "Classical ML")

Page prefix `tb` for the lesson, `rd-` and `stg-` for the older parts in Advanced; storage key `tb-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links and the printed code with its real output (`page_text.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (numpy, scikit-learn, lightgbm, torch, CPU, about two minutes) runs `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_tb_data.js`.
- **Benchmark board**: `inputs/tabarena/*.csv`, version 0.1.9.35 of 18 December 2026, read 22 December; `data/mk_data.py` packs them into `parts/31_js_data.js`. After a new download, also update section 8, Advanced A5 and the arena part of `compute.py`.
- **Figures of the lesson**: `parts/23_js_tb_figs.js`. **Older figures**, now in Advanced and the lab: `parts/30` to `51`; `29_js_adv_on.js` and `69_js_adv_off.js` register them with the Advanced tab instead of Reading. `99_js_tabs.js` opens the closed tab that holds a link's target, so old links such as `#stg-sv` still work.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py` (sums, tables, code output), `node <page>/src/check_stages.mjs [shots dir]` (Reading, all tabs), `node <page>/src/check/check_adv_stages.mjs [shots dir]` and `node <page>/src/check/check_controls.mjs <page>/index.html` (the older figures; minutes each), then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (reports only the buddy's `kb_index.json`, which a local file cannot fetch, and the lab's canvas, a full-width tool).

## Rebuilt as lesson 5 (2026-12-22)
- **Why**: the page was a reference for ten methods. The course needs one lesson that starts where lesson 1's line got stuck and answers one question: how does a program find good questions by itself?
- **Order**: a tree by hand (1), how it finds its question (2), why one is not enough (3), two repairs (4 forest, 5 and 6 boosting), settings (7), trees against networks (8), which clues count (9).
- **Moved whole to Advanced**: the tree on tumours (A1), bagging and boosting on crash data (A2), XGBoost, LightGBM and CatBoost (A3), searches (A4), benchmarks (A5), SVM (A6), the methods side by side (A7), mistakes (A10). A11: how the lesson's numbers were made.
- **Given to lesson 6** (`without_labels`, when it went live, 2026-12-22): nearest neighbours, clustering, anomaly detection, PCA with t-SNE and UMAP (A9 to A12 until then), with their scripts (old `38_js_sc_pca`, `44`, `45`, `46`, `48`), engine functions, data and checks. Compared unit by unit first: lesson 6 has all of it, in places corrected. Here A9 is a pointer that keeps the old ids (`#rd-knn`, `#stg-pc` and so on); the engine keeps kNN for the lab. Old A13 and A14 are now A10 and A11. `inputs/faithful.csv` is no longer used here.
- **Given to lesson 1**: linear regression, logistic regression and naive Bayes; A8 is a pointer.
- **Corrected**: the out-of-bag share (36.8%), scikit-learn's default for regression forests, what the hinge loss estimates, "more trees never hurt" (on average), the wording of Probst and others, `SVC(probability=True)` (deprecated since 1.9), KMeans `n_init`, the start of t-SNE.
- **Words and letters**: "clue" for feature, "question" for split, "right" for accuracy, "rounds" for boosted trees; q, y, p and z as in lessons 1 and 2, no other letter in the main line.
- **Losses**: a pure leaf that is wrong has an infinite loss, so section 3 counts "wrong, though it was certain" instead. The loss after 1,000 full steps is printed as "above 4", because its value depends on where the probability is clipped.
- **Chosen examples** (disclosed in A11): inbox seed 2 in section 2, the two inboxes of 400 in section 3, seed 1 in Build it. Everything else is an average of eight inboxes.

| Reading time (230 words a minute, `audit_pages.mjs`) | Before | After |
|---|---|---|
| Reading, main line | 29 min | 31 min; 35 after the review rounds |
| Reading, closed asides | 8 min | 4 min; 5 after the review rounds |
| Advanced | none | 30 min, plus 8 closed; 23, plus 6 after the hand-over to lesson 6 |
| Boundary lab, Further reading | 4 min | 4 min |

## Reviews
Reports in `review/`. A section passes at 4 or 5 of 5 with no core step misread and no error left.

| Round | Newcomer | Expert |
|---|---|---|
| 1 | every section 4 or 5 | 6 errors |
| 2 | sections 5 and 7 at 3 | errors fixed |
| 3 | section 8 at 3 | small points |
| 4 | passed: 5, 6, 8 at 4, 7 at 5 | no wrong number |
| polish | not read again | 2 wording errors, fixed |

## Review round 1 (2026-12-22)
- **Section 2, the summary, A11**: the question about marks was one inbox's; it is now told with four questions in a row, where all eight trees ask it.
- **Section 5**: why a tree when the errors are known; the leaf rescaled into a step for the score, in the main line.
- **Section 7**: both knobs really vary in the game (25 step sizes, 7 penalties); before, the penalty was held at 1.
- **Section 8**: what the points mean, by how much the trees lose, what the trees in the table had cost.
- **Words**: "penalty on leaf values", since lesson 4 uses "price" for what a mistake adds to the loss.
- **Corrected** (expert): the third and fourth tree, "least of six methods", SHAP's shares, scaling, TabM-A.

## Review round 2 (2026-12-22)
- **Section 5**: the rescaled leaf is two sentences in the main line; the aside is complete, with a check of the factor q × (1 − q).
- **Section 7**: map, then game, in plain order, on all eight inboxes; ranges of the knobs in A11.
- **Section 8**: advice first; the error gap for all four sizes.
- **Section 6**: what the penalty and `min_child_weight` add up for yes or no.

## Review round 3 (2026-12-22)
- **Section 8**: one measure in the main line, the error gap (the board's improvability), with the leader and an open model named; points and expected wins are in A5. The best trees are now the ones with the smallest gap.
- **Section 5**: one yes-or-no round by hand in the main line; the aside keeps the factor and the no side. Why many small trees and not one larger one.
- **Sections 6 and 7**: `early_stopping(50)`, CatBoost's knobs, leaves against depth; one recipe for real use, with ranges.

- **Polish**: in section 5 the reason for the division stands before the numbers; section 7 has the ranges of the TabArena paper (table C.2); section 8 gives speed and gap of the same CatBoost.

`check_ml.mjs`, `check_search.mjs`, `hero_numbers.mjs` and `recompute.py` were not run again in these rounds; they were after the hand-over to lesson 6, on the smaller engine and data, with the same results.

Ledger: the 209 units of the old page, core 101, depth 36, fat 16, owned by lesson 6 44, by lesson 1 11 and by Regularisation 1.

---

# The page before the lesson (kept for the engine, the data and the older figures)

Section numbers and tabs below are those of the old page; `40` to `51` and the four stages are now drawn in the Advanced tab, `check_stages.mjs` of that time is `check/check_adv_stages.mjs`.

## Shape

`.claude/skills/explainer-page/page-kinds/topic-child.md` (a child page). Reading follows the subject's own logic: in one screen (the map and a "how it decides / assumes / strong / weak" table), then 1 linear models and naive Bayes, 2 trees, 3 ensembles (bagging, boosting, XGBoost / LightGBM / CatBoost), 4 the dated benchmark evidence, 5 SVMs, 6 kNN, 7 clustering, 8 anomaly detection, 9 dimensionality reduction, 10 hyperparameter search, common mistakes. Tabs: Reading, Boundary lab, Further reading. One departure: the benchmark section (4) is a dated leaderboard view inside Reading rather than a data tab, because it answers one question of this page and the parent root already links the evidence at comparison level.

Not rebuilt, linked instead: the parent's comparison-level summary (Reading, "Beyond one network"), its "When training goes wrong" tab (where the deleted Debugging training page went); the margin view of hinge against logistic and exponential losses (Loss functions); ridge and lasso geometry (Regularisation); calibration of a real naive Bayes model and rare-positive precision-recall (Evaluation metrics); Newton steps and XGBoost's worked leaf example (Calculus and optimisation for ML); ANN indexes (Embeddings and vector search).

## Engine and checks

`parts/30_js_ml.js` (`window.ML`) implements CART trees (sklearn's float32 inputs, midpoint thresholds and its own feature-drawing generator, so ties break identically), bagging and random forests, gradient boosting (log-loss with the Newton leaf update, and squared error), L2 logistic regression (Newton), kNN, a C-SVC by SMO with libsvm's second-order working-set selection, Lloyd's k-means, k-means++, full-covariance Gaussian mixtures by EM, DBSCAN (sklearn's stack order), PCA by Jacobi, and a Gaussian process with expected improvement. `SK_SEEDS` holds the first 300 draws of `np.random.RandomState(0).randint(0, 2**31 - 1)`, the per-tree seeds scikit-learn uses.

| Check | Result |
|---|---|
| `check/ref_sklearn.py` then `node check/check_ml.mjs` (writes `check/summary.json`; `check/ref.json` is 3.4 MB and gitignored, regenerate it) | trees identical at every depth on all five datasets; kNN identical; logistic regression within 1e-7; gradient boosting identical with depth 1, within 0.035 log-odds with depth 3 (floating near-ties); bagging identical except one tree at one grid point on two datasets; SVM decision values within 0.013 of libsvm, identical support-vector sets in 24 of 30 settings (the rest differ by one or two borderline points); mcycle tree, bagging and boosting identical (1e-13); k-means 1e-15; GMM 1e-15 after 1, 5, 30 iterations; DBSCAN labels identical; PCA ratios 1e-15 |
| `node check/check_search.mjs` | Bayesian-optimisation paths equal to the NumPy port for 3 seeds, 40 of 40 steps each |
| `recompute.py` (`inputs/recompute.json`) | every number quoted in prose, from scikit-learn: tree depth accuracies, mcycle errors (tree, boosting, sklearn forests over 5 seeds), SVM C sweep, PCA, surface statistics, grid values, BO distributions |
| `sh html_utils/checkpage.sh <page folder>` | fail=0, emdash 0, errbox 1 |
| `node <page>/src/check/check_controls.mjs <page>/index.html` (from the repo root): every control in 390 px dark and 920 px light, every animation stepped to its end, every lab model and slider extreme, then reduced motion | clean: no errors, no NaN / undefined / Infinity, no sideways scroll; the 2D step animations play once in view (2026-11-06; inverted from the old never-autoplay assertion), the search widget does not, nothing moves under reduced motion |
| `node <page>/src/check_stages.mjs [shots dir]` (from the repo root, about 5 minutes) | the four 3D stages and two step animations play on view, step to the end with one list item per step in every mode, stop off screen, never move under reduced motion; the search widget never plays; splits two columns at 1400 px; every step-list number (data-tr, -en, -sv, -pc, -if spans) equals the scenes' data, and against scikit-learn (recompute.json) where it has one |
| `node check/hero_numbers.mjs` | the hero caption's numbers (`check/hero_numbers.json`) |
| `python3 html_utils/ledger.py check <page>` | problems 0 |

## Data (all small, in `inputs/`)

| File | What |
|---|---|
| `datasets.json` (`data/prep.py`) | five 2-D classification sets (four synthetic, labelled; Wisconsin breast cancer, two features, real), mcycle, Old Faithful, UCI Wine, three clustering sets |
| `svm_digits_surface.json` (`data/svm_surface.py`, about 22 min on 2 cores) | 5-fold CV accuracy of an RBF SVC on sklearn digits over 41 x 37 (C, gamma) |
| `tabarena/*.csv` | TabArena v0.1.9.4 leaderboards (models, imputation off) and BeyondArena by size, downloaded 3 October 2026 from huggingface.co/spaces/TabArena/leaderboard |
| `mcycle.csv`, `faithful.csv` | Rdatasets mirrors |
| `recompute.json` | outputs of `recompute.py` |

`data/mk_data.py` packs them into `parts/31_js_data.js` (`window.CD`). Python: `uv run --with scikit-learn`.

## Parts

`01_head.html` (CSS shared with the siblings plus this page's), `10_header.html`, `20_read_a.html` (the idea in one screen and sections 1 to 4), `20_read_b.html` (5 to 10, mistakes), `50_tab_lab.html`, `59_tab_more.html`; JS: `21_js_rd_common.js` (the explainer-page skill template: RD helpers and the step controller, never autoplays), `22_js_rd_fmt.js` (this page's number formats), `30_js_ml.js`, `31_js_data.js` (generated), `32_js_plot.js` (canvas helpers), `33_js_models.js` (fit and draw one of seven classifiers), `34_js_rd_hero.js` (the hero: three model shapes on the same points), `40` tree depth animation, `41` one tree / forest / boosting animation, `42` leaderboard bars, `43` SVM C sweep animation, `44` distance concentration, `45` clustering animation, `46` PCA raw against standardised, `47` search animation, `48_js_rd_iso.js` (isolation forest stepper on Old Faithful), `51_js_lab.js` (ids `lb-`), `99_js_tabs.js` last.

Size: about 270 KB, of which 117 KB is data.

## The 2026-10-24 rebuild to the teaching contract
What changed and why (`.claude/skills/explainer-page/teaching/teaching-contract.md`):
- **Top**: the core idea in one sentence, a new hero (logistic regression, a depth-3 tree and boosting with 100 depth-2 trees fitted to the same points, live, data selectable; on circles 50.0%, 88.3%, 98.3% held out; on the real tumours the line already wins, 90.6% against 90.1%), "You need" and new terms. The paradigm map moved to a closed block.
- **New visuals inline where a mechanism had none**: naive Bayes double counting (static bars, derived 75%, 90%, 96.4%); level-wise against leaf-wise tree growth (static SVG, XGBoost depthwise and max_depth 6 against LightGBM num_leaves 31); an isolation-forest stepper on the real Old Faithful eruptions (one random tree isolating the most and least anomalous eruption, then the score over 100 trees on samples of 256). CM10 in `viz_ideas.md`, rejected before, is now built: the contract asks for a visual for every mechanism.
- **No autoplay**: the template controller replaces the old one (which played on first view); mode switches in the ensemble, SVM, clustering and search animations now reset to step 0 instead of playing. `check/check_controls.mjs` confirms it.
- **Moved to closed blocks** (depth, not fat): every "checked against scikit-learn" provenance line under a card, the leaderboard reading notes, the four studies' quotes (the three Grinsztajn reasons stay in the core prose), XGBoost's objective, leaf weight and gain with the Huber correction, the SVM cost, Platt and solver details, the clustering comparison table, the other anomaly detectors, the search-surface analysis.
- **Ownership**: ridge, lasso and elastic net are reduced to one clause and a link to Regularisation (ledger unit owned there); calibration and rare-positive evaluation stay linked to Evaluation metrics; SVD and projections to Linear algebra for ML (now in "You need" and section 9).
- **Mistakes**: four of seven were restatements of what the core now shows (tree depth, early stopping, k-means restarts, t-SNE reading); three remain, and the n_init advice was merged into the third.
- The Boundary lab stays a tab: it is a tool used across the page (linked from the hero and sections 1, 2 and 6), not one mechanism.
- No photos: nothing on the page is a physical object; the diagrams carry the mechanisms.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 27.7 min (6,365 words) | 24.6 min (5,654) |
| Reading, closed details | 0.9 min | 7.8 min |
| Boundary lab | 1.7 min | 1.7 min |
| Further reading | 2.3 min | 2.3 min |
| Visuals in Reading | 9 | 15 (one hero of three panels, three new) |

Why about 25 minutes is right: the page owns ten method families plus the tabular-benchmark question, each now with a picture beside its claim; about a fifth of the core words are captions written by the animations. What was cut from the core is provenance and secondary detail (now closed, nothing lost) and four restated mistakes. Going shorter would mean dropping a family the brief says this page owns.

## Knowledge ledger (`ledger.json`)
209 units: core 147, depth 45, fat 16, owned 1 (ridge and lasso, at Regularisation). 197 were drafted by `ledger.py init` from the old page; 12 were added for the new visuals and for script-hidden or merged material. Fat units carry a `note` (navigation, tab names, fragments, restatements, the old reading-time line). `python3 html_utils/ledger.py check`: problems 0.

- 2026-10-24, topic close: Further reading times set to the targets' headers (root 23 min, plus 1; Loss, Regularisation, Optimisers, Evaluation metrics, Contrastive).

## 2026-11-10: the split layout and four 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (after `01_head.html` in `build.sh`), `25_js_s3.js` (after the data, engine and model parts, before the scenes), `21_js_rd_common.js`, `99_js_tabs.js` (key `cml-tab`). Removed: `41_js_rd_ens.js` and `43_js_rd_svm.js` (2D animations replaced by stages); `40_js_rd_tree.js` now draws only the accuracy-against-depth chart.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea (core, you need, terms) | split | hero, 2D (three model shapes) | no |
| Reading | Method table, map | full width | table | no |
| Reading | 1 Linear models, naive Bayes | split | static bars, 2D | no |
| Reading | 2 Decision trees | split | **3D** `stg-tr` (Fig. 1, replaces the 2D depth animation) | yes, 7 |
| Reading | Depth, bias and variance | split | accuracy against depth, 2D (marker follows Fig. 1) | no |
| Reading | 3 Ensembles | split | **3D** `stg-en` (Fig. 2, replaces the 2D animation) | yes, 5 / 5 / 4 (forest, boosting, one tree) |
| Reading | XGBoost, LightGBM, CatBoost | split | level-wise against leaf-wise SVG, 2D | no |
| Reading | 4 Still winning? | split | leaderboard bars, 2D | no |
| Reading | 5 SVMs | split | **3D** `stg-sv` (Fig. 3, replaces the 2D C sweep) | yes, 4 / 4 (linear, RBF) |
| Reading | 6 kNN | split | distance concentration, 2D | no |
| Reading | 7 Clustering | split | 2D `RD.anim`, four explained steps per method (step 3 plays the middle iterations as one stretch) | yes, 4 x 4 methods |
| Reading | 8 Anomaly detection | split | 2D `RD.anim` isolation stepper, six explained steps (step 5 plays B's last cuts as a stretch) | yes, 6 |
| Reading | 9 PCA | split | **3D** `stg-pc` (Fig. 4, new) | yes, 6 |
| Reading | Scale decides what PCA finds | split | raw against standardised, 2D | no |
| Reading | t-SNE, UMAP; 10 search table | full width | table | no |
| Reading | 10 search, the surface | split | 2D widget (no autoplay, no list, opens on the last trial: the long-replay rule, case b) | no |
| Reading | Mistakes | full width | none | no |
| Boundary lab | | full width (a reader-driven tool: two panes side by side need the width) | 2D | no |
| Further reading | | unchanged | | |

**The stages and their data.** Fig. 1 (`36_js_sc_tree.js`): the page's CART trees (identical to scikit-learn's) on the 398 training tumours at depths 0, 1, 2, 3, 4, 6 and no limit; each leaf is a column over its box, height its share of malignant tumours, the tumours ride on their leaves and drop through each new cut. Fig. 2 (`39_js_sc_ens.js`): mcycle; the forest's first six bootstrap trees on plates behind the front plate, streaming into the average; boosting's newest stage (0.3 x a depth-2 tree fitted to the grey residuals) on its plate, streaming into the sum; held-out errors per step from the same fits (tree and boosting equal scikit-learn's). Fig. 3 (`37_js_sc_svm.js`): the SMO fits of the moons at C = 0.01, 0.1, 1, 100, linear and RBF; the decision value as a surface (capped at plus and minus 2.5), the plates f = +1 and f = -1, support vectors lit; the linear mode is seen along its decision line so the slope (the margin) shows. Fig. 4 (`38_js_sc_pca.js`): ML.pca on three standardised wine measurements (flavanoids, total phenols, OD280/OD315, the three heaviest in PC1 of all 13): axes found, the cloud turned by the rotation whose rows are the components, PC3 dropped.
**Kept 2D:** the hero (decision maps read best flat), naive Bayes bars, the accuracy chart, the leaf-wise SVG, the leaderboard, distance concentration (a curve on a log axis), clustering and the isolation forest (flat point sets, now explained step by step), PCA's 13-feature scree, the search heatmap (a widget), every table, the Boundary lab.
**Text.** Script-written captions of the old animations became the step lists, their numbers static spans checked against the data; the old per-step caption boxes are gone (live stats stay). The tree's example question now quotes the real first split (0.26, was 0.43); the gain formula wraps onto its own line; the duplicate id `rd-hp` (section and card) is now `rd-hpc` for the card.

### Length judgement
| | Before (2026-10-24) | After (2026-11-10) |
|---|---|---|
| Reading, core (230 words a minute) | 24.6 min (5,654 words) | 31.3 min (7,191 words) |
| Reading, closed details | 7.8 min (1,785) | 7.8 min (1,785) |
| Boundary lab / Further reading | 1.7 / 2.4 min | unchanged |
| Visuals counted in Reading (audit) | 15 | 16 |
The 1,537 added words are the twelve step lists (1,582 words). Six of them are alternative modes a reader sees one at a time (586 words), so a reader of one mode per figure reads about 29 minutes; and most list text is not new: the old animations wrote the same explanations by script, which the audit never counted. Genuinely new: Fig. 4's six PCA steps and the tree's per-depth numbers. Every remaining core unit belongs to one of the ten method families this page owns.

### Ledger
209 units unchanged (core 147, depth 45, fat 16, owned 1), problems 0; no key needed re-keying (the reworded captions kept their keyed phrases).
