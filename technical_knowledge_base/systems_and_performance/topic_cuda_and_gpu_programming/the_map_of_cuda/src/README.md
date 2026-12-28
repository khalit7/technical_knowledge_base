# Sources, scripts and outputs: CUDA: the map

## Built as lesson 24, the last of the CUDA course (2026-12-28)
Plan: `lesson_plan.md`. A new page. The older reference (levers, five ways to write a kernel, other cards) stays in the root's Advanced tab.
- **Runs**: `CARD_NAME=<name> bash lesson24/run.sh [cases|timeline|counters|atlas]` builds outside the repository and keeps the text in `lesson24/out/` (RTX 5090, driver 590.48.01, nvcc 13.2.86, PyTorch 2.16, Nsight Compute 2026.4.1). `on_card.sh` runs all programs of the five cases and of the combined problem under one lock; `spans.py` reads the timeline of case 3; `atlas.sh` runs the commands that the atlas marks "run today".
- **Quoted numbers**: `lesson24/tables.py` holds every value taken from another lesson, with its lesson: the table of all kernels, the map, the tools, the training step, the open questions, the atlas. `check_numbers.py` looks them up in the built pages of those lessons. When a lesson's number changes, change it there and rebuild.
- **Build**: `bash build.sh`. `lesson24/fill.py` puts outputs, values and rows into the text, asserts what the text says about the five cases, and writes `parts/50_js_mp_data.js`; `51_js_mp_figs.js` draws with `../../src/world/world_draw.js`.
- **Listings**: `python3 lesson24/printed.py` cuts every program out of the built page, builds and runs it with the page's commands, and checks that each piece in the main line stands in one of them. `barrier.cu` is only run for its picture in nvidia-smi (case 5). `tiny.py` repeats lesson 14's comparison for tiny products (`run.sh tiny`).
- **Tabs**: Reading has four rows each of the map and of the table of kernels (`FEWMAP`, `FEWKER` in `tables.py`); the tab Look up has both complete, and the atlas of commands.
- **Checks**: `python3 lesson24/check_numbers.py`, `node lesson24/check_lesson.mjs [folder]`, and the repository's `term_order.py`, `checkpage.sh`, `ledger.py check`, `verify_layout.mjs`.
- **Sources**, read on 28 December 2026: CUTLASS on GitHub, AMD's HIP documentation, NVIDIA's Nsight Compute Profiling Guide.
