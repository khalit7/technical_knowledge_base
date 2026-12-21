# Course status and how to resume (read this first after any interruption)

The SWE and system design course (plan: `../course.md`, to be written, then approved by Khalid). Khalid's answers (2026-12-20): from zero (has served a model; has not built a backend API, used SQL in depth or run a service in production); all four goals (build, internals, judge and debug, interviews and design); CPU only; Docker allowed (installed 2026-12-20 by Khalid: docker.io 29.1.3, Compose 2.40.3; this user is in the docker group, use `sg docker -c "..."` until a new login); open-source only, no paid services or cloud accounts; same freedom with the old children; overlapping pages in other topics linked, not folded; ownership with the inference course: this course owns queueing, SLOs, load testing and observability in general, inference applies them to LLM serving; after approval, run start to finish autonomously, publishing each lesson as it passes review. Runs in parallel with the inference and serving course; the two share the limit of about four agents at once.

## How to resume
Same procedure as the hardware course (`topic_hardware/src/course_ops/STATUS.md`, "How to resume"), with durable working files in `~/kb_data/swe/` and `~/kb_data/swe/review_work/`. Containers: every lab starts and stops its own (`docker compose down -v`), under a lock named `docker` (lock.sh, `KB_SCRATCH=~/kb_data/swe/scratch`) when a lab needs ports or heavy CPU; nothing left running.

## Stages
| Stage | State | Notes |
|---|---|---|
| Opening questions | done 2026-12-20 | answers above |
| Inventories | done 2026-12-20 | inv_a (root, backend API, distributed systems, queues), inv_b (reliability, observability, capacity, ML system design), inv_c (testing, code design, case studies) in `~/kb_data/swe/review_work/inv/` |
| Lab probe | done 2026-12-20 | `~/kb_data/swe/review_work/probe/` |
| Plan | approved 2026-12-20 | prereqs: L1 keeps Protocols HTTP, L13 needs inference lesson 0 |
| World | DONE 2026-12-20 (check_world 425 OK, check_draw 214 OK; 8 canonical runs; quote spreads near the knee and in the faults run) | the app, the model stub, compose stacks, harness, figure code |
| Pilot: lesson 0 (root) | PUBLISHED 2026-12-20 | 6 rounds + final polish; round 6: all sections 4-5 except s7 (walls map) at 3; expert round 6 errors fixed; 39 + 20 min; published per Khalid's lesson 3 choice (publish, he reads) |
| Pilot: lesson 5 (latency_and_queueing, new) | PUBLISHED 2026-12-20 (Notion 43c5c17b0d0d817aa6dde057a267d521) | 3 rounds + final polish + final expert check; all sections 4-5; 37 + 10 min; prereq set to lesson 1 (as its You need line says): reconcile with the plan's chain at the wiring pass |
| Lesson 1 Building a backend API (`building_a_backend_api`, rebuilt in place) | PUBLISHED 2026-12-21 (title "Building a backend API: requests, handlers and concurrency"; Notion renamed; prereqs root + HTTP) | 6 rounds + final polish; final scores: 3 sections at 5, 5 at 4, s4 and s8 at 3 before polish; 47 + 12 min, Advanced 24; quotes updated on 12 pages |
| Lesson 2 The database behind a service (`database_behind_a_service`, new) | PUBLISHED 2026-12-21 (Notion 43d5c17b0d0d814589b9c615e4503d7e; prereq lesson 1) | 6 rounds + final polish; final scores: s3 at 5, rest 4, s2 at 3 before polish (generic plan settled: two main-line sentences, rest in aside); 47 + 10 min |
| Lesson 3 Testing: from unit tests to CI (`testing_and_quality`, rebuilt in place) | PUBLISHED 2026-12-21 (Notion renamed; prereq lesson 2) | 6 rounds + final polish; 47 + 16 min, Advanced 47 + 17; measured: race 800 of 800, property sweep, fault tests, mutation, flaky runs, CI run locally; 4 app bugs for the wiring pass |
| Lesson 4 Code design: changing code safely (`code_design`, rebuilt in place) | author writing (brief ~/kb_data/swe/review_work/brief_l4.txt, started 2026-12-21) | |

Ownership decided with the inference course (2026-12-20): this course owns queueing theory, Little's law, SLOs, load testing and coordinated omission in general (capacity and reliability lessons); inference lesson 5 teaches only what serving needs on its own running world and links here; ML system design's engine numbers move to the inference lessons that measure them. Either may be written first: old folders keep their links.

World items found in review (2026-12-21): the world's containers run with Docker's default open-file limit of 1,024 (no ulimits in the compose stacks): any lab past about 1,000 open connections (lessons 6, 11, 14 load tests) needs `ulimits: nofile: 65536`, or its numbers measure the limit; uvicorn `--workers` never sets TCP_NODELAY (uvicorn 0.37 binds its own socket), adding about 40 ms per reply through Nagle and delayed ACK: any multi-worker run needs the patch the lesson 1 expert wrote (`~/kb_data/swe/review_work/expert_l1/conc_app_nd.py`) or a different server setup. Lessons 0 and 5 (published) ran single-process at low concurrency: not affected (checked: no workers or ulimits in the world's files).

World suggestions from lesson 1, round 1 (2026-12-21, for the wiring pass): add `ulimits: nofile: 65536` to the world's compose stacks; bound v1's `limit` with `Query(20, ge=1, le=100)`; in `need_user`, compare bytes (a non-ASCII token gives 500 for an existing user); check v3 under `--workers` for the missing TCP_NODELAY. 12 pages quote building_a_backend_api as "32 min": check_times at publish.
World: the image's --timeout-graceful-shutdown 30 breaks lesson 1's own bound rule (docker stop waits 10 s; about 25 s fits Kubernetes's 30): change at wiring (2026-12-21).

From lesson 2 (2026-12-21, wiring): lesson 1 and other pages may still call lesson 2 "being built"; the world app's POOL=10 is unexplained by the wiki rule (about 4 active on 2 cores), the page says so.

World suggestions from lesson 3 (2026-12-21, wiring): auth.user_from_token should refuse non-ASCII tokens and accept only ASCII digits (at most 18) as the id (today the superscript two and an accented e give a 500); main.py should refund or store a reply cut after the first token; give the model call a default deadline; set COVERAGE_FILE in the world test docs (a .coverage file landed in src/world).
- SWE lesson 1 summary and the event-loop section say the loop switches 'at every await'; more exactly it switches only when an await reaches something not ready (lesson 3 section 2 depends on it). Fix in the wiring pass.
- World suggestion from lesson 3 round 4 (2026-12-21): with no model deadline, a stalled model call stores an EMPTY reply (0 characters) with a 200 after 3 s and keeps the credit; the handler should refuse to store or charge an empty reply.
