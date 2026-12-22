# Streams and events: Kafka, the outbox and sagas

Notion: https://app.notion.com/p/43e5c17b0d0d81a98a3febbb84097498 (child of Topic: swe-and-system-design)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/streams_and_events/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 8 of the SWE and system design course (built 2026-12-22): how do several services agree on what happened without one big transaction? The dual write, the log, Kafka's partitions, keys, consumer groups and rebalances, the transactional outbox with an idempotent consumer, and sagas, each measured on the course app's Postgres and a three-broker Kafka with processes killed on purpose. Tabs: Reading, Advanced (closed blocks: run details, seven brokers, Kafka in depth, its exactly-once, the outbox in depth, two-phase commit and event sourcing), Further reading. Reading: 32 min, plus 7 in closed asides; Advanced 21 min in closed blocks; Further reading 2 min (audit_pages, 2026-12-22). No child pages, databases or video.
