# Course status and how to resume (read this first after any interruption)

The hardware course (plan: `../course.md`, approved by Khalid 2026-12-18). Khalid asked for it to run **start to finish autonomously**: publish each lesson as it passes review, create Notion link pages, no questions unless a decision is truly his. Lesson 9 requires LLM training lesson 6 (model parallelism). Timings only (no hardware counters).

## How to resume (a usage limit, a crash, a new session)
An hourly watchdog (a session cron, created 2026-12-18) re-reads this file and restarts stalled stages while the session that created it stays open; in a new session, recreate it (CronCreate) after resuming.
1. `git pull`; read this file, `../course.md`, `.claude/skills/explainer-page/orchestration/topic-pipeline.md` ("A course") and `.claude/skills/explainer-page/build/review.md`.
2. Check the table below and the working tree (`git status`). Subagents do not survive an interruption: a stage marked "running" whose agent is gone must be restarted. An author stopped mid-edit may have left a page half changed: start a fresh author with `author_resume.txt` (slots `__FOLDER__`, `__FIXLIST__`) and the fix list saved under `~/kb_data/hardware/review_work/`.
3. Durable working files: `~/kb_data/hardware/` (downloads, big artefacts) and `~/kb_data/hardware/review_work/` (inventories `inv/`, the machine probe `world_probe/`, extracted lesson texts, summaries `summ/`, fix lists, raw reports, `course_notes.txt` for findings that span lessons). Scratch (`/tmp/...`) is not durable.
4. Prompts here: `coldread_prompt.txt` (slots `__SUMMARIES__`, `__LESSON__`, `__OUT__`), `checker_prompt.txt` (`__LESSON__`, `__REPORT__`, `__OUT__`; run on sonnet), `expert_prompt.txt` (`__FOLDER__`, `__N__`, `__SOURCES__`, `__OUT__`), `lesson_prompt.txt` (`__FOLDER__`, `__TITLE__`, `__N__`, `__INVENTORY__`, `__EXTRA__`), `world_brief.txt`, `author_resume.txt`. Inventories in `inventories/` (inv_a root + performance_math, inv_b gpu_architecture + memory_technology, inv_c tpus + interconnects + power, REPORT.md the machine probe). For lesson 9 and later, the cold read also gets the LLM training course's lessons 5 and 6 summaries (`~/kb_data/hardware/review_work/summ/llm5.txt`, `llm6.txt`, extracted from the published pages).
5. Extract a lesson's text and summary: `python3 html_utils/lesson_text.py <page> <out.txt> --summary <sum.txt>`; regenerate every earlier lesson's summary from the published page before each cold read.
6. Review rule: cold read + checker + expert per round, one combined fix list to the author (sources for every correction; verify every wording yourself against the code, JSON or source before sending), stop when every section is 4-5, no explain-back error and no expert error, cap 6 rounds (then a final polish and publish, recording the cap). A section stuck at 3 for two rounds gets a structural fix. Save reports to the page's `src/review/<date>_<kind>_v<n>.md` with local paths scrubbed.
7. Publish per `sync-kb-github`: checks, explicit paths, Notion link page for a new page, `pages.json` entry (the lead edits it), push only when no site run is in progress, verify the deploy.

## Keeping the machine awake (2026-12-18)
A `systemd-inhibit --what=sleep:idle --mode=block` process (who "claude-hardware-course", `sleep infinity`, pid in `~/kb_data/hardware/inhibit.pid`) holds off suspend; check with `systemd-inhibit --list`, restart it after a reboot. GNOME's idle suspend on AC was set to nothing (it was `suspend`). When the course is finished: kill that process and run `gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type suspend`.

## Stages
Update this table at every change of stage (it is the record a resumed session trusts).

| Stage | State | Notes |
|---|---|---|
| Plan | done | `../course.md` approved 2026-12-18 |
| World | done (fixed c83112da8: token timing, short-run power lower bounds) | `../world/` built 2026-12-18, checked by the lead (bf16 8192 matmul 2x8192^3/4.98 ms = 220.8 TFLOP/s, 96% of datasheet at 2647 MHz; 0.5B and 7B memory floors recomputed from bf16 weights / 1684 GB/s; CPU 104x; check_world 681 OK; demo screenshots fine). fp8: cuBLAS accumulates fp32 yet runs 1.32-1.51x the whitepaper FP8-with-FP32-accumulate peak (half-rate row does not bind fp8 here; power cap holds it). Known flaws for authors: the roofline has one outlier bf16 point near intensity 15 and an fp32 dip past the ridge (unexplained); its legend overlaps points at 390 px; MI300X/MI355X numbers from search excerpts (re-read amd.com); 0.5B eager batch 1 cheaper than batch 2 unexplained. |
| Lesson 0 (root) | final polish | pilot; r6: s6 at 3 (cap), rest 4-5; expert 3 small errors; `l0/fix_final.txt` sent; then publish (root title stays Topic: hardware) |
| Lesson 1 What a processor does (`what_a_processor_does`, new) | fixing r1 | r1: s5, s6 at 3; expert 5 small errors; `l1/fix_r1.txt` sent |
| Lesson 2 Inside a GPU (`gpu_architecture`, reused) | PUBLISHED 783bb2972 | 40 + 8 min; s3 ended at 3 (recorded); retitled everywhere |
| Lesson 3 Memory (`memory_technology`, reused) | fixing r1 | r1: s3, s4, s7 at 3; expert 6 small errors; `l3/fix_r1.txt` sent |
| Lesson 4 The roofline (`the_roofline`, new) | todo | |
| Lesson 5 Number formats in silicon (`number_formats_in_silicon`, new) | todo | |
| Lesson 6 Performance math (`performance_math`, reused) | todo | |
| Lesson 7 Power, clocks and heat (`power_clocks_and_heat`, new) | todo | |
| Lesson 8 Connecting GPUs in a node (`connecting_gpus_in_a_node`, new) | todo | |
| Lesson 9 Networks for clusters (`interconnects_and_scaling`, reused) | todo | prereqs L8, LLM L6 |
| Lesson 10 TPUs and other accelerators (`tpus_and_other_accelerators`, reused) | todo | |
| Lesson 11 Making chips (`making_chips`, new) | todo | |
| Lesson 12 The data centre (`power_cooling_and_reliability`, reused) | todo | |
| Synthesis (13) (`choosing_and_sizing`, new) | todo | takes the root's calculator and chip atlas |
| Wiring pass | todo | |
