# The context window: what the model sees, and what it costs

Notion: https://app.notion.com/p/3f15c17b0d0d811292cee46514370431 (child of Topic: AI agents, https://app.notion.com/p/3c65c17b0d0d81d881a8fe98b4cff7bb)
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/context_engineering/

Lesson 6 of the course on AI agents (rebuilt 2026-12-25; before that "Context engineering: window budgets, caching, compaction, memory files, subagents"). Reading: the window opened up, everything read again at each reply, the prefix cache, a front that must not change, the price of cached tokens, the full window, whether more text makes the work worse, and choosing what goes in. Advanced: how the numbers were made, when it pays to take something out, published studies on long texts, Aider's repository map (from the page on other coding harnesses), and the older page (B0 to B11: budget, order and cache with its simulator, tool outputs, context rot, a policy, interview questions; its sections on compaction, memory files and skills, notes and memory layers stand on lesson 7, the one on subagents on lesson 9, since 26 December 2026).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
