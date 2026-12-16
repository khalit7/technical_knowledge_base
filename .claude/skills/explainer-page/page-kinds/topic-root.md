# Page kind: a topic root (`Topic: *`) and its synthesis page

A topic taught from zero is a **course**: the root is its first lesson, the children are the lessons in order, and a **synthesis page** read last compares the whole field. A suggestion, not a template: take the shape the content needs and say why in `src/README.md`. [../teaching/teaching-contract.md](../teaching/teaching-contract.md) governs. (Rewritten 2026-12-16, Khalid: "start learning immediately"; the root of a from-zero topic stops being a map of the field, which overwhelmed him as a newcomer on Topic: rl.)

Reference roots (built as maps before 2026-12-16; their data tabs are still good references): `technical_knowledge_base/models_and_training/topic_generative_and_multimodal/`, `.../systems_and_performance/topic_jax_and_tpu/`, `.../topic_ml_infra_and_orchestration/`, `.../models_and_training/topic_llm_landscape/`, `.../topic_llm_training_and_post_training/`. The first course in the new shape: `.../models_and_training/topic_rl/` (rebuilt from 2026-12-16).

## The root of a from-zero topic: lesson 0, "start here"
The reader's question: **"what is this subject, and what problem does it solve?"** A light first lesson for someone who has never met the subject, in the lesson shape of the contract:
- the problem the field exists for, shown on the topic's running world (for RL, an agent that must cross a small grid without being told how);
- the handful of objects every later lesson uses, each shown before it is named (for RL: the loop, reward, return, policy, value), worked with numbers on the world, at the depth the next lessons need and no further;
- the application lens, once, if the topic has one (for RL: the same loop when the agent is an LLM);
- the course: the lessons in order, one plain line each on the question it answers, with reading times;
- a closing "you can now" and a pointer to lesson 1.
It does not carry the map of the field, the comparison tables, the taxonomy or the method atlas: those are on the synthesis page. About 20 to 40 minutes; judged per topic.

