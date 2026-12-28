# Fusion: sources, scripts, outputs

- **Build**: `bash build.sh`. It assembles `parts/` in file-name order. `lesson13/fill.py` puts programs, outputs and numbers into the text and writes `parts/50_js_fu_data.js`; it stops if a run no longer supports a statement. `51_js_fu_figs.js` draws with `../../src/world/world_draw.js`.
- **Runs** (`lesson13/run.sh`, parts in its first lines; outputs in `lesson13/out/`): one RTX 5090, driver 590.48.01, nvcc 13.2.86, PyTorch 2.16.0, 2026-12-28. `fusion.cu`, `whole_sum.cu` (the page's programs), `bench.h` (events, stopwatch), `sizes.cu` (sections 4 and 5, counters), `warm.cu` (counters with the caches kept), `twice.cu`, `long_rows.cu`, `chain.cu` (section 7, live box), `last_digit.cu`, `check.cu` (sizes, factors, special rows, 64-bit reference), `torch_lines.py` with `joined_lib.cu` (section 8).
- **Kernel lab tab**: moved here from the root of the topic and reworded. Its data are the root's `src/lab/out/data.json`, read at build time: there is no copy here. The runs are from 2026-10-05 on an Apple M1 Pro.
- **Advanced A4**: the matmul with GELU of the old Writing kernels page (its section 5), same runs of 2026-10-05.
- **Long rows** (section 7, case 2): with 16,384 scores there are 8,192 rows, half a window, so every second row of the window is taken (`STEP` in `long_rows.cu`). Otherwise only a quarter of the scores would be visible. Counters: `out/long_counts.txt`.
- **torch_more.py**: the bytes of torch.compile's kernel, and what `F.scaled_dot_product_attention` launches.
- **Checks**: `python3 lesson13/check_numbers.py`, `lesson13/check_listings.py` (through `run.sh listings`: listings cut from the page, and the variants told in words), `node lesson13/check_lesson.mjs [folder]` (figures, animations, live box against `out/chain.txt`, lab data equal to the root's), `terms.json`, `ledger.json`.
- **Reading time** (230 words a minute): 33 min, plus 11 closed; Advanced 5; Kernel lab 15 (5 closed).
