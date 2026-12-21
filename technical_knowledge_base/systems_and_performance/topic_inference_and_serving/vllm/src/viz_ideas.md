# Visual ideas: vLLM child page

The question the page keeps returning to: **what does vLLM's code actually do with my traffic, and which knob changes it?**
Scores 0 to 2 on: parameter to move, reproduces a source, computable from public/real data, shows what a sentence cannot,
corrects a misconception, measures the central question, absent elsewhere, animation (before/after). Build cost subtracted.

| # | Idea | Placement | Score | Status | Data |
|---|---|---|---|---|---|
| VL1 | **Scheduler stepper**: vLLM v0.31.0's real scheduler and block pool recorded while the real engine serves Qwen3-0.6B; every block's ref count and hash, the free queue in order, queues, the step's budget, request text; runs: prefix caching off and on (before/after on identical arrivals), big budget, tight memory | Own tab | 14 | built | `stepper/inputs/trace_*.json` from `record.py` |
| VL2 | **Request path animation**: one request through API server, ZeroMQ, engine core threads, scheduler, model runner and back, each step linked to file and line; counters for process hops and messages | Reading s1 | 11 | built | source at v0.31.0 |
| VL3 | **Sync against async scheduling** timelines (CPU and GPU lanes, GPU busy %) | Reading s1 | 9 | built (durations illustrative, mechanism from source) | core.py L670, vllm.py L592 |
| VL4 | **Real hash chains**: two requests' blocks side by side with their real SHA-256 prefixes and text; where they meet and part (found the Qwen3 template miss) | Reading s3 | 11 | built | stepper recordings |
| VL5 | Predict-then-reveal: process count, budget split, preemption victim, full-sequence admission, test_evict free order, MRV2 fallback, KV tokens from VLLM_CPU_KVCACHE_SPACE | Reading | 10 | built | source, unit test, server log |
| VL6 | **Knob lab**: max_num_seqs, chunk budget and cache size swept on the live CPU image, two repetitions each, load average recorded | Own tab | 12 | built | `knob/results/` |
| VL7 | Metrics time series from a 1-second /metrics scrape (running, waiting, KV usage, preemptions, generation rate) | Knob lab | 10 | built | scrapes |
| VL8 | Every exported metric, before and after a run, with what it tells you | Knob lab | 9 | built | /metrics |
| VL9 | The patch's diff, test results and the new metric live | Reading s8, Knob lab | 10 | built | patch/ |
| VL10 | Per-hardware default table for max_num_batched_tokens and max_num_seqs | Reading s5 | 8 | built (table) | arg_utils.py L2829 |
| VL11 | In-browser re-implementation of the scheduler | rejected: the root's Serving simulator already is one, checked against this code on 10 traces; this page records the real thing instead |
| VL12 | MRV2 persistent batch animation (row reordering V1 against fixed rows V2) | rejected for now: not runnable here (CPU uses V1) and the design doc's own figures cover it; a table instead |
| VL13 | GPU throughput charts of V1 against V2 | rejected: no independent measurement found; vendor figures only in release notes |

What the methodology lacked: a rule for recording a real system's internal state as the data of a visual (here: wrapping two
methods to snapshot objects each step). It worked well and is reusable for SGLang's radix cache.

## 2026-10-23 rebuild to the teaching contract
| # | Idea | Placement | Status |
|---|---|---|---|
| VL14 | **Hero**: static annotated diagram of the API server, the engine core (loop, scheduler, KV cache manager and block pool) and the GPU worker, each knob drawn where it acts (`23_js_vl_hero.js`) | Reading, top | built |
| VL15 | **Free queue diagram**: allocate at the head, freed unhashed blocks to the front, hashed to the tail, touch unlinks from the middle (`23_js_vl_fq.js`) | Reading s3 | built (blocks illustrative) |
| VL16 | **V1 against V2 runner, toggle on the same event** (B finishes, E joins): V1 fills the empty row then swaps rows so decodes come first, V2 writes one row and gathers (`23_js_vl_mr.js`) | Reading s4 | built; replaces the rejection of VL12 with a static toggle whose moves are V1's code (gpu_input_batch.py L326, L582; gpu_model_runner.py L1135) |
| VL1 | Scheduler stepper | moved from its tab to the end of Reading s3 | moved |
| VL6, VL7, VL8, VL9 | Knob lab sweeps, metrics time series, every metric, patched metric | moved inline: sweeps beside the knob table (s5, headline charts open, the rest in closed blocks), time series in s6, every metric in a closed block in s6, the live patched metric in s8 | moved |

