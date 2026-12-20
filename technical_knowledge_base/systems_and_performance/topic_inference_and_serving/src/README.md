# Source of "Topic: inference-and-serving"

Root of the topic (storage key `inf-tab`). Built 2026-10-08 by a team of tab agents (`sim/`, `bench/`, `plan/`, `read/` each have their own README); rebuilt on 2026-10-23 at the topic close, after its eight children were rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`), editing only, no new runs. The examples followed were `models_and_training/topic_llm_architecture` and `models_and_training/topic_llm_training_and_post_training`.

## Build and check
- `sh build.sh` writes `../index.html` from `parts/`. Children import `sim/sim.py` and `plan/plan.py`: keep those paths.
- `sh html_utils/checkpage.sh <this page>`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0 (2026-10-23).
- `python3 html_utils/ledger.py check <this page>`: problems 0.
- `python3 -I read/check_data.py` (OK: 30 measured facts, 26 prose numbers, 9 derived checks); `node read/check_ui.mjs <shots dir>` (137 controls, 0 errors at 390 dark and 920 light); `node sim/check/check_ui.mjs ../index.html dark 390` and `light 920` (clean).

## Tabs
| Tab | Decision on 2026-10-23, and why |
|---|---|
| Reading `t-read` | Rewritten as a map (below). |
| Serving simulator `t-sim` | **Kept without its section 1.** The lab, the chunked-prefill stall, latency against load and the three validation checks span batching, scheduling, disaggregation and production. Its section 1 (the same 20 requests under static against continuous batching and contiguous against paged memory, `31_js_sim_3anim.js`) duplicated Batching, KV cache and scheduling sections 1 ("Seven new tokens, one weight read") and 2 ("contiguous reservations leave C waiting"); it was retired (retired parts were deleted on 2026-11-18, in git history) and the tab now links to that page. Sections renumbered 1 to 5. |
| Engine bench `t-bench` | **Kept unchanged.** Measured engines side by side on one laptop: data that spans every child, which the children cite by section name. |
| Capacity planner `t-plan` | **Kept unchanged.** Memory, step time, fleet and cost for any model and GPU; Serving in production, Distributed serving and SGLang all compute with it. |
| Further reading `t-more` | Child cards with current titles and the reading time each header states; Model formats removed (merged into Local and on-device inference); learning-path section numbers updated; outside pages' times set to their headers. |

## What changed in the Reading tab
- **Top**: the core idea in one sentence (a decode step reads every weight for one token per user, so serving is putting many users on each read while their caches fit and their latency holds); a hero that is a static annotated map of the serving stack (users, router and autoscaler, the engine's five parts, one GPU or many), each box naming the child that owns it; "You need" (The transformer from zero section 9, Performance math); nine new terms; the running example; the label key in a closed block.
- **Kept as the root's own definitions**: one request's lifecycle (the stepper, section 1) and prefill against decode (the before/after, section 2), with the three regimes as a table. Every child assumes them and no child owns them.
- **New comparison, section 3**: every lever (17 rows) against the limit it attacks, what it buys and costs, and its owner section; plus Baseten's along-or-outward test.
- **Sections that now orient and link**: KV cache (formula and the 141 conversations; sizing goes to Long context's `#t-kv`, paging, prefix caching, offload, preemption and compression to Batching sections 2 to 8); batching and scheduling (the throughput dial and a four-row table of scheduler decisions with owners; vLLM sections 2 and 3 for the code); latency promises and the bill (definitions and the fleet summary, with Serving in production section 1 owning the TPOT formula, goodput, the cost slider and break-even); engines (the comparison table stays, versions moved to a closed block); cheaper tokens (a three-row quantisation comparison; speculative decoding is one paragraph and a link); many GPUs (the five-scheme table with owner sections); production (four one-paragraph cards linking sections 2 to 8 of Serving in production); three workloads as one table; child cards.
- **Retired visuals** (in `retired/parts/`): the eight-model KV bars (Long context's calculator), prefix caching off/on (Batching section 3), the batching bars (Batching section 1 and the Engine bench), the illustrative speculative animation (Speculative decoding section 2 steps a real answer), the five-way parallelism animation (Distributed serving's hero), and the round-robin against prefix-aware routing toy. **Routing decision**: the lead suggested the root keep the routing visual; Serving in production section 2 steps the same eight requests through three real replicas under every rule and shows the root's toy figure (7,800) does not reproduce, so the owner keeps the visual and the root, Distributed serving section 2 and SGLang section 8 link to it.
- **Volatile, moved to tech news** (where the keys already are): decision-model routes (2026-10-19 issue), vLLM's hardware-agnostic 3.4% (2026-09-28), SemiAnalysis AgentX (2026-09-21). Megakernel and Cerebras batch-1 figures stay in a closed block in section 2.
- Mistakes and interview answers trimmed to the ones that add something, in one closed block.
- `21_js_rd_common.js` and `99_js_tabs.js` replaced with the skill templates: nothing moves before the reader acts.

