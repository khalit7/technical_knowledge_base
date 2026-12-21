# Inside vLLM: the engine, step by step (lesson 6; formerly vLLM: inside the default engine): sources, scripts, checks

Child page of Topic: inference-and-serving. Everything is pinned to vLLM **v0.31.0** (2026-10-05, commit
db9527a46873454610df6dbedf79a36d6bf1a7f6), the same tree the parent's Serving simulator was checked against.
Ids and classes use the `vl-` prefix.

## Rebuilt as lesson 6 (2026-12-16 course), 2026-12-21
Lesson 6 of the inference and serving course (`../../src/course.md`, row 6), rebuilt in place: same folder, Notion id and site path. The Reading tab is new and pinned to vLLM 0.35.0 on the desk (Qwen2.5-7B-Instruct, bf16, one RTX 5090); the earlier Reading tab (pinned to v0.31.0, below) moved whole to the Advanced tab.

**Reading (`t-read`, ids `en-`)**: `20_read_a.html` (CSS copied from lesson 4 with `kv-` renamed `en-`, nav, opening: the puzzle figure, the setup, the ten core ideas, You need), `20_read_b` the process split, `20_read_c` the engine loop (one real step from the step log, animated), `20_read_d` the scheduler (join order, the 80-step strip at closed loop and at random arrivals), `20_read_e` the KV cache manager's three calls, `20_read_f` Model Runner V2, `20_read_g` CUDA graphs and the puzzle answered (`_cg_cause.html` is read by `l6_numbers.py` and filled into it), `20_read_h` async scheduling, `20_read_i` the knobs (with the backends figure), `20_read_j` metrics (the first logprobs reply), `20_read_k` kernels on new hardware (three failures, three causes), `20_read_l` summary, `20_read_z` close. JS: `27_js_l6_figs.js` (all figures); `22_js_l6_data.js` (`window.L6`) and `out/l6.json` are written by `code/l6_numbers.py`, whose `fill` map replaces every `@@key@@` (`build.sh` fails on an unknown or unfilled key). `01_head.html`, `02_split.html` and `21_js_rd_common.js` are lesson 4's copies.

**Advanced (`t-adv`)**: the old `20_read_a` to `20_read_k`, `20_read_z` renamed `30_tab_adv_*` (plain `mv`), nav `ad-nav`. Added: an opening box "What changed between v0.31.0 and 0.35.0" (Model Runner V2 the only runner since v0.34.0; 0.35.0 wheels on CUDA 13.2; block size 64 against 16 or 32; memory fraction; line numbers), a one-line "Extends Reading section N" under each heading; the "Correction to the old page" box retitled "What v0.28.0 changed".

**Runs (2026-12-21, under the bench lock, owner inf-l6)**: `code/l6_vllm.py` configs default, noasync, eager, piecewise (`runs/l6_engine.json`), wide (capture to 2,048 tokens, `runs/l6_engine_wide.json`), triton (`--attention-backend TRITON_ATTN`, `runs/l6_engine_triton.json`): each 256 users closed loop and random arrivals at 18 a second, 512 + 256 tokens, with vLLM's step log; `procs` (process tree, threads and memory at TP1 and TP2, `runs/l6_procs.json`); `code/l6_first_logprobs.py` (the first logprobs request's extra 83 to 95 ms, both orders, traced to `get_leading_space_marker`; `runs/l6_first_logprobs.json`). The save guard in `l6_vllm.py` refuses a file over 900 KB, which is why wide and triton sit in their own files. The step model (step GPU ms = a + b decodes + c prompt tokens + m [has a prompt]) is fitted in `l6_numbers.py`; it puts the arrival puzzle on FlashAttention 2's fixed price for a mixed step (24.6 ms; Triton 1.6 ms), not on CUDA graphs (wide and eager change it by under 1 ms). The packed-GQA mechanism behind it is stated as likely, not measured.

