# MiniMax Sparse Attention 2: page source

`bash build.sh` writes `../index.html`. The paper is arXiv 2612.07395v1 (4 December 2026; Xunhao Lai and 22 others, MiniMax with Peking University, Zhejiang University, Tsinghua University and Hangzhou Dianzi University), the only version on 7 December 2026. arXiv renders it as HTML, so every `ax:` link and margin label goes to a real anchor of `https://arxiv.org/html/2612.07395v1` (`inputs/anchors.txt`, checked by `build.sh`). No code for MSA2 is released. Built from `.claude/skills/explainer-page/page-kinds/paper.md`, with shared pieces copied from the Budget Internalization page (`build.sh`, `mk_paper.py`) and the Mixture-of-Loops Transformer page (`01_css`, `02_split`, `05z_errbox`, `10_js_common`, `21_js_rd_common` (RD.anim), `99_js_tabs` with storage key `ms-tab`, `label_ledger.py`, the shape of `check_page.mjs`).

## Tabs

| Tab | id | What it holds |
|---|---|---|
| The paper | `t-read` | Card (takeaway, three headline numbers, verdict); Fig. 1 (one decoded token under MSA2 and under MSA, 5 steps each, two step lists) beside the core idea, You need, new terms and the problem; Fig. 2 (the two roofline ratios, a widget) beside the Main Branch; shared-KV quality and the rotary-free value full width, with Appendix B.1 and B.2 closed; Fig. 3 (block scoring, 4 steps) beside the Index Branch; Fig. 4 (Table 6) and Fig. 5 (window pooling, 4 steps) beside index-key compression, with Appendix F and G closed; Fig. 6 (the decode timeline, 4 steps each mode) beside lookahead; kernels and MagiSparse full width; Fig. 7 (Figure 13, and the same ratios per token) beside How much of this to believe; What it takes (details closed); Since the paper (closed, checked 7 December 2026); Where it sits (beyond the paper); Connections. |
| The paper's numbers, rebuilt | `t-tables` | Tables 1 to 13 and Figure 13's printed labels, with a difference view, and all 101 recompute checks. |
| Further reading | `t-more` | Generated from `paper.json`. |

## Departures from paper.md, and why

- **No live ingredient of the usual kind, and the "tables rebuilt" tab carries the run.** paper.md's systems row asks for a simulated before/after of the same workload from the paper's own cost model. MSA2's paper gives no GPU, no bandwidth, no sequence length and no decode timings, so every constant in such a simulation would be invented (`viz_ideas.md` .11). What can be computed exactly from the two configurations is the arithmetic the paper argues from: the cache per token, the two roofline ratios, the FLOPs per token, the atomic traffic, the block and page sizes. So the live ingredient is `recompute.py` plus Fig. 2, the widget that recomputes Eq. 21 and Eq. 22 live, and Fig. 7, which divides the published TFLOP/s ratios by the FLOPs ratio they are computed from. Nothing was trained: the mechanism is a kernel, not a model, and a toy model would teach nothing about it.
- **Two before/after animations instead of one** (Fig. 1 and Fig. 6): the paper changes both what a token caches and when a layer decides, and those are different stories on different axes.
- **No Then and now**: the paper is three days old.
- **No 3D** (`viz_ideas.md` .8) and no embedded paper figures: the licence is the arXiv perpetual non-exclusive one, which does not give redistribution rights for the figures, so Fig. 1 and Fig. 6 are redrawn and Figure 13 is rebuilt from its printed bar labels.
- **Topics** (`paper.json` chips): Attention variants and Long context; MiniMax, Writing kernels, GPU architecture, Batching, Memory technology, Quantization and Positional encodings are in `topics_extra`.

## Findings and corrections

