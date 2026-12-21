# The KV cache as memory (lesson 4; formerly Batching, KV cache and scheduling in depth): sources, scripts, checks

Child of Topic: inference-and-serving (Notion 3c65c17b0d0d81c08b3bc95ff45c7b13); this page's Notion id
3c65c17b0d0d819db53bd2c48909e5b2 (the old "Inference techniques" page, retitled and narrowed). Built 2026-10-08.

## Rebuilt as lesson 4 (2026-12-16 course), 2026-12-20
Lesson 4 of the inference and serving course (`../../src/course.md`, row 4), rebuilt in place: same folder, Notion id and site path. The Reading tab is new; the earlier Reading tab moved whole to the Advanced tab.

**Reading (`t-read`, ids `kv-`)**: `20_read_a.html` (CSS, nav, opening: where we are, the three-measurement question, the setup, the six core ideas, You need; the desk card), `20_read_b` fragmentation, `20_read_c` paging and block tables (the toy's `paged_cache.py`, the 7-step pool stepper, the toy measured), `20_read_d` KV cache capacity (291 measured, At scale: Llama 3.1 70B on 8 x H200), `20_read_e` preemption (stalls, the closed loop at cap 512; asides: newest-first and recompute against swap, fp8 KV measured), `20_read_f` prefix caching (the shared prompt table, the hash chain with real block names, hit rates explained, the radix tree previewed for lesson 7, DeepSeek's 56.3%), `20_read_g` eviction (the LRU free queue, C after fillers of 128 to 256 requests; offloading aside, not measured), `20_read_z` summary (core ideas, formulas, the puzzle answered, terms, so far and next). JS: `25_js_l4.js` (figures, from `window.KV` and the world's `INFWD`); `22_js_l4_data.js` is written by `code/l4_numbers.py` (also `out/l4.json`). `21_js_rd_common.js`, `01_head.html`, `02_split.html`, `05z_errbox.js.html` and `99_js_tabs.js` (storage key `kv-tab`) are lesson 3's copies; `build.sh` is lesson 3's with the world's `figdata.js` and `world_draw.js` included from `../../src/world`.

**Advanced (`t-adv`, ids `bk-` and the rest)**: the old `20_read_a` to `20_read_j`, `20_read_z` renamed `30_tab_adv_*` (plain `mv`), CSS and JS rescoped from `#t-read` to `#t-adv` (also in `22_js_bk_misc.js`, `31_js_ev.js`, `32_js_sch.js`, `33_js_kvc.js`), its nav `ad-nav`. Added: an opening with the old page's own summary and a corrections box (vLLM v0.31.0 against 0.35.0: block 16 against 64, `gpu_memory_utilization` 0.92 against unset; M1 Pro and simulator numbers against the desk; the 8,192 budget against 2,048; owners: continuous batching is lesson 3's, chunked prefill and policies will be lesson 5's), a one-line opening per section naming the Reading section it extends, and inline version dates where the old text gave vLLM's block size and memory default.

**Further reading**: a new Best resources block first (the vLLM paper, vLLM's prefix caching design doc, the PagedAttention paper page, Virtual memory and Memory allocators, lessons 1 and 3, the KV cache exposure article page); the old lists kept.

**Runs (2026-12-20, under the bench lock, owner inf-l4)**: `code/l4_vllm.py` steps `fit` (one wave of N = 256 to 384 requests of 64 + 704 tokens at cap 512, 3 repeats), `chat` (the chat workload's real lengths, 64 users, one run), `evict` (A, B, a filler of 256, C; the CPU tier did not start: this Python lacks `os.memfd_create`), `fp8` (`--kv-cache-dtype fp8`, vLLM chose FlashInfer), `fit2` (N = 280 to 293, and the token arrivals of a wave of 320), `evict2` (fillers of 128 to 256); `code/l4_toy.py` (the toy paged against slots: same answers on 16 prompts; 256 chat prompts in 192 MiB as 16 slots, 256 blocks, 64 blocks); `code/l4_toy_control.py` (pages limited to 16 running requests give all 256 answers identical to the slots; unlimited, 205 differ, 121 of them preempted); `code/prefix_hash.py` (CPU: block names as vLLM 0.35 computes them, `out/prefix_hash.json`). Small results in `runs/` (the fit runs' per-request records stored as columns, ms rounded; full records and logs outside the repo). Canonical world numbers (`numbers.json`) are quoted for the room (236,544 tokens), the cap-512 closed loop and the prefix-caching run.

**Checks**: `checkpage.sh` fail=0; `ledger.py check` problems 0; `term_order.py` 0 problems (`terms.json`, 41 terms); `verify_layout.mjs`; `code/check_page.py` (95 printed numbers against `out/l4.json`; the cap-512 loss is 17.5% exactly and printed as 17%, lesson 3's canonical value); the old `check_data.py`, `check_ui.mjs` and `check_stages.mjs` now point at the Advanced tab.

**Length** (`html_utils/audit_pages.mjs`, 230 words a minute):
| | Before (2026-12-20, the old page) | After |
|---|---|---|
| Reading, core | 8,531 words, 37 min | 6,653 words, 29 min (after the final polish) |
| Reading, closed | 4,787 words, 21 min | 2,416 words, 11 min |
| Advanced, core and closed | (none) | 8,998 and 4,807 words, 39 and 21 min (the old Reading) |
| Further reading | 699 words | 894 words |
| Visuals in Reading | 16 | 7 (plus 16 in Advanced) |

**Ledger**: 489 units: core 314, depth 115, fat 59, owned 1 (`long_context`). Changed: units 1 to 3 (the old subtitle) now live in the Advanced opening; keys of units 70, 143, 307, 310 and 424 updated for the inserted openings and version dates; units 423 and 425 (the old Further reading lead and tab list) relabelled fat; every unit's tab `t-read` became `t-adv`. The continuous-batching units (Advanced section 1) stay core or depth in Advanced rather than owned by lesson 3, whose text does not carry their keys.

## Tabs and parts (rebuilt 2026-10-23 to the teaching contract)
| Tab | Parts |
|---|---|
| Reading (`t-read`, ids `bk-`, `ev-`, `sc`, `kc-`; since 2026-11-12 also `stg-` stages and `sx-` step lists) | `20_read_a.html` (CSS, the core idea, Fig. 1 hero stage, You need, new terms, nav, running example, labels, the mechanisms table closed) to `20_read_j.html` (tuning), `20_read_z.html`; JS `21_js_rd_common.js` (the skill template, never autoplays), `40_js_sc_hero.js` to `43_js_sc_chunk.js` (the five 3D scenes, 2026-11-12; the SVG hero `22_js_bk_hero.js` was removed), `22_js_bk_misc.js` (predict buttons), `23` selective batching, `24_js_bk_paging.js` (Fig. 2, real-length bars), `24_js_bk_pgstep.js` (`BKS`: paging stepper, section 2; preemption stepper, section 6), `25` eviction animation, `26` reload-or-recompute calculator, `27` two-client animation, `28` chunk budget chart, `29` measured KV tiers, `31_js_ev.js` (hit rate against size and tier bars, sections 3 and 4; replay checks in a closed block), `32_js_sch.js` (budget sweep, SJF chart, tables in closed blocks, sections 5 to 7), `33_js_kvc.js` (coverage strip and freeable table, section 8; quality charts closed) |
| Further reading (`t-more`) | `39_tab_more.html` |
`parts/20_js_bk_data.js` is generated by `gen_data.py` (window.BKD) from the `out/` folders below. `99_js_tabs.js` is the skill template, storage key `bk-tab`.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence, a new static hero (one step of the running example: the 8,192-token budget to scale with 64 decodes, R7's uncached 1,000 tokens and R8's 7,128-token chunk; the block pool with shared system-prompt blocks, one request's scattered blocks, cached-free and free blocks; the host tier; each label carries its section), You need (the transformer from zero section 9 for why a KV cache exists, Long context's `#t-kv` calculator for sizing, Performance math), eight new terms. The old three-box map, the mechanisms table (now closed) and the tab tour (fat) went.
- **Labs folded into Reading.** Eviction lab: hit rate against cache size went inline in section 3, the host-tier bars in section 4, the trace tables, Mooncake reproduction and vLLM block-pool check into a closed block. Scheduling lab: the budget sweep chart inline in section 5, the SJF chart in section 7, the chunk, two-client, preemption and priority-check tables into closed blocks. KV compression experiment: the coverage strip and freeable table inline in section 8 (the realisable-saving question, which this page owns), the protocol and quality charts closed. Their JS now registers with `RD.onRender`.
- **New visuals for mechanisms that had none:** the paging stepper (the same three illustrative requests in 48 slots, contiguous reservation against 4-slot blocks: C waits under contiguous, 41% against 84% of taken slots holding tokens at the peak, B's scattered block table) and the preemption stepper (one full pool under vLLM newest-first, SGLang fewest-output-first and TensorRT-LLM's reserve-at-admission rule). Both illustrative and labelled so.
- **Ownership.** Section 8 no longer explains eviction methods (Long context owns them); the stale pointer to Long context's removed seven-policy lab now points to its section 4. Why a KV cache exists links the transformer from zero section 9; sizing links Long context's calculator.
- **Condensed**: the five-part "Cost, when it matters, how to check" boxes became one check line per section; engine-by-engine source citations and per-engine defaults moved into closed blocks; the Common mistakes and Interview sections were deleted as fat after their two unique points (a changing token early in the system prompt; more sequences only help while the cache has room) moved into sections 3 and 6.
- **No autoplay** (2026-10-23; superseded 2026-11-12, see the rollout section below).

## Length judgement
| | Before (2026-10-19) | After (2026-10-23) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 9,868 words, 43 min | 7,898 words, 34 min |
| Reading, closed details | 839 words, 4 min | 4,284 words, 19 min |
| Other tabs, core | Eviction lab 1,110, Scheduling lab 1,385, KV compression 806, Further reading 736: 18 min | Further reading 692: 3 min |
| Core of the whole subject (Reading plus labs, without Further reading) | 57 min | 34 min |
| Visuals in Reading | 5 (6 more in lab tabs) | 12 |

Why 34 minutes is right: the page owns seven mechanisms (continuous batching, paging, prefix caching and eviction, offload tiers, chunked prefill, preemption, queue policies) plus the realisable-saving question for compressed caches, each with its picture, its numbers and a check; it absorbed three lab tabs whose evidence the old Reading only described. About a fifth of the core words are captions, counters and script-written tables of the visuals. What made the old page long (per-engine source tables, five-part cost boxes, mistakes and interview answers restating sections) is now closed or deleted. Candidates if it must shrink further: the tuning table (section 9) and the VTC definition's bound.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
467 units: core 299, depth 112, fat 56. 453 drafted by `ledger.py init` from the 2026-10-19 page; 14 added by hand for script-rendered tables and the new visuals (tab `script-rendered`). Fat units carry a `note` (headings, removed-tab descriptions, interview answers and mistakes that restated a section).

## Scripts and data
| Folder | What |
|---|---|
| `evict/` | `evict.py` (six policies, prefix-hit replay, two tiers, exact vLLM rules), `gen_evict.py` (grid over Mooncake traces, Mooncake Table 1 and FAST'25 Fig. 9 comparisons), `gen_frag.py` (memory share on real lengths), `gen_anim.py` (Reading animation excerpt), `check/vllm_evict.py` (vLLM v0.31.0's real KVCacheManager as referee) |
| `sched/` | `bksched.py` (copy of the parent's `src/sim/sim.py` plus priority, VTC, SJF and multi-client traffic), `gen_sched.py`, `check/regress.py` (FCFS identical to the parent on its 22 configurations), `check/vllm_priority.py` + `make_prio_cases.py` (vLLM's real Scheduler with policy="priority") |
| `exp/` | M1 Pro runs: `chunk_client.py` + `run_chunk.sh` (chunk budget sweep on llama-server), `tiers_client.py` + `run_tiers.sh` (recompute, slot, host prompt cache, file), `run_kvq.sh` (KV cache quantization perplexity), `summarize.py` -> `out/measured.json`, compact raw runs in `out/raw/` |
| `kvc/` | `kvc.py` (KV eviction on Qwen3-0.6B, PyTorch 2.14.1 / transformers 5.19.0 CPU, two tasks, seven policies), `summarize.py` -> `out/kvc_summary.json`; raw per-example results in `out/raw/` |
| `inputs/` | `cfg_Qwen_Qwen3-1.7B.json` (Hugging Face, sha 70d244cc) |

Large inputs stay outside the repo: the Mooncake traces (kvcache-ai/Mooncake FAST25-release, fetched 2026-10-08),
model files (shared scratch model store), vLLM source at v0.31.0 (commit db9527a4), llama.cpp server source at 7fe450e19.

## Rebuild
```
python3 -I evict/gen_evict.py <traces> evict/out/evict_grid.json; python3 -I evict/gen_frag.py <traces> evict/out/frag.json
python3 -I evict/gen_anim.py <traces> evict/out/evict_anim.json
python3 -I sched/check/regress.py; M1_LONG_AT=1.629 python3 -I sched/gen_sched.py; python3 -I sched/gen_scenes.py
python3 -I exp/summarize.py <raw results>; python3 -I kvc/summarize.py <taskA.json> <taskB.json>
python3 -I gen_data.py; sh build.sh; python3 -I check_data.py; node check_ui.mjs <shots dir>; node <page>/src/check_stages.mjs <shots dir> (from the repo root)
```
vLLM checks need a Python with torch and vLLM's requirements, `PYTHONPATH=<vllm v0.31.0 source>`, `VLLM_TARGET_DEVICE=cpu`,
`VLLM_MODEL_DIR=<folder with Qwen3-0.6B config.json>` (and `VLLM_ALLOW_LONG_MAX_MODEL_LEN=1` for vllm_evict.py).

## Findings worth keeping
- vLLM's priority queue breaks ties by comparing request ids as strings; a step in which the only request needing a block preempted itself is an empty step (the parent's simulator would have rejected the request). Both mirrored in `bksched.py`.
- Mooncake's arXiv Table 1 does not reproduce exactly on the released trace (2 to 6 points higher, same shape); the report's mean input (7,590) differs from the file's (8,590). FAST'25 Fig. 9 labels reproduce within 1 to 4 points.
- Random KV eviction that drops the first tokens (attention sinks) collapses (perplexity 927 against 17.04 at 25% kept); with the first 4 kept it is the proper control (23.71), a fair floor on continuation but useless on retrieval (5.6% against 91.7% for a shared SnapKV selection). Per-head selections free 0% of 16-token blocks in place.
- llama.cpp q4_0 KV cache raised Qwen3-1.7B's perplexity by 28% (15.18 to 19.42); q8_0 changed nothing.

## Departures from the method
Labs are precomputed in Python from checked code rather than reimplemented in JavaScript (see `viz_ideas.md`). The
Reading's length is judged above.

Overlap fix (19 October 2026): section 8 no longer describes StreamingLLM, H2O, SnapKV or KV quantisation; their mechanics are owned by "Long context" (Topic: llm-architecture, 3fd5c17b0d0d81059ee1ce20c0326dc5), which cites this page's q8_0/q4_0 measurement and realisable-saving test. Kept here (2026-10-23): the realisable-saving question with its measured coverage strip and freeable table (core), and the measured cache quantisation, the newer scorers, the cheap control and the experiment's protocol and quality charts (closed block).

## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `bk-tab`). The page's `#t-read .an-ctl` rules skip `.stg-bar`; `build.sh` writes the em-dash detector's character as bytes. `check_noautoplay.mjs` is gone (its rule is inverted); `check_stages.mjs` replaces it.

**New data, no heavy compute:** `sched/gen_scenes.py` (about a second) runs this page's simulator `bksched.py` on the presets in `sched/out/sched.json` and writes `sched/out/scenes.json` (BKD.scn): the eight-request static against continuous run (Llama 3.1 8B FP8, H100 preset, four seats, illustrative lengths), block-table snapshots of a 40-block pool with a shared 32-token system prompt, snapshots of a 30-block pool under optimistic admission and newest-first recompute preemption, and every step of the `chunk_h100` case at budgets none, 2,048 and 512 (its TTFT and longest gap are asserted equal to `sched.json`). `Engine.kv_state` is replaced inside the script only, to record every block table and reference count; `bksched.py` is unchanged. `check_data.py` also compares BKD.scn with the file.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | Top | split | **3D** `stg-hero` (Fig. 1): one engine step, budget to scale, pool and host tier schematic | yes, 6 |
| Reading | You need, terms, nav, running example, mechanisms table | full width | none (table closed) | no |
| Reading | 1 Continuous batching | split | **3D** `stg-cb` (Fig. 2): static against continuous, simulated | yes, 6 |
| Reading | 1 Selective batching | split | 2D stepper, two modes | yes, 7 + 7 |
| Reading | 1 Kernel, predict, cost | full width | none | no |
| Reading | 2 Where the memory went | split | 2D paging stepper, two modes | yes, 6 + 6 |
| Reading | 2 How paging works, sharing | split | **3D** `stg-pool` (Fig. 3): block tables over a pool, simulated | yes, 6 |
| Reading | 2 PagedAttention Fig. 2; trace waste | split, split | 2D bars, 2D bars | no |
| Reading | 3 Rules of prefix caching | full width | none | no |
| Reading | 3 Why the tail must go first | split | 2D eviction replay (widget, opens on its last request) | no |
| Reading | 3 Which policy | split | 2D hit rate against size | no |
| Reading | 4 Reload or recompute; host tier; measured | split x3 | 2D bars x3 | no |
| Reading | 5 Chunked prefill | split | **3D** `stg-ck` (Fig. 4): three budgets, simulated | yes, 6 |
| Reading | 5 The trade (measured); choosing the budget | split x2 | 2D scatter, 2D curves | no |
| Reading | 6 Preemption | split | **3D** `stg-pre` (Fig. 5): admission and preemption, simulated | yes, 7 |
| Reading | 6 Three engines' rules | split | 2D stepper, three modes | yes, 4 + 4 + 4 |
| Reading | 6 Recompute or swap, admission, check | full width | none | no |
| Reading | 7 Two clients; shortest first | split x2 | 2D widget (opens on the whole run), 2D curves | no |
| Reading | 7 Queue policies, SLOs | full width | none | no |
| Reading | 8 Compressed caches | split | 2D coverage strip and table | no |
| Reading | 9 Tuning | full width | table | no |
| Further reading | | unchanged | | |

Kept 2D and why: curves on log axes (hit rate, chunk scatter, SJF), bars and tables read best flat; the three 2D steppers are small illustrative before/after comparisons whose 12 to 48 slots read clearly flat, and the simulated 3D stage beside each carries the spatial picture. The eviction replay (16 frames) and the two-client run (15 frames) are widgets (long-replay rule b): no autoplay, no step list, opening on their last frame, explained by the paragraph on their left; their live captions stay.

### Length judgement
| | Before (2026-10-23) | After (2026-11-12) |
|---|---|---|
| Reading, core (230 words a minute) | 7,898 words, 34 min | 10,458 words, 45 min |
| Reading, closed details | 4,300 words, 19 min | 4,300 words, 19 min |
| Visuals in Reading (audit count) | 12 | 16 (5 of them 3D stages) |

The 2,560 extra words are all step lists: 1,216 for the five new stages, about 750 for the three 2D steppers' captions, which were script-written before (one at a time) and are now static lists, and 601 for the alternative modes' lists, which stay hidden until their mode is chosen (so a reader sees about 42 minutes). No prose was added besides one sentence introducing each stage; nothing was cut, since each list replaces a caption rather than repeating a paragraph. If the page must shrink: the hidden mode lists could become one-line captions, and the hero list could lose its section pointers.

### Knowledge ledger
488 units: core 320, depth 112, fat 56 (`ledger.py check`: problems 0). 21 units added for the stages and widgets (section "added 2026-11-12"); three keys reworded (87, 117, 151). The root's ledger still finds every unit it keys on this page (problems 0).

### Checks (2026-11-12)
`check_data.py` (claims 57, bad 0, BKD.scn embedded exactly), `check_ui.mjs` (1,675 controls at 390 dark and 920 light, 0 errors), `checkpage.sh` (fail=0, emdash 0, errbox 1, clipped 0), `check_stages.mjs` (see the report).

## Condensed 2026-11-16 (Khalid's decision to condense the longest pages)
| | Before (2026-11-12) | After (2026-11-16) |
|---|---|---|
| Reading, core (230 words a minute) | 10,458 words, 45 min | 8,782 words, 38 min |
| Reading, closed details | 4,300 words, 19 min | 4,787 words, 21 min |

What was cut, with no fact, number, caveat or source lost (ledger problems 0):
- **Step lists tightened** to one short sentence or two per step, every number the scene shows kept (and `check_stages.mjs`'s phrases unchanged); the hidden other-mode lists (tensor batching, paged mode, SGLang and TensorRT-LLM preemption) cut to what differs from the shown mode.
- **Prose restating a figure or the header** removed or merged: "step through both ways" lead-ins, the paragraph after the paging figure that repeated its steps, the replay's how-to-use paragraph, intros that restated the section title.
- **Moved into closed blocks**: the tuning table (section 9, as the 2026-10-23 judgement proposed), the VTC fairness bound, vLLM's priority tie-breaks and victim choice, Sarathi-Serve's reported capacity gains, the Mooncake Table 1 and FAST'25 Fig. 9 reproduction (was a predict box; it is provenance), CachedAttention (a row of the tier systems table), how each engine switches the host tier on.
- **Ledger**: about 110 keys re-pointed at the shortened text; unit 36 (an instruction to step through a figure) now fat; unit 266 (the compression methods) owned by Long context, which carries them; units 132 to 134 now depth.

Why 38 minutes and not 35: about 1,700 core words are step lists (one item per figure step, in every mode) and about 700 are script-written captions, counters and provenance notes of the 16 visuals; check_data.py pins 57 prose claims to the data. What remains in the open text is the seven mechanisms, each with its numbers and a check. Further cuts would mean moving a mechanism's evidence (the eviction policy results, the tier hit rates, the VTC run) out of sight of its figure.

## Review round 1 (2026-12-20)
Reports in `review/` (cold read, checker, expert; paths scrubbed). Scores: summary 5; opening, figure, 1, 3, 5 at 4; sections 2, 4, 6 at 3. Applied:
- Section 4: what the pause at 292 is made of (all need their 12th block at position 704; 291 free; the newest waits for room until the others write their last 63 positions, 63 x 29.1 ms = 1.83 s calculated against 1.8 s measured; its 11 named blocks are found again on readmission, so it computes only its newest token, read from vLLM's code because vLLM's metrics do not count resumed requests' hits; then 63 tokens alone, 0.61 s calculated against 0.57 s). Preemption redefined: with prefix caching on, only blocks taken meanwhile are recomputed (expert error 4). Why the waves run at 9,671 tokens/s against lesson 3's 4,128 (64-token prompts, decode steps). Swap aside: swapping would not shorten a wait for room. Victim chosen in `schedule()`. 17% is 17.5%.
- Section 2: the code moved to a closed aside, with shapes, `block_size` (renamed from `bs` in `code/paged_cache.py`, checked equal on CPU) and block-0 padding hidden by the mask; 403 shown as 3,695 / 9.17; the control (pages limited to 16 running: 256 identical) first, then the 205 changed answers tied to lesson 2's batch invariance; the toy's preemptions and the quarter-memory row moved to the aside. The stepper is labelled as the toy's free-block rule (last freed, first out); vLLM would give C block 4.
- Section 6: the queue in one sentence plus the LRU result; mechanics and the more-than-one-room note in a closed aside; the 57% gauge explained by a calculation from the 2,048-token budget (about 128 running, 55%), not measured.
- Errors: the 70B At scale uses 71.6 to 72.66 GB held (6.4 million tokens, 786 users; `l4_numbers.py` `pub`), and the Advanced tab's step now reads 70.6 GB; Fig. 2 of the vLLM paper is three Orca versions, not FasterTransformer; Advanced's 141 per H200 is on average with the shared prompt stored once (71 at full length); NVLink-C2C 900 GB/s labelled as both directions.
- Clarity: 14.28 GiB against 14.14 GB; vLLM's working memory and why cap 512 shrinks the room, from the start-up logs (`runs/l4_startup.json`: activations 0.53 to 1.04 GiB); the null block; 12.5% against 15%; the last token is never fed back; blocks shareable once full; 2,056 shared tokens (system prompt plus 8 template tokens; `code/prefix_hash.py` now writes `tokens_shared_by_all_questions`), so 8 shared tokens after the last full block, not 9; the 5.67 times has two causes; the capacity formula is for requests of one length; the Block term covers shared blocks; the shared prompt workload's 20 and 128 requests per repeat in the setup.
- Reading tab now 27 min plus 6 closed (was 25 plus 4). `check_page.py` checks 104 numbers.

## Review round 2 (2026-12-20)
Reports in `review/*_r2.md`. Scores: summary 5; opening, 1, 2, 3, 5 at 4; desk card, 4, 6 at 3. Applied:
- The free queue is now in the main line, closing section 3: a freed block keeps its contents until handed out again; full blocks keep a name; vLLM hands out unnamed blocks first, then named ones freed longest ago. Sections 4 and 6 now build on it; section 6's main line only measures, and its aside keeps the mechanics.
- Section 2: B fills first (24 positions left against A's 42) and takes block 4, A block 5. Checked by simulating the toy's free stack; the figure was redrawn and C now has 110 tokens so that B needs no new block before C does. A's blocks are freed last first, so C gets block 0 by the toy's rule. Paging's cost is in the main line (488 preemptions; a quarter of the memory did worse than the slots).
- Desk card: the card's 31.36 GiB x 0.9 = 28.22 GiB; 15.04 GiB in use after warm-up and 0.57 GiB kept for activations give 12.61 GiB, logged as 12.63 (expert error 2; lines in `runs/l4_startup.json`). 14.28 GiB reconciled with 14.14 GB. Cap 512: both causes (+0.47 GiB kept for activations, +0.16 GiB outside PyTorch).
- Section 4: about 10 steps to admit the prompts; the victim was readmitted as the first others finished and ended 0.52 s after the last of them (all 3 repeats) against 0.61 s calculated; the 9,671 against 4,128 explanation is labelled inferred (the wave of 256 made 10,490); the compute roof explains about 9% of the 21% rise (25.6 ms calculated).
- Section 6: about 128 running is now cited from the gauges (128 to 129 median, 133 at most; 133 x 16 = 57.6%); why there was no partial hit; repeat counts agree.
- Advanced: about 126 conversations at full length with the prompt shared, 71 if nothing were shared (expert error 1).
- Smaller: 554 is unrounded; the 86.7% is split into reserved and internal; Orca reimplemented with three reservation rules; 97.5%; 307 with its own reason.
- `check_page.py` checks 121 numbers. Reading 30 min plus 6.

## Review round 3 (2026-12-21)
Reports in `review/*_r3.md`. Scores: prefix caching 5, summary 5; opening, 1, 2, 6 at 4; desk card, 3, 4 at 3. The lead kept the free queue where round 2 put it and moved bookkeeping out of the main line. Applied:
- Desk card: the main line gives the weights (14.28 GiB) and the room (12.63 GiB, 236,544 tokens, 3,696 blocks); a closed aside "Where the 12.63 GiB comes from" holds the accounting as vLLM 0.35's `measure_kv_cache_bytes` does it: 30.71 - 15.67 - 0.05 = 14.99 GiB in use, 28.22 - 14.99 - 0.57 = 12.66 GiB, cut to 3,696 whole blocks (expert error 2; not "rounded"); 14.28 GiB against 14.14 GB; cap 512: +0.47 GiB kept for activations, +0.18 GiB outside the cache (not 0.16), 12.01 GiB, 3,504 blocks.
- Section 3: the cap-512 account is one clause; the freed-block paragraph is two sentences with no names.
- Section 4: the main line says the pause is a wait for room (about 54 steps at about 32 ms, 1.7 s calculated, against 1.8 s measured; expert error 1: the first others finish 54 steps after the preemption, not 63, and late steps take 31.4 ms, the median gap at positions 600 to 700 in the wave of 320, not the whole-answer 29.1 ms) and the wave's cost. Two asides: the worked pause (10 admission steps, preempted at about step 650, first others done at 704, last at 713; 54 steps alone x 9.71 ms = 0.52 s, measured 0.52 s against the last other, distinct from the wave's 0.57 s against the wave of 291), and why not to compare with lesson 3 or the wave of 256 (inferred; CUDA graphs run 280 as 288, so the compute roof gives 12.5%, 26.3 ms; separate server starts). All step counts are in `l4_numbers.py` `pause292`.
- Section 6: a hit renews a block, in the main line; gauge peak 2,112 blocks (57.2% of 3,695, 132 x 16); the 232-to-240 band labelled inferred.
- Section 1: why contiguous (one array; growing means copying); Orca's three reservation rules named. Section 2: the quarter-memory row compared with slots at full memory. Section 3: 307 with lesson 1's 308 explained.
- Reading 28 min plus 9 closed (main line down from 30). `check_page.py` checks 127 numbers.

## Review round 4 (2026-12-21)
Reports in `review/*_r4.md`. Scores: prefix caching 5, summary 5; opening, desk card, 1, 2, 3 at 4; sections 4 and 6 at 3. The lead's final order, applied:
- Section 2 names full blocks in one sentence (from their 64 tokens and every token before, prompt or answer; section 5 says how).
- Section 3 closes with the free queue in the main line ("Where freed blocks go": named blocks to the back, unnamed to the front, newcomers take from the front, a matching request takes a named block back out) and a four-step list (A's blocks a1, a2, a3).
- Section 4: one sentence on why rebuilding costs one token (its 11 named blocks were still in the queue), plus the steady-loop case (found only if it returns before the front reaches them). "About 31 ms" matches the aside's 31.4.
- Section 6 builds on the queue; its aside now holds only vLLM's code (`free_blocks`, `touch`, popping from the front erases a name). "About 132 requests' worth".
- Desk card aside (expert errors): 12.66 GiB holds 3,703 whole blocks, but vLLM maps each layer in 2 MiB pieces of 16 blocks, so 231 x 16 = 3,696 (cap 512: 3,513 whole, 219 x 16 = 3,504; `blocks_within`, `physical_bytes_for`); 14.14 GB is 13.17 GiB, and 13.17 + 1.02 + 0.10 = 14.28 (the old GB/GiB reason was backwards).
- Smaller: "activations and buffers"; prompt plus 4,096 in the opening; lesson 1 mentioned blocks in passing; section 1's shares computed, not run; the quarter-memory run described before quoted; the null block's purpose; how the 8-GPU cache splits; fp8's 1.87x explained (less memory left for the cache).
- Reading 29 min plus 9 closed. `check_page.py` checks 132 numbers; terms 42 (free queue added).

## Review round 5 (2026-12-21)
Reports in `review/*_r5.md`. Scores: sections 1 and 5 at 5; opening, desk card, 2, 3, 4 at 4; section 6 and the card's aside at 3. Applied, order unchanged:
- Section 2: a name is a hash of the previous block's name and the block's own 64 tokens, so blocks match only if every earlier token matches; names exist because prefix caching is on (default, the desk's setting). Section 5 refers back. Section 3: why last block first (a request's first blocks are the likeliest shared, so they stay longest).
- Section 6: experiment, result, gauge in three short paragraphs; the filler sizes, the no-partial-hit inference and the 128/133 running arithmetic moved to the aside. Summary: "after unnamed blocks".
- Card aside as a five-step worked sum; 13.17 GiB plus the 1.02 GiB table is the whole 7B's 14.18 GiB, plus the log's 0.10 makes 14.28 (expert's rounding error); "about 3,703" and "about 3,513".
- Smaller: 3,696 blocks, one held back, in section 2; the quarter-memory run's point; why even an exact reservation wasted memory in the vLLM paper; sliding-window attention for the null block; where the 54 steps and 31 ms come from; "(inferred: the other 291 already held their 12th block)".
- Reading 29 min plus 10 closed. `check_page.py` 132 numbers.

## Final polish (2026-12-21)
After round 6 (reports in `review/*_r6.md`; 1 and summary at 5; opening, 3, 5, 6 at 4; 2 and 4 at 3). Applied:
- Section 4: the main line gives about 1.7 s (about 54 steps at about 31 ms) and why vLLM admits a 292nd request (it cannot know answer lengths; it admits on what is written); the aside now derives the 54 steps correctly (the 12th block is needed 63 tokens before the end, and the first-admitted are about 10 steps ahead: expert error) and labels the 26 and 31 ms as the wave of 320's.
- Section 2: the toy paragraph is one claim (192 MiB = 16 x 1,024 x 12 KiB; the 16-request limit lifted, all 256 queued at once: 2.3 times the requests, 1.6 times the tokens, exact cache) plus a pointer to section 4; the quarter-memory run and the 205 changed answers are in the aside; "pages unlimited" removed; first tokens labelled as all queued at once.
- Slogan: "Up to the batch cap, memory, not compute, decides how many users fit" (section 3 and summary), with the clause on when the cap binds on the desk.
- Section 3's freed-block paragraph opens with why freed contents are worth keeping. Section 5: why a key depends on every earlier token (layers 1 on). Opening: "without preemption"; 14.28 GiB against 14.14 GB pointed to the aside, which notes the rounding. Section 6: "never passed 57%". Summary terms: fp8 and offloading marked as asides.
- Reading 29 min plus 11 closed. Not published or committed.
