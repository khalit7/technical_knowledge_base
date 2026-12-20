# Course status and how to resume (read this first after any interruption)

The inference and serving course (plan: `../course.md`, to be approved by Khalid). Khalid's answers (2026-12-19): from zero; all four goals (build, internals, judge and debug, interviews and design); both RTX 5090s with vLLM, SGLang and llama.cpp in uv venvs under `~/kb_data/inference/`, no Docker, one GPU job at a time under the bench lock; published numbers for datacenter fleets, sourced and dated; same freedom with the old children as the hardware course (reuse, restructure, retitle, merge; overlapping pages in other topics linked, not folded); after the plan is approved, run start to finish autonomously, publishing each lesson as it passes review.

## How to resume
An hourly watchdog (session cron) re-reads this file. Same procedure as the hardware course (`topic_hardware/src/course_ops/STATUS.md`, "How to resume"), with these paths: durable working files `~/kb_data/inference/` and `~/kb_data/inference/review_work/` (inventories `inv/`, machine probe `world_probe/`, summaries `summ/`, fix lists); prompts in this folder. Bench lock: `KB_SCRATCH=~/kb_data/inference/scratch`.

## Keeping the machine awake
Running again since 2026-12-20 morning: `systemd-inhibit` pid in `~/kb_data/inference/inhibit.pid`; `sleep-inactive-ac-type` is `nothing` (was `suspend`); hourly watchdog cron recreated. At course end (or another pause): kill the pid, set `sleep-inactive-ac-type` back to `suspend`, delete the cron.

## Stages
| Stage | State | Notes |
|---|---|---|
| Opening questions | done 2026-12-19 | answers above |
| Inventories | done 2026-12-19 | inv_a (root, batching, sampling), inv_b (speculative, vllm, sglang), inv_c (local, distributed, production) in `~/kb_data/inference/review_work/inv/` |
| Machine probe | done 2026-12-19 | `~/kb_data/inference/review_work/world_probe/` (BRIEF.txt, REPORT.md) |
| Plan | approved 2026-12-19 | driver: no change, teach with Triton if no root-free fix; prereqs: L3 needs hardware L4, L11 needs LLM training L6 |
| World | DONE 2026-12-20 (checked by the lead: floor 8.40 ms, 256-user compute 166 TFLOP/s by hand; screenshots read) | backend: vLLM default FlashAttention 2 for every canonical number (Triton 4 to 10% faster: a lesson 6 finding); SGLang low gap p99 is real scheduling; 14B fits only across two cards; local paths scrubbed from run JSONs |
| Lesson 0 (root) | PUBLISHED 2026-12-20 (commit d40ee9798) | 6 rounds + final polish; round 6 all 4-5, expert no error; 39 + 15 min |
| Lesson 3 Batching (`continuous_batching`, new) | PUBLISHED 2026-12-20 (Notion 43c5c17b0d0d814e9431da6e8c3da86e) | 6 rounds + final polish; s4 and s5 at 3 for a newcomer; Khalid chose "publish, he reads" |
| Lead lessons from the pilot | 2026-12-20 | (1) a section stuck at 3 gets the approach change at once (idea, input, measured effect; mechanics whole in one aside), not patches; (2) fix lists give the problem and its source, never a ready sentence: four errors on these pages came from the lead's wording; (3) run the checker every round |
| Lesson 1 Generating text (`prefill_decode_and_kv_cache`, new) | PUBLISHED 2026-12-20 | 6 rounds + final polish; round 6: s1-5 at 4, s6 (latency metrics) at 3; expert no errors rounds 5-6; 38 + 17 min; published per Khalid's rule. Wiring: lesson 3 calls it "(being built)"; lesson 0's "1.33 ms" promise should point here; lesson 2 links it by relative path (swap to n:<id>) |
| Lesson 2 Sampling and decoding (`sampling_and_decoding`, rebuilt in place) | PUBLISHED 2026-12-21 | 6 rounds + final polish; round 6: s9 (batch invariance) at 3, the rest 4-5; expert round-6 errors fixed; 45 + 16 min; title renamed in pages.json and Notion; published per Khalid's rule |
| Lesson 4 The KV cache as memory (`batching_kv_cache_and_scheduling`, rebuilt in place) | author writing (brief ~/kb_data/inference/review_work/brief_l4.txt) | |
