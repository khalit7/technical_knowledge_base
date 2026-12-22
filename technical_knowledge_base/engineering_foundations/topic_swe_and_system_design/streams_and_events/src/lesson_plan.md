# Lesson 8 plan: Streams and events: Kafka, the outbox and sagas

Course plan row 8 (`../../src/course.md`). Question: how do several services agree on what happened without one big transaction?
Slogan: "Write the event where you write the data, then publish it."
Prerequisites: lesson 7 (at-least-once, idempotency keys, claim, lease, claim_no), lesson 2 (transactions, unique keys). Next: lesson 9 (replication and consistency).

## World
The app (its real tables) and a second service, the usage service, which counts each user's messages for the monthly bill in its own database. Event: "message sent" {message_id, user_id}, key = the user. A second reader, the search service. Sagas: "Upgrade to Pro" over the payments, usage and e-mail services.
Kafka 4.1.0 on three brokers, topic `messages`, 3 partitions, 3 copies each. Runs: `lab/l8_runs.py`; the printed code is `lab/l8_code.py`.

## Sections (question / worked instance / idea / wrong idea / check / recap)
1. The dual write: why can a message be stored and its event lost? Run dual, both orders. Wrong: publish inside the transaction. Stepper (two orders).
2. The log: how can several services read the same events, each at its own pace? Run replay (second group later reads all 200,000). Topic, offset, retention. Wrong: Kafka is a faster job queue. Stepper queue and log.
3. Partitions, keys and order: how does one topic use several machines and still keep order? Run keys (12 events, four users). Formula hash(key) mod partitions. A broker dies: world run (e). Widget: partition count with the real hash.
4. Consumer groups, saved offsets and rebalances: how do several copies of one service share a topic, and what happens when one dies? Runs group and join. Lag. Recommended settings. Stepper and chart.
5. The transactional outbox: how do you make the two writes one? Runs outbox, cost, order. Relay, idempotent consumer, crash walk. What Kafka's exactly-once covers. Stepper.
6. Sagas: how do you undo half a change that spans services? Run saga: inline against saga. Orchestrator = lesson 7's worker on a sagas table. Wrong: a compensation is a rollback. Asides: choreography, 2PC, why charge first, workflow engines.
7. Do you need Kafka at all? (plain heading) One table for one reader; the table of choices.
Summary, puzzle answered, terms, next: lesson 9.

## Advanced
A1 runs in detail; A2 seven brokers and the sources on queues against logs; A3 Kafka in depth (timers, protocols, the world's five variants, share groups); A4 Kafka's exactly-once; A5 the outbox in depth (CDC, Debezium, inbox libraries, webhooks, the earlier runs); A6 sagas, 2PC, event-driven architecture, event sourcing, CQRS.
