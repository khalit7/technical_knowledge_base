# How this page is built

## Rebuilt as lesson 2 (2026-12-22 course)
The Reading tab is now lesson 2 of the LLM architecture course, **Attention: how one word reads the others** (`20_read_a` to `20_read_d`; figures `23_js_l2.js`; data `22_js_l2_data.js` from `lesson2/make_l2_data.py`; plan `lesson_plan.md`; terms `terms.json`). The whole older Reading tab is the **Advanced tab** (`30_tab_adv_a` to `_z`, div `t-adv`), sections numbered A0 to A12, every `tz-*`, `tza-*` and `stg-*` id kept so the 93 links from 48 pages still open the right place (`99_js_tabs.js` opens the tab that holds a linked id). Its scripts now register with `RD.onRender(f,'t-adv')` (`21_js_rd_common.js` is the two-tab version from lessons 0 and 1). Sections below this one that say "Reading" describe the tab now called Advanced. `<title>` and the Notion title stay the old ones until the lead renames them; the `<h1>` is the lesson's.

| Older section (id) | Now | Which lesson takes it from zero |
|---|---|---|
| The idea in one screen (tz-s0, tz-s0b) | A0 | lesson 0 (the whole trip) |
| 1. The task, the running example, the notation (tz-s1) | A1 | lesson 2, section 5 (B, T, D, H, d_h) |
| 2. Embedding and position table (tz-s2) | A2 | lesson 1 (rows), lesson 5 (position) |
| 3. One attention head by hand (tz-s3, tz-s3b) | A3 | lesson 2, sections 2 and 3 |
| 4. Many heads in one matrix multiply (tz-s4) | A4 | lesson 2, sections 4 and 5 |
| 5. The feed-forward network (tz-s5) | A5 | lesson 3 |
| 6. The block: residual stream and pre-norm (tz-s6) | A6 | lesson 4 |
| 7. The whole model, unembedding and loss (tz-s7) | A7 | lesson 0 section 5; lesson 11 |
| 8. Training and the loss curve (tz-s8) | A8 | the LLM training course |
| 9. Sampling, KV cache (tz-s9, tz-s9b) | A9 | inference course lesson 1 (cache) and its sampling lesson; lesson 6 (cheaper attention) |
| 10. Counting parameters and FLOPs (tz-s10, tz-s10b) | A10 | the last page, Reading and choosing a design |
| 11. Six ablations (tz-s11 to tz-s11c) | A11 | each lesson its own; lesson 2 reruns no attention and one head (3 seeds, 5090) |
| Depth: mistakes, interview (tz-mis) | A12 | lesson 2, section 5 (the split bug); the rest stays here |
| Shapes and counts, Further reading tabs | unchanged | -- |

