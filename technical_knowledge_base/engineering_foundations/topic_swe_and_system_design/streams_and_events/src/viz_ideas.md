# Visualisation ideas: Streams and events (lesson 8)

Central question: how do several services agree on what happened without one big transaction?

## Built (Reading)
1. The growing system diagram (world `systemDiagram`, blocks db, stream): where the lesson's block sits. Static, twice (opening, end).
2. The dual write stepper (5 steps, both orders): what a crash leaves depends on which of two steps came first, a process.
3. Queue and log stepper (5 steps): the same six entries; what reading does to each, and one place per reader.
4. The partition widget (slider 1 to 8, Kafka's real murmur2): the run's own 12 events; which users move when the count changes. A widget because the reader's question is "what if I add one?".
5. The consumer group stepper (5 steps): who reads what, a death, the events read twice.
6. The delay chart (line, measured): 45 s against almost nothing. One axis, two runs.
7. The outbox stepper (8 steps): processes left, stores right; a crash at each dangerous point.
8. The saga stepper (6 steps): a crash is resumed, a refusal compensated.

## Built (Advanced)
The Kafka transaction's scope (A4) and the saga / two-phase commit toggle (A6), both from lesson 7's A10.

## Rejected
A 3D stage of partitions (depth carries nothing here); an animated rebalance per scheme (the five variants differ by a number each: a table); a figure for section 7 (a decision table says it).
