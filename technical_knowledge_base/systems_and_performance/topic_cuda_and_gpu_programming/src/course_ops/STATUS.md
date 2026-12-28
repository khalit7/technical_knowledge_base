# CUDA course: status

Plan: `src/course.md`. Work folder: `~/kb_data/cuda/review_work/` (rules: machine.txt, common.txt; briefs; reviews). Method: as the protocols course (`engineering_foundations/topic_protocols/src/course_ops/STATUS.md`).

## Resume here (stopped 2026-12-27 in the evening, continue 2026-12-28)
Agents of that day may be gone: each author left `review_work/lN/HANDOFF.md`; a new author gets the brief, the handoff and the fix list.
1. (Done 2026-12-28: the speeds of shared memory and L1 in the world.)
2. (Done 2026-12-28: lessons 4 and 5 published.)

4. Lessons 6, 7, 8: authors finish the drafts; round 1 with mkv1.py.
5. Then 9 to 24 (all briefs made again on 2026-12-28 with P1 to P15; run mkbrief.py again when common.txt changes).
Publishing a lesson: Notion ids and steps in review_work/lead_todo.txt; scripts in review_work/lead_scripts/ (wire_new.py, link_first.py, bld.sh, push_w.sh N path "phrase" test, then without test).

| Step | State | Notes |
|---|---|---|
| Course plan | APPROVED 2026-12-27 | |
| Tools | ready 2026-12-27 | `~/kb_data/cuda/env.sh`; compiler, memory checker, profiler (counters), timeline, PTX and SASS, two cards with NCCL all tested |
| Inventories A to D | done 2026-12-27 | review_work/inv/; findings that bind lessons: decisions.txt |
| Running world | READY 2026-12-27 (author a633e4baa6accb61e) | src/world/README.md; by-hand facts recomputed by the lead; check_world 211 checks |
| Lesson 0 | LIVE 2026-12-27 (23 min) | weakest: sections 5, 6, 8 (4 of 5) |
| Lesson 1 | LIVE 2026-12-27 (33 min) | weakest: section 7 (4 of 5) |
| Lesson 2 | LIVE 2026-12-27 (33 min) | weakest: sections 6, 8, 9 (4 of 5) |
| Lesson 3 | LIVE 2026-12-27 (31 min) | weakest: sections 3, 4, 6, 7 (4 of 5) |
| Lesson 4 | LIVE 2026-12-28 (31 min) | weakest: sections 5, 7 (4 of 5) |
| Lesson 5 | LIVE 2026-12-28 (33 min) | weakest: sections 3, 4, 9 (4 of 5) |
| Lesson 6 | LIVE 2026-12-28 (31 min) | review_work/l6/ |
| Lesson 7 | LIVE 2026-12-28 (33 min) | review_work/l7/ |
| Lesson 8 | LIVE 2026-12-28 (33 min) | review_work/l8/ |
| Lesson 9 | LIVE 2026-12-28 (30 min) | review_work/l9/ |
| Lesson 10 | LIVE 2026-12-28 (33 min) | review_work/l10/ |
| Lesson 11 | LIVE 2026-12-28 (31 min) | review_work/l11/ |
| Lesson 21 | LIVE 2026-12-28 (33 min) | review_work/l21/ |
| Lesson 22 | LIVE 2026-12-28 (32 min) | review_work/l22/ |
| Lesson 23 | LIVE 2026-12-28 (33 min) | review_work/l23/ |
| Lesson 12 | LIVE 2026-12-28 (33 min) | review_work/l12/ |
| Lesson 13 | LIVE 2026-12-28 (33 min) | review_work/l13/ |
| Lesson 14 | LIVE 2026-12-28 (33 min) | review_work/l14/ |
| Lesson 15 | LIVE 2026-12-28 (33 min) | review_work/l15/ |
| Lesson 16 | LIVE 2026-12-28 (31 min) | review_work/l16/ |
| Lesson 17 | LIVE 2026-12-28 (33 min) | review_work/l17/ |
| Lesson 19 | round 2 done; author a644ba17475158045 revising after l19/fix_r2.txt; then the focused last check (expert a39217f4f2c78dd98); Notion page 4445c17b0d0d813983c4d23c3dafffe9 | review_work/l19/ |
| Lesson 24 | round 2 done; author a56639490171b4c01 revising after l24/fix_r2.txt; then the focused last check (expert a1c0737f743d06870); link to 19 and its final numbers still to come; Notion page 4445c17b0d0d81ebbe33cbac0d8ae32f | review_work/l24/ |
| Lesson 18 | LIVE 2026-12-28 (33 min) | review_work/l18/ |
| Lesson 20 | LIVE 2026-12-28 (33 min) | review_work/l20/ |
| Briefs | 0 to 24 written 2026-12-27 | review_work/brief_lN.txt from pN.txt (mkbrief.py N "/folder" "title") |
| Comparison across all lessons | done 2026-12-28 for 21 lessons (3 contradictions in numbers, 4 in words, 6 pointers, all repaired); what earlier lessons promise of 16, 19, 20 and 24: cmp/promises.md; check 16, 19 and 20 against numbers.md and words.md | review_work/cmp/ |
| Root and lesson 1: tools that moved into lessons 3, 9, 11, 13 | DONE 2026-12-28 (doubles removed, outside mentions redirected) | review_work/root_tools/ |
