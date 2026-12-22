# src: Floating point and stable code

Build: `bash src/build.sh`. Lesson 18's own files come first; everything from "The page's first version" down describes the material that now stands in the Advanced tab (its scripts print the numbers of F1 to F10).

## Rebuilt as lesson 18 (2026-12-22)
- **Why**: the page assumed the reader's calculus and opened with everything at once. It is now the one lesson of Part 6: one puzzle (lesson 5's nan), one toy format in which every failure happens by hand, then the real formats and a trained model. Plan: `lesson_plan.md`.
- **Moved to Advanced, whole**: the old Reading, parts `30_tab_adv_b` to `_l` (old `20_read_a` to `_k`), sections 1 to 10 numbered F1 to F10. Its figures draw through `RD.onAdv` (`21_js_tab_adv.js`). `30_tab_adv_a.html` is new (nav, table of letters).
- **Times** (words / 230): before, Reading 41 min plus 9 closed. After, Reading 35 plus 7, Advanced 42 plus 9.
- **Ledger**: 523 units: 502 old, 21 new (`note: new in lesson 18`). None dropped; 2 owned by Quantization and precision, as before. The 43 `fat` units were read again: wind-ups, headings, pointers to removed tabs; nothing to restore.
- **Fixed**, each checked in PyTorch 2.15.0 (`compute.py`, `out/numbers.json`): 0.1 + 0.2 = 0.3 is true in fp32 and bf16 and false in fp16 and fp64; a sigmoid then a log fails early on one side only (exactly 1 from 16.64; 0 only at -89); 17.3 is where the true value rounds to 1, 16.64 where the computed one does; `v.norm()` has gradient 0 at a zero vector (a hand-written root gives inf or nan); links to the owners of online softmax (Writing kernels) and GradScaler (Precision and memory). Also: the loss's fraction times 2^23 is 1,709,623.3 (was 1,709,622.6); the naive loss with cat or dog is nan and with sat inf; the by-hand slopes for sat are (nan, nan, -1), PyTorch's autograd gives nan three times.

- **Rounding test** (Build it 1): inputs are fp32 on purpose. From fp64, PyTorch goes to fp16 through fp32 and rounds twice, so 5 of 100,000 differ from `to_format`; NumPy rounds once and agrees on all (`from_fp64` in `out/numbers.json`).

- **Review round 1 (2026-12-22)**: one gap rule in section 2, worked on 999 and reused in 3, 5 and 6; seven corrections (`x.var(correction=0)`; rounding before overflow; fp16 keeps values above 2^-25; comparisons with nan; which weights one step loses; the cancellation factor; scores stored in bf16); yes-or-no loss worked on 30 and -30 before the formula; a clean forward pass with a nan slope (std of (2, 2, 2), `VarBackward0`); nudge size measured on 400 weights from 20 texts. Two digressions of Build it are now closed asides; the 1.0001 example stands in F4 only.

- **Review round 2 (2026-12-22)**: a nan born on the way back has its own worked example in section 8 (slopes of the std of (2, 2, 2)); the balance of the two nudge errors is corrected (curvature is 0.0123 x nudge^2 for this loss, so the best fp32 nudge is about 0.02; the cube root of epsilon is what remains when the factor is unknown); the gap rule is limited to numbers of normal precision; the fp16 total's way from 32,768 to 34,432 is counted (52 losses of 16 or more).

- **Review round 3 (2026-12-22)**: both backward slopes of the std example are derived on the spot; the error left in a two-sided nudge is derived (slope + c x d^2) before c is read off the table, and is called "the bend that is left"; PyTorch's tolerances rest on errors logged in its own tests (comment in torch/testing/_comparison.py, PR 32538). Build it has five parts: the check of the formats in PyTorch, the lack of drift in 16 bits and PyTorch's tolerances are closed asides.

- **Review round 4 and final polish (2026-12-22)**: the error of a two-sided nudge comes from multiplying out w x w and w x w x w, no series; reasons for "4 of 6" and for the moving mean in closed asides; the summary has a line for Build it.

- **Final polish (2026-12-22, after round 6)**: the rounding error of a nudge worked out as its own rule and tested on a printed line; births in section 8 made exact; four details moved into closed asides to stay at 35 min; Probability links repointed to its new sections.

