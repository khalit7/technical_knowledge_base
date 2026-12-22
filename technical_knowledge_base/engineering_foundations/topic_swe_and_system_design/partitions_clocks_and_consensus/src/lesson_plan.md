# Lesson 10 plan: Partitions, clocks and consensus

Course plan row 10 (`../../src/course.md`). Question: how do machines that cannot trust their clocks agree on one leader and one order?
Slogan: "Agreement needs a majority, not a clock."
Prerequisites: lesson 9 (primary, replica, split brain), lesson 8 (log, hash and partitions); recalled in a clause: lesson 2 (one UPDATE checks and changes a row in one step), lesson 7 (lease, claim number, idempotency key). Next: lesson 11 (failure and its defences).

## World
The chat app outgrows one primary. Users are split into groups; a small table, the shard map, says which machine holds a group; a coordinator moves groups. The map is a table in Postgres; the lock that names the coordinator is in etcd (so the data and the lock are in two systems, which is why a token is needed). For this app a row beside the map would do; sections 9 and 10 say so. etcd 3.6.5 on three nodes, Postgres 17.6. Opening: the course world's run h (the leader cut off).

## Sections (question / worked instance / wrong idea)
1. Sharding: why split the data, and by what? Eight users by range and by hash. Wrong: shard on day one.
2. Consistent hashing: how do you add a machine without moving everything? Hash mod 3 to 4, then the circle. Recommendation: fixed groups and a map. Wrong: it balances the load.
3. Clock skew: why can the time on a write not say which came last? Two renames, 120 ms.
4. Lamport clocks: how can a counter keep cause before effect? The same renames, and Cy's.
5. Vector clocks: how can you tell that two edits did not know of each other? The same history.
6. The majority: why can three machines agree when two cannot? The table of two rules; run majority.
7. Raft, terms and votes: how is a leader chosen? Three rules, one election; ten kills. Wrong: a 50 ms timeout.
8. Raft, the replicated log and commit: when is a write safe? One lock asked for on both sides of a cut; run cost.
9. Leases and fencing tokens: how do you stop a leader who does not know that he was replaced? Runs fence and delete: every store checks the token, the delete included; every order of steps enumerated (A1); a coordinator stops if the group is already on its target (run restart). Wrong: check right before the write.
10. Do you need consensus? (plain heading) A table of choices; Patroni closes lesson 9's open question, with its watchdog and failsafe mode.
Summary, puzzle answered, terms, next: lesson 11.

## Tabs
Raft lab: the 3D story and the cluster to break. Advanced: A1 runs; A2 the whole picture; A3 why it is hard; A4 time, with the clocks widget; A5 consensus; A6 fencing; A7 idempotency; A8 partitioning; A9 two-phase commit; A10 real systems and Jepsen.
