Source of lesson 9 of the LLM training course, "Fine-tuning cheaply: LoRA, QLoRA and model merging" (the Notion page is still titled "Parameter-Efficient Fine-Tuning (PEFT)"; it is a child of Topic: llm-training-and-post-training).

Build (2026-12-16): `bash build.sh` runs `make_data.py` (reads `out/`, lesson 8's `out/` and the world's `runs/`; writes `parts/22_js_lo_0data.js` and `out/page_numbers.json`, whose values fill every `[[key]]` in the parts) and writes `../index.html`; the header's reading time comes from `reading_time.txt` (from `node html_utils/audit_pages.mjs`). `python3 recompute.py` (writes `parts/20_js_data.js`, the Advanced heatmap and the Trainable parameters tab) is needed only when `inputs/` change. Checks: `sh html_utils/checkpage.sh <page>`, `python3 html_utils/ledger.py check <page>`, `python3 html_utils/term_order.py <page>` (terms in `terms.json`), `node html_utils/verify_layout.mjs <page> <shots dir>`, and from the repo root `node <page>/src/check_lesson.mjs` (every tab in light 1400 and dark 390, every figure drawn, no NaN or unfilled key, a few numbers recomputed). The sections below dated before 2026-12-16 describe the earlier page.

Runs (GPU, under the shared bench lock): `sh run.sh queues/<file>.txt` runs `lora_runs.py queue <file>` (train, eval, spectra, merges, mergecheck; logs and evaluations in `out/`, adapters and merged checkpoints outside the repo, see its docstring); `sh run.sh guest_mem.py <python with transformers, peft, bitsandbytes>` writes `out/guest_mem.json`. Queues used: `q1` (first runs, superseded), `q2` (full reproduction, the learning-rate sweep at ranks 1, 16, 64, spectra, merges, the merge check), `q3` (ranks 2 to 32, seeds, targets, 3e-2). About 20 GPU-minutes in all.