### Review rounds
The reports as written (cold reader, checker of the reader's explanations, expert) are in `review/2026-12-22_*.md`.

| Round | Cold reader's scores, "could I follow?" (1 to 5) | Checker | Expert |
|---|---|---|---|
| 1 | 3 to 5; at 3: section 2, yes or no (7), Build it 1 and 5 | `checker_v1.md` | 6 errors, fixed |
| 2 | 3 to 5; at 3: yes or no (7), section 8, Build it 1, 5 and 6 | no report | 2 errors, fixed |
| 3 | 3 to 5; at 3: section 8, Build it 5 | no report | 1 error, fixed |
| 4 (yes or no, section 8, Build it, summary only) | 4 or 5; at 3: Build it 4 | no report | no errors |
| 5 (section 8, Build it 4, summary only) | section 8 at 4, summary at 5; at 3: Build it 4, rewritten after it (idea, one example in numbers, conclusion; letters in an aside) | no report | 1 error of wording, fixed |
| 6 (section 8, Build it, summary only) | 4 or 5 everywhere: passed | no report | no errors; three wordings, taken in the final polish |
| Final polish | not read again | no report | no errors (`expert_v7.md`); two wordings, taken |

Build it 5 of rounds 1 to 3 (the nudge) is Build it 4 since round 3.

### Old sections to new (for links on other pages)
Any id below opens its tab.

| Old section | In the lesson | Old text, whole |
|---|---|---|
| 1 A float, bit by bit (`#rd-ieee`) | 1, `#rd-ieee` | F1, `#rd-f1` |
| 2 Gaps, epsilon, rounding (`#rd-gap`) | 3, `#fl-round` | F2, `#rd-gap` (stochastic rounding: `#rd-gap2`) |
| 3 The formats ML uses (`#rd-fmt`) | 2, `#fl-formats` | F3, `#rd-fmt` (FP8 there) |
| 4 Error, conditioning, cancellation (`#rd-canc`) | 5, `#fl-canc` | F4, `#rd-canc` |
| 5 Summation (`#rd-sum`) | 6, `#rd-sum` | F5, `#rd-f5` (Kahan, pairwise, the lab) |
| 6 Determinism (`#rd-det`) | 6, `#rd-sum` | F6, `#rd-det` |
| 7 Stable softmax (`#rd-soft`) | 4 and 7, `#rd-soft` | F7, `#rd-f7` (online softmax, PyTorch source) |
| 8 Stable toolbox (`#rd-tool`) | 7, `#fl-yes` | F8, `#rd-tool` |
| 9 Mixed precision (`#rd-mp`) | "In ML" boxes of 3 and 4 | F9, `#rd-mp` (loss-scale slider `#rd-mp2`, GradScaler `#rd-mp3`) |
| 10 NaN hunting (`#rd-nan`) | 8, `#rd-nan` | F10, `#rd-f10` |
| Depth (`#rd-deep`) | | Deeper, `#rd-deep` |
| The idea in one screen (`#rd-one`) | the opening, `#fl-start` | "The whole subject on one screen", `#rd-one`, `#rd-one2` |

The old sub-anchors are all kept, on the old text in the Advanced tab: `#rd-ieee2` (F1); `#rd-gap2` (F2); `#rd-fmt2` to `#rd-fmt4` (F3); `#rd-canc2`, `#rd-canc3` (F4); `#rd-sum2` to `#rd-sum4` (F5); `#rd-det2` (F6); `#rd-soft2` (F7); `#rd-tool2` (F8); `#rd-mp2`, `#rd-mp3` (F9); `#rd-nan2` (F10). Four ids now open the lesson, not the old text (`#rd-ieee`, `#rd-sum`, `#rd-soft`, `#rd-nan`): for the old text use `#rd-f1`, `#rd-f5`, `#rd-f7`, `#rd-f10`.

### Scripts
Environment: python 3.12, PyTorch 2.15.0, NumPy 2.5.5; `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4`; weights and text come from `../../src/world` through `grown.py`.
1. `python src/build_it.py > src/out/build_it.txt` (run in `src/`; about 35 s): the code printed on the page and its output; `insert_code.py` puts both in.
2. `python src/compute.py`: every other number of the Reading tab, to `out/numbers.json`, and the figures' data `parts/20_js_fl_data.js`.
3. `python src/check_numbers.py`: page against both, and reruns `build_it.py`.
4. `node src/check_stages.mjs [shots]`: Reading's four steppers and five static figures. `node src/check_adv_stages.mjs [shots]` and `node src/check_page.mjs`: the Advanced tab's stages and controls, the emulator and the Float explorer.

# The page's first version

`sh build.sh` writes `../index.html` (LaTeX in the HTML parts is converted to MathML by `html_utils/tex2mathml.mjs`, which also wraps display formulas in scrolling `.dm` boxes). Child of Topic: math (Notion 3f05c17b0d0d81d6af0be4a9a2edba8d); a new page, no child pages, databases or video.

## Tabs
| Tab | id | Parts |
|---|---|---|
| Reading | `t-read` | `20_read_a` (styles, nav, the idea in one screen: core sentence, hero, you need, new terms, summary table) to `20_read_k` (section 10 and the closed Depth section), `20_read_z` closes; JS `21_js_rd_common.js` (the skill template: autoplays on view since 2026-11-07), `22_js_rd_figs.js` (decode card, E4M3 grid, spacing staircase, measured summation table, loss-scale histogram), `23_js_rd_anim.js` (naive against Kahan summation with step lists; the softmax traces the stage draws), `24_js_rd_sum.js` (the summation lab, inline in section 5), `25_js_rd_new.js` (hero, cancellation digits, reduction trees, naive against stable toolbox curves, the NaN stage's matrices), `25_js_s3.js` (renderer v2, template) and the scenes `27_js_sc_1fmt.js`, `27_js_sc_2sm.js`, `27_js_sc_3nan.js`; `02_split.html` (template) is included after the head |
| Float explorer | `t-float` | `30_tab_float.html`, `31_js_float.js` |
| Further reading | `t-more` | `39_tab_more.html` |

Shared: `20_js_fp.js` (exact emulation of float64, float32, TF32, bfloat16, float16, FP8 E5M2 and E4M3: rounding to nearest even with subnormals, encode, decode, ulp, neighbours, exact sum, seeded generator), `20_js_data.js` (generated by `mk_data.py` from the measured `inputs/out_a.json` and `inputs/out_b.json`).

## Numbers
- `recompute.py` (`uv run --no-project --with numpy --with ml_dtypes python recompute.py`) recomputes every worked number with NumPy and ml_dtypes and writes `numbers.json`, `recompute.out` and the emulator test vectors `inputs/fp_vectors.json`.
- `derive_new_visuals.py` (pure Python, seconds) writes `new_visuals.json`: the float32 cancellation of 1.0001 and the three reduction trees of the eight numbers.
- `check_page.mjs` (run from the repo root with node) compares the page's emulator with NumPy and ml_dtypes on 2,940 values, the softmax and Kahan traces, the Summation lab on 9 cases and 36 numbers quoted in the Reading text with `numbers.json`; it clicks every control at 390 px dark and 920 px light with reduced motion and writes screenshots to `../.shots/check/`. Since 2026-10-24 it also checks the reduction trees against `new_visuals.json`, the toolbox's first non-finite logits (16.64, -88.73, 88.73, 7.63), the NaN stepper's counts, reads the Reading numbers from `textContent` (closed blocks included), and (since 2026-11-07) confirms that every animation and stage plays when scrolled into view and none moves under reduced motion. 241 checks, 0 fails.
- Measurements on this laptop (Apple M1 Pro, Python 3.13.5, NumPy 2.5.3, ml_dtypes 0.6.0, PyTorch 2.14.1, MPS), 2026-10-05:
  - `inputs/measure_a.py` (about 1 min): bit patterns, format constants, summation error to 10^6 terms, Thinking Machines' 8-number snippet, 20 orders, `torch.sum` at 1/2/4/8 threads, MPS `index_add_` and `sum`. Output `inputs/out_a.json`, log `inputs/measure_a.log`.
  - `inputs/measure_b.py` (about 2 min): one training step of HuggingFaceTB/SmolLM2-135M on 4 x 128 tokens of Tiny Shakespeare in float32 (CPU) and pure float16 at 7 loss scales and bfloat16 (MPS); gradient exponent histogram, underflow and non-finite counts, lost updates. Output `inputs/out_b.json`, log `inputs/measure_b.log`.
  - `inputs/nan_demo.py`: the naive softmax NaN, `detect_anomaly`, the fused loss. Output `inputs/nan_demo.out`.
- Library source at a pinned version: `inputs/pytorch_v2.14.1/excerpts.txt` (logsumexp, BCE with logits, log_sigmoid, softplus, softmax kernel, GradScaler defaults, LayerNorm and RMSNorm eps, Welford) and the notes `randomness.md`, `numerical_accuracy.md`, `amp.md`. OFP8 spec text extract: `inputs/ofp8_spec_extract.txt` (fetched through the Wayback Machine; opencompute.org blocks scripts).

## Departures from the child method
No "what is in production now" section by that name: production practice is spread through sections 8 to 11 (PyTorch determinism settings, the fused losses' real source, GradScaler and autocast defaults, measured on a real model). The FP8 and 4-bit material is deliberately short and linked, because the Quantization and precision page owns it. Page size is about 335 KB, slightly over the 300 KB guide of the time (retired 2026-10-17; now about 1 MB for a child page): about 120 KB is MathML for about 620 formulas.

## The 2026-10-24 rebuild to the teaching contract
- **Top**: the core idea in one sentence, a new static hero (every format's bits to scale above its representable range on one log axis, with SmolLM2's median gradient marked inside float16's subnormal zone), "You need" with the owners of neighbouring concepts, new terms, the summary table; the labels note moved to a closed block.
- **Sections merged and renumbered** (14 to 10 plus Depth): old 1 (binary, integers) folded into section 1 with IEEE 754 (two's complement in a closed block: below the reader on first read); old 5 (standard model) merged into section 4 with cancellation; old 13 (research) and 14 (mistakes, now one checklist) are closed blocks in Depth. The "The question" boxes and "What it is used for in ML" boxes were removed; their content that taught something was folded into the prose.
- **New visuals inline**: hero; cancellation digits (static); reduction trees for 1, 2 and 4 threads (toggle, real float64 sums); naive against stable curves for BCE, logsigmoid and softplus in three formats (one control per variable, emulated rounding); NaN spread through a linear layer (4-step stepper). The Summation lab tab moved into section 5 (it explains one mechanism); its measured table went into a closed block. The Float explorer stays a tab (used across sections 1 to 3).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `nc-tab`); the mode toggles no longer call play.
- **Moved to closed blocks (depth)**: two's complement, flush to zero, the rounding bound and its check, stochastic-rounding provenance, TF32 flags and fnuz variants, the 1e-8 cancellation measurements, log1p values, Welford trace, the summation bound proof and table, PyTorch determinism controls, PyTorch logsumexp source, the logsigmoid and BCE derivations, epsilon details, the 2017 paper's quotes, PaLM and ViT-22B, research, mistakes.
- **Owned elsewhere**: MX block details (E8M0, E2M1 values) are Quantization and precision's; z-loss is Normalisation, residuals and stability's; the matrix condition number is Linear algebra's (section 11).

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 66.2 min | 50.9 min |
| Reading, closed details | 2.3 min | 13.4 min |
| Other tabs | Float explorer 3.6, Summation lab 2.1, Further reading 4.4 | Float explorer 3.6, Further reading 4.4 |
| Visuals in Reading (audit count, SVG at least 120 x 80) | 3 | 9 |

Why about 51 minutes is right: the page owns ten mechanisms (bits, gaps and rounding, formats, conditioning and cancellation, summation, determinism, stable softmax, the stable toolbox, mixed precision, NaN hunting), each with its measured numbers, its picture and its formula, and every remaining core unit in the ledger is needed to understand one of them. The measured minutes overstate prose: about 1,400 of the 11,700 core words are the hidden LaTeX annotations inside the MathML (the audit's text walker counts them), about 2,500 are MathML tokens of about 600 formulas, and about 650 are script-drawn bits and counters. The prose itself reads in about 30 minutes. What made the old page long but was not needed on first read (derivations, provenance, library source, per-run tables, research and mistakes) is now closed.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
501 units: core 362, depth 96, fat 41, owned 2 (MX block details on Quantization and precision). 489 drafted by `ledger.py init`, keys proposed by matching each unit's longest surviving phrase and reviewed by hand (units whose numbers vanished were checked one by one); 12 added by hand for script-rendered visuals and tables. Fat units carry a `note` (question wind-ups, navigation, pointers to the removed tab, restatements, decimal and binary place-value examples below the reader).

2026-10-26 (final follow-up sweep): the depth block's DeepSeek-V3 pointer names the paper page's FP8 training section (#s-fp8); its Quantise and accumulate tab was merged into the Reading tab.

## The 2026-11-07 pass: split layout, three 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need page's Fig. 3 scene as the style reference and Linear algebra and Information theory as sibling examples. Nothing was re-condensed.
- **Templates**: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (storage key `nc-tab`) copied from `.claude/skills/explainer-page/build/templates/`. The page's own `#t-read .an-ctl` rules out-ranked the stage bar's (it wrapped at 390 px); three scoped rules in `20_read_a.html` restore the template's bar inside `.stg`.
- **Split layout**, Reading: the idea (hero, static 2D); section 1 (decode card); section 2 (E4M3 grid, with the ulp and epsilon text); section 3 twice (the table's notes beside the spacing staircase; the formats list beside the formats stage); section 4 (cancellation digits); section 5 twice (Kahan animation; summation lab with the million-number measurements); section 6 (reduction trees); section 7 (softmax stage); section 8 (toolbox curves with logsigmoid, BCE and softplus); section 9 (loss-scale slider beside Failure 2); section 10 (NaN stage). Full width: "You need", new terms, the summary table, the four kinds of bit pattern, rounding, the formats table, conditioning, variance and Welford, the start of section 5, the determinism measurements, log-sum-exp, online softmax, epsilons and the toolbox table, Failures 1 and 3, the bf16 paragraph, the NaN causes table and the hunt, Depth. Float explorer: notes left, inputs right, the seven format cards full width below. Further reading unchanged.
- **Three 3D stages** (renderer v2: few large objects per step, camera per step, glass plates, flows), each driven by this page's emulator (`20_js_fp.js`):
  - `27_js_sc_1fmt.js`, section 3 (new): the loss 2.40760596 as `FP.enc(FP.rnd(loss))` in float32, bfloat16, TF32, float16, E5M2 and E4M3, one row of bit blocks each (a 1 stands up, a 0 lies flat), built from float32 step by step with flows on the kept bits; the last step labels each row's largest value and epsilon.
  - `27_js_sc_2sm.js`, section 7 (replaces the 2D naive-against-stable animation): logits (1000, 999, 0) naive at the back and stable in front, the naive exponentials breaking through a glass ceiling (the format's largest number, labelled as not to scale), sum and divide giving NaN, NaN, 0; then the shift, the exponentials in (0, 1], the 1.368 denominator, p and log p, loss 1000.313 and its gradient. Format chips (float32, float16, bfloat16) swap the values and replay; the stored bits of each step are shown under the step list (the old animation's lanes).
  - `27_js_sc_3nan.js`, section 10 (replaces the 2D four-step stepper): X, W and Y as glass plates with bar fields, NaN cells as red blocks, flows along the row the NaN takes forward and the column it takes backward. Values are the illustrative ones of the old stepper (`NC_NAN.NS` in `25_js_rd_new.js`).
  - The stages export `NC_FMT` and `NC_SMSC`; `check_stages.mjs` compares them with `numbers.json` (`loss_*`, `sm_*`).
- **2D animation with step lists**: the Kahan animation is now four explained stretches (naive) or eight (Kahan) of the eleven additions (`sx-kahN`, `sx-kahK`; every number in the lists is from the float16 trace, `numbers.json` `kahan_trace`); its per-step caption was removed (the list carries it).
- **Kept 2D**: the hero (its second half is a range on a log axis), the E4M3 number line, the spacing staircase (log-log), the reduction trees, the toolbox curves, the summation lab, the loss-scale histogram and every table. A 3D matrix-multiply accumulation scene (16-bit tiles into a float32 accumulator) was considered and not built: its message is error against N, which the summation lab draws better flat.
- **Checks**: `check_stages.mjs [shots dir]` (stages and the Kahan animation play on view, step to the end with one list item per step in every mode, flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400 px, stage values match `numbers.json`); `check_page.mjs` (its never-autoplay assertion is inverted: every animation and stage plays when scrolled into view and none moves under reduced motion; the softmax and NaN checks drive the stages). The rendered text legitimately contains NaN and Infinity, so the stage check looks only for `undefined` and `[object`.

| | Before (2026-11-07) | After |
|---|---|---|
| Reading core (230 words a minute) | 36.4 min (8,364 words) | 40.7 min (9,351) |
| Reading closed details | 9.3 min | 9.3 min |
| Float explorer / Further reading | 3.5 / 4.5 min | unchanged |
| Visuals in Reading (audit) | 9 | 11 (three stages; the 2D softmax animation and NaN stepper replaced) |

The four extra minutes are the four step lists (each step says what its picture shows, with its numbers) and the stage's stored-bits readout under the softmax list. Ledger: 501 units, core 361, depth 95, fat 43, owned 2; four units re-keyed to the new wording (278, 280, 281, 501); `ledger.py check` problems 0.
