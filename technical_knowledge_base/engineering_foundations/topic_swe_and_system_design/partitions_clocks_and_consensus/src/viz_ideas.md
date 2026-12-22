# Visualisation ideas: Partitions, clocks and consensus (lesson 10)

Central question: how do machines that cannot trust their clocks agree on one leader and one order?

## Built (Reading)
1. The growing system diagram (world `systemDiagram`, blocks db, replica, coord): the lesson's block and its wall. Static, twice.
2. Sharding stepper (5 steps): the same twelve users by range and by hash; what each keeps together.
3. The circle of 100 places (5 steps): a key's walk clockwise and the stretch a new machine takes. Places are computed (`lab/l10_calc.py`).
4. The ring widget (10,000 users, sliders for machines and points): "what if I add one?", checked against `runs/l10_ring.json`.
5. Clock skew stepper (5 steps): two timelines and two stamps.
6. Lamport and vector clock steppers (6 and 5 steps) on the same history, so that only the label changes.
7. (Moved to Advanced A4 in round 1: the clocks widget, tap two events, from the old page.)
8. The majority stepper (5 steps): cuts and overlapping majorities.
9. Election stepper (5 steps): draining timers, one term change.
10. Log stepper (7 steps): entries by machine; one lock asked for on both sides of a cut, so that the two rival entries are told apart by what they say.
11. The frozen coordinator, two modes (5 steps each): what the store does with the same late write.

## Built (Raft lab) and kept in Advanced
The 3D story of five servers and the cluster to break (from the old page); the hero stage (A2), the four silences (A3), the fencing stage (A6), the retry stepper (A7), the clocks widget (A4).

## Rejected
A chart of the ten elections (ten numbers around one value: a sentence and A1's list); a 3D ring (depth carries nothing); a drawn quorum formula (the pairs show it).
