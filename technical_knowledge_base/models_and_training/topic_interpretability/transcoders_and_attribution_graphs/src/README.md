# Source of "Transcoders and attribution graphs: can we draw every step from a name to a country, and check the drawing?"

## Built as lesson 12 (2027-01-02)
New page, lesson 12 of the interpretability course (course_plan.md section 12). Prefix it12, tab key it12-tab.

- `build.sh` concatenates `parts/` into `../index.html`, substituting every `@@key@@` from `l12/out/prose.json` and setting the reading line. It runs `l12/make_l12_data.py` first, which reads only the JSON in `l12/out/` and writes `parts/22_js_it12_data.js` (the figures) and `l12/out/prose.json` (every number in the text; verdicts by `l12/verdict.py`, lesson 1's rule).
- Runs (all numbers come from these):
  - `l12/magpie_tc.py` (GPU, about 10 minutes a model): six per-layer TopK transcoders (6,144 latents, k = 32, AuxK; `l12/tc.py`) per magpie model, 60 million positions each; measures normalised MSE, dead latents, next-token agreement and CE with one or all MLPs replaced, and the fact answers. Seeds 0 to 2, ckpt_7539 and the untrained ckpt_0. Weights stay in the large-files folder (`~/kb_data/interp/l12/tc/`).
  - `l12/labels.py` (CPU): lesson 10's known-answer check (`l12/known_l10.py`, a copy) on every transcoder latent; its output (about 1 MB per model) stays in the large-files folder (`~/kb_data/interp/l12/out_raw/`), where `analyze.py` reads it.
  - `l12/analyze.py` (CPU): for 120 two-hop and 120 known-half country questions and 240 town prompts (people on rungs 300 and 1,000; 60 of each for untrained magpie), the local replacement model, the graph, pruning, scores, the labelled-latent check and the top-10 interventions.
  - `l12/main_graph.py` (CPU): the page's two worked graphs (the files here have their kept edges removed; the full files are in `~/kb_data/interp/l12/out_raw/`) (seed 0; Wade Vesrow, person 3, known half; Herbert Graane, person 5, two-hop half) and the worked edge.
  - `l12/swap.py` (CPU): the name supernode swap, 60 pairs with different countries and 60 with the same, per seed.
  - `l12/qwen_graph.py` (CPU): Qwen3-0.6B at revision c1899de289a04d12100db370d81485cdf75e47ca with the per-layer transcoders mwhanna/qwen3-0.6b-transcoders-lowl0 at revision f28e5268fa1f3f685e028a8ba64a553e862dc7c3, streamed one layer at a time with hf_hub_download (only the rows of latents active on the prompt kept, SHA-256 of each file recorded in `out/qwen_graph.json`); `check` removes the "France" latents and a matched control. circuit-tracer was not installed or run.
- The graph code is model-agnostic: `l12/graph.py` (`Replacement`, the local replacement model; `build_fast`, a hand-written batched backward pass through the frozen model that matches autograd to 6e-7; `influence`; `prune` with Ameisen et al.'s cut-offs 0.8 and 0.98 and the two scores). `l12/magpie_graph.py` records a magpie run; `l12/common.py` loads models and transcoders; `l12/magpie_data.py` and `l12/sae.py` are lesson 10's, copied.
- Checks recorded in the outputs: every local replacement reproduces the real run (max difference about 1e-5 on magpie, 9e-5 on Qwen3-0.6B in float32) and every node's incoming edges plus constants equal its value.
- `terms.json` for `html_utils/term_order.py`; `ledger.json`; `lesson_plan.md` the plan written before the HTML; `viz_ideas.md`.

## Review v1 fixes (2027-01-02)
Applied the 18-item fix list of the first review: verdict word "cannot tell" (lesson 1's); two-hop rate tested against chance (fixed form) and untrained magpie (paired, first 60 people): cannot tell both; completeness verdict added; Ameisen's numbers named as one example graph; Qwen group recounted from qwen_check.json (10 nodes, 6 at " the", 4 at " is", 6 distinct latents); licences; section 7 opens with how the graph predicts an intervention; section 6 influence and scores moved to an aside with formulas; swap: third-country share and per-pair median ratio. No new runs.

## Review v2 polish (2027-01-02)
- swap.py bug fixed: the swap hook edited only batch row 0, while whole_answer_scores batches the 8 countries, so v1's moved/kept shares were wrong (dLD unaffected). Rerun on CPU (old outputs in ~/kb_data/interp/l12/out_raw/swap_v1/): the answer moves to the donor's country in 58/73/77% of pairs and leaves the own country in 93/98/98% (same-country control 32/33/23%): counts. Outputs now also hold ld0, the logit gap before the swap.
- l12/worked_inf.py (CPU) -> out/worked_inf.json: the worked influence example on Wade's graph for section 6.
