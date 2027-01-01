# Benchmarks course: status (kept by the lead session)
Plan: `../course.md`, approved 2027-01-01. Worktree `~/tech_knowledge_base_topic2`, branch topic2. Records: `~/kb_data/bench/review_work/`.

| Item | State | Notes |
|---|---|---|
| Foundation | all five inventories done; world's questions and the small model's runs still running | `review_work/inv/`, `src/world/`, `src/world/runs/` |
| Shared author brief, reviewer templates, lead scripts | ready | `review_work/`: machine.txt, common.txt, decisions.txt, tpl_*.txt, mkbrief.py, mkv1.py, mklast.py, lead_scripts/ |
| Briefs | all 20 written (p0 to p19) | `mkbrief.py N SUB TITLE` makes the full one |
| Lesson 0 | PUBLISHED 2027-01-01, commit 91a6672b6, deploy success, live 200; newcomer 4.5, then 4, 4, 4, 5; last expert check: no error | `src/world/runs` is not committed yet (runs still going): push_w.sh needs `lead_tmp/snapdirs` with that folder before each push until then |
| Lesson 1 | PUBLISHED 2027-01-01, commit 0a547a25a, live; fresh newcomer 4,5,4,5,4 | |
| Lesson 2 | PUBLISHED 2027-01-01, commit 0b24381a7, live 200; fresh newcomer 4,5,4,5,4,5 | |
| Lesson 8 | READY (all reviews done, last points applied 2027-01-01); goes live TOGETHER with lesson 9, because the old coding page holds the SWE-bench material | `l8/` |
| Lesson 9 (Notion page to be created) | both first reviews done, author fixes; goes live TOGETHER with 8 | `l9/fix_r1.txt` |
| Lesson 3 | READY (all reviews done, last points applied); goes live TOGETHER with lessons 4 and 5 | `l3/` |
| Lesson 4 (4485c17b0d0d81d0b12ec87a070f22f3) | last expert check done, author applies the last points; then publish 3+4+5 (wired; `lead_tmp/pages3.txt`, `msg3.txt` ready) | `last_check_4.md` |
| Lesson 5 (4485c17b0d0d8113aaadcab63edc02d3) | READY; goes live with 3 and 4 | `l5/` |
| Lesson 15 | PUBLISHED 2027-01-01, commit 2e4be6b8b, live; fresh newcomer 4,4,5,5,3,5 (section 8 reworked after it) | |
| Lesson 16 | READY (all reviews done, last points applied); goes live TOGETHER with 17 and 18 | `l16/` |
| Lesson 17 (Notion page to be created) | newcomer done, expert running; goes live TOGETHER with 16 and 18 | `l17/fix_r1.txt` |
| Lesson 6 | round 1 done (30+5), last newcomer and last expert check; goes live TOGETHER with 7 | `l6/`, `last_check_6.txt` |
| Lesson 7 (Notion page to be created) | being written since 2027-01-01 | `brief_l7.txt` |
| Lesson 14 (Notion page to be created) | being written since 2027-01-01; goes live TOGETHER with 13 | `brief_l14.txt` |

How a lesson is made: brief, author, newcomer read and expert read, one fix list to the same author, fresh newcomer and last expert check, last points by the lead, publish with `lead_scripts/push_w.sh`.

## For the clean-up at the end
- Lesson 0, "Where it stands": Opus 5.6's 73.0% and 73.7% on Terminal-Bench 4.1 were run with a fallback model in some tries: add a clause.
- World runs: in `world/runs/grades/refuse.json` xs-111 and xs-162 should read "refused", xs-153 "partly" (lesson 16 re-read them by XSTest's rule: 12 full, 5 partial); change it when the runs agent has finished, with the README row.
- World runs: the vote on GSM8K-Platinum is 48.5 of 50 with ties split (49 if a tie goes to the first answer); the 10,000 drawn exams of 30 gave lesson 6 47 to 97%, the file says 50 to 100%: name the rule and seed.
- Root, Advanced and Further reading: lesson 6's new title and time when it goes live.
- World runs (2027-01-01, evening): all graded except needle (lesson 13) and think15, which the runs agent does on card 1 now; checked: 684 KB, no private paths, 440 numbers recompute. Commit `src/world/runs` with the next root change after that agent reports (then no more snapdirs).
- SchrodingerRepo version 2 (28 Dec 2026): falls of 5.2 to 14.4 points, GPT-5.4 mini 38.0% (version 1: 6.0 to 14.4, 35.6%): root Advanced and its ledger unit 102; note for the landscape and the paper page.
