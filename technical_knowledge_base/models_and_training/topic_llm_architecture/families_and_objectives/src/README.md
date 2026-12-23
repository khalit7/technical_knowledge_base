# What a model is trained to predict (lesson 11; formerly Families and objectives): how the page is built

The dated section "Rebuilt as lesson 11" at the end describes the page as it is now; the sections before it describe the older page, which is now the Advanced tab.

Child page 9 of Topic: llm-architecture (Notion 3fd5c17b0d0d8105b616c17c1439f766). Built 2026-10-18 with the explainer-page skill (`page-kinds/topic-child.md`). `sh build.sh` writes `../index.html`.

## Tabs (rebuilt 2026-10-23 to the teaching contract)

| Tab | id | What it holds |
|---|---|---|
| Reading | `t-read` | The idea (core sentence, hero of six families as small multiples: mask matrix, input row, scored row; You need; new terms; the six-family table closed); 1 masks (the 12-token matrix toggle, the mask-swap bars, closed: code lines, the full swap table, the 24-token click explorer and the code that ran); 2 objectives (the 40-token six-objective view, CLM, MLM with 80/10/10 and ELECTRA, span corruption with T5's arithmetic, the per-256 table; closed: seven predict-then-reveal questions); 3 the leak (training-curve stepper, layer-by-layer attention on i+1, real output, the real-code warning); 4 encoders (fill-in bars at 15/50/90%, what changed since BERT, Ettin, cost and how to check; closed: fill-in table, ModernBERT recipe, lineage); 5 encoder-decoder (T5 Table 2, Wang et al. 2022, Whisper, T5Gemma 2); 6 prefix LM and UL2; 7 MTP (the two designs, equation, cost and published benefit, the joint-training chart with its tokens/FLOPs toggle, the self-speculative replay of sequential against parallel drafts; closed: parameter bill, DeepSeek-V3 Table 4, frozen-trunk table, per-prompt table, acceptance calculator, module curves); 8 diffusion LMs (the masked-denoising animation of one sentence, AR against 48/12/6 steps, the four steps and the loss, why 1/t, the adaptation run, the shift, quality against steps, the bad-output box, cost and block diffusion, published results; closed: quality table, continuations, LLaDA Table 9, Gemini Diffusion's table, adaptation curve); 9 choosing; Depth (closed: production checkpoints, four mistakes the core does not show, interview rehearsal). |
| Further reading | `t-more` | Root, siblings, neighbouring pages, paper pages, outside sources, timed. |

Parts (2026-11-09): `20_read_a` (Reading CSS, the idea) to `20_read_g` (choosing, depth), `20_read_z`; `02_split.html` (split layout, template); JS `21_js_rd_common.js`, `25_js_s3.js` (renderer v2) and `99_js_tabs.js` are the skill templates (storage key `fo-tab`), `22_js_fo_common.js` (`FO.anim`, now a thin wrapper of the template's `RD.anim`; data placeholders; predict cards; a `toggle` listener that redraws charts when a closed block opens), `23_js_fo_read.js` (hero, the leak's real output, joint chart, tables), `31_js_mk.js` (the closed 24-token explorer and recorded output), `32_js_ob.js` (the objectives stepper), `33_js_mt.js` (draft replay widget, calculator, module curves), `34_js_df.js` (diffusion word replay widget, quality, fill-in, adaptation curve), `40_js_sc0kit.js` (`FOS`, shared scene helpers) and the five scenes `41_js_sc_mask.js` to `45_js_sc_diff.js`. The `3x_js` files keep their old names and prefixes (`mk-`, `ob-`, `mt-`, `df-`).

