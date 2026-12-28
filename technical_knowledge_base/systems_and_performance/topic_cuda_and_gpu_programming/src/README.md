# Source of "Topic: cuda-and-gpu-programming"

Root of the topic (storage key `cuda-tab`). Built 2026-10-05 by a team of tab agents (`read/`, `sim/`, `compile/`, `lab/` each have their own README); rebuilt on 2026-10-23 at the topic close, after its eight children were rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`), with the method of `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`. Editing only, no new runs. Examples followed: the inference and training roots.

## 2026-12-28: three tools moved into their lessons

| Tool | Now in | Left here |
|---|---|---|
| Compiler explorer `t-compile` | lesson 11, `compiler_stack` (same data, more kernels) | `src/compile/`; `build_data.py` writes that page's `32_js_cmp_0data.js`, `check_embed.py` checks that page |
| Kernel lab `t-lab` | lesson 13, `fusion` (its build reads `src/lab/out/data.json`) | `src/lab/`; its checks look at that page |
| GPU simulator, divergence | lesson 3, `warps`, Advanced A1 | two quotes in Advanced 3 |
| GPU simulator, occupancy | lesson 9, `registers_and_block_size`, Launch calculator | Advanced 3, closed box `rd-occ-more`: the cards that calculator lacks, the 168-register kernel, when low occupancy wins, Triton, Nsight |
| GPU simulator, latency hiding | stays, tab `t-sim`: no lesson has an adjustable one with the M1 measurement | whole |

The page went from 808 to 315 KB, the GPU simulator tab from 13.6 to 6 minutes. `sim/out/data.json` stays complete (other pages read it); the page embeds only its latency runs. Ledger: units of a moved tool are `owned:` by the lesson with a key found there, or depth in Advanced; only how-to-read-the-picture lines and one tab name became fat. The sections below describe the page with the old tabs.

## 2026-12-27: rebuilt as lesson 0 of the course

Plan: `lesson_plan.md`; course: `course.md`. The Reading tab is new (`parts/20_read_*.html`, `23_js_l0.js`); the old one is the Advanced tab (`parts/30_tab_adv_*.html`, `t-adv`), with its ids and section numbers. Three tools have since moved to lessons 3, 9, 11 and 13 (above). Sections below this one describe the page before the course: where they say Reading, read Advanced.

| Minutes (230 words a minute, `html_utils/audit_pages.mjs`) | Before | After |
|---|---|---|
| Reading, main line + closed asides | 28 + 4 | 23 + 8 |

- **Figures**: drawn with the world's helpers (`world/world_draw.js`). `parts/11_strip.html`, `20_read_v_map.html`, `22_js_l0_data.js` and `lesson0/static/` are written by `lesson0/make_static.mjs` (called by `build.sh`). When a lesson is published: its id into LINKS, its time into TIMES, its old page out of EARLIER.
- **Numbers**: `lesson0/run.sh` runs the programs on card 0 (needs the machine's `card` helper) and keeps their text in `lesson0/out/`. The puzzle's three times are the world's.
- **First review round (same day)**: a whole pass over the numbers is an "operation"; one statement of the crossing point; the price of a launch from a kernel that does nothing (`empty.cu`); PyTorch and our kernel timed in one Python program (`big.py`, `ours.cu`), the million dropped; thread block introduced in section 3; the lesser C++ signs in a closed box; orders and waiting explained before the timings.
- **Second round**: one cost model (443 once, 4.45 for each operation); no factor against 16 cores in the main line; the three names in a table; each failure says what was run.
- **Corrected in Advanced and the older tabs**: old binaries run on new cards only if the driver is as new as the toolkit that wrote the PTX; `tcgen05` also assembles for sm_100f, sm_103a and sm_110a; the "f" kind of target; 48 or 64 warps and 100 to 228 KB hold for the calculator's cards, not for all; threads of a warp need not move in lockstep; versions dated. The child cards became the course map.
- **Checks**: `python3 lesson0/check_lesson.py`; from the repo root `node <src>/lesson0/check_figs.mjs [shots]`, `python3 html_utils/term_order.py <page>`; `check_stages.mjs`, `read/check/*` now look at `t-adv`.

## Build and check
- `sh build.sh` writes `../index.html` from `parts/`. Children read `sim/out/data.json`, `lab/out/data.json`, and `compile/` (the `kb-gpu-lab:1` image): keep those paths.
- `sh html_utils/checkpage.sh <this page>`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0 (2026-10-23).
- `python3 html_utils/ledger.py check <this page>`: problems 0.
- From `src/`: `python3 -I read/check/check_embed.py` (41 tagged prose numbers), `python3 -I sim/code/check_embed.py`, `python3 -I compile/check_embed.py`, `node sim/code/check_js.mjs` (from `sim/`), `node lab/check/check_js.mjs`. From the repo root: `node <src>/read/check/check_read.mjs <shots>`, `node <src>/sim/code/check_ui.mjs`, `node <src>/lab/check/check_page.mjs <shots>` (all clean on 2026-10-23).
- Motion (2026-11-12): the hero stage and the explained animations play once in view and stop for good on any control or the last step; the simulators and compiler widgets never play by themselves (see the 2026-11-12 section). `node src/check_stages.mjs` from the repo root checks it.

## Tabs
| Tab | Decision on 2026-10-23, and why |
|---|---|
| Reading `t-read` | Rewritten as a map (below). |
| GPU simulator `t-sim` | **Kept with three sections**: divergence, occupancy (validated against `cuda_occupancy.h`) and latency hiding, renumbered 1 to 3. They are the SM's execution model that the programming model, memory hierarchy, writing kernels and profiling pages all lean on, and outside pages (GPU architecture, memory technology) link to them. **Retired**: coalescing and the 32 x 32 transpose, shared-memory banks, and tiling with its tile-size chart, which duplicated GPU memory hierarchy sections 1, 3 and 4 (that page owns them with its own widgets and the same M1 numbers). Their parts (`31_tab_sim_*.html` as they were, `31_js_sim_4coal.js`, `31_js_sim_5bank.js`, `31_js_sim_8tile.js`) went to `retired/parts/`; retired parts were deleted on 2026-11-18 (in git history). Their data stays in `sim/out/data.json`, which memory hierarchy reads. |
| Compiler explorer `t-compile` | **Kept unchanged** (one sentence updated): real PTX and SASS for eleven CUDA and three Triton kernels on four targets, cited by six children and two outside pages. |
| Kernel lab `t-lab` | **Kept without its sections 1 and 2.** The softmax and matmul ladders are now taught by Writing kernels (hero and sections 1 and 4), which quotes these runs; a box in their place says so. What stays spans several children on the running example: softmax fused into the matmul, attention naive against online, what changes on an H100, the Triton side, the method. Sections renumbered 1 to 5. Retired parts (the old `33_tab_lab.html`, `33_js_lab_2soft.js`, `33_js_lab_3mm.js`) were deleted on 2026-11-18 (in git history); setup moved to `33_js_lab_2setup.js`. |
| Further reading `t-more` | Child cards with current titles and each header's time; the tab cards describe the trimmed tabs; section references renumbered; neighbour times set to their headers (or dropped where the target states none). |

## What changed in the Reading tab
- **Top**: the core idea in one sentence (a kernel runs on tens of thousands of threads in warps of 32 and is limited by the bytes it moves, so GPU programming is keeping every thread busy while moving fewer bytes per useful operation); a hero that is a static annotated map of one PyTorch call down the stack (code, the four sources of a kernel, the compiler, the launch, the GPU's SMs, memory ladder, tensor cores and several GPUs, then checking), each box naming the child and section that owns it; "You need" (Performance math, GPU architecture); ten new terms; the evidence labels and toolkit versions in a closed block.
- **Kept as the root's own**: section 1, one call from PyTorch to the GPU (dispatch, kernel choice, the asynchronous launch, the eager against compiled timeline, the measured softmax and its disturbed run, the three regimes); section 3's thread-warp-block-grid ladder, SIMT, divergence and occupancy as definitions; section 5, the running example unfused and fused (the bytes slider, the measured MLX and Kernel lab results, why the win grows with the ridge point); section 9, the CUDA, HIP, Metal and Triton vocabulary.
- **New comparisons**: section 2, every lever (13 rows) against the limit it attacks, what it buys with its evidence, what it costs, and its owner section; section 6, five ways to get a kernel (torch.compile, a library, Triton, Gluon and CuTe DSL, CUDA C++ and CUTLASS) with the CUDA and Triton softmax side by side; section 7, tensor cores by generation in a three-row table plus the sm_120 trap; section 8, Nsight Systems against Nsight Compute.
- **Moved to the owners (orienting sentence and link left)**: the grid slider and the divergence animation (programming model; the GPU simulator keeps divergence), the memory table, coalescing figure, bank paragraph and tiling animation (memory hierarchy), the softmax passes table, the Boehm bars, the M1 ladders and the correction (writing kernels), the library table, cuBLAS inventory, tile shapes and TMEM (libraries and tensor cores), the vadd PTX and SASS listing (Compiler explorer), torch.compile's chain and numbers (compiler stack), the benchmarking rules (profiling), FlashAttention's lineage (writing kernels) and proof (paper page).
- **Volatile, moved to tech news** (where the keys already are): ROCm 10, Hyperloom and AMD Skills (2026-09-14), CUDA in Rust (2026-09-21), Cohere's megakernel (2026-09-14); a dated closed block in section 9 points there.
- **Into closed blocks**: evidence labels, corrections to the old page (ncu clocks and cache control, do_bench), the dated news, interview rehearsal.

## Length judgement
| Tab | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading (230 words a minute, `html_utils/audit_pages.mjs`) | 46.4 + 1.8 | 25.2 + 3.6 |
| GPU simulator | 26.8 + 2.4 | 13.6 + 1.7 |
| Compiler explorer | 19.2 + 3.1 | 19.3 + 3.1 |
| Kernel lab | 19.4 + 5.4 | 14.3 + 4.9 |
| Further reading | 4.4 | 4.4 |
| Visuals in Reading | 6 animations and figures, 4 bar charts | hero map, journey before/after, fusion bytes slider, the lever and comparison tables |

Why about 25 minutes: the root now holds only the map, the definitions every child assumes (kernel, launch, stream, warp, SIMT, occupancy, the memory ladder, fusion, PTX and SASS), four comparisons no child can make (every lever with its owner, five ways to get a kernel, tensor cores by generation, the four vocabularies), the running example end to end, and orientation paragraphs that each end in a link. About a fifth of the core words are the two comparison tables and the code side by side. Shorter would drop a definition the tables rely on or the running example the labs measure.

## Knowledge ledger (`ledger.json`)
710 units drafted by `ledger.py init` from the page as built before the rebuild: core 426, depth 94, owned 132 (memory hierarchy 68, writing kernels 29, profiling 13, Triton 6, libraries 6, compiler stack 4, streams 2, programming model 2, FlashAttention paper page 1, Numerical computing 1), volatile 2, fat 56; problems 0. Keys were found by script (the longest phrase of each unit on the rebuilt root, then on a child or tech news) and the residue labelled by hand. Fat units carry a `note`: headings, wind-ups, predict questions whose answers are kept, controls and reading guides of retired widgets, the old child list with stale titles and times, stale tab lists.

## The topic close (2026-10-23): other pages of the topic
- Every child's Further reading: the root's and siblings' times set to each header (`25 min, plus 4` for the root), and the root's description rewritten for its new tabs.
- Programming model: divergence now points to the root's GPU simulator, section 1 (was "the parent's section 2 animates it").
- Memory hierarchy: the M1 stride, bank and tiling numbers now say they were recorded by the root's simulator scripts; the naive-matmul example points to Writing kernels; the tiling animation's note points to the root's section 4; a closed "Any stride, in one rule" block absorbs the gcd(s, 32) bank rule and the M1 transpose result from the retired simulator section.
- Writing kernels: the Numerics lab tab became "the closed workbench in its section 5" of Profiling; the Rust pointer goes to the 2026-09-21 tech news; the closed sanitizer and tolerance block links its owner, Profiling section 5. Its citation of memory hierarchy is right: the 16 KB staging tile is Writing kernels section 5.
- Triton and Gluon: the Numerics lab pointer now names Profiling section 5.
- Libraries and tensor cores: the M1 matmul comparison cites the Kernel lab's runs as taught in Writing kernels section 1.
- Compiler stack: the root's section 8 is described as defining PTX, SASS and the fat binary.
- Profiling: compiler stack's "bits nobody prints" is its section 4 (was 3), with its scoreboard replay (was the SASS, decoded tab).
- Child ledgers re-keyed where a key had captured a stale reading time.

## 2026-11-12: split layout, a 3D hero (renderer v2), explained and autoplaying animations (layout rollout)
Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after the eight children were rebuilt in the same rollout. Copied unchanged from the templates: `parts/02_split.html` (in `build.sh` after `01_head.html`), `parts/25_js_s3.js` (renderer v2), `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `cuda-tab`).

**Reading tab.**
- *The idea* (`#rd-s0`): split with the new stage `stg-hero` (`parts/26_js_sc_hero.js`), replacing the HTML stack hero: one kernel's life in ten steps, one per owner: the call on the CPU, the four sources of a kernel, PTX and SASS into a fat binary, the stream, the grid landing on the SMs, warps of 32 (one split by a branch), the memory ladder, tensor cores, several GPUs, the profiler's timeline. The camera moves in close for the steps about one part. Driven by `RDC` (the softmax runs, 166 GB/s, the divergence ratio 1.86, the vector add's 12 registers, 8,192 blocks, the H100 SXM figures the page cites); counts drawn (11 SMs, 6 HBM stacks, 4 warps, 2 GPUs) are labelled illustrative. The step list `sx-hero` carries what the old boxes said, and each item links the owning child's own figure (`#stg-...`) instead of re-teaching it. "You need", the new terms and the evidence labels moved to a full-width section `#rd-need` under it. Two prose keys added to `read/code/summarize.py` (`sm_rows`, `sm_ms1`); `22_js_rd_data.js` is unchanged.
- *1 One call*: split; the timeline card (sticky) right, two step lists left (`sx-jr-eager`, `sx-jr-comp`, the one for the chosen version shown); the per-step caption is gone (the lists carry its text). Plays on view.
- *5 Fusion*: split; the bytes-to-scale card right, `sx-fu-unf` and `sx-fu-fus` left; the fused list links Writing kernels' Fig. 6 for the kernel block by block. Plays on view.
- *2, 3, 4, 6 to 10*: full width (tables, definitions, code side by side; no visual invented). The child cards now state "Child page, about N min, plus M in closed details." from each header on 2026-11-12 (Programming model 37 + 16, Memory hierarchy 31 + 11, Writing kernels 42 + 14, Triton 44 + 8, Libraries 36 + 9, Compiler stack 44 + 24, Profiling 31 + 9, Streams 35 + 15).

**GPU simulator.** The three sections are splits, text left, the simulator card right spanning both rows (not sticky: taller than a window), the OS root's pattern (`#t-sim .sim-sp` rules in `31_tab_sim_1.html`). The three simulators replay a run the reader configures (up to 64 warps placed, hundreds of cycles), so they are widgets (rollout rule 3b): no autoplay, no step list, opening on the finished run. The lead links Programming model's Figs. 2 and 3 for the ideas; what stays is any input, the occupancy calculator checked against `cuda_occupancy.h`, and the M1 Pro runs.

**Compiler explorer** (a tool tab). Sections 1, 3, 4, 5 and 7 are splits (text, predictions and lists left; the card right, sticky); 2 (the three-pane explorer), 6, 8, 9 and 10 stay full width (they need the width or are tables). Section 1's pipeline and section 3's instruction replay are widgets opening on their last frame; section 1 now links Compiler stack Fig. 4 and Triton Fig. 3, which teach the stages. Section 4 is now a static log-scale chart with what each row means as a list on the left (it was a caption stepped row by row), linking Libraries Fig. 2. Section numbers are unchanged (other pages cite sections 4 and 6).

**Kernel lab.** Section 1 (fusion) is a split: the design card and the measured bars right (sticky), three step lists left (`lab-fu-sx-U`, `-F2`, `-F1`), replacing the per-step caption; it plays on view. Section 2 is a split: the one-row online-softmax check (a widget, opening on its last step where both methods agree; the mechanism is Writing kernels' Fig. 6) and the measured attention chart right, the text left. Sections 0, 3 to 5 full width.

**Controllers.** `RD.anim` is the template's; the three tab cores (`31_js_sim_2ui.js`, `32_js_cmp_1core.js`, `33_js_lab_1core.js`) got the same rules: play once half in view unless `auto:false`, pause off screen, stop for good on any control or the last step, never under reduced motion, mark the step list, `data-playing` on the card; `start:'end'` opens a widget on its last frame.

**Kept 2D, and why**: the timeline (lanes over time), the bytes to scale (a number on an axis), the measured bar charts, the simulators' issue-slot grids and occupancy curves, the compiler tool. The root draws no other 3D stage: every spatial mechanism already has its stage on the child that owns it, which the hero and Go deeper lines link to.

**Length.** Reading 25.2 core + 3.6 closed before, 29.4 + 3.6 after (230 words a minute, `html_utils/audit_pages.mjs`); the 4.2 minutes added are the hero's step list (the map of which owner acts where, with figure links, which the old boxes said in fewer words) and the two animations' step lists, whose text was script-drawn captions before and so not counted. GPU simulator 13.6 to 13.8 + 1.7; Compiler explorer 19.3 to 20.7 + 3.1 (the tensor-core rows now listed at once); Kernel lab 14.3 to 15.3 + 4.9 (the fusion step lists); Further reading 4.5. Header: 29 min, plus 4. Still a map: nothing re-teaches a child.

**Ledger**: 712 units, core 428, depth 94, owned 132, fat 56, volatile 2; `ledger.py check` problems 0. Re-keyed six units whose keys spanned elements now in different columns (328, 543, 547, 557, 634, 639); added 711 (child cards, key "Child page, about") and 712 (the hero).

**Checks (2026-11-12)**: `sh html_utils/checkpage.sh`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0; `node src/check_stages.mjs` (new: the hero stage and the three explained animations in every mode at 1400 light, 920 light and 390 dark: autoplay on view, one list item per step, last step, flows stop off screen, nothing moves under reduced motion; the six widgets never play by themselves and open on their last frame; splits two columns at 1400 in all four tabs): 0 problems; `python3 -I read/check/check_embed.py`: OK; `python3 -I sim/code/check_embed.py`: 34 passed; `python3 -I compile/check_embed.py`: 2297 pass (fixed: its node program now goes on stdin, it was longer than Linux allows for one argument); `node sim/code/check_js.mjs`: 0 mismatches; `node lab/check/check_js.mjs`: 82 checks, 0 fail (fixed: `retired/` is not in the repository, so its text checks are skipped when absent and only the arithmetic is checked); `check_read.mjs`, `sim/code/check_ui.mjs`, `lab/check/check_page.mjs`: clean.
