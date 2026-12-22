# Visualisation ideas: Speculative decoding

The question the page keeps returning to: **when does guessing tokens make a big model faster without changing
what it says, and what does that depend on?** Three quantities answer it: the acceptance rate &alpha;, the cost of a
verification pass against its token count, and the batch size. Every visual below makes one of them measurable,
on real models where possible.

Existing visuals elsewhere (not rebuilt here): the parent's Reading 6 animation (one 12-token answer with and
without a k = 4 draft, illustrative); the parent's Engine bench speculative cost-model calculator; the Gemini and
Gemma page's Leviathan Table 4 calculator; the DeepSeek-V3 paper page's MTP acceptance calculator; the 2026-08-24
tech news animation of speculative against block-diffusion decoding.

Scores 0 to 2 on: parameter the reader moves; reproduces a stated figure; computable from real data; shows what a
sentence cannot; corrects a misconception; measures the central question; absent elsewhere; animation against the
method it replaced (+1). Reproduce and compute count double; build cost subtracted.

| # | Idea | Placement | Data | Score | Status |
|---|---|---|---|---|---|
| 1 | Pass time against tokens in the pass (M1 measured with llama-bench; H100 derived from the parent's planner constants), predict-then-reveal | Reading 1 | llama-bench pp at depth 512, 21 sizes x 5 reps; planner constants | 13 | built |
| 2 | A real answer step by step: accepted guesses green, target tokens blue, step boundaries | Reading 2 | from-scratch MLX speculative runs, k = 4, greedy | 10 | built |
| 3 | The same 16 guesses judged by min(1, p/q) and by sample-and-compare, on real p and q (before/after animation: two exact rules on one input) | Reading 3 | real top-50 distributions at chosen positions (dists.py) | 14 | built |
| 4 | Exactness test table (5 rules, 20,000 samples each, chi-square) and observed-against-expected bars | Reading 3, Rule lab | exact.py, stats.py | 14 | built |
| 5 | Hand-made p and q: exact output distribution per rule, plus a seeded simulation with an in-browser chi-square | Rule lab | none (reader's input) | 11 | built |
| 6 | Text coloured by &alpha; at every position, click for the two distributions | Rule lab | dists.py | 11 | built |
| 7 | Tokens per step against k: formula with measured &alpha; against 72 real runs, predict-then-reveal | Reading 4 | accept.py | 13 | built |
| 8 | Measured server throughput ratio against users (real draft k = 3 and 6, synthetic acceptance lengths) | Reading 5, Crossover lab | llama-server, 70 sessions | 15 | built |
| 9 | Crossover cost model with &alpha;, k, draft cost, context length; M1 measured curve and H100 derived; measured dots overlaid. Does not reproduce the laptop server runs (model 0.84x at 1 user against 0.70x measured with the real draft): the residual is shown, not fitted away | Crossover lab | 1 and 8 | 14 | built |
| 10 | Chain against tree at an equal budget of 8 checked tokens, animated on real positions (before/after) | Reading 7 | tree.py | 12 | built |
| 11 | Drafters on one target: 0.6B draft, EAGLE-3, DFlash, DSpark, five n-gram modes, six prompt kinds | Drafters tab | llama-server runs | 13 | built |
| 12 | Engine support matrix read from source | Reading 8 | source files at pinned tags | 9 | built (table) |
| R1 | Re-animating the parent's 12-token illustrative answer | | | | rejected: exists on the parent; replaced by the real step strip (2) |
| R2 | Leviathan Table 4 calculator | | | | rejected: exists on the Gemini and Gemma page; linked |
| R3 | Plot of published speed-ups of every drafter on one axis | | | | rejected: different models, tasks, hardware and baselines; a chart would imply a comparison the sources do not support (kept as a table with who measured) |
| R4 | MTP heads measured here | | | | rejected: no Qwen3 checkpoint ships MTP heads; the DeepSeek-V3 paper page already has the MTP calculator |
| R5 | Medusa heads trained here | | | | rejected: no engine on this laptop runs Medusa (vLLM only); training heads is a training-page subject |

What the methodology lacked for this page: a rule for **statistical claims about exactness**. The test here states
its sample size, the binning rule (expected count at least 5, the rest pooled), and includes a deliberately broken
rule as a positive control, so a pass means something.

## 2026-10-23 rebuild
| # | Idea | Placement | Status |
|---|---|---|---|
| 13 | Hero: four tokens as four target passes against one draft-and-verify step, time to scale under stated illustrative costs (static annotated diagram) | Reading, top | built |
| 14 | Alpha slider over expected tokens per pass for k = 1 to 8 with the cap 1/(1 - alpha); default lands on the worked example 3.36 (derived) | Reading 4 | built |
| 5, 6, 4 | Moved from the Acceptance rule lab into Reading 3 and 4 (the exactness bars into a closed block) | Reading | moved |
| 9 | Moved from the Batch crossover lab into Reading 5 (measured-run chart and table into a closed block) | Reading 5 | moved |
| R6 | A stepper for draft, verify, accept | | rejected: the hero shows the step and the real step strip shows it on real text; a third drawing would repeat them |

## 2026-11-12 rollout (split layout, 3D stages, renderer v2)
| # | Idea | Placement | Status |
|---|---|---|---|
| 15 | Fig. 1, 3D hero: one round on a real position (code-edit answer, `dists.code_edit` 64 to 67, greedy): plain decoding as four weight reads, four draft guesses, one verification pass with the target's p per position, accept, the target's token, then time in target passes (H100 check derived, draft 0.1 illustrative; laptop measured) | Reading, top | built, replaces 13 |
| 16 | Fig. 3, 3D crossover: step time of a plain and a speculative step at B = 1, 16, 64, 256 (memory read as glass, arithmetic as a solid fill, drafting as a cap) from the page's H100 cost model at alpha 0.8, k 4, c 0.05; long context 8,192 as the last step, B = 256 dropped there (275 GB of KV) | Reading 5 | built |
| 17 | Fig. 4, 3D drafters: where each drafter reads from (no model, a separate model, Medusa heads, EAGLE-3 on low, middle and top features, MTP module, block diffusion), with the acceptance lengths measured in the Drafters measured tab | Reading 6 | built |
| 18 | Fig. 5, 3D chain against tree on the same 8-token budget, the tree attention mask as a lit grid, then the means over 171 positions | Reading 7 | built, replaces 10 |
| 3 | The two-rule animation: 17 one-guess frames grouped into 6 explained steps (long-replay rule), one step list per rule, a readout of the step's numbers instead of the caption | Reading 3 | rebuilt in 2D |
| R7 | 3D for the pass-time curve, the tokens-per-pass bars, the yield chart, the measured crossover chart and the cost model | | rejected: curves and log axes read best flat; each stays 2D in the right column |
| R8 | 3D for the p and q overlay of the rule animation | | rejected: the overlap min(p, q) is read off two bars on one axis; depth would hide it |
| R9 | 3D for the alpha-coloured text and the real step strip | | rejected: text is the content; kept as HTML |

## 2026-12-22 lesson 10 (the new Reading tab; the visuals above are in Advanced)
| # | Idea | Placement | Status |
|---|---|---|---|
| 19 | Speed against no guesses, three situations (edit, chat, 256 users) | opening | built (static bars, measured) |
| 20 | Time of one pass against its tokens, with the two floors and n separate passes | 1 | built (log axes, measured) |
| 21 | Rounds of a real answer, draft then check, two answers | 2 | built (stepper, plays in view): the order of events is the point |
| 22 | 100 guesses by hand: offered, kept, replaced, target | 3 | built (static) |
| 23 | One real p and q as overlap, residual, refused | 3 | built (static, measured) |
| 24 | Tokens per pass and time per token against k | 4 | built (static, formula and dots) |
| 25 | Lookup rounds on the text to correct; speed by drafter | 5 | built (HTML strips, bars) |
| 26 | Where the EAGLE-3 head reads; tokens a second against k | 6 | built (diagram, chart) |
| 27 | Speed-up against users, chat and edit, with the schedule | 7 | built (static, measured) |
| 28 | One round as a picture | summary | built |
| R10 | 3D for any of these | | rejected: no quantity needs depth; Advanced keeps the 3D round |
