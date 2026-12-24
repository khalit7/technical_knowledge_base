# Training a model to search with reinforcement learning: source

`bash build.sh` writes `../index.html` from `parts/` and `build_data.py` (tables, static figures, measured numbers, the printed code with its output and the reading time go into their `@@slots@@`). Lesson 15 of the RAG course. Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1), `b` (2, 3), `c` (4, 5), `d` (6, 7), `e` (8, 9), `f` (summary). Ids and classes `ts-*`. **Advanced**: `30_tab_adv`.
- **Runs** (`runs/`; plans with their dates in `runs/plans`): `prep.py`, `prep_final.py` (data), `common.py` (search tool, rules, rewards), `train.py`, `evalrun.py`, `final_eval.py` and `final12.py` (the 500 test questions), `handcheck.py` (our own mask against the library's), `mask_cpu.py` (surprise of each token), `why_one.py` (the first steps), `loss.py` (the printed program; output in `loss_out.txt`), `l15_results.py` (reads the saved runs, writes `results.json`: every number of the page). Weights, data and the full tries stay outside the repo (`L15`, default `~/kb_data/rag/l15`).
- **Checks**: `check_numbers.py` (the text against `results.json`), `check_page.mjs <shots folder>`.
- **Versions**: TRL 1.20.0, Qwen2.5-1.5B-Instruct (Apache 2.0), HotpotQA (CC BY-SA 4.0), one RTX 5090.

## 2026-12-24, first build
- **Names**: `p1`, `a2` are the plain reward runs 1 and 2; `b1`, `b2` the coverage reward runs 1 and 2; `base` is the untrained model.
- **Said on the page**: coverage runs stopped at 150 steps instead of 250 (cost); `a2` and `b2` are second starts, and the first `b2` was making 3.7 searches when it ran out of memory. The charts draw the first starts as thin lines.
- **The 12-paragraph baseline** was planned (`plans/PLAN_C.txt`) and run after the 500 questions had been scored once, on the same questions.
- **Not planned**: the look into the first steps (section 4) and the count of late searches (section 7).
- **Ledger**: 7 units taken over from "Retrieval as a tool" (its Advanced tab still holds them): 131 to 134, 297, 356, 374.

## 2026-12-24, after round 1 of the reviews (newcomer, checker, expert)
- **Two rules for answers without tags**, both now stated: the test scores the whole last message, training gives F1 0 and reward 0. The fall from .401 to .197 is split in an aside (`the fall` in `results.json`; descriptive).
- **Section 4 promises no full reason**: most kept tries with a second search ended in words without tags (14 of 21), and the 9 paid ones at the fifth step came from 3 questions.
- **Corrected**: the restart of coverage run 2 also changed memory settings; the fall .389 to .340 in the outside study is PPO's; coverage run 1 stopped once too (55th step) and went on from step 50; 492 and 1,657 tokens for the rivals; 2,700 questions drawn.
- **The printed loss** adds 0.0001 to the spread, as the library does; without it equal rewards print nan.
- **Loss after advantage**: section 2 ends with the advantages, section 3 computes the loss of one real try in the order of the code; which one when is a section of its own.

## 2026-12-24, after round 2 (final polish)
- **A fair pair in section 4**: 20% of the early tries with a second search ended in the tags, against 37% of those with one search in the same steps (weighted by step; `results.json`). The 52% counts all steps alike and stands only under the closed table.
- **Full text** is saved for 16 of the 144 tries of each step, the marks for all.
- **Search-R1's step**: 512 questions with one try each, from the authors' `train_ppo.sh`.
- The planned average of the two coverage runs moved to a closed box: it describes neither model.
