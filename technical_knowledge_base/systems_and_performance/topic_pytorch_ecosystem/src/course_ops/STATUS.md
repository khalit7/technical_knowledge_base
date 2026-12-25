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
| Lesson 13 | LIVE 2026-12-24 (33 min + 7), id 4405c17b0d0d819a8440ed9376bf5505, commit b82d83963 | brief_l13.txt |
| Lesson 15 | PASSED (4/4/4), repairs and tile card in, checks clean (33 min + 6); Notion id 4405c17b0d0d81f8b5dfd2bb0342592e; one short look at the tile card and the repairs, then wire script (pattern wire13.py; A11 of making_training_fast leaves, l15/ledger12.json, course row and prereqs 7, 13, 14 per l15/wiring.txt), publish after lesson 20; l15/resume.txt | brief_l15.txt |
| Lesson 16 | round 2 done, fix_r2.txt COMPLETE (items 1 to 6, E1 to E7, WHEN DONE): next, send it to author a89c6a27d8011e342; then targeted reread, publish; its A11 repeats lesson 23 and becomes a link; lesson 11 (loss.detach) needs a clause on reduce-overhead | brief_l16.txt |
| Lesson 19 | LIVE 2026-12-24 (33 min + 12), id 4405c17b0d0d81d09b71dc420c3df337; FSDP2 time "open"; two-card run DONE (speed.json; no further run without a new yes); author puts the times on the page (l19/fix_r4.txt), then expert reading, then push | brief_l19.txt |
| Lesson 20 | PASSED after a repair of section 7 (33 min + 13); Notion id 4405c17b0d0d814eb546c22e9e3a3562; author 18 removes the moved sections from distributed_pytorch (l18/fix_move20.txt); then lead: wire20.py "<new Advanced time of lesson 18>", full.sh pt20 dtensor, push (message msgpt20.txt) | brief_l20.txt |
| Lesson 23 | LIVE 2026-12-24 (33 min + 9), id 4405c17b0d0d8156a5c7c06b2c71fe9e; AT LESSON 16: the torch_compile lines of l23/links.txt and its A11 (tcp-s11) leave; world_draw.js slogan changed, so rebuild all course pages once at the end | brief_l23.txt |
| Lesson 17 | round 1: all fixes in the text; E2 half done (4 of 6 card runs, numbers provisional), checks, time, text_v2, pt17, links, wiring open: l17/resume.txt says how to go on (card_tmp*.json there hold INVENTED numbers, never use); then round 2; publish with or after 16; l17/links.txt BEFORE l16/links.txt; lesson 16's DDP block (A8) needs a home in lesson 18 | brief_l17.txt |
| Lesson 24 | round 1: all fixes in the text; NO checks yet on it, check_numbers.py must be updated, links, ledger, time, text_v2 open: l24/resume.txt; then round 2; rebuilt page libraries_on_top_of_pytorch, 3c65c17b0d0d81019d98f99978dc26f6 | brief_l24.txt |
| Lesson 25 | not begun; written last, when 16, 17, 20 and 24 have settled | brief_l25.txt |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. In pages.json.

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.

Publishing a lesson: (1) Notion link page under the root id, its link line; (2) pages.json entry in its place; (3) OWNERS.md row; (4) LINKS and TIMES in src/lesson0/make_static.mjs, rebuild the root; (5) link "The next lesson" and "You need" in the neighbours; (6) the lesson's own checks, chk4.sh on all touched pages, push.sh with an exclude pattern for the unfinished folders.

## RESUMED 2026-12-24, 17:36: all seven agents below were sent on again (this list stays as a map of who does what)
Lessons 0 to 14, 18, 19, 21, 22 and 23 are published (20 of 26). Pattern for publishing a rebuilt page: lead_scripts/wire12.py (change its constants), led18.py for ledger keys, full.sh <tag> <folder> "<EX>" for all checks, then push.sh.
Two-card speed tests: lessons 18 and 19, each run once, done. A further run needs a new yes.
At most seven agents at once: count before each start.

## STOPPED FOR THE NIGHT 2026-12-24, 23:15 (resume here)
Live: 20 of 26 (0 to 14, 18, 19, 21, 22, 23). NOT live, applied in this worktree and uncommitted: lesson 20 with its links on 18 pages (wire20.py has RUN, do not run it again), lesson 18's clean-up, lesson 19's two-card times. They go out in ONE push, tag pt20.
Copies of the scratch scripts: ~/kb_data/pytorch/review_work/lead_scripts/scratch_2026-12-24/ (a reboot clears /tmp; put them back into the scratchpad and correct the path S if the session is new). Backup of all uncommitted files: ~/kb_data/pytorch/backup_2026-12-24.tar.gz.
1. Read l19/expert_v4.md, correct what it found, rebuild fsdp2, its check_numbers.
2. Read the results of full.sh pt20 dtensor (o_pt20/ in the scratchpad; run it again if gone or if pages changed since: ex20.txt is the exclusion list). check_times --fix reads DRAFTS: it wrote 33+7 and 30+7 for torch_compile and libraries; live is 36+14 and 27+12.
3. git fetch; is origin/main ahead? The worktree must sit on it before the push. push.sh pt20 .../dtensor "splitting a layer over the cards" 4405c17b0d0d814eb546c22e9e3a3562 "$(cat ex20.txt)". fsdp2/src/lesson19/speed.json must be in the commit; distributed_pytorch and dtensor go together.
4. Lesson 15: l15/resume.txt; then a wire script (pattern wire13.py), publish.
5. Lesson 16: l16/expert_v2.md (may have a part NOT CHECKED YET) into l16/fix_r2.txt with a WHEN DONE paragraph, to its author. Lessons 17 and 24: l17/resume.txt, l24/resume.txt, authors go on with fix_r1, then round 2. Lesson 25 last.
Author agents can be resumed by SendMessage only within the same session; otherwise start a new author with the brief, the fix list and resume.txt.