## Length judgement
| Tab | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading (230 words a minute, `html_utils/audit_pages.mjs`) | 45 + 4 | 28 + 3 |
| Serving simulator | 14 + 2 | 12 + 2 |
| Engine bench | 38 + 1 | 38 + 1 |
| Capacity planner | 11 + 6 | 11 + 6 |
| Further reading | 6 | 6 |
| Visuals in Reading | 8 (5 counted by the audit) | 3: hero map, lifecycle stepper, prefill/decode before/after, plus the lever table |

Why about 28 minutes: the root now holds only the map, the definitions every child assumes (prefill, decode, the KV cache formula, TTFT, TPOT, goodput, the three regimes), two comparisons no child can make (every lever with its owner, the engines), the cost summary, and orientation paragraphs that each end in a link. It is longer than the architecture root because two wide tables (17 levers, 8 engines) are core here, and the engine table is the topic's only engine comparison. Shorter would mean dropping a definition the tables rely on.

## Knowledge ledger (`ledger.json`)
637 units drafted by `ledger.py init` from the page as built before the rebuild: core 505, depth 25, owned 47 (Serving in production 15, Batching 14, Speculative decoding 7, Distributed serving 6, SGLang 2, vLLM 1, Local 1, Sampling 1), volatile 5, fat 55; problems 0. Keys were found by script (the unit's own text where it survives, then numbers and phrases on the root, a child, or tech news) and the residue labelled by hand. Fat units carry a `note`: navigation, headings, predict questions whose answers are kept, captions and controls of retired animations, the old child list with stale titles and times.

## The topic close (2026-10-23): other pages of the topic
Stale references fixed in the children (each rebuilt; checkpage fail=0, ledger problems 0, own data checks pass): Further reading times on every child set to each target's header and Model formats cards removed; old lab-tab names replaced by the Reading sections that absorbed them (vLLM sections citing Batching section 6, SGLang section 3, Distributed's "Measured here" block in section 4; SGLang citing Serving in production section 2); root section numbers updated (Local: sections 2 and 5; Speculative decoding: sections 1 and 2; Distributed: routing now links Serving in production section 2); Serving in production no longer calls its eight requests "the parent's" toy; Batching links vLLM sections 2 and 3; Sampling links SGLang section 6 (jump-forward); Distributed links SGLang section 9 (two-batch overlap). Child ledgers re-keyed where a key had captured a stale reading time.

2026-10-26 (final follow-up sweep): the Memory technology card in Further reading no longer names its retired Memory lab tab.

