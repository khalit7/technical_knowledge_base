# Page kind: a child page of a topic

The depth on one specific thing (a lab or model family, a stage, a technique, a tool, a language), going deeper than the root without repeating it. A suggestion, not a template: say any departure and why in `src/README.md`. [../teaching/teaching-contract.md](../teaching/teaching-contract.md) governs.

Reference children:
- `technical_knowledge_base/models_and_training/topic_generative_and_multimodal/diffusion_from_zero/`: reuses the root lab's checkpoint, adds three labs;
- `.../topic_llm_architecture/attention_variants/`: the MLA before/after explainer (Fig. 4, moved from the DeepSeek page and rebuilt in 3D);
- `.../topic_llm_training_and_post_training/distributed_training/`: one training step under nine parallelism schemes.

## What it is for
In a from-zero topic a child is **a lesson** in a course ([../teaching/teaching-contract.md](../teaching/teaching-contract.md), Two kinds of page). The reader's question: **"how does this work, and why is it built this way?"**, asked by someone who has read the lessons before it and nothing more. The page owns every detail of its subject, but its Reading tab teaches only the core path; variants, proofs, history, provenance and benchmark detail go to an **Advanced** tab or closed blocks. Nothing important is cut (the ledger proves it); wind-ups and chronicle are. In a topic that is not from zero, a child can be a reference on its subject (the old shape: core idea and summary first).

## Read before you write
1. **The parent root**: its `index.html` and `src/`, especially:
   - the shared running example in `src/data/README.md`;
   - each lab's `README.md`, `facts.md` and recorded `out/`;
   - the Reading notes.
2. **The topic's shared `FACTS.md`** and the known findings in your brief. Never contradict them; append what you verify, and copy it into your own `src/facts.md`.
3. **The siblings already built**, and the paper pages in `technical_knowledge_base/whats_new/papers/` on the same mechanism. Where a live toy or animation exists (DPO, GRPO, LoRA, NF4, ZeRO, pipeline, RoPE, DDPM, CLIP), link it and build what is missing.
4. **The paper pages' verified facts**, not the old page's: they carry corrections.
5. **The existing page this child replaces**, if any: a floor of facts to carry or correct ([migrate-or-fold.md](migrate-or-fold.md)).

## Who owns what
- **Build on the lessons before this one, do not re-teach them.** Open with a line or two of where we are, re-define in a clause each foundation you use, and link the lesson that teaches it. Cross-lesson comparisons belong on the synthesis page; a lesson ends with the comparison of its own methods only.
- **Link the root's and the synthesis page's tabs by name** rather than redrawing them: a Notion link to the page, naming the tab.
- **Do not rebuild the root's animations.** Go deeper than the lab on your subject.
- **Reuse the lab's recordings, checkpoints, seeds and scripts.** When you measure what a root lab measured, the numbers must agree. Reproduce one or two of the lab's numbers first to prove it.
- **Do not repeat siblings or neighbouring topics.** Link them by id. Until a sibling has a Notion id, name it in plain text and list those mentions in your report for the wiring pass.
- **Do not edit the root's or siblings' files.** Put what they should change in your report (it feeds the root fix list), with the evidence.

## Shape that worked
- **Reading tab** of a lesson: the lesson shape of the contract (opening with where we are and the problem; one idea per section on the running world, worked numbers, plain words, formula, code, the tempting wrong idea, a skippable check; recaps; "you can now"; the summary for later; what is still broken; the application lens after each core algorithm). Of a reference child:
  - the core idea, the hero figure, then an "in one screen" summary or comparison table;
  - the mechanisms in order, each with its visual in the right column of its section (split layout);
  - what is in production now (real configs and recipes);
  - common mistakes with real errors, when they teach;
  - optional interview rehearsal in a closed block.
- **One tab per standalone visual that deserves room** (a tool used across the page, not the explanation of one mechanism, which goes in the Reading flow, in the right column of its section), named for what the reader does:
  - a calculator (Layout calculator, Trainable parameters);
  - a lab or workbench (Sampler workbench, Sampler lab, Alert lab);
  - a dataset view (Twelve decoders, One real layer, Case gallery);
  - a tree (Method family tree);
  - a toy run (Anneal a toy);
  - an explorer or decoder (Pending-reason decoder, Divergence hunter).
