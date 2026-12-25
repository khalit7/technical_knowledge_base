# Visual ideas: LangChain and LangGraph

Central question: what does the LangGraph runtime actually do between your nodes, and what does the checkpoint save you from?

## Built (score = teaches / real data / not elsewhere, each 1 to 3)
| Idea | Score | Placement | Data |
|---|---|---|---|
| Super-step player: graph lit per phase (plan, execute, update), channel table with versions and changes, pending writes, versions_seen, counters; before/after pairs (reducer vs none, plain edges vs join) | 3/3/3 | Super-step lab (7 graphs) and inline in Reading s3 (reducer toggle) | e1_supersteps.json, recorded checkpoints and task events |
| Real killed-and-resumed run: process lanes to scale, killed call hatched, counters (calls, tokens, cost), caption per event, sync vs exit toggle on the same input | 3/3/3 | Crash lab (animated), Reading s5 (static, both modes) | recordings/e6 |
| Database contents at the moment of death (pending writes, __error__) | 3/3/3 | Crash lab | e2 raw_after_first |
| Interrupt re-execution animation: code lines highlighted, e-mail counter, before vs after placement | 3/3/2 | Reading s6 | e4 counters |
| Storage growth chart: add_messages vs DeltaChannel, SQLite and Postgres | 3/3/3 | Reading s4 | e3 series |
| Checkpoint inspector (pick a step, see the raw checkpoint) | 2/3/3 | Reading s4 | e1 linear |
| Stream-mode picker with recorded events | 2/3/3 | Reading s7 | e5 streams |
| create_agent compiled graph with and without middleware; transcript of two local-model runs with different reviewers; first request body; HITL payload | 3/3/3 | Reading s9 | e7, e7b |
| Tables: interrupt rules measured, subgraph styles, store across threads, durability overhead, kill outcomes | 2/3/2 | Reading | e2, e4, e5 |

## Rejected
- A time-travel fork animation: the parent's Orchestration lab already replays a recorded fork; linked instead.
- A Temporal comparison: owned by the parent's Orchestration lab.
- A LangGraph vs plain loop code diff: owned by the parent's Same agent, six ways tab.
- A token-streaming animation from the messages mode: the local server was reached through a lock shared with other agents, so token timing is not meaningful; chunk counts only.
- A cost calculator for checkpoint storage: one measured chart with the quadratic explanation teaches the point; a calculator would add fitted inputs.
- A semantic-search store demo: needs an embedding model; described from docs.

## What the methodology lacked
Nothing published to reproduce; the "defaults reproduce" rule became: the page's numbers regenerate from the redacted records (check_page.py), costs reproduce from list prices, and defaults quoted from docs were checked in the installed source (durability default async, RetryPolicy defaults, recursion limit per version from the wheels).

## 2026-10-24 rebuild
- Added: hero figure (static annotated diagram: the stack and the super-step loop with checkpoints and resume); section 1's LCEL pipeline (static HTML diagram with the real values of one call, E8); cost stats (E8).
- Moved inline: the Super-step lab player (section 3) and the Crash lab replay (section 5); the old static two-run lanes and the two-graph reducer card were removed as duplicates of them.
- Added: section 12's comparison table (need, plain loop, LangGraph).
- Rejected: an LCEL overhead slider (one number with nothing worth moving; a stat says it); a photo or paper figure (no physical object; Pregel's paper figure would add nothing the hero does not show).

## 2026-11-06 rollout (split layout, renderer v2)
- Built: Fig. 1, a 3D hero stage of run A (graph, state, model plate, checkpoint stack, pending write and interrupt chips, process plates), replacing the static SVG hero; Fig. 2, a 3D super-step stage over the seven recorded graphs (plan, execute, update inside each step; channel columns by version; checkpoint slabs), replacing the 2D player.
- Turned into a widget: the crash replay (14 and 17 events; opens on the end of the run).
- Kept 2D: the drawn graphs of sections 2 and 9, the storage curve, the crash lanes (a timeline), the LCEL card, the checkpoint JSON and stream viewers.
- Rejected: a 3D interrupt stage for section 6 (its point is which code line re-runs, which is text; Fig. 1 already shows the pause and resume through the checkpoint); a 3D storage chart (a curve on axes reads better flat); a near-camera view on Fig. 1's kill step (it cropped the checkpoint stack the step is about).

## 2026-11-19 visual pass (3D step fixes)
- Fig. 1 (`41_js_sc_hero.js`): dense labels on the mid steps (every node name at once, overlapping). Steps 2 to 6 now name only the nodes the step is about (running, next, lost, start and end), as phones already did; steps 1 and 7 keep every name. At step 6 the propose_fix name moves under its node with its model-call time, clear of "human_review · interrupt()".
- Fig. 2 (`42_js_sc_steps.js`): in the failed-update step (fan-out without a reducer) the state's version labels fade so the two clashing "findings" writes read. Both stages remain wide graphs of named nodes; they may be candidates for the 3D rule (kind 8), not changed here.

## 2026-11-19 visual pass (3D rule)
- Fig. 1 (`41_js_fig_hero.js`, was `41_js_sc_hero.js`): from a 3D stage to a 2D SVG step animation (RD.anim, same seven steps and step list, same run A numbers). Why: a wide graph of named nodes whose depth carried nothing (the state columns and checkpoint slabs are counts, the parallel diagnoses are a row), so a flat figure teaches it as fast and without the overlapping labels. The graph runs top to bottom inside a process band (tinted per process, red when killed, dashed when it exits at the interrupt), purple rings mark the nodes calling Claude Haiku 4.5 with the call status in the model box, state rows fill with blocks, and the checkpoint stack, pending write and interrupt chips sit beside it.
- Fig. 2 (`42_js_fig_steps.js`, was `42_js_sc_steps.js`): from a 3D stage to a 2D SVG step animation (same seven graphs, generated step lists, picker and closed tables). Why: the same, a graph of named boxes with counts (versions, checkpoints) that read as flat bars. Plan, execute and update play inside each step with phase pills; pending writes land as chips in a tray, the state channels are bars as long as their version with the new value under them, checkpoints stack below.


# The lesson of 2026-12-25 (Reading tab)

| Figure | Section | Kind | Why |
|---|---|---|---|
| five steps and the moment of death | start | static | the run that everything is tried on |
| started again, empty list or saved list | 1 | switch, two real runs | 8 replies against 5 |
| the gap: memory, saved file, world | 3 | animation, 6 steps | the order of three places is the point |
| stop finch where you like | 4 | explorer, 2 x 16 real kills | the rings lie in one row only |
| list and file on another computer | 5 | static, real text | true once is not true now |
| evening, night, morning | 6 | static | nothing runs at night |
| finch as a graph, 9 rounds | 7 | static | nodes, edges, state, checkpoints in one picture |
| the resumed node, line by line | 8 | animation, 6 steps | the line that runs twice |
| snapshot and history | 9 | static | the same crash, two ways back |

Rejected: a 3D stage (nothing has depth); an animated night (nothing happens in it); LangGraph's kills as a second explorer (the table in section 7 and A2 say it).
