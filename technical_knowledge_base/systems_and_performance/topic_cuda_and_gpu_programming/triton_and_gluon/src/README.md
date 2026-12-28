# Triton: think in tiles: sources, scripts, outputs

`bash build.sh` writes `../index.html` from `parts/` and the recorded runs. `20_read_*.html` is lesson 18, `30_tab_adv_*.html` the older page (Advanced).

## Rebuilt as lesson 18 (2026-12-28)
- **What and why.** The old Reading tab taught everything that Triton's compiler does, without a card. A reader who comes from lesson 13 needs one thing first: what can you leave to a compiler, and what stays yours? The plan is in `lesson_plan.md`. Reading was 37 min plus 9 closed; the lesson's length is in its header.
- **Moved to Advanced**: the whole old Reading tab, ids kept (`#rd-one`, `#rd-s1` to `#rd-s12`, `#stg-hero`, `#stg-at`, `#stg-comp`), CSS scoped to `#t-adv`; `21z_js_adv_on.js` and `49_js_adv_off.js` give the old scripts' drawing functions to that tab. Each section says which lesson section it extends and what the RTX 5090 did (from the inventory of 2026-12, one start each).
- **Corrected in Advanced**: `tl.dot` cuts float32 to TF32 and does not round it; aligned loads are not faster for a vector add; grouped order helps only for very large matrices; sm_120 has TMA; Gluon's extra stage in 3.9.0; the kernel with descriptors needs an allocator; 32-bit offsets end in an error on the card. The compiled data stay those of Triton 3.8.0, labelled.
- **Config explorer**: a column with measured times for sm_120 (`lesson18/configs.py`, `22a_js_measured.js`).
- **Runs** (`lesson18/`): `run.sh` runs everything under the card's lock and keeps the text in `out/`. `square.py`, `ten_numbers.py`, `softmax.py`, `matmul.py` are the programs on the page; `measure.py` has the times, `loops.py` the loops of section 7, `checks.py` right and wrong, `look.py` the counts in the PTX, `first.py` the first launch, `helion_softmax.py`, `wrap.py` (`triton_op`), `configs.py`. `kernels18.py` cuts the kernels out of the page's programs, so that what is measured is what is printed. `fill.py` puts the numbers into the text; `check_numbers.py` recomputes those written by hand; `check_listings.py` runs the programs as the built page prints them; `check_lesson.mjs` looks at the lesson in a browser.
- **Ledger**: old `core` units are `depth` now; 24 `core` units for the lesson.
- **After review round 1 (2026-12-28)**: program and tile come before the first kernel (sections 1 and 2 changed places); section 6 accounts for every shuffle; the matmul is shown in three parts and writes float16 for float16 inputs, like PyTorch; `torch.compile` gets a plain launch (`triton_op` and `wrap_triton` are only for named operators); the slow numbers of section 7 stand at random places, and `loops.py` shows why the tile of 32 is slower (finished numbers held still, a comparison in every turn). `launch.py`: where a launch spends its time on the processor. `advanced18.py`: one value of the Advanced tab again.
- **After review round 2 (2026-12-28)**: section 6 draws the largest score of a real row on its way through shared memory (`tt-path`, values from `out/queue.txt`); the TF32 row of section 5 has a least time (half the 16-bit peak, NVIDIA's table; not measured by us); `tf32x3` and the number of warps moved into asides; `num_stages` is explained before the message that names it. New: `queue_or_idle.py` (a compiled model against line by line, on an idle card and behind a long kernel; the one-row softmax cold and after steady load).

## The older page

`sh run_all.sh` reproduces every output (Docker and the `kb-gpu-lab:1` image from `../../src/compile/image/Dockerfile`; CUDA 13.4.2 tools, Triton 3.8.0, CPU PyTorch 2.14.1; image id `sha256:072ecc4d24a3...`). No NVIDIA or AMD GPU was used for these.

## Code (`code/`)
- `kernels_tg.py`: the page's Triton kernels (vector add, row softmax, tutorial-03 matmul, FlashAttention forward with causal option, a tensor-descriptor matmul with optional warp specialisation). Shown verbatim on the page.
- `interp_tg.py`: runs them with `TRITON_INTERPRET=1` on the CPU against PyTorch, plus two mistakes (non-power-of-two block, block shorter than the row) -> `out/interp.json`.
- `compile_tg.py`: `triton.compile` with an explicit `GPUTarget` for sm_80, sm_90a, sm_100a, sm_120, gfx942, gfx950; every stage to `out/ir/`, resource usage and instruction counts (cuobjdump) -> `out/compile.json`. `main`: the page's kernels, three vector-add specialisations, TMA matmuls. `sweep`: tutorial 03's 16 CUDA configurations, num_stages 1 to 6, num_warps 1 to 16 (4 GPUs), softmax BLOCK x num_warps (sm_90a).
- `gluon_tg.py`: Gluon tutorial 02's memcpy for R = 1 to 16 (sm_100a, sm_90a), Triton's own `to_linear_layout` for 8 layouts, a Gluon vector add -> `out/gluon.json`.
- `passes_tg.py`: `MLIR_ENABLE_DUMP=1` for the matmul (sm_90a, sm_80) and the vector add (sm_90a): every pass, whether it changed the IR, and the snapshots the page shows -> `out/passes.json`.
- `inductor_tg.py`: real Inductor output for two small graphs via `cpu_backend = "triton"` (a stand-in driver answers the target query; the kernels cannot execute without a Triton CPU back end) -> `out/inductor/`.
- `recompute.py`: the Python reference for every derived number (grouped ordering, the shared-memory rule, MMA counts per K step, occupancy, layout bases, causal fraction) -> `out/expected.json`; asserts the rule and the bases against the compiled and printed data.
- `build_data.py`: `out/` -> `parts/22_js_data.js` (`window.TGD`), with IR excerpts (layout lines plus the lines carrying the discussed operations; debug locations removed).

## Checks (`check/`)
- `check_embed.py`: the page embeds exactly `parts/22_js_data.js`; `build_data.py`, run into a temporary file (the check never rewrites a part), regenerates it from `out/`: byte for byte when every IR file is present, and otherwise every excerpt whose source is committed plus all other data must be equal, while the LLVM IR, AMDGCN, SASS and some PTX excerpts (files not committed: Docker `run_all.sh` writes them, no GPU needed but the kb-gpu-lab:1 image is) are checked as embedded (2026-11-16, so it passes on a fresh clone); 21 hand-written prose numbers agree with the data.
- `check_js.mjs`: the page's JavaScript against `recompute.py`: occupancy 136/136, shared memory 88/88, layout bases 8/8 (equal to Triton's printed bases), grouped counts 162/162.
- `check_ui.mjs`: every control in every tab at 390 px dark and 920 px light; no errors, NaN, undefined or sideways scroll.
- `check_stages.mjs` (2026-11-12, about 4 minutes, from the repo root): the rollout checks, see below.

