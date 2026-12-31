# Source of lesson 20, The GPU driver: one CUDA call down

`bash build.sh` writes `../index.html` from `parts/` (scheme in its head). `lesson20/fill.py` puts the recorded outputs into the text; `gen_data.py` writes `parts/22_js_rd_data.js` from `raw/`.

## Runs (`lesson20/run.sh`, 31 December 2026; no graphics card is touched)
- `versions.py`: files only (versions, device numbers by `stat`). `half.sh`: an ordinary container on the PC. `stuck.py`: a frozen file system in the course's virtual machine, three starts.
- Copied from other recorded runs, with source and date in the first line: `out/smi.txt`, `out/xid.txt`, `out/launch.txt`; `out/xid_counts.txt` counts the Xid lines of the PC's kernel log.
- `raw/cuda.txt`, `raw/cuda_dev.txt`, `exp/cuda/`, `image/Dockerfile`: October 2026, CUDA 13.4.2 for ARM in Docker on an Apple M1 laptop without an NVIDIA card (from the former page).

## Parts
Reading `20_read_a` to `_c`, figures `51_js_gd_figs.js`, checker `28_js_rd_vc.js`. Advanced `30_tab_adv_0`, `31_tab_adv_h` to `_k`: the GPU half of the former page "Virtualization and the GPU driver stack" (its sections 8 to 11, here A1 to A4, ids kept), corrected on 31 December 2026: doorbell of `libcuda` observed (arXiv 2604.26889), versions and packages of CUDA 13.5, list of MIG cards, just-in-time CDI. `inputs/sources.txt`: the source lines cited there.

## Checks
`python3 lesson20/check_numbers.py`; `node lesson20/check_lesson.mjs [shots]`; `node check_stages.mjs <shots>` and `node check_ui.mjs <shots>` (Advanced; the second from the repo root); `python3 html_utils/ledger.py check`, `term_order.py`.
