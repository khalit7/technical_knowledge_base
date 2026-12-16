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
| Lesson 0 (root) | published | commit 730991efb, live 2026-12-16; cap reached after r6 with section 4 (DPO) at 3, final polish added the DPO loss-curve figure |
| Lesson 1 The training step (`the_training_step`) | published | commit 223f3d963; Notion 4385c17b0d0d817e9dfdc0b66d44be70; pages.json entry (prereq lesson 0). r6 every section 4-5 |
| Lesson 2 Reading a training run (`reading_a_training_run`) | fixing r4 | r4: s5 3, rest 4-5; expert 1 error; `l2/fix_r4.txt` drafted. r3 fixes applied (48+5 min); round 4 running. r3: 5,5,4,4,5,3,5,4,3,5 (s5, s8 dropped: my r2 list put mechanics in the main line); expert 1 error; fix list `l2/fix_r3.txt`. r2 fixes applied (47+4 min); round 3 running. r2: 5,4,5,4,5,4,5,3,4,4,5; expert 7 errors (2 from the review); fix list `l2/fix_r2.txt`. r1 fixes applied (45+3 min); round 2 running. r1: 5,5,4,4,4,3,4,4,4,4; expert 6 errors; fix list `l2/fix_r1.txt` sent. built (41+3 min, Diagnose tab); cold read and expert r1 running |
| Lesson 3 Precision and memory (`precision_and_memory`) | review r3 | r2 fixes applied (40+5 min; s3 cause measured); round 3 running. r2: 5,4,4,3,4,4,5,4,5; expert 1 error (clock); fix list `l3/fix_r2.txt` (test two mechanisms for s3). r1 fixes applied (39+2 min; fp16 rescored 3.111); round 2 running. expert 5 errors (fp16 held-out scored in bf16: real gap 1.3 not 1.7); fix list `l3/fix_r1.txt` sent. built (34+2 min). r1 cold read: 5,4,4,3,4,4,5,3,5 (s3 underflow path unclear; s7 peaks). Checker and expert r1 running |
| Lesson 4 Scaling laws (`scaling_laws`) | authoring, GPU queue | 12 of 17 sweep runs done; queue pid in review_work/l4/queue_d.pid, log queue_d.log (ALLDONE when finished); then resume the author ("resume") to fill XX placeholders. Early fit: frontier a = 0.512, about 19-20 tokens per parameter |
| Lesson 6 Model parallelism (`model_parallelism`) | published | Notion 4385c17b0d0d81dfbea8f0adfb65d515; prereq L1 until L5 exists (wiring pass: move to L5). |
| Lessons 5, 7-14 | waiting | batch 2 after batch 1 (lesson 5 needs both GPUs: run it when no other GPU lesson is running) |
| Synthesis (15) | waiting | after the lessons |
| Wiring pass | waiting | course list and times on lesson 0, pages.json order and prereqs (RL Lesson 8's prereq moves from the old Alignment page to lesson 8, SFT), Notion pages, check_times --fix; move the root's Scaling calculator and Price list tabs to the synthesis page (lesson 4 links A7 to the calculator) |
