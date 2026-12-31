# Operating systems course: status

Plan: `src/course.md`, approved by Khalid 2026-12-30: build all 22 lessons on your own, publish each as it passes. Works in the second worktree (branch topic2). Work folder: `kb_data/os/review_work/` in the home folder (machine.txt: where things may run; common.txt; briefs; reviews; lead_scripts). Lab: `kb_data/os/lab/README.txt` (box, guest, timelock). Method: as the CUDA course (`systems_and_performance/topic_cuda_and_gpu_programming/src/course_ops/STATUS.md`).

| Step | State | Notes |
|---|---|---|
| Course plan | APPROVED 2026-12-30 | |
| Lab | ready 2026-12-30 | container on kernel 6.8, guest with kernel 6.12, power cut tested |
| Inventories A to D | done 2026-12-30 | review_work/inv/ |
| Running world | READY 2026-12-30 (check_world 88 ok, check_draw 372 ok; key tables recomputed by the lead) | src/world/ |
| Lesson 0 | PUBLISHED 2026-12-31, 25 min | newcomer twice, expert twice |
| Lesson 1 | PUBLISHED 2026-12-31, 33 min | newcomer twice, expert twice |
| Lesson 2 | PUBLISHED 2026-12-31, 31 min | newcomer twice, expert twice |
| Lesson 8 | PUBLISHED 2026-12-31, 33 min | newcomer twice, expert twice |
| Lesson 5 | PUBLISHED 2026-12-31 (c70a96380) | 33 min |
| Lesson 3 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 9 | PUBLISHED 2026-12-31 (c70a96380) | 33 min |
| Lesson 4 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 12 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 6 | PUBLISHED 2026-12-31 | 30 min |
| Lesson 7 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 10 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 11 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 15 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 17 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 14 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 13 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 19 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 16 | PUBLISHED 2026-12-31 | 33 min |
| Lesson 20 | PUBLISHED 2026-12-31 | 32 min |
| Lesson 21 | round 1 fixes being applied by the author (l21/fix_r1.txt, fix_r1_tabs.txt) | 33 min |
| Clean-up of doubles | all 8 pages done, loss checks done (check_root/lost*.md, applied); waits for the agent that corrects mentions of the root's removed tabs, then push batch 30 | then the root's Debug lab after lesson 21 |
| Lesson 18 | PUBLISHED 2026-12-31 | 33 min |
| Briefs p0 to p21 | written | review_work/pN.txt, then mkbrief.py |

## Resumed after the usage limit (all seven agents below were restarted; lesson 6 is live). If they are gone again, how to go on
Resume these agents by id (SendMessage; "continue where you stopped; look at what is already on disk first"), or start new ones from the same prompt files in `~/kb_data/os/review_work/`:
- Lesson 10 author ad7a3190943872c82, 11 author abde1ac25c12f1c0a, 15 author a2db2cc0326157fcc, 17 author aa0d886552541542b (briefs `brief_lN.txt`).
- Lesson 12 author af06e5e7ee6d50f46: applying `l12/fix_r1.txt`; then mklast.py 12, second newcomer, last expert check, publish (rebuilt page: wire_old.py, prereq lesson 5).
- Lesson 7 expert af49700b0614a51e1 (`l7/expert_v1_prompt.txt` plus: which threads burn the 42 s; what --cpu-shares 512 becomes): then complete `l7/fix_r1.txt` (N1 to N9 are there) and send it to the author a0d9b727174ad8ed0.
- Lesson 4 last expert check aefcd784041ca5a28 (`last_check_4.txt` plus: do forked workers die at INT if the trainer set its handler first; does a shell replace itself for its last line; why KILL ends a paused process): apply, rebuild (two small edits in 20_read_a.html are not built yet), publish (new page, wire_new.py, prereq lesson 2).
- Notion ids and follow-ups: `lead_todo.txt`. Briefs ready: 13, 14, 16. Lead scripts: `lead_scripts/`.
