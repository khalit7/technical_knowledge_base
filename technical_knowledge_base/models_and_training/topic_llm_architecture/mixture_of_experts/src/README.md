# Mixture of experts: page source

`sh build.sh` writes `../index.html`, the whole Notion page "Mixture of experts: routers, load balancing, fine-grained and
shared experts, expert parallelism" (https://app.notion.com/p/3fd5c17b0d0d81fda06bf955af7c2b58), a child of Topic:
llm-architecture. Built 2026-10-18 with the explainer-page skill (`page-kinds/topic-child.md`); floor: the Topic: llms
"Deeper: inside an MoE" tab (`topic_llms/src/parts/35_*`).

## Tabs (since the 2026-10-23 rebuild)
| Tab | id | What |
|---|---|---|
| Reading | `t-read` | top (core sentence, hero, you need, new terms, the design-choices table closed, measured box), 1 total and active (to-scale card, dense-twin stepper), 2 the router (8-token stepper, softmax/sigmoid widget, gradient check, group limits, drill; code, routing styles and what routes where closed), 3 collapse and balancing (collapse animation, aux loss, bias, scope, z-loss, drill; held-out loads, heat map, curves and transformers checks closed), 4 capacity and drops, 5 fine-grained and shared (static figure), 6 measured dense vs MoE, 7 expert parallelism (four-rank stepper), 8 serving (experts-touched slider), 9 configs (table and totals closed), design questions closed |
| Dense vs MoE calculator | `t-calc` | `window.CC` (the root's Config calculator core, injected unchanged by build.sh) on 20 configs |
| Further reading | `t-more` | |

Parts: `02_split.html` (template), `20_read_a` to `20_read_h`, `20_read_z`; JS `21_js_rd_common.js` and `99_js_tabs.js` (skill templates, storage key `mx-tab`), `22_js_mx_0data.js`, `23_js_mx_core.js`, `24_js_mx_read.js`, `25_js_rd_route.js` (was the Router tab), `26_js_rd_load.js` (was the Expert load tab), `27_js_rd_new.js` (hero, twin stepper, fine-grained figure, EP stepper, decode slider), `33_*` (calculator). `retired/` keeps the pre-rebuild Reading and tab parts.

## How it is built
- `build.sh`: `make_page_data.py` (data part `parts/22_js_mx_0data.js` and `page_text.json` from the recorded outputs in
  `src/`, never from scratch), concatenates parts, injects the root's `33_js_cc_1core.js`, expands `{{text|link}}`, then
  `fill.py` resolves `[[...]]` placeholders in the HTML: `[[ref:key]]` file:line from `code/out/code_refs.json`,
  `[[snip:key]]` code excerpts with their real line numbers, `[[f:key|fmt]]` facts and `[[name]]` text blocks from
  `page_text.json` (written by `page_text.py`). Every measured number in prose therefore comes from the data.
- Runs: `runs/queue.sh` with `runs/runs.txt` (one run per bench-lock hold, MPS cap, `nice`), logs copied into
  `runs/logs/` by `runs/collect.py`. MoE presets train through `runs/fast_moe.py`: the root's `train.py` unchanged with
  `tiny_gpt.MoE.forward` replaced by a batched forward that is the same arithmetic (`runs/check_fast.py`: same choices,
  drops, bias updates and gradients, logits within 2e-6, and the same parameters left without gradient). Reason: the
  per-expert Python loop calls `nonzero()` per expert per layer, each a GPU sync on MPS; the first moe8top2 run had
  not reached step 125 after 5 minutes (killed; `mx_probe_loop` against `mx_probe_fast` measures the two).
- Analyses (CPU, inference only): `analysis/analyse.py` (held-out loss and loads on the train script's 20 fixed
  validation batches, router outputs on the running sequence, capacity-factor and batch-size sweeps, top-k at inference,
  masking the top expert, the shared expert off, expert-to-token tables; it re-implements `MoE.forward` with these
  interventions and checks the plain case equals the original exactly), `code/grad_check.py`, `code/hf_aux_check.py`,
  `code/hf_checks.py`, `ep/ep_alltoall.py` (four gloo processes), `inputs/moe_configs.py` (router fields of the root
  map's configs), `analysis/router_8tok.py` (the root's 8-token file: `analysis/out/router_probs_8tok.json`, moe8top2, block 2, chosen as the layer with the most distinct first choices among tokens 1 to 8).
- `finish.sh` runs all of the above after the GPU queue and builds.
- Reading time is measured with `html_utils/audit_pages.mjs` and written into `parts/10_header.html` by hand.
- Checks: `check_controls.mjs` (every control, 390 px dark, 920 px light, reduced motion), `check_data.py` (the page
  embeds exactly the recorded data; prose numbers match), the repo's `html_utils/checkpage.sh`.

## Departures from the child-page shape, and why
- The Reading tab holds the measured comparison (section 6) rather than a separate runs tab: the runs are few and each
  belongs to the mechanism it measures (collapse in 3, drops in 4, shared experts in 5).
- The network side of expert parallelism (all-to-all algorithms, NVLink and InfiniBand, layouts) is linked, not
  repeated: Interconnects and scaling and Distributed Training own it. This page keeps what the MoE design controls
  (dispatch shapes, k and d, group-limited routing, imbalance) and runs a real expert-parallel layer.
- Training uses an equivalent batched MoE forward (above), stated on the page; the tiny GPT's own code is what is quoted
  because it defines the arithmetic.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence and a static hero drawn from recorded data (token "Once", layer 1 of moe8top2: 8 scores, 2 experts, gates 0.82 and 0.18, stored against computed); "You need"; eight new terms. The design-choices table is a closed reference block.
- **Lab tabs folded into Reading.** The Router tab's 8-token stepper is now section 2's process visual; the Expert load tab's before/after animation is section 3's (the change over training is the point); their heat map, curves, coloured sequence and expert-to-token table are closed depth. Both tabs are gone; the calculator stays as a tool used across sections 1, 5, 7 and 8.
- **Absorbed from the root**: the Config calculator's dense-twin stepper (section 1, rewritten on this page's configs and `window.CC`) and the capacity rounding note (1.25 x 8 x 2 / 8 = 2.5, rounded up to 3 by `math.ceil`, under the router stepper). The root can now drop its `33_js_cc_3moe.js` and link here (it did on 2026-10-23; in git history).
- **New visuals** where a mechanism had none: the fine-grained/shared figure (section 5), the four-rank expert-parallel stepper from the recorded send matrix (section 7, replacing a five-item list; code and output closed), the experts-touched slider (section 8, defaults on DeepSeek-V3 at B = 32: 163 of 256).
- **No autoplay**: template `21_js_rd_common.js`; `check_controls.mjs` now scrolls every animation into view and fails if any plays or leaves step 0 before an action (normal and reduced motion).
- **Depth closed, not deleted**: routing styles and lineage, code and the three top-k softmax forms, the sigmoid evidence, the bias and global-batch evidence, device-level losses, the transformers checks, capacity quotes, latent experts, run protocol, EP code, the config table and the two totals rebuilt.
- **Deleted as fat**: headings and wind-ups, the Mistakes list (each mistake now sits in the section or closed block that shows it), eight interview answers that restated sections (the two design questions and the sigmoid-plus-bias point stay, closed), pointers to removed tabs.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 9,472 words, 41 min | 6,493 words, 28 min |
| Reading, closed details | 1,151 words, 5 min | 4,616 words, 20 min |
| Other tabs, core | Router 731, Expert load 254, calculator 580, Further reading 926: 11 min | calculator 580 (3 min), Further reading 879 (4 min) |
| Visuals drawn in Reading | 4 (plus 6 in the lab tabs) | 12 |

