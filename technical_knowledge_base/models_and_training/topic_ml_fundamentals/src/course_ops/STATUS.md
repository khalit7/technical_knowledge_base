# ML fundamentals course: status

Works in the worktree ~/tech_knowledge_base_topic2 (branch topic2). Another session owns inference, SWE and now LLM architecture, in ~/tech_knowledge_base: never edit those pages. Work folder: ~/kb_data/mlf/review_work. Method and tools: the Math course's (topic_math/src/course_ops/STATUS.md).

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-22 | |
| Inventories | done 2026-12-22 | inv/inv_a.md, inv/inv_b.md; decisions.txt binds every lesson |
| Running world (src/world/) | done 2026-12-22 | by-hand numbers recomputed by the lead (review_work/world/lead_check.py); 249 checks pass; venv ~/kb_data/mlf/venv |
| Lesson 0 (root) | published 2026-12-22, 2 rounds | author a2cf39c4, expert aacf303c |
| Lesson 1 | published 2026-12-22, 4 rounds | author a6eb742d, expert a86c397e |
| Lesson 2 | published 2026-12-22, 2 rounds | author a53e8b20, expert a4324222 |
| Lesson 3 | published 2026-12-22, 3 rounds | author af77ecb5, expert a457a18a |
| Lesson 7 | published 2026-12-22, 6 rounds | author aadd85fd, expert a373140d |
| Lesson 4 | published 2026-12-22, 4 rounds | author a8fb48f1, expert a7a52ba7 |
| Lesson 5 | published 2026-12-22, 4 rounds | author a1746f0a, expert a1ee3bad |
| Lesson 6 | published 2026-12-22, 4 rounds; classical_ml trimmed | author a0a272f5 |
| Lesson 8 | live (six rounds; 5 and 8 ended at 3, rewritten in the polish) | author a4d9c868, expert a8738b04 |
| Lesson 9 | live (six rounds, every section at 4 or 5) | |
| Lesson 10 | live (four rounds, every section at 4 or 5) | |
| Lesson 11 | live (three rounds, every section at 4 or 5; id 43e5c17b0d0d8192821ac68b442967ed) | |
| Lesson 12 | polished; being published (id 43e5c17b0d0d81d8a192c7e06d75d89b) | |
| Lesson 13 | review round 3 (sections 4 to 8) | |
| Lesson 15 | fixes after round 2 (5 and 7 at 3) | |
| Lesson 14 | live (six rounds, every section at 4 or 5) | |

Notion ids of new pages: lesson 1 43e5c17b0d0d811a8c4ec4f2b3685ad8; lesson 2 43e5c17b0d0d81719e24dce5c50683ca.

## To do when a lesson publishes
- Lesson 10: 56 ledger units of topic_math/statistics are labelled owned by regularisation (bias and variance): point them to lesson 2 (overfitting_and_honest_splits); regularisation's times quoted on lesson 8's Further reading.
- Lesson 10 also: Math maximum_likelihood, the_training_step, lessons 8 and 9 quote its old time; prereqs lessons 9 and 2; lesson 9 follows decision 29 on decay already.
- Lesson 11: the root's tabs "When training goes wrong" and "Training lab" become pointers; every page that links #t-debug and #t-lab moves to lesson 11.
- Lesson 13: prereq in pages.json becomes lesson 8 (not 7); its live page still names lesson 8 by its old title, quotes the old times of lessons 8 and 14, and points to the root for the two tabs now in lesson 11; the draft has all of this right.
- End: stale owners in whats_new/papers/dream_rsi (unit 301) and seq_vs_seq (unit 238).