## The synthesis page (a child, read last)
The reader's question: **"now that I know the pieces, how does the whole field fit together?"** A reference page, placed last in the course and named so ("... : the whole field, read last"). It owns:
- the unifying pictures (for RL: Silver's unified view of backups; generalised policy iteration with what each method swaps in it);
- the comparisons across every lesson on the field's axes, and the "which method when" chooser;
- the field-wide data tabs: taxonomy, method atlas, milestones and benchmarks, lineage;
- every cross-cutting confusion that only shows across lessons.
It opens with the answer (reference shape) and links each method back to the lesson that teaches it.

## A topic that is not from zero
When Khalid already works in a subject and wants an overview, the root may stay a map: the core idea, the comparison in one screen, one short section per axis with a "Go deeper" link, choosing, and the child cards ([../understand/reader.md](../understand/reader.md) gives his level per topic). Say which shape in `src/README.md`.

## Who owns what
- **Lessons own the teaching** of their idea; the synthesis page owns the comparisons and the field-wide data; a concept that explains an axis is taught in the lesson where it first matters and compared on the synthesis page.
- **Neighbouring topics own their subjects**: link them by Notion id, never repeat them.

## Tabs (on a map root, or on the synthesis page of a course)
None of these is mandatory; each earns its place by answering a question the Reading tab cannot. A lab that teaches one lesson's mechanism belongs on that lesson. On a course, the data tabs below live on the synthesis page, not on lesson 0.
- **Labs**: a subject that spans the children, on the running example; a before/after where a method replaced another. Measured where measuring teaches ([../evidence/local-runs.md](../evidence/local-runs.md)).
- **A map tab** (Tool map, Model map, Protocol atlas, Chip atlas, Harness atlas):
  - every tool or model with what it is, family, size, licence, release and last-commit dates, and status (alive, maintained, deprecated, archived), all checked live and dated;
  - a one-line verdict each;
  - filters, a timeline or lineage, and a "which one for which job" picker.
- **Data tabs that compare everything**, chosen by what the topic has:
  - **benchmarks**: independent runs first (Artificial Analysis, ARC Prize, Epoch, LMArena); lab figures only where no independent run exists, and flagged; every cell with version, date and who ran it; never splice versions; sortable, with "compare 2 or 3";
  - **capability against price**, **release history**;
  - **open recipes compared**: every cell sourced; "not disclosed" coloured as information;
  - **a price list**: dollars, GPU-hours and FLOPs on separate axes; each figure says what it includes;
  - **a calculator** whose presets show their residual against published figures; never fudge an input to hide a gap.
- **Optional deeper dives**, only when a page was folded in: one tab per folded mechanism, under an "Optional deeper dives" label, each opening by naming the Reading section it extends.
- **Further reading**, last: children in reading order with times, the data tabs, neighbouring topics, papers and the best outside resources, timed and dated.

## Size
Root pages run to about **1.5 MB**. Budget each lab's embedded data from the start; on the generative root, labs were asked to keep data near 120 KB once the page reached 1.42 MB. If the root still runs over, move bulky data (trajectory frames, full matrices) to the child that owns the subject. Never cut knowledge to meet a size. Images are small WebP files in `img/` ([../teaching/teaching-contract.md](../teaching/teaching-contract.md), Images).

## How a root is built
A team of agents, one per tab ([../orchestration/topic-pipeline.md](../orchestration/topic-pipeline.md)):
1. **Setup** builds the shared environment and the running example and writes `src/data/README.md`, ending READY. Light agents (map, Reading drafts) can run alongside.
2. **Labs** run after READY, at most about three heavy at once and one GPU job at a time.
3. **The Reading agent** writes early with marked TODOs (`src/read/todo.md`), then fills every number from the labs' recorded outputs. A script checks prose numbers against the data files.
4. **Assembly**: reconcile shared facts (two tabs citing one fact must agree), rerun checks, look at screenshots.
5. **The root fix list**: children report corrections and links for the root while they are built. Collect them in one list and apply them in one fix pass after the children, then a link-wiring pass, then republish.

Each tab agent owns only its own part files: CSS scoped under its tab id, ids prefixed, renders registered in `window.TAB_RENDER` ([../build/scaffold.md](../build/scaffold.md)).

## Publishing a root
Like any page: the `sync-kb-github` skill (its Notion page has child pages, so only small `update_content` edits there).

## Lessons (dated)
- **2026-10-01**: build folded-in tabs in parallel and write the Reading tab last, by one hand, from their drafts; give the build script per-tab slots.
- **2026-10-02**: SVG labels drawn at a fixed width clip at phone width. Lay charts out by the measured container width and put long captions in HTML (`clipcheck.mjs` catches it).
- **2026-10-03** (training topic): when the children are stages or techniques, compare them on shared axes with a stage x axis grid. The "compare everything" tabs became recipes, a price list and a calculator. Reconcile shared facts at assembly (the Reading tab and the Price list disagreed on what Thomson Reuters' $40M covered; the sourced reading won).
- **2026-10-04** (rl): a root gives intuition, one or two visuals per idea and a Go deeper link per section. Hands-on depth (a tabular-RL lab) belongs to children; cut material is kept in `src/for_children/`.
- **2026-10-04** (evaluation and benchmarks): two neighbouring topics stay separate when they answer different questions; write down which page owns which subject and link both ways.
- **2026-10-05** (programming-languages): a root about skills can be a philosophy-first design space. Python is the reference column; each axis gives the choice, the value it comes from, its cost and the false friends for a Python programmer.
- **2026-10-05**: when copying a scaffold's `01_head.html`, change its `<title>` (four pages shipped with the root's title).
- **2026-10-06** (agents): two roots on adjacent subjects take a sharp split. Harnesses: how a complete agent works, plus products. Frameworks: the building blocks. Link, do not repeat.
- **2026-10-17** (generative): set lab data budgets early (page 1.42 MB after five labs). A Reading tab written before the labs needs a final pass that fills every TODO from recorded outputs and applies the corrections the children found (guidance interval, autoguidance, model names).

- **2026-12-16** (rl): a root built as a map of the field (one target, many estimators; a 3D map of eight pages; a ten-row method table five minutes in) could not teach a newcomer; Khalid learned RL from Silver's course instead. A from-zero topic is a course: lesson 0 at the root, lessons as children, a synthesis page read last.
