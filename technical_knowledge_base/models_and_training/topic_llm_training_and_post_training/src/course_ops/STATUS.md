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
| Lesson 2 Reading a training run (`reading_a_training_run`) | published | Notion 4385c17b0d0d810cacc8c9989902ef54; prereq L1; cap reached at r6 with every section 4-5, then final polish. Wiring pass: link L1's "being built" line to it. |
| Lesson 3 Precision and memory (`precision_and_memory`) | published | Notion 4385c17b0d0d8168ae36d083fc7054d8; prereq L1; cap at r6 (s3 at 3 throughout, rebuilt in the final polish), then final polish. |
| Lesson 4 Scaling laws (`scaling_laws`) | published | Notion 4385c17b0d0d815ab964dac30e4d3e1d; prereq L2 until L3 is published (wiring pass: move to L3); passed at r3. |
| Lesson 6 Model parallelism (`model_parallelism`) | published | Notion 4385c17b0d0d81dfbea8f0adfb65d515; prereq L1 until L5 exists (wiring pass: move to L5). |
| Lesson 7 Pretraining (`pretraining`, reused folder) | published | Notion 3c65c17b0d0d814f82cffd0d5c0dd5ba (retitled); prereqs L4, L6; cap at r6, final polish 2026-12-17. Wiring: its plain-story readings if any (course_notes.txt). |
| Lesson 8 Supervised fine-tuning (`supervised_fine_tuning`, new) | published | Notion 4395c17b0d0d8180a0efc2bf2b23e1d2; prereq L7; cap at r6, final polish 2026-12-17. Wiring: RL Lesson 8 prereq to this page; story-words loss in src/out/plain_normalised.json. |
| Lesson 13 Quantization (`quantization_and_precision`, reused folder) | published | title "Quantization and precision for deployment" (pages.json + Notion); prereqs L3, L8; cap at r6, final polish 2026-12-17; distillation page quote of its time uncommitted (goes with L14). |
| Lesson 9 PEFT (`peft`, reused folder) | published | title "Fine-tuning cheaply: LoRA, QLoRA and model merging" (pages.json + Notion); prereq L8; cap at r6, final polish 2026-12-17. |
| Lesson 10 Preference tuning (`alignment_sft_rlhf_dpo_rlvr`, reused folder) | final polish | r6: s4 3, rest 4-5; expert 1 error; `l10/fix_final.txt`; s4 at 2: rebuilt around the objective (expert-checked wording); `l10/fix_r5.txt`; next r6 (last). Publish: retitle in pages.json + Notion, check_times; units_handoff for L11/L15. |
| Lesson 11 RL fine-tuning in practice (`rl_fine_tuning_in_practice`, NEW page) | review r3 | s3, s5 at 3; expert 2 errors; `l11/fix_r2.txt`; s1, s5 at 3; expert 6 errors; `l11/fix_r1.txt`; cold read v1 done (s1, s5 at 3); RL summaries for its later reads in review_work/summ_rl/ (rl0, rl5, rl8; also give them to lesson 12); written 2026-12-17; publish: Notion link page, pages.json (prereqs L10, RL L8 `rl_for_llms`). |
| Lesson 14 Distillation (`distillation_and_small_language_models`, reused folder) | review r2 | s3, s4, s6, s7 at 3; expert 2 errors + top-8 verdict; `l14/fix_r1.txt`; written 2026-12-17; publish: retitle in pages.json + Notion, check_times (it carries L13 quote fix). |
| Lesson 12 Reward hacking (`reward_hacking`, reused folder) | writing | brief_l12.txt; started 2026-12-17 |
| Lesson 5 | waiting | needs both GPUs: run it when no other GPU lesson is running |
| Synthesis (15) | waiting | after the lessons |
| Wiring pass | waiting | link text of retitled lessons (L7, L9, L10, L13, L14...: {{old title|n:id}} on other pages, e.g. 43 pages for L13; script once at the end); L12 and L14 pages carry L10 quote fixes (uncommitted); lesson 0 quotes robin-sft int4 at 14.6 MB: make it 14.8 (L13); alignment, distillation, data_mixing quote PEFT at 26 min (check_times --fix at L9 publish); course list and times on lesson 0, pages.json order and prereqs (RL Lesson 8's prereq moves from the old Alignment page to lesson 8, SFT), Notion pages, check_times --fix; move the root's Scaling calculator and Price list tabs to the synthesis page (lesson 4 links A7 to the calculator) ; grep published lessons for "never trained on"/"never read" claims about TinyStories validation (30% occur in train, lesson 7) ; plain-story loss is mostly format after SFT (L8 r4; review_work/course_notes.txt): fix every lesson that reads it as forgetting |
