# Visual ideas: built and rejected

Question the page keeps returning to: given a fixed KV memory and a step of fixed cost, which rule for "who runs, how
many tokens, where their cache lives" buys what, and how do you check it on your own server?

Scores 0 to 2 on: a quantity the reader moves; defaults reproduce a published figure (double); every input computable
(double); shows what a sentence cannot; corrects a misconception; measures the central question; absent elsewhere;
animation point (step by step, ideally against the method it replaced). Build cost subtracted.

## Built
| # | Idea | Where | Why it earns its place | Data |
|---|---|---|---|---|
| B1 | **One step for Orca's four requests, animated**: tensor batching (four separate passes, four weight reads) against selective batching (one [7, H] stack, split only for attention), counters for weight reads and tokens per pass | Reading s1 | Khalid's before/after pattern on the paper's own example (Orca Fig. 4 and 5); shows why the scheduler counts tokens | Orca paper |
| B2 | PagedAttention Fig. 2 redrawn from its printed labels (four kinds of memory) | Reading s2 | The three wastes named and sized; labels transcribed, segment order from the stacking | arXiv 2309.06180 |
| B3 | **Memory share holding tokens on real request lengths**: Max/Pow2/Oracle contiguous against paged at four block sizes, trace and max_tokens selectors | Reading s2 | Corrects "paging saves 60 to 80%" into "it depends on max_tokens against real answers": with Kimi's long prompts an oracle wastes 2%, a 16,384 reservation 55% | Mooncake traces, gen_frag.py |
| B4 | **Sixteen real agent requests through a prefix cache, five policies animated** (LRU tail first, LRU head first, FIFO, LFU, Belady), three cache sizes, cache drawn in eviction order, hits outlined, orphans counted | Reading s3 | The tie-break and the orphan problem are invisible in prose; a real excerpt (three tool-prompt families) beats an illustration | toolagent trace requests 11,890 to 11,905, gen_anim.py |
| B5 | Predict: does the Mooncake Table 1 reproduce on the released trace? | Reading s3 | Belief first; the honest answer is "same shape, 2 to 6 points higher" | Table 1 vs replay |
| B6 | **Reload or recompute calculator** (three models, five links, three prefix lengths) | Reading s4 | Makes the offload decision a ratio; shows reload wins by 4x to 40x except slow SSD on fast GPUs | parent planner, simulator roofline, bench pp512 |
| B7 | **Stall against TTFT per token budget**: M1 Pro measured (median and range of 3 runs) with the simulator's prediction, and the simulated H100 | Reading s5 | The chunked-prefill trade on a real engine, plus a check of the simulator on a new experiment | run_chunk.sh, gen_sched.py |
| B8 | **Two clients through FCFS, VTC and priority, animated over time**: per-request TTFT dots and stacked service per second | Reading s7 | Fairness is a time-series property; the same seeded requests under three policies | gen_sched.py fair_case |
| B9 | Eviction lab: hit rate against cache size, six policies, three traces, three units (blocks, tokens, GB for three models), table at a chosen size with share of Belady and orphans | Eviction lab s1 | Answers "which policy" and "how much memory" on a full hour of real traffic | gen_evict.py |
| B10 | Two-tier stacked bars with time saved per request | Eviction lab s2 | Turns hit rates into milliseconds for a chosen model | gen_evict.py replay_tiers |
| B11 | Published-vs-replay tables (Mooncake Table 1, FAST'25 Fig. 9 labels) and vLLM's real block pool as referee | Eviction lab s3, s4 | The lab's numbers are checked against both the authors and the engine | vllm_evict.py |
| B12 | Scheduling lab: chunk tables, budget sweep under steady traffic, two-client table, SJF chart, preemption table, check tables | Scheduling lab | Room for the full grids behind the Reading's single numbers | gen_sched.py, vllm_priority.py, regress.py |
| B13 | KV compression experiment: accuracy and perplexity against keep ratio for seven policies, freeable blocks, the needle's survival, which positions each policy keeps on one example | KV compression tab | The "cheap control" lesson on a real model, with the realisable saving beside the algorithmic one | kvc.py |

## Added and moved on 2026-10-23 (teaching contract)
| # | Idea | Where | Why |
|---|---|---|---|
| B14 | **Hero: one engine step** (token budget to scale, block pool with shared, scattered, cached and free blocks, host tier), static, labels carry their section | Reading top | The whiteboard picture the page elaborates; static because it is structure |
| B15 | **Paging stepper**: three illustrative requests in 48 slots, contiguous reservation against 4-slot blocks, counters for slots holding tokens | Reading s2 | Paging is owned here and had no mechanism visual, only bar charts of its result |
| B16 | **Preemption stepper**: one full pool under vLLM, SGLang and TensorRT-LLM rules | Reading s6 | Victim choice and reserve-at-admission are a before/after on the same input; shares the slot drawer with B15 |
| moved | B9, B10 (Eviction lab), B12 sweep and SJF charts (Scheduling lab), B13 coverage strip and freeable table (KV compression) | Reading s3, s4, s5, s7, s8 | Each proves one section's claim; tables and checks went into closed blocks |

## Rejected
- **A live JavaScript port of the eviction policies and the scheduler** with free sliders: everything is precomputed in Python from the checked code instead; a second implementation would need its own parity checks and adds nothing the grids do not show.
- **Rebuilding the parent's Serving simulator tab** (static against continuous, paged against contiguous animations): linked by name instead.
- **Keeping the three lab tabs** (2026-10-23): each explained one section's mechanism, so its visual moved beside the claim.
- **A per-head heatmap of all 28 layers x 8 KV heads** for the compression experiment: too dense at phone width; replaced by the coverage strip (share of heads keeping each position).
- **A block-size waste animation**: the trace calculator (B3) shows the same with real lengths; an animation of one request filling blocks would teach less.
- **SGLang radix-tree animation**: owned by the SGLang page.
- **Disaggregation and routing visuals**: owned by the distributed and production pages.
- **A KV-quantization quality sweep beyond one model**: one llama.cpp perplexity run per cache type is enough to anchor section 8; quantization formats are owned by Quantization and Precision.

## What the methodology lacked for this page
A rule for traces: when a published production trace exists, replay it before inventing workloads, report what the
authors' own tables give on the same file, and say plainly when the released file and the paper disagree (here the mean
input length: 7,590 in the report, 8,590 in the file).

