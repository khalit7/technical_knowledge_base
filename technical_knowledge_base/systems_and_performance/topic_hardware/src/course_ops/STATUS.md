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
A `systemd-inhibit --what=sleep:idle --mode=block` process (who "claude-hardware-course", `sleep infinity`, pid in `~/kb_data/hardware/inhibit.pid`) holds off suspend (restarted 2026-12-19 after a reboot); check with `systemd-inhibit --list`, restart it after a reboot. GNOME's idle suspend on AC was set to nothing (it was `suspend`). When the course is finished: kill that process and run `gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type suspend`.

## Stages
Update this table at every change of stage (it is the record a resumed session trusts).

| Stage | State | Notes |
|---|---|---|
| Plan | done | `../course.md` approved 2026-12-18 |
| World | done (fixed again d39ae8e21: 7B untied embeddings, ridge 131, fp8, units); lesson 0 corrected and republished (pushed) | `../world/` |
| Lesson 0 (root) | PUBLISHED 07ddf8138 | 38 + 15 min; s6 ended at 3 (recorded); links lesson 1 as (coming): relink at L1 publish |
| Lesson 1 What a processor does (`what_a_processor_does`, new) | PUBLISHED | 39 + 4 min; Notion 43a5c17b0d0d817e96c9fc10a12fd4d1; relinked in L0 and L2; L3/L4/L5 relink at their publish |
| Lesson 2 Inside a GPU (`gpu_architecture`, reused) | PUBLISHED 783bb2972 | 40 + 8 min; s3 ended at 3 (recorded); retitled everywhere |
| Lesson 3 Memory (`memory_technology`, reused) | PUBLISHED | 44 + 6 min; retitled "Memory: the hierarchy from registers to DRAM" (pages.json, Notion, OWNERS); time quotes updated on 13 pages (performance_math: L6 author) |
| Lesson 4 The roofline (`the_roofline`, new) | PUBLISHED | 36 + 6 min; Notion 43a5c17b0d0d81d3b56ff233fb3e0298; linked from L0, L2, L3; L5 relinks at its publish |
| Lesson 5 Number formats in silicon (`number_formats_in_silicon`, new) | PUBLISHED | 39 + 4 min; Notion 43a5c17b0d0d817f82e3f8e8d545a450; linked from L0, L1, L2, L4 |
| Lesson 6 Performance math (`performance_math`, reused) | PUBLISHED | 3d780e253; retitled; prereqs L5 |
| Lesson 7 Power, clocks and heat (`power_clocks_and_heat`, new) | PUBLISHED | new Notion page 43a5c17b0d0d8182afedeb3e635ad72d; prereqs L6 |
| Lesson 8 Connecting GPUs in a node (`connecting_gpus_in_a_node`, new) | PUBLISHED | Notion 43a5c17b0d0d81e3a690d53e7e62cb29; prereqs L7; 7 ledger units owned by L9 to repoint at L9 publish |
| Lesson 9 Networks for clusters (`interconnects_and_scaling`, reused) | PUBLISHED | retitled; prereqs L8 + LLM6; times quoted on 13 pages updated |
| Lesson 10 TPUs and other accelerators: systolic arrays to wafer-scale (`tpus_and_other_accelerators`, reused) | PUBLISHED 2026-12-19 | 47 + 18 min; retitled (pages.json, Notion, OWNERS); prereqs L9; s4 at 3 in all six rounds (recorded); links lesson 11; times quoted on 8 pages updated; root ledger units 195 (to performance_math) and 233 (to tpus, key 9,216) repointed. Wiring pass: learning map warns that L10's and L11's You need lines do not link their chain prereqs (L9, L10) |
| Lesson 11 Making chips (`making_chips`, new) | PUBLISHED f202500d4 | 41 + 4 min; Notion 43b5c17b0d0d8190b595c227d2aae4b1; prereqs L10; opening, s1, s3, s8 ended at 3 (recorded); linked from L0, L1, L3. L12 relinks it at its publish (plain-text mentions); L10's "Next" line links it at L10's publish. Wiring pass: gpu_architecture Adv A9 to A12 say they "move to lesson 11 when it is built": decide and fix. Root ledger: unit 233 (Ironwood 1.2 TB/s, owned by interconnects_and_scaling) LOST at HEAD, and unit 195 (owned by tpus) LOST in L10's draft: repoint both at L10's publish |
| Lesson 12 The data centre (`power_cooling_and_reliability`, reused) | review r4 fixes running | r4: s5 and s9 at 3 (s9 fourth round), expert no errors; `l12/fix_r4.txt` with author (`l12/author_r4_prompt.txt`); then r5. At publish: link lesson 11 (43b5c17b0d0d8190b595c227d2aae4b1) in the opening's You need, section 1 and the More card; world note on GB200 120 kW aligned to the user guide (uncommitted, in src/world) |
| Synthesis (13) (`choosing_and_sizing`, new) | todo | takes the root's calculator and chip atlas |
| Wiring pass | todo | |