**Checks**: `checkpage.sh` fail=0; `ledger.py check` problems 0; `term_order.py` 0 problems (`terms.json`, 61 terms); `verify_layout.mjs` and `check_ui.mjs` (only the buddy's `file://` fetches fail, outside a server); the old `check_data.py`, `check_ui.mjs` and `check_stages.mjs` now point at the Advanced tab.

**Length** (`html_utils/audit_pages.mjs`, 230 words a minute):
| | Before (2026-12-21, the old page) | After |
|---|---|---|
| Reading, core | 9,335 words, 41 min | 9,190 words, 40 min |
| Reading, closed | 3,484 words, 15 min | 1,132 words, 5 min |
| Advanced, core and closed | (none) | 9,714 and 3,471 words, 42 and 15 min (the old Reading) |
| Further reading | 550 words | 616 words |

Reading stays near 40 minutes: it now teaches ten core ideas on vLLM 0.35.0 with desk measurements and two solved puzzles, where the old Reading taught v0.31.0 on a CPU; 2,350 words of closed asides went, and the old depth (function-by-function path, policies, knob and metric reference, release history, a first patch) is all in Advanced.

**Ledger**: 345 units: core 255, depth 53, fat 32, volatile 5; every unit's tab `t-read` became `t-adv`; keys of units 1 (the old subtitle, now fat), 2, 3, 141, 165, 192, 209, 239 and 240 updated; unit 291 (the old Further reading entry for this page) relabelled fat, replaced by the new Reading and Advanced entries. No units were added for the new Reading tab.

**Review round 1 (2026-12-21)**: cold read, checker and expert reports in `review/` (`coldread_r1.md`, `checker_r1.md`, `expert_r1.md`; paths scrubbed). Applied, each checked against the runs or the source:
- The mixed-step price is not fixed: it grows with the decoding batch's cached tokens (FlashAttention 2: -0.8 ms up to 40,000 cached tokens, 25.6 ms above 160,000; about 17.6 ms per 100,000 against 3.9 for a decode-only step; Triton within 2.5 ms of zero). New table in section 6 and a second fit in `l6_numbers.py` (`kv_model`, reproducing the expert's `kvdep.py` exactly); 24.6 ms is this workload's value at a median of 169,000 cached tokens (71%), not the expert's 64% (that is the whole run's cache median).
- The mechanism is FlashAttention 2's own head packing, `csrc/flash_attn/flash_api.cpp` L647 to L653 at 1b32c5c (read in the build tree), stated as what the source shows, no trace taken; why attention stays out of the piecewise graph for a mixed step; 28 query and 4 key-value heads (the model's config.json).
- The Triton server keeps up at 18 a second (batch never above 235 over 3 repeats, the expert's 231 is repeat 1; first token 161 against 325 ms, p99 0.38 against 3.52 s); ceilings compared in the closed loop, 17.7 against 16.3.
- The random run is compared over its window with the batch full (15.2 s of 38.8 s: 13.9 prompts and 15.2 answers a second); the opening and the puzzle figure use it; why prompts per step differ (admissions follow finishes; waves of about 2,048 / 512 = 4) is in section 3's main line; lesson 5's ceilings quoted; the step model's scope (compute-bound near a full batch, lesson 3's 155) and requests a second = 1,000 / GPU ms per request.
- Smaller: "the world" defined; which-is-which for 4,118 / 4,128 / 4,173; section 2's 253 requests and chunks; section 3's admission rule (cap, budget, blocks, L1540); why blocks are named before the step; the leading-space marker; CUDA events; the coordinator; TP2 memory; sm_80 against sm_120, the third library, Marlin, handles, CUDA_HOME, the kernel cache; the Transformers backend (registry.py L820, start-up log).
Reading after round 1: 10,445 core words (45 min), 1,244 closed (5 min); `terms.json` 61 terms.

