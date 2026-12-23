# Eval harnesses: visual ideas

Question the page answers: what does each harness treat as the unit of work, and what follows from that for scoring, logging, sandboxing, reproducibility and contribution?

## Built

| # | Idea | Score (0-10) | Data | Placement |
|---|---|---|---|---|
| E1 | **One GSM8K problem through lm-eval and Inspect**, before/after animation (7 steps each: task YAML, context, request, generate, filters, metric, aggregate and write; against sample, system_message, prompt_template, generate(), output, scorer, metrics and log). Play, pause, step, scrub, speed; runs only on screen in the visible tab; paused under reduced motion. Bars drawn to one scale across both modes: prompt tokens, output tokens, bytes kept per problem. Default problem picked by rule (first where the logged verdicts differ) | 9 | Two real runs by this page (Qwen2.5-0.5B-Instruct, fp32 CPU, 10 GSM8K test problems; `run_harnesses.sh`, `mk_runs.py`) | Reading, rd-unit |
| E2 | **Files side by side**: GSM8K as each harness ships it (lm-eval YAML, inspect_evals, lighteval, HELM run spec, scenario and metric, simple-evals MGSM, Inspect match_str, lighteval math_scorer, openai/evals Match) plus the nearest real file for harnesses without GSM8K (openai/evals registry YAML, Evalchemy MATH500, Unitxt card, promptfoo example); pick a decision (prompt, shots, chat, decoding, extraction, metric, dataset) and the lines that make it light up in both panels, each panel linked to its commit | 9 | `inputs/` extracts at pinned commits (`sources.json`) | tab One task, every harness |
| E3 | **Field-by-field table** of the GSM8K defaults in five harnesses (cards on phones) | 7 | read from E2's files | same tab |
| E4 | **Extraction bench**: 20 real outputs x 7 extraction rules, run with the harnesses' own code (lm-eval, Inspect, lighteval installed) or verbatim copies (HELM, simple-evals, openai/evals); the strings each rule read are highlighted; totals per rule; a live box running six rules in JavaScript on any text (checked against the Python on all 20 outputs by `recompute.py`) | 8 | `compute_extract.py` -> `data/extract.json` | same tab |
| E5 | **Run log explorer**: the real lm-eval results file and sample record, Inspect log header and sample, as clickable trees with a note per field; the sample's 20 events as a timed list, each opening its JSON | 8 | `data/lmeval_results.json`, `lmeval_sample0.jsonl`, `inspect_log_sample0.json` | tab Inside a run log |
| E6 | **Decision tree** "which harness for which question", path kept visible, each leaf saying what to pin | 7 | page text | Reading, rd-choose |
| E7 | **In one screen** table with dated status badges (cards on phones) | 6 | `inputs/versions.json`, repository heads | Reading top |

## Rejected

- **Accuracy bars per harness** from the two runs: 10 items, interval 0.3% to 44.5% at 1 of 10; it would read as a ranking. The parent's tab owns the 200-item reproduction.
- **Re-running the MMLU knobs** or the published one-model-many-scores cases: owned by the parent's "Same model, many harnesses".
- **An agentic Inspect run in a Docker sandbox**: no Docker daemon on this machine and a 0.5B model does not use tools usefully; the sandbox table and a link to the Agent and trajectory evaluation sibling instead.
- **lighteval and HELM live runs**: lighteval's own GSM8K now uses inspect_evals' prompt on the Inspect path (shown in E2); HELM is in maintenance mode and its GSM8K downloads unpinned data. Their extraction rules are in E4.
- **Writing illustrative configs for promptfoo or Braintrust on GSM8K**: not real files; the real getting-started config is shown instead.
- **GitHub stars or download charts**: popularity says nothing about which to use.

## What the methodology lacked

- A rule for logs that misreport: Inspect's local provider logs the padded batch's token usage; the page counts real tokens with the tokenizer and shows both, labelled.
- Harness defaults (sampling on or off) change what a "real run" is; the departures from defaults are stated next to the run.

## 2026-10-24 rebuild
Built: hero chain with measured effects (static SVG, top); seven-rule extraction chart (SVG, section 2, moved from the tab); MMLU item read three ways (stepper, moved from the parent); ten-settings chart and eight-model rank chart (SVG, section 3, moved from the parent); tokens per problem to scale with the shared system message marked (SVG, section 5); Inspect View image (real UI, section 1).
Rejected: a cost slider with prices (volatile; the formula and token counts are given instead); a sandbox diagram (the table and one paragraph say it; agent security owns sandboxes as a defence); re-running the MMLU reproduction on all 57 subjects (about 90 minutes of CPU for no change in the lesson; proposal only).

## 2026-11-19 3D step polish
- 2026-11-19, Fig. 4 (stg-ext, `29d_js_sc_ext.js`): the cube field was small in its card with empty space above, the rule names thin, and step 6's close-up readings stacked on the bars. The camera is higher (phi 1.12) so the seven rows separate, the bounds end at the totals column (its labels sit in a right margin) and the card is shallower (aspect .36), so the field fills it; the rule being introduced is named in bold; the totals header sits above the totals column; the close-up looks down more steeply, fades the other columns further, and its seven readings are a label group pushed apart with leaders. All readings and totals stay.

## Lesson 2 (2026-12-23 rebuild): the Reading tab's visuals
Chosen by what each concept is; the Advanced tab keeps the four figures above unchanged.
- Opening (`#eh-hero`): static bar chart, two groups (request formats; reading rules) on robin-dpo, each bar labelled with its paired difference. The point is size against lesson 1's error bar, so bars, not an animation.
- 1 Prompt template (`#eh-tok-*`): token strips from the world's `world_draw.js` (LTWD.tokenStrip) for request 0 in the three formats: the change is in the tokens robin reads, so show the tokens.
- 2 Chat template: the same request with and without its chat tokens (token strips), then the guest's prompt in plain text and in its chat template with the start of each reply highlighted.
- 3 Extraction rule (`#eh-rules`): two real robin-dpo answers as sample cards (LTWD.sampleCard) with each rule's verdict per word.
- 4 Log-likelihood (`#eh-ll`): one MMLU item read three ways, bars per option (letter probabilities, summed log-probabilities, per character); the picked option marked.
- 5 MCF and cloze (`#eh-mcf`), 6 Format sensitivity (`#eh-fmt`): base against Instruct accuracy bars with 95% intervals and the chance line.
- Closing (`#eh-close`): three paired differences with intervals: GRPO's gain by two rules, and the rule's own effect.
Considered and dropped: a 3D stage (no depth to show), an animated parser (the verdicts are the point, and they are static).
