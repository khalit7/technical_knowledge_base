# PyTorch course: status

Works in the second worktree (branch topic2). Another session owns RAG, inference, SWE, LLM architecture, evaluation and benchmarks: never edit those pages. Work folder: `kb_data/pytorch/review_work` in the home folder (briefs, inventories, reviews). Method: the databases course's. Versions: torch 2.16.0+cu132 and the list in `../course.md`.

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-24 | with the CUDA boundary table; `for_cuda.md` collects what CUDA picks up |
| Inventories | done 2026-12-24 | inv_a (root, tensors), inv_b (fast training, torch.compile), inv_c (distributed, extending, libraries) |
| Running world (src/world/) | done 2026-12-24 | by-hand numbers recomputed by the lead; check_world.py 78 checks |
| Lesson 0 (root), pilot | PUBLISHED 2026-12-24 (546101c13), 25 min + 4 | brief_l0.txt |
| Lesson 1, pilot | PUBLISHED 2026-12-24, 32 min + 5 | brief_l1.txt; new folder tensors_shape_dtype_device |
| Lesson 2 | PUBLISHED 2026-12-24, 31 min + 6 | brief_l2.txt; new folder combining_tensors |
| Lesson 3 | PUBLISHED 2026-12-24, 32 min + 5 | brief_l3.txt; new folder autograd |
| Lesson 8 | PUBLISHED 2026-12-24, 24 min + 4; links marked [L9] and [L10] in l8/links.txt move when those lessons publish | brief_l8.txt; rebuild in tensors_dispatcher_and_autograd |
| Lesson 4 | PUBLISHED 2026-12-24, 33 min + 4 | brief_l4.txt; new folder nn_module |
| Lesson 5 | PUBLISHED 2026-12-24, 33 min + 5 | brief_l5.txt |
| Lesson 6 | PUBLISHED 2026-12-24, 33 min | brief_l6.txt |
| Lesson 9 | PUBLISHED 2026-12-24, 29 min + 7 | brief_l9.txt |
| Lesson 7 | round 2: cold read and expert running (34 min) | brief_l7.txt |
| Lesson 10 | PASSED (33 min + 7), polished; publish after lesson 6 with lead_scripts/wire10.py; card.py waits for card 0; id 4405c17b0d0d818e9c3ad541154903f9 | brief_l10.txt |
| Lesson 11 | round 1 fixes with its author (fix_r1.txt complete); then round 2 | brief_l11.txt |
| Lesson 18 | draft done (27 min + 5), review round 1: cold read and checker done, expert running, fix_r1 items 1 to 11 written; two-card table of section 8 OPEN: speed.sh was refused to the author by the permission system, needs the OK of Khalid | brief_l18.txt; the two-card timing needs the lead |
| Lesson 22 | being written before lesson 21, its prerequisite; align section 5 (an operator of your own) when 21 exists, publish after 21 | brief_l22.txt |
| Lesson 12 | being written | brief_l12.txt |
| Lesson 21 | being written | brief_l21.txt |
| Lessons 13 to 17, 19, 20, 23 to 25 | briefs ready | brief_l12.txt ...; 25 is written last |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. In pages.json.

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.

Publishing a lesson: (1) Notion link page under the root id, its link line; (2) pages.json entry in its place; (3) OWNERS.md row; (4) LINKS and TIMES in src/lesson0/make_static.mjs, rebuild the root; (5) link "The next lesson" and "You need" in the neighbours; (6) the lesson's own checks, chk4.sh on all touched pages, push.sh with an exclude pattern for the unfinished folders.
