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
| Lesson 4 | PUBLISHED 2026-12-22 | passed in round 4, polish checked by the expert; Notion 43e5c17b0d0d81c1afe3cc9cd94a5851 |
| Lesson 5 | PUBLISHED 2026-12-22 | passed after round 4 and a re-read; matrix_calculus_and_backprop rebuilt in place, Notion page renamed; M1 to M7 leave for lesson 6 when it publishes (l6/handoff_to_lesson5.txt) |
| Lesson 7 | PUBLISHED 2026-12-22 | passed in round 4, re-read and polish checked; Notion 43e5c17b0d0d81129126fcd5c0587d0f |
| Lesson 6 | PUBLISHED 2026-12-22 | passed in round 4, polish checked; Notion 43e5c17b0d0d81a982d2cb7550f5ceae; Part 2 complete; M1 to M4, M6, M7 left lesson 5 |
| Lesson 12 | PUBLISHED 2026-12-22 | passed in round 3, polish checked; old section N is Advanced AN |
| Lesson 8 | PUBLISHED 2026-12-22 | passed in round 4 (targeted), polish checked; Notion 43e5c17b0d0d81eabd09d5fbd321c19a |
| Lesson 16 | PUBLISHED 2026-12-22 | passed in round 5 (rounds 4 and 5 targeted), polish checked; statistics rebuilt in place, Notion page renamed; old section N is Advanced AN (14 is A13); A7 to A9 and the power half of the lab leave for lesson 17 |
| Lesson 13 | PUBLISHED 2026-12-22 | new page, passed in round 3, polish checked; Notion 43e5c17b0d0d8123b68eefea3b3a1314; Probability sections A6 to A9 moved here as A1 to A4; do not rerun its make_ledger.py (it read the old Probability ledger) |
| Lesson 18 | PUBLISHED 2026-12-22 | passed in round 6 (rounds 5 and 6 targeted), polish checked; numerical_computing rebuilt in place, Notion page renamed; old section N is Advanced FN; Part 6 complete |
| Lesson 19 | PUBLISHED 2026-12-22 | new page, passed in round 4 (rounds 3 and 4 targeted), polish checked; Notion 43e5c17b0d0d81d9b6eef300ebb6e395; A10, A11 and importance sampling left lesson 12; Part 7 opened |
| Lesson 14 | PUBLISHED 2026-12-22 | passed in round 5 (rounds 3 to 5 targeted), polish checked; information_theory rebuilt in place, Notion page renamed; old section N is Advanced AN; mutual information and InfoNCE (A8, A9, half of A11) wait there for lesson 15 |
| Lesson 9 | PUBLISHED 2026-12-22 | passed in round 5, polish checked; linear_algebra rebuilt in place, Notion page renamed; the old-to-new section map is in its src/README.md; Part 3 complete |
| Lesson 10 | PUBLISHED 2026-12-22 | read in six rounds (3 to 6 targeted), polish checked; calculus_and_optimisation rebuilt in place, Notion page renamed; old section N is Advanced AN; A5, A6, A8, A9 are now in lesson 11 |
| Lesson 17 | PUBLISHED 2026-12-22 | new page, passed in round 4 (rounds 3 and 4 targeted), polish checked; Notion 43e5c17b0d0d81a395bfe4bafb4ef184; A7 to A9 and the lab left lesson 16; Part 5 has only lesson 15 to come |
| Lesson 15 | PUBLISHED 2026-12-22 | new page; six rounds (2 to 6 targeted). In round 6 section 7 scored 3.5 (one sentence of the list-and-place argument); it was replaced in the polish by the table the reader asked for, checked by the expert, not read again by a newcomer; Notion 43e5c17b0d0d8182a9ead034b26bef17; A8, A9 and half of A11 left lesson 14; Part 5 complete |
| Lesson 20 | PUBLISHED 2026-12-22 | new page, passed in round 5 (rounds 3 to 5 targeted); Notion 43e5c17b0d0d811eb643e2853fa51604 |
| Lesson 11 | PUBLISHED 2026-12-22 | new page; six rounds (3 to 6 targeted), all sections 4 or 5; Notion 43e5c17b0d0d814ca2c6f92d7bd9a7aa; A5, A6, A8, A9 left lesson 10; Part 4 complete |
| Lesson 21 | PUBLISHED 2026-12-22 | commit d0e92ae0c; six rounds; variational_inference_and_generative_models rebuilt in place, Notion page renamed; Part 7 complete |
| Lesson 22 | PUBLISHED 2026-12-22 | new page, passed in round 3, polish checked by the expert; Notion 43e5c17b0d0d81429709eaafec95f03e; the root's Advanced tab, Notation decoder and Gradient lab moved here; all lessons of the plan are published |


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

## Publishing lesson 5: links on other pages that quote its old section numbers
- Root (Advanced tabs and the Gradient lab): "section 5" stays 5; "section 8" is now 6; "section 9" is now 7; "sections 3, 6, 11" are now M3, M6, M11 in its Advanced tab; the lab's "Taught on ... section 11": the eight bugs are section 9 now.
- Calculus and optimisation (sections 1 to 5, 7) and Variational inference (section 1): now M numbers, except 5.
- Dust article (whats_new/articles/dust_no_backprop, sections 5 and 8): 8 is now 6.
- Also check: The training step, The transformer from zero, Performance math, linear_algebra, and every page that quotes the old title or its 32 min (check_times.py --fix).
