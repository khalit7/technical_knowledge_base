# Shared memory: sources, scripts, outputs

- **Build**: `bash build.sh`. It assembles `parts/` in file-name order. `lesson8/fill.py` puts programs, outputs and numbers into the text and writes `parts/50_js_sm_data.js`; it stops if a run no longer supports a statement. `51_js_sm_figs.js` draws with `../../src/world/world_draw.js`.
- **Runs** (`lesson8/run.sh`, parts in its first lines; outputs in `lesson8/out/`): one RTX 5090, driver 590.48.01, nvcc 13.2.86, 2026-12-28. `matmul_plain.cu`, `matmul_tiled.cu`, `matmul_transposed.cu`, `dynamic.cu` (the page's programs), `kernels.h` (variants; "turned" there means transposed), `measure.cu` (times, and one launch each for the counters), `exact.cu` (right or wrong, missing barriers), `data.cu` (cuBLAS with two kinds of numbers), `async.cu`, `limits.cu`, `static_limit.cu`, `torch_matmul.py`.
- **Section 6** counts instructions from the machine code (`lesson8/per_step.py`, `out/per_step.txt`); `fill.py` checks them against the profiler. `l2_sizes.cu` counts what device memory sends for three sizes (A5). `reuse.cu` shows which matrix brings which bytes into an SM.
- **Method**: right or wrong with small whole numbers (exact), times with random numbers, because cuBLAS is about 14 % faster with the whole ones (cause not measured). Times: median of 21 launches, the middle of three starts.
- **Not explained on purpose**: why tiles of 32 are a little slower than tiles of 16.
- **Checks**: `lesson8/check_listings.py` (listings cut from the page, and the variants told in words), `python3 lesson8/check_numbers.py`, `node lesson8/check_lesson.mjs [folder]` (figures, animations, live box against `out/limits.txt`), `terms.json`, `ledger.json`.
- **Reading time** (230 words a minute): 33 min, plus 10 closed; Advanced and Further reading 9.
