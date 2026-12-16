# Curriculum: from understanding to a teaching plan

How to turn what you learned into a plan Khalid approves: the spine, one running example, what the root compares and what children own, which labs to build, what to measure, and how to propose children.

## The spine
Pick one sentence that the whole topic hangs on, usually a journey or a single object followed through the system. Spines that worked:

| Topic | Spine |
|---|---|
| swe-and-system-design | follow one request as the system grows from 1 user to 10M (an LLM product) |
| databases | one app's data from a file to a fleet (a chat product: users, chats, messages) |
| math | follow one prediction through one training step of a tiny next-token model |
| operating-systems | follow one training job through the OS |
| protocols | follow one LLM request on the wire (DNS, TCP, TLS, HTTP, SSE, auth, MCP) |
| rl | one gridworld grown lesson by lesson, from a known 4 x 4 grid to too many states, fog and an LLM writing the route as tokens (2026-12-16; it replaced "one target, many estimators", an expert's summary that made a poor spine for a newcomer and now lives on the synthesis page) |
| evaluation | eval as an instrument (layers, who grades, calibration, statistics, failure modes) |
| programming-languages | one program, four languages; philosophy-first design space with Python as the reference column |
| generative-and-multimodal | the topic's own order from zero (families, latents, diffusion and flow, the text-to-image system, encoders, VLMs, native multimodal, video and audio, evaluation, choosing), with the comparison axes in section 0's table |

**For a from-zero topic the spine is a concrete object or journey, never an abstraction or a comparison axis.** Order the lessons by prerequisite, each solving a small but complete version of the real problem, each new method arriving as the fix for a failure the reader has just seen. The unifying abstraction ("every method estimates one target") is a conclusion the reader reaches; it belongs on the synthesis page and in each lesson's closing summary, not at the start. Use comparison axes as the organiser only when the things compared are already known. Two spines can combine (benchmarks: how to read a benchmark number, plus the families in brief).

## One running example
One small, concrete object every section, lab and child page uses, so before/after comparisons share an input and numbers line up across pages. In a course it is a **running world that grows**: each lesson changes one thing about it (a slippery floor, a hidden model, a cliff, too many states), so the reader always holds one picture and sees each new method against the last. Guest examples are fine when they make one point better, introduced as guests; Silver uses one main world family plus guests (Driving Home, AB, blackjack). When Khalid learns a topic for an application (RL for LLMs), the running world has one small bridge example in that application, used in every lesson's application box.
- **Small and runnable**: it trains or runs on the build machine in minutes (CPU, or a GPU under the bench lock).
- **Public and licensed**: dataset URL, licence and sha256 recorded; open models with revision and licence.
- **Deterministic**: fixed seeds, splits and batch order, so a rerun reproduces it bit for bit where possible.
- **It exercises every lab**: its queueing, launch, failure and checkpoint I/O (ML infra); its functions for jit, grad and vmap, and its weights for sharding (JAX).
- **Defined once** by a setup agent in the root's `src/data/README.md` (shared code, manifest, smoke-test times); every lab and child reads it first.

**Names in the running world must not collide with the subject's notation** (2026-12-16): the RL room first named its cells A1 to D4 like a chessboard, and "S_1 = A1, A_1 = right" read as nonsense because A_t is the action; cells became lowercase a1 to d4 (as in chess notation). Before writing the world's spec, list the subject's standard symbols and pick names, colours and labels that cannot be read as them; say once on each page which letters are names and which are variables.

Examples that worked:
- **JAX**: a tiny decoder LM written twice (PyTorch and Flax NNX) with identical weights, equal to float rounding over 500 steps.
- **Generative**: Fashion-MNIST for the tiny models, plus 16 fixed colour test images run through SD 1.5, CLIP, SigLIP 2 and SmolVLM.
- **ML infra**: a tiny GPT under DDP on gloo, submitted the same way to Slurm, kind and Ray, with identical loss on all three.
- **Others**: a Common Crawl slice with the same URLs in FineWeb and DCLM (data curation); SciFact (RAG); a small repo with two planted bugs (agent harnesses).

## Root breadth, child depth
- **On a from-zero topic (a course)**: the root is lesson 0, each child a lesson in prerequisite order, and a synthesis page read last owns the comparison, the unifying pictures and the data that spans all lessons ([../page-kinds/topic-root.md](../page-kinds/topic-root.md)). The rest of this section describes a map root, for a topic he already works in.
- **The root owns** the comparison, every cross-cutting concept needed to read it, and data that spans all children: atlases, maps, benchmarks, prices.
- **A child owns** one specific thing in depth: a lab, a family, a stage, a technique, a tool.
- **A concept that explains an axis is not a child page**; it lives in the root. Khalid folded Mixture-of-Experts, reasoning models and release history into Topic: llms (now Topic: llm-landscape) for this reason. When a mechanism grows into a subject of its own it can move again: on 2026-10-18 the MoE tab became the Mixture of experts child of the new Topic: llm-architecture. When the children are stages or techniques, keep them as children and compare them on the root.
- **Neighbouring topics own their subjects**: list the live pages that own them (from `pages.json`) in the plan and in every brief, and link instead of repeating. Draw the line when two topics touch; for evaluation and benchmarks the line was "how do I measure my system" against "what is measured and how to read a score".
- **Prerequisites**: for the root and each child, list its strict prerequisites (live pages, or siblings, a reader cannot understand it without; transitively reduced) in the plan. They become each page's "You need" line and its `prereqs` in `pages.json`, which place it on the learning map.

## Labs: what to build and measure
A root usually gets three to six lab tabs plus one map tab (Tool map, Model map, Protocol atlas, Chip atlas): a filterable, dated table with status (alive, deprecated, archived), licence and a one-line verdict, plus a "which tool for which job" picker.

Each lab is one subject of the spine, run on the running example, with:
- **at least one before/after animation on the same input** where it fits: the same queue before and after backfill; the same noise through 1, 4, 20 and 50 sampler steps; the same weight matrix before and after sharding on a 2x4 mesh;
- **deterministic results first**: counts, compiled HLO, configs, logs, which job ran where, numerical equality. They need no caveat and are the bulk of a lab;
- **timings labelled rough** and repeated (shared machine, threads, priority);
- **published numbers kept apart**, labelled as [../evidence/sourcing.md](../evidence/sourcing.md) says;
- **real code that ran**, its script kept in `src/<lab>/`, its output pasted from the run.

Before planning a run, ask what the reader learns that the published number or a cheap toy does not ([../evidence/local-runs.md](../evidence/local-runs.md)). Good reasons to measure:
- **see inside**: a jaxpr, a query plan, an attention map;
- **reproduce a failure**: a retry storm, a NaN, a scheduler stuck pending;
- **compare on one input**: DDPM against DDIM;
- **catch a published number that does not hold**: Mochi's 128x compression came out at 96.

Size each lab's embedded data from the start (whole root under about 1.5 MB; on the generative root each remaining lab was given 120 KB).

## Proposing children
Present the child list with the root plan or right after the root, as Khalid prefers (ask once).
- **Titles**: exact and descriptive, often "Subject: a, b and c" ("Slurm from zero: allocation, gang scheduling, fairshare and preemption"). The title in the folder README and `pages.json` is the one published.
- **One line each**: what it owns, how it goes deeper than the root's lab, its labs.
- **Reuse existing pages**: name the existing page each new child replaces or extends. Name which pages split ("Deep RL" became value-based and policy-gradient children), merge, fold into the root, or become "TO DELETE" ([../page-kinds/migrate-or-fold.md](../page-kinds/migrate-or-fold.md)).
- **Count**: six to twelve so far; what the subject needs, not a target.
- **Neighbours**: say where a child stops and a neighbouring topic's page starts.
- **Handoffs**: when a child depends on another's results, say so, so the order can be planned (Distributed systems wrote handoff notes for Queues and Reliability).

## The teaching plan you present
For a course (a from-zero topic), present the course plan instead: the root's `src/course.md` in the shape of `topic_rl/src/course.md` (lessons in order with question, world stage, slogan, core path, what moves to Advanced), plus the running world's outline; the steps are in [../orchestration/topic-pipeline.md](../orchestration/topic-pipeline.md), A course. For a map root, keep it to one screen:
1. **Reader**: his answers (level, goals, evidence allowed).
2. **Spine**, in one sentence, and the running example.
3. **Reading sections** in order, one line each, with the target reading time (root: 15 to 30 minutes).
4. **Lab and data tabs**: what each shows and measures, and the before/after it animates.
5. **Children**: titles, one line each, reused or new, plus folds and deletions.
6. **Evidence plan**: what runs where (CPU, one GPU job at a time, Docker), what stays published only, and disk.
7. **Reasons**: one or two lines on why this spine and this split.

Then build the root first. Children are built after he approves the root unless he says otherwise ([../orchestration/topic-pipeline.md](../orchestration/topic-pipeline.md)).

