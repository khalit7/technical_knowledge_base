# Mixture-of-Loops Transformer: page source

`bash build.sh` writes `../index.html`. The paper is arXiv 2611.34923v1 (25 November 2026; Lianghui Zhu, Shijie Wang, Xinggang Wang, Jinze Bai, Bo Wang, Xiang Bai; HUST, ByteDance Seed, University of Toronto), the only version on 30 November 2026. arXiv has no HTML rendering of it, so the page links into the PDF by page (`inputs/anchors.json`) and the tables are transcribed from the e-print LaTeX (`inputs/tables_tex.txt`, the table blocks of `main.tex`). Code: github.com/hustvl/MoLT, read at commit 1313b83 (26 November 2026), partial and without a licence file. Built from `.claude/skills/explainer-page/page-kinds/paper.md`, with shared pieces copied from the Budget Internalization page (`01_css`, `02_split`, `05z_errbox`, `10_js_common`, `21_js_rd_common` (RD.anim), `99_js_tabs` (storage key `ml-tab`), `mk_paper.py` and `build.sh` (both changed to link PDF pages), `label_ledger.py`, the structure of `check_page.mjs`).

## Tabs

| Tab | id | What it holds |
|---|---|---|
| The paper | `t-read` | Card (takeaway, three headline numbers, verdict); one split with Fig. 1 (what one query reads, 4 steps, RD.anim) beside the idea in one sentence, You need, new terms, the problem and MoLA; Fig. 2 (the toy recurrence, a widget) beside "Why one pass per token is enough" and loop forcing (toy details closed); Fig. 3 (latency, Table 7) beside U-MoLT and decoding costs (path depth closed); Fig. 4 (32 ablations) beside the ablations; Fig. 5 (tokens to match against compute, accuracy by task) beside the scaling results; Qwen continued pretraining; How much to believe; What it takes (details closed); Since the paper (closed, checked 30 November 2026); Where it sits (beyond the paper); Connections. |
| The paper's numbers, rebuilt | `t-tables` | Tables 2, 3, 4, 5, 6, 7, 8, 10 and 11 with a difference-from-baseline view, and all 114 recompute checks. |
| Further reading | `t-more` | Generated from `paper.json`. |

## Departures from paper.md, and why

- **No arXiv HTML anchors.** None exist; `ax:` and margin labels go to PDF pages (`#page=N`), mapped by hand-checked `pdftotext` page searches.
- **The live ingredient is the paper's exact claim, not its quality claim.** paper.md suggests a trained toy for an architecture paper. MoLT's quality results are about 400B-token pretraining at 113M to 3B; a toy could only show that a looped model with more compute wins on a task built for it (viz_ideas .8). What a toy can test exactly is Proposition 1 and Corollary 1 (single-pass decoding equals a deep unroll), and that is what makes the architecture deployable. So Fig. 2 runs a tiny U-MoLT with random weights (the result is weight-independent) live in the page, beside a loop-residual twin. We did not execute the released code (not run here: it is untrusted downloaded code; we read it); instead `molt_toy.py` (numpy) and `parts/22_js_toy_model.js` are two independent implementations following the paper's equations and the released code's structure, and `check_forward.mjs` compares every logit (max difference 5.5 × 10⁻¹³). Finding: with the real first loop, position t is final from loop t + 1, one earlier than the paper's bound t + 2 (which allows any first-loop state).
- **One predict prompt, no predict widget.** The toy's mode switch carries the only prediction ("will the residual twin's cells ever read same?").
- **No Then and now**: five days old. No 3D (viz_ideas .6), no embedded paper figures (licence not stated on arXiv; the visibility figure is redrawn).
- **Topics** (`paper.json` chips): Topic: llm-architecture and Test-time compute and reasoning (owner of recurrent depth); Long context, Attention variants, Normalisation, Beyond attention and Batching are in `topics_extra`.

## Corrections and findings

- **Compute, not tokens.** The 1.7× token efficiency (Table 10) costs 2.01× training FLOPs per token (Table 11): about 1.17× the baseline's compute to reach its loss (derived). Only 1 of 11 domains (ICE) matches before U-MoLT has spent the baseline's whole FLOP budget (198.9B tokens, the paper's own number). The takeaway says "at about twice their training FLOPs" and `takeaway_note` gives the derivation.
- **COPA**: 12.0 of the 25.4 summed points (47%) of 700M U-MoLT's accuracy gain; without COPA the 700M mean gain is 1.49 points. At 3B MoE the gain without COPA is 2.00, so the claim survives there.
- **Best ablation is not decodable**: method (29), 3.273, reads previous-loop KV at the same token; the decodable best is 3.279 ((23), (26)), 0.020 below the plain 2-loop baseline, about the size of looping's own gain (0.019).
- **Stabilisation bound**: t + 1 in the actual model (see above), within the paper's t + 2.
- **Code vs paper**: code defaults (detached feedback gradients, loop weights 1:2) differ from the Table 2 configuration (open gradients, 1:1), which `configs/umolt_s.json` sets explicitly; consistent with the paper. 5,722 updates × 512 × 1,024 tokens = 3.0B tokens, as stated.
- **Unconfirmed**: the lead's note that Thinking Machines' Inkling 2 Mini (20 November) loops middle layers three times; no primary source found on 30 November 2026, stated as unconfirmed on the page. GLM-5.4's loop design is sourced to Z.ai's documentation (maker).
- Every printed number recomputed (104 of 104 agree, 10 derived): `recompute.py`.

## Files

- `inputs/paper_v1.txt` (pdftotext of the v1 PDF, long dashes replaced, lines with email addresses dropped), `inputs/tables_tex.txt`, `inputs/anchors.json`, `inputs/toy_ref.json` (molt_toy.py output), `inputs/recompute.json`.
- `molt_toy.py` (numpy toy and its Proposition 1 asserts), `mk_tables.py`, `recompute.py` (exits 1 on any disagreement), `mk_paper.py`; `build.sh` runs them all.
- `parts/22_js_toy_model.js` (the toy), `parts/31_js_toy_ui.js` (Fig. 2), `parts/30_js_figs.js` (Figs. 1, 3, 4, 5), `parts/24_js_tables.js` (tables tab).
- `check_forward.mjs` (JS toy against numpy), `check_page.mjs <shots dir>` (every control at 1400 light, 920 light, 390 dark and 1400 reduced motion; splits; text at least 11 px; overlaps; Fig. 1 autoplay, off-screen pause, stop on a reader control, none under reduced motion; the toy's staircase at every setting; prose numbers against recompute.json; kb_index.json CORS lines under file:// are counted and ignored).
- `reading.json`: the header's minutes, from `html_utils/audit_pages.mjs` and `audit_pages.py` (230 words a minute).
- `label_ledger.py`: labels `ledger.json` after `html_utils/ledger.py init`.

## Teaching contract and length

Core sentence, hero (Fig. 1), You need and new terms at the top. Recurrent depth in general is linked to Test-time compute (section 9), KV sizing to Long context, "whose keys each pass reads" to the Raschka article (section 8). Toy build details, path depth, the adoption bullets and the volatile "Since the paper" are closed. Reading: 21 minutes plus 3 in closed details (measured). The length comes from four distinct things the paper argues (the KV interface, exact single-pass decoding, the decoder split with its costs, the scaling results) and a trust section that has to redo the compute accounting; each paragraph carries numbers the reader needs. Ledger: 217 units (core 191, depth 20, owned 3, volatile 3, fat 0), `ledger.py check` problems 0.
