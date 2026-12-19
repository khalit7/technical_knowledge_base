# Course status and how to resume (read this first after any interruption)

The inference and serving course (plan: `../course.md`, to be approved by Khalid). Khalid's answers (2026-12-19): from zero; all four goals (build, internals, judge and debug, interviews and design); both RTX 5090s with vLLM, SGLang and llama.cpp in uv venvs under `~/kb_data/inference/`, no Docker, one GPU job at a time under the bench lock; published numbers for datacenter fleets, sourced and dated; same freedom with the old children as the hardware course (reuse, restructure, retitle, merge; overlapping pages in other topics linked, not folded); after the plan is approved, run start to finish autonomously, publishing each lesson as it passes review.

## How to resume
An hourly watchdog (session cron) re-reads this file. Same procedure as the hardware course (`topic_hardware/src/course_ops/STATUS.md`, "How to resume"), with these paths: durable working files `~/kb_data/inference/` and `~/kb_data/inference/review_work/` (inventories `inv/`, machine probe `world_probe/`, summaries `summ/`, fix lists); prompts in this folder. Bench lock: `KB_SCRATCH=~/kb_data/inference/scratch`.

## Keeping the machine awake
Running since 2026-12-19 (approval): `systemd-inhibit` pid in `~/kb_data/inference/inhibit.pid`; `sleep-inactive-ac-type` set to `nothing` (was `suspend`). At course end: kill the pid, `gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type suspend`, delete the watchdog cron.

## Stages
| Stage | State | Notes |
|---|---|---|
| Opening questions | done 2026-12-19 | answers above |
| Inventories | done 2026-12-19 | inv_a (root, batching, sampling), inv_b (speculative, vllm, sglang), inv_c (local, distributed, production) in `~/kb_data/inference/review_work/inv/` |
| Machine probe | done 2026-12-19 | `~/kb_data/inference/review_work/world_probe/` (BRIEF.txt, REPORT.md) |
| Plan | approved 2026-12-19 | driver: no change, teach with Triton if no root-free fix; prereqs: L3 needs hardware L4, L11 needs LLM training L6 |
| World | running (setup agent, brief world_brief.txt) | kernel fix attempt, harness, toy server, workloads, 14B download, world_draw.js |
