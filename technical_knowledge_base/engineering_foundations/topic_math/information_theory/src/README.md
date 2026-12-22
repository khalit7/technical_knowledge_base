# src: Entropy, cross-entropy and KL (lesson 14)

Page prefixes `xe` (Reading figures and sections), `pz` (lesson styles), `it-`, `stg-`, `lab-`, `re-` (the earlier page); storage key `it6-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths written as `$...$` and printed code in the new parts (`page_text.py`), LaTeX of the earlier parts (`tex2mathml.mjs`), links.
- **Numbers of the lesson**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, scipy, CPU; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_xe_data.js`. `grown.py` loads the grown model.
- **Numbers of the Advanced tab, the lab and Real text**: `recompute.py`, `inputs/`, `data/`, as described in the dated sections below.
- **Checks of the lesson**: `python -B src/check_numbers.py` (arithmetic chains, numbers against their sources, printed code rerun); `node src/check_stages.mjs [shots dir]` (five steppers, four still figures, every old anchor opens the Advanced tab).
- **Checks of the other tabs**: `node src/check_js.mjs`; `node src/check_adv_stages.mjs [shots dir]` (several minutes); `test_page.mjs` (run from `html_utils/`: `node ../<page>/src/test_page.mjs ../<page>/index.html <shots dir>`).