## 2026-11-12: split layout, a 3D map (renderer v2), explained and autoplaying animations (layout rollout)
Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after the eight children were rebuilt in the same rollout (none of them edited here). Copied unchanged from the templates: `parts/02_split.html` (in `build.sh` after `01_head.html`), `parts/25_js_s3.js` (renderer v2), `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `inf-tab`). `build.sh` now writes the em-dash detector's character as bytes.

**Reading tab.**
- *0 The map* (`#rd-s0`): split with the new stage `stg-hero` (`parts/26_js_sc_hero.js`), replacing the HTML box hero: one request through a serving fleet in nine steps (the map; the router; the scheduler and the block pool, with the 72.66 GB of weights and the about 54 GB of cache as bars to scale; prefill; decode; the sampler; a drafter; prefill and decode pools with the cache crossing; a laptop). Driven by `RDD` (the planner's step model: weights, prefill and decode times, 141 conversations, 2,982 tokens a second at 141, 10 H200s; the laptop's 196 tokens a second from the bench facts); counts drawn (three replicas, eight layer plates, the blocks and their owners) are labelled illustrative. The step list `sx-hero` carries what the old boxes said and links each child's own figure (`#stg-...`) instead of re-teaching it. "You need", the new terms and the label key moved to a full-width section `#rd-need`.
- *1 One request*: split, the lifecycle card (now Fig. 2) right, its eight steps as `sx-life` left; the caption under the timeline is gone (the list carries it). *2 Why decode is slow*: split, the before/after card (Fig. 3) right with two step lists (`sx-pd-pre`, `sx-pd-dec`, swapped by the mode buttons); the animation is now four steps per mode (enter, layers 1 to 10, all 80, done) instead of ten, since eight near-identical group steps would have meant eight near-identical list items. Both play on view.
- *3 to 12*: full width (tables, definitions, cards). Their Go deeper lines now link the children's figures: Batching Figs. 1 to 5, vLLM Figs. 2 and 3, SGLang Figs. 2 and 3, Production Figs. 1 to 4, Distributed Figs. 1, 2, 3a, 3b, 5 and 6, Speculative decoding Figs. 1, 3 and 4, Sampling Fig. 3. Section anchors are unchanged.
- Child cards (Reading section 12 and Further reading) now read "Child page, about N min, plus M in closed details." from each header on 2026-11-12 (Batching 45 + 19, Sampling 23 + 4, Speculative decoding 36 + 8, vLLM 41 + 15, SGLang 34 + 16, Local 48 + 53, Distributed 39 + 21, Production 37 + 13); `check_times.py --page` reports 0 stale.

