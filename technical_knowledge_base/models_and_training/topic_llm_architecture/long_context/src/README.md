# Source of "Long context: KV cache growth and compression, local and global attention, effective context"

Child page 7 of Topic: llm-architecture (prefix `lc`, storage key `lc-tab`). Built 2026-10-18 on an Apple M1 Pro; rebuilt
2026-10-23 as the pilot of the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`).

## Rebuilt as lesson 7 (2026-12-22, the LLM architecture course)
The page is now lesson 7 of the course, "Long context: what breaks past the trained length, and what fixes it" (title
for the lead to confirm; `01_head.html`'s `<title>` and `pages.json` are left to the lead). The Reading tab is new
(`20_read_a` styles, `20_read_b` opening and section 1, `20_read_c` section 2, `20_read_d` sections 3 and 4, `20_read_e`
section 5, `20_read_f` sections 6 and 7, `20_read_g` summary, `20_read_z`; figures `23_js_l7.js` from `22_js_l7_data.js`,
written by `lesson7/make_l7_data.py`, with the training course's `world_draw.js`). Plan: `lesson_plan.md`; terms in order:
`terms.json`. Numbers in the prose are `@@key@@` filled by `build.sh` from `lesson7/out/prose.json` (the build fails on a
missing key unless `L7_DRAFT=1`).

**The older page, whole, is the Advanced tab** (`t-adv`, parts `30_tab_adv_a` to `30_tab_adv_h`, `30_tab_adv_z`; old
`20_read_b`, `b2`, `b3`, `d`, `e`, `f`, `g` moved there unchanged except headings A1 to A9 and `#t-adv` in the styles).
Every old id (`lc-s0` to `lc-s9`, `lc-more`, `stg-*`) is kept; `99_js_tabs.js` opens the tab holding a linked id.
| Old section | Now | Which lesson should take it |
|---|---|---|
| 1 One token's cost (`lc-s0`, `lc-s1`) | A1 | inference lesson 1 owns the cache; this tab keeps the per-model sizes and the calculator |
| 2 Decode and prefill (`lc-s2`) | A2 | inference course (decode bandwidth) |
| 3 Smaller entries (`lc-s3`) | A3 | lesson 6 (shared keys and values, latent); quantised cache: inference course |
| 4 Eviction (`lc-s4`) | A4 | inference course (cache management) or a later lesson on compression |
| 5 Local and global layers (`lc-s5`, `lc-lg`) | A5 | this lesson, section 5 (summary); layouts stay here |
| 6 Long prompts, compute (`lc-s6`) | A6 | inference course (chunked prefill, context parallelism) |
| 7 Position wall (`lc-s7`) | A7 | this lesson, sections 1, 3, 4 (retold on wren) |
| 8 Effective context (`lc-s8`) | A8 | this lesson, section 6 |
| 9 Designing for a budget (`lc-s9`, `lc-dz`) | A9 | the course's synthesis page |
Fixed-size memory models (state-space, linear attention), mentioned in the old page's further reading: lesson 9.

**Runs** (card 0 under the shared lock, `lesson7/gpu0.sh`; logs and weights outside the repo): `lesson7/runs.sh`.
- `train_wren.py rope|win64 <seed>`: wren with RoPE or a window of 64, seeds 0 to 2 (32 s and 61 s a run);
  `cont <from> <seed> 1024|256 none|linear|yarn`: 300 more steps (about 4 s). Outputs `lesson7/out/runs/`.
- `wren_past.py`: loss by place at 2,048 tokens under each rule, and the copy test (`out/wren_past.json`).
- `guest_past.py past|time`: the guest at 65,536 tokens of six Gutenberg novels under four rules; forward times
  (`out/guest_past.json`, `out/guest_time.json`). The books are downloaded to the data folder, not committed.
- `guest_needle.py heads|length`: retrieval heads ranked and switched off beside random draws; needles by length
  (`out/guest_heads.json`, `out/guest_length.json`).