## Inputs
- `inputs/gluon_tutorial02_published.json`: the GB200 throughputs and the instruction table printed in Gluon tutorial 02 (v3.8.0), copied by hand.
- `inputs/triton_3.8.0_release_notes.md`: the release body from the GitHub API (2026-10-05).

## Departures from the child-page method
- No measured timings at all: Triton has no Metal back end and no NVIDIA GPU was available. The evidence is the interpreter (correctness) and real compiler output (what the code becomes), labelled "compiled here".
- One before/after animation per mechanism that replaced another (scalar against vector loads; row-major against grouped order); the pipeline and online-softmax animations already exist on siblings and are linked.

## Not committed (`.gitignore`; regenerated by `run_all.sh`)
cubins, LLVM IR, SASS dumps, AMDGCN and the large PTX files in `out/ir/` (about 10 MB).

## The 2026-10-23 rebuild to the teaching contract
Editing only; no new compiles or runs (every visual uses `out/` data already embedded).
- **Top**: the core idea in one sentence, a static hero figure (`parts/28_js_rd_hero.js`: Triton source, the compiler stages with its four decisions at TTGIR, the tensor-core instruction each of six targets runs, from `TGD.exp.mma_per_kstep`), "You need", new terms, the who-decides table. The versions box is a closed block.
- **New visuals inline**: a causal tile diagram in section 4 (`29_js_rd_causal.js`, static, n_b = 8 illustrative, the 8,192 fraction stays derived from `TGD`); an autotuning stepper in section 6 (`34_js_rd_at.js`: tutorial 03's 16 configurations compiled for sm_90a, 5 over the 227 KB limit, 11 timed, cost = configs x 125 ms derived from the do_bench defaults, winner not run here).
- **Moved**: the Layout explorer tab is now a card in Reading section 8 (`#ly-card`, `33_js_lay.js` renders through `RD.onRender`; `33_tab_lay.html` removed), beside the claim it proves. SVG labels raised to 11 px. Compiler stages and Config explorer stay as tabs: they are tools used from sections 3, 5, 6, 7 and 8 across all kernels, targets and configurations.
- **Section 11 is new: "Which tool"**: the torch.compile / Triton / Gluon / CUDA ladder (was at the top) and when Triton is enough (from the old interview answer), then AMD and the Tile IR correction (visible). Intel, ROCm, neighbours and where Triton is used are a closed block.
- **Closed (depth)**: specialisation-key special cases and the cache path, the tuner's options, "Looking yourself" commands, the other TTGIR layouts, Inductor logging and `triton_op`, Gluon's module list, tutorials and users. Mistakes (section 12) stay closed.
- **Deleted as fat**: the interview section (each answer restated a section; the three unique points, axis analysis, why powers of two, and when to leave Triton, were folded into sections 1, 8 and 11), wind-ups, restated headings, the closing "not run here" note (said at the top).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `tg-tab`). The grouped-order animation opens on its static step 9 (the tutorial's comparison point) and does not move until the reader acts.
- `check/check_embed.py`: two prose strings updated for the new wording (54 against 90 tiles; 14 Gluon tutorials).

### Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute) | 38.0 min | 36.5 min (header: 37) |
| Reading, closed details | 5.5 min | 7.9 min |
| Other tabs, core | Compiler stages 2.3, Config explorer 3.3, Layout explorer 1.9 | Compiler stages 2.3, Config explorer 3.3 |
| Visuals drawn in Reading (svg, canvas) | 3 | 6 |

Core time fell only from 39.9 to 36.5 minutes counting the Layout explorer that moved in. Why that length is right: the page teaches about ten distinct mechanisms (programs over blocks and specialisation, vectorisation from hints, reductions and the register cliff, tiles and grouped order, the tensor-core instruction per target, attention, warps and the shared-memory rule, autotuning, the compiler's stages and passes, layouts, Inductor, Gluon) and every one is carried by real compiled output; about a fifth of the counted core words are code listings and compiled-output tables, which are read as reference rather than prose. The ledger shows few fat sentences in the old core: what was cuttable (interview, recaps, how-to tables, lists) is now closed or gone.

### Ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
320 units: core 224, depth 59, fat 37, owned 0, volatile 0. Fat units carry a `note` with the reason.

## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `tg-tab`). No new runs: every scene draws from `parts/22_js_data.js` (`window.TGD`, unchanged) and `TG_ARCH` (`32_js_cfg.js`).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | **3D** `stg-hero` (Fig. 1), one program, one tile | yes, 5 |
| Reading | You need, terms, who decides, evidence, versions | full width | table | no |
| Reading | 1 Vector add, specialisation key | full width | code | no |
| Reading | 1 What the compiler made of it | split | 2D layout-pass animation, three modes | yes, 6 per mode (three lists) |
| Reading | 2 Softmax | full width | code | no |
| Reading | 2 Register cliff | split | compiled grid (table card) | no |
| Reading | 3 Matmul code | full width | code | no |
| Reading | 3 Grouped ordering | split | 2D animation in six stretches, two modes | yes, 6 |
| Reading | 3 One tl.dot, six instructions; FP32 box | full width | table | no |
| Reading | 4 Attention code | full width | code | no |
| Reading | 4 Causal tiles | split | 2D static diagram | no |
| Reading | 4 Attention table, 5 warps table | full width | tables | no |
| Reading | 5 num_stages | split | 2D chart | no |
| Reading | 5 TMA, 6 code | full width | code | no |
| Reading | 6 Autotuning | split | **3D** `stg-at` (Fig. 2) | yes, 7 |
| Reading | 7 Stages | split | **3D** `stg-comp` (Fig. 3), Triton and Gluon modes | yes, 6 and 4 |
| Reading | 7 Passes | split | pass strip (reader-driven) | no |
| Reading | 7 Before and after | full width | IR listing widget | no |
| Reading | 8 Layouts | split | Layout explorer (reader-driven), with the linear-layout text on the left | no |
| Reading | 9 to 12 | full width | code, tables; details closed | no |
| Compiler stages, Config explorer | | full width | tools: wide IR listings and a wide table, used from several sections | no |

**Stages and their data.** Fig. 1 (`40_js_sc_hero.js`): an illustrative 1,152-cube FP16 matmul (9 x 9 tiles of 128, K in 36 slices of 32), C on the floor, A and B as glass walls, the K loop flowing into program 40's accumulator; then the sm_90a build of the page's matmul (`TGD.main` matmul.sm_90a: 4 stages, 64 KB, 200 registers; `#mma` warpsPerCTA [4, 1]; wgmma m64n128k16, 4 per K step) and the six targets' instructions per K step (`TGD.exp.mma_per_kstep`, log heights). Fig. 2 (`41_js_sc_at.js`): tutorial 03's 16 configurations on sm_90a (`TGD.sweep`): footprint BM x BN, height shared memory, the 227 KB plane, 5 over, 11 timed at do_bench's default 125 ms (derived), winner blank (needs a GPU). Fig. 3 (`42_js_sc_comp.js`): six plates whose depth grows with the stage's line count (206, 300, 1,696, 1,346 lines, 816 SASS instructions), tl.dot flowing down with its name at each level (from `TGD.ir`), the TTGIR plate carrying the shared buffers and the `#mma` warps; the Gluon mode follows the Gluon vector add (no TTIR, the same `#blocked` line Triton's coalesce chose). Scenes export `TG_HERO`, `TG_AT`, `TG_COMP` for the checks.

**Removed**: the 2D hero (`28_js_rd_hero.js`, carried by Fig. 1), the 2D autotuning stepper (`34_js_rd_at.js`, carried by Fig. 2), the stage boxes of section 7 (carried by Fig. 3; their text is now its step list). The vector-add and autotuning captions moved from the scripts into step lists (the vector add keeps a per-step IR or SASS excerpt in its card, which is data, not a repeat of the list). Grouped ordering was 81 one-program frames opening on step 9; it now plays six explained stretches (1, 3, 9, 18, 27, 81 programs). Kept 2D, and why: `viz_ideas.md`.

**Motion.** The three stages and both 2D animations play once in view (template rules); the vector-add and grouped toggles, and Fig. 3's chips, swap the step list and replay. The pass strip, the before/after IR and the Layout explorer never move by themselves.

**Checks.** `check/check_stages.mjs` (new): plays on view, steps, list lengths, mode swaps, no redraw off screen, reduced motion, 10 splits, label overlaps at 1400 px including mid-tween, and every number in the step lists against `TGD` and the scenes' exports (grouped counts recomputed with `TG_grouped` in both orders). `check_js.mjs` 136/136, 88/88, 8/8, 162/162; `check_ui.mjs` ok. `check_embed.py`: the prose checks pass, but its first check (the data file regenerates byte for byte) could not pass on a checkout without the uncommitted LLVM IR, AMDGCN and SASS files that `run_all.sh` writes; fixed 2026-11-16 (see the check list above).

**Length.** Reading core 8,399 words (36.5 min) before, 10,009 (43.5 min) after; closed 1,814 (7.9) unchanged. The growth is the step lists: about 1,600 visible words, most of which were captions drawn by script before (the vector add's six steps per mode, the autotuner's seven, the six stage boxes), which the audit did not count; the rest explains the three 3D figures step by step. The vector add's three lists repeat their first two steps (one list shows at a time). Every unit kept is core or depth; the length is right for about ten mechanisms, five of them with a figure explained step by step.

**Ledger**: 326 units, core 230, depth 59, fat 37, problems 0. Re-keyed: 133 (the tuner's infinitely-slow rule now in Fig. 2's step 3), 152 (the pass-strip sentence points right). Added: 321 to 326 (the three 3D figures, the Gluon mode, the vector-add lists, the grouped stretches).

## The 2026-11-16 condense (Khalid's decision to condense the longest pages)
Editing only; no new runs. Reading core 44 min (about 10,000 words, header 44) to 38 min (8,793 words); closed 8 to 9 min.
- **Cut repetition**: the n = 1,000 and no-hint step lists now say "as with n = 992" for their first two steps and keep only what differs; the Gluon "no TTIR" point stated once in each of Fig. 3 and section 10 instead of three times; the autotuning cost box no longer repeats steps 4 and 7 (bucketing and the 125 ms rule); hero step 5 lists the six instructions compactly.
- **Moved to the owner**: who issues each tensor-core instruction stays as one sentence; TMEM's 256 KB and LDTM/STTM are left to Libraries and tensor cores (ledger 94 owned there), the 1-to-4-stage pipeline animation to GPU memory hierarchy (116); TMA is linked to Libraries and tensor cores.
- **Closed**: the printed linear-layout bases and their readout (section 8 keeps the rule, why powers of two, and broadcast), AMD's differences (one-line summary stays in core), the Tile IR correction.
- **Tightened**: wind-ups and restatements in every section; every `check_embed.py` prose string kept verbatim.
- **Why 38 and not 35**: about 1,900 of the core words are code listings (vector add, softmax, matmul, attention, autotune, two Inductor listings), the compiled IR excerpt, data tables and the layout explorer's preset labels; the prose is about 30 minutes for about ten mechanisms, each carried by real compiled output.
- **Ledger**: 326 units, core 228, depth 59, fat 37, owned 2, problems 0 (23 units re-keyed to the new wording). Topic root ledger unaffected (problems 0).
