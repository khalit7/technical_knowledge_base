# src: The SVD, low rank and conditioning (lesson 9)

Page prefix `sv`, storage key `sv-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths, links, the printed code with its real output and the reading times of `out/times.json` (`page_text.py`).
- **Numbers of the lesson**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch and numpy, CPU, inside `src/`) runs `steps.py` and `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_sv_data.js`. `grown.py` loads the course's trained matrices and stories; it needs the course's weights file, the page itself does not.
- **Numbers of the GPT-2 and LoRA parts (Advanced)**: `inputs/la_gpt2.py` (GPU run of 2026-10, output `inputs/gpt2_la.json`), `mk_data.py` (writes `parts/20_js_data.js`), `recompute.py` (writes `numbers.json`, `recompute.out`; it also still holds worked numbers of the old page).
- **Figures**: `parts/23_js_sv_figs.js` (flat ones of Reading), `parts/32_js_sc_hero.js` (3D: turn, stretch, turn), `parts/35_js_sc_lr.js` (3D: a table rebuilt from layers), `parts/24_*`, `25_js_sv_more.js`, `26_*` (Advanced), `parts/31_js_play.js` (playground).
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]` (several minutes), then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Rebuilt as lesson 9 (2026-12-22)

- **What and why**: the old page taught all of linear algebra in 14 sections. Lessons 2, 3, 7 and 8 took vectors, matrices, rank with least squares, and eigenvectors. This lesson keeps the SVD, low rank, norms and conditioning, and teaches them from zero on the course's own tables.
- **Reading time** (230 words a minute): Reading 45 min and 13 in closed asides before, 35 and 8 now (29 and 7 before review round 1). Advanced (new tab) 21.
- **Ledger**: 622 units: 175 core, 32 depth, 320 owned by other pages, 95 fat (opening questions, headings, pointers, reading-time notes).
- **Moved to Advanced**: the SVD against the eigendecomposition, the GPT-2 low-rank lab, the two LoRA adapters, MLA and GaLore, embeddings and attention, gradient descent and preconditioning, Newton-Schulz, the tool table, the mistakes.
- **Letters**: S stays lesson 8's symmetric WᵀW; singular values are s, their table Σ; κ is the condition number; G is lesson 8's guest [(3, 0), (4, 5)].

### Questions of the course plan (row 9) and where they are answered

| Question or subject | Where |
|---|---|
| How much of a big matrix do you need to keep? | opening, section 5 (table), summary |
| What is the SVD? ("Every matrix is rotate, stretch, rotate.") | sections 1 and 2 |
| What is the best low-rank approximation, and how large is its error? | section 3 |
| What shape has LoRA, and why is it not a cut table? | section 5, "LoRA" |
| What is the effective rank of a trained table? | section 5 |
| What do singular values say about vanishing gradients? (left open by lesson 4) | section 6 |
| What is the condition number, and what does forming XᵀX do to it? | section 7 |

### Errors of the old page, fixed

| # | Old claim | Now | Where |
|---|---|---|---|
| 1 | Fine-tuning updates are genuinely low rank | Low rank is what LoRA imposes; claims about updates belong to the PEFT page | section 5 (LoRA), Advanced "Two real LoRA adapters" |
| 2 | Gradients vanish when eigenvalues are below 1 | The largest singular value decides; a matrix with only the eigenvalue 0 that stretches 4 times | section 6 |
| 3 | Power iteration on A finds the largest stretch | On A it finds the eigenvalue 5; on AᵀA the stretch 6.708 | Advanced "What else you can read off the SVD" |
| 4 | Only the rows of used words get an update | Not true with tied weights | Advanced, embeddings and GaLore |
| 5 | Normal equations in 32 bits: one error figure | All digits can be lost, and the figure varies with the library | section 7, Advanced "More on the condition number" |
| 6 | Ridge without a word on the intercept | It says that the intercept is penalised in that formula | Advanced "More on the condition number" |
| 7 | Stale reading times in Further reading | No reading times of our own pages are quoted | Further reading |
| 8 | Least squares taught here | Lesson 7 owns it; only the reason to use `lstsq` stays | section 7 |

### Old section numbers to new places (for links from other pages)

| Old section (anchor) | Now |
|---|---|
| Opening (`rd-one`, `rd-need`) | `sv-start` |
| 1 Vectors (`rd-vec`) | lesson 2, `vectors` |
| 2 Maps (`rd-map`), 3 Multiplication (`rd-mul`), 4 Shapes and einsum (`rd-shape`, `rd-shape-b`) | lesson 3, `matrices` |
| 5 Rank and subspaces (`rd-rank`, `rd-sub-s`) | lesson 7, `rank_projections_and_least_squares` |
| 6 Norms (`rd-norm`) | matrix norms: section 4 (`sv-norm`); vector norms: lesson 2, Advanced |
| 7 Projections, least squares, QR (`rd-orth`, `rd-ls-a`, `rd-ls-b`) | lesson 7; why not through XᵀX: section 7 (`sv-sq`) |
| 8 Eigenvalues (`rd-eig`), 9 Symmetric and positive definite (`rd-sym`) | lesson 8, `eigenvectors_and_symmetric_matrices` |
| 10 SVD (`rd-svd`) | sections 1 and 2 (`sv-val`, `sv-dec`); Eckart-Young (`rd-svd-ey`): section 3 (`sv-low`); PCA (`rd-svd-pca`): lesson 8 |
| 11 Condition number (`rd-cond`) | section 7 (`sv-con`); normal equations (`rd-cond-b`): `sv-sq`; fixing conditioning (`rd-cond-c`), gradient descent and preconditioning: Advanced (`sa-cond`) and, once built, lesson 10 |
| 12 Low rank in ML (`rd-low`, id kept on the GPT-2 lab) | section 5 (`sv-eff`, `sv-lora`), Advanced: GPT-2 (`rd-low`), fine-tuning updates (`rd-low-b`): `sa-lora`, GaLore and MLA (`rd-low-c`): `sa-thin` |
| 13 Embeddings and attention (`rd-attn`) | Advanced (`sa-emb`) |
| 14 Which tool when (`rd-tools`), mistakes (`rd-mist`) | Advanced (`sa-tools`, `sa-mist`) |

