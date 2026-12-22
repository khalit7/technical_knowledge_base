# Lesson 9 plan: Replication and consistency

Course plan row 9 (`../../src/course.md`). Question: what happens when the app's data lives on more than one machine?
Slogan: "A copy is always a little behind; decide who may read it."
Prerequisites: lesson 8 (the log, three copies in Kafka), lesson 2 (transactions, conditional UPDATE, migration locks); lesson 7's idempotency key is recalled where used. Next: lesson 10 (partitions, clocks and consensus).

## World
The app's Postgres 17.6 with one or two streaming replicas (the world's replica stack plus `lab/replica2.yaml`). User 7 and the credits; a shared conversation's title (Ana, Ben, Cy, Di) for the consistency histories. Runs: `lab/l9_runs.py`; the printed code: `lab/l9_code.py`. From the world: the 500 lost writes (run c), etcd's minority (run h).

## Opening
So far everything sits in one Postgres. Puzzle: reads right after a write that were old; 500 of 500 confirmed writes gone.

## Sections (question / worked instance / wrong idea / check)
1. Replication: how does a second copy stay the same as the first? Stepper: positions 100 and 101. Wrong: a replica is a backup. Check: writes at the limit.
2. Replication lag and read-your-writes: who notices that the copy is behind? Runs pause, stall, policy; the position test in code. Wrong: wait 10 ms. Asides: other rules; monotonic reads. Box: GitLab.
3. Asynchronous and synchronous replication: when may the primary say "done"? 500 lost; 60 s blocked; any 1 of 2. Wrong: synchronous means fresh. Asides: remote_apply (run newold), per transaction. Check: in-flight commits (run failover).
4. Failover: how does a replica take over, and what can go wrong? Four steps; split brain stepper (run split). Wrong: self-promotion after 10 s. Boxes: GitHub 2018, interview.
5. Consistency models: what exactly does a store with copies promise? Seven histories with a checker. Wrong: "we use transactions, so we are consistent". Aside: linearizable and serializable. Box: DynamoDB.
6. Quorums: how can copies work without a primary? Stepper, table of pairs, widget. What overlap promises and does not. Wrong: quorums behave like one copy. Boxes: Discord, interview (N, W, R).
7. CAP and PACELC: what must you give up, and when? Replica against etcd, cut off. Wrong: pick two of three. Boxes: Spanner, interview.
8. Which of the app's data may be read from a copy? (plain heading) The table per kind of data; what we would run.
Summary, puzzle answered, terms, next: lesson 10.

## Advanced
A1 runs in detail; A2 replication in depth; A3 quorums in depth; A4 definitions; A5 CAP and PACELC in depth. B1 to B9: the old page's second half, kept for lesson 10 with its widgets and stages.

## Terms, in order
replication, primary, replica (1); write-ahead log, log position, replay (1); replication lag, stale read, read-your-writes (2), monotonic reads (2, aside); asynchronous, synchronous (3); failover, promote, fencing, split brain (4); history, consistency model, linearizable, sequential, causal, eventual (5); quorum, write quorum, read quorum, leaderless, read repair (6); network partition, CAP, available, PACELC (7).