## 2026-11-12: split layout and 3D stages (renderer v2)
Built: five 3D stages driven by this page's simulator (`sched/gen_scenes.py`, `out/scenes.json`), except the hero, which is the running example drawn to scale for the budget and schematic for the pool:
- Fig. 1 one engine step (budget tray to scale, requests flowing in, pool, host tier); replaced the static SVG hero.
- Fig. 2 static against continuous batching, eight requests on four seats, before/after in depth.
- Fig. 3 a 40-block pool with four block tables, shared system-prompt blocks, cached-free blocks and a next turn's prefix hit.
- Fig. 4 chunked prefill: three budgets as three lanes, each step a slab as long as it lasted; the decode users' tokens as dots.
- Fig. 5 admission and preemption in a 30-block pool with the waiting queue (newest-first recompute, thrashing).
Kept 2D (they read best flat): the selective-batching, paging and three-rule preemption steppers (now with step lists), PagedAttention Fig. 2 bars, trace waste bars, hit rate against cache size (log axis), reload-or-recompute bars, host-tier bars, measured tiers, the chunk budget scatter, the steady-traffic curves, the SJF curves, the coverage strip.
Widgets (more than 12 frames, the reader drives them, no autoplay, open on their last frame): the 16-request eviction replay and the two-client run.
Rejected: a 3D version of the three-rule preemption stepper (its 12 illustrative blocks read better flat beside the simulated Fig. 5); a 3D hit-rate surface (policy by size is a set of curves on a log axis).

## 2026-11-19 visual pass (3D step fixes)
- Fig. 1 hero (`40_js_sc_hero.js`): on phones (canvas under 520 px) the labels of steps 1 to 4 piled up ("step t" over R8, eight labels in one band). Under 520 px they are now short ("64", "R7", "R8", "R9", "R7 · 1,000", "R8 · 7,128") and the budget label sits above the tray's right end; the step list names the parts in full. Desktop unchanged.
- Fig. 4 (`43_js_sc_chunk.js`): on phones the three lanes' "12,000 left" labels stacked on each other; under 520 px only the lane in focus (else the front lane) carries it.
- Fig. 2 (`41_js_sc_cb.js`): on phones step 5 moves the camera close on the continuous lane, which left the faded static lane cropped at the right edge; under 520 px the static lane is left out at that step and returns at step 6.

## Lesson 4 rebuild (2026-12-20)
Reading figures: the desk card; reserved against used for 12 real chat requests (contiguous or pages, to scale); a 7-step pool of 24 blocks with block tables (illustrative stepper); preemptions against wave size with the N - 291 rule; token arrivals of preempted and untouched answers (a wave of 320); block names of two questions as a hash chain (same prompt or a date added); C's first token against blocks handed to a filler; the room in one picture (summary). Ideas not built: an animation of the free queue (LRU, unnamed blocks to the front) driven by the evict2 run; the stall inside one preempted stream split into readmission wait and recompute (needs vLLM's per-request event timestamps).
