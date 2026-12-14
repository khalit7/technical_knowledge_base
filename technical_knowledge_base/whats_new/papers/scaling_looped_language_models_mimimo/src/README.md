# Scaling Looped Language Models (MiMiMo): page source

`bash build.sh` writes `../index.html`. The paper is arXiv 2612.13385v1 (8 December 2026; Boyi Zeng and six others, Xiaomi LLM-Core with LUMIA Lab, Shanghai Jiao Tong University), the only version on 14 December 2026. arXiv renders it as HTML, so every `ax:` link and margin label goes to a real anchor of `https://arxiv.org/html/2612.13385v1` (`inputs/anchors.txt`, checked by `build.sh`; the paper's paragraph headings are `Px` anchors). No code or weights are released. Built from `.claude/skills/explainer-page/page-kinds/paper.md`, with the shared pieces copied from the MiniMax Sparse Attention 2 page (`build.sh`, `mk_paper.py` with a no-code branch, `01_css`, `02_split`, `05z_errbox`, `10_js_common`, `21_js_rd_common` (RD.anim), `99_js_tabs` with storage key `lp-tab`, `extract_paper.py` with `Px` anchors added, the shape of `check_page.mjs` and `label_ledger.py`).

## Tabs

| Tab | id | What it holds |
|---|---|---|
| The paper | `t-read` | Card (takeaway, three headline numbers, verdict); the idea in one sentence, You need and new terms beside Fig. 1 (the hero: five execution orders, static); the setup beside Fig. 2 (one looped layer in two passes, 4 steps), training details closed; what to repeat and share, with a predict-then-reveal, beside Fig. 3 (the five models at 67B or 87B, a widget); fits less, generalises more beside Fig. 4 (the crossover, 5 steps); heavier training beside Fig. 5 (three runs by three losses, a widget); fewer tokens, with a predict-then-reveal, beside Fig. 6 (tokens, requests and layer executions); How much of this to believe; What it takes (details closed); Since the paper (closed, checked 14 December 2026); Where it sits (beyond the paper) with the connections. |
| The paper's numbers, rebuilt | `t-tables` | Tables E.1 to E.3, one table per metric (14), with differences from the vanilla model, and all 92 recompute checks. |
| Further reading | `t-more` | Generated from `paper.json`. |

## Departures from paper.md, and why

- **No live ingredient that runs a model.** The paper is empirical (a training comparison at 700B and 24B); paper.md's empirical row asks for the figures rebuilt from the tables, and that is what the page does: Tables E.1 to E.3 hold every checkpoint of every run, so Figs. 3 to 5 redraw the paper's Figures 1b, 3, 5, 7 and 8 from printed numbers, and `recompute.py` recomputes every derived number. A toy looped MoE was rejected (`viz_ideas.md` .7): the result is about repeated real data at scale, and a toy would show what its data was built to show.
- **The derived corrections are the ingredient.** Three numbers the paper does not print change how it reads: layer executions per rollout (the shorter DeepSWE rollouts cost 1.00 times the vanilla model's layer work), binomial standard errors of the pass-rate gaps (the top three models are not separated), and the held-out losses of the untied models in the 12-layer runs (they still beat the vanilla model; "overfits" holds on the repeated sources only).
- **No Then and now** (the paper is six days old) and **no 3D** (`viz_ideas.md` .8). No embedded paper figures: the licence is the arXiv perpetual non-exclusive one, so Figure 2b is redrawn.
- **Topics** (`paper.json` chips): Test-time compute and reasoning, Mixture of experts, Topic: llm-architecture; Attention variants, Long context, Beyond attention and Post-training data are in `topics_extra`.

## Findings and corrections

- **Token efficiency is not a compute saving.** 83K/122K tokens × 69/47 layers = 1.00 on DeepSWE, 1.30 on AutomationBench, 0.93 internally (0.99, 1.25, 0.92 on tasks both models solve). The paper measures tokens only against the vanilla model, never against upcycling.
- **The top three are within noise.** Loop minus upcycling is −1.1, −0.5 and +2.5 points, under one binomial standard error each (3.8, 2.9, 2.9); loop minus model loop on DeepSWE is 1.8 standard errors. Loss gaps loop to upcycling are 0.002 (validation) and 0.003 (held-out), single runs.
- **"Lowest held-out loss of all models from 40B on" holds only before rounding**: at 40B the loop and upcycling both print 1.702.
- **Untied depth overfits the repeated sources only.** Upcycling's held-out loss after continued pretraining is 0.145 below the vanilla model's; the 18-layer model's from scratch is 0.022 below.
- **The abstract's 20.9 points reproduces from whole rollouts** (149 − 78 of 339), not from the printed 44.0 − 23.0 = 21.0; every printed pass rate is a whole number of rollouts (339, 600, 600).
- **Seven differences explained**: six in the last digit where the paper subtracts unrounded values (or rounds token counts), one the 40B tie above. 92 checks: 43 agree, 42 derived, 7 differ with a stated reason, 0 differ silently.
- **Derived, not in the paper**: about 10.8B active parameters added per token (1.45x), and the second pass's own full-length caches for global layers 11 and 23. Both labelled derived on the page.

## Files

- `extract_paper.py` (run once by hand on the saved arXiv HTML; writes `inputs/paper_v1.txt`, `inputs/anchors.txt`, `inputs/tables_html.json`).
- `mk_tables.py` (Tables E.1 to E.3 into 14 metric tables, `tables.json`), `recompute.py` (`inputs/recompute.json`; exits 1 on an unexplained disagreement), `mk_paper.py` (card, Further reading, `window.PAPER`); `build.sh` runs all three.
- `parts/30_js_figs.js` (Figs. 1 to 6), `parts/24_js_tables.js` (the tables tab).
- `check_page.mjs <shots dir>`: every control at 1400 light, 920 light, 390 dark and 1400 reduced motion; splits; text at least 11 px; overlaps and text outside its SVG; the two animations' autoplay, off-screen pause, stop on a reader control and step lists; every figure mode; the tables tab; prose numbers against `recompute.json`.
- `reading.json`: the header's minutes from `html_utils/audit_pages.mjs` and `audit_pages.py` (230 words a minute).
- `label_ledger.py`: labels `ledger.json` after `html_utils/ledger.py init`.

Built in a cloud sandbox without the `en_US.UTF-8` locale (a `setlocale` warning; the part lists are explicit, so nothing depends on it). Compare a rebuild on another machine with HEAD before committing.

## Teaching contract and length

Core sentence, hero (Fig. 1), You need and new terms at the top. Looped transformers in general are linked to Test-time compute and reasoning (section 9), MoE routing and shared experts to Mixture of experts, sliding-window and sparse layers to Attention variants, a looped block's cache to the Raschka article page: the page owns only the paper's method, numbers and evidence. Training details, the 12-layer setup, the adoption bullets and the volatile "Since the paper" are closed. Reading: 20 minutes, plus 4 in closed details (measured). The length is set by three separate claims (parameter efficiency, regularisation, token efficiency), each with its own controls, plus a trust section that has to recompute three things the paper leaves out; no section restates another. Ledger counts are in the report of the build that produced `ledger.json`.