## The 2026-10-23 rebuild: what changed and why
- **Four lab tabs folded into Reading.** Each explained one mechanism, so its visual now sits beside the claim it proves: the objective view in section 2 (the section had no visual), the swap bars in section 1 (replacing a table), the attention-per-layer bars in section 3, the fill-in bars in section 4 (replacing a table), the draft replay in section 7 (which described it in words), and the masked-denoising animation and quality chart in section 8 (the diffusion section now shows the sampler it describes). Per-item tables, the calculator, training curves, code and the click explorer went into closed blocks.
- **Top added**: core sentence, a static hero (six families as mask matrices with what is scored), You need, new terms. The "in one screen" table is a closed reference block.
- **No autoplay** (reversed on 2026-11-09, see below): `FO.anim` used to start the leak, draft and diffusion animations when they scrolled into view; it then waited for the reader. `21_js_rd_common.js` and `99_js_tabs.js` are the templates. `lab/check_controls.mjs` now scrolls every card into view and fails if anything plays, and opens every closed block before exercising controls.
- **Cut as fat**: wind-ups and headings, pointers to the removed tabs, mistakes that restated sections 1, 3 and 8, the predict card on the shift (its point is now the shift box's title). The "why 1/t" interview answer became core text in section 8.
- **Correction**: the mask-swap evaluation is 20 held-out batches of 32 windows (640 windows of 256 tokens; `lab/masks.py`), not "20 windows" as the old page, this README and `facts.md` said; corrected on the page (marked) and in `facts.md`.
- **Removed**: `lab/reading_time.py` (the header now states the time measured by `html_utils/audit_pages.mjs`), the four `3x_tab_*.html` parts.

## Departures from the topic-child shape
No lab tabs: each old lab explained one mechanism, so its visuals moved inline. The masked diffusion model doubles as the "encoder" in the fill-in experiment (one adapted model instead of a separate BERT-style run: at a fixed rate the LLaDA objective is MLM; the page says so). Encoders and encoder-decoders link to their paper pages, which already train toys (BERT, Ettin, T5Gemma).

## Length judgement
| | Before (2026-10-18 page, audit 2026-10-23) | After |
|---|---|---|
| Reading, core (230 words a minute) | 31.1 min (7,157 words) | 27.5 min (6,316 words) |
| Reading, closed details | 3.8 min | 13.5 min (3,111 words) |
| Other tabs, core | Mask lab 2.3 + Objective drill 3.0 + MTP lab 2.4 + Diffusion lab 3.5 = 11.1 min | none |
| Core total, excluding Further reading | 42.3 min | 27.5 min |
| Visuals drawn in Reading (audit count) | 3 | 16 (6 are the hero's panels); 5 more in closed blocks |

Why 27 minutes is right: the page owns six families and two objectives that are each a mechanism with its own evidence (the masks and what they cache, the objectives and their signal, the leak, encoders, encoder-decoders, prefix LM and UL2, MTP at equal compute and as a draft, masked diffusion with its sampler, loss, shift, quality and cost). Every core unit in the ledger is needed for one of them, and about a fifth of the core words are now captions and counters of the visuals that used to sit in four tabs. What made the old page long beside its tabs (per-item tables, code, mistakes that repeated sections, interview answers, a production table) is closed and optional; the closed time grew because the labs' tables, calculator and curves moved into closed blocks rather than being cut.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
398 units: core 263, depth 101, fat 34, no owned or volatile units. 373 were drafted from the old page by `ledger.py init`; 25 were added by hand for script-rendered visuals and tables (their numbers are drawn by script, so the key is the static caption) and for the correction. Fat units carry a `note`.

## Evidence

All runs on Apple M1 Pro (16 GB), 2026-10-18, torch 2.14.1, transformers 5.20.1, on the topic's running example (root `src/data/`: tiny GPT, TinyStories tokens, tokenizer, running sequence, eval prompts; read-only, imported by `lab/fo_common.py`, which swaps the mask function without editing the shared file).

| script | where | time | output |
|---|---|---|---|
| `lab/masks.py` | CPU, 4 threads, nice 15 | about 3 min | `lab/out/masks.json`: the reference checkpoint under causal, bidirectional and prefix-128 masks (reproduces the lab's 2.278 first: 2.2776); the 150-step leak fine-tune, its attention on the next position, greedy outputs |
| `lab/train_mtp_joint.py` via `lab/queue_mps.sh` | MPS under the bench lock | about 7 min each | runs `fo_mtp_joint` (seed 0), `fo_mtp_joint_s1`; controls `fo_base_s1` (baseline seed 1) and `fo_base_1980` (baseline at the MTP run's training FLOPs) |
| `lab/collect_runs.py` | needs `LA_SCRATCH` | seconds | `lab/out/runs_eval.json`: held-out curves of those runs and of the root's `ref_baseline_s1500` |
| `lab/mtp_frozen.py` | CPU | about 8 min | `lab/out/mtp_frozen.json`: sequential and parallel depth-1 modules on the frozen reference, held-out t+2 metrics, self-speculative decoding on the 8 prompts (identical-to-greedy check) |
| `lab/train_diffusion.py --shift`, then `--resume fo_diffusion --name fo_diffusion_long --steps 3000 --lr 5e-4 --shift` | CPU | 13 + 37 min | `lab/out/fo_diffusion_train.json`, `lab/out/fo_diffusion_long_train.json`; checkpoints in scratch `runs/fo_diffusion*` |
| `lab/out/shift_probe.json` | CPU | 2 x 1 min | the 100-step probes with and without the shift (numbers copied from the two run logs) |
| `lab/diff_eval.py [fo_diffusion_long]` | CPU, SmolLM2-135M as judge (HF cache, revision 93efa2f0) | about 6 min each | `lab/out/diffusion_eval.json` (1,500-step model) and `diffusion_eval_fo_diffusion_long.json` (final, used on the page): fill-in at 15/50/90%, generations at 48/24/12/6/3 steps and random remasking, AR baselines, traces for the animation |
| `lab/code_refs.py` | topic venv | seconds | `lab/out/code_refs.json`: transformers 5.20.1 line numbers located by pattern |

`lab/make_page_data.py` (run by `build.sh`, standard library only) turns `lab/out/` into `parts/22_js_fo_0data.js` (`window.FOD`), adds the DeepSeek-V3 MTP parameter bill computed with the root's `src/calc/calc.py` (imported read-only) and DeepSeek-V3 Table 4 from the DeepSeek-V3 paper page's `tables.json`, and the derived numbers (formulas in the file). Prose numbers are `<span data-f="path">` placeholders filled from `FOD`, so prose and data cannot drift; `lab/check_page_data.py` proves the page embeds the recorded outputs.

Rebuild from scratch (with the topic scratch present): `LA_SCRATCH=<scratch>/la`, then `masks.py`, `queue_mps.sh joint joint_s1 base_s1 base_flops`, `collect_runs.py`, `mtp_frozen.py`, `train_diffusion.py --shift --steps 1500`, the `--resume` stage, `diff_eval.py` and `diff_eval.py fo_diffusion_long`, `code_refs.py`, then `sh build.sh`. The page itself rebuilds from the repository alone.

## Files

`build.sh`, `parts/` (above), `lab/` (scripts above, `out/`, `check_controls.mjs`, `check_page_data.py ../index.html`, `shoot_cards.mjs`), `ledger.json`, `facts.md`, `viz_ideas.md`.

Reading time: see the length judgement above.

2026-10-26 (final follow-up sweep): section 6 (prefix LM) links Bitune as the fine-tuning-time variant (bidirectional prompt read beside the causal one).

## 2026-11-09: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `fo-tab`). `build.sh` is now the template's (C-locale part order, `02_split.html` after `01_head.html`, the em-dash test written as bytes) plus the `lab/make_page_data.py` step. `FO.anim` is now a wrapper of the template's `RD.anim` (step list, autoplay on view, `auto:false` widgets, `start`).
- **Five stages**, one scene file each on `40_js_sc0kit.js` (`FOS`: smooth per-step values, labels that hand over at mid-transition, columns on plinths), each with an `ol.sx` step list and no per-step caption; every number from `FOD`:
  - Fig. 2 `stg-mask` (5 steps, `41_js_sc_mask.js`): the first 12 tokens as a 12 x 12 field under causal, bidirectional, prefix 5 and encoder-decoder masks, flows from the keys a marked query may read; step 5 the measured mask swap (`masks.swap`) as columns. Replaces the 2D mask toggle and the swap bars.
  - Fig. 4 `stg-leak` (5, `42_js_sc_leak.js`): the causal wall, the answer flowing in from i+1, attention on i+1 per layer before and after (`masks.leak.attn_next`), the training loss every 25 steps against the honest 2.278, the loss under the causal mask against the unigram 6.01. Replaces the 31-frame curve stepper and the attention bars.
  - Fig. 5 `stg-encdec` (5, `43_js_sc_encdec.js`): encoder, its K/V plate feeding every decoder layer, decoding with a growing self cache, T5 Table 2 as columns (published, as printed in the section's table). New: the section had no visual.
  - Fig. 6 `stg-mtp` (5, `44_js_sc_mtp.js`): trunk and shared head, parallel head, sequential module with Emb(t i+1), draft acceptance and tokens per forward, parameters (`mtpf`, `d.spec`). Replaces the 2D designs toggle.
  - Fig. 7 `stg-diff` (5, `45_js_sc_diff.js`): the 48-token continuation by the causal model and by diffusion at 12 steps in its recorded commit order, grouped into four stretches of forwards (3, 6, 12, 48), then the token positions processed (`d.ar_positions`, `d.diff_positions12`). New.
- **2D kept, in splits**: the hero (Fig. 1, six small multiples, `.s3side`), the objectives (Fig. 3, now an `RD.anim` stepper with list `sx-ob` replacing the mode buttons; the words must stay readable), the fill-in bars, the joint-training chart, the quality bars. The MTP draft replay (70 to 80 forwards) and the diffusion word replay (up to 48 steps) are widgets under the long-replay rule: no autoplay, no step list, opening on their last frame. Full width: section 6, 9, depth, the tables.
- `check_stages.mjs` (new, adapted from Attention variants'): stages play in view, step to the end with one list item per step, stop off screen, never move under reduced motion; the objectives stepper plays, the widgets never do; list numbers against `FOD`. `lab/check_controls.mjs`: the never-autoplay assertion is inverted (objectives plays in view, widgets do not; reduced motion: nothing).
- **Length**: Reading core 6,451 to 7,711 words (28 to 34 min); closed details unchanged (3,111 words, 14 min). The added words are the 31 step-list items that explain the five stages and the objectives stepper; part of them replace script captions that were shown one at a time and not counted (mask, objectives, leak, MTP designs), the rest explain the two new figures. Visuals inline 16 to 17 as the audit counts them. The length is right because each stage carries a mechanism the page owns and its step list is the explanation the figure needs; no unit was cut.
- **Ledger**: 399 units (core 263, depth 101, fat 34, volatile 1), problems 0; seven visual-unit descriptions updated (375, 376, 379, 380, 383, 385, 392), no key changed.

## Rebuilt as lesson 11 (2026-12-22, the 2026-12-16 course)

The page is lesson 11 of the LLM architecture course: **What a model is trained to predict: next token, masked tokens, and more than one token**. The Reading tab is new; the older page is the Advanced tab whole, with its ids (`fo-s0` to `fo-s10`, its stages, widgets and step lists) kept; Further reading keeps every old entry and adds the lesson's own sources.

### Parts
- `10_header.html`: title, Reading time line (`RT_READ`, filled by `build.sh`), tabs Reading, Advanced, Further reading.
- `20_read_a.html` to `20_read_e.html`, `20_read_z.html`: the Reading tab (`div#t-read`). Styles `l11-*` (copied from lesson 4's `l4-*`). Numbers are `@@key@@`, filled by `build.sh` from `lesson11/out/prose.json`.
- `22_js_l11_data.js`: written by `lesson11/make_l11_data.py` (`window.L11D` for the figures, `window.L11P` the prose numbers); `23_js_l11.js`: the lesson's figures (mask cards, bars, curves, the cross-attention diagram, the probe panels).
- `30_tab_adv_a.html` to `30_tab_adv_g.html`, `30_tab_adv_z.html`: the old Reading parts (`20_read_*`), moved with `mv`; `#t-read` became `#t-adv`, headings A0 to A10, an Advanced menu and one intro box added. The old scripts (`22_js_fo_*`, `31`, `33`, `34`, `40`--`45`) now render in `t-adv`.
- `21_js_rd_common.js`, `99_js_tabs.js`: lesson 4's two-tab versions (tab key `fo-tab`).

### Where each old section lives now
| Old section | Now | Later lesson that takes it |
|---|---|---|
| 0 The idea in one screen | A0 | the course's synthesis page (map of families) |
| 1 One block, four masks | A1; the masks by hand are Reading sections 1 to 4 | |
| 2 The objectives | A2; Reading sections 1 to 6 by hand on the toy | |
| 3 The leak, measured | A3; Reading section 1 measures it again on wren (3 runs) | |
| 4 Encoders | A4; Reading section 2 | |
| 5 Encoder-decoder, T5 to T5Gemma 2 | A5; Reading sections 4 and 5 | lesson 13 (newest designs) for T5Gemma 2 |
| 6 Prefix LM and UL2 | A6; Reading section 3 | |
| 7 Multi-token prediction | A7; Reading section 6 | |
| 8 Diffusion language models | A8 only | lesson 13 (newest designs) |
| 9 Choosing | A9; Reading section 5's table and four reasons | the synthesis page |
| 10 Depth | A10 | |

### The runs (`lesson11/`, outputs in `lesson11/out/`, checkpoints outside the repository)
`runs.sh <step>` runs each step on card 1 under the shared lock (`../../src/lesson0/gpu1.sh`): `one`, `train1`, `train2` (wren trained seven ways, 50 million tokens each, seeds 0 to 2), `judge`, `x4a`/`x4b`/`x4c` (encoder-decoder, masked and causal wren at 200 million tokens), `judge4`, `probe`, `t5lr` (the encoder-decoder at two lower learning rates). `toy.py` (CPU, seconds) gives `out/toy.json`, the by-hand numbers.
- `train_wren.py <variant> <seed> [token multiple] [peak lr]`: lesson 2's training loop; variants `clm`, `leak` (no mask), `mlm`, `prefix`, `t5` (encoder-decoder, three blocks each side), `mtp` (DeepSeek-V3's depth-1 module), `clm_eq` (plain, with the module's extra computation as tokens). Writes `out/runs/<tag>_s<seed>.json`.
- `judge.py <variant> <seed>`: the same held-out tasks for every model (second-half loss, fill one hidden token, rescoring, continue a text, the module's guesses). `out/judge/`.
- `probe.py`: linear probes after each block of the causal, masked and untrained wren (three seeds each). `out/probe/`.
- `make_l11_data.py` (run by `build.sh`): every number the Reading tab prints, with the claims it makes asserted.

### What the runs showed (all on wren, three runs of each kind)
- Without the mask, next-token training loss falls to 0.014 and the model scores 11.7 when it must write (worse than a uniform guess, 8.318).
- Fill one hidden token: masked 69%, causal from the left 58%, causal rescoring 32 candidates with both sides 84%. Continue a text: causal 62%, masked 37%.
- Prefix LM: second-half loss 1.941 against the causal wren's 1.785.
- Encoder-decoder with span corruption: did not learn at 50 million tokens (three runs, and six more at peaks of 0.001 and 0.0003); at 200 million, one run of three learned (training loss 1.72; 48% on the first token of a hole in its own format; the others 8% and 14%). Not traced; the page says it is not a fair contestant here. The masked wren at 200 million: 81% on one hidden token. The causal wren at 200 million (`clm_x4`) was run and judged but is not quoted on the page.
- Multi-token prediction: main loss 1.837 against 1.840, within the runs' spread; at equal computation the plain wren reaches 1.783; the module's guess agrees with the main model 79%.
- Probes: the causal wren's next token readable from 20% (before the first block) to 42% (top), rising at every block; every stream keeps its own token (93% to 98%); the exact place drops from 96% to 21% after one block in trained wrens and stays 100% in the untrained one. Voita et al.'s masked-model rebuilding at the top did not appear.

### Length, ledger, checks (2026-12-22)
- Reading: 34 min plus 14 in closed details before (the older page), now 27 min plus 5 in closed asides; the older page is the Advanced tab, 30 min plus 12.
- Ledger: 689 units (core 497, depth 157, fat 34, volatile 1), problems 0. The 304 older Reading units moved to `t-adv` with their keys; 287 units drafted from the new Reading tab (label core, or depth inside a closed aside; key a phrase found once on the page; `note` "lesson 11"). The header's two units ("published results kept apart", "Data as of October 2026") now sit in the Advanced intro.
- `html_utils/term_order.py`: 31 terms, 0 problems (`terms.json`). `html_utils/checkpage.sh`: fail=0. `check_stages.mjs` and `lab/check_controls.mjs` now open the Advanced tab first (the older stages and widgets live there); both pass, the only messages being the AI buddy's index fetch, which a `file://` page cannot do. `html_utils/verify_layout.mjs`: Reading 7 splits, static figures (no stages: each mask is a fixed rule and each result a measured end state).
- Other pages still quote this page's old title and time (34 min, plus 14): the gallery, Mixture of experts, the course root, The transformer from zero and Speculative decoding (`check_stale.py --about`); left to the lead, who owns those pages.

### Review round 1 (2026-12-22): cold read, checker, expert
Every item checked; all applied.
- T5 Table 2 (checked on ar5iv): section 3 now quotes the rows pretrained on next-token prediction (prefix LM 79.68, causal 73.78); the span-corruption rows (83.28, 81.82, 74.70) say so, with the encoder-decoder's 2P parameters at the same computation M, in the main line; Table 4 (BERT-style 82.96, prefix-LM objective 80.69) in the aside. Advanced A5/A6 say which objective the rows used.
- Encoder-decoder tests: judge.py's fill and continue tests put sentinel 0 mid-text in inputs up to 256 tokens, a layout it never trained on (inputs always 231, sentinel 0 the first hole). New `lesson11/t5_layout.py` (CPU, 4 threads, `out/t5_layout/`): the same gaps with 17 tokens before the hole: 50M runs 7%, the 200M run that learned 47% (12% in judge.py's layout), the other two 8% and 10%. The table's cells now read "not in this form"; numbers in an aside; asserts in `make_l11_data.py`.
- "Which objective won for writing, and why" is its own unnumbered section (`#l11-won`, in the menu); the table's columns, the prefix LM's lower fill and missing continue cell, and the four-times causal wren (61% fill, 66% continue against the masked wren's 81% and 45%) are explained in the main line; "Five objectives" fixed.
- Multi-token prediction: the next pass's inputs and the two-token rule spelled out; 79% is agreement on true text, not an acceptance rate; the 33% split (block 14%, M 2%, output layer 17%) in an aside, computed in `make_l11_data.py`. Advanced A7 and A10 point to the wren result.
- Probes: the untrained wren beside each result (token kept 97% untrained: not about training; next token 15% to 13% untrained: the climb is learned); "unreadable" means by this probe; which 58%; the 400/100 text split.
- Masked LM: the 80/10/10 reason tied to the encoder's later use; code draws random tokens from the text ids only and notes BERT picks exactly 15%.
- Smaller: 257-token texts, why the leak scores worse than uniform, the toy skips the division by √d_h, decoder-only tied to the causal wren, Gloeckle's 12% is relative, wren used since lesson 2, rescoring compared on the same 512 texts (60% from the left), the masked wren's logged plateau (5.4 at step 500, 4.98 to 5.22 at step 750), the sentinel guess reworded and moved to an aside with the lower-learning-rate runs, fairness (half the computation) in the main line.
- Length: main line 6,270 to 6,409 words (+139), 28 min; closed asides 1,249 to 1,751 words, 8 min. Ledger 707 units (core 498, depth 174, fat 34, volatile 1), problems 0; term order 0 problems; checkpage fail=0.

### Review round 2 (2026-12-22)
Every item checked; all applied (the checker's "never occurred in training" was the reader's paraphrase: the page already says "almost always").
- The 33% aside: blocks (with attention scores) about five sixths, 83%, output layer 17%, both computed in `make_l11_data.py` (round 1's "three quarters" left out the attention scores).
- "Which objective won": the prefix LM's fill is its continue test and is compared with the causal wren's 58% on the same places; cells read "same as fill" and "not measured" (both tests put the sentinel where it never sat in training); the prefix LM is worse than causal on both its tests; writing compared only between the causal and masked wrens; why encoder-decoders are not used for chat (each new turn is new input: the encoder rereads the conversation and every cross-attention key and value is recomputed).
- Section 6: the draft and check step by step, including a rejected draft. Section 5: what spans buy (shorter targets, cheaper; T5 found it slightly better), the 3.4 against the masked wren's 1.7. "Not a too-high learning rate".
- Smaller: the leak's floor (1.840); 80/10/10 unpacked; "the answer is no longer in the input" reconciled with the unchanged 10%; prefix keys change from the second block up; T5's prefix LM was fine-tuned, our wrens never were; each decoder block's own cross-attention tables; the 4,160 rows (64 spare ids); 6,656,256 accounted (decoder place rows 16,384, four norms 1,024); the word "mask" separated from the masked objective in the opening; "masked wren (no causal mask)"; the T5 gap "about 6 to 7 points (5.90 and 7.12)"; the probe gap left untested, in an aside; "each block adds" marked as not tested.
- Paid for with asides: the masked wren's writing reasons, a shorter trust paragraph, Voita in one sentence, one tempting-wrong-idea (the draft paragraph now says it), shorter recaps.
- Length: main line 6,409 to 6,486 words (+77), 28 min; closed asides 1,751 to 1,859 words, 8 min. Ledger 711 units (core 499, depth 177, fat 34, volatile 1), problems 0; term order 0 problems.

### Review round 3 (2026-12-23)
All items checked and applied.
- "Which objective won": fill and continue are run at different places of different stories (why the causal wren scores 58% and 62%); what each model reads in each test is in an aside; the prefix LM reads the text before the hole as its prefix, so its fill score is its continue score (cell "53% (= fill)"), and "worse on both its tests" now means loss and fill, both measured; the continue test was run only on the causal and masked wrens; the T5 encoder-decoder's win comes with twice the parameters and so does not alone show that reading both ways wins; training reads true tokens, writing its own guesses.
- Section 5: a plain "what went wrong we did not find" in the main line; 3.4 against the uniform 8.318, the masked wren's 1.7 moved to the aside as a rough comparison; why the first hole sits near the start (T5's rule starts with a kept run, 218 kept tokens in 13 runs); T5 Table 7 (83.49 against 83.28) in the sources.
- Section 6: why the module might help; draft and check numbered by token (t+1 to t+4); Gloeckle's parallel heads explained in an aside; the 0.006 spread against section 1's 0.003.
- Section 2 and summary: the 10% left unchanged read themselves; the rule restated with that exception; the left-only guess is made at the place before the gap; ids start at 1 (0 is end-of-text).
- Smaller: ln 4,096 in the main line; prefix keys change from block 2 up, with the reason; T5's prefix LM pretrained as a prefix LM (now in an aside); the decoder's cache lasts one reply; the 6,656,256 counted in an aside, with the four norms named; the probes' 98% (new `lesson11/probe_unseen.py`: 2.0% of the scored tokens never occur in the fitting texts) and 96% (not tested); position fades from linear readability, not necessarily from use.
- Paid for with asides: T5's prefix-LM rows, Gloeckle, Voita's detail, the parameter count, the test details.
- Length: main line 6,486 to 6,511 words (+25), 28 min; closed asides 1,859 to 2,314 words, 10 min. Ledger 722 units (core 497, depth 190, fat 34, volatile 1), problems 0; term order 0 problems.

### Review round 4 (2026-12-23)
All items checked and applied.
- Expert errors (both in asides): the causal wren scores higher on the continue test because its 64 stories happen to be easier, not its places (new `lesson11/story_check.py`: 62% at either place range on those stories, 56% over all 2,048); Gloeckle's heads are extra transformer blocks on a shared trunk, through the shared output layer.
- Summary matches section 2: the unchanged 10% let the vectors at real tokens learn to predict; the random 10% keep the model from trusting every input (BERT section 3.1).
- Section 6: the draft and check as a two-pass table on the toy; exactness holds when the main model takes its first choice, a probability rule otherwise.
- "Which objective won": the prefix LM's continue cell reads "not run separately"; the 58% against 62% explained where they first meet (section 2); 83.28 labelled as T5's baseline denoising objective (corrupted tokens chosen one by one, each run replaced by a sentinel; Tables 2, 4 and 7 share it); BigScience moved to an aside.
- Section 5: 3.4 against 8.318 and the masked wren's 1.7 (rough), and own-format scores in the main line (7% at 50M; 48% against 8% and 14% at 200M); the first hole about 17 tokens in, 64 or more in 1.4% of texts (new `lesson11/first_hole.py`).
- Smaller: "happened to spread more"; "the causal mask can tell ..., not tested"; the 10% forward reference; 4,096 text tokens and 64 spare rows said once in section 1; T5 and DeepSeek-V3 introduced in a clause; the 0.3 weight and ModernBERT's 30%; every decoder block reads the encoder's final output, as in T5; a token alone hints at its successor (20% trained, 15% untrained).
- Length: main line 6,511 to 6,539 words (+28), 28 min; closed asides 2,314 to 2,384 words, 10 min. Ledger 716 units (core 490, depth 191, fat 34, volatile 1), problems 0; term order 0 problems; `make_l11_data.py` asserts pass.

### Review round 5 (2026-12-23)
All items checked and applied.
- Expert error: section 3's and "Which objective won"'s sources now call T5's 83.28 / 81.82 / 74.70 rows "T5's baseline denoising objective" (tokens corrupted one by one, each run replaced by a sentinel; section 3.1.4); Advanced A5 and A6 keep "span corruption", T5's own name for it.
- Section 6: three plain sentences walk one pass before the table; named tokens ("yard") instead of t; "Main output"; the disagree row's next draft is "one more step of the module alone".
- "Which objective won": which models each test compares; the prefix LM's continue test "not run separately" in both the text and the table; why "cannot be asked"; the causal decoder fed input and target as one sequence; twice the parameters at the same computation because each token passes through one stack; the closing condition kept.
- Smaller: "its own format" defined where 7% first appears; 257 tokens and 256 targets in section 1's sources, "256 places" in the table; BERT's exception in section 3's recap; why every decoder block reads the encoder's final output and why 64 decoder place rows; "may simply have happened to spread more".
- Paid for with asides: cross-attention's tempting wrong idea, how far to trust a probe.
- Length: main line 6,539 to 6,551 words (+12), 28 min; closed asides 2,384 to 2,521 words, 11 min. Ledger 721 units (core 489, depth 197, fat 34, volatile 1), problems 0; term order 0 problems; `make_l11_data.py` asserts pass.

### Final polish (2026-12-23)
All listed items checked and applied; nothing else changed.
- "Which objective won": three one-line tests (what each asks, on which stories and places, which wrens); the masked wren's loss cell now "not measured" (it would need all later tokens hidden at every place, a way of reading it was never trained on), resolving "cannot be asked" against its 37% continue score; the second-half loss is lower than 1.840 because later places have more context; GLUE defined in a clause; T5's baseline objective told apart from section 5's spans (a close variant).
- Section 5: the measured paragraph ends with its takeaway (our setup at wren's size, not span corruption itself); the decoder starts from the end-of-text token.
- Section 2: copying does not win on the unchanged 10%; "rerankers" dropped. Section 3: a new turn can go after the prefix, read one way only. Section 4: six blocks in all, like wren. Section 6: where the saving comes from; TPS defined. Section 7: a likely reason the probe reads worse than the output layer; "points of own-token accuracy". Opening: how the fill-in wren is asked to continue; the PyTorch outcome matches the code given (sections 1, 2, 4 and 6).
- Paid for with asides: the four-times-tokens result, Voita's detail, the summary's word list, a shorter "In an LLM" box.
- Length: main line 6,551 to 6,550 words (-1), 28 min; closed asides 2,521 to 2,662 words, 12 min. Ledger 722 units (core 487, depth 200, fat 34, volatile 1), problems 0; term order 0 problems; `make_l11_data.py` asserts pass.