- **The headline speed-up is utilisation, not time.** Figure 13's ratios are TFLOP/s with each method at its own model's head configuration. MSA2's main branch spends 3.5x MSA's forward FLOPs per token and layer (234.9M against 67.1M) and about 3.6x the backward FLOPs, so the implied time per token is 0.88x forward, 2.34x backward, 0.78x prefill and 0.44x decode. MiniMax's launch post restates the figure as "prefilling and decoding throughput increase by 4.48x and 8x". The page says this in the card's verdict, in Fig. 7 and in How much of this to believe.
- **The 4x is exact**: 1,152 cached numbers per token and layer against 288, main branch and index keys included. Across whole models it is 3.51x, because M4 has 68 layers to M3's 60.
- **The intensity gain is 14x, not 16x**, and the exponential ratio rises by 1.75, not 2: the rotary-free value is 192 dimensions, so the paper's "doubling the head dimension doubles F/N_exp" holds only when the value is as wide as the key.
- **Table 1's retrieval column contradicts the capacity story** at d_h = 128: sharing costs all four general benchmarks but gains 8.2 points on RULER-32K multi-key and 9.4 on QA1. The page shows this as a predict-then-reveal, with the noise evidence beside it (19.2 points between two variants called a match in Table 9).
- **Appendix G's "within 1.35 percentage points"** holds for every drop; the largest change is Softmax Pool gaining 1.40 points on QA1 (Table 13).
- **The paper and the M4 report disagree on the indexer's precision**: FP16 scores and FP16 Top-k in the paper, block-scaled FP4 with BF16 scoring in the report.
- **Appendix B.2's worked example reproduces only to the precision of its printed angle**: from the printed 2.524 radians the rotated coordinate is −894.092 and the BF16 round trip returns 3.17, against the printed −894.011 and 3.27. The conclusion (the round trip returns about 1,600 times the true value) is unaffected; `recompute.py` records both with the reason.
- Every other printed number recomputed: 101 checks, 48 agree with a printed value, 50 are derived here, 3 differ with a stated reason, 0 differ silently.

## Files

- `extract_paper.py` (run once by hand on the saved arXiv HTML; writes `inputs/paper_v1.txt`, `inputs/anchors.txt` and `inputs/tables_html.json`, replacing long dashes with `--` and dropping lines with email addresses).
- `inputs/fig13_labels.json` (Figure 13's printed bar labels, read from figure), `inputs/m4_report_extract.txt` (short extracts of the MiniMax-M4 technical report), `inputs/recompute.json`.
- `mk_tables.py` (the tables tab's data), `recompute.py` (exits 1 on any unexplained disagreement), `mk_paper.py` (card, Further reading, `window.PAPER`); `build.sh` runs all three.
- `parts/30_js_figs.js` (Figs. 1 to 7), `parts/24_js_tables.js` (the tables tab).
- `check_page.mjs <shots dir>`: every control at 1400 light, 920 light, 390 dark and 1400 reduced motion; splits; text at least 11 px; overlaps; each animation's autoplay, off-screen pause, stop on a reader control and step list; every figure mode; the widget's own controls against `recompute.json`; the tables tab; prose numbers against `recompute.json`.
- `reading.json`: the header's minutes, from `html_utils/audit_pages.mjs` and `audit_pages.py` (230 words a minute).
- `label_ledger.py`: labels `ledger.json` after `html_utils/ledger.py init`.

Note for a rebuild on another machine: this page was built in a cloud sandbox without the `en_US.UTF-8` locale, so `build.sh` printed a `setlocale` warning. Nothing in the build depends on it here (the part lists are explicit and every number is formatted by hand), but compare the rebuilt page with HEAD before committing.

## Teaching contract and length

Core sentence, hero (Fig. 1), You need and new terms at the top. Sparse attention in general is linked to Attention variants, KV-cache sizing to Long context, MSA itself to the MiniMax page, RoPE to Positional Encodings, roundoff to Quantization and Precision, kernels to Writing kernels: the page owns only what is new in MSA2. Appendix material (B.1, B.2, C, D, F, G), the adoption bullets and the volatile "Since the paper" are closed. Reading: 27 minutes, plus 7 in closed details (measured with `html_utils/audit_pages.mjs` and `audit_pages.py`). The length comes from four separate arguments the paper makes (the main branch's head configuration, the exp-free indexer, key compression, the lookahead schedule) plus a trust section that has to redo the throughput accounting; each carries numbers a reader needs to judge the claim. Ledger: 316 units (core 260, depth 47, owned 3, volatile 4, fat 2, the header line and the date line), `ledger.py check` problems 0.
