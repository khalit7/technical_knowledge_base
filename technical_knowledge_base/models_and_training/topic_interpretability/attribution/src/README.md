# Source of "Attribution: can one backward pass estimate every patch, and where is it wrong?"

## Rebuilt as lesson 6 (2027-01-02)
New page, lesson 6 of the interpretability course (course_plan.md section 6). Prefix it6, tab key it6-tab.

- `build.sh` concatenates `parts/` into `../index.html`, substituting every `@@key@@` from `l6/out/prose.json` and setting the reading line.
- `l6/make_l6_data.py` writes `parts/22_js_it6_data.js` (the figures' data) and `l6/out/prose.json` (every number in the text) from `l6/out/*.json`.
- Runs (all numbers come from these): `l6/l6_atp.py` (per seed, every lesson-5 pair, both directions: exact patches and attribution-patching estimates for every head output, query, key, value, feed-forward output and stream vector at every position; variants with attention patterns and/or LayerNorm divisors held; QK fix; GradDrop; driven by `run_gpu.sh`, which also runs the untrained control, ckpt_0, on the first 30 pairs), `l6/ig_embed.py` (integrated gradients on the token embeddings, three baselines, S = 1, 5, 20, 50, 300; `run_gpu_ig.sh`), `l6/wired_atp.py` (the wired model: exact, AtP, QK fix, IG and the path, CPU), `l6/curves.py` (the paths of sections 1 and 3, CPU), `l6/pieces.py` (single-piece patches and the page prompt's tokens), `l6/cost.py` (timing, CPU), `l6/atp_one.py` (the code printed on the page), `l6/condense.py` (raw files to `out/l6_summary.json`). Shared helpers: `l6/common.py`. The raw per-pair files stay in the large-files folder (`~/kb_data/interp/l6/`).
- magpie seeds 0 to 2, final checkpoint ckpt_7539.pt; untrained ckpt_0.pt. Pairs read from lesson 5's raw output; the exact feed-forward and stream patches reproduce lesson 5's to within 0.0001 nats.
- `terms.json` for `html_utils/term_order.py`; `ledger.json`; `lesson_plan.md` the plan written before the HTML.