**Engine bench.** "One request alone, and the same request under load" is a split: the replay card right, five explained stretches left (`bch-str-sx`: sent; the lone request streams; it finishes, 0.88 s, before the loaded one's first token, 0.96 s; the loaded one streams; both done). The tab's controller (`BCH.anim`, `32_js_bch_1core.js`) is now a stretch player (rollout rule 3a): each stretch plays its recorded frames at real speed, then holds so its step can be read; it plays on view, pauses off screen, stops for good on any control, and under reduced motion opens on the finished replay. The live caption is gone. The old caption's third phase ("both are streaming") never occurred in this recording; the steps now follow the data. The rest of the tab stays full width (a bench).

**Capacity planner.** "Change one thing" is a split: mode buttons and card right, the eight steps left (`pln-ansx`, each step's text rebuilt for the chosen deployment and setting), replacing the caption under the chart; it plays on view through `RD.anim`. The rest stays full width (a tool).

**Serving simulator.** Unchanged and full width: a lab of controls and charts with no animation (its controller in `31_js_sim_2util.js` has no caller since section 1 was retired).

**Kept 2D, and why**: the lifecycle timeline (a time axis), prefill against decode (bars and a busy fraction), the planner's memory bars (a number on an axis), the bench charts and the token replay (time axes). The only stage is the hero: every spatial mechanism of the topic (the engine step, the block pool, the radix tree, the router, the parallel layouts, speculation, sampling) already has its stage on the child that owns it, which the hero and the Go deeper lines link.

**Length.** Reading 29.0 core + 3.3 closed before, 34.6 + 3.3 after (230 words a minute, `html_utils/audit_pages.mjs`); the added minutes are the hero's step list (the map of which owner acts where, with figure links; the old boxes said less) and the two animations' step lists, which were script-drawn captions before and so not counted. Engine bench 38.4 to 39.1 and Capacity planner 11.1 to 11.9 for the same reason; Simulator 11.7 and Further reading 6.1 unchanged. Header: 35 min, plus 3. Still a map: nothing re-teaches a child.

**Ledger**: 640 units, core 508, depth 25, owned 47, fat 55, volatile 5; problems 0. Re-keyed 37 (the queue step, now in `sx-life`), 440 (the replay legend), 564 and 566 (the planner animation's heading and mode buttons, now in a split); added 639 (the hero) and 640 (child cards, key "Child page, about").

**Checks (2026-11-12)**: `sh html_utils/checkpage.sh`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0; `node src/check_stages.mjs` (new: the hero, the lifecycle, prefill and decode in both modes and the planner animation in all three modes at 1400 light, 920 light and 390 dark: autoplay on view, one list item per step, last step, flows stop off screen, nothing moves under reduced motion; the bench replay plays on view, one item per stretch, opens finished under reduced motion; splits two columns at 1400 in Reading, Engine bench and Capacity planner): problems 0; `python3 -I read/check_data.py`: OK; `node read/check_ui.mjs`: OK; `python3 -I bench/check_data.py`: pass; `plan/check_embed.py`: 0 failures; `node plan/check_plan.mjs`: 0 differ; `node sim/check/check_ui.mjs` at 390 dark and 920 light: clean. `sim/check/check_core.mjs` needs a reference dump from `dump_ref.py` and was not rerun (the simulator core is untouched).

## Rebuilt as lesson 0 (2026-12-16 course), 2026-12-20

**What changed and why.** The root is now lesson 0 of the inference and serving course (`course.md`): a from-zero Reading tab on the desk (vLLM 0.35.0, Qwen2.5-7B-Instruct in bf16, GPU 0 of the bench), built on the course's world (`world/`, figures from `world/world_draw.js`, cat into the page by `build.sh` with `WD=world`). The puzzle: one polar-bear request traced end to end and timed part by part; 9.73 ms per token against an 8.40 ms floor and 12.0 ms for a naive `generate()` server; a second user waiting 2.13 s; a static batch wasting 39 to 45% of its slots; the closing picture ("decode reads every weight once per step, so serving is sharing each read among as many users as the memory and the latency promise allow"). Nine core ideas, each a heading with its definition box, worked instance, slogan, tempting wrong idea, optional check, "So far" recap and a closed sources aside: the inference server; tokenization and the chat template; prefill and TTFT; decode and TPOT; streaming and detokenization; the memory floor; queueing; static batching; throughput and latency. Summary, formulas, terms table and the course list (lessons 1 to 12 and the read-last page; reused pages linked under their current titles and marked "being rebuilt", new ones marked "coming").

**New measurements** (`lesson0/`): `naive_server.py` (aiohttp around Hugging Face `generate()`, one worker, timed parts, SSE), `l0_runs.py` (the polar-bear trace on both servers, two users 1 s apart on both, CPU timings; 3 repeats; bench lock, owner inf-l0), `out/l0_runs.json`; `make_l0_data.py` writes `parts/22_js_l0_data.js` from `world/numbers.json`, `world/published.json`, `world/runs/naive_hf.json` and the runs (it regenerates the static batch's lengths from the world's seed and checks them). One value per quantity: the one-user desk numbers are `vllm.one.*` (9.728 ms), not the sweep's one-user run (9.713); the floor fraction is computed as 8.40 / 9.73 = 0.863.

**The old map moved to the Advanced tab** (`t-adv`, parts `30_tab_adv_*` and `30_js_adv_*`, moved with plain mv; anchors `#rd-s*` kept): every section, the 17-row lever table, the engines table, the three workloads and the interview rehearsal, each with a "Moves to" note, under an opening corrections box (input table counted in decode bytes: about 21.0 ms not 21.6; what "141 conversations" counts against 719 MiB; three cost-per-token conventions labelled; p99 against mean TPOT; versions; the $4.47 H200 price dated and flagged; links into the rebuilt hardware course). The 1.2 ms per extra sequence is corrected to 0.69 ms. The Serving simulator, Engine bench and Capacity planner stay as tabs, with notes (planner and simulator: what is stale and who takes them over; Engine bench: desk numbers where the world has them, otherwise "being re-measured on the desk in lesson N"). `sim/sim.py` and `plan/plan.py` are untouched (children import them). Further reading: titles and times of the hardware lessons and the children updated.

**Reading time** (230 words a minute, `audit_pages`): before, Reading 34 min plus 3 in closed details; after, Reading 32 min plus 9 in closed asides, Advanced 38 plus 3. The length is what the nine ideas need with one worked instance each; proofs, sources and At scale boxes sit in closed asides.

**Ledger** (`ledger.py check`: problems 0): 640 units; core 263, depth 270, fat 55, owned 47, volatile 5. The old Reading units moved to Advanced are now `depth` (245 relabelled); 28 keys were re-keyed where a moved or corrected sentence changed. 28 `fat` units hold real content (self-checks, interview questions, the retired simulator section 1's setup) that was already gone from the page before this rebuild (not in HEAD's page); listed for the read-last page.

**Checks**: `checkpage` fail=0; `term_order.py` 0 problems (`src/terms.json`, 43 terms); `read/check_data.py` OK; `read/check_ui.mjs`, `sim/check/check_ui.mjs` (390 dark, 920 light) and `check_stages.mjs` (repointed: the hero and the old animations on `t-adv`, lesson 0's trip on `t-read`) report no page problems but exit non-zero, only because the AI buddy's loader cannot fetch `kb_index.json` under `file://`; old anchors such as `#rd-s7` now open the Advanced tab (`99_js_tabs.js`); `bench/check_data.py`, `plan/check_embed.py`, `plan/check_plan.mjs` pass; `verify_layout` reports only the tool tabs' figures outside splits, unchanged from before.

## Review round 1 (2026-12-20)

Fix list `fix_r1.txt` (cold read, checker, expert), all 18 items applied after checking each against the runs and sources:
- Section 9: "Why it flattens" cut to the picture (the arithmetic fills up; past the 256 cap users queue; lesson 3 owns the detail). The FLOP split and the 256 against 1,024 default moved to a closed aside. "Closed loop" defined; 1,243 tokens a second in the text; the p99 over requests set apart from section 4's p99 of gaps.
- Clarity:
  - weights: 15.2 GB of files, 14.28 GiB on the card, 14.14 GB read per step;
  - the 152,064-row padded tables;
  - the floor is per decode step at one user;
  - why 39 prompt tokens take 14 ms;
  - the two worked requests kept apart;
  - "plain generate()" against the "naive server";
  - closed aside accounting for the 2.5x of a batch of 64 (estimated from totals) and for the batch of 8's 15.3 ms;
  - B's 51 ms;
  - the lesson 1 question reworded;
  - the decode loop stops after the last token.
- Errors:
  - curl: the notes are outside the JSON body (body validated with a JSON parser), and `-N` is added;
  - the MLPerf limits are per request at the 99th percentile; fp8 weights with TensorRT-LLM;
  - lesson0 runs used vLLM 0.35's default memory share (stated; timings unaffected);
  - Llama 3.1 70B fp8 is 70.55 GB per step with a bf16 output layer (14.70 and 1.84 ms), and the Advanced box is made consistent.
- Doubtful items, all applied: the tokenizer time is the client's; the 256 cap is for this card; DeepSeek's box adds "without speculation"; L2 is "the largest memory on the chip"; the v0.31 defaults (92%, 16-token blocks) are noted.
- Reading is now 35 min, plus 11 in closed asides; Advanced 39 plus 3.
- Checks:
  - checkpage fail=0; ledger 0 problems; term order 0; check_times 0 stale; `read/check_data.py` OK;
  - check_stages has only the buddy's `kb_index.json` fetch under `file://`.

## Review round 2 (2026-12-20)

Fix list l0/fix_r2.txt (cold read, expert and checker v2). All 19 items applied:
- Section 7 now defines the **engine step** in its main line (one forward pass whose rows are different requests: whole prompts being prefilled beside single newest tokens being decoded, each row attending to its own request's kept keys and values, the weights read once), with a static diagram beside it (`#l0-step`, `step()` in 23_js_l0.js; a drawing, not timed). B's extra wait is now 16.9 ms against A's 34.58 ms in the same run (two.desk).
- Section 9 uses it: tokens slow to 18.3 ms at 64 users because other users' prompts are prefilled in the same steps; "the memory" is pinned down as room for the kept keys and values, with the engine's 256 cap binding first. 1,024 is "most GPUs with 70 GiB or more (an H100)".
- Section 6: the floor is per step; the three ways below it per token, speculative decoding defined in the clause.
- Section 1 introduces both requests (measured 512/256: 35.1 ms, 2.5 s; polar bear: about 14 ms, 3.5 s). Section 2: tokens are pieces of the text's bytes. Section 3: forward pass takes the longer of read and arithmetic; prefill itself about 11 ms; ideal crossover 8.40 / 0.064 = about 130 tokens. Section 5: usage event only with stream_options include_usage. Section 8: padding to the batch's longest.
- Numbers: p99 about 10.0 ms; 70.55 GB (Advanced); about 5.8 s; summary "under a millisecond"; "twelve lessons after this one"; batch-of-8 aside rewritten: arithmetic and cache reads are tiny at 8 rows, the gap is the prompts' prefill (8 x 342 padded = 2,736 positions x 0.064 ms = at least 0.18 s, about 0.8 ms a step over 220 steps) plus plain PyTorch's padded-batch overhead. The lead's "about 1.1 ms a step" is not derivable from the run's data; the page says "0.8 ms or more".
- "What is still broken" question rewritten (no longer one the lesson answers); 0.5B defined; 57,344 bytes shown as 28 x 2 x 4 x 128 x 2.
- Item 19: published.json untouched; the 70B 14.70 / 1.84 ms derivation stays in the source note.
Terms: engine step, speculative decoding, measured request added (46 terms, 0 problems). Reading 36 min plus 11; Advanced 39 plus 3.

## Review round 3 (2026-12-20)

Fix list l0/fix_r3.txt plus the checker's three additions (l0/checker_v3.md via the lead).
- **The step-cost rule**, stated once in section 6: a step takes about the longer of the 8.40 ms read and its arithmetic, plus overhead; 0.064 ms per decode token (14.14 GFLOP), 0.059 ms per prompt token (13.05 GFLOP: the output layer runs only at the prompt's last position); they cross at about 131 decode or 142 prompt tokens (hardware lesson 4: about 143 for the 7B). Section 3's explanation of the 39-token 13.7 ms and the 512-token 33.1 ms moved there; section 3 keeps the measured facts, 0.065 ms labelled as the measured average (33.1 / 512; not the slope of TTFT, which is about 0.045 between 39 and 512 tokens, so the list's "slope" was not used), and a pointer. Reused by name in sections 7, 8 and 9.
- Section 7, from this lesson's run (make_l0_data.py now writes two.desk.join_gap, join_wait, gap_median and the per-token arithmetic): B waited 15.5 ms for the step in progress, then the 513-row joining step took 36.0 ms (A's one long gap; others 9.9 ms), about 30.3 ms of it arithmetic. The list's "about 33 ms is B's extra wait" was not used as written: B's extra 16.9 ms is that wait plus the joining step being slower than A's lone 33 ms prefill. Rows are token positions throughout (diagram and sections 7 and 8).
- Section 9: "mostly because", "about half the read"; closing names the binding limits (arithmetic, then the 256 cap), room for caches binding for longer requests (256 x 768 = 196,608 within 236,544); why an engine caps requests per step, in a clause.
- Section 6: the three ways lower cost per token, not each user's wait; the desk's 1.33 ms above the floor is not split (data does not support one).
- Card holds chip plus 32 GiB GDDR7; section 1's weight figures moved to a closed aside with 15.23 GB; "rough" defined in the opening; trip caption says the measured request was sent as token ids; opening's "step" pointed to section 4; section 5's naive server points forward; "slot" defined; add_special_tokens comment; batch-of-8 aside: about 0.7 ms or more of the 3.3 ms is prefill (2,736 positions at 0.059 ms), the rest PyTorch overhead; polar bear returns in sections 2, 3 and 5.
Terms 48, 0 problems. Reading 39 min plus 12; Advanced 39 plus 3.

## Review round 4 (2026-12-20)

Fix list l0/fix_r4.txt plus the checker's addition (checker v4). Raw reports of all four rounds are in src/review/ (local paths replaced).
- **Section 9 rebuilt**: main line is the idea (users raise throughput until each step's arithmetic fills, then the 256 cap; beyond it users queue), the input (users, closed loop), the measured effect as a table from the sweep (vllm.sweep.*), and the operating point for a p99 promise (64 users, 3,196 tokens a second). One closed aside holds the 64-user slowdown (12.5 answers a second, 6,390 prompt tokens a second, about 7 ms of each 18.3 ms step at 0.059 ms; plus 4.1 ms of decode arithmetic, past the 8.40 ms read and 1.4 ms of caches), why it flattens (FLOP split at 256), why a cap, room for caches (sweep server at --gpu-memory-utilization 0.9: 12.63 GiB, 236,544 tokens; this lesson's server at vLLM's default share: 264,192) and which p99.
- **Section 6**: definition is the floor and memory-bound only; the rule's read now includes the caches; the ways below the floor each stated correctly (batching lowers the server's cost per token; fewer bytes lower the floor; speculative decoding gives one user several tokens per step). Hardware lesson 4 comparison corrected: its 143 is a decode batch at 160 positions; it puts a 128-token prompt just under the ridge, which agrees with 142. The 39-token prefill: 13.4 ms as ids (vllm.one.ids_ttft_ms) less 1.96 ms front end, about 3 ms above the read, not split; text adds 0.6 ms.
- **Section 7**: B sent at 1,000.7 ms, A's tokens at 1,006.6 and 1,016.1, joining step 1,016.1 to 1,052.1: B missed a whole step, 15.4 ms of waiting (median of 3; out/l0_runs.json). Shared matrix products, own-cache attention, in a clause.
- **Section 8**: the lead's "the 2.5x is mostly the prompts read first" was declined: of the extra 4.67 s, prefill is at least 1.9 s and the decode steps' growth (12.0 to about 23 ms over 255 steps) about 2.8 s. The main line now says the steps took about 23 ms against 12.0 and what grows.
- Section 4: 9.73 ms is the median over 60 requests of each one's average gap; median single gap also 9.73 (vllm.one.itl_ms.median 9.726). Section 5's 346 against 359 moved to an aside. Figure 1: token ids, double comma fixed, titled as the measured request. Summary sentence matches section 9. 2.35 GB.
Terms 48, 0 problems. Reading 38 min plus 13; Advanced 39 plus 3.

## Review round 5 (2026-12-20)

Fix list l0/fix_r5.txt; reports saved in src/review/ (v5).
- Section 6 main line: floor, memory-bound (reading speed, not running out of memory), the step-cost rule with why the longer and not the sum (arithmetic and memory traffic overlap: the roofline's assumption, hardware lesson 4, "the time is the larger of the two, never their sum"), and one conclusion for section 3's prefills; the 13.4 / 14.0 / 13.7 ms reconstruction moved whole into a closed aside marked rough (vllm.one.ids_ttft_ms and text_ttft_ms spreads about 10%).
- Section 7 main line: one conclusion; the timeline moved to an aside. Missed step: vLLM 0.35 enables async scheduling by default with depth 2 (vllm/config/scheduler.py async_scheduling_depth default 2; vllm/config/vllm.py sets async_scheduling True when unset and supported), so the next step was planned before B was ready. 16.9 ms accounting: A 34.6 = about 2 front end + 32.6 prefill step; B 51.5 = 2 + 13.5 more waiting + 36.0; extra 13.5 + 3.4 = 16.9 (l0_runs.json, same run).
- Section 8: 23 ms labelled an upper-bound estimate from the total; why the step exceeds one read in one sentence; "prefills".
- Section 9: one main-line sentence on why tokens slow below the crossing. Aside rewritten from the sweep's gap distribution (vllm.sweep.c64.itl_ms median 12.09, p99 132.2): most steps read-bound; about one in 20 (estimated from 6,390 prompt tokens a second and the 2,048-token step budget) prefills and takes about 120 ms of arithmetic; averaged they lift 12.1 to 18.3.
- Item 5 declined: row 1 (102 tokens a second, 9.73 ms) is all from vllm.one (out_tok_s 101.75, tpot 9.728), not mixed with the sweep (101.9, 9.71); the text now says which run each row is.
- Figure 1 caption names steps by name and number matching the list; 346 aside moved before So far with a pointer; section 2 drops the 0.6 ms (within noise); padding reason (152,064 = 128 x 1,188, tensor cores); grouped-query attention clause; TTFT formula notes template and tokens are in the front end.
Terms 48, 0 problems. Reading 38 min plus 15; Advanced 39 plus 3.

## Review round 6 (2026-12-20): final polish

Passed (every section 4 or 5). Polish applied: section 7's main line splits B's extra 17 ms (13.5 ms waiting for an already planned step, 3.4 ms longer shared step); the aside says 32.6 ms is this run's client-clock prefill against the canonical 33.1 from vLLM's records. Section 8 main line and aside agree (64 tokens' arithmetic mostly hidden under the read; estimate: about 13 ms above read and caches, of which 3.6 ms was there at one user, so roughly 10 ms added by attention and PyTorch at 64 rows) and reconcile "nearly free" with every user waiting 7.77 s. The step-cost rule is named in the core idea of section 6 (opening and summary, still 9 ideas), the Formulas and the terms table (with engine step, closed loop, slot). Clauses: which table is looked up; why a prompt token skips the output layer; "the crossing" is not a target number of users; 1.33 ms explained where used; prefix caching named in the DeepSeek aside; 60 = 3 x 20; "the sweep" defined; section 9's 3.3 times slower with its closed-loop mechanism; "What is still broken" names prefill's cheapness as taken on trust.
Reader questions answered elsewhere, not on the page: how 512 rows of one request and 1 of another share a matmul without padding (flattened token rows; lesson 3); why reserve cache memory up front (lesson 4); TTFT at 64 and 256 users and random arrivals (lesson 5); multi-turn resends and context limits (lessons 1 and 4); what the 2 ms front end is made of (lesson 6). Reports of round 6 in src/review/.
Reading 39 min plus 15; Advanced 39 plus 3.