**Scripts** (`lesson2/`, outputs `lesson2/out/`; weights of the trained wren models in `~/kb_data/llm_architecture/l2/`): `explore.py` (first CPU look: does robin copy or park at all), `toy.py` (every toy number), `robin_attn.py` (heads A and B, score spreads, random scores, the copy test with controls, parking; CPU), `robin_attn2.py` (full-validation losses without the division and with the wrong split, the mask, block 8's heads; card 1), `train_wren.py` (wren variants, 3 seeds each), `guest.py` (Qwen2.5-0.5B-Instruct: copying and parking with controls; card 1), `runs.sh` (the GPU holds), `make_l2_data.py`, `bigram.py` (counted word pairs, CPU).

**Length.** Before: Reading 40 min plus 22 closed (the older page). After: Reading 27 min plus 3 in closed asides (6,120 core words, 8 visuals); Advanced 42 min plus 22 (the older Reading, whole); Shapes and counts and Further reading unchanged apart from the lesson's links. Ledger: all 388 units kept (core 260, depth 115, fat 13), the old Reading's now on `t-adv`; keys of 5 units updated to their new wording (section numbers A0 to A12, the Further reading line), unit 7's key was already stale.

**What the runs showed** (card 1, 2026-12-22; every number on the page comes from `lesson2/out/`, the prose numbers from `out/prose.json`, filled in by `build.sh`):
- wren, 3 seeds each, 50 M tokens, about 27 s a run: as built 1.840; no attention 3.649 (identical guesses for both test sentences); without the division 1.833 (no worse at head width 32); one head of 256: 1.895; one head of 256 without the division: 3.438. Spreads within a kind: under 0.01, 0.017 and 0.032.
- robin: division removed 1.373 to 4.636; the wrong split (view without transpose) 6.454; the mask leaves the nine earlier tokens bit-identical.
- guest (Qwen2.5-0.5B-Instruct, fp32): random tokens repeated, first copy 14.14, second 0.27; 12 best copying heads off 9.30; 12 random heads, ten draws: middle 0.50, two draws 3.61 and 5.40. Parking: average weight on the first token 0.25 to 0.79 in blocks 4 to 22, at most 0.02 elsewhere; switching off the 12 that park most costs less on stories (1.707 to 1.716) than 12 random heads (1.752 to 2.342).
- Review round 1 (2026-12-22): the random-head control restated (5 of 10 random twelves at least doubled the second-copy loss; median 0.50); the wide undivided head's failure is read from its training log (loss 3.49 at step 250, 4.10 to 4.62 at step 500, after the warmup), not from slow learning; counted bigram on the same tokens 3.630 (`lesson2/bigram.py`, from the expert check); robin's held-out loss printed as 1.372 like the world README. Two asides added, the cost paragraph moved to an aside, so the main line stayed the same length.
- Review round 2, final polish (2026-12-22): section 3 says in the main line why all-or-nothing weights stop learning, says we do not know why narrow heads cope without the division, reads the wide head's jump from the log (steps 250 to 500, around the step-300 peak), and limits the rule to these runs; section 2 "partly explained", a head's write split by source token, and the output table / output projection / output layer kept apart; section 4 Gemma's 4,096 projected back to 3,072, "the same number of learned numbers"; section 1 learned place row, ranges across the three runs, "run" for seed; section 6 "largest share" for robin's heads 6 and 8, the guest has no start token, the not-adding-to-1 study moved to an aside; the summary includes the token itself; the Advanced tab points to the three-seed one-head result. Not changed: the section-2 stepper card stays first in its split (02_split.html: a sticky step card goes first in .s3R so it stays in view on narrow screens). Main line +69 words net.
- robin copies weakly (11.25 to 8.65; 3 best heads off 10.35, random 8.56 to 9.44) and parks little in long texts (strongest head 0.27). A first run of the one-head models built the config with 8 key heads and is discarded (`runs.sh` notes it).


`sh build.sh` runs `make_page_data.py` (recorded outputs to `parts/22_js_tz_0data.js` and `page_text.json`),
concatenates `parts/`, expands `{{text|link}}` macros, then `fill.py` resolves the `[[...]]` placeholders (facts, code
snippets with their real line numbers, step outputs, file:line references), and prints the Reading time.
Prefix `tz` (Reading `tz-`, ablation figures in Reading `tza-`, Shapes and counts `tzd-`); storage key `tz-tab`.
`fill.py` also renders `[[shapes:key]]` (each step's tensors from `zero/out/steps.json`, as static text) and the sampling and
ablation tables are static HTML from `make_page_data.py`, so the ledger and the checks can read them.

## Tabs and parts (2026-10-23)
| Tab | Parts |
|---|---|
| Reading `t-read` | `02_split.html` (skill template: the split layout), `20_read_a` (styles), `20_read_b` (nav, the idea in one screen: core sentence, Fig. 1, you need, new terms, the nine-step table closed; sections 1 to 4), `20_read_c` (5 to 7), `20_read_d` (8, 9), `20_read_e` (10, 11), `20_read_f` (closed depth: mistakes, interview), `20_read_z`; JS `21_js_rd_common.js` (skill template), `22_js_tz_0data.js` (TZD, written by script), `23_js_tz_read.js` (predicts, training snapshots, sampling explorer), `24_js_tz_figs.js` (FFN to scale, KV-cache before/after, block matrices to scale), `25_js_s3.js` (skill template, renderer v2), `25_js_tz_abl.js` (ablation curves, before/after on the running sequence, samples), `26_js_tz_scene.js` (TZS, written by `make_scene_data.py`), `40_js_sc0kit.js` (shared scene pieces) and the six stages `41_js_sc_hero.js` to `46_js_sc_out.js` |
| Shapes and counts `t-drill` | `33_tab_drill.html`, `33_js_tzd_drill.js` (`window.TZDR.count` checked against `accounting.py`) |
| Further reading `t-more` | `39_tab_more.html` |
`shot_el.mjs` screenshots single figures (`node <page>/src/shot_el.mjs 390 dark <dir> t-read '#tz-hero-card'`).

## The code that produced every number
- `zero/gpt_zero.py`: the model, written in nine marked steps. With default switches it is the root's tiny GPT
  baseline exactly (same modules in the same order: seed 0 gives identical initial weights; the root's trained
  checkpoint gives identical logits). Switches `pos`, `resid`, `norm`, `attn`, `ffn`, `n_head`, `swiglu` are the ablations.
- `zero/steps.py` (CPU): each step's test on the running sequence -> `zero/out/steps.json` (shapes, printed output, code).
- `zero/mistakes.py` (CPU): real error messages, silent bugs on the trained model, the unshifted-target run -> `out/mistakes.json`.
- `zero/accounting.py` (CPU): parameters by hand vs the code for every variant; FLOPs by hand vs FlopCounterMode;
  the formula on 9 real configs vs Hub safetensors counts and local safetensors headers -> `out/accounting.json`.
- `zero/code_refs.py <nanoGPT> <transformers>`: file:line of each quoted pattern (nanoGPT 3adf61e, transformers v5.20.1).
- `train/train_zero.py` (MPS): the root's `src/data/train.py` loop (imports its batches and held-out windows) with this
  file's model. `train/eval_zero.py`: the root's eval.py for this model (`--tiny` loads tiny_gpt checkpoints; it
  reproduces eval.py's numbers and samples exactly on ref_baseline_s1500).
- `train/curve.py` (CPU): unigram and bigram cross-entropy floors from counts, snapshots of the Inside lab's baseline
  retrain (`$LA_SCRATCH/runs/in_snap`), sampling logits and samples -> `train/out/{curve,sampling}.json`.
- `train/collect_runs.py`: trimmed logs and evaluations of `tz_*` runs and four reference runs -> `train/out/runs/`.
- Checks: `check_data.py` (page data equals the recorded files, every step output and shape is on the page, prose numbers,
  the Shapes tab's JS equals accounting.py), `check_controls.mjs` (every control at 390 px dark and 920 px light; every
  animation scrolled into view with and without reduced motion stays paused on step 0).

## Runs (Apple M1 Pro, MPS, under the bench lock, one per hold; about 5 min each)
```
export LA_SCRATCH=<scratch>/la PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.45 PYTORCH_MPS_LOW_WATERMARK_RATIO=0.35 OMP_NUM_THREADS=4
python train/train_zero.py --name tz_base
python train/train_zero.py --name tz_noresid --set resid=False      # also --lr 1e-3 as tz_noresid_lr1e-3
python train/train_zero.py --name tz_nonorm --set norm=False        # also --lr 1e-3 as tz_nonorm_lr1e-3
python train/train_zero.py --name tz_nopos --set pos=False
python train/train_zero.py --name tz_1head --set n_head=1           # and --seed 1 as tz_1head_s1
python train/train_zero.py --name tz_noffn --set ffn=False
python train/train_zero.py --name tz_noattn --set attn=False
python train/eval_zero.py <name> --device mps; python train/collect_runs.py
```
Then on CPU: `zero/steps.py`, `zero/mistakes.py`, `zero/accounting.py`, `train/curve.py`; `sh build.sh`; `python3 check_data.py`.

## The 2026-10-23 rebuild: what changed and why
Rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`); editing only, no new runs.
- **Top**: the core idea in one sentence; a hero (the whole tiny GPT as a static annotated SVG: every box with its shape and
  parameters, the residual stream through the block, and an orange tag per piece with the held-out loss when it is removed;
  each box links to its section); "You need"; eight new terms. The nine-step table and step 1's config code are a closed
  reference block.
- **Every mechanism has its visual inline**, chosen by kind: embedding (static, two lookups and a sum, measured labels);
  one head (a five-frame stepper: score, mask, softmax, mix, the edit test); the scale (static bars of measured largest
  weights); many heads (static shape diagram: split, transpose, scores, merge); FFN (toggle-compare to scale: GELU, SwiGLU
  at 8/3 D, Llama 3.1 8B at 3.5 D); block (static pre-norm diagram with the init numbers); loss (the shift drawn on the
  running sequence); training (the existing snapshot animation); sampling (new before/after stepper, recompute against a
  KV cache on the same 10 tokens, derived FLOPs; plus the existing temperature explorer); counting (toggle, one block's
  matrices to scale, tiny GPT against Llama 3.1 8B, which is the predict's answer drawn); ablations (the Ablation explorer's
  curves and before/after token map moved here).
- **Tabs**: Build it up removed (each step's code, shapes and test output now sit in its section: shapes as one static line,
  code and output in a closed block); Ablation explorer folded into section 11 (samples per prompt and the greedy column in
  a closed block); Shape drill (a quiz, which the contract retires) rebuilt as **Shapes and counts**, a tool used across the
  page: every stored weight of one layer with the checkpoint's shape, every activation, totals against the Hub, KV bytes and
  FLOPs per token, for ten configs, one variable (the model) plus the context length.
- **Depth**: all mistakes and the interview questions are in two flat closed blocks (nested summaries would count as core).
- **Never autoplays**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `tz-tab`); the
  check scrolls every animation into view with and without reduced motion and finds all paused on step 0.
- **Deleted as fat** (13 ledger units, each with a note): old header and tab bar, lead-in headings, pointers to the
  removed tabs, the drill's quiz mechanics and distractor list (the same mistakes are in the Mistakes block), a root
  logging-interval aside.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 9,416 words, 41 min | 7,453 words, 32 min |
| Reading, closed details | 1,081 words, 5 min | 5,109 words, 22 min |
| Other tabs, core | Build 2.0 + Ablation 3.7 + Drill 1.8 + Further 3.0 = 10.5 min | Shapes and counts 3.3 + Further 2.9 = 6.2 min |
| Visuals drawn inline in Reading | 1 (plus the sampler) | 11 (audit count), 13 figures in all |

Why 32 minutes is right: the page owns the whole decoder (OWNERS.md), so it carries nine mechanisms, training, sampling,
counting and six ablations, each with its numbers, picture and test; the ledger is two thirds core (257 of 385). About a
seventh of the audited core is script-written figure text (two 255-token loss maps, step captions, counters), which is read
as a figure, not as prose. What made the old page long without teaching more (22 code listings and their outputs, the
nine-step table, six sample continuations, the greedy column, mistakes and interview) is closed and one click away; the
closed time grew to 22 minutes because of that code. Cutting further would mean dropping a mechanism's definition or its
evidence; the definitions of attention terms were kept because this page is their owner, but shortened.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
385 units: core 257, depth 115, fat 13, owned 0, volatile 0. 380 drafted by `ledger.py init` from the page before the
rebuild; 5 added by hand for script-written text of the retired tabs (the drill's explanations: Conv1D, fused kernels and
the scores matrix, chunked loss on the logits, the GQA k_proj mistake; the Build tab's causal-test caption), now written
as static text. Keys were found by script (the rarest number of the unit present on the page, else a phrase of four to six
words), then the weak ones (common numbers such as 256 or 2026) replaced by hand with distinctive phrases.

## Departures from the page-kind shape
- No Python/JS live model: each section shows the real file's code and real outputs (closed) instead (the AIAYN paper page
  already runs a toy transformer in the browser).
- Illustrative colours in two figures (the embedding vectors, the one-head grid's cells) carry structure only; both say so,
  and every number on them is measured.
- The root Block lab's walkthrough, FLOPs calculator and pre/post-norm runs are linked, not rebuilt; this page's
  baseline numbers are reproduced against them (2.2757 here, 2.2776 and 2.2811 there).

## 2026-11-10: split layout, six 3D stages on the trained model's own trace (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `05z_errbox.js.html`, `99_js_tabs.js` (key `tz-tab`). `build.sh` adds `02_split.html` after the head; `make_page_data.py` now also writes `26_js_tz_scene.js` (TZS) through `make_scene_data.py` and the facts the step lists quote.
- **Data for the stages**: the root's `src/block/out/trace_ref_baseline_s1500.json` (root `trace.py`, CPU): the running sequence's token "o" at position 157 through every block of the trained checkpoint (which `gpt_zero.py` loads with identical logits), every intermediate vector, all 8 heads' scaled scores and weights in each layer, the final norm and the top 10 probabilities. Nothing new was run. Read-only use of a root file; no root file was changed.
- **Six stages** (`40_js_sc0kit.js` plus one file each), each with an `ol.sx` step list and no per-step caption:
  - Fig. 1 `stg-hero` (6): ids, the two tables, six blocks on one residual ribbon with the median stream norm 1.3 to 65.5, the tied table drawn again with an arc, p("x") and the loss, then every ablation's held-out loss at its piece. Replaces the static hero SVG (its section links are in the step list).
  - Fig. 2 `stg-emb` (5): row 79 and row 157 lifted out of the two tables as real signed bars, their sum, every "o" of the sequence reading the same row. Replaces the illustrative two-lookups SVG.
  - Fig. 3 `stg-att` (6): layer 1, head 4: LN(x) through Wq, Wk, Wv (256, 32) into q, k, v; the (T, T) score matrix on the floor with its causal triangle and row 157 as real columns: scores, mask, softmax (79% on the six earlier "x"), the weighted sum, the edit test. Replaces the structure-only 5-frame stepper (its captions are in the steps).
  - Fig. 4 `stg-heads` (5): one W_q for 8 heads, view, transpose into 8 lanes each with its real weights over 158 keys (height the square root of the weight), outputs, merge and W_o. Replaces the static split/merge SVG.
  - Fig. 5 `stg-blk` (6): "o" through block 1, every vector with its norm (1.33, 10.4, 1.83, 2.33, 15.6, 1,024 hidden, 53.0, 53.3), then six blocks. Replaces the static block SVG.
  - Fig. 6 `stg-out` (5): the shift, the last vector through the final norm, the tied table, softmax (75.85% on "x"), -ln p. Replaces the shifted-targets SVG (its caption is step 1).
- **2D kept, now in splits**: scale bars (3), FFN to scale (5), training snapshots (now 7 of the 12 snapshots, one step each, `sx-trn`; the three-phases paragraph became the list), KV cache before/after (now 5 of the 11 steps with a list per mode, `sx-kv0`, `sx-kv1`; its per-step caption removed), the sampler widget (9), one block's matrices to scale (10, with the Llama predict beside it), ablation curves and the before/after token map (11, `sx-abl`; its caption is now a numbers-only readout). Full width: section 1, the FLOPs part and real-config table of 10, the closed Depth block, Shapes and counts.
- **Correction**: the block prose said the traced token's norm grows from 1.3 to 65.5; 65.5 is the median token's, the traced "o" goes from 1.33 to 65.8 (both now stated).
- **Checks**: `check_stages.mjs` (new): stages play in view, step to the end with one list item per step, stop off screen, never move under reduced motion; the three 2D animations play in view and have one item per step in each mode; splits two columns at 1400 px only. `check_controls.mjs`: the never-autoplay assertion inverted. `check_data.py`: TZS equals a fresh `make_scene_data.py`; every number in the six stage lists and the training list against the data; the drill's script now goes to node on stdin (it is over Linux's 128 KB argument limit).
- **Ledger**: 385 units (core 257, depth 115, fat 13), problems 0; re-keyed units 154 and 158 (the snapshot animation's title and the phases sentence) and nine Further reading units whose key held a reading time (354, 366 to 371, 376, 377).
- **Length**: Reading core 7,455 to 9,165 words (32 to 40 min, `audit_pages.mjs`); closed details unchanged at 5,109 (22 min). The added words are the 40 step-list items and six figure notes that explain the stages step by step with the trained model's numbers (the scripted captions they replace were not counted); no section gained content otherwise. The length is right for the reason of 2026-10-23: the page owns the whole decoder, and every figure is now explained beside it.
