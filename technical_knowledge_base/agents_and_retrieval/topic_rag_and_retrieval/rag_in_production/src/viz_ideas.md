# Visual ideas for lesson 19 (2026-12-24)

| # | Idea | Where | Status | Why |
|---|---|---|---|---|
| L1 | The source and its five copies at three moments: before the edit, after it, after the repair | 1 | built, three buttons | which copies are wrong is a state, not a movement |
| L2 | One sync pass: stored hash beside new hash, row by row | 2 | built, steps | the comparison, and the one row that differs, is the idea |
| L3 | 40 edits as dots on one time axis, under a pass per 60 s, per 10 s and a queue | 3 | built, static | "half the interval" can be seen |
| L4 | Claims found while vectors are replaced, two crossing lines; second mode: a flat line and one step up | 4 | built, steps in two modes | the dip is the argument against overwriting |
| L5 | Eight places that hold a deleted note, after each step | 5 | built, steps | hidden, then gone, place by place |
| L6 | One question about pay under four protections, with the real passages and answers; bars of leaks | 6 | built, buttons and bars | the passage in the prompt decides |
| L7 | A planted sentence on its way from the note to the answer | 7 | built, steps | it is just text in the prompt |
| L8 | One square per test question, under four faults | 8 | built, buttons | the open set hardly sees a missing filter |
| L9 | Bars of the two planted orders | 7 | removed | repeated the table beside it |
| L10 | 3D stages of the old Reading | | kept in Advanced | too many parts at once for a first reading |

# Before the course

# RAG in production: visual ideas (built and rejected)

The question the page keeps returning to: what goes wrong after launch that no notebook evaluation shows, and what does each fix cost? A visual earns its place when it makes one of those failures measurable on the running example.

Scores 0 to 2 on: a quantity that moves with a reader's knob; reproduces a stated figure; computable from real data; shows what a sentence cannot; corrects a misconception; measures the central question; absent from neighbours; can animate a before/after (counted double: reproduce, computable).

| # | Idea | Score | Placement | Status | Notes |
|---|---|---|---|---|---|
| 1 | Backfill trap: the same 300 claims through an in-place backfill (MiniLM to bge-small, 10% steps) against a dual index with an atomic switch | 13 | Reading, section 3 | built | Before/after animation on the same input; real nDCGs at every step; the misconception is "same dimensions, so it works". |
| 2 | Access stepper: one question through rule-in-prompt, rule + claimed authority, and filter-at-retrieval, with the real model answer and the leaked fact highlighted | 12 | Reading, section 5 (was the Access lab tab; moved 2026-10-24) | built | Step animation (question, retrieval, prompt, answer, verdict); constructed corpus, labelled. |
| 3 | pgvector RLS matrix: 5 users x 8 modes (rows returned, recall, empty results, forbidden rows) plus the two query plans | 11 | Access lab | built | Shows "secure but incomplete" (reused plan) and owner bypass; data from a real database. |
| 4 | Semantic-cache replay with threshold and model knobs, stacked hit kinds, result-cache nDCG, worst examples | 11 | own tab | built | Differs from the Caching page's Quora/PAWS lab: RAG claims with opposite verdicts; result cache vs answer cache. |
| 5 | Similarity histogram of opposite-verdict vs same-verdict claim pairs | 9 | Reading, section 8 | built | One picture of "no threshold separates them". |
| 6 | Latency waterfall from measured stages with knobs (embedder, device, search, reranker and K, generator and k, output tokens, cache hit) and a check line against the end-to-end run | 12 | own tab | built | Defaults reproduce the measured end-to-end configuration (sum of stages vs measured, residual shown). |
| 7 | TTFT against prompt length for two generators | 8 | Latency tab | built | Measured sweep 256 to 8,192 tokens. |
| 8 | Cost calculator from dated published prices, with self-host break-even | 10 | own tab | built | Defaults reproduce the Reading's worked example by construction; JS formulas mirrored in cost_model.py and recomputed in check_data.py. |
| 9 | Freshness lag calculator (poll interval, queue, embedder throughput, store visibility) | 7 | Reading, section 2 | built | Throughputs measured by the setup; visibility defaults from docs. |
| 10 | Purge table: text and vector bytes in table, index and WAL files after DELETE, VACUUM, VACUUM FULL | 9 | Reading, section 4 | built | Real file inspection; corrects "DELETE erases". |
| 11 | Golden-set power curves by size for five changes | 9 | Reading, section 10 | built | Paired t-test over 2,000 draws per size. |
| 12 | Best-match similarity drift chart for three query sets | 6 | Reading, section 10 | built | Label-free monitor. |
| R1 | Animated request timeline with concurrent users and queueing | 5 | | rejected | Would need a load test on a shared laptop; numbers would describe the laptop, not the design. Capacity belongs to Capacity planning and LLM serving in production. |
| R2 | Qdrant payload-filter run beside pgvector RLS | 5 | | rejected | The Vector indexes page already measured Qdrant's filtered path (recall 0.998 with the graph forced); repeating it adds nothing. |
| R3 | Sharding simulator (fan-out, tail latency) | 6 | | rejected | Would rest on assumed latency distributions; the Tail at Scale arithmetic is stated in prose instead. |
| R4 | Content-hash change detection animation | 6 | | rejected | Owned by the ingestion page's Re-indexing lab; linked. |
| R5 | Freshness lag measured in Qdrant with wait=false | 4 | | rejected | A small-collection timing on Docker for Mac would mostly measure the VM; docs quoted instead. |

