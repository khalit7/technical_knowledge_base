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
| Lesson 18 | PUSHED (f134d6903, 2026-12-24), 33 min + 7 | brief_l18.txt |
| Lesson 22 | LIVE (e16d657a5, 2026-12-24), 33 min + 5, page 4405c17b0d0d81a6bd4dea99e8660ea4 | brief_l22.txt |
| Lesson 12 | PUSHED (89b70879f, 2026-12-24), 33 min + 9 | brief_l12.txt |
| Lesson 21 | LIVE (e16d657a5, 2026-12-24), 33 min + 11 | brief_l21.txt |
| Lesson 14 | LIVE 2026-12-24 (33 min + 9), id 4405c17b0d0d81a1a7e6d4b3dfe2ab7d; its links in 13, 15, 17, 24 (l14/links.txt) go in when those publish | brief_l14.txt |
| Lesson 13 | passed (33 min + 7), id 4405c17b0d0d819a8440ed9376bf5505, wire13.py applied, checks running, tag pt19 | brief_l13.txt |
| Lesson 15 | round 2: cold read and expert done, author on fix_r2 (last dimension decides the layout; compiled create_block_mask; varlen_attn program); then targeted reread (s4, s5, s7), then publish | brief_l15.txt |
| Lesson 16 | round 2: cold read done, expert running, fix_r2.txt items 1 to 6 written; its A11 repeats lesson 23 and becomes a link; lesson 11 (loss.detach) needs a clause on reduce-overhead | brief_l16.txt |
| Lesson 19 | LIVE 2026-12-24 (33 min + 12), id 4405c17b0d0d81d09b71dc420c3df337; FSDP2 time "open"; two-card run src/lesson19/speed.sh NOT approved: ask Khalid; add lesson 13 to its prereqs when 13 is live | brief_l19.txt |
| Lesson 20 | round 2: cold read done, expert running, fix_r2.txt items 1 to 5 written; when live, measure lesson 18's Advanced tab again (about nine pages quote 36 min + 20 for it) | brief_l20.txt |
| Lesson 23 | LIVE 2026-12-24 (33 min + 9), id 4405c17b0d0d8156a5c7c06b2c71fe9e; AT LESSON 16: the torch_compile lines of l23/links.txt and its A11 (tcp-s11) leave; world_draw.js slogan changed, so rebuild all course pages once at the end | brief_l23.txt |
| Lesson 17 | round 1: cold read done, expert running, then checker; fix_r1.txt items 1 to 8 written; publish together with or after 16; apply l17/links.txt BEFORE l16/links.txt; lesson 16's DDP block (A8) needs a home in lesson 18 | brief_l17.txt |
| Lessons 20, 24, 25 | briefs ready, not begun; 25 is written last | brief_lN.txt |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. In pages.json.

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.

Publishing a lesson: (1) Notion link page under the root id, its link line; (2) pages.json entry in its place; (3) OWNERS.md row; (4) LINKS and TIMES in src/lesson0/make_static.mjs, rebuild the root; (5) link "The next lesson" and "You need" in the neighbours; (6) the lesson's own checks, chk4.sh on all touched pages, push.sh with an exclude pattern for the unfinished folders.

## RESUMED 2026-12-24, 17:36: all seven agents below were sent on again (this list stays as a map of who does what)
Lessons 0 to 12, 18, 21 and 22 are published (19 of 26). Pattern for publishing a rebuilt page: lead_scripts/wire12.py (change its constants), led18.py for ledger keys, full.sh <tag> <folder> "<EX>" for all checks, then push.sh.
Two-card speed test of lesson 18: run once, done. Lesson 19's own test (fsdp2/src/lesson19/speed.sh, at most 170 s): asked, NOT answered; do not run or queue it without an explicit yes.
At most seven agents at once: count before each start.
