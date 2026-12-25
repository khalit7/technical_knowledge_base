# Visualisation ideas: LLM observability

What the text needs to be understood: what a span tree adds over log lines; what the GenAI conventions require; how instrumentation choices change the trace; why a backend's cost can be wrong; why tail sampling fails on agent traces; what redaction catches and misses.

## Built (ranked)
1. **One run, three views** (Reading s1, before/after animation, score 9/10). The recorded local-model run step by step as log lines, as client auto-instrumentation spans (8 separate traces, no tools) and as an agent trace. Real durations and token counts from `recordings/local_run_exchanges.jsonl`. The toggle is the before/after the methodology asks for.
2. **Cost reconciled in three steps** (Reading s6, animation, 9/10). The same Claude Code trace into Langfuse raw ($0), with GenAI names (16% short) and with the 1-hour key (exact), plus the cost metric. Stacked bars by token kind from Langfuse's own costDetails. Teaches the one cost bug most people will hit.
3. **Tail sampling on a timeline** (Reading s7, animation, 8/10). Real span arrival times from the replay log; four setups as a toggle; decision line and kept/dropped colouring. Outcomes from the real collector.
4. **Tail-sampling simulator** (tab Pipeline lab, 8/10). Sliders for decision_wait, root-based decision and policy, with seven presets that are measured outcomes; "sim agrees" shown per preset.
5. **Redaction policies on one span** (Reading s8, toggle, 8/10). The interaction span and the `ls -la` tool span before and after mask, hash and allow-list, with leak counts per policy.
6. **Eight instrumentations explorer** (tab, 8/10). Variant picker, waterfall, span list, attribute table classified against the conventions, a presence matrix of 14 key attributes.
7. **Three-process trace waterfall** (Reading s1, static, 7/10). App, Claude Code and test runner in one trace, ERROR spans outlined.
8. **Conventions explorer** (Reading s2, 7/10). Every span type at commit cb10b70 with requirement levels and sampling-relevant marks, read from the YAML model files.

## Rejected
- A live Langfuse UI screenshot: needs an image of a third-party UI and adds nothing the tables do not; the page is offline-only anyway.
- A head-sampling animation: owned by the general Observability page; linked instead.
- A judge-scored online eval: would need a judge model run; the rule-based scorer plus its measured false pass teaches the point without it.
- A metrics dashboard of the eleven GenAI histograms: one run per variant gives no distribution worth plotting.

## Data and formulas
- Cost: (input x 1 + 1h cache write x 2 + cache read x 0.10 + output x 5) / 1e6, Haiku 4.5 list prices (platform.claude.com pricing, read 2026-10-05 per the shared facts); recomputed in `check_page.py` and in the Pipeline lab table.
- Semconv: `inputs/semconv_cb10b70.json` from `code/semconv_extract.py` over the pinned YAML.
- Sampling decision time in the simulator: first span + decision_wait, or root arrival + 2 s when root-based; policy evaluated on spans seen by then; later spans follow the decision (as measured on 0.162.0 with the trace still in memory).

## What the methodology lacked here
A pattern for "replay one recorded run through N instrumentations": recording model responses once and replaying them byte for byte made the comparison exact and cost no further model calls.

## 2026-10-24 rebuild
- Built: hero (trace tree plus span path, static, structure); token accounting to scale (static, the misconception "input_tokens is the input"); Langfuse stack (static, structure); eval loop (static, process with a cycle, a stepper would add nothing); real image of Langfuse's trace view (a real UI the reader may not have seen).
- Moved inline: the Pipeline lab's simulator, cost table and configs (closed blocks in sections 7, 6, 8).
- Rejected: an animated span-arrival hero (the change over time is not the point at the top); a separate instrumentation diagram in section 3 (the "Auto spans" against "Agent trace" toggle in section 1 already shows it).

## 2026-11-06 rollout
- Built (3D, renderer v2): Fig. 1 the trace in depth and its path to collector, backend and evaluator (replaces the static hero; the span-arrival hero rejected on 2026-10-24 is not this: the steps are the structure, built one kind of span at a time, then the path); Fig. 2 the Langfuse stack with memory as height; Fig. 3 the eval loop with the real scores as bars.
- Changed: the three-views stepper became a widget (15 operations, long-replay rule case b); the sampling timeline became four explained stretches per setup.
- Considered and kept 2D: the three-process trace as processes stacked in depth (a waterfall reads its 49 spans better flat); the redaction policies as a gate the span passes (the point is which attribute text survives, which is text); tail sampling as a buffer filling (arrival time against decision time is an axis).

# The lesson of 2026-12-25 (Reading tab)

| Figure | Section | Kind | Why |
|---|---|---|---|
| task, last reply, what is true | start | static, real text | the claim beside the fact |
| one span, field by field | 1 | table | what a line holds |
| 60 spans, click one | 2 | explorer, recorded run | reading a trace is the skill |
| the way of three faults over 60 steps | 3 | animation, 9 steps | three fates at the same time |
| 20 failed runs, began and showed | 3 | static dots | 16 have no end |
| bars on one clock, with a switch for a person | 4 | static, two states | who took the time |
| tokens for each question; shares of tokens and money | 5 | static bars | one file, sent again |
| our words and the shared ones | 6 | table | |
| one span under three rules, eleven items | 7 | switch | how each rule fails |
| signs of failed runs | 8 | static bars with a base line | a sign is worth its distance from the line |

Rejected: a 3D stage (nothing has depth); a second animation for the cost by hand (two lines of arithmetic).
