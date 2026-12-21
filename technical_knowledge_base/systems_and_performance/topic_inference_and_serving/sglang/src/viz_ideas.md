# Visual ideas: SGLang child page

Central question: what does SGLang do with the KV cache that vLLM does not, and does it show up in measurements?

| # | Idea | Placement | Score (0-2 each: parameter, reproduces, computable, beyond a sentence, corrects a misconception, central, absent elsewhere; x2 on reproduce and computable) | Status |
|---|---|---|---|---|
| SG1 | Eight toy requests through the radix tree, then through hash blocks of 4: match, split, lock, insert, evict, to token scale, with counters (reused, evicted, nodes or blocks, slots) | Reading s2 | 2,1x2,2x2,2,2,2,2 = 17 | built (before/after animation) |
| SG2 | Same traces, two caches: share reused per trace at a chosen pool | Reading s3 | 2,2x2,2x2,2,2,2,2 = 18 | built |
| SG3 | Radix lab: trace x pool size, live; hit share against pool size curve; per-request difference strip | Tab | 2,2x2,2x2,2,2,2,2 = 18 | built |
| SG4 | Queue policies over 10 arrival orders (mean and range) | Reading s4 | 2,1x2,2x2,2,2,2,2 = 17 | built |
| SG5 | Scheduling lab: four policies on one queue, round-by-round animation with the queue order and cached share of each document, fcfs against lpm on the same input | Tab | 2,1x2,2x2,2,2,2,2 = 17 | built (before/after animation) |
| SG6 | Overlap loop: CPU and GPU lanes for five steps, plain against overlap, durations derived from the M1 runs | Reading s5 | 1,1x2,2x2,2,1,1,2 = 14 | built (before/after animation) |
| SG7 | SGLang on the M1: bug reproduction table, split-prefill numerics, policies, cache on/off TTFT by turn, overlap, JSON schema | Tab | 1,2x2,2x2,2,2,2,2 = 17 | built |
| SG8 | InferenceX trade-off curves (throughput per GPU against per-user speed) for both engines, per GPU, precision and prompt length, with matched-concurrency table and the vendor-claims table | Tab | 2,2x2,2x2,2,2,1,2 = 17 | built |
| SG9 | Router simulation (cache_aware against round robin on N replicas) | - | belongs to LLM serving in production, which measures a real router | rejected (owned by a sibling) |
| SG10 | Jump-forward compressed-FSM animation | - | the feature was removed in v0.4.4; would teach something no current release does | rejected |
| SG11 | DeepSeek 96-GPU deployment diagram with numbers | - | vendor numbers only, nothing to move; a table carries them | rejected (table instead) |
| SG12 | HiCache tier simulator | - | needs bandwidth and hit models not measured here; Batching child owns offload tiers | rejected |
| SG13 | Grammar token-mask visual over Qwen3's vocabulary | - | a static fact; the measured overhead says more | rejected |

Inspiration: the RadixAttention launch post's nine-step tree figure (LMSYS 2024-01-17), the SGLang paper's Theorem 3.1, InferenceX's dashboard (throughput per GPU against interactivity), the root's Serving simulator validation approach (port checked step by step against the real classes).

What the methodology lacked here: a rule for when the product under study is buggy on the test platform. Done here: reproduce, find the upstream issue and fix, apply it, report both states, and add a correctness check (A/B/A greedy) before timing anything.

## 2026-10-23 rebuild
| # | Idea | Placement | Status |
|---|---|---|---|
| SG14 | Hero: one request through a deployment, the tree mapping token runs to KV slots, every part labelled with its section | Reading top | built (static annotated) |
| SG15 | Constrained request path: compile once per schema, mask each step, sample, advance | Reading s6 | built (static annotated; the mask mechanism itself is Sampling and decoding's) |
| SG16 | Cache-aware router decision: imbalance, longest prefix, 0.3 threshold, least loaded | Reading s8 | built (static annotated) |
| SG3, SG5, SG7, SG8 | The four labs | Reading s3, s4, closed blocks, s10 | moved inline from their tabs |
| SG2, SG4 | Static bars of the two results | - | removed: the inline labs show the same result and their captions keep the numbers |
| SG17 | Jump-forward before/after on a JSON answer | - | rejected again: feature removed in v0.4.4 |

## 2026-11-12 rollout (split layout, renderer v2 stages)
| # | Idea | Placement | Status |
|---|---|---|---|
| SG18 | Fig. 1, 3D: one request (toy customer B) through router, TokenizerManager, Scheduler (queue and tree on the CPU), KV pool on the GPU, DetokenizerManager; camera in close per step, flows along the request's path | Reading top | built; replaces SG14 (the static SVG hero) |
| SG19 | Fig. 2, 3D: the eight toy requests through the radix tree, nodes laid along token positions and fanned out by branch, the 40-slot pool behind, the request's prompt as a strip of cached and computed tokens, evicted leaves as red ghosts | Reading s2 | built; SG1 stays as the tree-against-blocks widget beside it |
| SG20 | Fig. 3, 3D: one queue of 16 questions on 5 documents, fcfs and lpm lanes side by side, round by round, cached documents as blocks, computed twice marked | Reading s4 | built; SG5 stays as the widget for every setting and all four policies |
| SG21 | Overlap loop in 3D (CPU and GPU lanes as stacks) | - | rejected: a timeline reads best flat; the 2D animation got a step list instead |
| SG22 | Router decision tree in 3D | - | rejected: a flowchart is flat; LLM serving in production owns the measured routing stage |
| SG23 | DeepSeek large-scale deployment in 3D (prefill and decode pools, EP over nodes) | - | rejected: Distributed and disaggregated serving owns EP and PD with its own stages; this page has vendor numbers only, kept in a table |
| SG24 | InferenceX curves and the hit-rate cliff in 3D | - | rejected: log-axis curves read best flat |

## 2026-12-21 lesson 7 Reading tab

- Opening: token arrival strips, three streams per engine at 64 users (steady-state wave), red for gaps of 100 ms or more: shows vLLM's repeated short pauses against SGLang's one long one before any number.
- Section 1: two process columns plus a stacked memory bar per engine (weights, KV, the rest).
- Section 2: five-step stepper of the radix tree on the first requests of the conversations trace (insert, match, split, lock, evict), the step list on the left lit with it.
- Section 3: reuse bars with room (three servers), one turn drawn block by block, and a per-request strip with a scarce cache (all-or-nothing against partial hits).
- Section 4: reuse and time bars per queue order, 96 and 192 questions as modes.
- Section 5: three modes of what a step carries when a prompt arrives (vLLM mixed, SGLang prefill-first, SGLang mixed).
- Section 6: five-server bars for first token, p99 gap and longest gap, random arrivals and closed loop as modes.
- Section 7: router stepper over three example requests (gate, least uncached work, pressure guard).
- Summary: one request through SGLang, each stage tagged with its section.
- Not done: an interactive router with sliders (the rules are simple enough as three cases); a 3D view (no depth to carry).
