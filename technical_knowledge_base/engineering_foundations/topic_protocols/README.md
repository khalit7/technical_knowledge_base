# Topic: protocols

Notion: https://app.notion.com/p/3c65c17b0d0d81ec9355f4eecd6eed02
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_protocols/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`). Since 2026-12-26 it is lesson 0 of the protocols course (23 lessons, `src/course.md`) and its front page: one question travels from a laptop to a chat service, the time to the first word is counted by hand (520 ms) and measured (525 ms), then the same question again on the open connection (280 and 281 ms); layers, what can go wrong, the course map. Measured in the course's own small network (`src/world/`). Tabs: Reading (the lesson, 25 min), Advanced (the map of one LLM request that was the Reading tab before the course, ids and section numbers kept), On the wire (`src/wire/`), Failure lab (`src/fail/`: 39 failures reproduced locally, drill mode), Protocol atlas (`src/atlas/`: 32 protocols checked against RFCs and specs), Further reading.
Privacy: recordings are redacted of machine addresses and of the recording machine's DNS-filter vendor; the check scripts read machine-specific patterns from the git-ignored `src/.private_patterns` (see `src/private_patterns.py`). Private keys stay in the scratchpad. The runs of the older tabs are from an Apple M1 Pro, 2026-10-05.
The claims of the old written root and its ten children are checked in `src/atlas/corrections.md`. The Notion page is a link page (its old narrated video is gone, checked 2026-11-16) with its ten child pages, each now a link page to its own site page.
