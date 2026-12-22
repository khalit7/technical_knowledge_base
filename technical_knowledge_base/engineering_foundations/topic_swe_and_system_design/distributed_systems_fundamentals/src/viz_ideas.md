# Visualisation ideas: Replication and consistency (lesson 9)

Central question: what happens when the app's data lives on more than one machine?

## Built (Reading, 2026-12-22)
1. The growing system diagram (world `systemDiagram`, blocks db and replica): opening and end.
2. The replica's log, stepper (5 steps): two logs, two tables, and the moment they differ. A process.
3. Stale reads against the wait after the write (line, measured).
4. The replica's lag while a report and a migration hold it up (line, measured): a slope that a table of numbers would hide.
5. The table of what a commit waits for, beside the text: cost and what it survives.
6. Split brain, stepper (5 steps): two primaries, one account.
7. The history checker (from the earlier page): timelines, one per person, with the verdict of each model; reads can be changed.
8. Quorums, stepper (5 steps): the unlucky read that still finds the write, then new-then-old. The slider widget for "what if".
9. CAP and PACELC toggle (from the earlier page): four end states.

## Built (Advanced)
The lag stepper with four modes (A2), the 3D quorum stage (A3); for lesson 10: the hero stage, the four silences, clocks, Raft stage and cluster, fencing stage, idempotency stepper, ring widget.

## Rejected
Failover as an animation of its own (four steps are a list; split brain is the picture that matters); a chart of commit times (four numbers: a table); a 3D stage for the replica's log (depth carries nothing).

---

# Earlier versions

Ranked by teaching value (T, 1 to 5), data reality (D: real, derived or illustrative) and cost (C, 1 cheap to 5 expensive).

| Idea | Placement | T | D | C | Status | Notes |
|---|---|---|---|---|---|---|
| Raft lab: five-server simulation, guided 10-step tour (election, commit, leader crash, re-election, restart and catch-up, split with leader on the minority side, heal and overwrite, loss of majority) and free mode (crash, restart, split off, write, next event) | Tab "Raft lab" | 5 | real algorithm (paper's Figure 2), simulated time | 5 | built | Model separate from UI; fuzz-tested by check_raft.mjs (300 runs, safety invariants after every event, liveness after heal). Reduced motion: tour steps jump to their end state |
| Replication lag before/after: the same write "hello" read back four ways (stale read; read-your-writes wait; reads going backwards; sticky replica) | Reading, Replication | 5 | illustrative positions, measured rates beside | 2 | built | DeepSeek-style step animation with counters |
| Real Postgres primary + streaming replica measured: async / sync on / remote_apply / async + LSN wait, 2,000 writes each | Reading, table | 5 | real (measure_replication.py, ~1 min) | 2 | built | Key finding: sync `on` still let 1 of 2,000 reads be stale; async missed 99.65% even on loopback |
| Fencing token before/after on the same GC pause (Ana's credits) | Reading, Leases | 5 | illustrative amounts, Kleppmann's tokens | 2 | built | |
| Consistency lab: seven histories, brute-force linearizable and sequential checker, editable reads | Tab "Consistency lab"; two histories inline in Reading | 5 | computed | 3 | built | Causal/RYW/eventual verdicts hand-written for presets, shown as "?" after edits |
| hash mod N vs consistent hashing on 10,000 real keys, adding one machine, vnode slider | Reading, Partitioning | 4 | computed (FNV-1a + fmix32) | 2 | built | Plain FNV-1a clumped vnode tokens (busiest machine x1.86 at 64 vnodes); finalizer added and said on the page |
| Quorum N/R/W widget with worst-case read | Reading, Quorums | 4 | computed | 1 | built | |
| Lamport vs vector clocks on one diagram, tap two events | Reading, Clocks | 4 | computed | 2 | built | |
| Four silences (request lost, crash, slow, reply lost) | Reading, What goes wrong | 4 | conceptual | 1 | built | |
| Local etcd cluster: kill the leader, measure re-election | - | 4 | real | 3 | rejected for now | Would need a 20 MB binary download; the Raft paper's own measurements are quoted instead. Good follow-up |
| Partition simulator for CAP (two halves, a write, a read) | - | 3 | conceptual | 2 | rejected | The Raft lab's split step shows the same choice with a real algorithm |
| Replication lag with injected network delay (tc/netem) | - | 3 | real | 3 | rejected | macOS has no netem; loopback result already makes the point |
| Jepsen findings timeline chart | - | 2 | real | 1 | rejected | A dated table reads better than a chart for ten findings |

What the methodology lacked: a rule for validating a simulator (here: fuzz the model for the algorithm's own published invariants, and say the simplifications on the page).

## 2026-10-24 rebuild
| Idea | Placement | Status | Notes |
|---|---|---|---|
| Hero: shards, leaders and followers, a stale read, an etcd group, numbered to the four jobs | Reading, top | built | static annotated diagram (`22_js_hero.js`) |
| CAP and PACELC toggle: partition (stale answer or refusal), no partition (copy in flight or +69 ms) | Reading, section 6 | built | reverses the earlier rejection: CAP is core and had no picture; the Raft split shows only the C side |
| Idempotency stepper: blind retry, dedupe in the middle by message id, key checked at the end | Reading, section 9 | built | before/after on one lost reply; illustrates the end-to-end argument |
| Consistency ladder: the checker's verdicts as rungs with Jepsen's availability per rung | Reading, section 5 | built | the old Consistency lab tab, moved inline |
| Raft lab | Reading, section 7 | moved inline | one mechanism, so it sits beside the steps it shows |
| Real photo (TrueTime GPS or atomic clock hardware) | - | rejected | a photo would not teach the interval idea; the page is about mechanisms |

## 2026-11-07 rollout (split layout, renderer v2 stages)
| Idea | Placement | Status | Notes |
|---|---|---|---|
| Hero as a 3D stage: shards as tinted key-range plates, leader and followers with log slabs, the write flowing in, the stale read, the etcd group | Reading, top (Fig. 1) | built | replaces the 2D hero; illustrative layout and log positions |
| Quorums in 3D: N replicas on an arc, W confirmations and the worst-case R as flows, the overlap glowing | section 4 (Fig. 2) | built | settings are the widget's presets; the slider widget stays beside it as the reader's tool |
| Raft tour as a 3D stage over the page's own trace, eight stretches, messages as dots, logs as slabs by term | section 7 (Fig. 3) | built | replaces the 2D guided tour; free mode stays as a widget |
| Leases and fencing in 3D: a glass case for the pause, lease plates, tokens riding with writes | section 8 (Fig. 4) | built | replaces the 2D timeline stepper |
| Lamport and vector clocks in 3D | section 2 | rejected | a space-time diagram reads best flat (the brief) |
| Replication lag and idempotency steppers in 3D | sections 3 and 9 | kept 2D | message-sequence pictures; the hero already shows the lag in 3D |
| History checker, CAP toggle, ring widget in 3D | sections 5, 6, 10 | kept 2D | histories are timelines, CAP is a toggle of four end states, the ring is a reader-driven calculator |
