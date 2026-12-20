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
| Lesson 0 (root) | review round 1 running (cold read + expert) | built 2026-12-20: 32 + 9 min; Advanced holds the old root intact with "moves to lesson N" notes; 28 fat ledger units were already missing at HEAD (listed in the author report, not restored) |
| Lesson 3 Batching (`continuous_batching`, new) | round 1 fixes with the author | fix list `~/kb_data/inference/review_work/l3/fix_r1.txt`; R1 scores 3-5 (s5 at 3); expert 3 errors |
