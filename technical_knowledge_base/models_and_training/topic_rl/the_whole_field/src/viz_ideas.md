# Reinforcement learning: the whole field (read last): visualisation ideas

The question the page keeps returning to: **the nine lessons are one method seen nine ways; where does each sit, and what did each change?** Each visual puts several lessons on one picture with the same inputs, so the differences are the only thing that moves.

## What already exists (so this page does not repeat it)

| Where | Visual | Consequence here |
|---|---|---|
| Lessons 2 to 8 | Each lesson's own figures on the room, the cliff, the fog, the big room and the bridge | Not redrawn: linked by `Ln` chips; only the numbers that compare lessons are recomputed here |
| Lesson 0, The field at a glance (moved here, folded into Reading) | 3D map of the eight pages (`stg-map`); 3D one-episode stage on an abstract S0, S1, S2 episode (`stg-one`); decision tree; families; which-when table; ten mistakes | Map: a 2D table of the lessons (rule of 2026-11-19: depth carried nothing); episode: a 2D widget on the course's room and walks (the abstract numbers kept closed); tree, families, table and mistakes kept and extended |
| Lesson 0, Taxonomy, Method atlas, Milestones and benchmarks | Tree, table, chains, 3D axes stage, climb chart | Moved unchanged |

## Chosen (built)

| Section | Visual | Kind | Why this kind |
|---|---|---|---|
| Opening | The lessons on two axes (where the target comes from, what holds the estimates) | Static HTML table | A placement, nothing changes; text stays selectable for the buddy |
| 1 Unified view | Silver's four corners drawn as backup trees for a1, each with its target computed on the room | Static SVG | Width and depth are the point; the numbers make it concrete |
| 2 One target | One walk on the room: the walk on the grid, every target as a dot on one line with the true value dashed, a table of how each is made; walks, estimates (true or zero) and λ as controls | Widget | The spread across walks and estimates is the lesson; the reader produces it |
| 3 GPI | Fourteen small zigzag sketches, one per method, varying only step length, step kind and whether there is an evaluation line | Small multiples (static SVG) | Side by side is the comparison; no axis carries a number |
| 4 Axes | Every method in the course on model, store, whose data, taught in | Table | Twenty rows of categories: a table is the honest form |
| 6 Which when | Question tree beside the full table | Click-through tree | Leads to one answer; the table shows all at once |

## Rejected
- A 3D map of the lessons: depth would carry nothing (2026-11-19 rule).
- An animation of GPI: the change over time is not the point; the step pattern is, and a still sketch shows it.
- Re-running each lesson's learning curves here: owned by the lessons; this page quotes the two that compare lessons (cliff, fog).
