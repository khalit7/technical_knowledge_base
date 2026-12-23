# Agent and trajectory evaluation: visualisation ideas

Central question: when you grade your own agent, which grader (message, outcome, steps) gives which verdict on the same trial, and why?

Scores: Q quantity the reader moves, R reproduces a published figure (x2), C computable from public data (x2), S shows what a sentence cannot, M corrects a misconception, P page's central question, N absent elsewhere, A before/after animation; minus build cost.

| # | Idea | Q | R | C | S | M | P | N | A | Cost | Total | Placement | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ATJ1 | **One trajectory, three graders, animated**: five real τ²-bench airline trials (GPT-5.2, Opus 4.5) stepped call by call; message, final-state and step panels say what each grader would conclude if the run stopped there; DB diff computed with τ²-bench's environment; lens toggle; play/step/scrub/speed | 1 | 2 (x2: recorded rewards reproduced 200/200 by re-grading) | 2 (x2) | 2 | 2 ("All set" is not evidence; outcome rewards inaction; gold can be wrong) | 2 | 2 | 2 | -2 | 19 | Reading, rd-anim | built |
| ATJ2 | **Do-nothing agent** through τ²-bench's evaluator: 23/50 airline, 11/114 retail (DB only), 0/114 telecom; per-model passes split by no-change tasks | 0 | 1 (x2: by construction from tau2's code) | 2 (x2) | 2 | 2 (83% overall is 72% on tasks needing a change) | 2 | 2 | 0 | -1 | 14 | Reading, rd-outcome | built |
| ATJ3 | **Three graders, 400 trials** tab: pass rate under five graders; 2x2 agreement between any two, filters, trial lists and cards, jump to the animation | 2 | 2 (x2: pass^1 83.0/84.0 = leaderboard) | 2 (x2) | 2 | 2 | 2 | 2 | 0 | -1 | 19 | Own tab | built |
| ATJ4 | **Path matchers** tab: agentevals' 4 match modes x 4 argument modes, all calls or writes only, on 400 trials; JS port checked against the Python port on 160 verdicts | 2 | 1 | 2 (x2) | 2 | 2 (strict path match agrees with the outcome on 38 of 200) | 2 | 2 | 0 | -1 | 16 | Own tab | built |
| ATJ5 | Task strip: 50 tasks by successes of 8, no-change tasks outlined, tap for outcomes | 1 | 2 (x2: pass^4 72.0/70.0) | 2 (x2) | 1 | 1 | 1 | 1 | 0 | 0 | 13 | Reading, rd-rel | built |
| ATJ6 | Cost bars: mean agent cost and calls, passing against failing trials | 0 | 0 | 2 (x2) | 1 | 1 | 1 | 1 | 0 | 0 | 8 | Reading, rd-cost | built (small) |
| ATJ7 | pass^k animation on real trials | | | | | | | | | | | | rejected: owned by Agentic benchmarks (linked) |
| ATJ8 | DevAI agent-judge vs LLM-judge bars | | | | | | | | | | | | rejected: two self-reported numbers; the root's Judge atlas owns judge readings |
| ATJ9 | Running a PRM or LLM judge on the trials live | | | | | | | | | | | | rejected: no network, no model in the page; recorded judge verdicts used instead |
| ATJ10 | MOLE monitor audit | | | | | | | | | | | | rejected: the MOLE paper page runs it (linked) |
| ATJ11 | OpenTelemetry span tree of a trial | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | -1 | 3 | | rejected: a table of span names and opt-in attributes says it; tau2 files are not OTel traces |
| ATJ12 | SWE-bench experiments-repo trajectories | | | | | | | | | | | | rejected for this build: τ²-bench gives three graders on the same trial, which SWE-bench (tests only) does not; time budget |

Data and formulas: `inputs/tau2_airline_trials.json` (400 rows, from the released files, MIT), `inputs/tau2_cases.json` (five trials with steps, gold, judge verdicts and the DB diff). pass^k = mean C(c,k)/C(n,k). Do-nothing agent: messages truncated after the first user turn, `evaluate_simulation(..., EvaluationType.ALL)` at tau2 commit 5bfa7e3. agentevals port: `match_port.py`.

What the methodology lacked: a rule for graders that are themselves recorded data (the judge verdicts stored in a trajectory file): treat them as a dated reading of that judge, not re-run, and say so.

## 2026-10-24 rebuild to the teaching contract
Built (all SVG at the measured width, `parts/25_js_viz.js`, inline beside the claim):
| # | Visual | Kind (contract) | Where |
|---|---|---|---|
| ATJ13 | Hero: the default trial in three layers (said, did, changed), each with its grader's verdict | static annotated diagram | top |
| ATJ2 | Do-nothing bars, redrawn as SVG | bars | rd-outcome |
| ATJ14 | Transcript judge against database, 2x2 (308 / 18 / 31 / 43) | static | rd-actions |
| ATJ15 | Path-matcher ladder: agreement with the final state, 38 to 198 of 200 (GPT-5.2) | bars; ATJ4's grid moved from its tab into a closed block beside it | rd-steps |
| ATJ16 | Three judge designs and the same judge without and with tools (DevAI, AJ-Bench) | static + dumbbell | rd-judges |
| ATJ7b | pass^k curves k = 1 to 4 for both agents | line chart | rd-rel (this page now owns pass^k; ATJ7's rejection reversed) |
| ATJ17 | Failure taxonomy: 66 failed trials by write symptom | stacked bars | rd-fail (new section) |
| ATJ18 | Evaluation environment: sandbox against the verifier out of reach | static annotated diagram (stacks at phone width) | rd-env |
| ATJ6 | Cost bars, redrawn as SVG | bars | rd-cost |

Rejected in this pass: a real image (nothing physical to show; a paper figure would be a weaker copy of the diagrams), an animation of the environment (a structure, not a change), a per-category stepper for the taxonomy (a sentence and the bars say it).

## 2026-11-09 (layout rollout)
- Built: Fig. 1 one trajectory, three graders (3D, three lanes); Fig. 2 state diff with the do-nothing agent (3D); Fig. 3 the estimator counted on one task (3D).
- Considered and not built: a 3D reward-hacking scene (a null agent passing a weak check) as its own stage; the do-nothing agent became Fig. 2's last step instead, beside the 2D bars that give the per-domain numbers. A 3D failure taxonomy (bars read best flat). A 3D version of the trial stepper (its point is reading the messages, so it stays an HTML widget).

## Lesson 10 (2026-12-23)
Reading's visuals, one per core idea: opening, kite's T17 transcript card (the harmful call marked); 1, T01's transcript with its outcome; 2, T20's diff table; 3, do-nothing bars (kite and τ²-bench); 4, T17's eight runs as a table (state verdict against read check); 5, matcher bars against the state diff; 6, Fig. 1 (`stg-hero`, kept from the old page: one τ²-bench trial, three graders); 7, pass@k and pass^k curves plus the 24 x 8 trial strip; 8, SWE-Bench+ bars; 9, task 29's eight customers as a table; 10, cost per success bars. Considered and not built: a 3D stage for kite (depth carries nothing a flat transcript does not), an animated pass^k draw for T20 (the Advanced's `stg-pk` already animates the estimator on task 19).