- `cost.py`, `hand.py`: counts by formula and the hand-worked angles.
- `browser_checks.sh`: the page's browser checks in one hold. `check_stages.mjs` now opens the Advanced tab first.
Every claim of a difference was checked against the spread between seeds (wren) or across the 12 windows (guest).

## Build
`sh build.sh` writes `../index.html` from `parts/` (the root's build; the root's `window.CC` is no longer included).
Data parts are written by scripts, never by hand: `kv_calc/make_kv_data.py` (calculator presets, published checks,
Reading-figure data), `make_page_data.py` (runs and prose facts, `facts.json`), and the run outputs below.

## Tabs and parts
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `02_split.html` (template), `20_read_a` (styles), `20_read_b`, `b2`, `b3` (top, sections 1 to 3), `20_read_d` to `20_read_g`, `20_read_z`; `22_js_rd_0facts.js` (LCF), `22_js_rd_1fill.js`, `23_js_rd_anim.js` (design stepper, RD.anim with list `sx-dz`), `24_js_rd_vis.js` (FLOPs share, key channels, Gemma layer strip), `25_js_s3.js` (renderer v2, template), `32_js_ev_*` (quality chart, survival table), `33_js_ef_*` (position table, distance slider, pass-key grid), `40_js_sc0kit.js` and the scenes `41_js_sc_hero.js`, `42_js_sc_pd.js`, `43_js_sc_ev.js`, `44_js_sc_past.js` | core idea, hero stage, nine sections, depth blocks |
| KV-cache calculator `t-kv` | `34_tab_kv_a.html`, `34_tab_kv_c.html` (static tables, written by the script), `19_js_kc_0data.js` (KCD), `19_js_kc_1core.js` (engine, `window.KC`), `34_js_kc_2ui.js` | 48 presets, context slider, design as the variable |
| Further reading `t-more` | `39_tab_more.html` | |
`30_js_lc_0core.js` holds `window.LC` (helpers and a tab-aware copy of the step controller).

## What changed on 2026-10-23, and why
- **Ownership.** This page is now the sole owner of KV-cache sizing in the knowledge base. The Memory wall tab was
  replaced by one **KV-cache calculator**: 23 presets from the root's real configs (equal to the root calc.py byte for byte
  at 4K, 32K and 128K, asserted in `make_kv_data.py`) plus 22 copied with sources from the DeepSeek, Qwen, Mistral, GLM,
  vision-language, gallery and Memory technology pages; one context slider (1K to 1M); the attention design as the variable
  (as released, MHA, GQA-8, MQA, MLA 512 + 64, window 4,096, 5:1 at 1,024, 3 linear : 1 attention); dtype, state dtype,
  eviction share and hardware in a closed row; outputs per token, per sequence, read per decoded token, the context where
  cache equals weights, sequences that fit and the batch-1 decode ceiling; every preset at the same context below; twelve
  published figures recomputed in a static table (independently, by construction, or "does not reproduce" with the reason).
  `kv_calc/check_kv.mjs` checks the page's engine against `kv_calc/out/recompute.json` (225 values, 0 differences).
- **Visuals inline.** The Reading tab had 1 inline visual for 4,631 words; it now has 10: a hero (one Llama 3.1 8B request's
  memory against context, to scale, with the MHA counterfactual), one token's entry per design to scale, attention's share
  of FLOPs, key/value outlier channels (all 90 SmolLM2 caches), the eviction kept-map stepper and the quality-against-memory
  chart (moved from the Eviction lab), a Gemma 3 27B layer strip with a context slider, the position-wall chart, the distance
  slider and the pass-key grid (moved from the Effective context lab), and the design stepper. The two lab tabs were folded
  into Reading: their visuals now sit beside the claims they prove; protocols, per-head tables and code went into closed blocks.
- **Never autoplay.** `21_js_rd_common.js` is the template's; `30_js_lc_0core.js` lost its play-on-first-view. Checked under
  normal and reduced motion: both steppers stay on step 0.
