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
| Lesson 7 | PUBLISHED (34 min); id 4405c17b0d0d818db272d27af5176f85 | brief_l7.txt |
| Lesson 10 | PUBLISHED 2026-12-24, 33 min + 7; card.py rerun on the RTX 5090: same results | brief_l10.txt |
| Lesson 11 | PUBLISHED (32 min + 5); id 4405c17b0d0d8176ace9fb53fc5a3a40 | brief_l11.txt |
| Lesson 18 | round 2 fixes done, PASSED (l18/reread_v3.md), polished by the lead; before publishing: table, finding, make_links.py, root copy of the lab, wiring items 14 to 19; two-card table of section 8 OPEN: approved by Khalid 2026-12-24; ~/kb_data/pytorch/two_cards_once.sh waits for both cards and runs it once; before publishing run make_links.py again | brief_l18.txt; the two-card timing needs the lead |
| Lesson 22 | round 2 fixes done, PASSED and polished (33 min + 5); align section 7 (custom_op) with lesson 21, publish after 21 | brief_l22.txt |
| Lesson 12 | round 1 fixes done (31 min + 7); review round 2: done; author on fix_r2 (complete), then a targeted reread of sections 3, 4 and 6 | brief_l12.txt |
| Lesson 21 | draft done (33 min + 11), round 3 done, PASSED (4, 4, 4), polished; being published with 22 (tag pt13); then lead_scripts/wire21_22.py; nothing run on the card yet; old parts on subclasses and modes (A5, A6) leave with lesson 22 | brief_l21.txt |
| Lesson 14 | draft done (28 min + 6), review round 1: cold read done, expert running, checker done, fix_r1 begun; open: precision_and_memory says fp32 for the loss under autocast (expert checks) | brief_l14.txt |
| Lesson 13 | draft done (25 min + 5), review round 1: cold read done, checker done, expert running, fix_r1 begun; img/memory_viz.webp is allowed | brief_l13.txt |
| Lesson 15 | being written | brief_l15.txt |
| Lesson 16 | being written | brief_l16.txt |
| Lesson 19 | draft done (28 min + 9), review round 1: cold read done, expert done, checker done; author on fix_r1 (complete); two-card run src/lesson19/speed.sh NOT approved yet: ask Khalid | brief_l19.txt |
| Lesson 23 | draft done (27 min + 5), review round 1: cold read done, checker done, expert running, fix_r1 begun | brief_l23.txt |
| Lessons 15, 17, 20, 24, 25 | briefs ready | brief_l12.txt ...; 25 is written last |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. In pages.json.

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.

Publishing a lesson: (1) Notion link page under the root id, its link line; (2) pages.json entry in its place; (3) OWNERS.md row; (4) LINKS and TIMES in src/lesson0/make_static.mjs, rebuild the root; (5) link "The next lesson" and "You need" in the neighbours; (6) the lesson's own checks, chk4.sh on all touched pages, push.sh with an exclude pattern for the unfinished folders.

## RESUMED 2026-12-24, 17:36: all seven agents below were sent on again (this list stays as a map of who does what)
Lessons 7 and 11 are LIVE (2026-12-24). Lesson 22 has its Notion page: 4405c17b0d0d81a6bd4dea99e8660ea4. Publish 21 and 22 together: lead_scripts/wire21_22.py (--dry first), tag pt13.
Two-card speed test of lesson 18: APPROVED by Khalid for one run, queued with ~/kb_data/pytorch/two_cards_once.sh (log review_work/l18/speed_run.log). Lesson 19's own test (fsdp2/src/lesson19/speed.sh, at most 170 s): asked, NOT answered; do not run or queue it without an explicit yes.
At most seven agents at once: count before each start.
