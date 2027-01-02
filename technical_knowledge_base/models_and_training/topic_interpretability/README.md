# Topic: interpretability

Notion: not created yet (the lead creates the Notion page and the `pages.json` entry at publishing).
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_interpretability/

`index.html` is the whole page (read it on the site). It is lesson 0 of the interpretability course, "Start here: can we read what a model computes?": one question about magpie, the course's own small GPT trained on an invented world with known answers, answered first by guessing from attention and then by measuring with activation patching and its controls, on three seeds; then the course in order. Built from `src/` with `bash src/build.sh` (details in `src/README.md`) and published with the `sync-kb-github` skill.

The course (plan: the lead's `course_plan.md`): lessons 1 to 15 as child pages, one folder each, in order, and "Choosing a method: the whole field, read last". The running world (magpie, the wired model, the superposition toys, the modular-addition model, the open models) lives in `src/world/`, read only for every lesson.
