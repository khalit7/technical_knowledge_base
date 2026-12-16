# Page quality: the teaching checklist

What every page must do to teach, whatever its kind, and the questions to ask of a draft before reporting it. [teaching-contract.md](teaching-contract.md) comes first: lessons and references, the shape of a lesson, how terms are introduced, length with the knowledge ledger, and the visual decision rule. Where this file and the contract disagree, the contract wins.

## The checklist
- **Define every term and symbol at first use on this page.** No term appears before it is explained, and a symbol defined on an earlier page gets its clause again here. A glossary does not replace the definition at the point of use. The term-order check in [../build/review.md](../build/review.md) enforces it.
- **The problem, then a worked instance, then the idea, then the formula.** One question this section answers, an instance on the running world with every number shown and its visual beside it, the idea in plain words, then the formula with numbers plugged in, then the evidence ([teaching-contract.md](teaching-contract.md), The shape of a lesson).
- **One running example throughout.** The same model, dataset, request or job in every section ([../understand/curriculum.md](../understand/curriculum.md)). Prefer the example to a list of cases.
- **For each idea, the questions that matter for it**, not all of them by rote: the **problem** it solves, **how** it works, what it **costs**, **when** it matters, **how to check** it (a command, a metric, a log line, a test).
- **A check he can choose to do** where intuition usually fails: predict-then-reveal ("will this recompile?", "which state's value changes first?"), "explain why in one sentence, then compare", or a small completion exercise. Always one click to skip, the answer one click away, never scored or stored, never inside a worked example's steps. About one per major section of a lesson.
- **The tempting wrong idea, named and refuted** where it arises in a lesson (refutation texts and misconception-first videos beat plain exposition: Muller et al. 2008; Schroeder and Kucera 2022), especially the ones carried over from what he already knows.
- **Common mistakes, real ones, only when they teach** something the core does not already show. Real error messages, real bad outputs and real misconfigurations from the runs, not invented ones. Examples: SD 1.5's VAE without its scaling factor; a sampling loop without `no_grad` reaching 20 GB; `sbatch --export` killing `slurmd`.
- **Interview questions are optional**, in a closed `<details>` block when they add a design angle the page lacks ("shard a 70B model on a v5p pod: what mesh and why").
- **A picture for every core idea, chosen by what the concept is**, in the split layout, 2D by default ([teaching-contract.md](teaching-contract.md) is the rule; [../visuals/animation-types.md](../visuals/animation-types.md) the catalogue).
- **Real code that ran.** Code shown on the page is the script that produced the numbers (kept in `src/`), with its real output pasted and scrubbed.
- **Map to what he knows**: the PyTorch counterpart, the Python reference, the training job ([../understand/reader.md](../understand/reader.md)).
- **It looks good** (Khalid, 2026-10-29: "a page that looks visually good is easier to read"). Looks are part of teaching, not polish: a clear heading scale, comfortable line length, cards that separate a visual from the prose, visuals that fill their frame. The template's theme gives the page; [../visuals/mechanics.md](../visuals/mechanics.md) ("How a visual should look") gives the visuals.

## Evidence on the page
- **Every specific fact is sourced** and dated; derived numbers show their formula; illustrative inputs are labelled ([../evidence/sourcing.md](../evidence/sourcing.md)). On a reference page the source sits inline; in a lesson it sits in a sources line at the end of the section or in Advanced, never inside a teaching sentence.
- **Measured results say where and what transfers** ([../evidence/local-runs.md](../evidence/local-runs.md), Labels).
- **"Not run here"**, with the reason, for anything quoted but not run (cost, hardware, time).
- **Corrections in visible boxes** (Correction, Checked, Unconfirmed), never silently rewritten. A page that corrects its own lab or an old claim says so.
- **"Defaults reproduce X (source), independently or by construction"** beside any tool whose defaults land on a published figure, and a plain "does not reproduce" box where they do not.

## Shape on the page
- **A lesson opens with the problem; a reference opens with the answer.** A lesson: where we are, the concrete question, what he will be able to do, then the core; its summary, comparison table and new terms close it. A reference (paper, article, tech news, a synthesis page): the core idea, the hero figure, then the comparison in one screen.
- **Each fact owned once.** Detail, data and reference visuals live on the page that owns them; elsewhere, link to it: a tab link `{{text|#t-tab}}`, or a Notion link to the page and tab that owns it. A lesson still re-defines, in a clause, every foundation it uses, and recaps the previous lesson in a line or two: that is teaching, not repetition.
- **Nothing important is lost**: an existing page is condensed with the knowledge ledger ([teaching-contract.md](teaching-contract.md)); only units labelled fat are deleted.
- **Secondary material** (long derivations, per-item tables, appendix detail) goes into closed `<details>` blocks; their reading time is reported separately.
- **Further reading last**:
  - the parent root and its tabs, siblings, paper pages, neighbouring topics and the best outside resources;
  - each a working link (`target="_blank" rel="noopener noreferrer"`; Notion pages as `https://app.notion.com/p/<id>`) with a time estimate;
  - dated, with vendor and independent labelled.

## What to avoid
- A list of facts where an example would teach.
- Illustrative data where real data exists: real logits, real configs, real weights, real logs.
- A toy that does not show the mechanism. Toys are welcome when they show a mechanism, complete a published experiment, or give a known answer ([../evidence/local-runs.md](../evidence/local-runs.md)).
- A chart with nothing to move, a visual that repeats another page's, or one whose data exists only in images ([../visuals/choosing.md](../visuals/choosing.md)).
- A step list repeated in the paragraph beside it; the step list is the explanation.
- A table and a figure showing the same data twice, or a figure duplicated from another page (link to its owner, `technical_knowledge_base/OWNERS.md`).
- A number that appears only inside a figure: every figure number is also in the caption, the text or a closed data table.
- Rebuilding what a sibling, the root or a paper page already animates: link it and build what is missing.
- Long idle prose on history. A lineage stays only when the order explains the design, and then short.
- Writing below the reader: re-teaching what he already knows (PyTorch, SGD, the training loop), wind-ups, restating the paragraph just read.
- Writing above the reader: a term, symbol or number used before it is explained; a figure whose setup is not stated; a summary or comparison of things not yet taught; an idea compressed into a clause that needed a worked instance; citations and caveats breaking up a teaching sentence.

## Before reporting a page, ask
1. Could Khalid, starting at his stated level for this topic, follow every section without looking anything up? Answered by the cold read in [../build/review.md](../build/review.md), never by the author's own judgement (the author knows the subject and always says yes).
2. Does the top give the core idea and a hero figure within two minutes, and does every core idea have a picture beside it? Would a real image show something new that no diagram on the page shows?
3. Could any paragraph be cut, collapsed or replaced by a caption without losing understanding? Does every number have a source and a date?
4. Does `html_utils/ledger.py check` pass (an existing page), and is every correction visible?
5. Do the numbers agree with the root's labs, the siblings and the topic's `FACTS.md`, and is each concept drawn only on the page that owns it?
6. Is the reading time measured and stated, with the per-page length judgement in `src/README.md`?
7. Do the checks pass ([../build/checks.md](../build/checks.md)), and have you looked at the screenshots?

