# PyTorch course: status

Works in the second worktree (branch topic2). Another session owns RAG, inference, SWE, LLM architecture, evaluation and benchmarks: never edit those pages. Work folder: `kb_data/pytorch/review_work` in the home folder (briefs, inventories, reviews). Method: the databases course's. Versions: torch 2.16.0+cu132 and the list in `../course.md`.

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-24 | with the CUDA boundary table; `for_cuda.md` collects what CUDA picks up |
| Inventories | done 2026-12-24 | inv_a (root, tensors), inv_b (fast training, torch.compile), inv_c (distributed, extending, libraries) |
| Running world (src/world/) | done 2026-12-24 | by-hand numbers recomputed by the lead; check_world.py 78 checks |
| Lesson 0 (root), pilot | passed; last polish (fix_r4), then publish | brief_l0.txt |
| Lesson 1, pilot | READY to publish (32 min + 5), GPU outputs confirmed | brief_l1.txt; new folder tensors_shape_dtype_device |
| Lesson 2 | READY to publish (31 min + 6) | brief_l2.txt; new folder combining_tensors |
| Lesson 3 | fixing round 2 | brief_l3.txt; new folder autograd |
| Lesson 8 | review round 2 (23 min + 4) | brief_l8.txt; rebuild in tensors_dispatcher_and_autograd |
| Lesson 4 | cold read and checker in; waiting for the expert, then fix_r1 | brief_l4.txt; new folder nn_module |
| Lesson 5 | being written | brief_l5.txt |
| Lessons 12 to 15 | briefs ready | brief_l12.txt to brief_l15.txt |

Notion link pages made (2026-12-24): lesson 1 4405c17b0d0d81a2bb0af0b37e4bb590; lesson 2 4405c17b0d0d81ceb1dcc73bf09d99f7. Not yet in pages.json.
| Lesson 6 | being written | brief_l6.txt |
| Lesson 9 | being written | brief_l9.txt |

For the other session (its pages, not edited here): inference `vllm` and `local_and_on_device_inference` (39_tab_more) quote 30 min for the PyTorch front page; it is 25 min.