Data scripts (outputs committed in `inputs/`, big inputs never):
- `delta_probe.py`: needs the two SmolLM2-135M `model.safetensors` files (base and Instruct, 269 MB each) downloaded to a scratch folder; `uv run --no-project --with numpy python delta_probe.py <base> <instruct>` writes `inputs/delta_probe.json`.
- `peft_counts.py`: `uv run --no-project --with torch --with transformers --with peft --with accelerate python peft_counts.py` writes `inputs/peft_counts.json` (the PEFT library's own trainable counts, empty models from `inputs/configs.json`).
- `inputs/biderman2024_tables.txt`, `inputs/slora_tables.txt`: tables cut from the arXiv HTML pages; `inputs/abstracts.txt`: arXiv abstracts of the method papers; `inputs/research_notes.md`: the other verified quotes with URLs.

Parts (2026-11-10): `01_head.html`, `02_css.html`, `02_split.html` (template), `10_header.html`, `20_read_a/b/c.html` (Reading), `30_tab_count.html` + `30_js_count.js`, `39_tab_more.html`; JS `20_js_data.js` (generated), `21_js_rd_common.js` (template: plays once in view), `22_js_pf.js` (the PF helpers), `23_js_hm.js` (heatmap), `24_js_bd.js` (Biderman chart, static), `25_js_s3.js` (renderer v2, template), `26_js_dr.js` (DoRA, RD.anim with a step list), `26_js_sl.js` (S-LoRA bars), `27_js_hero.js` (hero), scenes `28_js_sc_lora.js`, `28_js_sc_sv.js`, `28_js_sc_where.js`, `28_js_sc_mem.js`, `28_js_sc_serve.js`, `99_js_tabs.js` (template, storage key `peft-tab`). Checks also: `node <page folder>/src/check_stages.mjs [shots dir]` (the stages and the DoRA figure: autoplay, step lists, last steps, off-screen and reduced-motion stillness, splits, the step lists' static numbers against the data, independent recomputes).

## The 2026-10-23 rebuild to the teaching contract
- **Top**: the core idea in one sentence; a hero figure (one Llama 3 8B query matrix to scale, full fine-tuning against LoRA, with a rank control and counters); the three gains with their numbers (the old "Why PEFT" section, condensed); "You need"; new terms.
- **New visuals inline**: where each method attaches to a decoder block (static annotated HTML diagram, in "The methods"); the per-matrix share of an all-linear adapter on Llama 3 8B (static, to scale, in "Which matrices"); a **memory calculator** for full fine-tuning, LoRA and QLoRA from real configs (7 models including LLaMA 65B, rank as the variable, 24/48/80 GB lines) in a new "Memory and QLoRA" section that absorbs the QLoRA section. OWNERS.md gives this page the memory arithmetic, so the calculator now lives here; its formulas are in `recompute.py` `mem()`, with checks against Biderman Table S14, QLoRA's "more than 780 GB" (reproduces at 12 bytes per parameter) and QLoRA Figure 6's 37,074 MB model (does not reproduce: 34.46 GB from 4.127-bit arithmetic, shown on the page).
- **No autoplay** (superseded 2026-11-10: animations now play once in view): the template controller; the mode toggles of the matrix, Biderman and DoRA animations no longer start playback. `check_page.mjs` asserts every animation is still on step 1 after scrolling past it.
- **Predict prompts** before the matrix animation, the Biderman chart and the memory calculator.
- **Moved to closed blocks**: the families one by one with their papers; loralib's initialisation and LoRA+; the Postgres worked instance and its correction; LoRA in products (Apple, Tinker).
- **Deleted as fat**: wind-ups, the pointer to the parent's calculator, and the Common mistakes list (each mistake restated its section; the two lines that added something, "a LoRA that doesn't learn is often under-stepped" and "evaluate the merged model", moved into their sections).
- **Linked instead of taught**: Punica's 12 times and 2 ms (owned by LLM serving in production, which carries them); NF4's construction (QLoRA paper page, Quantization and Precision).
- The Trainable parameters tab stays a tab: it is a tool used from five sections (methods, matrices, RL capacity, DoRA, Which matrices).

## Length judgement
| | Before | After |
|---|---|---|
| Reading core (audit_pages.mjs, 230 wpm) | 4,919 words, 21.4 min | 5,070 words, 22.0 min |
| Reading in closed details | 201 words, 0.9 min | 519 words, 2.3 min |
| Trainable parameters tab | 713 words, 3.1 min | 715 words, 3.1 min |
| Further reading | 528 words | 528 words |
| Visuals inline in Reading (audit count) | 9 | 10 (plus two static HTML diagrams) |

Why about 22 minutes is right: this is the owner of a central subject (LoRA's mechanism, rank and alpha, which matrices, memory, QLoRA, the evidence against full fine-tuning, DoRA, merging and multi-LoRA), and the ledger is almost all core (167 core against 23 depth). The core grew by half a minute although the hero, three new visuals and the memory section were added, because the "Why PEFT" prose, the mistakes list and the family chronicle were condensed or closed. Nothing important was cut: `ledger.py check` finds every non-fat unit.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
218 units: core 167, depth 23, fat 27, owned 1 (Punica, owned by `systems_and_performance/topic_inference_and_serving/llm_serving_in_production`). 213 drafted by `ledger.py init`, 5 added by hand for script-drawn visuals (hero, memory calculator) and their checks. Fat units carry a `note`.

Shape: built from the brief (no method file for deep-dive child pages), like the Alignment sibling. (Before 2026-10-23) Reading tab by question (why, the methods, LoRA on a real matrix, how low a real update is, which matrices, against full fine-tuning, QLoRA, DoRA, serving, choosing, mistakes), one tab (Trainable parameters), Further reading. Departures from the caller's candidate list: no DoRA magnitude/direction scatter on real data (the paper's measure needs training checkpoints; see `viz_ideas.md`); the DoRA animation is a labelled 2-D illustration.


## 2026-11-10: the split layout and five 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (in `build.sh` after `02_css.html`), `25_js_s3.js`, `21_js_rd_common.js` (it already carries the page's old extras: `onResize`, `svg`, `t`, `seg`, the nav highlight), `99_js_tabs.js` (key `peft-tab`). `build.sh` now writes the em-dash test as `ED=$(printf ...)` and expands `{{text|#s-...}}` as in-page links (before, `#s-mem` and the like opened as external links).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | hero, 2D drawn to scale with a rank control (Fig. 1) | no |
| Reading | The methods | split, then the table full width | where each method attaches, static HTML diagram | no |
| Reading | LoRA on one real matrix | split | **3D** `stg-lora` (Fig. 2), rank chips | yes, 5 |
| Reading | How low is a real update | split | **3D** `stg-sv` (Fig. 3) | yes, 5 |
| Reading | (all 210 matrices) | split | heatmap and table, 2D | no |
| Reading | Which matrices | split | **3D** `stg-where` (Fig. 4) | yes, 5 |
| Reading | Memory | split | **3D** `stg-mem` (Fig. 5), model and rank selects | yes, 5 |
| Reading | QLoRA's pieces, merging | full width | none | no |
| Reading | Against full fine-tuning (Biderman) | split | learn-forget paths, 2D static with a toggle (Fig. 6) | no |
| Reading | LoRA without regret | full width | none | no |
| Reading | DoRA | split | 2D `RD.anim` (Fig. 7), both paths on one plot | yes, 4 |
| Reading | Serving many adapters | split | **3D** `stg-serve` (Fig. 8) | yes, 5 |
| Reading | (S-LoRA numbers) | split | S-LoRA Table 3 bars, 2D | no |
| Reading | Choosing | full width | table | no |
| Trainable parameters | all | full width | reader-driven calculator | no |

**Stages and their data.** `stg-lora`: `PF_DATA.show` from `delta_probe.py` (the top-left 16 x 16 of W0, of the real update and of its best rank-1/4/16/64 approximations, as signed bars on glass plates; A and B to scale; x streaming through both paths, gradients streaming back into A and B only; the real update behind the rank-r copy; the merge). `stg-sv`: the 576 singular values of that update (`show.sv`), heights sigma squared, lit to rank 1, 16, 64 and the 90% rank (198). `stg-where`: Llama 3 8B's seven matrices to scale from its config, the adapter column r(d_in + d_out) in front of each, lit per target set (q and v 16%, attention 32.5%, all 41.9M with the MLP 67.5%, attention at 2.08 times the rank matching MLP-only). `stg-mem`: the formulas of the old calculator (`recompute.py` `mem()`) as stacked slabs (Adam at the bottom, trained weights and gradients, then the frozen base, so a top face shows the base), 24/48/80 GB cards as planes; step 4 stretches the heights (said on the card) so the adapter is visible; the selects keep all seven models and five ranks. `stg-serve`: five illustrative requests and adapters, five merged copies against one shared base plus a small product each, the adapter pool and KV pages; throughputs from S-LoRA Table 3 (`PF_DATA.slora`). The scenes write their numbers into the step lists from the data; the static HTML carries the defaults (rank 16, Llama 3 8B) and `check_stages.mjs` fails if the two differ.

**Removed**: `22_js_mx.js` (the 2D heatmap animation with its LoRA / full toggle and six counters: the stage's step 4 is the before/after, and its counters became one sentence and the step text; the PF helpers moved to `22_js_pf.js`), `28_js_mem.js` (2D bars, now the stage), the share-per-matrix strip `#wm` (now the stage, its caption kept), the S-LoRA 2D diagram (now the stage), the Biderman stepper (now a static chart: the whole path of each run is the point, and eight checkpoints per mode would have needed four step lists), the DoRA LoRA / DoRA toggle (both paths on one plot, four steps).

**Kept 2D**: the hero (a drawn-to-scale comparison with a rank control; to scale, A and B are under 1% of the square, which a perspective view would lose), the methods diagram (structure, flat), the heatmap and table (a heatmap), the Biderman paths (a scatter), DoRA (an angle and a length in one plane), the S-LoRA bars and the tables.

**Length**: Reading core 5,110 words (22.2 min) before, 5,992 (26.1 min) after; closed 519 (2.3 min) unchanged; Trainable parameters 715 (3.1 min) and Further reading 569 unchanged. The growth is the step lists (about 900 words): the old animations wrote their step captions by script, invisible to the audit; they are now static text on the left, and no per-step caption repeats them. Two paragraphs that the steps now carry were cut (the serving intro and the memory intro shortened, the rank-16 counters sentence reduced). Why about 26 minutes is right: as before, the ledger is almost all core (171 core against 23 depth), the page owns LoRA's mechanism, rank, which matrices, the memory arithmetic, QLoRA, the evidence against full fine-tuning, DoRA and multi-LoRA, and each now has its picture with its steps spelled out.

**Ledger**: 223 units, core 171, depth 23, fat 27, owned 2, problems 0 (5 units added by hand for the stages' step lists; keys 44, 48 and 51 re-keyed for the new captions; no key contained a reading time).

## Rebuilt as lesson 9 (2026-12-16 course)

What changed. The page is now lesson 9 of the from-zero course (`../../src/course.md`), taught on the course's world: robin's Words job learned again with LoRA, beside lesson 8's full fine-tuning runs (same data, loop and evaluation, reused as they are). Reading tab: opening (lesson 8's result, what full fine-tuning costs, the question, 8 core ideas, prerequisites), then 1 PEFT (robin's memory, full against frozen base), 2 LoRA (W + (α/r)BA, B = 0, the code, robin's count), 3 the low-rank hypothesis (SVD of robin-sft − robin-base against LoRA at ranks 1 to 64; LoRA's change compared with full's in an aside), 4 the recipe (learning-rate sweep at ranks 1, 16, 64 against lesson 8's; rank; targets at matched counts; the chat-token rows, found when the first run's stories never stopped), 5 learns less, forgets less (the learn–forget plane; on robin LoRA sits on the same curve as a gentler full fine-tune; replay did better), 6 QLoRA (the guest model, full / LoRA / QLoRA memory and time), 7 merging and serving adapters (the merge checked exactly in fp32 and as run in bf16: 257 of 800 stories identical, the same scores; S-LoRA), 8 model merging (task-vector path λ = 0 to 1.5, the average of three seeds, TIES), Summary for later. Every section opens with its named definition, closes with a "So far ... Next" recap and an AT SCALE box, and keeps proofs and checks in closed asides. New runs: `lora_runs.py`, `guest_mem.py`; the full fine-tuning reproduction through the same script matches the world's robin-sft bit for bit (sha256).

Reading time: before 26 min core (plus 2 in closed details), Trainable parameters 3, Further reading 2.5; after 37 min core (plus 2), Advanced 25 (new tab), Trainable parameters 3, Further reading 3. Longer because the lesson now teaches from zero (definitions in a clause for lesson 3 and 8 foundations), measures every claim on robin, and adds model merging, which the old page did not cover; the old page's depth (about 5,800 words) moved to the Advanced tab rather than being cut.

Moved to Advanced: A1 the PEFT family and methods table (adapters, prefix and prompt tuning, (IA)³, VeRA, LoRA-FA), A2 LoRA's details (initialisation, α conventions including PEFT 0.22.0's default α = 8 at r = 8, rsLoRA, LoRA+, GPT-3's 35 MB, the hero card), A3 the real SmolLM2-135M update (heatmap), A4 which matrices on Llama 3 8B, A5 memory at scale (the 16-byte accounting, Llama 3 8B, LLaMA 65B, published checks, QLoRA's three pieces, Raschka's run, merging onto a quantised base), A6 LoRA against full at scale (Biderman et al. chart, LoRA Without Regret, the Postgres case with the corrected 394-trajectory breakdown), A7 DoRA, A8 serving engines, A9 choosing a method, A10 the runs (table written by `make_data.py`). The five 3D stages were retired (their knowledge is in figures 2, 3, 7 and A3 to A8); the old `check_page.mjs` and `check_stages.mjs` went with them, replaced by `check_lesson.mjs`.

Corrections from the inventory: Raschka's QLoRA time cost is 51% by his own figures (2.79 h against 1.85 h), not the 39% his text says (both given); the Postgres case used 394 trajectories (440 generated, 40 validation, 6 dropped), not 400; PEFT's α = 8, r = 8 default is dated to version 0.22.0; stale reading times in Further reading updated.

Ledger: 224 units; core 170, depth 24, fat 28 (navigation, figure chrome and the old "Common mistakes" list, every item of which is now taught in a section or in Advanced), owned 2 (Punica's history, vLLM's max_cpu_loras); `ledger.py check`: 0 problems.

## Review round 1 (2026-12-17)

Cold read: every section at 4 except section 3 at 3; checker: nothing added; expert: 5 errors. All fixed and checked against the runs or sources:
- Section 3: the hypothesis restated as "much of the needed change fits in a few directions", stated plainly to hold only in part on robin (rank 1: 45% of full fine-tuning's score, rank 64: 75%). The "drift" claim was tested, not asserted: new `lora_runs.py truncate` keeps full fine-tuning's change only in its top 16 or 64 directions (all three 0.110 and 0.206, below LoRA at those ranks; no block-matrix change: 0.040), so the job is not in the top of full fine-tuning's change. 8.4% (block matrices) reconciled with lesson 8's 8.6% (every weight).
- The 1,536 chat-token numbers introduced in the opening and section 2; every count states whether it includes them.
- One statement of seed noise (opening: about 0.05 between full runs, 0.02 between LoRA runs), used in every caption. Claims inside the noise reworded: λ = 1.25 "matched" robin-sft; all six matrices at rank 8 is "no clear winner"; the merged/unmerged scores agree within noise.
- Section 4: why α/r keeps the learning rate (with the LoRA paper's quote); both ratios for "ten times" (forgetting-aware and job-score); why adapters cannot reach the untrained end row; why the no-rows run scored higher; "Hugging Face's PEFT library".
- Section 1: the third-of-the-arithmetic mechanism; why robin saw no speed-up (labelled, not profiled); why model states outgrow activations.
- Section 2: the scale at each rank; the code block now runs as printed (bf16 autocast; tested).
- Sections 5 to 8: Thinking Machines' conditions; "every run that learned"; which axis replay beats on; gate, grouped-query k and v, why the token table stays bf16, 0.53 computed against 0.54 measured, the untraced 0.35 GB; what each merge-check model uses; why merged copies are slow; same-basin source (Neyshabur et al. 2020); TIES disjoint mean (verified in the paper) and per-matrix trimming; WSM defined; lesson 7's soup.
- A5: QLoRA's 45.0 GB marked as partly estimated. Biderman's MLP-higher-than-attention claim verified in the paper (section 4.6).
Reading time: 41 min (was 37).

## Review round 2 (2026-12-17)

Cold read: sections 3, 4 and 6 at 3 (round 1 had added mechanics to the main line), the rest 4 or 5; checker: one contradiction; expert: 2 errors. Fixed and checked:
- Noise: one figure for every run, about ±0.04 in all three, from lesson 13's re-sampling of robin-sft's own weights (0.361, 0.324, 0.318, 0.346, read from its `src/out/noise.json` by `make_data.py`); the "0.02 for LoRA" claim dropped (three seeds are a small sample). robin-sft's 0.361 is named a high draw (re-sampled mean 0.337), and every "% of full fine-tuning" is against it.
- Section 3: the truncation result restated from measurement: the score recovered tracks the share of the change kept (top 16: 19% of the squared change, 22% of the score gained; top 64: 47% and 52%; computed in `make_data.py` from all 512 singular values per matrix in `out/spectra.json`); not retrained; the no-change model ends 0.5% of stories. Rank-1 piece and matrix size defined; 8.4% (block matrices) against about 8.6 to 8.7% (every weight).
- Section 4: the main line keeps the measured ratio (by job score: full peaks at 1e-3, LoRA at 1e-2) and one sentence of reason; the AdamW mechanism and α/r ("roughly offsets", the √r note from rsLoRA) moved to an aside; the end-row mechanism moved to an aside; chat rows "never appeared in pretraining, as inputs or as targets".
- Section 6: the guest's setup, grouped key/value heads, gate and bitsandbytes moved to an aside; the main line keeps the three measured totals.
- Section 7: the fp32 check tests the algebra; the adapter was trained against the bf16 base. Section 8: τ counted over every weight (8.7%).
- Clauses for HumanEval, modest batches, vLLM and SGLang, basin, the ZeRO paper (lesson 5); Biderman's MLP-rank result scoped to their code continued pretraining (Figure 6).
Reading time: 39 min plus 5 in asides (was 41 plus 2).

## Review round 3 (2026-12-17)

Cold read: every section 4 or 5 except section 3 at 3; checker: the √r aside inconsistent; expert: 4 errors. Fixed and checked:
- Section 3 now leads with the LoRA rank runs and their conclusion (the hypothesis holds in part); the SVD of full fine-tuning's change and the truncation run moved whole into a closed aside, with labelled shares (19% and 47%: pooled squared change of all 48 matrices; 26% and 14%: medians by matrix type), "roughly tracks" with the gains (0.07, 0.17) set against ±0.04, unit orthogonal directions, and lesson 8's 8.6% explained (it leaves out the chat rows; this page counts them, 8.7%). The rank-runs chart now sits on top.
- Section 4 aside: the reason is fan-in, not A's small entries; new `src/adam_rank.py` (one AdamW step on one 512 × 512 layer; reproduces the expert's toy: the full step moves the output 2.7, 10.4 and 20.2 times more than rank 1, 16 and 64). Dividing by r more than offsets the √r growth (rsLoRA's α/√r, A2); robin: rank 1 peaks at 1e-3, ranks 16 and 64 at 1e-2.
- Section 1: "states dominate" scoped to full fine-tuning; an aside gives the per-block counts (192d² against 34BTd; 23k and 2.9k tokens at width 4,096) and lesson 3's 36.5 GB; two 80 GB GPUs "with sharding, lesson 5".
- Section 6: NF4, dequantising and scales come before the numbers; the 780 GB is the paper's 12-byte count.
- Opening: noise named as the re-sampling spread (0.318 to 0.361), other figures left to A10.
- Sections 5, 7, 8 and summary: "which ways, not how far"; one base shared by every request; logits; TIES added with λ = 1 (the paper tunes λ); WSM defined against lesson 2's WSD; "much of the job" with the shares; "the same job scores". The no-rows explanation and full fine-tuning's slightly higher answer loss are labelled unmeasured.
Reading time: 38 min plus 7 in asides (was 39 plus 5).

## Review round 4 (2026-12-17)

Cold read: sections 4 and 6 at 3 (three accounts of α/r and the learning rate that disagreed; a dense NF4 sentence), the rest 4. Checker: one overclaim (TIES, already labelled). Expert: one account to replace three; the expert's v4_alpha.py and v4_sweep.py were re-run and agree.
- One account of α/r: `src/adam_rank.py` now splits AdamW's first step on B into the useful part (the first-order loss drop: 0.0176 at ranks 1 to 64, within 1%, under α/r; full fine-tuning 0.978, 55 times more) and the total output movement (falls as 1/√r: the 2.6, 10.4 and 20.1 ratios are movement, not progress; α/√r keeps movement flat and the useful part grows from 0.018 to 0.14). Section 2: α/r keeps the useful part of each step the same at every rank. Section 4: one sentence of reason in the main line, the split in an aside. "Rank 1 peaked at 1e-3" dropped: ranks 1 and 16 are flat from 1e-3 to 1e-2; only rank 64 rises (0.215 to 0.280).
- Noise: ±0.04 on one score; a gap between two runs counts above about 0.06 (lesson 8's seeds). Truncation gains: 0.07 barely above, 0.17 well above.
- Section 1 aside: 34 to 40 bytes, where 12d² comes from, Llama's 13d², roughly 20,000 and 2,500 tokens; the 24 GB card holds if activations stay small.
- Section 3 aside: how the 5% overlap is computed and its yardsticks (best 26% / 14%, random 0.1%); capacity defined in a clause.
- Section 6: one plain sentence on 4 bits; NF4, double quantization and paged optimisers in an aside.
- Section 2 says every score is measured merged (rank 16: 0.238 merged, 0.224 not); the opening names the Advanced tab; section 4 names the QLoRA paper.
Reading time: 38 min plus 8 in asides (was 38 plus 7).

## Review round 5 (2026-12-17)

Cold read: section 4 at 3, the rest 4 or 5; checker: every explain-back correct; expert: 1 error (the crossover aside's 13d² computed with 12d²). Fixed and checked (the expert's v5_scaling.py re-run: 55.2 at width 512 and α = 16, 27.6 at α = 32, 110.6 at width 1,024):
- Section 4 main line: the reason in three plain sentences (AdamW moves each number by about η; full fine-tuning moves all 262,144 numbers of a query matrix the way the gradient asks, LoRA only B's 512 × r along directions A fixed, α/r scaling the useful push to the same size at every rank, 55 times smaller in the toy, a gap set by width and α and not the 10x rate ratio). Aside: one clause on why √r (random directions add like a random walk).
- Section 1 aside: Llama 3 8B's 13d² (10.5d² in three feed-forward matrices, 2.5d² in grouped-query attention), 192 to 208d² bytes, roughly 20,000 to 25,000 tokens and 2,500 to 3,000 for a frozen base.
- Opening: "within about 0.04"; which mean is which (0.337 re-sampling one model, 0.325 three training seeds); the re-sampling named as done for this course.
- Section 3 asides: one size of the change, "median per matrix type" said once, "inside LoRA's directions" defined (projected onto both), the leftover "earlier measurement" removed, Thinking Machines introduced.
- Section 7: the bf16 logit gap's two causes named; section 6: 4.13 bits in the main line.
- Forgetting re-measured (course-wide item, with the coordinator's correction): new `src/plain_norm.py` reuses lesson 8's plain_normalised.py scoring on 25 models (1 GPU-minute under the lock) and records the "as is" other_tokens_loss (stories unchanged, each alone, no <|endoftext|> target, newline tokens left out); robin-base 1.3248 and robin-sft 1.4318 reproduce lesson 8 exactly. The "normalised" field is not used. Rises over robin-base: robin-sft 0.107 (its three seeds 1.432, 1.430, 1.432), LoRA rank 1 0.018, ranks 16 to 64 0.030, full at 1e-4 0.024 (0.264), full at 3e-5 0.003 (0.168), replay 0.022 (0.294); λ = 0.25, 0.5, 0.75, 1.25, 1.5: -0.006, 0.008, 0.044, 0.193, 0.312; soup 0.100, TIES 0.074. 69% of robin-sft's raw rise and 85% of rank 16's is format. Sections 5 and 8 and the summary now use this figure (the planes have a raw button); "learns less, forgets less" still holds, and gentler full fine-tunes forget as little or less at the same score.
Reading time: 39 min plus 8 in asides (was 38 plus 8).

## Final polish (2026-12-17, after review round 6, the cap)

Cold read v6: sections 4 and 5 at 3, the rest 4; checker: no wrong statement; expert: 1 error. All numbers re-checked with the expert's v6_forget.py (every rise matches out/plain_norm.json).
- Forgetting named once in the opening with lesson 8's name, the story-words loss (1.325 to 1.432, a rise of 0.107, beside the raw 1.372 to 1.718, mostly format); every plain-story loss figure left on the page is marked raw; chart buttons "story-words loss" and "raw plain-story loss".
- Section 8 (the error): a scaled task vector acts like training for fewer or more epochs (λ = 0.75 by lesson 8's 1-epoch run); below 1 it forgets more than a lower learning rate at a similar score (0.250 at +0.044 against 1e-4's 0.264 at +0.024), above 1 less than training longer (0.378 at +0.193 against 4 epochs' 0.370 at +0.270). TIES is no longer "like a smaller λ": it forgets more than λ = 0.75 at the same score.
- Section 5: the rank-1 to rank-16 climb and the flat rise after it said plainly; noise-level win claims for replay removed; the Check aside's "curve" reworded; one labelled reading of how a larger change can forget less.
- Section 4: the toy and "useful push" defined where first used; the best rate is set by the whole run, so 55 does not predict 10.
- Section 3: per-doubling steps are under the 0.06 gap, the 1-to-64 trend counts; LoRA's directions defined; W_q and W_v named. Opening: which noise figure applies when.
Reading time: 40 min plus 8 in asides.

2026-12-18 (course wiring pass): opening question names the story-words loss as the forgetting measure; section 4's rate aside gives forgetting as the story-words rise (0.030, 0.047) and labels the raw plain-story loss as mostly format.
