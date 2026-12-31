# Lesson 2, Processes: fork, exec, wait: plan

Question: where do processes come from, and where do they go? Slogan: copy yourself, then become something else.
Puzzle: a five-line program with fork prints its one line twice, with `step` 1 and 2. Solved in sections 2 (who printed) and 3 (why the change is not seen), and in the summary.

| # | Core idea | Worked instance | Evidence (lesson2/out) |
|---|---|---|---|
| 1 | Program and process | a program reads its own entry in /proc, twice | look |
| 2 | fork: one call, two answers | trainer and worker 0 each print their answer; stepper of 5 | fork, two_workers, fork_go_on, four |
| 3 | Two separate memories | `step` line by line; the log line that appears twice | twice, start_line_* |
| 4 | exec | the number stays, the last line never runs; a child measured before and after | become, before_after, exec_word |
| 5 | How a shell runs a command | a shell in six lines; bash under strace; stepper of 6 | mini, bash_trace, run_line |
| 6 | wait and the exit code | six ends, asked by a shell and by Python; 137; the same in C | codes, raw_status, wait_c |
| 7 | Zombie and orphan | a zombie made, seen, not killable, cured; an orphan; a script as number 1; stepper of 6 | zombie*, never_wait, orphan*, number_one* |
| 8 | Process and thread | the puzzle with a thread | thread, thread_same, fork_threads, torch_threads, numpy_threads |
| 9 | Start methods | the same two workers three ways, counted in calls | methods, methods_calls, fork_after, loader_after, preload_314, default*, cfg, no_guard_loader, no_guard_314 |

Tempting wrong ideas: a process is the program; the child starts at the top; 137 always means memory; a zombie can be killed; workers end with their trainer.
Not here: descriptors and pipes (3), signals and handlers (4), page tables and copy-on-write (8, 9), threads and locks (12), the freeze after fork (13), namespaces (17).
Next: lesson 3, how a worker hands its batch to the trainer.
