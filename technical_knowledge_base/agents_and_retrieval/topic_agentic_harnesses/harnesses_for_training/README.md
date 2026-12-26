# Training with a harness: from finch's runs to a better model

Notion: https://app.notion.com/p/3f15c17b0d0d815ea579d6c80065aa36 (child of Topic: AI agents, https://app.notion.com/p/3c65c17b0d0d81d881a8fe98b4cff7bb). HTML-only page: `index.html` is the whole page, built by `src/build.sh`.
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/harnesses_for_training/

Lesson 20 of the course on AI agents (built 2026-12-25). Reading: what is trained; loss mask; learning from good runs; environment; reward and group; token in, token out; the reward as a proxy; transfer to another harness. Counted on the 230 recorded tries of lesson 0; nothing was trained. Advanced: how it was counted, published recipes, and the older page "Harnesses for training and evaluation" whole. Its two data tabs, Scaffold experiment and Environment lab, are unchanged.

Evidence of the older page: 240 rollouts recorded on 6 October 2026 in textstats-gym (10 tasks, 8 planted bugs, 20 checks run in a fresh container): Qwen3-4B-Instruct-2507 (4-bit, local, Apple M1 Pro) in three harnesses and Claude Haiku 4.5 in four. Details in `src/README.md`.
