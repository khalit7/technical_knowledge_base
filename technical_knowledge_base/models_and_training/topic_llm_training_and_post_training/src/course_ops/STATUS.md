# Course status and how to resume (read this first after any interruption)

The LLM training and post-training course (plan: `../course.md`, approved by Khalid 2026-12-16). Khalid asked for it to run **start to finish autonomously**: publish each lesson as it passes review, create Notion link pages, no questions unless a decision is truly his. Lesson 11 requires RL Lesson 8.

## How to resume (a usage limit, a crash, a new session)
An hourly watchdog (a session cron at :17, created 2026-12-16, expires after 30 days) re-reads this file and restarts stalled stages while the session that created it stays open; in a new session, recreate it (CronCreate) after resuming.
1. `git pull`; read this file, `../course.md`, `.claude/skills/explainer-page/orchestration/topic-pipeline.md` ("A course") and `.claude/skills/explainer-page/build/review.md`.
2. Check the table below and the working tree (`git status`). Subagents do not survive an interruption: a stage marked "running" whose agent is gone must be restarted. An author stopped mid-edit may have left a page half changed: start a fresh author with `author_resume.txt` (slots `__FOLDER__`, `__FIXLIST__`) and the fix list saved under `~/kb_data/llm_training/review_work/`.
3. Durable working files live in `~/kb_data/llm_training/` (checkpoints, token arrays) and `~/kb_data/llm_training/review_work/` (extracted lesson texts, summaries, fix lists, raw reports). Scratch (`/tmp/...`) is not durable.
4. Prompts: `coldread_prompt.txt` (slots `__SUMMARIES__` = summary files, `__LESSON__`, `__OUT__`), `checker_prompt.txt` (`__LESSON__`, `__REPORT__`, `__OUT__`; run on a different model, sonnet), `expert_prompt.txt` (`__FOLDER__`, `__N__`, `__SOURCES__`, `__OUT__`), `lesson_prompt.txt` (`__FOLDER__`, `__TITLE__`, `__N__`, `__INVENTORY__`, `__EXTRA__`), `world_brief.txt`. Inventories of the old pages: `inventories/inv_a.md` (root, pretraining, distributed), `inv_b.md` (PEFT, quantization, distillation), `inv_c.md` (alignment, reward hacking, the line with RL Lesson 8), `world.md` (the world's design).
5. Extract a lesson's text and summary: `python3 html_utils/lesson_text.py <page> <out.txt> --summary <sum.txt>`; regenerate every earlier lesson's summary from the published page before each cold read.
6. Review rule: cold read + checker + expert per round, one combined fix list to the author (sources for every correction, the author verifies), stop when every section is 4-5, no explain-back error and no expert error, cap 6 rounds (then a final polish and publish, recording the cap). Save reports to the page's `src/review/2026-12-16_<kind>_v<n>.md` with local paths scrubbed.
7. Publish per `sync-kb-github`: checks, explicit paths, Notion link page for a new page, `pages.json` entry (new pages: the lead adds it), push only when no site run is in progress, verify the deploy.

## Keeping the machine awake (2026-12-16)
A `systemd-inhibit --what=sleep:idle --mode=block` process (who "claude-llm-course", `sleep infinity`) holds off suspend; check with `systemd-inhibit --list`, restart it after a reboot. GNOME's idle suspend on AC was also set to nothing (it was `suspend`). When the course is finished: kill that process and run `gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type suspend`.

## Stages
Update this table at every change of stage (it is the record a resumed session trusts).

| Stage | State | Notes |
|---|---|---|
| Plan | done | `../course.md` approved 2026-12-16 |
| World | done | `../world/` built and checked by the lead 2026-12-16 (check_world 0 mismatches; params recounted by hand; demo screenshots fine). Base/sft/dpo/grpo all-three rate 0.004/0.361/0.818/0.956. Known flaw: pipeline boxes truncate sub-labels at 1400 px |
| Lesson 0 (root) | final polish | cap reached after r6 (5,5,5,5,3,4,5,4,5; no explain-back error; expert 2 small errors). Final polish `l0/fix_final.txt` sent (DPO loss-curve figure); then publish |
| Lesson 1 The training step (new folder `the_training_step`) | final polish | r6: every section 4-5, no explain-back error, expert 1 small error. Final polish `l1/fix_final.txt` sent; then publish (new page: pages.json entry and Notion page) |
| Lessons 2-14 | waiting | after the pilot is published |
| Synthesis (15) | waiting | after the lessons |
| Wiring pass | waiting | course list and times on lesson 0, pages.json order and prereqs (RL Lesson 8's prereq moves from the old Alignment page to lesson 8, SFT), Notion pages, check_times --fix |
