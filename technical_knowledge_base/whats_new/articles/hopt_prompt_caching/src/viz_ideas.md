# Visuals built and rejected (A-hopt_prompt_caching.k)

Scored as `visuals/choosing.md` says. The post's figures are PNG and GIF images with no stated licence, so every figure here is redrawn from numbers the post or the author's upstream issues print.

## Built
| id | Visual | Why | Score |
|---|---|---|---|
| A-hopt.1 | **Hero: the 11 findings as bars** (static, split beside the core idea), colour by bug or missed optimisation, the two Opus 4.5 rows starred | The post's headline result in one screen; the bars show at a glance that 80.3% is an outlier and most fixes save 10 to 30%, which is the point the title hides. Every number also in the caption. | 13 |
| A-hopt.2 | **Four ways a request loses its cache** (static, one row of blocks per case, read prefix green, the rest warm, markers as triangles, a lost marker crossed out, the 20-block lookback as a bracket) | The mechanism is structural (where a marker sits and how far the provider looks back); a sentence cannot show why a missing marker on the last block voids everything after the system prompt. Block counts illustrative, rules documented. | 13 |
| A-hopt.3 | **One HOpt round, stage by stage** (RD.anim stepper with the step list on the left; agents dashed, host code solid) | A process, so a step sequence; the colour coding carries the post's main design claim (agents never grade their own work). Plays once in view. | 11 |
| A-hopt.4 | **Nanobot's bill before and after** (stacked bars in dollars) | The counterintuitive result: eight times the cache writes and a bill four fifths smaller. Token counts from the post, totals from issue #6817, the split calculated at list prices and labelled derived. | 13 |

## Rejected
| Visual | Why not |
|---|---|
| A live cache-hit simulator (blocks, markers, lookback, a session's bill) | The context window page (Advanced, B2) already has a block-by-block simulator of exactly these rules, including the 25-blocks-per-turn lookback preset; this page links it instead of building a second one. What the article adds is specific bugs, which the static four-case figure shows. |
| A before/after animation of the Nanobot cleanup pass (marker placed, block stripped, next request recomputes) | Three states of one request; the first row of the four-case figure and two sentences carry it. An animation would repeat the post's own GIF. |
| OpenCode's project-switch case in the four-case figure | The post does not say what differs between the two projects' requests, so any drawing would be invented. |
| The per-request writes and reads of Qwen Code issue #18498 as a chart | Four numbers; they read better in the sentence that compares them. |
| The HOpt demo's investigation graph | Simulated data about a fictional harness. |