A hash to a section opens its tab.

## Review round 1 (2026-12-22)

- **Reasons written out**: the height of a mix line by line (section 1), why the average share is 1/n (section 4), why largest over smallest (section 7).
- **Corrected**: U, not Σ, makes the step from two to three; the condition number bounds a square system, and for least squares a leftover error brings the square back (`leftover` in `compute.py`: 123, 1,519 and 15,139 for a leftover error of 0, 0.1 and 1 times the predictions' length); "vanishes" needs all stretches below one fixed number under 1; the largest-stretch version of Eckart-Young is Mirsky's; Muon brings singular values close to 1; the second LoRA adapter's median is 81%.
- **Section 6** names three factors (largest stretch, typical stretch, typical stretch × 0.707) and shows how the starting spread 0.125 gives the typical stretch √2.
- **The answer to the puzzle** now names both ways (numbers: round 2).

## Review round 2 (2026-12-22)

- **Section 6** follows one stack step by step (table × 1, relu × 0.707, twenty pairs, measured) before the full table; the counts 400 and 822 are in an aside. The counterexample is now two alternating tables, both with only the eigenvalue 0, that stretch 4 times at every step.
- **Section 7**: the singular values come from one printed call, largest over smallest is three lines, the digit rule has numbers. The XᵀX part is shorter (no 2²³, no QR) and gives the reason why a leftover error can bring the square back.
- **The answer to the puzzle**: hardly any by cutting directions; about a fifth by setting the smallest single weights to 0 (loss up by 0.002; half costs 0.044).
- **Corrected**: in a table wider than tall it is Vᵀ that drops directions; √2 is He's recommended start, PyTorch's default gives 0.58 for a square table.
- **Paid for by cutting**: the 2²⁶ spacing, the flat list of 116, repeated numbers. Reading stays at 35 min.

## Review round 3 (2026-12-22)

- **When the loss notices** is now fixed at a rise of 0.01. By that rule the answer for single weights is about 30% (0.007; 35% costs 0.013), not a fifth, and it stands so in section 5 and the summary. The reason is measured: the smallest 30% of the weights hold 1.2% of the squares, the weakest 30% of the directions 9%.
- **Section 6** shows why the spread 1 ÷ √128 gives the typical stretch 1, and that the largest stretch of a random square table is about twice the typical one (measured in all four rows).
- **XᵀX part**: only the fact and the advice stay in the main line; the reason (tilt, slide, magnified twice) is in the aside with its numbers.

## Review round 4 (2026-12-22)

- **Section 6 is one thread**: limit, forecast, table, both ends, eigenvalues in two sentences, In ML. The spread 1 ÷ √128 and the tables M and N are in closed asides.
- **Median below the forecast**: the forecast is the root of the average square; 1,000 more stacks (`stack_1000` in `compute.py`) give 0.00095 for it and a median of 0.00080.
- **XᵀX**: the square is now explained with the stretches only (v₁ to s₁u₁, and back with s₁ again). Scaling and ridge have their numbers.
- **Section 7**: the limit is shown on the example (1.41 against 1.00); the proof is in an aside.

## Review round 5 and final polish (2026-12-22)

The reports as written (cold reader, expert) are in `review/`.

| Round | Cold reader's scores, "could I follow?" (1 to 5) | Expert |
|---|---|---|
| 1 | 3 to 5; at 3: sections 6 and 7 | errors, fixed |
| 2 | 3 to 5; at 3: sections 6 and 7, the XᵀX part | errors, fixed |
| 3 | 3 to 5; at 3: section 6, the XᵀX part | two sentences corrected |
| 4 | 3 to 4 (sections 1, 3, 5, 6, 7 and summary read again); at 3: section 6, the XᵀX part | no errors |
| 5 | 4 or 5 (sections 6 and 7 and summary read again): passed | one sentence too general, fixed |

- **Section 6**: headings "The limit" and "The forecast"; the table shows limit, forecast and measured side by side; in this stack the first and the last table suffer alike (`weight_slopes_first_last` in `compute.py`).
- **Section 7**: the relative error is defined after the example's equations; one digit for each factor of 10.
- **Scaling**: only dividing all inputs by the same number leaves the condition number alone. Subtracting each column's average takes the three phrases from 123.3 to 1.73.
- **Reading**: about 8,160 counted words, 35 min.