- **Further reading** last: the parent root and its tabs, siblings, paper pages, neighbouring topics, the best resources, each timed.
- **Variation (programming-languages, 2026-10-05)**: one page per language holding several parts, with a part bar ("Start here" plus parts) and per-part tabs, because Khalid wanted one Notion page per language with all parts' content kept.

## What makes a child page good
- **Research beyond the existing page.** It is the floor: every important fact carried (the knowledge ledger, `src/ledger.json`). Each claim is checked against primary sources: papers, model cards, `config.json` files, library code at pinned versions with `file:line`, vendor docs. Corrections go in visible boxes; what cannot be sourced is marked unconfirmed.
- **Real data over illustrative data**: real logits from a small open model, a real layer's weights, a real chat template on real conversations, real configs from many families, real `slurmctld` logs, real `EXPLAIN ANALYZE` plans. Small extracts go in `src/inputs/` (under 1 MB each); large downloads stay in scratch.
- **Toys when they show a mechanism.** A toy is welcome when:
  - it makes a mechanism visible;
  - it fills a missing cell of a published ablation (the Pretraining page's anneal toy, with several seeds and its departures said plainly);
  - it has a known answer to compare against.
  
  Say what the toy cannot test.
- **Reproduce published numbers** from the page's formulas, independently or by construction, and say plainly where they do not reproduce (Llama 3.1's rope scaling; Gao et al.'s RL fit). The page's JavaScript is checked against a Python recompute script.
- **Animations of the mechanism on one input, before/after**:
  - one training step under nine parallelism schemes;
  - one block of real weights through five quantisation scopes;
  - one preference pair through eight losses;
  - top-p against min-p on a real distribution;
  - the same noise through each sampler.

## Size and time
- **Page size**: about **1 MB**, images as small WebP files in `img/`; say why if more.
- **Reading time**: judged per page, not budgeted ([../teaching/teaching-contract.md](../teaching/teaching-contract.md)). Measure it, state it with the closed blocks counted apart, and record why that length is right in `src/README.md`.
- **Children of one topic** run several at once ([../orchestration/topic-pipeline.md](../orchestration/topic-pipeline.md)). A child that depends on a sibling's results reads that sibling's handoff note (`handoff_<sibling>.md`), or waits for it.

## Scaffold notes
- **Copy from the root's `src/`**: `build.sh`, `01_head.html` (set `<title>` to the page title), the error box, `21_js_rd_common.js` and `99_js_tabs.js` (change the storage key to the page's own).
- **Write your own** `10_header.html`: h1 is the title; `.sub` is a one-line subtitle with "Data as of <month year>"; then the tab bar.
- **Prefix** every id, class and data attribute with the page's short prefix.
- **Reading parts** start at `20_read_a.html` ([../build/scaffold.md](../build/scaffold.md)).

## Report back
- What you built and the runs made.
- Sources, check results and reading time.
- Corrections to the existing page.
- Sibling mentions to wire.
- Suggested changes for the root (the root fix list), for siblings and for `FACTS.md`.
- Runs still pending, with their commands and time estimates.

## Lessons (dated)
- **2026-12-16** (rl): eight RL children opened with a one-screen summary, a hero stepping through every method, New terms and a table of all methods (800 to 1,000 words before section 1); a newcomer could not follow them. Lesson children open with the problem and put the summary at the end.
- **2026-10-03**: judge periodic angles modulo a turn (RoPE "unseen pairs" were overcounted without it).
- **2026-10-03**: when a figure gives fitted coefficients only as plotted dots, reading the dots with a stated precision is acceptable if labelled "read from figure"; curves are still never read.
- **2026-10-03**: with generated model text (GPT-2 at high temperature), filter what is displayed, keep it in the measures, and say so on the page.
- **2026-10-04** (swe): hold a page whose quotes were summarised until they are rechecked word for word. When one child finds a bug in another's lab code (a stuck idempotency key after a crash), report it for the fix pass.
- **2026-10-04** (benchmarks): reading times quoted in siblings go stale; update them at the wiring pass.
- **2026-10-14** (rag): when an upstream lab's run is found flawed (a prompt silently replaced by the default), every child that used it recomputes its dependent comparisons after the rerun.
- **2026-10-15** (jax): a child can find an error in the root's lab ("steps as large as lr" was 2.3e-10 against 2.0e-5). Measure it and send it to the root fix list rather than repeating the root's claim.
- **2026-10-17** (generative): two children measuring the same thing differently (SigLIP 2 outlier token positions) must reconcile before publishing; preprocessing is the usual cause.