Why 28 minutes is right: the page owns six mechanisms (total against active, routing, balancing, capacity, granularity and sharing, expert parallelism) plus serving cost, and each needs its numbers, its picture and its formula; the ledger's core units are those. About a fifth of the core is captions, predict prompts and the recorded measurements beside the visuals. The core of the whole subject fell from about 48 minutes (Reading plus the two lab tabs it sent the reader to) to 31 including the calculator; closed time grew because evidence, quotes and checks moved there rather than being cut.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
386 units: core 243, depth 90, fat 53, owned 0, volatile 0. 376 drafted by `ledger.py init` from the page as built before the rebuild; keys found by script (a phrase of at least five words, else a number) and the residue labelled by hand; 10 added by hand for script-rendered visuals and tables and for the two units absorbed from the root (section "absorbed:..."). Fat units carry a `note`.

2026-10-26 (final follow-up sweep): the global-batch evidence block adds Qiu et al.'s under 3% extra latency and links the Qwen page's micro-batch against global-batch toy.

## 2026-11-09: split layout, seven 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `05z_errbox.js.html`, `99_js_tabs.js` (key `mx-tab`). `build.sh` keeps its own data step, root calculator injection and `fill.py`, and now adds `02_split.html` after `01_head.html`, lists parts in C-locale order and writes the em-dash test as bytes. The page's `.an-ctl` rules exclude the stage bar (`:not(.stg-bar)`), which they had wrapped on phones.
- **Seven stages**, one scene file each on `40_js_sc0kit.js` (`MXS`: the page's expert colours, label hand-over at mid-transition, the recorded router outputs of tokens 1 to n). Every number comes from `window.MXD`; each stage has an `ol.sx` list and no per-step caption:
  - Fig. 1 `stg-hero` (5 steps, `41_js_sc_hero.js`): "Once", layer 1, moe8top2: router plate, softmax bars, top 2, flows to the experts and back weighted by the gates, stored against computed. Replaces the static SVG hero.
  - Fig. 2 `stg-scale` (5, `42_js_sc_scale.js`): blocks with footprint proportional to weights for the three presets, stored and per-token columns, whole-model totals from `param_groups()`, a DeepSeek-V3 layer (its 8 lit experts illustrative). Replaces the "drawn to scale" card.
  - Fig. 3 `stg-rt` (6, `43_js_sc_route.js`): tokens 1 to 8 by 8 experts as a score field, top 2, dispatch along each expert's column into stacks, the mean sheet, combine with the recorded gates; model and layer chips replay it. Replaces the 7-step SVG stepper; its capacity step moved to Fig. 5.
  - Fig. 4 `stg-ld` (6, `44_js_sc_load.js`): the no-balancing run against a chosen scheme as two plates (layers by experts, height the share of the logged batch), 151 logged frames in five stretches (0; 0 to 100; 100 to 300; 300 to 800; 800 to 1,500) then held-out loads. Was a 151-frame replay at 180 ms a frame (against the long-replay rule).
  - Fig. 5 `stg-cap` (6, `45_js_sc_cap.js`): new. The 64 recorded assignments of tokens 1 to 32 in layer 1 against buffers at CF 2.0, 1.25, 1.0 and 0.5 (C = ceil(CF x 32 x 2 / 8)), first come first served as in the tiny GPT; padding as empty slots, overflow above the line; then dropless. Exposes `window.MXCAP` for the check.
  - Fig. 6 `stg-fg` (4, `46_js_sc_fine.js`): widths to scale, the 8 experts splitting into 16, the shared expert, DeepSeek-V3. Replaces the static strip figure.
  - Fig. 9 `stg-ep` (6, `47_js_sc_ep.js`): four rank plates, assignments stacked by destination, the send matrix (top-down view), all-to-all flows proportional to the recorded counts, uneven receives, the reverse all-to-all. Replaces the 2D stepper.
- **2D kept, each in a split**: the dense twin (RD.anim with its list `sx-twin`, items filled per model, plays in view), the softmax/sigmoid widget, the CF sweep chart, the dense-vs-MoE chart and table, the experts-touched slider; on the calculator tab the decode-read and m-way sections. Full width: the presets table, formulas, every closed block, section 9's config table, design questions, the calculator's parameter and EP sections (no prose beside them).
- Removed code: the SVG hero, scale card, router stepper, load replay, fine-grained figure and EP stepper (`24_`, `25_`, `26_`, `27_js_*`); their closed-block companions (sequence colouring, expert-to-token table, heat map, curves) stay.
- `check_stages.mjs` (new, from LLM Architecture Gallery's): the seven stages play in view, step to the end with one list item per step, stop off screen, never move under reduced motion; splits are two columns at 1400 px and one below 1100; about 40 numbers the step lists write are recomputed from `window.MXD`. `check_controls.mjs`: its never-autoplay assertion is inverted (the twin must play in view; nothing plays under reduced motion).
- **Real images**: none; the page is about mechanisms with no physical object, and no openly licensed figure adds what the stages do not.

### Length judgement (2026-11-09)
| | Before (audit before this pass) | After |
|---|---|---|
| Reading, core (230 words a minute) | 6,575 words, 28.6 min | 8,038 words, 34.9 min |
| Reading, closed details | 4,691 words, 20.4 min | 4,691 words, 20.4 min |
| Calculator / Further reading | 580 / 911 words | 580 / 911 words |
| Visuals counted in Reading | 12 | 13 (7 stages, 6 2D) |

The added words are the 40 step-list items that explain the seven stages and the dense twin (the twin's six were script-written captions before and are now counted). 35 minutes is right because each list is the explanation its figure needs and carries recorded numbers the prose did not; nothing was cut, and the closed time is unchanged.

### Knowledge ledger (2026-11-09; `python3 html_utils/ledger.py check`: problems 0)
394 units: core 251, depth 90, fat 53. Seven core units added for the stages (keys in their step lists); units 154, 200, 293, 294 and 295 re-keyed where their sentences moved into step lists; the Further reading units 328, 338, 339, 340, 342, 346 and 349 re-keyed on their descriptions, never the minutes; notes on 200, 295, 377 and 378 record where each figure now sits.

## Rebuilt as lesson 8 (2026-12-16 course), 2026-12-22
The page is now lesson 8 of the LLM architecture course (`lesson.md` brief, course plan in the lead's `review_work/decisions.md`). Title "Mixture of experts: many feed-forward layers, a few used per token". It builds on lesson 3 (The feed-forward layer: an expert is one of those layers) and does not re-teach it.

**Tabs.** Reading `t-read` (the lesson: parts `20_read_a` to `20_read_f`, JS `22_js_l8_data.js` written by `lesson8/make_l8_data.py`, `23_js_l8.js`); Advanced `t-adv` (the older page, whole: the former `20_read_*` moved with `mv` to `30_tab_adv_*`, `#t-read` links rewritten to `#t-adv`, headings and in-page links renumbered A0 to A10, nav `adv-nav`, ids kept); Dense vs MoE calculator `t-calc`; Further reading `t-more` (a "For this lesson" group added; the Reading entry now describes the lesson, a new Advanced entry the older page). `21_js_rd_common.js` is the two-tab version from the_transformer_from_zero; `24_js_mx_read.js` and `26_js_rd_load.js` render on `t-adv`. `build.sh` runs `lesson8/make_l8_data.py`, fills `@@key@@` numbers from `lesson8/out/prose.json` (a missing key stops the build) and writes the reading times into the header.

**Runs** (`lesson8/`, card 0 under the bench lock as arch-l8, `gpu0.sh`, `runs.sh` holds A to H):
- `train_wren.py` (copy of lesson 2's): wren as built, wide (4,096 hidden units), MoE 8 experts of 512 top 2 with the balancing loss (α 0.01), without balancing, with bias balancing (step 0.001), fine-grained (16 of 256, top 4), fine-grained with 1 shared (top 3 + 1); three seeds each on 50 M tokens; wren as built, wide and MoE again on 150 M tokens. Results in `out/runs/`; weights in the lead's data folder `l8/`.
- `robin_cost.py`: robin's work per token by part (FlopCounterMode, 256-token window). `toy.py`, `moe_code.py`: the router on lesson 0's toy, and the page's PyTorch code checked against the course model's MoE.
- `olmoe_route.py` (card 0, 5 s) and `olmoe_topics.py` (CPU): OLMoE-1B-7B-0924 (revision 6d84c48) on 2,000 AG News test articles; pair agreement of first-choice experts for four kinds of pair (control: different token, different topic), a word-balanced version, and topic experts with a shuffled-article control. The model and data were downloaded under the lead's data folder `l8/`; AG News's licence is listed as unknown on its card, so no article text is quoted.

**What the runs showed.** MoE wren 1.780 against wren as built 1.840 (same work per token) and wide wren 1.781 (same total): a tie within seed spread at 50 M tokens ; on 150 M tokens: wren as built 1.666, MoE 1.609, wide 1.574, so the wide one leads by 0.035, more than the seed spread of 0.006. No balancing: collapse set by step 500 (busiest expert up to 49%, 24 of 144 expert slots under 1%), loss 1.794 against 1.780. Bias balancing 1.784: no difference from the loss beyond the spread. Fine-grained 1.767: better than 8 experts by more than the spread. Shared expert 1.760: no gain over fine-grained beyond the spread. OLMoE: the first choice follows the token far more than the topic; in later blocks a few experts take 75% or more of their tokens from one topic (none in the shuffled control); the X1 claim "experts are not topic experts" holds only as "mostly not", and the page says so.

**Reading time** (230 words a minute, from `build.sh`): before, the Reading tab was 36 min plus 21 in closed details (`html_utils/audit_pages.mjs`, 2026-12-22, before the rebuild). After: Reading 26 min plus 6 in closed asides (6,012 and 1,315 words); Advanced (the older page) 33 min plus 18 (7,521 and 4,101 words).

**Knowledge ledger** (`python3 html_utils/ledger.py check`: problems 0): 398 units, core 252, depth 92, fat 54. Every old unit kept: the older page is whole in the Advanced tab. Re-keyed: 2 and 3 (the old subtitle's measurement note, now in the Advanced tab's opening), 324 (Further reading's Reading entry, now the Advanced entry); 6 (the old section menu) labelled fat (navigation). Lesson units are not added to the ledger.

**Where each old section now lives**
| Old section (now in Advanced) | In the lesson | Later home |
|---|---|---|
| A0 The idea in one screen | sections 1 and 2 | |
| A1 Total and active | section 5 | |
| A2 The router | section 2 | |
| A3 Collapse and the two ways to balance | sections 3 and 4 | |
| A4 Capacity factors and dropped tokens | not taught (modern MoE training is dropless) | the course's synthesis page, one paragraph; serving drops in the inference course |
| A5 Fine-grained and shared experts | section 4 | |
| A6 Dense against MoE, measured | section 5 (re-measured on wren) | |
| A7 Expert parallelism and the all-to-all | one clause and a link in section 5 | inference course, More than one GPU; training course, Model parallelism |
| A8 What an MoE costs to serve | the memory paragraph of section 5 | inference course |
| A9 What real configs choose | section 5's table (5 models) | the synthesis page (the full table) |
| A10 Design questions | | the synthesis page |

**Checks** (2026-12-22): `checkpage.sh` fail=0, emdash 0, errbox 1, buddy 1, clipped 0; `term_order.py` 0 problems; `ledger.py check` 0 problems (unit 333 re-keyed for lesson 4's new title); `check_lesson.mjs` problems 0; `verify_layout.mjs`: no problem on the Reading or Advanced tab (it flags the calculator tab's visuals outside a split, unchanged by this rebuild, and the buddy's search index, which file:// cannot fetch); `check_stages.mjs` and `check_controls.mjs`: see the final report (the 390 px run of `check_stages` crashed its headless renderer, so `--no390` skips it).

**Other notes.** `check_stages.mjs` and `check_controls.mjs` now open the Advanced tab first; `check_lesson.mjs` (new) checks the Reading tab (figures drawn, the router stepper plays in view, one list item per step, nothing moves under reduced motion, no NaN, splits). `terms.json` with `html_utils/term_order.py`: 33 terms, 0 problems. `lesson_plan.md` is the plan as written before drafting; its claim for section 6 ("experts follow the token, not the topic") was narrowed by the measurement.

### Review round 1 (2026-12-22)
Cold read 5/4/4/3/3/4/3; checker and expert (review_work/l8, expert scripts in review_work/expert_l8). Every item checked against our own outputs before applying; all held.
- Section 3: load defined once as a share of the router's choices (even 1/E, 50% the most with k = 2), used in the summary too; collapse "by step 50 of 3,050, early in warm-up" (new keys `busy50_*`), the step-0 unevenness is the random router (identical with and without balancing, `step0_same`); "almost none (under 0.1%)" with exact zeros (2 in the block shown, 10 of 144, key `exact0_*`); the caption's busiest is the shown run's 48%; L_balance = 1 is "its value at even loads", the lowest only when the probabilities follow the loads; the by-hand case uses k = 1 and says so; Eigen et al. 2013 credited.
- Section 6: a table of the four pair rates (blocks 1, 6, 16, range); the strongest block (6) and its expert 40 first, with the chosen-8 figures (`olmoe_topics.py` now records `biggest` per block and chosen-8 rates); the router reads the vector, not the id; the expert-59 words-alone baseline explained in the sources; Wang et al. "hidden-state similarity".
- Smaller: wren's width 256; GELU in wren, ReLU in the toy; N = batch and time flattened; the shared expert's setup and weight 1; section 4's title; weight tying in a clause; whose limit is work and whose is memory; the MoE result used the balancing loss; DeepSeekMoE "at 2 billion"; Advanced A0's bias result reconciled; OLMoE's unnormalised gate weights.
- Main line 6,012 to 5,962 words; closed 1,315 to 1,518.

### Review round 2 (2026-12-22)
Cold read 5/5/4/4/3/4/4; checker and expert v2. All items verified (Advanced A3's softmax bias run 2.265 and the aux seed-1 rerun 2.254 confirmed in the page data); all applied.
- Section 3: why f follows P (the top k of the same scores), why 1 is the lowest when P = f (new aside: E Σ f² with Σ f = 1), balance is a batch average; one threshold (under 1%) in text and caption; step 50 of 3,051.
- Section 4: bias "by a fixed rule, outside the gradient", it still changes which tokens each expert trains on; per-sequence safeguard set up; shared-expert run keeps the work equal; the bias comparison with Advanced A3 (matched softmax pair) moved to the sources aside.
- Section 5: who is limited by what, in three sentences; Mixtral 8x7B is 47 B; "benchmark scores".
- Section 2: the pick has no gradient (Switch's softmax over all E, in the aside); the toy router rows are a toy choice; "dog" (0, 4) from lesson 3's toy; the router figure now follows section 2's text in the page order.
- Opening: "1B" is the active count; "wakes" defined; why units cannot simply be skipped.
- Section 6: the control above 1/64 explained; expert 40's first-choice share against its load (4.3% of all 8 choices; `olmoe_topics.py` records it); not a lookup by token id; "hidden-state similarity" defined; the caption says strongest in block 6 and blocks 14 to 16; "What others found" moved into a closed aside.
- Main line 5,962 to 5,947 words; closed 1,518 to 1,947.

### Review round 3 (2026-12-22)
Cold read 4/5/5/4/4/4/4; checker and expert v3. All items verified (the logged balancing loss at the end of the moe_aux runs, 0.998 to 1.001, from `rows`; the per-block controls; expert 26 holds 21% of block 6's first choices); all applied.
- Section 3: the loss is at least 1 when P = f, can dip just below 1 otherwise (the aside gives the 0.92 example); wren's ends at 0.998 to 1.001 (keys `auxend_*`); "three lines", summed over the 6 blocks times 0.01.
- Opening: finding the idle units costs half the layer's work and skipping the rest saves little on a GPU; 1.3 billion active; Qwen2.5-0.5B named as the usual guest; robin's 61% against lesson 3's two thirds.
- Section 5: work defined as arithmetic, apart from reading weights; who is limited by what, training kept; the wrong-idea paragraph shortened to avoid repeating it.
- Section 6: why a 4.3% load is balanced (loads over all 8 choices, batch averages); expert 26, not 40, is the 21% one; controls 2.3% to 4.4% except 6.0% and 6.5% in blocks 6 and 7 (keys `ctl_*`); why the word-balanced range is lower.
- Sections 1 and 4: "dense" defined at first use; DeepSeek-V3's per-sequence safeguard says against what.
- Main line 5,947 to 5,997 words (+50); closed 1,947 to 2,021.

**Review round 4** (2026-12-22; cold read, checker and expert v4; every item verified against `lesson8/out/` before applying):
- Sources aside of section 6: the word-balanced rates are lower than the pair-weighted ones only in the first blocks (block 2 across topics 22.4% against 52.8%) and higher in most later ones (within a topic in 11 of 16 blocks, across in 8 of 16; `olmoe_topics.json`, `balanced` against `pairs`); the clause now says so.
- Section 5: "So which is better?" names three costs on the MoE wren: arithmetic per token (active 5.9 M), weights read per step (a lone token reads 2 experts per block; a large batch nearly all 8, 2,097,152 numbers per block, as many as the wide wren, for a quarter of the arithmetic), weights held (total 15.3 M); "memory" now means only the card's memory, with holding and reading named. Differences between variants are now taken from the means as shown (`cmpv` and `gap_none` in `make_l8_data.py`), so 1.609 - 1.574 = 0.035 on the page; the other differences are unchanged. Removed as repeats: the "15.3-million model in memory" sentence, DeepSeekMoE's result from the "In larger models" box (it stays in the 150 M verdict), the note on which models have dense blocks (moved to the sources).
- Section 3: the balancing loss pushes each P_i down in proportion to f_i, and the quiet experts rise because the P values add up to 1; the check's answer compares 2 with 4 (P = f = (1, 0, 0, 0)), not with 2.8; "Why it happens" is marked as the usual explanation, not tested here.
- Opening and section 1: why finding the awake units is half the work (the first of two equal matrices); "hidden units per feed-forward layer" kept apart from the token width ("each token a list of 256 numbers"). Section 2: dog's (0, 4) given here. Section 4: which spread goes with which runs; the bias verdict says "the larger of those spreads".
- Section 6: why chance agreement is above 1/64; expert 40 in three short sentences (first choices 15%, load 4.3% against 1.6%, top-8 90% against 16%), with its 90% of first choices from Sports and the balancing reason in the sources; switching it off not tested (the sources say what a fair test would be); "the same token on different topics" next to 22% to 53%; blocks 14 to 16 named in the main line, as in the caption (blocks 6 and 14 to 16 have the largest gap between the two blue lines, 6.3 to 9.6 points against at most 4.9 elsewhere; corrected in round 5: their ratio of same-topic to control agreement is not uniformly the largest, block 15's is 1.44).
- Main line 5,997 to 6,029 words (+32); closed 2,021 to 2,110. Checks: `checkpage.sh` fail=0, emdash 0; `term_order.py` 0 problems; `ledger.py check` 0 problems (398 units); `check_lesson.mjs` problems 0.
- Not changed here (other pages): Further reading entries on six other pages still quote this lesson's old time ("36 min, plus 21"); it is now 26 min plus 9.

**Review round 5** (2026-12-22; cold read, checker and expert v5; each item verified):
- Section 5: a new paragraph, "Reading against arithmetic": one weight read serves every token in the batch, so one token at a time is limited by reading weights and a large batch by arithmetic; it also answers the opening's "skipping the rest saves little" (across a batch other tokens wake other units, and scattered skipping is hard to make fast). "So which is better?" applies it to the MoE wren ("a quarter of its feed-forward arithmetic": 524,288 against 2,097,152 per block; the whole model is about 38%). The expert's error fixed: one user on a small card is limited by memory to hold the weights; the MoE reads fewer weights per token. The token table's double use is one clause. The wrong-idea paragraph and the "What it buys" opening shortened.
- Section 6: expert 40's load is 4.3%, about 2.7 times an even 1.6% (key `olm_load_x`, from `olmoe_topics.json`: 0.0426 × 64 = 2.73), and balancing keeps loads within a range, not exactly even; no "only" or "still balanced". The closing line is one claim (experts sort mostly by token; a few line up with a subject, most do not); the outside studies stay in their aside.
- Summary table: total collapse with P = f gives 4, not 2.8.
- Section 2: the gradient reaches row i of W_r through g_i and the other kept gate. Section 3: why experts sit on several chips in a clause; "Why both f and P" in short sentences. Section 4: one rule stated once (a difference counts only if larger than both kinds' spreads), the verdicts in `make_l8_data.py` say "both spreads (up to ...)"; the "(within ...)" shorthand removed; the shared expert's baseline (16 experts without it, 1.767) is in its verdict.
- Main line 6,029 to 6,064 words (+35); closed 2,110 unchanged. Checks: `checkpage.sh` fail=0, emdash 0; `term_order.py` 0; `ledger.py check` 0 (398 units); `check_lesson.mjs` 0.

**Final polish** (2026-12-22; cold read, checker and expert v6, no errors; each item verified):
- Section 5: "Reading against arithmetic" rebuilt around one table (feed-forward weights read and multiply-adds per block, for 1 token and 256, for wren as built, MoE and wide; keys `rt_*` in `make_l8_data.py`, from the runs' parameter counts: 524,288, 2,097,152, and ×256), then what is held (total) and what is read (active for one token, nearly all for a large batch), and one verdict each for one user on a small card and for a large batch. Why skipping sleeping units saves little (in a batch; for one token it can save reads, but scattered skipping is hard to make fast) is a closed aside, pointed to from the opening. Moved out of the main line: the "In larger models" box (now a closed aside) and the note on model names (now in the sources).
- Section 3: wren's balancing loss is the average over its 6 blocks (the code adds them up); P's softmax is over all E, the gates' over the kept scores.
- Section 2: only the kept experts' rows of W_r get a gradient, through their gates; the pointer names the aside on gate weights.
- Section 6: the sources aside's 90% is named as a share of first choices, apart from the main line's top-8 measure; the control's clause says balancing keeps loads within a range.
- Section 1: "token width 256"; "sparse" is not lesson 7's sparse attention. Section 4: the fine-grained and shared runs used the balancing loss.
- Main line 6,064 to 6,050 words (-14); closed 2,110 to 2,296. Checks: `ledger.py check` 0, `term_order.py` 0, `checkpage.sh` fail=0, emdash 0; `check_lesson.mjs` 0.
