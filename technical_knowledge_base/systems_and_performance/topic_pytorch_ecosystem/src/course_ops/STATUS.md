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
| Lesson 22 | round 2 fixes done, PASSED, last polish by the lead (l22/reread_v3.md) (33 min + 5); align section 7 (custom_op) with lesson 21, publish after 21 | brief_l22.txt |
| Lesson 12 | draft done (25 min + 4), review round 1: cold read done, expert and checker running | brief_l12.txt |
| Lesson 21 | draft done (27 min + 7), round 1 fixes with its author (fix_r1.txt complete); then round 2; nothing run on the card yet; old parts on subclasses and modes (A5, A6) leave with lesson 22 | brief_l21.txt |
| Lesson 14 | being written | brief_l14.txt |
| Lesson 13 | being written | brief_l13.txt |
| Lesson 16 | being written | brief_l16.txt |
| Lesson 19 | being written | brief_l19.txt |
| Lesson 23 | being written | brief_l23.txt |
| Lessons 15, 17, 20, 24, 25 | briefs ready | brief_l12.txt ...; 25 is written last |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. In pages.json.

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.

Publishing a lesson: (1) Notion link page under the root id, its link line; (2) pages.json entry in its place; (3) OWNERS.md row; (4) LINKS and TIMES in src/lesson0/make_static.mjs, rebuild the root; (5) link "The next lesson" and "You need" in the neighbours; (6) the lesson's own checks, chk4.sh on all touched pages, push.sh with an exclude pattern for the unfinished folders.

## RESUMED 2026-12-24, 17:36: all seven agents below were sent on again (this list stays as a map of who does what)
Seven agents were paused in mid-work; their files are on disk. Continue each with SendMessage by id (or a new agent with the same prompt file):
- Lesson 12 author a9dbc2e4b3fbe76d7 (brief_l12.txt, l12/links_note.txt); lesson 14 author addb3b7469acb38f9 (brief_l14.txt); lesson 21 author a98c016b5167beca4 (brief_l21.txt, l21/links_note.txt): first drafts.
- Lesson 18 author a66adc2e233364bf6: l18/fix_r1.txt, complete.
- Lesson 7 expert round 2 aa7b1cf48f9cd4a87 (l7/expert_v2_prompt.txt); then add its points and a WHEN DONE paragraph to l7/fix_r2.txt and send it to the author aa906fc2e4ed306f8.
- Lesson 11 expert round 2 afcd668d797110aac (l11/expert_v2_prompt.txt, extra questions: 357 MB = 96 + 240 + portions?, the 3 ms of handing over, why copies up to 1 MB return at once); then the same with l11/fix_r2.txt and the author aeecaecb85b4f283a.
- Lesson 22 expert a11f05bc0cade03e1 (l22/expert_v1_prompt.txt; extra: the FLOP counts and the last layer, _disabled_torch_function_impl, mode asleep against door open, peak memory and speed); then complete l22/fix_r1.txt for the author a31dcbf2ed77be44b.
Lessons 7 and 11 have Notion pages with link lines (ids in their rows). Their link changes are not written yet: lesson N wiring.txt lists them; pattern: lead_scripts/wire10.py.
OPEN with Khalid: the two-card speed test of lesson 18 (distributed_pytorch/src/lesson18/speed.sh) was blocked by the permission system. Do not run it without an explicit yes.
At most seven agents at once: count before each start.