**Review round 2 (2026-12-21)**: reports in `review/` (`*_r2.md`, paths scrubbed). The coordinator's decision applied: section 6 split, a new section 7, "The mixed-step price" (`parts/20_read_g2.html`, sections 8 to 11 renumbered, 11 core ideas; `_cg_cause.html` removed, its table now in section 7). Section 7: the price as a line (-4.5 + 17.6 ms per 100,000 cached tokens, zero near 25,000), the step model's set against the table's (169,000 against 136,000), head packing with a before/after figure (`flash_api.cpp` L647 to L653; `flash_attn.py` L697 to L719 and L1496 to L1502, read here), why no graph helps (eager loses throughput anyway), the puzzle closed in prompts' worth (tokens / 512: 3.42 and 1.79, so 16.0 and 14.5 a second; evenly spaced 12.5 against lesson 5's measured about 12.7, checked on lesson 5's page: its ceiling at 15 evenly spaced a second). Section 6 gained a graphs figure and the reconciliation with the hardware course's 4.66 us per kernel (likely, kernel count not measured). Also: the check answer (61.5 ms in fours), sm_80 against sm_86/89/120 (CUDA programming guide, binary compatibility, read), the opening's runs named and the average dropped (the window's prompts and answers differ because it starts just after the batch filled; aside), the Transformers backend and the TP2 memory to asides, section 3's two sentences plus an aside, section 8's clauses (`-cc`, GB10 at arg_utils L3027, FlashInfer, metric names point to section 10) and its which-is-which to an aside, Triton's 1-user lead stated as not measured, section 9's tokenizer cause in two sentences and the other-streams stall as likely, not measured, section 10's driver, runtime and compiler sentence. `l6_numbers.py`: `window()` returns prompt tokens and prompts' worth; `kv_model()` the intercept, zero crossing and the 8-or-more mixed median.
Reading after round 2: 10,810 core words (47 min), 1,694 closed (7 min); `terms.json` 61 terms.

**Review round 3 (2026-12-21)**: reports in `review/` (`*_r3.md`, paths scrubbed). Section 7 now opens with one logged step worked by hand (step 496 of the random run: 255 decodes and one 512-token prompt at 164,000 cached tokens, 78.1 ms against 55.2 ms predicted, so a 22.9 ms price; the line gives 24.3), then the price line and the decode slope's provenance (lesson 1's 0.034 ms per 1,000 tokens, checked on its page). Imprecise statements fixed: 3.42 "close to" the budget less the decodes (sections 3 and 7); random arrivals share the price about two to a step; graphs change mixed steps by about 1 ms (section 6). Also: the window behind 3.42 and 1.79 named (the step model's own mixed steps give 3.44 and 1.88); FlashAttention 2's code test and the FA3/FA4 note; 4.5 against 6 reads as likely L2 reuse, not measured; no stated reason for one call; holding prompts back not done by vLLM and not measured; the last settings column explained; the misconception (the decodes' attention slows, not the prompt's); section 6's piecewise clause and an aside (the hardware course's 4.66 us, the 0.36 ms CPU share against 1.0 ms saved, piecewise at 1 user, all likely); section 3's expectation, 250, 699 and the artefact clause; section 2's calls; section 4's free queue matched to lesson 4 (unnamed at the front, named at the back); section 1's I/O threads and TP2 room; section 10's event loop and the flag check against the world's run without it (9.71 ms); section 11's layers, major generation and the driver upgrade; the summary's section 10 reference; "answers' worth of answer tokens"; the loads list, the fits' agreement, the lone prompt and the second "Tempting" to asides. `l6_numbers.py`: the worked step, prompts' worth on the model's own steps, `async_c1_save`.