- **Accounting conventions made explicit** (closed block in section 1): windows credited or not, DSA indexer keys counted or
  not, DeepSeek-V4's FP8/FP4 layout against bf16, state in FP32 or 16-bit, 1M as 1,048,576 or 1,000,000. These are why the
  pages disagreed (V3.2 68.6 against 83.9 KiB; V4-Pro 4,939.5 bytes against 9.7 KiB).
- **New reconciliations** (derived, formulas on the page): DeepSeek-V2's "93.3%" reproduces only with its 6-bit cache (82.2%
  in bf16); V4's "10%" and "7%" of V3.2 are consistent with V3.2's FP8 cache of 48,068 bytes (10.3% and 7.3%); Gemma 3's
  "60%" to "less than 15%" does not reproduce at 27B in bf16 (31% and 5.8%, the same fivefold cut).
- **Deleted as fat**: wind-ups, section headings, "The problem." lead-ins, the four-walls box (the sections carry it), the
  common-mistakes list (each mistake now sits in the section that shows it) and seven interview answers that restated the core.
  Three design questions stayed, closed.

## Length judgement
| | Before (2026-10-18) | After |
|---|---|---|
| Reading core | 4,631 words, 20 min | 4,954 words, 22 min |
| Reading in closed blocks | 721 words, 3 min | 3,030 words, 13 min |
| Other tabs (core) | Memory wall 821, Eviction lab 1,507, Effective context lab 1,169, Further reading 665: 18 min | Calculator 714 (3 min), Further reading 753 (3 min) |
| Visuals inline in Reading | 1 | 10 |
(audit_pages.mjs, 230 words per minute; script-written captions and predict answers count.)

The core reading of the whole subject fell from about 38 minutes (Reading plus the three lab tabs, which the old Reading
kept sending the reader to) to 22, with every lab visual now inline. Reading itself grew by 2 minutes because it absorbed
the labs' explanations; it also absorbed KV-cache sizing from eight pages (55 units). The length is right because the ledger
is almost all core (234 core against 64 depth units), the subject has four distinct walls (memory, compute, position, use)
that each need their mechanism and their evidence, and each section is now a claim, its figure and its numbers. What could
still go: the levers table at the top (it is the one-screen map, kept) and the predict answers (they count although hidden).

## Ledger
`src/ledger.json`: 383 units (328 from the page as built on 2026-10-18, 55 absorbed): core 234, depth 64, fat 85, problems 0
(`python3 html_utils/ledger.py check`). Absorbed units carry `tab` = `absorbed:<source page> <source tab>`.

