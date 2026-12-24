# The dispatcher: how this page is built

`bash build.sh` writes `../index.html` from `parts/`. Lesson 9 of the PyTorch course; plan in `lesson_plan.md`, terms in `terms.json`, knowledge units in `ledger.json`.

| Path | What |
|---|---|
| `parts/20_read_a.html`, `_b`, `_c` | the lesson; `@@CODE f@@` and `@@OUT f@@` are filled from `lesson9/` |
| `parts/51_js_dp_figs.js` | the lesson's figures |
| `parts/30_tab_adv_*.html`, `22` to `43` `*.js` | the Advanced tab, taken over from the first version of the tensors page (lesson 8), with 2.16.0 data |
| `lesson9/code/` | the programs printed on the page; `watch.py` and `stops.py` are helpers that others import; `gpt.py` needs `../../src/model` on `PYTHONPATH` |
| `lesson9/measure.py` | runs them and counts everything else: `l9.json` |
| `lesson9/gpu_add.py`, `.txt` | the one run on a graphics card (keys, stops, the mixed-device message) |
| `lesson9/gpu_mix.py`, `.txt` | the second one: a CPU tensor without dimensions is accepted, one with a dimension is not |
| `lesson9/check_numbers.py`, `check_lesson.mjs` | numbers of text and figures; figures in a browser |
| `adv/` | `dispatch.py <source folder>`, `quotes.py`, `howto.py` write `inputs/`; `build_adv.py` writes `parts/22_disp_data.js`. `inputs/first_version.json` holds the older times and the MPS autocast run (torch 2.14.1, Apple M1 Pro) |

Counts belong to PyTorch 2.16.0, the Linux wheel for CUDA 13.2; another build has other numbers of kernels. The functions `torch._C._dispatch_*` are private and may change.