**Review round 4 (2026-12-21)**: reports in `review/` (`*_r4.md`, paths scrubbed). Random arrivals now have one number in the main line: 15.2 requests answered a second over the batch-full window (answer tokens / 256, counted like the closed loop's completions); the 13.9 prompts' worth and the whole-run 13.9 sit in section 7's aside. Section 7: 24.6 ms said to be the price line at about 169,000 cached tokens; 0.099 ms per decode against lesson 0's 0.064 ms of arithmetic; the tile named (64 query rows, the split kernel a paged cache uses, `flash_fwd_launch_template.h` L181); 3.9 called the joint fit's term, decode-only steps give 3.3 (`kv_dec_only`, so about 5.4 reads), 4.5 reads called approximate and inferred; a new aside "Why not two calls; why about 4.5 reads"; the settings table and the step model's prompts' worth to asides; Triton named as a backend. Section 3's expectation sentence fixed. Opening's setup to the aside, with why 18 a second. Section 1: A + DP + N for one GPU, the TP2 cache arithmetic, the thread counts, the split's consequences and the I/O threads to asides. Section 5: a request's slot is now its row (slot mapping kept). Section 6: how a full graph holds attention; the piecewise reason; Blackwell and the B200 (no stated reason). Section 9: the step model's 6.7 ms (11%) against the 9% gain in this lesson's runs; FlashInfer's price not measured; the defaults by card to an aside. Section 10: the tokenizer detail and the step log's timing to asides, the 4 to 10 ms not explained. Section 11: why pip's nvcc 13.0; the driver and data-centre paragraphs to an aside. Section 2's prompt pieces. The summary's terms table to an aside. Reading 45 min. `l6_numbers.py`: `kv_dec_only`, `kv_reads2`, `tr_save_ms`, `tr_save_pct`, `tr_req_gain`, `first_rest_lo/hi`.

**Review round 5 (2026-12-21)**: reports in `review/` (`*_r5.md`, paths scrubbed). Three errors fixed. (1) Random arrivals' main-line number is now 14.0 requests finished a second over the batch-full window (212 in 15.15 s, rebuilt from the step log in `l6_numbers.py`: a request finishes 255 steps after its prompt's last piece; 137,701 = 540 x 255 + 1), against the model's 14.5 (3% high); 15.2 decoded tokens / 256 and 13.9 prompts read a second to the aside; lesson 5's "about 14" named as the same kind of number. (2) The price is one number in the main line, about 25 ms; the aside gives 22.9 / 24.3 (worked step and line), 24.6 (the step model, which the line reaches at about 165,500) and 25.1 (the line at 169,000). (3) Section 11's At scale box holds the data-centre paragraph again. Section 7: head packing opens with a plain three-sentence picture (on-chip block reuse per tile, one row per head, one head per tile once a prompt joins), the code details in a new aside; the figure draws tile rows; the repeated decode-slope sentence removed; the fits aside reordered. Section 3: the price glossed at first use; the closed loop's window is not a steady state (263 finished in 449 steps, 0.59 a step, against 17% x 3.42); 32.8 against 33.1. Section 4: block names chain through the previous block's name; blocks are reference-counted. Section 5: back to lesson 3's "slot", with "slot mapping" marked as a different thing. Section 6: the wide and eager servers named; the B200's sm_100 against sm_120. Section 9: the price is about all of the gap (12.1% against 11.6%). Section 10: 79 of the 83 to 89 ms, first log-probability request only; the opening's delay is lesson 5's. Section 11: why CUDA 13.0 (no older wheel; nvcc 13.0 in the venv), no PTX in an sm_120-only build, CUDA_HOME per server process. Reading 45 min.

**Final polish (2026-12-21)**: reports in `review/` (`*_r6.md`, paths scrubbed). The "in fours" check answer now respects the budget: beside 255 decodes only 1,793 prompt tokens fit, so four prompts span two mixed steps, 25.3 + 30.0 + 24.6 / 2 = 67.6 ms, still under 70. The random share's 13.8 is said to come from the unrounded 24.59 / 1.788. Head packing: a worked count after the picture (packed, unpacked, 3.3 to 3.9 against 17.6, about 4.5 to 5.4 reads), "chunk" for FlashAttention's 128 positions (kBlockN), shared memory not L2. Section 3: the closed loop's own window finishes 12.6 a second (263 in 20.91 s), hence its whole-run 16.3 (512 in 31.39 s); 0.58 against 0.91 prompts a step explained by step lengths (46.6 against 65.3 ms). The decode-only 25.1 ms named apart from the price. Section 6: graphs' saving credited to launches and likely GPU gaps. Section 9: the price is about all of the 256-user gap; the 1-user lead separate, not measured. Sections 1, 5, 8, 10, 11: data-parallel copy and lock-step, the tempting sentence's actual error, staged writes, attention backend, 64 users not measured, word-start marker, minor version compatibility. The opening's caveats moved to its aside; the B200 duplicate in section 6's main line folded into At scale; the max_tokens case to an aside. Reading 45 min. `l6_numbers.py`: `pred_4b_ms`, `fours_left`, `p18_worth_x`, `m_mix_x`, `c256_win_fin_s`, `c256_win_sec`, `c256_dur_s`, the window step lengths and prompts per step.
Reading after round 3: 11,242 core words (49 min), 1,987 closed (9 min).

