# Lesson 7, The CPU budget of a job: plan

Question: why is the job slow when the CPUs look free? Slogan: count the CPUs you may use, not the ones you see. Closes part 2.
Puzzle: 100 training steps in a container with a limit of 2 CPUs on a machine with 32: 16 threads (PyTorch's own choice) need more than three times as long as 2, and more than three times the CPU time. Solved in sections 1 (why 16), 2 and 3 (stopped) and 4 (where the CPU time goes).

| # | Core idea | Worked instance | Evidence (lesson7/out) |
|---|---|---|---|
| 1 | CPUs seen, CPUs allowed | four programs in three places; cpu.max | seen, budget |
| 2 | The CPU limit | 8 threads: 25 ms run, 75 stopped; a request of 8 x 40 ms: 115 ms | request |
| 3 | cpu.stat | the file after the puzzle's run | wide |
| 4 | Busy waiting | CPU time per step, 2 against 16 threads; OMP_WAIT_POLICY=passive | wide, sweep |
| 5 | Threads multiply | 4 workers with NumPy: 156 threads against 17 | many |
| 6 | The number of threads | six numbers; the median step lies | sweep, sweep4 |
| 7 | The loader and the trainer | 64 ms per batch, 20 ms per step; limits 8 and 2 | loader |
| 8 | Limit, share, pin | two groups on one CPU | share |

Tempting wrong ideas: 2 CPUs are set aside for me; below the limit on average means the limit does not matter; a busy CPU does work; the median step is the speed; more workers always help; a pin keeps others away.
Not here: how a group is built and other limits (18, one clause), the DataLoader's use (PyTorch course, link), GPU profiling, memory nodes in detail (Advanced, from sources), the kernel's rule (6, not relied on).
End of part 2: a look back and one optional problem (limit 4, 8 workers, 370 ms of CPU time per step).
Next: lesson 8, virtual memory.
