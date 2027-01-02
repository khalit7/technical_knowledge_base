# Source of "Activation patching and causal tracing: which vectors are enough for the answer, and which are needed?"

## Rebuilt as lesson 5 (2027-01-02)
New page, lesson 5 of the interpretability course (course_plan.md section 5). Prefix it5, tab key it5-tab.

- `build.sh` concatenates `parts/` into `../index.html`, substituting every `@@key@@` from `l5/out/prose.json` and setting the reading line.
- `l5/make_l5_data.py` writes `parts/22_js_it5_data.js` (the figures' data) and `l5/out/prose.json` (every number in the text) from `l5/out/*.json`.
- Runs (all numbers come from these): `l5/l5_patch.py` (patching maps, both directions, attention and feed-forward outputs, windows 1 and 3, Gaussian noise, path patches; driven by `run_gpu.sh`, untrained control by `run_untrained.sh`), `l5/l5_condense.py` (raw log-probabilities to shares and the 9-column grid; the raw files stay in `~/kb_data/interp/l5/`), `l5/wired_patch.py` (the wired model), `l5/and_or.py` (the three-unit gates), `l5/town_probe.py` (town and country probes at the name).
- magpie seeds 0 to 2, final checkpoint ckpt_7539.pt; untrained ckpt_0.pt.
- `terms.json` for `html_utils/term_order.py`; `ledger.json` (378 units); `lesson_plan.md` the plan written before the HTML.