## Tabs (rebuilt 2026-10-23 to the teaching contract)
- **Reading** (`parts/20_read_a.html` to `20_read_k.html`; JS `21_js_rd_common.js` (the skill template: autoplay on view since 2026-11-12), `22_js_vl_path.js`,
  `23_js_vl_mr.js`, `24_js_vl_hash.js`, `25_js_s3.js` (the 3D renderer, a skill template), `25_js_vl_fill.js`, `29_js_vl_pr.js`, `31_js_step_1ui.js`
  (the stepper, data `200_js_vl_stepdata.js`), `32_js_knob.js` (the measured runs, data `201_js_vl_knobdata.js`), `40_js_sc_00data.js` (scene data
  from the recordings), `41_js_sc_hero.js`, `42_js_sc_step.js`, `43_js_sc_fq.js` (the three stages)): the idea in one screen (core sentence, Fig. 1,
  you need, new terms, closed provenance); 1 the request path (step animation) and sync against async scheduling (before/after); 2 the scheduler
  loop (Fig. 2); 3 the KV cache manager (Fig. 3), hash chains, then the recorded scheduler stepper (prefix caching off against on on the same
  arrivals, tight memory, big budget); 4 the model runners with the V1 against V2 toggle; 5 the knobs (with multi-LoRA) and the three measured
  sweeps; 6 the metrics with the 1-second time series and, closed, every exported metric; 7 upgrades (checklist open, release table closed);
  8 the eviction-metric patch, live; a closed interview rehearsal.
- **Further reading** (`39_tab_more.html`).

