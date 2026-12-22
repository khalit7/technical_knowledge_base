# Replication and consistency

Notion: https://app.notion.com/p/3c65c17b0d0d8115bc45c31d915b4d33 (child of Topic: swe-and-system-design)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/distributed_systems_fundamentals/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 9 of the SWE and system design course (rebuilt in place 2026-12-22 from "Distributed systems fundamentals"): what happens when the app's data lives on more than one machine? Replication, lag and read-your-writes, asynchronous and synchronous replication, failover and split brain, consistency models with a history checker, quorums, CAP and PACELC, and which of the app's data may be read from a copy, measured on the course app's Postgres with one and two replicas. Tabs: Reading, Advanced (closed blocks: run details and depth on each section; the earlier page's second half is in lesson 10, `partitions_clocks_and_consensus`), Further reading. Reading: 33 min, plus 7 in closed asides; Advanced 18 min, in closed blocks; Further reading 3 min (audit_pages, 2026-12-22). No child pages, databases or video.
