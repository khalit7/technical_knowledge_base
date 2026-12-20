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
| Lesson 1 Building a backend API (`building_a_backend_api`, rebuilt in place) | author writing (brief ~/kb_data/swe/review_work/brief_l1.txt) | |
| Lesson 2 The database behind a service (`database_behind_a_service`, new) | author writing (brief ~/kb_data/swe/review_work/brief_l2.txt) | |

Ownership decided with the inference course (2026-12-20): this course owns queueing theory, Little's law, SLOs, load testing and coordinated omission in general (capacity and reliability lessons); inference lesson 5 teaches only what serving needs on its own running world and links here; ML system design's engine numbers move to the inference lessons that measure them. Either may be written first: old folders keep their links.