## Evidence and scripts
| Path | What |
|---|---|
| `stepper/record.py` | Runs inside `vllm/vllm-openai-cpu:v0.31.0-arm64`: the real engine (engine core in-process), `Scheduler.schedule` and `update_from_output` wrapped only to copy out the block pool, free queue and request state each step. |
| `stepper/run_trace.sh` | One container per scenario (`INF_DIR`, `VL_WORK` point at scratch folders; never in the repo). |
| `stepper/inputs/trace_*.json` | The raw recordings (pc_off, pc_on, nochunk, tight runs). |
| `stepper/build_trace.py` | Derives each step's events by diffing vLLM's own state, checks invariants (ref counts equal block-table holders; tokens within budget), writes the stepper data. |
| `knob/one.sh`, `knob/scrape.py`, `knob/session.sh` | One server run: start, wait for health, /metrics before and after, a scrape per second, the parent's `src/bench/scripts/loadgen.py`, stop; the session runs every configuration under the shared bench lock. |
| `knob/build_knob.py`, `knob/results/` | Compact results (summaries, scrapes, metric lists, process list, start-up lines with paths removed) and the Knob lab data. |
| `patch/apply_patch.py`, `patch/eviction_metric.diff` | The example contribution: a `vllm:prefix_cache_evicted_blocks` counter and its unit test. |
| `patch/tests_docker.sh`, `patch/tests_*.txt` | vLLM's own tests in the image: baseline 373 passed with the new test failing (AttributeError); patched 374 passed. |
| `inputs/release_v0.2*.md`, `inputs/pr_51726.txt` | Release-note highlights and the PR behind the batch-token correction, fetched 2026-10-08. |
| `check_ui.mjs`, `shots.mjs`, `check_data.py` | Puppeteer check: the two 2D animations play once in view and the recorded stepper does not (inverted 2026-11-12 from the old never-autoplay check), then every control and every stepper step (390 dark, 920 light); element screenshots; the page embeds exactly the built data and prose numbers match it (including the stepper and time-series lines written as static text). |
| `check_stages.mjs` | The 2026-11-06 rollout checks: the three stages and the two 2D animations play once in view, step to the end with one list item per step, stop off screen and under reduced motion; the stepper widget stays put; 13 two-column splits at 1400 px; scene labels do not collide at 1400 px; every number in the three step lists recomputed from `VL_STEP` and the free-queue model (whose queues must equal test_evict's assertions). |
| `viz_ideas.md` | Visuals built and rejected. |
| `ledger.json` | The knowledge ledger of the 2026-10-23 rebuild (`python3 html_utils/ledger.py check`: problems 0). |

Rebuild: `python3 -I stepper/build_trace.py`, `python3 -I knob/build_knob.py <raw knob dir>`, `sh build.sh`,
`python3 -I check_data.py`, `node check_ui.mjs <shots dir>`, `node check_stages.mjs [shots dir]`, and from the repo root
`sh html_utils/checkpage.sh technical_knowledge_base/systems_and_performance/topic_inference_and_serving/vllm`.

## Departures from the method
The stepper records the real engine rather than reusing the root's harness with a fake model runner, because a real model
gives real text in every block and a real chat template (which exposed the Qwen3 multi-turn cache miss).

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence and a new static hero (processes, the loop, the scheduler, the block pool, the GPU worker,
  with each knob drawn where it acts); "You need" links the owners of the mechanisms (Batching, KV cache and scheduling for
  continuous batching, paged attention and prefix caching as ideas; Long context's `#t-kv` for KV sizing); six new terms. The old
  "five sentences" box became the hero's numbered caption. Provenance (the CPU image, MD5 check, not-run list, the four Docker
  traps) and the project's history are closed blocks.
- **Lab tabs moved inline**: the Scheduler stepper is the end of section 3 (it shows the scheduler and the pool together), the
  Knob lab's sweeps sit beside the knob table (headline charts open, the other measures closed), the metrics time series in
  section 6, every exported metric closed in section 6, the live patched metric in section 8. Both tabs are gone.
- **New visuals for mechanisms that had none**: the free queue as the eviction policy (static annotated), V1 against V2 runner
  rows on the same event (toggle; V1's row moves verified in `gpu_input_batch.py` and `gpu_model_runner.py` at v0.31.0).
- **Absorbed from PEFT**: the vLLM multi-LoRA knobs (`max_loras` 1, `max_lora_rank` 16, `max_cpu_loras` defaulting to
  `max_loras`, read in `vllm/config/lora.py` at v0.31.0; the scheduler's max_loras skip at `scheduler.py` L911 to L922; buffers
  preallocated per `max_loras` x `max_lora_rank` in `lora/layers/base_linear.py`). They fit here rather than on LLM serving in
  production, because this page owns vLLM configuration; that page keeps why multi-LoRA batching works and its measurements, and
  the row links to its section 4.
- **No autoplay**: the template `21_js_rd_common.js` replaces the page's copy (which played each animation once on first view);
  the async card no longer plays on a mode switch; `99_js_tabs.js` is the template (key `vl-tab`, opens a tab named in the URL).
- **Closed or cut**: release table v0.28 to v0.32 closed (volatile, dated); V1 fallback list, the five-row V1/V2 table, four
  minor knobs, the diff and the contributing guide closed. Cut as fat: the Common mistakes table (every row restated a section;
  its two new facts, CPU offload as a connector tier and two servers' utilisation summing below 1, moved into sections 2 and 5),
  five of eight interview answers, wind-ups, the Reading summary line that repeated the Knob lab notes, the tab bar entries.

## Length judgement
| | Before (audit 2026-10-23) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 35.6 min | 33.9 min |
| Reading, closed details | 2.1 min | 14.7 min |
| Other tabs, core (stepper 2.6, Knob lab 7.9) | 10.5 min | 0 (moved inline) |
| Core total, excluding Further reading | 46.1 min | 33.9 min |
| Visuals drawn in Reading (svg, audit count) | 1 | 8 (plus the HTML-built stepper, request path and hash chains) |

Why about 34 minutes is right: the page teaches one real system end to end, and the core still carries what an engineer needs
to operate and read it: the request path and process count, the scheduler's admission and preemption rules, the block pool's
four operations and hash chain, the runner, eight knobs with their defaults at v0.31.0 and three measured trades, the metrics'
diagnostic table, and an upgrade checklist. About a fifth of the core words are now the stepper's, the knob sweeps' and the hash
cards' captions and data (each block's real text is shown), which were a click away before. What made the page long without
teaching (mistakes that restated sections, interview answers, release chronicle, provenance) is cut or closed.

## Knowledge ledger (`ledger.json`)
330 units: core 245, depth 53, fat 28, volatile 4 (the release table and the old page's release notes, kept closed here until
the tech-news pass). 310 drafted by `ledger.py init` from the old page; 20 added by hand for script-rendered visuals (stepper
summary, knob sweeps, time series, every-metric table, the live patched metric) and the new units (core idea, hero, free queue,
V1/V2 toggle, multi-LoRA knobs). Fat units carry a `note`. No unit is `owned:`: every mechanism unit here is about vLLM's own
code, and the generic concepts were already linked rather than taught.

## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js`,
`21_js_rd_common.js` (autoplay on view; replaces the never-autoplay copy), `99_js_tabs.js` (key `vl-tab`). The page's `#t-read .an-ctl` rules skip
`.stg-bar`; `build.sh` writes the em-dash detector's character as bytes. Removed: `23_js_vl_hero.js` (the static hero) and `23_js_vl_fq.js` (the
static free-queue diagram), both replaced by stages.

**No new runs.** The stages draw from what the page already embeds: `40_js_sc_00data.js` derives `window.VLS` from the recordings in
`VL_STEP` (Fig. 1: customer C in the prefix-caching-on run, admitted in step 4 with 64 of its 104 tokens cached in blocks 1 and 2, 42 of the
64-token budget used, finished in step 24; Fig. 2: step 4 of the prefix-caching-off run, A 1, B 24 and C 39 tokens, blocks 8, 9 and 10).
Fig. 3 (`43_js_sc_fq.js`) is a small exact model of the four operations as section 3 states them; its queues after the two frees equal the
assertions of vLLM's `test_evict`, and its last two steps (a hit, an eviction) are labelled illustrative. `check_stages.mjs` recomputes every
number in the three step lists.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | Top: core idea | split | **3D** `stg-hero` (Fig. 1): one request through vLLM, recorded counts, schematic layout | yes, 7 |
| Reading | You need, terms, provenance (closed) | full width | none | no |
| Reading | 1 Request path | split | 2D animation: lanes of functions | yes, 12 |
| Reading | 1 Consequences, predict | full width | none | no |
| Reading | 1 Async scheduling | split | 2D animation, two modes, 4 steps each | yes, 4 + 4 |
| Reading | 2 Scheduler loop | split | **3D** `stg-step` (Fig. 2): one recorded engine step | yes, 6 |
| Reading | 2 Preemption, admission rules, predicts, cost | full width | none | no |
| Reading | 3 Classes, operations | split | **3D** `stg-fq` (Fig. 3): the free queue in test_evict | yes, 7 |
| Reading | 3 Hash chain | split | 2D real block hashes (toggle) | no |
| Reading | 3 Two details, cost | full width | none | no |
| Reading | 3 Recorded engine | split | 2D widget (48 to 121 steps; opens on A2's admission or the first preemption, never plays by itself) | no (live caption on the left) |
| Reading | 4 Model runner | split | 2D toggle, V1 against V2 rows | no |
| Reading | 4 Fallbacks, CUDA graphs | full width | none | no |
| Reading | 5 Knob tables, per-hardware defaults | full width | tables | no |
| Reading | 5 Three sweeps | 3 splits | 2D bar charts, measured | no |
| Reading | 6 Metrics | split | 2D time series, measured | no |
| Reading | 6 Symptom table, every metric | full width | table | no |
| Reading | 7 Upgrades | full width | none | no |
| Reading | 8 A first patch | split | 2D live counter tiles, measured | no |
| Further reading | | unchanged (own reading time updated) | | |

Kept 2D and why: the request path is lanes of named functions with source lines (text in boxes reads best flat); the async timeline is a
timeline; the hash chains are real block text; the stepper is a long replay the reader drives (long-replay rule, case b); the V1/V2 toggle is
two row tables; the sweeps and the time series are charts. No 3D for CUDA graphs: the page measures nothing about them.

The async animation went from 12 per-event frames with a script caption to 4 explained frames per mode; the request path's script caption
became its 12-item step list (same words); the four-card "one call of schedule()" box became Fig. 2's step list (its preemption card a
paragraph after it); the unit-test predict became Fig. 3, whose steps state the answer.

### Length judgement
| | Before (2026-10-23) | After (2026-11-12) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 7,794 words, 34 min | 9,420 words, 41 min |
| Reading, closed details | 3,373 words, 15 min | 3,373 words, 15 min |
| Visuals in Reading (audit count) | 8 | 9 (3 of them 3D stages) |

The 1,626 extra words are step lists and their figure notes: 421 for the request path's twelve steps (the same words as its old
script-written caption, which the audit did not count), 440 for Fig. 1, 349 for Fig. 2 (less the 219 of the four-card box it replaces), 317
for Fig. 3 (less the 159 of the predict it replaces), 205 for the two async lists, and about 290 for the figures' titles, source notes and the
async introduction. No explanation was added besides these. If the page must shrink: the request path's list could
lose its source-line parentheses into a closed block, and Fig. 1's list could lose its section pointers.

### Knowledge ledger
344 units: core 257, depth 53, fat 30, volatile 4 (`ledger.py check`: problems 0). 14 units added for the step lists (note "added 2026-11-12");
keys reworded for 10, 29, 68, 69, 70, 73, 75, 121, 312 and 317; 123 and 124 (the unit-test predict's question and wrong options) are fat now;
the Further reading keys no longer start with a reading time (299, 301 to 310). The root's ledger (problems 0) and the three other ledgers keyed
on this page (PEFT, PagedAttention, LLM serving in production) still find their units.