## Rebuilt as lesson 14 (2026-12-22)
- **Why**: the earlier page assumed a reader who knew the subject and covered twelve topics at once. This lesson uses only lessons 0 to 5, 12 and 13, and one question: why does a perfect model still have a loss?
- **Reading time** (`audit_pages.mjs`, 230 words a minute): Reading 38 min plus 8 closed before, 33 plus 8 now (27 plus 5 before review round 1). Advanced 41 plus 8 (new tab; 35 plus 7 since lesson 15 took its part), lab 2, Real text 3, Further reading 5.
- **Moved to Advanced, whole**: the overview (A0) and sections 1 to 12 (A1 to A12), with their anchors, figures and four 3D stages (three since A8 left). New there: letters, and KL near the truth as a bowl (Fisher information).
- **Ledger** (before lesson 15 took its part): 697 units: 183 core, 464 depth, 50 fat (question openers, headings, stale pointers; read again one by one). A unit that lives only in Advanced is `depth`, with a note naming its section.
- **Errors of the earlier page fixed**: the wide bell puts 18.9% of its area in the valley, not 18.6% (a coarse sum; `recompute.py` and the browser's code now agree); the 0.153 bits per byte between GPT-2 and Qwen2.5 is one passage's estimate of the difference of their KLs, not exactly it; a single InfoNCE loss certifies no bound, only its average does; the bias formula's 0.405 against the measured 0.48 nats is explained (100 samples are too few for 100 cells, A11); reading times of other pages refreshed.
- **Also fixed**: the lab printed "the extra cost is exactly KL" for every pair, true only for powers of one half; Real text's two highest bands had one colour.
- **Letters**: p the truth, q the model, truth first, everywhere, also in the lab (green truth, blue model as in the Reading tab). Lesson 0's Advanced tab and Gradient lab still write them the other way; A0 says so.
- **Reasons for two choices**: temperature stays in Advanced (lessons 1 and 13 own it); lesson 13's loss is used, not derived again.

### Review round 1 (2026-12-22)
- **Fractions of a question** (sections 1 to 3): what 0.588 of a halving means; the 1.5 is exact only because every probability is 1/2 or 1/4, and three even words cost 1.667 one at a time against an entropy of 1.585.
- **Section 4**: a plain reason for "never negative" in the main line; why the entropy is largest for even words; the KL needs p, the cross-entropy only words drawn from it.
- **Section 5**: from words to thin strips, in the main line; where 2.088 and 0.692 come from (three strips, `compute.py`); when to use the reverse direction.
- **Sections 6 to 8**: e to a loss against e to an entropy; a pair is a word and the second given the first; one floor for each amount of context; how Shannon got two limits. His figures were read in the 1951 paper: 4.03 and 3.32 bits for 27 signs (section 2; he prints log2 27 as 4.76, it is 4.7549), 1.3 and 0.6 at 100 letters (table of section 6). Section 8 uses the 27-sign series throughout; A7 keeps the 26-letter one.
- **Build it**: 2.950 - 2.910 is not a KL; the guesser by word frequency has loss 5.404 and own entropy 5.421.
- **Errors fixed**: reverse KL of the wide bell 1.273 in A4 (grid widened from 8 to 12 in `recompute.py` and `22_js_core.js`); A0 and A7 no longer say that a loss that levels off is near its floor; the per-token average is the cross-entropy rate; a longer context lowers the floor and so proves nothing about the first model; whitespace tokens include line breaks; Gibbs, not Jensen.

### Review round 2 (2026-12-22)
- **Section 5**: the reason (who does the averaging) comes directly after the table of four numbers; strips, 2.088 (independent parts, variances add), the search and the three strips went into one closed aside.
- **Section 8**: why guess numbers give an upper limit (they hold everything the text holds); the lower limit in a bracket, with its condition (a person who guesses as well as possible); a flat curve that nothing beats still proves nothing.
- **Section 4**: one worked move (0.1 from sat to cat: gains 0.084, costs 0.112) in place of the argument in words; the floor has no slope is now in the main line.
- **Section 2**: two words in one question, 1.611 per word for three even words. **Section 7**: both leads of Qwen in per cent (8 per token, 38 per byte). Smaller wordings from the expert in sections 3, 6, Build it, the summary and A7.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Opening | 5 | 5 | |
| 1 Surprise | 4 | 5 | |
| 2 Entropy | 4 | 4 | 4 |
| 3 Cross-entropy | 4 | 5 | |
| 4 KL divergence | 4 | 4 | 4 |
| 5 The two directions of KL | 3 | 3 | 4 |
| 6 Perplexity | 4 | 5 | |
| 7 Bits per byte | 4 | 4 | 4 |
| 8 The floor of real text | 3 | 3 | 3 (4 without the Shannon paragraph) |
| Build it | 4 | 4 | 4 |
| Summary | 5 | 5 | 5 |
| Interview questions | 4 | 4 | |

The expert found seven errors in round 1, five wordings in round 2 and none in round 3.

**Final polish after round 3**: section 8 tells Shannon's experiment in five sentences, and an aside shows with invented shares (80, 10, 5 and 5%) why guesses give an upper limit; section 2 gives the reason for 1.667 against 1.585 in the main line and the nine pairs, split by split, in an aside; section 5 names a density you can compute but not draw from; the summary answers the opening's question about a flat curve.

**Rounds 4 and 5 (targeted)**: round 4 re-read sections 2, 5, 8 and the summary (4, 3, 4, 5); section 5 never said who is surprised in reverse KL. Its opening, the "Reverse" bullet, the caption, "Does it matter" and summary row 5 now do; round 5 read section 5 again (4). The expert checked the polish and the new wording: two small corrections ("no habit over three words", "the unrounded perplexity") and four wordings, all taken.

### Taken out for lesson 15 (Mutual information and contrastive bounds, 2026-12-22)
- **Gone from here, whole on lesson 15's Advanced tab**: A8 (its A1), A9 (its A2) and the mutual-information half of A11 (its A3), with the stage Fig. A4, the InfoNCE chart, their code, numbers and checks, and Further reading's cards 7 and 8. The texts were compared line by line before the cut.
- **Kept**: the numbers A10 to A12, and every old anchor: `#it-s8`, `#it-s8-kl`, `#it-s8-dpi`, `#stg-mi`, `#it-s9`, `#it-nce-card`, `#it-s9-more` land on the one line that stands where A8 and A9 stood, `#it-s11-mi` on a line in A11. Lesson 15 links here at `#it-s1`, `#it-s7` and `#it-s11`.
- **Now stated here, since A8 is gone**: the chain rule of entropy, in a clause of A7. A0's table shows conditional entropy and mutual information on the tree split of A1.
- **Reading time**: Advanced 35 min plus 7 closed (41 plus 8 before); Further reading 5; the Reading tab only gained the link to lesson 15.
- **Ledger**: 121 units are now `owned:` by lesson 15: the 116 of its own ledger and five of Further reading. 697 units: 173 core, 360 depth, 43 fat, 121 owned; problems 0.

### Where the old sections went (to repoint links from other pages)
Links with an anchor still land: the anchors did not change, and they open the Advanced tab. Only section numbers written in words are out of date. Bare numbers now mean the lesson's sections 1 to 8.

| Old section | Its subject | Now | Anchors | Taught from zero |
|---|---|---|---|---|
| (opening) | The idea in one screen, letters, terms | A0 | `#it-top`, `#it-top-more`, `#stg-hero` | sections 3, 4 (`#xe-cross`, `#xe-kl`) |
| 1 | Surprise and entropy | A1 | `#it-s1`, `#it-s1-ent`, `#it-s1-surf`, `#stg-ent` | sections 1, 2 (`#xe-sur`, `#xe-ent`) |
| 2 | Codes, Huffman | A2 | `#it-s2`, `#it-s2-more` | section 2 (questions) |
| 3 | Cross-entropy and KL | A3 | `#it-s3`, `#it-s3-loss`, `#stg-kl` | sections 3, 4 |
| 4 | Forward against reverse KL | A4 | `#it-s4`, `#it-s4-use` | section 5 (`#xe-dir`) |
| 5 | Temperature, distillation | A5 | `#it-s5`, `#it-s5-dist` | lessons 1 and 13 (temperature) |
| 6 | Perplexity and bits per byte | A6 | `#it-s6`, `#it-s6-real`, `#it-s6-more` | sections 6, 7 (`#xe-ppl`, `#xe-bpb`) |
| 7 | The loss floor, compression | A7 | `#it-s7`, `#it-s7-ac`, `#it-s7-lad`, `#it-s7-more` | section 8 (`#xe-floor`) |
| 8 | Conditional entropy, mutual information | lesson 15, A1 | the same anchors: `#it-s8`, `#it-s8-kl`, `#it-s8-dpi`, `#stg-mi` | lesson 15, sections 1 to 5 |
| 9 | InfoNCE | lesson 15, A2 | the same anchors: `#it-s9`, `#it-s9-more` | lesson 15, sections 6 to 8 |
| 10 | KL penalties, DPO, ELBO | A10 | `#it-s10`, `#it-s10-more` | |
| 11 | Estimating entropy and mutual information | A11 (entropy); lesson 15, A3 (mutual information) | `#it-s11`, `#it-s11-bias`, `#it-s11-check`; on lesson 15 `#it-s11-mi` | lesson 15, section 9 (the mutual-information half) |
| 12 | f-divergences, which quantity when | A12 | `#it-s12` | |

## The earlier page: sources and history (sections, parts and tabs are named as they were then)

`sh build.sh` writes `../index.html`: it generates `parts/23_js_data.js` from `inputs/measured.json` and `inputs/darwin_fn.json`, concatenates the parts, expands `{{text|url}}` links, and converts LaTeX to MathML with `html_utils/tex2mathml.mjs`.

- `parts/`: `01_head` (copied from the root), `10_header`, `20_read_a` to `20_read_m` (Reading: the idea in one screen, sections 1 to 11, closed depth section 12), `31_tab_lab` (Entropy and KL lab), `32_tab_real` (Real text, measured), `39_tab_more` (Further reading); JS: `21_js_rd_common` (the skill template: autoplays on view since 2026-11-06), `02_split.html`, `25_js_s3.js` and the scenes `28_js_sc_*` (see the 2026-11-06 section), `22_js_core` (all maths as pure functions), `24` to `26` (Reading visuals), `27_js_read_d` (hero and temperature slider), `31_js_lab`, `32_js_real`, `99_js_tabs`.
- `recompute.py` (stdlib only): every number on the page, written to `inputs/numbers.json`. `check_js.mjs`: runs `22_js_core.js` in Node and compares 72 values with it (including the Monte Carlo charts, which use the same seeded mulberry32 generator in both languages). `test_page.mjs` (run from `html_utils/`): clicks every control on every tab at 390 dark and 920 light.
- `data/`: `prep.py`, `prep_fr.py` (cut the passages from Project Gutenberg #1228 and #17489), `score.py` (per-token losses from four models; run with `uv run --no-project --with torch --with transformers` in scratch), `comp.py` (compressors), `fn.py` (plug-in conditional entropies on the whole book), `extract.py` (builds `inputs/measured.json`).
- `inputs/`: the three texts (public domain), `measured.json` (summaries and the first 40 tokens per model), `darwin_fn.json`, `numbers.json`.
- `handoff_variational_inference_and_generative_models.md`: what sibling #8 owns.

Departures from the child-page method: the page stays ordered by the subject's own logic (each section builds on the last); it uses the textbook letters (p truth, q model), the reverse of the root's, and says so at the top.

## The 2026-10-24 rebuild to the teaching contract
- **Top**: the core sentence (every log-loss is a code length: entropy floor plus removable KL), a new static hero (`it-hero`: the two-code stream and GPT-2 against Qwen2.5 on one passage, whose 0.153 bits per byte gap is all KL because both share the passage's unknown floor), "You need", the notation box, and a new-terms table that replaces the six summary cards and the closing cheat sheet.
- **Merged**: surprise and entropy (old 1, 2); cross-entropy and KL (old 5, 6); joint and conditional entropy into mutual information (old 4, 8), with the sequence chain rule moved to the loss-floor section; the conditional-entropy chart moved to the estimation section, where its point (count estimates collapse) is made.
- **New**: section 5, temperature and the entropy of a sampling distribution (slider on the tiny model's scores, derived dH/dT = Var(z)/T^3, checked numerically in `recompute.py` and in `check_js.mjs`), with the information-theoretic reading of distillation (teacher entropy plus forward KL, the 1/T^2 gradient scale, on-policy reverse KL), linking the Distillation page that owns the recipes. Pinsker's inequality moved from f-divergences into the KL-penalty section, checked on the tiny policy (0.122 within 0.18).
- **Into closed blocks**: Shannon's axiom and grouping example, maximum entropy and differential entropy, Shannon code and block Huffman with the theorem's statement, BCE and proper scoring, the Gibbs proof, moment matching, the chain-rule and DPI proofs, InfoNCE's exact bound and CLIP's temperature, the DPO closed-form derivation, the k1/k2/k3 numbers, the ELBO derivation, BPC conversions, Delétang Table 2, f-divergences, which quantity to use when.
- **Deleted as fat**: the "The question" openers, "In plain words" restatements a caption now carries, section 15's mistakes (each restated a section; the two that taught something new, perplexity as e^loss not 2^loss and "same gradient, different value" for CE and KL, moved into sections 1 and 3), the old nav and reading-time line.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `it6-tab`); the lab and real-text tabs register their render functions on `TAB_RENDER` directly. A check scrolled each of the four animations into view and all stayed on step 0.
- **Tabs kept**: the Entropy and KL lab is a tool used across sections 1 to 4 and 12; Real text, measured is the dataset view behind sections 6, 7 and 11.
- **No real image**: the subject is abstract; every mechanism is a diagram. No photo or paper figure would teach more than the drawn ones.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 81.8 min (18,813 words) | 47.6 min (10,954) |
| Reading, closed details | 2.0 min | 16.3 min |
| Lab / Real text / Further reading | 2.2 / 3.3 / 5.2 min | unchanged |
| Visuals drawn in Reading | 8 | 10 |

Why 48 minutes is right: the page owns eleven ideas (surprise and entropy, codes, CE and KL, KL direction, temperature, perplexity and BPB, the floor and compression, MI and data processing, InfoNCE, KL penalties, estimation), each with a concrete number, a visual and its formula, and the ledger's core units are all needed for one of them. The audit counts each formula twice (MathML tokens and the TeX annotation), and formulas are about 40% of the counted core words, so the prose a reader actually reads is closer to 30 minutes. What made the old page long (question openers, plain-words restatements, step-by-step derivations, the mistakes list, the cheat sheet) is now closed or deleted.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
697 units: core 566, depth 83, fat 48. 684 were drafted by `ledger.py init` from the old page and kept as sentences; keys were chosen automatically (the longest number or a 4-word phrase found on the rebuilt page) and by hand for formula sentences; 13 were added by hand for script-rendered tables and the new temperature, distillation and Pinsker content. Fat units carry a `note`.

## The 2026-11-06 pass: split layout, four 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need page's Fig. 3 scene as the style reference and Calculus and optimisation as the sibling example. Nothing was re-condensed; per-step captions moved into step lists.
- **Templates**: `02_split.html` (included after the head in `build.sh`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (storage key `it6-tab`) copied from `.claude/skills/explainer-page/build/templates/`.
- **Split layout**, Reading: the idea (stage); section 1 three times (surprise | surprise bars; entropy | binary-entropy chart; the definition and its readings | stage); section 2 (Huffman animation); section 3 (stage); section 4 (forward against reverse animation); section 5 (temperature slider); section 6 twice (four perplexities table; the four-model table); section 7 twice (arithmetic coding; compression ladder); section 8 twice (the shared-bits bars; stage); section 9 (InfoNCE chart); section 10 (KL-optimum table); section 11 twice (F_N chart; plug-in bias chart). Full width: "You need", the letter convention, new terms, section 2's real-text paragraph, the training-loss and never-negative parts of 3, where each KL direction shows up, distillation, the loss floor, Delétang's correction and counting the model, the data processing inequality, the KL estimators and the ELBO, the estimation checklist, section 12. Lab: notes, identity line and codes table left; presets, editors, results and bars right. Real text: notes and "What was run" left, table and bars right; the token strip full width; "What reproduces" left, the prefix chart right. Further reading unchanged.
- **Four 3D stages** (`28_js_sc_*.js`; shared helpers in `28_js_sc_0util.js`: the probability triangle of cat, dog, sat, a shaded height field over it, signed bars on a plinth), all computed from `IT` (`22_js_core.js`) on the page's own distributions:
  - `28_js_sc_1hero.js`, Fig. 1 (replaces the static 2D hero): the cross-entropy H(p, q) of every bet against the soft target (dog 0.2, sat 0.8; illustrative, section 3), the floor H(p) = 0.500 nats as a plane, the 1.707 KL column above the tiny bet (2.208 nats in all), and gradient descent on the scores (step 1, 40 steps; illustrative) taking the KL to 0.017. The GPT-2 against Qwen2.5 bars of the old hero became a sentence (the ladder of section 7 draws both models).
  - `28_js_sc_2ent.js`, Fig. 2 (new): entropy over the triangle, the uniform peak 1.585 bits, the tiny bet 1.201, an edge as the binary entropy curve, and the temperature path (T = 0.5, 1, 2).
  - `28_js_sc_3kl.js`, Fig. 3 (replaces the 17-frame 2D two-code stream, which broke the long-replay rule): 16 symbols, the 28-bit and 38-bit codeword stacks with flows, the per-outcome KL terms (+1, -0.25, -0.125, 0) and the reverse direction's (-0.25, +0.5, +0.25, 0).
  - `28_js_sc_4mi.js`, Fig. 4 (new): the 80%-agreement joint as bars, marginals on the edges, independence as glass lids, the per-cell MI terms (+0.271, -0.132) on a plinth, then Y = X^2 (0.918 bits at zero correlation).
  - `recompute.py` writes every number these stages quote (`hero3d_*`, `ent3d_*`, `kl3d_*`, `mi3d_*`); `check_stages.mjs` compares the scenes' exported values with them.
- **2D animations with step lists**: Huffman (`sx-huf`, 5 steps) and arithmetic coding (`sx-ac`, 4) lost their caption carousels to the lists; forward against reverse KL (`sx-fr`) is now four explained stretches of the 200 gradient steps (0, 10, 40, 200), each step playing its frames (none under reduced motion).
- **Kept 2D**: the binary entropy curve and the temperature slider (one variable), the F_N, InfoNCE and plug-in bias charts (log axes or curves), the compression ladder, the tables, the lab and the real-text views. A 3D stage for the KL-penalty table (reference against the optimum for four betas) was considered and not built: the table already reads in one glance.
- **Corrected**: the soft-target cross-entropy is 2.208 nats (\(-0.2 \ln 0.245 - 0.8 \ln 0.090 = 2.2077\)), not 2.207.
- **Fixed** a pre-existing clip at 390 px (two long inline formulas in closed details, now split).
- **Checks**: `check_stages.mjs [shots dir]` (stages and animations play on view, step to the end with one list item per step, flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400 px, stage numbers match `numbers.json`); `test_page.mjs` and `check_js.mjs` as before.

| | Before (2026-11-06) | After |
|---|---|---|
| Reading core (230 words a minute) | 34.2 min (7,860 words) | 38.3 min (8,820) |
| Reading closed details | 8.3 min | 8.3 min |
| Lab / Real text / Further reading | 2.0 / 3.3 / 5.3 min | unchanged |
| Visuals in Reading (audit) | 10 | 12 (four stages; the 2D hero and two-code stream replaced) |

The four extra minutes are the seven step lists (each step says what its picture shows, with its numbers); one restated MI computation and one Huffman restatement were cut. Ledger: 697 units, core 564, depth 83, fat 50; 4 units re-keyed to the new wording (203, 206, 218, 297); `ledger.py check` problems 0.
