# Visualisation ideas: Scheduling and context switches

Reading tab (lesson 5, 2026-12-30). Used: the puzzle as bars, clock against CPU time; three states with four arrows; the small machine's schedule under both rules (slices as an animation, ten steps, the queue drawn above the runs); 6 ms of a CPU with its ticks; the switch (animation, six steps, registers going out and in); the two counters as bars; the woken notebook at the end of the queue and at the front; four nice shares; two CPUs on the small machine and three programs on two real queues; two load curves that are the same. Not used: 3D (depth would carry nothing here; the Advanced tab keeps two stages); a drawing of the caches (not measured); a live schedule editor (the Scheduler simulator tab is one).

## The Advanced and Fair-share tabs (October 2026)

Since 2026-12-31 the visuals of old sections 3 to 9 and 11 and the Fair-share stepper are gone from this page: lesson 6 has the ones on CFS and EEVDF, lesson 7 shows its own.

What the text needs to be understood: what a switch costs and why; how CFS turns weights into shares (vruntime); how EEVDF changes latency for the same input; what a quota does to threads over time; what a program inside a container believes about its CPUs; which thread and worker counts to use.

| Idea | Score (teach / data / cost) | Placement | Status |
|---|---|---|---|
| Hero (2026-10-24): one CPU's run queue, classes in order and the fair class opened out with three threads at their measured vruntime; below it the first 300 ms of five threads stalled by a 1-CPU quota (measured gaps) | 5 / 5 / 1 | Reading top | built |
| Context-switch stepper (2026-10-24): threads A and B, CPU registers and MMU; six frames from user mode through `__schedule`, `switch_mm_irqs_off`, `cpu_switch_to` to B resuming | 4 / 4 (source) / 1 | Reading s2 | built (the mechanism had no visual) |
| Same three threads (two busy, one waking loader) under CFS 5.10, EEVDF 6.12 and EEVDF with a 0.1 ms slice: Gantt to scale, vruntime line with V and deadlines, captions per scheduling event, counters (CPU, waits, preemptions); simulator identical to a Python reference (7/7) | 5 / 4 (model from source) / 3 | Reading s5 | built (the page's before/after animation) |
| Fair-share stepper: up to five editable threads (nice, periodic, custom slice), CPU-count factor, both schedulers, summary of shares and waits | 5 / 4 / 2 | tab | built |
| Throttle replay: measured gaps of 1, 2 or 5 spinning threads under cpu.max, 100 ms per step, 100 ms against 10 ms period, cpu.stat beside | 5 / 5 / 2 | Reading s9 | built (measured before/after) |
| CPU budget lab: measured heat map threads x workers per quota, 4 metrics, every repeat on click | 5 / 5 / 2 | Reading s11 (moved from its tab 2026-10-24: it explains one mechanism) | built |
| vruntime and CPU time of nice 0, nice 5 and a sleeper read live from /proc/PID/sched | 5 / 5 / 1 | Reading s4 | built |
| Context-switch and cross-CPU costs, log bars with ranges; cache-pollution rounds table | 4 / 5 / 1 | Reading s2 | built |
| Wake-up delay by policy (p50 to p99 bars) | 4 / 5 / 1 | Reading s6 | built |
| Load average with D-state tasks against the kernel's fixed-point formula | 4 / 5 / 1 | Reading s10 | built |
| What programs see (cpu_count, affinity, torch threads) per docker flag set; shares to weight conversion table; noisy-neighbour bars | 4 / 5 / 1 | Reading s7, s9 | built |
| The running job's threads with waits; worker pid churn drill | 4 / 5 / 1 | Reading s1 | built |
| Predict-then-reveal drills (7) | 4 / - / 1 | Reading | built |
| Flame graph image (py-spy) for section 10 | 2 / - / 1 | - | rejected: Capacity planning and performance owns reading flame graphs and has a real (CC0) one; linked |
| FIFO/SJF/STCF/RR/MLFQ simulator | - | - | rejected: the root's OS simulators tab owns it, checked against OSTEP; linked |
| Lottery against stride animation | 2 / 3 / 2 | - | rejected: a worked stride sequence in the text is enough; CFS is the point |
| Multi-CPU load-balancing animation | 3 / 1 / 3 | - | rejected: perf sched and tracepoints are not available unprivileged here; it would be illustrative only |
| perf sched latency histogram | 4 / 0 / - | - | not built: perf_event access needs CAP_SYS_ADMIN here (Docker 20.10 does not know CAP_PERFMON) |
| NUMA placement animation | 3 / 0 / - | - | rejected: one NUMA node here |

What the methodology lacked: guidance for simulators that stand in for a kernel the lab cannot run (a model checked line by line against source, a second implementation as reference, the model label on every output), and for timing on a shared machine (record the machine's load beside each run, repeat, show ranges).
