# Topic: AI agents

Notion: https://app.notion.com/p/3c65c17b0d0d81d881a8fe98b4cff7bb
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/

Since 2026-12-25 this page is **lesson 0 of the agents course, "What is an agent?"**, and holds the course list. The older map described below is its Advanced tab; the labs and the atlas are unchanged. Running world: `src/world/` (finch, a small agent, on kiosk, a small shop's till).

Interactive page: `index.html`, built from `src/` (`sh src/build.sh`; notes in `src/README.md`). Since the 2026-10-24 close-out the root is a map (teaching contract); since 2026-11-06 every section with a visual is a split (text left, visual right) and four figures are 3D stages with step lists. The core idea and a hero 3D stage of one turn in seven steps, each step with its owner; the parts of a harness compared; one short section per part with a link to the child that owns it; the child cards with their measured times. Running example: the textstats repository with two planted bugs. Tabs: Reading (`src/read/`), Loop lab (`src/loop/`: a harness built from scratch in seven steps on `claude -p` with tools off), Trace and context lab (`src/trace/`: redacted Claude Code runs, startup context, caching, a budget model), Harness atlas (`src/atlas/`: 23 harnesses on nine axes, compare, chooser, edit formats, how much the harness moves the score, the harness tax), Further reading.
Real runs: Claude Code 2.1.289 to 2.1.291 headless on the owner's subscription and a local Qwen3-4B on an Apple M1 Pro, 2026-10-05 and 06; every recording is redacted (paths, account, git identity) before it enters the repository.
Eight child pages, each in its own folder: claude_code, building_a_harness, context_engineering, agent_security, guardrails, other_coding_harnesses, personal_agents, harnesses_for_training.