What the methodology lacked for this page: operational failures have no published figure to reproduce, so most visuals are measured demonstrations of a failure and its fix on the running example; "reproduces a stated figure" was replaced by "reproduces the page's own end-to-end measurement" (waterfall) or "the Reading's worked example" (cost).

## 2026-10-24 rebuild to the teaching contract
| # | Idea | Placement | Status | Notes |
|---|---|---|---|---|
| H | Hero: the write path and the read path sharing one index, the access filter highlighted inside the search, one request's time (end-to-end p50) and cost (worked example) as bars to scale | Reading, top | built | Static annotated diagram (`25_prd_hero.js`); the whiteboard picture the page elaborates. |
| 13 | Freshness lag as a stacked bar of its terms | Reading, section 2 (inside the existing calculator) | built | Shows which term dominates as the knobs move. |
| 14 | Every copy of one passage, the forgotten ones marked | Reading, section 4 | built | Static grid; structure, so no motion. |
| 15 | Worked-example cost per query by stage, to scale | Reading, section 9 | built | From `cost_model.py`'s defaults; the calculator tab keeps every knob. |
| moved | Access stepper (2, 3), latency waterfall and TTFT chart (6, 7), semantic-cache replay (4) | Reading, sections 5, 7, 8 | moved | Each explains one mechanism, so it sits beside its claim; tables of every case are in closed blocks. Animations no longer start on a mode or question switch. |
| kept | Cost calculator (8) | own tab | kept | A tool for the reader's own system, used by sections 7 and 9. |
| R6 | A real image (dashboard or hardware photo) | | rejected | The page is about operations and mechanisms; no physical object or canonical figure would teach more than the diagrams. |

## 2026-11-06 rollout (split layout, renderer v2)
| # | Idea | Placement | Status | Notes |
|---|---|---|---|---|
| S1 | Fig. 1: write and read paths on one index, time and cost towers per stage | Reading, top | built | Replaces the static hero SVG; real p50s and worked-example costs. |
| S2 | Fig. 2: one edit travelling to the index, stale answers until visible, lag terms to scale | Reading, section 2 | built | Driven by the freshness calculator. |
| S3 | Fig. 3: rule in the prompt against filter at retrieval on the constructed corpus | Reading, section 5 | built | Replaces the HTML access stepper; real top 4s and real answers. |
| S4 | Fig. 4: an RLS policy filtering after an HNSW scan, then iterative scans | Reading, section 5 | built | Measured rows and recalls; candidate groups illustrative at measured shares. |
| R7 | 3D backfill (index cells flipping, query flows only to own-model cells) | | rejected | The point is the nDCG curve over the backfill; the 2D grid plus curve shows it. |
| R8 | 3D latency waterfall or cost bars | | rejected | Numbers on one axis; Fig. 1's towers already give the shape, the waterfall stays a 2D calculator. |
