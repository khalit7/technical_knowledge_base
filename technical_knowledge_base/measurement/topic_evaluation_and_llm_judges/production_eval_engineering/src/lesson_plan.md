# Lesson 12 plan: Evals in production: golden sets, CI gates, shadow and A/B tests

Course: evaluation and LLM judges (decisions: `~/kb_data/evaluation/review_work/decisions.md`), lesson 12 of 13.
Running world: robin, the LLM training course's 27M storyteller, treated as a small product whose checkpoints are its
weekly releases. Every number below comes from `src/lesson12/` (gen.py, ea.py, judge.py, gate.py, online.py,
make_data.py; outputs in `src/lesson12/out/`) or a dated source named in the section's sources line.

## Opening
- Where we are: lessons 0 to 11 measured one model, once: error bars and paired tests (1), harness choices (2),
  contamination (4), judges and their checks (5 to 7), Goodhart (9), agents and RAG (10, 11). In production all of it
  runs on every change, again and again, and each run ends in a decision. New: repetition, slices, drift, label lag,
  online signals.
- The problem: a team ships robin every week. Which release may ship, on what evidence, and how will they know after
  release that it was right?
- At the end: build a golden set from real traces, write a gate with three outcomes and read its noise, choose between
  shadow, canary, A/B and interleaving, and watch for drift.
- Core ideas (headings, the opening list and the summary list): 1 Error analysis, 2 The golden set, 3 The release
  gate, 4 Gate noise: multiple comparisons and flaky verdicts, 5 Online evaluation, 6 Shadow, canary, A/B tests and
  interleaving, 7 Drift, 8 Eval-driven development.

## Sections (question, worked instance, idea, formula, wrong idea, check, recap)
1. Error analysis (open coding, axial coding, saturation). Q: where do the items of a production eval come from?
   Instance: 120 of robin-dpo's traces from last month's traffic (70/20/10 phrasing mix, illustrative), notes written
   by Claude playing the reader (open coding), grouped into 8 named modes (axial coding), counts by phrasing; the
   capitalised requests hold a large share of "word missing"; saturation curve (all 8 modes by trace 47 in this
   order; median 21 over 1,000 orders, 90% by 40). Wrong idea: write the rubric first. Each mode gets one evaluator
   (code check or judge). Figure: counts by mode and phrasing; modes found against traces read.
2. The golden set. Q: what do we run every release on? Instance: robin's 200 held-out requests x 3 phrasings, each with
   the gold story and the word rule; slices by phrasing; capitalised as the capability suite (robin-dpo 0.0075);
   regression suite; versioning; decay and criteria drift; size via lesson 1's MDE. Figure: anatomy of one item and the
   slices (static).
3. The release gate. Q: does this release ship? Instance: robin-dpo against robin-sft worked by hand on one slice
   (mean paired difference, SE, interval, verdict); then all six candidates; assertions (ends by itself), floor,
   paired per-slice rule, judge, budget; three outcomes. MT-Bench swap at scale (aggregate -0.03, writing -0.95) as a
   short box, detail in Advanced. Figure: forest plot of each check's interval against its margin, per week.
4. Gate noise. Q: would the gate say the same thing again? Instance: the four answer draws as four runs; seed twins;
   judge rerun; Bonferroni (lesson 1 owns the method). Cost of the gate (calls, minutes).
5. Online evaluation. Q: after release, how do we know? Signals (explicit, implicit, judge on sampled traffic), label
   lag, the judge's rate corrected by Rogan-Gladen (lesson 7, linked), offline against online divergence (GPT-4o,
   April 2025). Robin arithmetic: how many live answers a slice needs per day to see a 5-point drop.
6. Shadow, canary, A/B tests, interleaving. Defined, what each can measure, robin's paired against unpaired traffic
   need. Figure: who sees which answer (static, four panels).
7. Drift. Traffic (phrasing mix shifts: aggregate falls with the model unchanged; classifier test AUC), product
   (criteria), provider and serving (lesson 2's CPU against GPU; Anthropic Aug to Sep 2025). Figure: mix shift.
8. Eval-driven development. The loop; robin's capitalised slice written before its fix (lowercasing the request).

## Closing insight, "Designing a release gate" box, summary for later, what is still open (the last page)

## Advanced
The old Reading tab, ids kept: promotion path, the MT-Bench swap with 3D stages, tools by design (dated), budgets,
online sampling, shadow and canary infrastructure, experimentation hygiene, monitoring, eval-driven development.
Labs kept: Gate designer (MT-Bench pairs, any thresholds), Case file (21 dated team write-ups).
