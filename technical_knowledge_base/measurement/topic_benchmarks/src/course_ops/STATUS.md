# Benchmarks course: status (kept by the lead session)
Plan: `../course.md`, approved 2027-01-01. Worktree `~/tech_knowledge_base_topic2`, branch topic2. Records: `~/kb_data/bench/review_work/`.

| Item | State | Notes |
|---|---|---|
| Foundation | all five inventories done; world's questions and the small model's runs still running | `review_work/inv/`, `src/world/`, `src/world/runs/` |
| Shared author brief, reviewer templates, lead scripts | ready | `review_work/`: machine.txt, common.txt, decisions.txt, tpl_*.txt, mkbrief.py, mkv1.py, mklast.py, lead_scripts/ |
| Briefs | all 20 written (p0 to p19) | `mkbrief.py N SUB TITLE` makes the full one |
| Lesson 0 | PUBLISHED 2027-01-01, commit 91a6672b6, deploy success, live 200; newcomer 4.5, then 4, 4, 4, 5; last expert check: no error | `src/world/runs` is not committed yet (runs still going): push_w.sh needs `lead_tmp/snapdirs` with that folder before each push until then |
| Lesson 1 (4485c17b0d0d81ceb249f558580bf4af) | first reviews done, author fixes | `l1/fix_r1.txt` |
| Lesson 2 (4485c17b0d0d818fb0d5e670d7de9f83) | fixes done, fresh newcomer 4,5,4,5,4,5; lead applied its points; last expert check running (`last_check_2.txt`), then publish | `l2/fix_r1.txt` |
| Lesson 8 | fixes done, fresh newcomer 5,4,4,5,5; lead applied its points; last expert check running (`last_check_8.txt`), then publish | `l8/` |
| Lesson 3 | all first reviews done, author fixes | `l3/fix_r1.txt` |
| Lessons 15, 16 | being written | |

How a lesson is made: brief, author, newcomer read and expert read, one fix list to the same author, fresh newcomer and last expert check, last points by the lead, publish with `lead_scripts/push_w.sh`.

## For the clean-up at the end
- Lesson 0, "Where it stands": Opus 5.6's 73.0% and 73.7% on Terminal-Bench 4.1 were run with a fallback model in some tries: add a clause.
