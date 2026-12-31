# Lesson 5, Scheduling and context switches: plan

Question: how do many threads share a few CPUs? Slogan: run a little, stop, let the next one in. Opens part 2, "Sharing the processor".
Puzzle: two busy programs on one CPU each need twice the time; a busy one and one that mostly waits hardly disturb each other. Second question: the CPU time stays the same, so where does the other half of the clock go? Solved in sections 1 (ready), 2 (slices) and 6 (who wakes goes first), and in the summary.

| # | Core idea | Worked instance | Evidence |
|---|---|---|---|
| 1 | Running, ready, sleeping | trainer and evaluator on one CPU for 3 s: 1.50 s running, 1.50 s ready; both show R | out/watch |
| 2 | First come first served or slices | the small machine: 13, 7 and 1+1+1 ms by hand; two goals, finishing early and never waiting long | world, small_machine.py |
| 3 | The timer | a program that only reads the clock: a stop in 2,000 of 2,000 ms | out/stops |
| 4 | The switch | six steps on x86-64; 0.8 microseconds out of three measured numbers | out/times |
| 5 | Voluntary and forced switches | three situations, two counters and the time in the queue, read together | out/switches |
| 6 | Short turns first | the small machine with "who wakes goes first"; 983 of 1,000 wake-ups within 0.1 ms | out/wake |
| 7 | nice | shares at nice 0, 5, 10, 19; alone at 19 nothing is lost | out/shares |
| 8 | A queue per CPU | the small machine with two CPUs; three busy programs on two CPUs: about 2 s each on the PC, 3.00, 1.50, 1.50 s in the virtual machine | world, out/moves, out/guest_moves |
| 9 | Load average | three busy loops and three disk waiters in a virtual machine: 2.95 both | out/load |

Tempting wrong ideas: R means it is running; slices make everybody finish earlier; the kernel runs beside the program and watches it; nice makes a program slow; a pinned program is faster; high load average means busy CPUs.
Not here: the rule by which Linux picks (6), weights and virtual time (6), limits of containers, thread pools and loaders (7), locks (12).
Next: lesson 6, by which rule the kernel picks.