## Runs (scripts here, outputs in `*/out/`, everything the page needs is in the repo)
| Script | Runs on | Output |
|---|---|---|
| `kv_calc/make_kv_data.py` | Python, the root's `src/calc/calc.py` and `src/data/configs` (read-only), a second | `parts/19_js_kc_0data.js`, `parts/34_tab_kv_c.html`, `kv_calc/out/recompute.json` |
| `kv_calc/check_kv.mjs` | node | JS engine equals the Python recompute |
| `kv/smol.py` | library: SmolLM2-135M attention by hand | |
| `kv/run_kv.py check / evict / map` | CPU, 4 threads | `kv/out/check.json`, `evict.json` (about 10 min), `map.json` (about 40 min) |
| `kv/key_channels.py` | CPU | `kv/out/key_channels.json` |
| `past/past_len.py`, `past/finetune_long.py` | CPU; MPS | `past/out/` |
| `wall/check_wall.mjs` | historical: wrote `wall/out/examples.json` from the old Memory wall (the design stepper's numbers) | |
| `check_controls.mjs`, `check_data.py`, `shot_el.mjs`, `reading_time.py` | checks | |

## For the Positional Encodings child
`past/out/past.json` and `kv/out/map.json` are reusable as is.

2026-10-26 (final follow-up sweep): the effective-context paragraph names Liu et al.'s lost-in-the-middle U (owned by Long-context and multimodal benchmarks, linked there); the Proactive memory agent paper page sends readers here for it. MiniMax presets for the calculator were proposed and not added.

## 2026-10-26 additions
KV-cache calculator: three MiniMax presets (Text-01, M2, M3) added in kv_calc/make_kv_data.py from the config.json files the MiniMax page saved (Hugging Face revisions a7351bf2be, 757303d492, f0e1c1e04d): Text-01 10 softmax layers of 80 (40 KiB per token) plus 70 lightning layers of 64 x 128 x 128 state (140 MiB in BF16); M2 62 layers GQA 48/8 (248 KiB); M3 60 layers GQA 64/4 (120 KiB) plus one 128-number index key in each of 57 MSA layers (14.25 KiB, BF16 assumed as on the MiniMax page). 48 presets; check_kv 0 differences, check_controls clean on t-kv.

## 2026-11-09: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `05z_errbox.js.html`, `99_js_tabs.js` (key `lc-tab`); `build.sh` is the template's (its em-dash test written as bytes). `30_js_lc_0core.js` lost its own never-autoplay step controller (nothing uses it now).
- **Four stages** on `40_js_sc0kit.js`, each with an `ol.sx` step list and no per-step caption, all numbers from the page's data:
  - Fig. 1 `stg-hero` (5 steps): one Llama 3.1 8B request's cache as a block along the context axis, the weights behind it at the same cross-section (122,532 tokens long), one 80 GB GPU column; three requests fill it; the MHA counterfactual runs out at 109,748 tokens. From the KC engine. Replaces the 2D hero chart; section 1's concrete paragraph moved into its steps.
  - Fig. 2 `stg-pd` (5): prefill's causal triangle against the per-token weight bars, a decode row reading every key, rows growing, four sequences sharing one weight read. 12 tokens illustrative; shares from `KCD.vis.flops8b`. New.
  - Fig. 3 `stg-ev` (8, two budgets): SmolLM2-135M's kept share per layer and 128-token column for each policy on one prompt, evicted entries lifting out, the needle plate and the answer (from `EVD.maps`, `EVD.feat`). Replaces the 2D map stepper; its per-step captions are now the step list, and a line under it gives the step's results over all 30 prompts.
  - Fig. 4 `stg-past` (6): the tiny GPT's loss by position, one row per run, trained-length plates (from `EFD.past`). Replaces the 2D line chart with run toggles; its numbers are in the steps, the full table stays closed.
- **Removed, owned elsewhere**: the one-token entry squares per design (Attention variants Fig. 1 draws each design's entry per token; this page links it).
- **2D kept, now in splits**: FLOPs share, key channels, quality against memory, Gemma 3 layer strip, distance histogram, pass-key grid, the design stepper (RD.anim, list `sx-dz`, captions moved into the list). The calculator tab is two splits (notes left, calculator and all-presets bars right). Full width: You need, terms, levers table, section 1's rule and tables, section 6, Depth.
- `check_stages.mjs` (new): stages play in view, step to the end with one list item per step (both eviction budgets), stop off screen, never move under reduced motion; the design stepper plays in view; list numbers against KC, KCD, EVD, EFD and LCF.
- Fixed on the way: the "You need" line quoted 38 and 28 minutes (Attention variants' times, written there by `check_times.py --fix`), removed; the calculator lead said 45 models, it has 48.
- **Length**: Reading core 5,152 to 6,284 words (22 to 27 min, `audit_pages.mjs`); closed details unchanged (3,064 words, 13 min); calculator 3 min. The added words are the 32 step-list items that explain the four stages and the design stepper; about 450 of them were script captions before (the eviction and design steppers, shown one at a time and not counted), the rest replace section 1's concrete paragraph and explain the new figures. The length is right for the same reason as on 2026-10-23 (four walls, each with its mechanism and evidence), now with every figure explained step by step beside it. Visuals inline: 10 as the audit counts them (4 stages and 6 2D figures; the entry squares and two 2D charts went).
- **Ledger**: 386 units (core 236, depth 65, fat 85), problems 0; four keys moved with their text (49, 240, 241, 242).

## Review round 1 (2026-12-22)
Cold read, checker and expert review of text_v1. Applied: s1 now shows the mechanism on wren's heads (`lesson7/head_scores.py`,
CPU: the previous-token head drops from 0.38 to 0.44 of its weight to under 0.01 past 1,024 places, and 88 to 89% of all heads'
weight goes past distance 255, about an even spread; wren trained at 1,024 keeps its pattern at twice its length) and says why
some models break less (not the angles alone; cause not tested); the config length is a declared length (s1, s6); places
counted from 0 throughout; s3 table pair 15 at 0.0455, NTK-aware holds to about 800 places (bands of 64, pairs leave from
673, 773, 1,020), NTK spelled out, formulas and code in a closed aside with renamed variables; s4 gives YaRN's ramp over
pair index (the authors' and Hugging Face's code) and notes the paper's Eq. 11 in turns (pair 4 by 4.72, pair 6 by 7.51), the temperature
on queries and keys, the near cost untested, training at length qualified (equal inside; new wall for the trained rules),
"In a model you read" no longer says a YaRN entry means no long training (DeepSeek-V3), Qwen2.5's 131,072 is the series';
s6 loss rise 0.04 over 32,768 to 49,151, misses described exactly, RULER's half is over all 13 tasks; s7 query heads, no
six-digit wrong answers, tested only at about 2,048 tokens; units in MiB; lesson 5 for 1.840; A5's static fallback holds the
result (it was filled at run time already). Main line 6,792 -> 6,882 words (+90); detail moved to closed asides (1,251 -> 1,923).

## Review round 2 (2026-12-22)
Cold read and expert review of text_v2. `lesson7/head_scores.py` now also reads the interpolation and YaRN runs trained at
1,024 (with their rule): past 1,023 they put 45 to 51% of their weight on untrained distances and their previous-token head
keeps 0.05 to 0.13, against 22 to 24% and 0.23 to 0.34 for plain RoPE; s4 explains the new wall with this (likely reason
not tested) and says what to do in practice (a rule to read past the trained length, training to make a length work).
Also: the config's length is a declared length; the trained wren's far weight is more than an even spread (outbids, not
spreads); s1's argument for why some models break less moved to s4; s3 says radians, NTK-aware's s to the power i/15, and
the squeezed near angles; YaRN's 32 turns named as its chosen threshold; s stays 4 at 2,048; s5 window off-by-one, the copy
test's 8.3-nat uniform baseline, the DSA pointer to Advanced A5; s6 YaRN four-needle numbers and how the far misses differ
from lost in the middle; s7 one digit per token and query heads defined. Main line 6,889 -> 6,943 words (+54).

## Review round 3 (2026-12-22)
Cold read, checker and expert review of text_v3 (expert: no errors). s1 says what "seen" means for an angle (a place on a
circle: a pair that went round once has seen every angle alone; what is new is an unreached place for a slow pair and new
combinations across pairs), gives the frequency formula, scopes the 88 to 89%, shows the guest's far rise against its 0.1
wobble (far part costs more in 11 of 12 stretches; 0.04 over 32,768 to 49,151), and compares wren trained at 1,024 exactly.
s3 follows it (turns beside raw angles; pair 8 under NTK-aware off its trained range from 773 until it wraps at about 1,900;
s to the power i/15), and YaRN's 32 is named as the paper's tuned value. s2 says decoding is paced by reading the cache and
is square in total, and shows the 7.2 (weights 4 times, attention 16 times). New run, `lesson7/rescale8.py` (CPU): the models
trained at 1,024 with a rule at s = 4, read at s = 8, lose their wall; YaRN so read gives 1.52 past 1,024 against plain RoPE's
1.62 on the same 32 windows, at the same near cost, so s4 now closes with what the rule adds once you train. s5 copy-test
detail and its 8.3-nat baseline in the aside; s6 leads with the 11 misses and the one far needle found, YaRN's 23 against 25 at
32,768; s7 "median head". Main line 6,943 -> 7,009 words (+66); asides 1,944 -> 2,211.

## Review round 4 (2026-12-22)
Cold read, checker and expert review of text_v4. Expert error fixed: the guest's far part costs more in 11 of 12 stretches
only for the last 8,192 places (7 of 12 over 32,768 to 49,151). `lesson7/rescale8.py` now runs on the table's 128 windows,
three seeds: interpolation and YaRN trained at s = 4 and read at s = 8 join the post-training table (YaRN 1.77 past 1,024,
1.80 near), with the expert's fairer control in the aside (plain RoPE trained at 1,024 read with YaRN or NTK-aware at s = 2:
1.80 to 1.84). s1 gives a concrete never-together combination (pairs 4 and 6 at distance 2,047); YaRN's ramp ends are named
by turns; baselines beside the head shares, the copy test (uniform 8.3, cause marked untested) and ordinary-text loss; s2's
pace is reading the weights and the cache. The checker's "one head, not the heads" concerned the reader's explanation, not
the text, which already names one head. Main line 7,006 -> 7,072 words (+66).

## Review round 5 (2026-12-22)
Cold read, checker and expert review of text_v5 (expert: no errors). s4: s is said to count from the length the angles
were first learned at; the post-training table is split into "read at the trained factor" and "read with the factor raised
to the length read", each row labelled by trained length, rule and s, with the fairer control (plain RoPE trained at 1,024
read with YaRN or NTK-aware at s = 2) as rows; plain RoPE's lack of a wall stated, its cause untested; the heads detail and
the guest's interpolation comparison moved to the aside; the expert's 512 to 1,023 comparison added. s1: angles modulo 2 pi,
lesson 5's middle and slowest pairs, and the guest's reason corrected (trained on longer texts, 20 of its 32 pairs completed a
turn against wren's 7 of 16; its slower base works the other way, so it is no longer given). s2: the unit of 86,016 and why
fetching paces decoding. s3: why NTK-aware slows fast pairs least, and what a wrapped pair has seen. s5: both models' copy
losses against the 8.3 baseline; the sparse scorer still scores every token, cheaply. s6, s7 wording. Already in place, so
not changed: s6's far-needle result was already marked one-needle. Main line 7,072 -> 7,113 words (+41).

## Final polish (2026-12-22)
After six review rounds (cold read s4 at 2). s4 now carries one argument: s counts from the angles a model has seen (YaRN
trained at s = 4 has seen 256 places' angles, so 2,048 is s = 8; plain RoPE trained at 1,024, s = 2); its main table keeps four
rows (plain RoPE and YaRN at the trained factor; YaRN at s = 8 and plain RoPE read with YaRN at s = 2), one sentence per
block; the full table, interpolation, the control at 256, NTK-aware at s = 2, the guest under YaRN and interpolation,
production and "In a model you read" moved to a closed aside. s4's recap corrected (YaRN beats both plain rules far out,
gives up a little to NTK-aware near). Summary row for YaRN fixed (1.77 read at s = 8; the 1.72 quoted was plain RoPE's). s3:
NTK-aware as one rule and reason in the main line; the base formula, 8^(32/30) and bracketed exponents in the aside; the
hedge kept visible. s1: 0.04 against places 0 to 32,767, within the spread; "lesson 5's speeds". s5: copy gains with run
ranges (0.51 to 0.55, 0.18 to 0.26), the sparse scorer's square with a smaller constant, the DeepSeek pointer to its report.
s6: RULER's threshold (Llama-2-7B at 4K); lost in the middle in its own sentence. s7: limits in the trust paragraph.
Not changed: s2's reason for the fetching pace was already in place. Main line 7,113 -> 6,806 words (-307).
