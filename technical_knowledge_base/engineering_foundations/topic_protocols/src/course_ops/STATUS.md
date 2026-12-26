# Protocols course: status

Works in the second worktree (branch topic2). Another session owns the agents course, RAG, inference, SWE, LLM architecture, evaluation and benchmarks: never edit those pages. Work folder: `kb_data/protocols/review_work` in the home folder (machine rules, decisions, briefs, inventories, reviews). Method: the PyTorch course's (its `course_ops/STATUS.md` has the publishing steps).

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-26 | |
| Inventories | done 2026-12-26 | inv_a (root, networking, DNS), inv_b (TLS, SSH, auth), inv_c (HTTP, service APIs, streaming), inv_d (MCP, agent to agent) |
| Running world (src/world/) | done 2026-12-26 | 23 stages, 22 failures; by-hand numbers recomputed by the lead; image proto-world:2 |
| Lesson 0, pilot | PUBLISHED 2026-12-26 (82989723e) | 25 min; two rounds, re-read, expert on the last changes |
| Lesson 1, pilot | PUBLISHED 2026-12-26 (82989723e) | 31 min; id 4425c17b0d0d816a84c1e417801c9bc7 |
| Lesson 2 | PUBLISHED 2026-12-26 (2456e1394) | 30 min; two rounds, expert on the last changes |
| Lesson 3 | PUBLISHED 2026-12-26 (f84db2d72) | 32 min; three readings; id 4425c17b0d0d81ffa332f1848df542ed |
| Lesson 4 | PUBLISHED 2026-12-26 (2456e1394) | 32 min |
| Lesson 5 | PUBLISHED 2026-12-26 (f84db2d72) | 33 min; three readings; id 4425c17b0d0d811d9d9ae4fd3839edf6 |
| Lesson 6 | PUBLISHED 2026-12-26 (f84db2d72) | 33 min; four rounds; its certificate sections moved to lesson 7 |
| Lesson 7 | PUBLISHED 2026-12-26 (f84db2d72) | 33 min; four readings; id 4425c17b0d0d81f087b8d9032578d1e9 |
| Lesson 8 | PUBLISHED 2026-12-26 (b3608a1c2) | 33 min; On the wire tab moved there from the root |
| Lesson 9 | PUBLISHED 2026-12-26 (821196d75) | 33 min; five versions, focused reader; id 4425c17b0d0d81f59aa9d670646819d3 |
| Lesson 10 | PUBLISHED 2026-12-26 (821196d75) | 33 min; section 4 rebuilt, focused reader; id 4425c17b0d0d81eebc0aecc568a66a14 |
| Lesson 11 | PUBLISHED 2026-12-26 (821196d75) | 33 min; was "Service APIs", old page in Advanced |
| Lesson 12 | PUBLISHED 2026-12-26 (821196d75) | 33 min; id 4425c17b0d0d819785d5d953a6064571 |
| Lesson 13 | live (9b2040654) | |
| Lesson 15 | live (9b2040654) | |
| Lesson 20 | live (9b2040654) | |
| Topic end | DONE 2026-12-26 | 23 pages live; stale check: nothing on our pages; note for the other session: ~/kb_data/protocols/NOTE_FOR_OTHER_SESSION.md |
| Lesson 14 | live (d754a6813) | id 4425c17b0d0d8140b4f4cbf933fc0466; one link title corrected after, goes out with the next push |
| Lesson 16 | live (8193d011f) | id 4425c17b0d0d81dfa366f6ff8f0f06da |
| Lesson 17 | live (2307eb1b0) | id 3c65c17b0d0d813f9695dc4175c44cbb |
| Lesson 18 | live (2307eb1b0) | id 4425c17b0d0d817e997be84cf287eb48 |
| Lesson 21 | live (b5e866ea4) | id 4425c17b0d0d81c1ae34e8d4c1739fe8 |
| Lesson 19 | LIVE (99dae762a) | |
| Lesson 22 | live | id 4425c17b0d0d8106bc4dcb49cb56bc01; the Failure lab and the Protocol atlas moved there from the root |
| Comparison across lessons | done and LIVE (3d97fba94): corrections in 15 lessons | |

## Left open on purpose
- Weakest places: lesson 19, section 7 (longest and densest); lesson 22, sections 6 and 7 (reader 4 of 5) and its sentence on open SSH sessions (not tested). Nothing was tried on macOS or Windows.
- The world (`src/world/`), no effect on what a page says: the login server answers an unknown scope with a page instead of `invalid_scope`; a resent webhook keeps its old time and signature; `app.py` does not end login sessions after Max-Age; certificates carry no address of their issuer, so lesson 22 takes the middle one from our own authority.