## 2026-11-12 rollout (split layout, 3D stages v2)
| # | Idea | Placement | Status |
|---|---|---|---|
| VL17 | **Fig. 1, 3D**: customer C of the recorded prefix-caching-on run through the client, API server, engine core (scheduler with its queues and budget, block pool) and GPU worker (layers as glass plates), seven steps ending on where each knob acts (`41_js_sc_hero.js`) | Reading, top | built; replaces VL14 |
| VL18 | **Fig. 2, 3D**: one recorded engine step (prefix caching off, step 4): requests as bars, the 64-token budget filled loop 1 then loop 2, the block pool, the flat batch through the layers, the outputs (`42_js_sc_step.js`) | Reading s2 | built; replaces the four-card "one call of schedule()" box |
| VL19 | **Fig. 3, 3D**: the free queue in test_evict (5 asserted steps) plus a hit and an eviction (2 illustrative steps), blocks gliding between the queue and the request plates (`43_js_sc_fq.js`) | Reading s3 | built; replaces VL15 and the unit-test predict |
| VL20 | Request path and async timeline with step lists (`22_js_vl_path.js`) | Reading s1 | kept 2D: lanes of named functions and a CPU/GPU timeline read best flat; the async animation went from 12 per-event frames to 4 per mode |
| VL21 | 3D CUDA graphs captured per batch size against eager launches | rejected: the page measures nothing about graphs (the CPU image has none); a figure would be invented |
| VL22 | 3D V1 against V2 runner rows | rejected: a toggle between two row tables is flat; kept 2D (VL16) |
| VL23 | 3D for the recorded stepper (48 to 121 steps) | rejected: a long replay whose outcome the reader drives; kept a 2D widget (no autoplay) that opens on A2's admission or the first preemption |

## Lesson 6 Reading tab (2026-12-21; the rows above now describe the Advanced tab)
| Id | Idea | Section | Decision |
|---|---|---|---|
| L6-1 | The puzzle: predicted GPU ms per request at 4.4, 1.8 and 1.0 prompts a step, stacked decode share, its prompt, the fixed price | opening, 6 | built (2D bars; same data in section 6) |
| L6-2 | Process split, TP1 against TP2, measured threads and memory | 1 | built (2D boxes) |
| L6-3 | One turn of the loop on a real logged step | 2 | built (animation: the change of stage is the point) |
| L6-4 | 80 logged steps as bars, closed loop against random arrivals | 3 | built (static strip with a toggle) |
| L6-5 | The KV cache manager's three calls in one step | 4 | built (static) |
| L6-6 | Scheduler output against the GPU slot tables (Model Runner V2) | 5 | built (static) |
| L6-7 | Async scheduling timeline, without and with | 7 | built (two-step animation) |
| L6-8 | Attention backends at 1 and 256 users | 8 | built (bars, world numbers) |
| L6-9 | Six first replies, client against vLLM's TTFT | 9 | built (bars) |
| L6-10 | 3D of anything above | | rejected: no depth carries information here |
| L6-11 | CUDA graphs worth: ms per token at 1 user, default, piecewise, eager | 6 | built (bars), review round 2 |
| L6-12 | Head packing before and after: 7 query heads in one tile reading each cache block once, against a tile each | 7 | built (toggle, drawn from flash_api.cpp, not traced), review round 2 |
