# Registers and thread block size: sources, scripts, outputs

Built on 28 December 2026 (lesson 9 of the CUDA course, new page).

- **Build**: `bash build.sh`. It assembles `parts/` in file-name order. `lesson9/fill.py` puts programs, outputs and numbers into the text and writes `parts/50_js_rb_data.js`; it stops if a run no longer has the expected form. `51_js_rb_figs.js` draws with `../../src/world/world_draw.js`; `52_js_calc.js` is the calculator.
- **Runs** (`lesson9/run.sh`, groups in its first lines; outputs in `lesson9/out/`): one RTX 5090, driver 590.48.01, nvcc 13.2.86. The page's programs: `launch_shapes.cu`, `wait.cu`, `matmul_patch.cu`, `ask.cu`. Others: `cases.cu` (curve, start, work, odd, rooms), `more.cu` (added after review 1: fair, load, jump, short, ends, and the reads of shared memory), `counts.cu` (for the profiler), `fits.cu` (the kernel counts thread blocks on its SM), `occ_check.cpp` (NVIDIA's header alone), `bounds.sh`.
- **Method**: median of 21 warm launches, the middle of three program starts; every answer checked. Counters: one launch each. Ticks = ns × 2.95 (the expert review measured 2.96 GHz); the profiler runs at about 2.55, so its waits are given in ns.
- **Not explained on purpose**: all of the last 10 % between 170 thread blocks of 1,024 and a million of 256 (time stamps, `out/ends.txt`, explain a large part); why 1,024 threads start more slowly; why the matmul is faster with 128 registers than with the compiler's own 96.
- **Rounds of other kernels** (section 4, "And for your kernel?"): `lesson9/round_check.cu`, output `lesson9/out/round_check.txt`, one start, median of 11 launches (from the expert review; not in `run.sh`).
- **Checks**: `lesson9/check_listings.py`, `lesson9/check_numbers.py`, `lesson9/check_calc.mjs` (calculator against the launches and NVIDIA's header), `lesson9/check_lesson.mjs [folder]`, `terms.json`, `ledger.json`.
- **The calculator replaces** the Launch planner of `programming_model` and, on the root page, the occupancy simulator (sim-s4) and the occupancy part of the compiler explorer (cmp-7occ), once this page is live.
