# Benchmarks course: status (kept by the lead session)
Plan: `../course.md`, approved 2027-01-01. Worktree `~/tech_knowledge_base_topic2`, branch topic2. Records: `~/kb_data/bench/review_work/`.

| Item | State | Notes |
|---|---|---|
| Foundation | all five inventories done; world's questions and the small model's runs still running | `review_work/inv/`, `src/world/`, `src/world/runs/` |
| Shared author brief, reviewer templates, lead scripts | ready | `review_work/`: machine.txt, common.txt, decisions.txt, tpl_*.txt, mkbrief.py, mkv1.py, mklast.py, lead_scripts/ |
| Briefs | all 20 written (p0 to p19) | `mkbrief.py N SUB TITLE` makes the full one |
| Lesson 0 | PUBLISHED 2027-01-01, commit 91a6672b6, deploy success, live 200; newcomer 4.5, then 4, 4, 4, 5; last expert check: no error | `src/world/runs` is not committed yet (runs still going): push_w.sh needs `lead_tmp/snapdirs` with that folder before each push until then |
| Lesson 1 (4485c17b0d0d81ceb249f558580bf4af) | both rounds done (4,5,4,5,4); author applies the last five points (Gemini 1.5 Pro 91.7%); then publish with the root, whose Saturation tab is already taken out | `last_check_1.md` |
| Lesson 2 | PUBLISHED 2027-01-01, commit 0b24381a7, live 200; fresh newcomer 4,5,4,5,4,5 | |
| Lesson 8 | READY (all reviews done, last points applied 2027-01-01); goes live TOGETHER with lesson 9, because the old coding page holds the SWE-bench material | `l8/` |
| Lesson 9 (Notion page to be created) | being written since 2027-01-01 | `brief_l9.txt` |
| Lesson 3 | READY (all reviews done, last points applied); goes live TOGETHER with lessons 4 and 5 | `l3/` |
| Lesson 4 (Notion page to be created) | being written since 2027-01-01 | `brief_l4.txt` |
| Lesson 5 (Notion page to be created) | being written since 2027-01-01 | `brief_l5.txt` |
| Lesson 15 | written, newcomer running; can go live alone | `l15/` |
| Lesson 16 | written, newcomer done, expert running; goes live TOGETHER with 17 and 18 (the old page holds their material) | `l16/fix_r1.txt` |

How a lesson is made: brief, author, newcomer read and expert read, one fix list to the same author, fresh newcomer and last expert check, last points by the lead, publish with `lead_scripts/push_w.sh`.

## For the clean-up at the end
- Lesson 0, "Where it stands": Opus 5.6's 73.0% and 73.7% on Terminal-Bench 4.1 were run with a fallback model in some tries: add a clause.
