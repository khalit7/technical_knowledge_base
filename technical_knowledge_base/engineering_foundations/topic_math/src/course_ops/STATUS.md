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
| Lesson 1 | round 2 fixes running 2026-12-22 | sections 6 and 8 were at 3 |
| Lessons 2 and 3 | authors running 2026-12-22 | brief_l2.txt, brief_l3.txt; briefs for 4 and 5 are ready; pilot_notes.txt has the lessons so far |

Notes for later briefs (from the world's report and the lead's look at the drawings):
- Lesson 3: in the grid drawing the two "where ... goes" labels crowd the area label; place them by hand.
- Lesson 10: use the eight examples for the step limit (2.06), never lesson 0's single example.
- Lesson 13: the grown model is well calibrated; make overconfidence with a temperature below 1.
- Lesson 17: draw a smaller held-out set; pair on words, not seeds.
- Lessons 9, 11, 15, 21: guests needed (world README, last table column).
