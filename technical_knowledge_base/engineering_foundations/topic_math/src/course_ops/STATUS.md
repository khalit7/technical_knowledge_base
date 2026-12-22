# Math course: status

Works in the worktree ~/tech_knowledge_base_topic2 (branch topic2). Another session owns topic_inference_and_serving and topic_swe_and_system_design in ~/tech_knowledge_base: never edit those pages.
Work folder: ~/kb_data/math/review_work

Khalid's answers (2026-12-21): from zero; maths for an AI/ML engineer first, but comprehensive; all four goals (build, internals, judge and debug, interviews); CPU plus rare GPU (under the bench lock); same freedom with old pages; each lesson publishes after up to six review rounds and a final polish.

| Step | State | Notes |
|---|---|---|
| Inventories | done 2026-12-21 | inv_a (root, linear algebra, matrix calculus), inv_b (calculus and optimisation, probability, statistics), inv_c (information theory, numerical computing, variational inference) |
| Course plan (src/course.md) | APPROVED 2026-12-21 | parts shown on the root and in every lesson (his request) |
| Running world (src/world/) | done 2026-12-22 | the ten canonical numbers recomputed by the lead; check_world.py and check_draw.mjs pass; venv ~/kb_data/math/venv, weights and per-word losses ~/kb_data/math/world/ |
| Lesson 0 (root) | PUBLISHED 2026-12-22 | passed in round 2, polish checked by the expert |
| Lesson 1 | PUBLISHED 2026-12-22 | passed in round 4, polish checked by the expert; Notion 43e5c17b0d0d81319bf8c4dcb308ff6f |
| Lesson 2 | PUBLISHED 2026-12-22 | passed in round 2, polish checked by the expert; Notion 43e5c17b0d0d81fda44addf0b5dee0b2 |
| Lesson 3 | PUBLISHED 2026-12-22 | passed in round 3, polish checked by the expert; Notion 43e5c17b0d0d8141a8fdf05fd620dd38; Part 1 complete |
| Lesson 4 | first review running 2026-12-22 | folder derivatives_and_gradients |
| Lessons 5 and 7 | authors running 2026-12-22 | brief_l5.txt, brief_l7.txt; briefs 6 and 12 are ready |

Notes for later briefs (from the world's report and the lead's look at the drawings):
- Lesson 3: in the grid drawing the two "where ... goes" labels crowd the area label; place them by hand.
- Lesson 10: use the eight examples for the step limit (2.06), never lesson 0's single example.
- Lesson 13: the grown model is well calibrated; make overconfidence with a temperature below 1.
- Lesson 17: draw a smaller held-out set; pair on words, not seeds.
- Lessons 9, 11, 15, 21: guests needed (world README, last table column).

## World follow-ups (from the authors of lessons 2 and 3, not done yet)
- The demo's grid uses [[2,0],[1,1]], the transpose of the batch X; for X, (1, 0) lands on (2, 0).
- `MWD`'s shared plane drawing crowds its labels; lesson 3 draws its own planes. A histogram drawing would help lessons 7, 12 and 16.
- `numbers.json` lists the best weights whose columns add up to 0; `solve` gives another version with the same probabilities: add a note. Store nearest-word cosines with 6 decimals.
