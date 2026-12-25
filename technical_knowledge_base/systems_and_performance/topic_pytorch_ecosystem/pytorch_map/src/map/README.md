# Ecosystem map tab (t-map): sources and how to rebuild

Data as of 2026-12-25: moved from the topic root (data of 2026-10-12) and brought up to date; every check ran again. Parts: `../parts/34_tab_map_a..d.html`, `../parts/34_js_map_0data.js` (generated), `34_js_map_1core.js` to `34_js_map_6choose.js`.

| File | What it is |
|---|---|
| `atlas_a.py`, `atlas_b.py` | The 42 curated atlas entries: one line, owner, licence, status with its primary source (read again 2026-12-25 where the project has a notice), what it calls in core, when to choose and avoid |
| `atlas_c.py` | PyTorch 2.0 to 2.16 highlights and deprecations (from the GitHub release notes), ecosystem events, the "what replaced what" table |
| `gen_data.py` | Merges the above with `inputs/` into `../parts/34_js_map_0data.js` (plain Python 3) |
| `validate.py` | After `build.sh`: the page embeds exactly the generated data; every count quoted in prose equals the recorded data; no private paths, em dashes or NaN |
| `scan_source.py`, `scan_deps.py` | Count files in each released package that use a core API, or import another library (tests, examples, benchmarks, docs folders skipped). Run on a folder of unpacked wheels: `python3 -I scan_source.py <dir>` |
| `scan_use.py` | The second scan (2026-12-25, after the review): parses every file and counts only those that use PyTorch's own function, not a comment, a docstring or a function of the library's own with the same name. The page shows both counts, for example 5/19 |
| `checks/` | The small real runs (CPU, x86-64 Linux, torch 2.16.0, no timing); outputs in `inputs/checks/` |
| `inputs/pypi.json` | PyPI metadata and release history per package (fetched 2026-12-25). `history` is shortened; `first_release` is the oldest file on PyPI. Two names had other owners before: `datasets` counts from 1.0.0 and `transformers` from 2.0.0, the first releases by Hugging Face under these names |
| `inputs/github_repos.json` | GitHub repository metadata (archived flag, licence id, last push) |
| `inputs/source_scan.json`, `inputs/source_use.json`, `inputs/source_deps.json` | The scan results: files that contain a name, files that use PyTorch's own, files that import another library; one example line each |
| `inputs/pytorch_release_notes_extract.json` | Highlights and Deprecations sections of the notes of 2.0 to 2.14; 2.15 and 2.16 were read on GitHub |

Rebuild: `python3 src/map/gen_data.py && bash src/build.sh && python3 src/map/validate.py`.

Checks were run with the shared venv's Python (torch 2.16.0, torchao 0.18.0, transformers 5.27.1, accelerate 1.16.0, peft 0.22.0, trl 1.20.0, lightning 2.6.6), from inside `checks/`, with `MAP_SCRATCH` pointing outside the repo for Trainer and Lightning output folders. Two-process checks: `torchrun --nproc_per_node 2 c_dist.py` and `torchrun --nproc_per_node 2 c_stacks.py ddp`.

The ExecuTorch check of October (1.5.1 beside torch 2.14.1) stayed on the root: 1.6.0 asks for torch 2.15.0.

Departure from the topic method: this is a data tab, so it follows Part A's "data tabs that compare everything", with a measured before/after animation (the same step through five entry points) because the page's spine is one training step.
